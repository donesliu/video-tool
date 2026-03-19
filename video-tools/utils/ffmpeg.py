# FFmpeg Wrapper Module
# FFmpeg封装工具

import json
import os
import subprocess
import re
from typing import List, Dict, Any, Optional


class FFmpegError(Exception):
    """FFmpeg操作异常"""
    pass


class FFmpegWrapper:
    """FFmpeg命令行工具封装类"""

    def __init__(self, ffmpeg_path: str = "ffmpeg", ffprobe_path: str = "ffprobe", timeout: int = 300):
        """
        初始化FFmpeg封装

        Args:
            ffmpeg_path: ffmpeg可执行文件路径
            ffprobe_path: ffprobe可执行文件路径
            timeout: 命令执行超时时间（秒）
        """
        self.ffmpeg_path = ffmpeg_path
        self.ffprobe_path = ffprobe_path
        self.timeout = timeout

    def _run_command(self, cmd: List[str], capture_output: bool = True) -> subprocess.CompletedProcess:
        """
        执行命令的通用方法

        Args:
            cmd: 命令列表
            capture_output: 是否捕获输出

        Returns:
            CompletedProcess对象

        Raises:
            FFmpegError: 命令执行失败时抛出
        """
        try:
            result = subprocess.run(
                cmd,
                capture_output=capture_output,
                text=True,
                timeout=self.timeout
            )
            if result.returncode != 0:
                error_msg = result.stderr.strip() if result.stderr else "Unknown error"
                raise FFmpegError(f"Command failed: {' '.join(cmd)}\nError: {error_msg}")
            return result
        except subprocess.TimeoutExpired:
            raise FFmpegError(f"Command timed out after {self.timeout} seconds: {' '.join(cmd)}")
        except FileNotFoundError:
            raise FFmpegError(f"Executable not found: {cmd[0]}")
        except Exception as e:
            raise FFmpegError(f"Command execution error: {str(e)}")

    def _run_ffmpeg(self, cmd: List[str]) -> None:
        """
        执行FFmpeg命令（不捕获输出，用于实时显示进度）

        Args:
            cmd: 命令列表

        Raises:
            FFmpegError: 命令执行失败时抛出
        """
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            stderr_output = []

            # 读取stderr以实时显示进度
            while True:
                line = process.stderr.readline()
                if not line and process.poll() is not None:
                    break
                if line:
                    stderr_output.append(line)
                    # 检测进度信息
                    if "time=" in line:
                        print(f"\r[FFmpeg] {line.strip()}", end="", flush=True)

            process.wait()

            if process.returncode != 0:
                stderr_text = "".join(stderr_output)
                raise FFmpegError(f"FFmpeg failed: {stderr_text}")

            print()  # 换行

        except subprocess.TimeoutExpired:
            process.kill()
            raise FFmpegError(f"FFmpeg command timed out after {self.timeout} seconds")
        except Exception as e:
            raise FFmpegError(f"FFmpeg execution error: {str(e)}")

    def probe(self, video_path: str) -> Dict[str, Any]:
        """
        探测视频信息（使用ffprobe）

        Args:
            video_path: 视频文件路径

        Returns:
            Dict: 包含视频信息的字典

        Raises:
            FFmpegError: 探测失败时抛出
        """
        cmd = [
            self.ffprobe_path,
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            video_path
        ]

        result = self._run_command(cmd)
        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            raise FFmpegError(f"Failed to parse ffprobe output: {result.stdout}")

    def get_duration(self, video_path: str) -> float:
        """
        获取视频时长

        Args:
            video_path: 视频文件路径

        Returns:
            float: 时长（秒）

        Raises:
            FFmpegError: 获取时长失败时抛出
        """
        info = self.probe(video_path)
        try:
            duration = float(info["format"]["duration"])
            print(f"[FFmpeg] Video duration: {duration} seconds")
            return duration
        except (KeyError, ValueError):
            raise FFmpegError(f"Could not extract duration from video: {video_path}")

    def extract_frame(self, video_path: str, timestamp: float, output_path: str) -> str:
        """
        提取单帧图片

        Args:
            video_path: 视频文件路径
            timestamp: 时间戳（秒）
            output_path: 输出图片路径

        Returns:
            str: 输出图片路径

        Raises:
            FFmpegError: 提取失败时抛出
        """
        cmd = [
            self.ffmpeg_path,
            "-y",  # 覆盖输出文件
            "-ss", str(timestamp),
            "-i", video_path,
            "-vframes", "1",
            "-q:v", "2",  # 输出质量
            output_path
        ]

        print(f"[FFmpeg] Extracting frame at {timestamp}s to {output_path}")
        self._run_ffmpeg(cmd)
        print(f"[FFmpeg] Frame extracted: {output_path}")
        return output_path

    def extract_frames(self, video_path: str, timestamps: List[float], output_dir: str) -> List[str]:
        """
        提取多帧图片

        Args:
            video_path: 视频文件路径
            timestamps: 时间戳列表
            output_dir: 输出目录

        Returns:
            List[str]: 输出的图片路径列表

        Raises:
            FFmpegError: 提取失败时抛出
        """
        os.makedirs(output_dir, exist_ok=True)

        output_paths = []
        base_name = os.path.splitext(os.path.basename(video_path))[0]

        for i, timestamp in enumerate(timestamps):
            output_path = os.path.join(output_dir, f"{base_name}_frame_{i:04d}.jpg")
            cmd = [
                self.ffmpeg_path,
                "-y",
                "-ss", str(timestamp),
                "-i", video_path,
                "-vframes", "1",
                "-q:v", "2",
                output_path
            ]

            print(f"[FFmpeg] Extracting frame {i+1}/{len(timestamps)} at {timestamp}s")
            self._run_ffmpeg(cmd)
            output_paths.append(output_path)

        print(f"[FFmpeg] Extracted {len(output_paths)} frames to {output_dir}")
        return output_paths

    def cut_video(self, video_path: str, start: float, end: float, output_path: str) -> str:
        """
        剪切视频片段

        Args:
            video_path: 视频文件路径
            start: 开始时间（秒）
            end: 结束时间（秒）
            output_path: 输出文件路径

        Returns:
            str: 输出文件路径

        Raises:
            FFmpegError: 剪切失败时抛出
        """
        duration = end - start
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-ss", str(start),
            "-i", video_path,
            "-t", str(duration),
            "-c", "copy",  # 快速剪切，不重新编码
            output_path
        ]

        print(f"[FFmpeg] Cutting video from {start}s to {end}s ({duration}s)")
        self._run_ffmpeg(cmd)
        print(f"[FFmpeg] Video cut saved: {output_path}")
        return output_path

    def concatenate_videos(self, video_paths: List[str], output_path: str) -> str:
        """
        拼接视频

        Args:
            video_paths: 视频文件路径列表
            output_path: 输出文件路径

        Returns:
            str: 输出文件路径

        Raises:
            FFmpegError: 拼接失败时抛出
        """
        if not video_paths:
            raise FFmpegError("No video paths provided")

        # 创建临时文件列表
        list_file = output_path + ".list.txt"
        with open(list_file, "w", encoding="utf-8") as f:
            for path in video_paths:
                # 处理Windows路径问题
                path = path.replace("\\", "/")
                f.write(f"file '{path}'\n")

        cmd = [
            self.ffmpeg_path,
            "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", list_file,
            "-c", "copy",
            output_path
        ]

        print(f"[FFmpeg] Concatenating {len(video_paths)} videos")
        self._run_ffmpeg(cmd)

        # 清理临时文件
        os.remove(list_file)

        print(f"[FFmpeg] Videos concatenated: {output_path}")
        return output_path

    def convert_format(self, input_path: str, output_path: str,
                       codec: Optional[str] = None,
                       bitrate: Optional[str] = None) -> str:
        """
        转换视频格式

        Args:
            input_path: 输入文件路径
            output_path: 输出文件路径
            codec: 视频编码（如 'libx264', 'libx265', 'vp9'）
            bitrate: 码率（如 '1M', '500k'）

        Returns:
            str: 输出文件路径

        Raises:
            FFmpegError: 转换失败时抛出
        """
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", input_path,
        ]

        if codec:
            cmd.extend(["-c:v", codec])

        if bitrate:
            cmd.extend(["-b:v", bitrate])

        cmd.append(output_path)

        codec_str = codec if codec else "native"
        bitrate_str = f", bitrate: {bitrate}" if bitrate else ""
        print(f"[FFmpeg] Converting {input_path} to {output_path} (codec: {codec_str}{bitrate_str})")
        self._run_ffmpeg(cmd)
        print(f"[FFmpeg] Conversion complete: {output_path}")
        return output_path

    def extract_audio(self, video_path: str, output_path: str) -> str:
        """
        提取音频

        Args:
            video_path: 视频文件路径
            output_path: 输出音频路径

        Returns:
            str: 输出音频路径

        Raises:
            FFmpegError: 提取失败时抛出
        """
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", video_path,
            "-vn",  # 不处理视频
            "-c:a", "copy",  # 直接复制音频流
            output_path
        ]

        print(f"[FFmpeg] Extracting audio from {video_path} to {output_path}")
        self._run_ffmpeg(cmd)
        print(f"[FFmpeg] Audio extracted: {output_path}")
        return output_path

    def add_audio(self, video_path: str, audio_path: str, output_path: str,
                  volume: float = 1.0) -> str:
        """
        添加音频到视频

        Args:
            video_path: 视频文件路径
            audio_path: 音频文件路径
            output_path: 输出文件路径
            volume: 音量倍率（1.0为原始音量）

        Returns:
            str: 输出文件路径

        Raises:
            FFmpegError: 添加音频失败时抛出
        """
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", video_path,
            "-i", audio_path,
        ]

        if volume != 1.0:
            cmd.extend(["-filter:a", f"volume={volume}"])

        cmd.extend([
            "-c:v", "copy",  # 保持视频不变
            "-shortest",  # 以短的一方为准
            output_path
        ])

        print(f"[FFmpeg] Adding audio {audio_path} to video (volume: {volume}x)")
        self._run_ffmpeg(cmd)
        print(f"[FFmpeg] Audio added: {output_path}")
        return output_path

    def resize_video(self, video_path: str, width: int, height: int, output_path: str) -> str:
        """
        调整视频尺寸

        Args:
            video_path: 视频文件路径
            width: 目标宽度
            height: 目标高度
            output_path: 输出文件路径

        Returns:
            str: 输出文件路径

        Raises:
            FFmpegError: 调整失败时抛出
        """
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", video_path,
            "-vf", f"scale={width}:{height}",
            "-c:a", "copy",
            output_path
        ]

        print(f"[FFmpeg] Resizing video to {width}x{height}")
        self._run_ffmpeg(cmd)
        print(f"[FFmpeg] Video resized: {output_path}")
        return output_path

    def crop_video(self, video_path: str, x: int, y: int, width: int, height: int,
                   output_path: str) -> str:
        """
        裁剪视频

        Args:
            video_path: 视频文件路径
            x: 左上角X坐标
            y: 左上角Y坐标
            width: 裁剪宽度
            height: 裁剪高度
            output_path: 输出文件路径

        Returns:
            str: 输出文件路径

        Raises:
            FFmpegError: 裁剪失败时抛出
        """
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-i", video_path,
            "-vf", f"crop={width}:{height}:{x}:{y}",
            "-c:a", "copy",
            output_path
        ]

        print(f"[FFmpeg] Cropping video at ({x},{y}) with size {width}x{height}")
        self._run_ffmpeg(cmd)
        print(f"[FFmpeg] Video cropped: {output_path}")
        return output_path

    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """
        获取视频详细信息

        Args:
            video_path: 视频文件路径

        Returns:
            Dict: 包含详细信息的字典，包括:
                - duration: 时长（秒）
                - width: 视频宽度
                - height: 视频高度
                - fps: 帧率
                - codec: 视频编码
                - bitrate: 码率
                - audio_codec: 音频编码
                - audio_bitrate: 音频码率
                - file_size: 文件大小（字节）
                - format: 容器格式

        Raises:
            FFmpegError: 获取信息失败时抛出
        """
        info = self.probe(video_path)

        video_stream = None
        audio_stream = None
        for stream in info.get("streams", []):
            if stream.get("codec_type") == "video" and video_stream is None:
                video_stream = stream
            elif stream.get("codec_type") == "audio" and audio_stream is None:
                audio_stream = stream

        format_info = info.get("format", {})

        # 解析帧率
        fps = 0.0
        if video_stream:
            fps_str = video_stream.get("r_frame_rate", "0/1")
            try:
                num, denom = fps_str.split("/")
                fps = int(num) / int(denom) if int(denom) != 0 else 0
            except (ValueError, ZeroDivisionError):
                fps = 0

        result = {
            "duration": float(format_info.get("duration", 0)),
            "file_size": int(format_info.get("size", 0)),
            "format": format_info.get("format_name", "unknown"),
            "bitrate": int(format_info.get("bit_rate", 0)),
        }

        if video_stream:
            result.update({
                "width": int(video_stream.get("width", 0)),
                "height": int(video_stream.get("height", 0)),
                "fps": fps,
                "codec": video_stream.get("codec_name", "unknown"),
                "pixel_format": video_stream.get("pix_fmt", "unknown"),
            })

        if audio_stream:
            result.update({
                "audio_codec": audio_stream.get("codec_name", "unknown"),
                "audio_bitrate": int(audio_stream.get("bit_rate", 0)) if audio_stream.get("bit_rate") else None,
                "audio_sample_rate": audio_stream.get("sample_rate", "unknown"),
                "audio_channels": audio_stream.get("channels", 0),
            })

        print(f"[FFmpeg] Video info: {width}x{height} @ {fps:.2f}fps, duration: {result['duration']:.2f}s")
        return result
