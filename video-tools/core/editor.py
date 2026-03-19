# Video Editor Module
# 视频剪辑模块

from typing import List, Optional
from dataclasses import dataclass

from utils.ffmpeg import FFmpegWrapper


@dataclass
class EditConfig:
    """剪辑配置"""
    output_format: str = "mp4"
    video_codec: str = "libx264"
    audio_codec: str = "aac"
    crf: int = 23


class VideoEditor:
    """视频剪辑器"""

    def __init__(self, config: Optional[EditConfig] = None, default_input_path: Optional[str] = None):
        """
        初始化视频剪辑器

        Args:
            config: 剪辑配置，默认为标准配置
            default_input_path: 默认输入视频路径，当方法参数未指定时使用
        """
        self.config = config or EditConfig()
        self.ffmpeg = FFmpegWrapper()
        self.default_input_path = default_input_path

    def _get_input_path(self, input_path: Optional[str]) -> str:
        """
        获取有效的输入路径

        Args:
            input_path: 方法参数中的输入路径

        Returns:
            str: 有效的输入路径

        Raises:
            ValueError: 当没有有效的输入路径时
        """
        if input_path is not None:
            return input_path
        if self.default_input_path is not None:
            return self.default_input_path
        raise ValueError("未指定输入视频路径，请提供 input_path 或在初始化时设置 default_input_path")

    def cut(self, start: float, end: float, output_path: str, input_path: Optional[str] = None) -> str:
        """
        剪切视频片段

        Args:
            start: 开始时间（秒），必须大于等于0
            end: 结束时间（秒），必须大于start
            output_path: 输出文件路径
            input_path: 输入文件路径，若未指定则使用实例化时的默认路径

        Returns:
            str: 输出文件路径

        Raises:
            ValueError: 时间参数无效时
        """
        if start < 0:
            raise ValueError(f"开始时间必须大于等于0，当前值: {start}")
        if end <= start:
            raise ValueError(f"结束时间必须大于开始时间，start={start}, end={end}")

        actual_input_path = self._get_input_path(input_path)
        return self.ffmpeg.cut_video(actual_input_path, start, end, output_path)

    def concatenate(self, clips: List[str], output_path: str) -> str:
        """
        拼接多个视频片段

        Args:
            clips: 视频片段路径列表，至少需要2个片段
            output_path: 输出文件路径

        Returns:
            str: 输出文件路径

        Raises:
            ValueError: 片段列表为空或不足时
        """
        if not clips or len(clips) < 2:
            raise ValueError("拼接需要至少2个视频片段，当前片段数量: {}".format(len(clips) if clips else 0))

        return self.ffmpeg.concatenate_videos(clips, output_path)

    def convert(self, input_path: str, output_format: str, output_path: str) -> str:
        """
        转换视频格式

        Args:
            input_path: 输入文件路径
            output_format: 目标格式（如 'mp4', 'avi', 'mkv'）
            output_path: 输出文件路径

        Returns:
            str: 输出文件路径
        """
        if not output_format:
            raise ValueError("输出格式不能为空")

        codec = self.config.video_codec if output_format == "mp4" else None
        return self.ffmpeg.convert_format(input_path, output_path, codec=codec)

    def resize(self, width: int, height: int, output_path: str, input_path: Optional[str] = None) -> str:
        """
        调整视频尺寸

        Args:
            width: 目标宽度，必须大于0
            height: 目标高度，必须大于0
            output_path: 输出文件路径
            input_path: 输入文件路径，若未指定则使用实例化时的默认路径

        Returns:
            str: 输出文件路径

        Raises:
            ValueError: 尺寸参数无效时
        """
        if width <= 0:
            raise ValueError(f"宽度必须大于0，当前值: {width}")
        if height <= 0:
            raise ValueError(f"高度必须大于0，当前值: {height}")

        actual_input_path = self._get_input_path(input_path)
        return self.ffmpeg.resize_video(actual_input_path, width, height, output_path)

    def crop(self, x: int, y: int, width: int, height: int,
             output_path: str, input_path: Optional[str] = None) -> str:
        """
        裁剪视频画面

        Args:
            x: 裁剪区域左上角X坐标，必须大于等于0
            y: 裁剪区域左上角Y坐标，必须大于等于0
            width: 裁剪区域宽度，必须大于0
            height: 裁剪区域高度，必须大于0
            output_path: 输出文件路径
            input_path: 输入文件路径，若未指定则使用实例化时的默认路径

        Returns:
            str: 输出文件路径

        Raises:
            ValueError: 裁剪参数无效时
        """
        if x < 0:
            raise ValueError(f"X坐标必须大于等于0，当前值: {x}")
        if y < 0:
            raise ValueError(f"Y坐标必须大于等于0，当前值: {y}")
        if width <= 0:
            raise ValueError(f"裁剪宽度必须大于0，当前值: {width}")
        if height <= 0:
            raise ValueError(f"裁剪高度必须大于0，当前值: {height}")

        actual_input_path = self._get_input_path(input_path)
        return self.ffmpeg.crop_video(actual_input_path, x, y, width, height, output_path)

    def extract_audio(self, output_path: str, input_path: Optional[str] = None) -> str:
        """
        提取音频

        Args:
            output_path: 输出音频文件路径
            input_path: 输入文件路径，若未指定则使用实例化时的默认路径

        Returns:
            str: 输出文件路径
        """
        actual_input_path = self._get_input_path(input_path)
        return self.ffmpeg.extract_audio(actual_input_path, output_path)

    def add_audio(self, audio_path: str, output_path: str,
                  input_path: Optional[str] = None, volume: float = 1.0) -> str:
        """
        添加音频

        Args:
            audio_path: 音频文件路径
            output_path: 输出文件路径
            input_path: 视频文件路径，若未指定则使用实例化时的默认路径
            volume: 音量倍率，默认为1.0，0.5为半音量，2.0为两倍音量

        Returns:
            str: 输出文件路径

        Raises:
            ValueError: 音量参数无效时
        """
        if volume < 0:
            raise ValueError(f"音量倍率必须大于等于0，当前值: {volume}")

        actual_input_path = self._get_input_path(input_path)
        return self.ffmpeg.add_audio(actual_input_path, audio_path, output_path, volume)
