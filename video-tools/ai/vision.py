# Vision Analyzer Module
# AI视觉分析模块

import os
import base64
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime

from anthropic import Anthropic, APIError, APITimeoutError
from PIL import Image


@dataclass
class FrameAnalysis:
    """单帧分析结果"""
    frame_number: int = 0
    timestamp: float = 0.0
    description: str = ""
    quality_score: float = 0.0
    issues: List[str] = None

    def __post_init__(self):
        if self.issues is None:
            self.issues = []


@dataclass
class VideoAnalysis:
    """视频整体分析结果"""
    total_frames: int = 0
    frame_analyses: List[FrameAnalysis] = None
    summary: str = ""
    overall_quality: float = 0.0

    def __post_init__(self):
        if self.frame_analyses is None:
            self.frame_analyses = []


@dataclass
class Suggestion:
    """修改建议"""
    category: str  # "edit", "quality", "content", etc.
    priority: str  # "high", "medium", "low"
    title: str = ""
    description: str = ""
    timestamp_start: Optional[float] = None
    timestamp_end: Optional[float] = None


@dataclass
class SceneSegment:
    """视频场景片段"""
    start_time: float
    end_time: float
    description: str = ""
    confidence: float = 0.0
    keywords: List[str] = None

    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []


@dataclass
class TimelineSegment:
    """视频时间线片段"""
    start_time: float
    end_time: float
    description: str  # "骑车穿过街道"
    scene_type: str = ""  # "outdoor", "indoor", "action", "dialog", etc.
    keywords: List[str] = None

    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []

    def to_text(self) -> str:
        """转换为可读文本"""
        start_str = self._format_time(self.start_time)
        end_str = self._format_time(self.end_time)
        return f"[{start_str}-{end_str}] {self.description}"

    @staticmethod
    def _format_time(seconds: float) -> str:
        """格式化时间"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}:{secs:02d}"


@dataclass
class VideoTimeline:
    """视频时间线"""
    total_duration: float
    segments: List[TimelineSegment] = None
    summary: str = ""
    generated_at: str = ""

    def __post_init__(self):
        if self.segments is None:
            self.segments = []
        if not self.generated_at:
            from datetime import datetime
            self.generated_at = datetime.now().isoformat()

    def to_text(self) -> str:
        """转换为可读文本"""
        lines = [f"视频时间线 (总时长: {self._format_duration()}):", ""]
        for seg in self.segments:
            lines.append(f"  {seg.to_text()}")
        if self.summary:
            lines.append("")
            lines.append(f"概要: {self.summary}")
        return "\n".join(lines)

    def find_by_keyword(self, keyword: str) -> List[TimelineSegment]:
        """根据关键词查找匹配的片段"""
        keyword_lower = keyword.lower()
        matches = []
        for seg in self.segments:
            # 检查描述
            if keyword_lower in seg.description.lower():
                matches.append(seg)
                continue
            # 检查关键词
            for kw in seg.keywords:
                if keyword_lower in kw.lower():
                    matches.append(seg)
                    break
        return matches

    def _format_duration(self) -> str:
        """格式化时长"""
        minutes = int(self.total_duration // 60)
        seconds = int(self.total_duration % 60)
        return f"{minutes}分{seconds}秒"


class VisionAnalyzer:
    """AI视觉分析器

    使用Claude API对视频帧和图片进行AI视觉分析。
    支持单帧分析、视频批量分析、场景描述和问题检测。
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化视觉分析器

        Args:
            api_key: API密钥，若未指定则从环境变量CLAUDE_API_KEY获取
        """
        self.api_key = api_key or os.environ.get("CLAUDE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key未提供。请设置CLAUDE_API_KEY环境变量或在初始化时传入api_key参数。"
            )
        self._client: Optional[Anthropic] = None

    @property
    def client(self) -> Anthropic:
        """延迟初始化Anthropic客户端"""
        if self._client is None:
            self._client = Anthropic(api_key=self.api_key)
        return self._client

    def _read_image_as_base64(self, image_path: str) -> str:
        """
        读取图片并转换为base64编码

        Args:
            image_path: 图片文件路径

        Returns:
            str: base64编码的图片数据（不含data URI前缀）
        """
        path = Path(image_path)
        if not path.exists():
            raise FileNotFoundError(f"图片文件不存在: {image_path}")

        # 根据文件扩展名确定media_type
        ext = path.suffix.lower()
        media_type_map = {
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.gif': 'image/gif',
            '.webp': 'image/webp',
        }
        media_type = media_type_map.get(ext, 'image/jpeg')

        with open(image_path, 'rb') as f:
            image_data = f.read()

        return base64.b64encode(image_data).decode('utf-8')

    def _call_claude(
        self,
        image_base64: str,
        prompt: str,
        timeout: float = 30.0
    ) -> str:
        """
        调用Claude API分析图片

        Args:
            image_base64: base64编码的图片数据
            prompt: 给Claude的提示词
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
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": image_base64
                                }
                            },
                            {"type": "text", "text": prompt}
                        ]
                    }
                ]
            )
            return response.content[0].text
        except APITimeoutError:
            raise TimeoutError(f"Claude API调用超时（{timeout}秒）")
        except APIError as e:
            raise RuntimeError(f"Claude API调用失败: {e}")

    def analyze_frame(self, frame_path: str) -> FrameAnalysis:
        """
        分析单帧画面

        Args:
            frame_path: 帧图片路径

        Returns:
            FrameAnalysis: 包含描述、质量评分和问题列表的分析结果
        """
        image_base64 = self._read_image_as_base64(frame_path)

        prompt = """请分析这张图片，详细描述：
1. 图片的主要内容场景
2. 图片质量（清晰度、亮度、对比度、色彩等），评分0-100
3. 存在的问题（如有），如模糊、过曝、欠曝、噪点等

请用JSON格式返回，格式如下：
{
    "description": "场景描述",
    "quality_score": 85,
    "issues": ["问题1", "问题2"] 或 空列表[]
}"""

        try:
            response_text = self._call_claude(image_base64, prompt)
            return self._parse_frame_response(response_text)
        except Exception as e:
            # 发生错误时返回包含错误的默认结果
            return FrameAnalysis(
                description=f"分析失败: {str(e)}",
                quality_score=0.0,
                issues=[str(e)]
            )

    def _parse_frame_response(self, response_text: str) -> FrameAnalysis:
        """
        解析Claude返回的单帧分析结果

        Args:
            response_text: Claude返回的原始文本

        Returns:
            FrameAnalysis: 解析后的分析结果
        """
        import json
        import re

        # 尝试提取JSON
        json_match = re.search(r'\{[^{}]*\}', response_text, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group())
                return FrameAnalysis(
                    description=data.get('description', ''),
                    quality_score=float(data.get('quality_score', 0)),
                    issues=data.get('issues', [])
                )
            except (json.JSONDecodeError, ValueError):
                pass

        # 尝试解析整个响应为JSON
        try:
            # 移除可能的markdown代码块标记
            clean_text = re.sub(r'```json\s*', '', response_text)
            clean_text = re.sub(r'```\s*', '', clean_text)
            data = json.loads(clean_text.strip())
            return FrameAnalysis(
                description=data.get('description', response_text),
                quality_score=float(data.get('quality_score', 0)),
                issues=data.get('issues', [])
            )
        except json.JSONDecodeError:
            # 无法解析JSON，返回原始文本作为描述
            return FrameAnalysis(
                description=response_text.strip(),
                quality_score=0.0,
                issues=[]
            )

    def analyze_video(
        self,
        video_path: str,
        interval: float = 5.0,
        max_frames: int = 50
    ) -> VideoAnalysis:
        """
        分析整个视频

        使用VideoAnalyzer提取关键帧，然后对每帧进行AI分析。

        Args:
            video_path: 视频文件路径
            interval: 采样间隔（秒），默认5秒
            max_frames: 最大分析帧数，默认50

        Returns:
            VideoAnalysis: 视频分析结果，包含各帧分析和整体摘要
        """
        from core.analyzer import VideoAnalyzer

        if not os.path.exists(video_path):
            raise FileNotFoundError(f"视频文件不存在: {video_path}")

        # 创建临时目录存储帧
        temp_dir = Path(video_path).parent / ".vision_temp"
        temp_dir.mkdir(exist_ok=True)

        try:
            # 使用VideoAnalyzer提取帧
            analyzer = VideoAnalyzer(video_path)
            metadata = analyzer.get_metadata()
            duration = metadata.duration if metadata else 0.0

            # 计算要提取的帧
            if duration > 0:
                timestamps = []
                current_time = 0.0
                frame_number = 0
                while current_time < duration and frame_number < max_frames:
                    timestamps.append((frame_number, current_time))
                    current_time += interval
                    frame_number += 1
            else:
                # 如果无法获取时长，使用关键帧
                keyframes = analyzer.extract_keyframes(count=max_frames)
                timestamps = [(i, 0.0) for i in range(len(keyframes))]

            # 提取并分析每帧
            frame_analyses: List[FrameAnalysis] = []
            overall_quality_sum = 0.0

            for frame_num, timestamp in timestamps:
                # 提取单帧
                frame_path = temp_dir / f"frame_{frame_num:04d}.jpg"
                self._extract_frame(video_path, timestamp, str(frame_path))

                if frame_path.exists():
                    # 分析帧
                    analysis = self.analyze_frame(str(frame_path))
                    analysis.frame_number = frame_num
                    analysis.timestamp = timestamp
                    frame_analyses.append(analysis)
                    overall_quality_sum += analysis.quality_score

                    # 清理临时帧文件
                    try:
                        frame_path.unlink()
                    except OSError:
                        pass

            # 计算整体质量
            overall_quality = (
                overall_quality_sum / len(frame_analyses)
                if frame_analyses else 0.0
            )

            # 生成摘要
            summary = self._generate_summary(frame_analyses)

            return VideoAnalysis(
                total_frames=len(frame_analyses),
                frame_analyses=frame_analyses,
                summary=summary,
                overall_quality=overall_quality
            )

        finally:
            # 清理临时目录
            try:
                if temp_dir.exists():
                    for f in temp_dir.iterdir():
                        f.unlink()
                    temp_dir.rmdir()
            except OSError:
                pass

    def _extract_frame(
        self,
        video_path: str,
        timestamp: float,
        output_path: str
    ) -> bool:
        """
        从视频中提取指定时间的帧

        Args:
            video_path: 视频文件路径
            timestamp: 时间戳（秒）
            output_path: 输出图片路径

        Returns:
            bool: 是否成功提取
        """
        import subprocess

        cmd = [
            'ffmpeg', '-y', '-ss', str(timestamp),
            '-i', video_path,
            '-vframes', '1',
            '-q:v', '2',
            output_path
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, OSError):
            return False

    def _generate_summary(self, frame_analyses: List[FrameAnalysis]) -> str:
        """
        根据帧分析结果生成视频摘要

        Args:
            frame_analyses: 各帧分析结果列表

        Returns:
            str: 视频内容摘要
        """
        if not frame_analyses:
            return "未能获取有效分析结果"

        total_quality = sum(f.quality_score for f in frame_analyses)
        avg_quality = total_quality / len(frame_analyses)

        # 收集所有问题
        all_issues = []
        for frame in frame_analyses:
            all_issues.extend(frame.issues)

        # 统计问题类型
        issue_counts: Dict[str, int] = {}
        for issue in all_issues:
            # 简化问题描述
            key = issue.lower().strip()
            if '模糊' in issue or 'blur' in key:
                issue_counts['模糊'] = issue_counts.get('模糊', 0) + 1
            elif '过曝' in issue or 'overexposed' in key:
                issue_counts['过曝'] = issue_counts.get('过曝', 0) + 1
            elif '欠曝' in issue or 'underexposed' in key:
                issue_counts['欠曝'] = issue_counts.get('欠曝', 0) + 1
            elif '噪点' in issue or 'noise' in key:
                issue_counts['噪点'] = issue_counts.get('噪点', 0) + 1
            else:
                issue_counts['其他'] = issue_counts.get('其他', 0) + 1

        # 生成摘要文本
        summary_parts = [
            f"视频共分析 {len(frame_analyses)} 帧，",
            f"平均质量评分 {avg_quality:.1f}/100。",
        ]

        if issue_counts:
            issues_text = "、".join(
                f"{issue}({count}处)"
                for issue, count in sorted(
                    issue_counts.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
            )
            summary_parts.append(f"发现的问题：{issues_text}。")
        else:
            summary_parts.append("未发现明显质量问题。")

        return "".join(summary_parts)

    def generate_suggestions(self, analysis: VideoAnalysis) -> List[Suggestion]:
        """
        基于分析结果生成修改建议

        Args:
            analysis: 视频分析结果

        Returns:
            List[Suggestion]: 具体的修改建议列表
        """
        suggestions: List[Suggestion] = []

        if not analysis.frame_analyses:
            return suggestions

        # 分析质量分布
        low_quality_frames = [
            f for f in analysis.frame_analyses
            if f.quality_score < 60
        ]

        # 分析问题类型
        issue_categories: Dict[str, List[FrameAnalysis]] = {
            'quality': [],
            'content': [],
            'edit': []
        }

        for frame in analysis.frame_analyses:
            if frame.quality_score < 50:
                issue_categories['quality'].append(frame)

        # 生成质量建议
        if issue_categories['quality']:
            suggestion = Suggestion(
                category='quality',
                priority='high',
                title='存在低质量帧',
                description=(
                    f"发现 {len(issue_categories['quality'])} 帧质量较低，"
                    "建议检查拍摄条件或进行降噪处理"
                ),
                timestamp_start=issue_categories['quality'][0].timestamp,
                timestamp_end=issue_categories['quality'][-1].timestamp
            )
            suggestions.append(suggestion)

        # 基于整体质量生成建议
        if analysis.overall_quality < 50:
            suggestions.append(Suggestion(
                category='quality',
                priority='high',
                title='整体画质偏低',
                description=(
                    f"视频整体质量评分仅为 {analysis.overall_quality:.1f}，"
                    "建议改善拍摄环境光线或提升拍摄设备设置"
                )
            ))
        elif analysis.overall_quality < 70:
            suggestions.append(Suggestion(
                category='quality',
                priority='medium',
                title='画质有提升空间',
                description=(
                    f"视频整体质量评分 {analysis.overall_quality:.1f}，"
                    "可考虑后期调色和锐化处理"
                )
            ))

        # 分析帧间变化生成编辑建议
        if len(analysis.frame_analyses) >= 3:
            descriptions = [f.description for f in analysis.frame_analyses[:5]]
            if len(set(descriptions)) == len(descriptions):
                suggestions.append(Suggestion(
                    category='content',
                    priority='low',
                    title='场景内容丰富',
                    description='视频前几帧场景变化较大，建议检查是否需要稳定处理'
                ))

        # 按优先级排序
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        suggestions.sort(key=lambda s: priority_order.get(s.priority, 2))

        return suggestions

    def describe_scene(
        self,
        frame_path: str,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        用自然语言描述场景

        调用Claude API对图片进行详细描述。

        Args:
            frame_path: 帧图片路径
            context: 可选的上下文信息（如视频内容描述、拍摄场景等）

        Returns:
            str: 图片的场景描述文本
        """
        image_base64 = self._read_image_as_base64(frame_path)

        # 构建提示词
        context_prompt = ""
        if context:
            if 'video_title' in context:
                context_prompt += f"视频标题：{context['video_title']}。"
            if 'scene_type' in context:
                context_prompt += f"场景类型：{context['scene_type']}。"
            if 'additional_info' in context:
                context_prompt += f"附加信息：{context['additional_info']}。"

        prompt = f"""请详细描述这张图片的内容，包括：
1. 场景的主要元素和主体
2. 场景的氛围和色调
3. 人物动作、表情和数量（如有）
4. 环境细节和背景信息
5. 画面构图特点

{context_prompt}
请用流畅自然的语言进行描述，长度适中，突出重点细节。"""

        try:
            return self._call_claude(image_base64, prompt)
        except Exception as e:
            return f"场景描述生成失败: {str(e)}"

    def find_matching_segments(
        self,
        video_path: str,
        description: str,
        interval: float = 5.0,
        max_segments: int = 20
    ) -> List[SceneSegment]:
        """
        根据描述查找视频中匹配的场景片段

        使用AI分析视频的多个时间点，找出与描述匹配的场景段。

        Args:
            video_path: 视频文件路径
            description: 场景描述关键词，如"骑车"、"室内"、"对话"
            interval: 采样间隔（秒），默认5秒
            max_segments: 最大返回片段数，默认20

        Returns:
            List[SceneSegment]: 匹配的场景片段列表
        """
        from core.analyzer import VideoAnalyzer

        if not os.path.exists(video_path):
            raise FileNotFoundError(f"视频文件不存在: {video_path}")

        # 创建临时目录存储帧
        temp_dir = Path(video_path).parent / ".vision_temp"
        temp_dir.mkdir(exist_ok=True)

        try:
            analyzer = VideoAnalyzer(video_path)
            metadata = analyzer.get_metadata()
            duration = metadata.duration if metadata else 0.0

            if duration <= 0:
                return []

            # 计算采样时间点
            timestamps = []
            current_time = 0.0
            while current_time < duration:
                timestamps.append(current_time)
                current_time += interval

            # 分析每帧并收集描述
            frame_infos: List[Dict[str, Any]] = []
            for ts in timestamps:
                frame_path = temp_dir / f"segment_{int(ts):04d}.jpg"
                if self._extract_frame(video_path, ts, str(frame_path)):
                    if frame_path.exists():
                        analysis = self.analyze_frame(str(frame_path))
                        frame_infos.append({
                            "timestamp": ts,
                            "description": analysis.description.lower(),
                            "score": analysis.quality_score
                        })
                        try:
                            frame_path.unlink()
                        except OSError:
                            pass

            # 使用Claude API进行语义分组和匹配
            matching_segments = self._cluster_and_match(
                frame_infos, duration, description, max_segments
            )

            return matching_segments

        finally:
            # 清理临时目录
            try:
                if temp_dir.exists():
                    for f in temp_dir.iterdir():
                        f.unlink()
                    temp_dir.rmdir()
            except OSError:
                pass

    def _cluster_and_match(
        self,
        frame_infos: List[Dict[str, Any]],
        duration: float,
        description: str,
        max_segments: int
    ) -> List[SceneSegment]:
        """
        使用AI对帧进行语义聚类和匹配

        Args:
            frame_infos: 帧信息列表
            duration: 视频总时长
            description: 目标描述关键词
            max_segments: 最大片段数

        Returns:
            List[SceneSegment]: 匹配的场景片段
        """
        if not frame_infos:
            return []

        # 构建帧描述列表供Claude分析
        frame_list = "\n".join([
            f"- {i}: {info['description']} (at {info['timestamp']:.1f}s)"
            for i, info in enumerate(frame_infos)
        ])

        prompt = f"""分析以下视频帧描述，找出与关键词"{description}"匹配的场景段。

视频帧分析结果：
{frame_list}

请返回一个JSON数组，表示连续匹配的场景段。每个场景段需要：
- start_time: 开始时间（秒）
- end_time: 结束时间（秒）
- description: 场景描述
- confidence: 匹配置信度（0-1）
- keywords: 匹配到的关键词列表

要求：
1. 只返回与"{description}"相关的场景段
2. 合并连续的匹配帧为单个场景段
3. 场景段之间有不匹配帧时应分割
4. 返回最多{max_segments}个片段

返回JSON数组格式：[{{"start_time": 0, "end_time": 10, "description": "...", "confidence": 0.9, "keywords": ["骑车"]}}]

只返回JSON，不要有其他文字。"""

        try:
            response_text = self._call_claude_text(prompt)
            return self._parse_segments_response(response_text, duration)
        except Exception:
            # 回退：简单字符串匹配
            return self._simple_keyword_match(frame_infos, duration, description)

    def _call_claude_text(self, prompt: str, timeout: float = 60.0) -> str:
        """
        调用Claude API（纯文本模式）

        Args:
            prompt: 提示词
            timeout: 超时时间

        Returns:
            str: Claude的响应文本
        """
        try:
            response = self.client.messages.create(
                model="claude-opus-4-6",
                max_tokens=2048,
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

    def _parse_segments_response(self, response_text: str, duration: float) -> List[SceneSegment]:
        """
        解析场景片段响应

        Args:
            response_text: Claude返回的文本
            duration: 视频总时长

        Returns:
            List[SceneSegment]: 场景片段列表
        """
        import json
        import re

        segments = []

        try:
            # 尝试提取JSON数组
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                for item in data:
                    start = float(item.get("start_time", 0))
                    end = float(item.get("end_time", start + 5))
                    # 确保end不超过视频时长
                    end = min(end, duration)
                    if end > start:
                        segments.append(SceneSegment(
                            start_time=start,
                            end_time=end,
                            description=item.get("description", ""),
                            confidence=float(item.get("confidence", 0.5)),
                            keywords=item.get("keywords", [])
                        ))
        except (json.JSONDecodeError, ValueError):
            pass

        return segments

    def _simple_keyword_match(
        self,
        frame_infos: List[Dict[str, Any]],
        duration: float,
        description: str
    ) -> List[SceneSegment]:
        """
        简单的关键词匹配（回退方案）

        Args:
            frame_infos: 帧信息列表
            duration: 视频总时长
            description: 目标描述关键词

        Returns:
            List[SceneSegment]: 场景片段列表
        """
        desc_lower = description.lower()
        segments = []
        current_segment = None
        interval = 5.0  # 假设5秒间隔

        for i, info in enumerate(frame_infos):
            if desc_lower in info["description"]:
                start_time = info["timestamp"]
                end_time = min(start_time + interval, duration)

                if current_segment and abs(current_segment.end_time - start_time) < interval:
                    # 扩展当前片段
                    current_segment.end_time = end_time
                else:
                    # 开始新片段
                    if current_segment:
                        segments.append(current_segment)
                    current_segment = SceneSegment(
                        start_time=start_time,
                        end_time=end_time,
                        description=info["description"],
                        confidence=0.7,
                        keywords=[description]
                    )
            else:
                if current_segment:
                    segments.append(current_segment)
                    current_segment = None

        if current_segment:
            segments.append(current_segment)

        return segments


class VideoDescriber:
    """AI视频描述器

    使用Claude API连续观看视频并生成时间线描述。
    支持生成视频叙事、提取关键事件、识别场景类型。
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        初始化视频描述器

        Args:
            api_key: API密钥，若未指定则从环境变量CLAUDE_API_KEY获取
        """
        self.api_key = api_key or os.environ.get("CLAUDE_API_KEY")
        if not self.api_key:
            raise ValueError(
                "API key未提供。请设置CLAUDE_API_KEY环境变量或在初始化时传入api_key参数。"
            )
        self._client: Optional[Anthropic] = None

    @property
    def client(self) -> Anthropic:
        """延迟初始化Anthropic客户端"""
        if self._client is None:
            self._client = Anthropic(api_key=self.api_key)
        return self._client

    def describe_video(
        self,
        video_path: str,
        interval: float = 3.0,
        max_frames: int = 60
    ) -> VideoTimeline:
        """
        描述视频并生成时间线

        使用AI分析视频的多个时间点，生成连续的视频叙事描述。

        Args:
            video_path: 视频文件路径
            interval: 采样间隔（秒），默认3秒
            max_frames: 最大采样帧数，默认60

        Returns:
            VideoTimeline: 视频时间线描述
        """
        from core.analyzer import VideoAnalyzer

        if not os.path.exists(video_path):
            raise FileNotFoundError(f"视频文件不存在: {video_path}")

        # 创建临时目录存储帧
        temp_dir = Path(video_path).parent / ".vision_temp"
        temp_dir.mkdir(exist_ok=True)

        try:
            analyzer = VideoAnalyzer(video_path)
            metadata = analyzer.get_metadata()
            duration = metadata.duration if metadata else 0.0

            if duration <= 0:
                return VideoTimeline(total_duration=0.0)

            # 计算采样时间点
            timestamps = []
            current_time = 0.0
            while current_time < duration and len(timestamps) < max_frames:
                timestamps.append(current_time)
                current_time += interval

            # 提取并描述每帧
            frame_descriptions = []
            for ts in timestamps:
                frame_path = temp_dir / f"frame_{int(ts):04d}.jpg"
                if self._extract_frame(video_path, ts, str(frame_path)):
                    if frame_path.exists():
                        desc = self._describe_frame(str(frame_path), ts, duration)
                        frame_descriptions.append(desc)
                        try:
                            frame_path.unlink()
                        except OSError:
                            pass

            # 使用AI生成时间线
            timeline = self._generate_timeline(frame_descriptions, duration)

            return timeline

        finally:
            # 清理临时目录
            try:
                if temp_dir.exists():
                    for f in temp_dir.iterdir():
                        f.unlink()
                    temp_dir.rmdir()
            except OSError:
                pass

    def _extract_frame(self, video_path: str, timestamp: float, output_path: str) -> bool:
        """
        从视频中提取指定时间的帧

        Args:
            video_path: 视频文件路径
            timestamp: 时间戳（秒）
            output_path: 输出图片路径

        Returns:
            bool: 是否成功提取
        """
        import subprocess

        cmd = [
            'ffmpeg', '-y', '-ss', str(timestamp),
            '-i', video_path,
            '-vframes', '1',
            '-q:v', '2',
            output_path
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, OSError):
            return False

    def _describe_frame(self, frame_path: str, timestamp: float, total_duration: float) -> Dict[str, Any]:
        """
        描述单帧画面

        Args:
            frame_path: 帧图片路径
            timestamp: 时间戳
            total_duration: 视频总时长

        Returns:
            Dict: 包含timestamp和description的字典
        """
        try:
            from PIL import Image
            import base64

            # 读取图片
            with open(frame_path, 'rb') as f:
                image_data = f.read()
            image_base64 = base64.b64encode(image_data).decode('utf-8')

            # 获取文件扩展名确定media_type
            ext = Path(frame_path).suffix.lower()
            media_type = 'image/jpeg' if ext in ['.jpg', '.jpeg'] else 'image/png'

            # 计算进度百分比
            progress = (timestamp / total_duration * 100) if total_duration > 0 else 0

            prompt = f"""这是一个视频在 {timestamp:.1f}秒 时刻的截图（视频总长 {total_duration:.1f}秒，进度 {progress:.1f}%）。

请用简洁的语言描述这个画面，包括：
1. 主要场景/环境（室内/室外、具体地点等）
2. 主要人物或物体（如果有）
3. 主要动作或状态
4. 场景类型标签（outdoor/indoor/action/dialog/static/travel等）

只返回描述，不要有其他内容。用中文回复。"""

            response = self.client.messages.create(
                model="claude-opus-4-6",
                max_tokens=256,
                timeout=30.0,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": media_type,
                                    "data": image_base64
                                }
                            },
                            {"type": "text", "text": prompt}
                        ]
                    }
                ]
            )

            description = response.content[0].text.strip()

            # 简单提取关键词
            keywords = self._extract_keywords(description)

            return {
                "timestamp": timestamp,
                "description": description,
                "keywords": keywords
            }

        except Exception as e:
            return {
                "timestamp": timestamp,
                "description": f"描述失败: {str(e)}",
                "keywords": []
            }

    def _extract_keywords(self, description: str) -> List[str]:
        """从描述中提取关键词"""
        # 常见场景类型
        scene_types = [
            "indoor", "outdoor", "indoors", "outdoors",
            "action", "dialog", "static", "travel",
            "city", "nature", "street", "room", "office",
            "car", "bike", "walking", "running", "sitting"
        ]

        keywords = []
        desc_lower = description.lower()

        for st in scene_types:
            if st in desc_lower:
                keywords.append(st)

        # 提取中文关键词（简单方法）
        import re
        chinese_words = re.findall(r'[\u4e00-\u9fff]+', description)
        keywords.extend(chinese_words[:5])  # 最多5个中文词

        return list(set(keywords))

    def _generate_timeline(self, frame_descriptions: List[Dict[str, Any]], duration: float) -> VideoTimeline:
        """
        使用AI将帧描述合成为时间线

        Args:
            frame_descriptions: 帧描述列表
            duration: 视频总时长

        Returns:
            VideoTimeline: 视频时间线
        """
        if not frame_descriptions:
            return VideoTimeline(total_duration=duration)

        # 构建帧描述列表
        frames_text = "\n".join([
            f"- {fd['timestamp']:.1f}s: {fd['description']}"
            for fd in frame_descriptions
        ])

        prompt = f"""分析以下视频帧描述，生成一个连贯的视频时间线叙事。

视频帧分析（按时间顺序）：
{frames_text}

请生成JSON格式的时间线，每个时间线片段包含：
- start_time: 开始时间（秒）
- end_time: 结束时间（秒）
- description: 该时间段的描述（中文，简洁，10-20字）
- scene_type: 场景类型（outdoor/indoor/action/dialog/static/travel等）
- keywords: 关键词列表

要求：
1. 合并相似的连续帧为单个时间段
2. 每个时间段长度建议5-15秒
3. scene_type使用英文标签
4. keywords包含场景中的关键元素

返回JSON数组格式：
[{{"start_time": 0, "end_time": 15, "description": "骑车穿过城市街道", "scene_type": "travel", "keywords": ["骑车", "街道", "城市"]}}]

只返回JSON，不要有其他文字。"""

        try:
            response = self.client.messages.create(
                model="claude-opus-4-6",
                max_tokens=2048,
                timeout=60.0,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )

            response_text = response.content[0].text
            segments = self._parse_timeline_response(response_text, duration)

            # 生成摘要
            summary = self._generate_summary(segments)

            return VideoTimeline(
                total_duration=duration,
                segments=segments,
                summary=summary
            )

        except Exception as e:
            # 回退：简单分组
            segments = self._simple_grouping(frame_descriptions, duration)
            return VideoTimeline(
                total_duration=duration,
                segments=segments,
                summary="（自动生成的简单时间线）"
            )

    def _parse_timeline_response(self, response_text: str, duration: float) -> List[TimelineSegment]:
        """解析时间线响应"""
        import json
        import re

        segments = []

        try:
            json_match = re.search(r'\[.*\]', response_text, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                for item in data:
                    start = float(item.get("start_time", 0))
                    end = float(item.get("end_time", start + 5))
                    end = min(end, duration)

                    if end > start:
                        segments.append(TimelineSegment(
                            start_time=start,
                            end_time=end,
                            description=item.get("description", ""),
                            scene_type=item.get("scene_type", ""),
                            keywords=item.get("keywords", [])
                        ))
        except (json.JSONDecodeError, ValueError):
            pass

        return segments

    def _simple_grouping(self, frame_descriptions: List[Dict[str, Any]], duration: float) -> List[TimelineSegment]:
        """简单的帧分组（回退方案）"""
        if not frame_descriptions:
            return []

        segments = []
        current_segment = None
        interval = 3.0

        for fd in frame_descriptions:
            if current_segment is None:
                current_segment = TimelineSegment(
                    start_time=fd["timestamp"],
                    end_time=min(fd["timestamp"] + interval, duration),
                    description=fd["description"],
                    scene_type="",
                    keywords=fd.get("keywords", [])
                )
            elif abs(current_segment.end_time - fd["timestamp"]) < interval * 1.5:
                # 扩展当前片段
                current_segment.end_time = min(fd["timestamp"] + interval, duration)
            else:
                # 保存当前片段，开始新片段
                segments.append(current_segment)
                current_segment = TimelineSegment(
                    start_time=fd["timestamp"],
                    end_time=min(fd["timestamp"] + interval, duration),
                    description=fd["description"],
                    scene_type="",
                    keywords=fd.get("keywords", [])
                )

        if current_segment:
            segments.append(current_segment)

        return segments

    def _generate_summary(self, segments: List[TimelineSegment]) -> str:
        """生成视频摘要"""
        if not segments:
            return "未能生成有效描述"

        # 统计场景类型
        scene_types = {}
        for seg in segments:
            if seg.scene_type:
                scene_types[seg.scene_type] = scene_types.get(seg.scene_type, 0) + 1

        # 找出最常见的场景
        if scene_types:
            most_common = max(scene_types.items(), key=lambda x: x[1])
            type_map = {
                "outdoor": "户外",
                "indoor": "室内",
                "action": "动作",
                "dialog": "对话",
                "static": "静止",
                "travel": "旅行/移动"
            }
            scene_name = type_map.get(most_common[0], most_common[0])
            return f"视频主要场景为{scene_name}，共{len(segments)}个片段"
        else:
            return f"视频共{len(segments)}个片段"
