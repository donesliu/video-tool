"""
Analyzer Module Tests
视频分析器单元测试

测试 VideoAnalyzer 类的各项功能，包括：
- 视频元数据获取
- 视频质量分析
- 场景检测
- 关键帧提取
- 无效路径处理
"""

import unittest
import os
import json
import tempfile
import shutil
from unittest.mock import patch, MagicMock, mock_open

from core.analyzer import VideoAnalyzer, VideoMetadata, QualityReport, Scene


class TestVideoAnalyzer(unittest.TestCase):
    """VideoAnalyzer 单元测试"""

    def setUp(self):
        """测试前准备"""
        self.test_video_path = "test_data/sample.mp4"
        self.mock_ffprobe_output = {
            "streams": [
                {
                    "codec_type": "video",
                    "codec_name": "h264",
                    "width": 1920,
                    "height": 1080,
                    "r_frame_rate": "30/1",
                    "bit_rate": "5000000"
                },
                {
                    "codec_type": "audio",
                    "codec_name": "aac",
                    "bit_rate": "128000"
                }
            ],
            "format": {
                "duration": "120.5",
                "size": "75000000",
                "bit_rate": "5000000"
            }
        }

    @patch('core.analyzer.FFmpegWrapper')
    def test_get_metadata(self, mock_ffmpeg_wrapper):
        """测试获取视频元数据"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.get_video_info.return_value = self.mock_ffprobe_output
        mock_ffmpeg_wrapper.return_value = mock_instance

        # Mock os.path.exists and os.path.getsize
        with patch('os.path.exists', return_value=True), \
             patch('os.path.getsize', return_value=75000000):
            analyzer = VideoAnalyzer(self.test_video_path)
            metadata = analyzer.get_metadata()

        # Assertions
        self.assertIsInstance(metadata, VideoMetadata)
        self.assertEqual(metadata.duration, 120.5)
        self.assertEqual(metadata.width, 1920)
        self.assertEqual(metadata.height, 1080)
        self.assertEqual(metadata.fps, 30.0)
        self.assertEqual(metadata.codec, "h264")
        self.assertEqual(metadata.bitrate, 5000000)
        self.assertEqual(metadata.audio_codec, "aac")
        self.assertEqual(metadata.file_size, 75000000)

    @patch('core.analyzer.FFmpegWrapper')
    def test_analyze_quality(self, mock_ffmpeg_wrapper):
        """测试视频质量分析"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.get_video_info.return_value = self.mock_ffprobe_output
        mock_instance.extract_frames.return_value = []
        mock_ffmpeg_wrapper.return_value = mock_instance

        analyzer = VideoAnalyzer(self.test_video_path)

        # Mock tempfile.mkdtemp and shutil.rmtree
        with patch('tempfile.mkdtemp') as mock_temp, \
             patch('shutil.rmtree'), \
             patch('os.path.exists', return_value=True):

            mock_temp.return_value = tempfile.gettempdir()
            # Create empty temp directory
            temp_dir = tempfile.mkdtemp(prefix="video_analysis_")
            mock_instance.extract_frames.return_value = []

            quality_report = analyzer.analyze_quality()

            # Cleanup
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

        self.assertIsInstance(quality_report, QualityReport)
        self.assertGreaterEqual(quality_report.overall_score, 0.0)
        self.assertLessEqual(quality_report.overall_score, 1.0)

    @patch('core.analyzer.FFmpegWrapper')
    def test_detect_scenes(self, mock_ffmpeg_wrapper):
        """测试场景检测"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.get_video_info.return_value = self.mock_ffprobe_output
        mock_instance.extract_frames.return_value = []
        mock_ffmpeg_wrapper.return_value = mock_instance

        analyzer = VideoAnalyzer(self.test_video_path)

        with patch('tempfile.mkdtemp') as mock_temp, \
             patch('shutil.rmtree'), \
             patch('os.path.exists', return_value=True):

            mock_temp.return_value = tempfile.gettempdir()
            temp_dir = tempfile.mkdtemp(prefix="scene_detection_")

            scenes = analyzer.detect_scenes()

            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

        self.assertIsInstance(scenes, list)

    @patch('core.analyzer.FFmpegWrapper')
    def test_extract_keyframes(self, mock_ffmpeg_wrapper):
        """测试关键帧提取"""
        # Setup mock
        mock_instance = MagicMock()
        mock_instance.get_video_info.return_value = self.mock_ffprobe_output
        mock_instance.extract_frame.return_value = "/tmp/keyframe_0001.jpg"
        mock_ffmpeg_wrapper.return_value = mock_instance

        analyzer = VideoAnalyzer(self.test_video_path)

        with patch('tempfile.mkdtemp') as mock_temp, \
             patch('shutil.rmtree'), \
             patch('os.path.exists', return_value=True):

            mock_temp.return_value = tempfile.gettempdir()
            temp_dir = tempfile.mkdtemp(prefix="keyframes_")

            keyframes = analyzer.extract_keyframes(count=5)

            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)

        self.assertIsInstance(keyframes, list)

    @patch('core.analyzer.FFmpegWrapper')
    def test_invalid_video_path(self, mock_ffmpeg_wrapper):
        """测试无效视频路径处理"""
        # Setup mock to raise error on invalid path
        mock_instance = MagicMock()
        mock_instance.get_video_info.side_effect = RuntimeError("ffprobe failed: No such file")
        mock_ffmpeg_wrapper.return_value = mock_instance

        analyzer = VideoAnalyzer("invalid/path/video.mp4")

        # Should handle error gracefully and return default metadata
        with patch('os.path.exists', return_value=False):
            metadata = analyzer.get_metadata()

        self.assertIsInstance(metadata, VideoMetadata)
        self.assertEqual(metadata.duration, 0.0)
        self.assertEqual(metadata.width, 0)
        self.assertEqual(metadata.height, 0)

    def test_video_metadata_dataclass(self):
        """测试 VideoMetadata 数据类"""
        metadata = VideoMetadata(
            duration=100.0,
            width=1920,
            height=1080,
            fps=30.0,
            codec="h264",
            bitrate=5000000,
            audio_codec="aac",
            file_size=50000000
        )

        self.assertEqual(metadata.duration, 100.0)
        self.assertEqual(metadata.width, 1920)
        self.assertEqual(metadata.height, 1080)
        self.assertEqual(metadata.fps, 30.0)
        self.assertEqual(metadata.codec, "h264")
        self.assertEqual(metadata.bitrate, 5000000)
        self.assertEqual(metadata.audio_codec, "aac")
        self.assertEqual(metadata.file_size, 50000000)

    def test_quality_report_dataclass(self):
        """测试 QualityReport 数据类"""
        report = QualityReport(
            brightness=0.6,
            contrast=0.7,
            saturation=0.8,
            sharpness=0.5,
            noise_level=0.2,
            overall_score=0.75
        )

        self.assertEqual(report.brightness, 0.6)
        self.assertEqual(report.contrast, 0.7)
        self.assertEqual(report.saturation, 0.8)
        self.assertEqual(report.sharpness, 0.5)
        self.assertEqual(report.noise_level, 0.2)
        self.assertEqual(report.overall_score, 0.75)

    def test_scene_dataclass(self):
        """测试 Scene 数据类"""
        scene = Scene(
            start_time=0.0,
            end_time=10.5,
            scene_type="cut"
        )

        self.assertEqual(scene.start_time, 0.0)
        self.assertEqual(scene.end_time, 10.5)
        self.assertEqual(scene.scene_type, "cut")


if __name__ == "__main__":
    unittest.main()
