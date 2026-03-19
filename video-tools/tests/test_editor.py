"""
Editor Module Tests
视频剪辑模块单元测试

测试 VideoEditor 类的各项功能，包括：
- 视频剪切
- 视频拼接
- 格式转换
- 尺寸调整
- 视频裁剪
- 音频提取
- 音频添加
"""

import unittest
from unittest.mock import patch, MagicMock

from core.editor import VideoEditor, EditConfig


class TestVideoEditor(unittest.TestCase):
    """VideoEditor 单元测试"""

    def setUp(self):
        """测试前准备"""
        self.editor = VideoEditor()
        self.config = EditConfig()
        self.test_video_path = "test_data/sample.mp4"
        self.test_output_path = "test_data/output.mp4"

    @patch('core.editor.FFmpegWrapper')
    def test_cut_valid(self, mock_ffmpeg_wrapper):
        """测试正常剪切视频"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.cut_video.return_value = self.test_output_path
        mock_ffmpeg_wrapper.return_value = mock_instance

        editor = VideoEditor(default_input_path=self.test_video_path)
        result = editor.cut(start=0.0, end=10.0, output_path=self.test_output_path)

        self.assertEqual(result, self.test_output_path)
        mock_instance.cut_video.assert_called_once_with(
            self.test_video_path, 0.0, 10.0, self.test_output_path
        )

    def test_cut_invalid_time(self):
        """测试无效时间参数（start >= end）"""
        editor = VideoEditor(default_input_path=self.test_video_path)

        # Test case where start equals end
        with self.assertRaises(ValueError) as context:
            editor.cut(start=10.0, end=10.0, output_path=self.test_output_path)
        self.assertIn("结束时间必须大于开始时间", str(context.exception))

        # Test case where start is greater than end
        with self.assertRaises(ValueError) as context:
            editor.cut(start=20.0, end=10.0, output_path=self.test_output_path)
        self.assertIn("结束时间必须大于开始时间", str(context.exception))

        # Test case where start is negative
        with self.assertRaises(ValueError) as context:
            editor.cut(start=-5.0, end=10.0, output_path=self.test_output_path)
        self.assertIn("开始时间必须大于等于0", str(context.exception))

    @patch('core.editor.FFmpegWrapper')
    def test_concatenate_valid(self, mock_ffmpeg_wrapper):
        """测试正常拼接（至少2个片段）"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.concatenate_videos.return_value = self.test_output_path
        mock_ffmpeg_wrapper.return_value = mock_instance

        editor = VideoEditor()
        clips = ["clip1.mp4", "clip2.mp4", "clip3.mp4"]
        result = editor.concatenate(clips=clips, output_path=self.test_output_path)

        self.assertEqual(result, self.test_output_path)
        mock_instance.concatenate_videos.assert_called_once_with(
            clips, self.test_output_path
        )

    def test_concatenate_single_clip(self):
        """测试单个片段拼接（应报错）"""
        editor = VideoEditor()

        # Test with empty list
        with self.assertRaises(ValueError) as context:
            editor.concatenate(clips=[], output_path=self.test_output_path)
        self.assertIn("拼接需要至少2个视频片段", str(context.exception))

        # Test with single clip
        with self.assertRaises(ValueError) as context:
            editor.concatenate(clips=["single_clip.mp4"], output_path=self.test_output_path)
        self.assertIn("拼接需要至少2个视频片段", str(context.exception))

    @patch('core.editor.FFmpegWrapper')
    def test_convert(self, mock_ffmpeg_wrapper):
        """测试格式转换"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.convert_format.return_value = self.test_output_path
        mock_ffmpeg_wrapper.return_value = mock_instance

        editor = VideoEditor()
        result = editor.convert(
            input_path=self.test_video_path,
            output_format="avi",
            output_path=self.test_output_path
        )

        self.assertEqual(result, self.test_output_path)
        mock_instance.convert_format.assert_called_once()

    @patch('core.editor.FFmpegWrapper')
    def test_resize(self, mock_ffmpeg_wrapper):
        """测试调整尺寸"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.resize_video.return_value = self.test_output_path
        mock_ffmpeg_wrapper.return_value = mock_instance

        editor = VideoEditor(default_input_path=self.test_video_path)
        result = editor.resize(width=1280, height=720, output_path=self.test_output_path)

        self.assertEqual(result, self.test_output_path)
        mock_instance.resize_video.assert_called_once_with(
            self.test_video_path, 1280, 720, self.test_output_path
        )

    def test_resize_invalid_dimensions(self):
        """测试无效尺寸参数"""
        editor = VideoEditor(default_input_path=self.test_video_path)

        # Test invalid width
        with self.assertRaises(ValueError) as context:
            editor.resize(width=0, height=720, output_path=self.test_output_path)
        self.assertIn("宽度必须大于0", str(context.exception))

        # Test invalid height
        with self.assertRaises(ValueError) as context:
            editor.resize(width=1280, height=-1, output_path=self.test_output_path)
        self.assertIn("高度必须大于0", str(context.exception))

    @patch('core.editor.FFmpegWrapper')
    def test_crop(self, mock_ffmpeg_wrapper):
        """测试裁剪视频"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.crop_video.return_value = self.test_output_path
        mock_ffmpeg_wrapper.return_value = mock_instance

        editor = VideoEditor(default_input_path=self.test_video_path)
        result = editor.crop(
            x=0, y=0, width=1920, height=1080,
            output_path=self.test_output_path
        )

        self.assertEqual(result, self.test_output_path)
        mock_instance.crop_video.assert_called_once_with(
            self.test_video_path, 0, 0, 1920, 1080, self.test_output_path
        )

    def test_crop_invalid_params(self):
        """测试无效裁剪参数"""
        editor = VideoEditor(default_input_path=self.test_video_path)

        # Test negative x
        with self.assertRaises(ValueError) as context:
            editor.crop(x=-1, y=0, width=100, height=100, output_path=self.test_output_path)
        self.assertIn("X坐标必须大于等于0", str(context.exception))

        # Test negative y
        with self.assertRaises(ValueError) as context:
            editor.crop(x=0, y=-1, width=100, height=100, output_path=self.test_output_path)
        self.assertIn("Y坐标必须大于等于0", str(context.exception))

        # Test invalid width
        with self.assertRaises(ValueError) as context:
            editor.crop(x=0, y=0, width=0, height=100, output_path=self.test_output_path)
        self.assertIn("裁剪宽度必须大于0", str(context.exception))

        # Test invalid height
        with self.assertRaises(ValueError) as context:
            editor.crop(x=0, y=0, width=100, height=0, output_path=self.test_output_path)
        self.assertIn("裁剪高度必须大于0", str(context.exception))

    @patch('core.editor.FFmpegWrapper')
    def test_extract_audio(self, mock_ffmpeg_wrapper):
        """测试提取音频"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.extract_audio.return_value = "output_audio.aac"
        mock_ffmpeg_wrapper.return_value = mock_instance

        editor = VideoEditor(default_input_path=self.test_video_path)
        result = editor.extract_audio(output_path="output_audio.aac")

        self.assertEqual(result, "output_audio.aac")
        mock_instance.extract_audio.assert_called_once_with(
            self.test_video_path, "output_audio.aac"
        )

    @patch('core.editor.FFmpegWrapper')
    def test_add_audio(self, mock_ffmpeg_wrapper):
        """测试添加音频"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.add_audio.return_value = self.test_output_path
        mock_ffmpeg_wrapper.return_value = mock_instance

        editor = VideoEditor(default_input_path=self.test_video_path)
        result = editor.add_audio(
            audio_path="background_music.mp3",
            output_path=self.test_output_path,
            volume=0.8
        )

        self.assertEqual(result, self.test_output_path)
        mock_instance.add_audio.assert_called_once_with(
            self.test_video_path, "background_music.mp3", self.test_output_path, 0.8
        )

    def test_add_audio_invalid_volume(self):
        """测试无效音量参数"""
        editor = VideoEditor(default_input_path=self.test_video_path)

        with self.assertRaises(ValueError) as context:
            editor.add_audio(
                audio_path="background_music.mp3",
                output_path=self.test_output_path,
                volume=-0.5
            )
        self.assertIn("音量倍率必须大于等于0", str(context.exception))

    def test_get_input_path_no_input(self):
        """测试未指定输入路径且无默认路径时抛出异常"""
        editor = VideoEditor()

        with self.assertRaises(ValueError) as context:
            editor.cut(start=0.0, end=10.0, output_path=self.test_output_path)
        self.assertIn("未指定输入视频路径", str(context.exception))

    def test_edit_config_dataclass(self):
        """测试 EditConfig 数据类"""
        config = EditConfig(
            output_format="avi",
            video_codec="libx265",
            audio_codec="mp3",
            crf=20
        )

        self.assertEqual(config.output_format, "avi")
        self.assertEqual(config.video_codec, "libx265")
        self.assertEqual(config.audio_codec, "mp3")
        self.assertEqual(config.crf, 20)

    def test_default_edit_config(self):
        """测试默认 EditConfig"""
        config = EditConfig()

        self.assertEqual(config.output_format, "mp4")
        self.assertEqual(config.video_codec, "libx264")
        self.assertEqual(config.audio_codec, "aac")
        self.assertEqual(config.crf, 23)


if __name__ == "__main__":
    unittest.main()
