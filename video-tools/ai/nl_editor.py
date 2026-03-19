# Natural Language Video Editor Module
# 自然语言视频剪辑模块

import os
import re
import tempfile
import shutil
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

from anthropic import Anthropic, APIError, APITimeoutError

from core.editor import VideoEditor
from core.analyzer import VideoAnalyzer


@dataclass
class Intent:
    """解析后的编辑意图"""
    operation: str  # 操作类型: cut, concatenate, convert, resize, crop, extract_audio, add_audio, compound
    confidence: float = 0.0  # 置信度 0-1
    parameters: Dict[str, Any] = field(default_factory=dict)  # 操作参数
    ambiguity: List[str] = field(default_factory=list)  # 模糊之处
    needs_clarification: bool = False  # 是否需要进一步确认


@dataclass
class ExecutionResult:
    """执行结果"""
    success: bool
    output_path: str = ""
    error: str = ""
    warnings: List[str] = field(default_factory=list)


class NLVideoEditor:
    """自然语言视频编辑器

    使用Claude API将自然语言命令转换为具体的视频编辑操作。
    支持语义场景检测和复合操作（如"只保留开头和结尾"）。
    支持基于视频时间线的上下文感知编辑。
    """

    # 操作类型映射
    OPERATIONS = ["cut", "concatenate", "convert", "resize", "crop", "extract_audio", "add_audio", "compound"]

    # 复合操作关键词
    COMPOUND_PATTERNS = [
        "只保留开头和结尾", "保留开头和结尾", "只留头尾",
        "remove middle", "keep start and end", "只保留头和尾",
        "删除中间部分", "去掉中间", "删除中间段"
    ]

    # 尺寸解析映射
    SIZE_MAP = {
        "480p": (854, 480),
        "720p": (1280, 720),
        "1080p": (1920, 1080),
        "4k": (3840, 2160),
        "2160p": (3840, 2160),
    }

    def __init__(self, api_key: Optional[str] = None, default_input_path: Optional[str] = None, timeline: Optional[Any] = None):
        """
        初始化自然语言视频编辑器

        Args:
            api_key: Claude API密钥，若未指定则从环境变量CLAUDE_API_KEY获取
            default_input_path: 默认输入视频路径
            timeline: 视频时间线（VideoTimeline对象），用于上下文感知编辑
        """
        self.api_key = api_key or os.environ.get("CLAUDE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key未提供。请设置CLAUDE_API_KEY环境变量或在初始化时传入api_key参数。"
            )
        self._client: Optional[Anthropic] = None
        self.default_input_path = default_input_path
        self._timeline = timeline

    @property
    def client(self) -> Anthropic:
        """延迟初始化Anthropic客户端"""
        if self._client is None:
            self._client = Anthropic(api_key=self.api_key)
        return self._client

    def _call_claude(self, prompt: str, timeout: float = 30.0) -> str:
        """
        调用Claude API

        Args:
            prompt: 提示词
            timeout: 超时时间（秒）

        Returns:
            str: Claude的响应文本
        """
        try:
            response = self.client.messages.create(
                model="claude-opus-4-6",
                max_tokens=1024,
                timeout=timeout,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text
        except APITimeoutError:
            raise TimeoutError(f"Claude API调用超时（{timeout}秒）")
        except APIError as e:
            raise RuntimeError(f"Claude API调用失败: {e}")

    def _is_compound_operation(self, nl_command: str) -> bool:
        """
        判断是否为复合操作

        Args:
            nl_command: 自然语言命令

        Returns:
            bool: 是否为复合操作
        """
        command_lower = nl_command.lower()
        for pattern in self.COMPOUND_PATTERNS:
            if pattern.lower() in command_lower:
                return True
        return False

    def set_timeline(self, timeline) -> None:
        """
        设置视频时间线

        Args:
            timeline: VideoTimeline对象
        """
        self._timeline = timeline

    def describe_video(self, video_path: str, interval: float = 3.0) -> Any:
        """
        生成视频时间线描述

        使用AI连续观看视频并生成时间线描述。
        生成的时间线会自动存储，用于后续的上下文感知编辑。

        Args:
            video_path: 视频文件路径
            interval: 采样间隔（秒），默认3秒

        Returns:
            VideoTimeline: 视频时间线描述对象
        """
        from ai.vision import VideoDescriber

        if not os.path.exists(video_path):
            raise FileNotFoundError(f"视频文件不存在: {video_path}")

        describer = VideoDescriber(api_key=self.api_key)
        timeline = describer.describe_video(video_path, interval=interval)

        # 自动存储时间线
        self._timeline = timeline

        return timeline

    def get_timeline(self) -> Optional[Any]:
        """
        获取当前视频时间线

        Returns:
            VideoTimeline或None
        """
        return self._timeline

    def get_timeline_text(self) -> str:
        """
        获取时间线的可读文本格式

        Returns:
            str: 格式化的时间线文本
        """
        if self._timeline:
            return self._timeline.to_text()
        return "尚未生成时间线。请先调用 describe_video() 或使用 --describe 参数。"

    def _extract_scene_keyword(self, nl_command: str) -> Optional[str]:
        """
        从命令中提取场景关键词

        Args:
            nl_command: 自然语言命令

        Returns:
            Optional[str]: 场景关键词，如"骑车"、"室内"等
        """
        # 常见的场景关键词模式
        patterns = [
            r'([^只保留开头结尾删除去掉中间部分\s]+)部分',  # "骑车部分"、"室内部分"
            r'([^只保留开头结尾删除去掉中间部分\s]+)场景',  # "骑车场景"
            r'的([^只保留开头结尾删除去掉中间部分]{2,})',   # "的骑车"
            r'([^只保留开头结尾删除去掉中间]{2,})片段',     # "骑车片段"
        ]

        command_lower = nl_command.lower()
        for pattern in patterns:
            match = re.search(pattern, command_lower)
            if match:
                keyword = match.group(1).strip()
                if keyword and len(keyword) >= 2:
                    return keyword

        return None

    def _build_parse_prompt(self, nl_command: str, video_path: str, metadata: Optional[Dict] = None) -> str:
        """
        构建解析提示词

        Args:
            nl_command: 自然语言命令
            video_path: 视频文件路径
            metadata: 视频元数据（可选）

        Returns:
            str: 提示词
        """
        metadata_str = ""
        if metadata:
            metadata_str = f"""
视频信息:
- 时长: {metadata.get('duration', 0):.2f} 秒
- 分辨率: {metadata.get('width', 0)} x {metadata.get('height', 0)}
- 帧率: {metadata.get('fps', 0):.2f} fps"""

        prompt = f"""你是一个视频剪辑助手。解析用户的自然语言命令。

可用操作: {', '.join(self.OPERATIONS[:-1])} 和 compound（复合操作）

用户命令: "{nl_command}"{metadata_str}

返回JSON:
{{"operation": "操作类型", "confidence": 0.95, "parameters": {{参数字典}}, "ambiguity": [], "needs_clarification": false}}

注意:
- cut操作需要start和end参数（秒）
- resize操作需要width和height参数
- crop操作需要x, y, width, height参数
- concatenate操作需要clips参数（视频路径列表）
- convert操作需要format参数（目标格式）
- extract_audio和add_audio操作不需要时间参数
- compound操作（复合操作）如"只保留开头和结尾"需要segments参数和keep_parts参数
- 如果命令中提到"开头"、"first"等，从0开始
- 如果命令中提到"结尾"、"last"等，需要根据时长计算
- 如果提到"中间"、"middle"，计算中间位置

只返回JSON，不要有其他文字。"""
        return prompt

    def parse(self, nl_command: str, video_path: str) -> Intent:
        """
        解析自然语言命令

        Args:
            nl_command: 自然语言命令
            video_path: 视频文件路径

        Returns:
            Intent: 解析后的编辑意图
        """
        if not os.path.exists(video_path):
            raise FileNotFoundError(f"视频文件不存在: {video_path}")

        # 检查是否为复合操作
        if self._is_compound_operation(nl_command):
            return self._parse_compound_intent(nl_command, video_path)

        # 获取视频元数据用于相对时间解析
        metadata = None
        try:
            analyzer = VideoAnalyzer(video_path)
            meta = analyzer.get_metadata()
            metadata = {
                "duration": meta.duration,
                "width": meta.width,
                "height": meta.height,
                "fps": meta.fps,
            }
        except Exception:
            pass

        # 调用Claude API
        prompt = self._build_parse_prompt(nl_command, video_path, metadata)
        response_text = self._call_claude(prompt)

        # 解析JSON响应
        return self._parse_response(response_text, metadata)

    def _parse_compound_intent(self, nl_command: str, video_path: str) -> Intent:
        """
        解析复合操作意图

        Args:
            nl_command: 自然语言命令
            video_path: 视频文件路径

        Returns:
            Intent: 复合操作意图
        """
        # 提取场景关键词
        scene_keyword = self._extract_scene_keyword(nl_command)

        # 获取视频元数据
        metadata = None
        try:
            analyzer = VideoAnalyzer(video_path)
            meta = analyzer.get_metadata()
            metadata = {
                "duration": meta.duration,
                "width": meta.width,
                "height": meta.height,
                "fps": meta.fps,
            }
        except Exception:
            pass

        # 确定保留的部分 - 注意顺序：先检查更长的匹配
        keep_parts = "head_and_tail"  # 默认保留开头和结尾
        if "只保留开头和结尾" in nl_command or "只保留头和尾" in nl_command:
            keep_parts = "head_and_tail"
        elif "只保留开头" in nl_command:
            keep_parts = "head_only"
        elif "只保留结尾" in nl_command:
            keep_parts = "tail_only"

        # 如果有timeline，使用它来查找匹配的片段
        segments = []
        if self._timeline and scene_keyword:
            timeline_segments = self._timeline.find_by_keyword(scene_keyword)
            if timeline_segments:
                segments = [
                    {"start": seg.start_time, "end": seg.end_time, "description": seg.description}
                    for seg in timeline_segments
                ]

        parameters = {
            "keep_parts": keep_parts,
            "scene_keyword": scene_keyword,
            "segments": segments,  # 从timeline中匹配到的片段
        }

        # 如果没有timeline但有scene_keyword，标记需要AI检测
        if scene_keyword and not segments and not self._timeline:
            parameters["needs_ai_detection"] = True

        return Intent(
            operation="compound",
            confidence=0.9,
            parameters=parameters,
            ambiguity=[],
            needs_clarification=False
        )

    def _detect_scene_segments(self, video_path: str, scene_keyword: str) -> List[Dict[str, Any]]:
        """
        使用AI检测视频中的场景片段

        Args:
            video_path: 视频文件路径
            scene_keyword: 场景关键词

        Returns:
            List[Dict]: 场景片段列表，每个包含start_time, end_time
        """
        from ai.vision import VisionAnalyzer

        try:
            vision_analyzer = VisionAnalyzer(api_key=self.api_key)
            segments = vision_analyzer.find_matching_segments(
                video_path,
                scene_keyword,
                interval=5.0,
                max_segments=20
            )
            return [
                {"start": s.start_time, "end": s.end_time, "description": s.description}
                for s in segments
            ]
        except Exception:
            return []

    def _parse_response(self, response_text: str, metadata: Optional[Dict] = None) -> Intent:
        """
        解析Claude响应

        Args:
            response_text: Claude返回的原始文本
            metadata: 视频元数据

        Returns:
            Intent: 解析后的意图
        """
        import json
        import re

        # 移除markdown代码块标记
        clean_text = re.sub(r'```json\s*', '', response_text)
        clean_text = re.sub(r'```\s*', '', clean_text)

        # 尝试提取JSON
        try:
            # 尝试查找JSON对象
            start = clean_text.find('{')
            if start != -1:
                # 使用JSONDecoder的raw_decode来解析
                decoder = json.JSONDecoder()
                data, _ = decoder.raw_decode(clean_text[start:])
                return self._build_intent(data, metadata)
        except (json.JSONDecodeError, ValueError):
            pass

        # 尝试解析整个响应为JSON
        try:
            data = json.loads(clean_text.strip())
            return self._build_intent(data, metadata)
        except json.JSONDecodeError:
            pass

        # 无法解析，返回未知意图
        return Intent(
            operation="unknown",
            confidence=0.0,
            ambiguity=["无法解析命令"],
            needs_clarification=True
        )

    def _build_intent(self, data: Dict, metadata: Optional[Dict] = None) -> Intent:
        """
        构建Intent对象

        Args:
            data: 解析出的数据字典
            metadata: 视频元数据

        Returns:
            Intent: Intent对象
        """
        operation = data.get("operation", "unknown")
        if operation not in self.OPERATIONS:
            operation = "unknown"

        confidence = float(data.get("confidence", 0.0))
        parameters = data.get("parameters", {})
        ambiguity = data.get("ambiguity", [])
        needs_clarification = bool(data.get("needs_clarification", False))

        # 解析相对时间参数
        if metadata and parameters:
            parameters = self._resolve_params(parameters, metadata)

        return Intent(
            operation=operation,
            confidence=confidence,
            parameters=parameters,
            ambiguity=ambiguity,
            needs_clarification=needs_clarification
        )

    def _resolve_params(self, parameters: Dict[str, Any], metadata: Dict) -> Dict[str, Any]:
        """
        解析相对时间参数

        Args:
            parameters: 原始参数
            metadata: 视频元数据

        Returns:
            Dict: 解析后的参数
        """
        resolved = parameters.copy()
        duration = metadata.get("duration", 0)

        # 解析相对时间
        for key in ["start", "end"]:
            if key in resolved:
                value = resolved[key]
                if isinstance(value, str):
                    resolved[key] = self._parse_time_string(value, duration)

        # 解析时长
        if "duration" in resolved and isinstance(resolved["duration"], str):
            dur = self._parse_time_string(resolved["duration"], duration)
            resolved["duration"] = dur
            # 如果只有duration没有end，计算end
            if "start" in resolved and "end" not in resolved:
                resolved["end"] = resolved["start"] + dur

        # 解析尺寸
        for size_key, size_val in self.SIZE_MAP.items():
            if "width" in resolved and resolved["width"] == size_key:
                resolved["width"], resolved["height"] = size_val
            if "height" in resolved and resolved["height"] == size_key:
                resolved["width"], resolved["height"] = size_val

        return resolved

    def _parse_time_string(self, time_str: str, duration: float) -> float:
        """
        解析时间字符串

        Args:
            time_str: 时间字符串（如 "first 10 seconds", "middle section"）
            duration: 视频总时长

        Returns:
            float: 时间值（秒）
        """
        time_str_lower = time_str.lower().strip()

        # 处理 "first N seconds/minutes"
        first_match = re.search(r'first\s+(\d+(?:\.\d+)?)\s*(seconds?|sec|s|minutes?|min)?', time_str_lower)
        if first_match:
            value = float(first_match.group(1))
            unit = first_match.group(2) or "seconds"
            if unit.startswith("minute"):
                value *= 60
            return 0.0  # first means start from 0

        # 处理 "last N seconds/minutes"
        last_match = re.search(r'last\s+(\d+(?:\.\d+)?)\s*(seconds?|sec|s|minutes?|min)?', time_str_lower)
        if last_match:
            value = float(last_match.group(1))
            unit = last_match.group(2) or "seconds"
            if unit.startswith("minute"):
                value *= 60
            return max(0, duration - value)

        # 处理 "middle section"
        if "middle" in time_str_lower or "center" in time_str_lower:
            return duration / 2

        # 处理 "from X to Y" 格式（已在JSON中解析）
        if re.match(r'^\d+\.?\d*$', time_str):
            return float(time_str)

        return 0.0

    def execute(self, intent: Intent, video_path: str, output_path: Optional[str] = None) -> ExecutionResult:
        """
        执行编辑操作

        Args:
            intent: 编辑意图
            video_path: 输入视频路径
            output_path: 输出路径（可选）

        Returns:
            ExecutionResult: 执行结果
        """
        if intent.needs_clarification:
            return ExecutionResult(
                success=False,
                error="命令需要进一步确认",
                warnings=intent.ambiguity
            )

        if intent.operation == "unknown":
            return ExecutionResult(
                success=False,
                error="无法识别的操作类型"
            )

        # 确定输出路径
        if not output_path:
            base, ext = os.path.splitext(video_path)
            output_path = f"{base}_edited{ext}"

        # 创建编辑器
        editor = VideoEditor(default_input_path=video_path)
        params = intent.parameters

        try:
            if intent.operation == "compound":
                return self._execute_compound(editor, video_path, output_path, params)

            elif intent.operation == "cut":
                start = params.get("start", 0.0)
                end = params.get("end", 0.0)
                editor.cut(start, end, output_path, video_path)

            elif intent.operation == "concatenate":
                clips = params.get("clips", [])
                if len(clips) < 2:
                    return ExecutionResult(
                        success=False,
                        error="拼接需要至少2个视频片段"
                    )
                editor.concatenate(clips, output_path)

            elif intent.operation == "convert":
                fmt = params.get("format", "mp4")
                base, _ = os.path.splitext(output_path)
                output_path = f"{base}.{fmt}"
                editor.convert(video_path, fmt, output_path)

            elif intent.operation == "resize":
                width = params.get("width", 1920)
                height = params.get("height", 1080)
                editor.resize(width, height, output_path, video_path)

            elif intent.operation == "crop":
                x = params.get("x", 0)
                y = params.get("y", 0)
                width = params.get("width", 0)
                height = params.get("height", 0)
                if width <= 0 or height <= 0:
                    return ExecutionResult(
                        success=False,
                        error="裁剪尺寸无效"
                    )
                editor.crop(x, y, width, height, output_path, video_path)

            elif intent.operation == "extract_audio":
                editor.extract_audio(output_path, video_path)

            elif intent.operation == "add_audio":
                audio_path = params.get("audio_path", "")
                if not audio_path:
                    return ExecutionResult(
                        success=False,
                        error="未指定音频文件路径"
                    )
                volume = params.get("volume", 1.0)
                editor.add_audio(audio_path, output_path, video_path, volume)

            else:
                return ExecutionResult(
                    success=False,
                    error=f"未知的操作类型: {intent.operation}"
                )

            return ExecutionResult(
                success=True,
                output_path=output_path
            )

        except Exception as e:
            return ExecutionResult(
                success=False,
                error=str(e)
            )

    def _execute_compound(
        self,
        editor: VideoEditor,
        video_path: str,
        output_path: str,
        params: Dict[str, Any]
    ) -> ExecutionResult:
        """
        执行复合操作（如"只保留开头和结尾"）

        Args:
            editor: VideoEditor实例
            video_path: 输入视频路径
            output_path: 输出文件路径
            params: 参数字典

        Returns:
            ExecutionResult: 执行结果
        """
        keep_parts = params.get("keep_parts", "head_and_tail")
        scene_keyword = params.get("scene_keyword")

        # 获取视频时长
        try:
            analyzer = VideoAnalyzer(video_path)
            metadata = analyzer.get_metadata()
            duration = metadata.duration
        except Exception as e:
            return ExecutionResult(success=False, error=f"获取视频信息失败: {e}")

        if duration <= 0:
            return ExecutionResult(success=False, error="视频时长无效")

        # 检测场景片段（如果指定了场景关键词）
        # 优先使用timeline中已匹配的片段
        segments = params.get("segments", [])
        if not segments and scene_keyword:
            segments = self._detect_scene_segments(video_path, scene_keyword)
            if not segments:
                return ExecutionResult(
                    success=False,
                    error=f"未检测到'{scene_keyword}'相关的场景片段",
                    warnings=["请尝试使用更具体的场景描述"]
                )

        # 根据keep_parts决定保留策略
        temp_dir = tempfile.mkdtemp(prefix="nl_editor_")
        temp_clips = []

        try:
            if keep_parts == "head_and_tail":
                # 保留开头和结尾
                if segments:
                    # 基于检测到的片段，只保留每个片段的开头和结尾
                    for seg in segments:
                        start = seg["start"]
                        end = seg["end"]
                        seg_duration = end - start

                        if seg_duration <= 1:
                            continue  # 片段太短，跳过

                        # 保留开头部分（取前30%或前3秒，较小者）
                        head_duration = min(seg_duration * 0.3, 3.0)
                        if head_duration > 0.5:
                            clip_path = os.path.join(temp_dir, f"head_{start:.0f}.mp4")
                            editor.cut(start, start + head_duration, clip_path, video_path)
                            temp_clips.append(clip_path)

                        # 保留结尾部分（取后30%或后3秒，较小者）
                        tail_duration = min(seg_duration * 0.3, 3.0)
                        if tail_duration > 0.5:
                            clip_path = os.path.join(temp_dir, f"tail_{start:.0f}.mp4")
                            editor.cut(end - tail_duration, end, clip_path, video_path)
                            temp_clips.append(clip_path)

                    # 如果没有检测到有效片段
                    if not temp_clips:
                        return ExecutionResult(
                            success=False,
                            error=f"检测到的'{scene_keyword}'片段过短，无法处理"
                        )
                else:
                    # 没有指定场景关键词时，对整个视频操作
                    # 保留开头5秒和结尾5秒
                    head_duration = min(5.0, duration * 0.1)
                    tail_duration = min(5.0, duration * 0.1)

                    if head_duration > 0.5:
                        clip_path = os.path.join(temp_dir, "head.mp4")
                        editor.cut(0, head_duration, clip_path, video_path)
                        temp_clips.append(clip_path)

                    if tail_duration > 0.5 and tail_duration < duration:
                        clip_path = os.path.join(temp_dir, "tail.mp4")
                        editor.cut(duration - tail_duration, duration, clip_path, video_path)
                        temp_clips.append(clip_path)

            elif keep_parts == "head_only":
                # 只保留开头
                if segments:
                    # 保留第一个片段的开头
                    if segments:
                        seg = segments[0]
                        start = seg["start"]
                        end = seg["end"]
                        seg_duration = end - start
                        head_duration = min(seg_duration * 0.3, 3.0)
                        if head_duration > 0.5:
                            clip_path = os.path.join(temp_dir, "head.mp4")
                            editor.cut(start, start + head_duration, clip_path, video_path)
                            temp_clips.append(clip_path)
                else:
                    head_duration = min(10.0, duration * 0.2)
                    clip_path = os.path.join(temp_dir, "head.mp4")
                    editor.cut(0, head_duration, clip_path, video_path)
                    temp_clips.append(clip_path)

            elif keep_parts == "tail_only":
                # 只保留结尾
                if segments:
                    if segments:
                        seg = segments[-1]
                        start = seg["start"]
                        end = seg["end"]
                        seg_duration = end - start
                        tail_duration = min(seg_duration * 0.3, 3.0)
                        if tail_duration > 0.5:
                            clip_path = os.path.join(temp_dir, "tail.mp4")
                            editor.cut(end - tail_duration, end, clip_path, video_path)
                            temp_clips.append(clip_path)
                else:
                    tail_duration = min(10.0, duration * 0.2)
                    clip_path = os.path.join(temp_dir, "tail.mp4")
                    editor.cut(duration - tail_duration, duration, clip_path, video_path)
                    temp_clips.append(clip_path)

            # 拼接保留的片段
            if len(temp_clips) == 0:
                return ExecutionResult(success=False, error="没有生成有效的视频片段")

            if len(temp_clips) == 1:
                # 只有一个片段，直接复制
                shutil.copy(temp_clips[0], output_path)
            else:
                # 多个片段，拼接
                editor.concatenate(temp_clips, output_path)

            return ExecutionResult(
                success=True,
                output_path=output_path,
                warnings=[f"处理了{len(temp_clips)}个片段"]
            )

        except Exception as e:
            return ExecutionResult(success=False, error=f"复合操作执行失败: {e}")
        finally:
            # 清理临时目录
            try:
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
            except Exception:
                pass

    def edit(self, nl_command: str, video_path: str, output_path: Optional[str] = None) -> ExecutionResult:
        """
        一键执行自然语言编辑

        Args:
            nl_command: 自然语言命令
            video_path: 输入视频路径
            output_path: 输出路径（可选）

        Returns:
            ExecutionResult: 执行结果
        """
        # 解析命令
        intent = self.parse(nl_command, video_path)

        # 执行操作
        return self.execute(intent, video_path, output_path)
