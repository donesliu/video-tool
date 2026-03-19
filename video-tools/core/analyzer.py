# Video Analyzer Module
# 视频分析器

import os
import subprocess
import json
import tempfile
import shutil
from typing import Dict, Any, List, Optional
from dataclasses import dataclass


@dataclass
class VideoMetadata:
    """视频元数据结构"""
    duration: float = 0.0
    width: int = 0
    height: int = 0
    fps: float = 0.0
    codec: str = ""
    bitrate: int = 0
    audio_codec: str = ""
    file_size: int = 0


@dataclass
class QualityReport:
    """质量分析报告"""
    brightness: float = 0.0
    contrast: float = 0.0
    saturation: float = 0.0
    sharpness: float = 0.0
    noise_level: float = 0.0
    overall_score: float = 0.0


@dataclass
class Scene:
    """场景结构"""
    start_time: float
    end_time: float
    scene_type: str  # "cut", "fade", "dissolve", etc.


class FFmpegWrapper:
    """FFmpeg封装类"""

    def __init__(self, ffmpeg_path: str = "ffmpeg", ffprobe_path: str = "ffprobe"):
        """
        初始化FFmpeg封装

        Args:
            ffmpeg_path: ffmpeg可执行文件路径
            ffprobe_path: ffprobe可执行文件路径
        """
        self.ffmpeg_path = ffmpeg_path
        self.ffprobe_path = ffprobe_path

    def probe(self, video_path: str) -> Dict[str, Any]:
        """
        探测视频信息（使用ffprobe）

        Args:
            video_path: 视频文件路径

        Returns:
            Dict: 包含视频信息的字典
        """
        cmd = [
            self.ffprobe_path,
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            video_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffprobe failed: {result.stderr}")
        return json.loads(result.stdout)

    def get_duration(self, video_path: str) -> float:
        """
        获取视频时长

        Args:
            video_path: 视频文件路径

        Returns:
            float: 时长（秒）
        """
        info = self.probe(video_path)
        format_info = info.get("format", {})
        return float(format_info.get("duration", 0))

    def extract_frame(self, video_path: str, timestamp: float, output_path: str) -> str:
        """
        提取单帧图片

        Args:
            video_path: 视频文件路径
            timestamp: 时间戳（秒）
            output_path: 输出图片路径

        Returns:
            str: 输出图片路径
        """
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-ss", str(timestamp),
            "-i", video_path,
            "-vframes", "1",
            "-q:v", "2",
            output_path
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode != 0:
            raise RuntimeError(f"ffmpeg extract frame failed: {result.stderr}")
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
        """
        os.makedirs(output_dir, exist_ok=True)
        output_paths = []
        for i, ts in enumerate(timestamps):
            output_path = os.path.join(output_dir, f"frame_{i:04d}.jpg")
            self.extract_frame(video_path, ts, output_path)
            output_paths.append(output_path)
        return output_paths

    def get_video_info(self, video_path: str) -> Dict[str, Any]:
        """
        获取视频详细信息

        Args:
            video_path: 视频文件路径

        Returns:
            Dict: 包含详细信息的字典
        """
        return self.probe(video_path)


class VideoAnalyzer:
    """视频分析器"""

    def __init__(self, video_path: str):
        """
        初始化视频分析器

        Args:
            video_path: 视频文件路径
        """
        self.video_path = video_path
        self.ffmpeg = FFmpegWrapper()

    def get_metadata(self) -> VideoMetadata:
        """
        获取视频元数据

        Returns:
            VideoMetadata: 包含视频基本信息的对象
        """
        info = self.ffmpeg.get_video_info(self.video_path)

        # 获取文件大小
        file_size = 0
        if os.path.exists(self.video_path):
            file_size = os.path.getsize(self.video_path)

        # 解析视频流信息
        width = 0
        height = 0
        fps = 0.0
        codec = ""
        bitrate = 0

        for stream in info.get("streams", []):
            if stream.get("codec_type") == "video":
                width = stream.get("width", 0)
                height = stream.get("height", 0)
                codec = stream.get("codec_name", "")

                # 解析帧率
                fps_str = stream.get("r_frame_rate", "0/1")
                if "/" in fps_str:
                    num, denom = fps_str.split("/")
                    fps = float(num) / float(denom) if float(denom) != 0 else 0.0

                # 获取码率
                if "bit_rate" in stream:
                    bitrate = int(stream["bit_rate"])
                break

        # 从format获取总码率
        format_info = info.get("format", {})
        if bitrate == 0 and "bit_rate" in format_info:
            bitrate = int(format_info["bit_rate"])

        # 获取音频编码
        audio_codec = ""
        for stream in info.get("streams", []):
            if stream.get("codec_type") == "audio":
                audio_codec = stream.get("codec_name", "")
                break

        # 获取时长
        duration = float(format_info.get("duration", 0))

        return VideoMetadata(
            duration=duration,
            width=width,
            height=height,
            fps=fps,
            codec=codec,
            bitrate=bitrate,
            audio_codec=audio_codec,
            file_size=file_size
        )

    def _analyze_frame_pixels(self, frame_path: str) -> Dict[str, float]:
        """
        分析单帧图片的像素统计信息

        Args:
            frame_path: 帧图片路径

        Returns:
            Dict: 包含亮度、对比度、饱和度、清晰度、噪点等级的字典
        """
        try:
            from PIL import Image
            import numpy as np
        except ImportError:
            # 如果没有PIL/numpy，返回默认值
            return {
                "brightness": 0.5,
                "contrast": 0.5,
                "saturation": 0.5,
                "sharpness": 0.5,
                "noise_level": 0.5
            }

        img = Image.open(frame_path)
        img_array = np.array(img, dtype=np.float32)

        # 归一化到 0-1
        if img_array.max() > 1.0:
            img_array = img_array / 255.0

        # 亮度：所有通道的平均值
        brightness = np.mean(img_array)

        # 对比度：标准差
        contrast = np.std(img_array)

        # 饱和度：计算色彩方差（简化）
        if len(img_array.shape) == 3 and img_array.shape[2] >= 3:
            r, g, b = img_array[:, :, 0], img_array[:, :, 1], img_array[:, :, 2]
            max_rgb = np.maximum(np.maximum(r, g), b)
            min_rgb = np.minimum(np.minimum(r, g), b)
            saturation = np.mean((max_rgb - min_rgb) / (max_rgb + 1e-8))
        else:
            saturation = 0.5

        # 清晰度：使用拉普拉斯算子计算梯度
        try:
            from scipy import ndimage
            if len(img_array.shape) == 3:
                gray = np.mean(img_array, axis=2)
            else:
                gray = img_array
            laplacian = ndimage.laplace(gray)
            sharpness = np.var(laplacian) / (np.var(gray) + 1e-8)
            sharpness = min(sharpness, 1.0)
        except ImportError:
            sharpness = 0.5

        # 噪点等级：高频成分的比例（简化）
        try:
            from scipy import signal
            if len(img_array.shape) == 3:
                gray = np.mean(img_array, axis=2)
            else:
                gray = img_array
            # 使用简单的均值滤波作为低频
            kernel = np.ones((5, 5)) / 25
            low_freq = signal.convolve2d(gray, kernel, mode='same')
            high_freq = np.abs(gray - low_freq)
            noise_level = np.mean(high_freq)
            noise_level = min(noise_level * 5, 1.0)
        except ImportError:
            noise_level = 0.5

        return {
            "brightness": brightness,
            "contrast": contrast,
            "saturation": saturation,
            "sharpness": sharpness,
            "noise_level": noise_level
        }

    def analyze_quality(self) -> QualityReport:
        """
        分析视频画面质量

        Returns:
            QualityReport: 包含质量分析结果的对象
        """
        metadata = self.get_metadata()
        duration = metadata.duration

        if duration <= 0:
            return QualityReport()

        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix="video_analysis_")

        try:
            # 采样帧（均匀分布在视频时间轴上）
            num_samples = 10
            if duration < num_samples:
                num_samples = max(int(duration), 1)

            timestamps = [duration * i / num_samples for i in range(num_samples)]

            # 提取帧
            frame_paths = self.ffmpeg.extract_frames(
                self.video_path, timestamps, temp_dir
            )

            # 分析每帧
            frame_metrics = []
            for frame_path in frame_paths:
                if os.path.exists(frame_path):
                    metrics = self._analyze_frame_pixels(frame_path)
                    frame_metrics.append(metrics)

            if not frame_metrics:
                return QualityReport()

            # 计算平均值
            avg_brightness = sum(m["brightness"] for m in frame_metrics) / len(frame_metrics)
            avg_contrast = sum(m["contrast"] for m in frame_metrics) / len(frame_metrics)
            avg_saturation = sum(m["saturation"] for m in frame_metrics) / len(frame_metrics)
            avg_sharpness = sum(m["sharpness"] for m in frame_metrics) / len(frame_metrics)
            avg_noise = sum(m["noise_level"] for m in frame_metrics) / len(frame_metrics)

            # 限制在 0-1 范围内
            brightness = max(0.0, min(avg_brightness, 1.0))
            contrast = max(0.0, min(avg_contrast * 2, 1.0))  # 放大对比度
            saturation = max(0.0, min(avg_saturation * 2, 1.0))  # 放大饱和度
            sharpness = max(0.0, min(avg_sharpness, 1.0))
            noise_level = max(0.0, min(avg_noise, 1.0))

            # 综合评分
            # 理想亮度约0.5，对比度、饱和度、清晰度越高越好，噪点越低越好
            brightness_score = 1.0 - abs(brightness - 0.5) * 2
            overall_score = (
                brightness_score * 0.2 +
                contrast * 0.25 +
                saturation * 0.2 +
                sharpness * 0.2 +
                (1.0 - noise_level) * 0.15
            )
            overall_score = max(0.0, min(overall_score, 1.0))

            return QualityReport(
                brightness=brightness,
                contrast=contrast,
                saturation=saturation,
                sharpness=sharpness,
                noise_level=noise_level,
                overall_score=overall_score
            )

        finally:
            # 清理临时文件
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

    def detect_scenes(self) -> List[Scene]:
        """
        检测视频场景切换

        Returns:
            List[Scene]: 场景列表
        """
        metadata = self.get_metadata()
        duration = metadata.duration

        if duration <= 0:
            return []

        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix="scene_detection_")

        try:
            # 使用更密的采样来检测场景切换
            num_samples = min(int(duration * 2), 100)  # 每秒最多2个采样
            if num_samples < 2:
                num_samples = 2

            timestamps = [duration * i / num_samples for i in range(num_samples)]

            # 提取帧
            frame_paths = self.ffmpeg.extract_frames(
                self.video_path, timestamps, temp_dir
            )

            # 计算帧间差异
            scenes = []
            try:
                from PIL import Image
                import numpy as np
            except ImportError:
                return []

            prev_frame = None
            scene_start = 0.0

            for i, frame_path in enumerate(frame_paths):
                if not os.path.exists(frame_path):
                    continue

                img = Image.open(frame_path)
                img_array = np.array(img, dtype=np.float32)

                if len(img_array.shape) == 3:
                    # 转换为灰度图
                    current_frame = np.mean(img_array, axis=2)
                else:
                    current_frame = img_array

                if prev_frame is not None:
                    # 计算帧间差异（均方误差）
                    diff = np.mean((current_frame - prev_frame) ** 2)

                    # 检测场景切换阈值
                    threshold = 0.05  # 可根据视频类型调整

                    if diff > threshold:
                        # 确定场景类型
                        scene_type = "cut"
                        if i > 1:
                            # 检查是否是淡入淡出（渐变）
                            if diff < 0.2:
                                scene_type = "fade"
                            else:
                                scene_type = "dissolve"

                        scenes.append(Scene(
                            start_time=scene_start,
                            end_time=timestamps[i],
                            scene_type=scene_type
                        ))
                        scene_start = timestamps[i]

                prev_frame = current_frame

            # 添加最后一个场景
            if timestamps:
                scenes.append(Scene(
                    start_time=scene_start,
                    end_time=duration,
                    scene_type="cut"
                ))

            return scenes

        finally:
            # 清理临时文件
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

    def extract_keyframes(self, count: int = 10) -> List[str]:
        """
        提取关键帧

        Args:
            count: 提取的关键帧数量

        Returns:
            List[str]: 关键帧图片路径列表
        """
        metadata = self.get_metadata()
        duration = metadata.duration

        if duration <= 0 or count <= 0:
            return []

        # 创建输出目录
        temp_dir = tempfile.mkdtemp(prefix="keyframes_")

        # 均匀采样时间点
        timestamps = [duration * i / count for i in range(count)]

        # 提取帧
        keyframe_paths = []
        for i, ts in enumerate(timestamps):
            output_path = os.path.join(temp_dir, f"keyframe_{i:04d}.jpg")
            self.ffmpeg.extract_frame(self.video_path, ts, output_path)
            if os.path.exists(output_path):
                keyframe_paths.append(output_path)

        return keyframe_paths
