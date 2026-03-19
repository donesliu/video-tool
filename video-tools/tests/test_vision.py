"""
Vision Analyzer Module Tests
AI视觉分析模块单元测试

测试 VisionAnalyzer 类的各项功能，包括：
- API key 初始化
- 单帧分析
- 视频分析
- 建议生成
- 场景描述
"""

import os
import unittest
import tempfile
from unittest.mock import patch, MagicMock
from pathlib import Path

from ai.vision import VisionAnalyzer, FrameAnalysis, VideoAnalysis, Suggestion


class TestVisionAnalyzer(unittest.TestCase):
    """VisionAnalyzer 单元测试"""

    def setUp(self):
        """测试前准备"""
        self.api_key = "test_api_key_12345"
        self.test_image_path = "test_data/test_frame.jpg"
        self.test_video_path = "test_data/test_video.mp4"

    def test_init_with_api_key(self):
        """测试API key初始化"""
        analyzer = VisionAnalyzer(api_key=self.api_key)

        self.assertEqual(analyzer.api_key, self.api_key)

    @patch.dict(os.environ, {}, clear=True)
    def test_init_without_api_key(self):
        """测试无API key时抛出异常"""
        # Remove CLAUDE_API_KEY from environment
        env_without_key = os.environ.copy()
        if 'CLAUDE_API_KEY' in env_without_key:
            del env_without_key['CLAUDE_API_KEY']

        with patch.dict(os.environ, env_without_key, clear=True):
            with self.assertRaises(ValueError) as context:
                VisionAnalyzer()

            self.assertIn("API key未提供", str(context.exception))

    def test_init_with_env_variable(self):
        """测试从环境变量获取API key"""
        test_key = "env_api_key_67890"

        with patch.dict(os.environ, {'CLAUDE_API_KEY': test_key}):
            analyzer = VisionAnalyzer()

            self.assertEqual(analyzer.api_key, test_key)

    @patch.object(VisionAnalyzer, '_call_claude')
    @patch.object(VisionAnalyzer, '_read_image_as_base64')
    def test_analyze_frame(self, mock_read_base64, mock_call_claude):
        """测试单帧分析（mock Claude API）"""
        # Setup mocks
        mock_read_base64.return_value = "mock_base64_data"
        mock_call_claude.return_value = '{"description": "测试场景", "quality_score": 85, "issues": ["轻微模糊"]}'

        analyzer = VisionAnalyzer(api_key=self.api_key)

        # Create a temporary test image
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
            temp_path = f.name

        try:
            # Create a minimal valid image file for PIL to open
            from PIL import Image
            img = Image.new('RGB', (100, 100), color='red')
            img.save(temp_path)

            result = analyzer.analyze_frame(temp_path)

            self.assertIsInstance(result, FrameAnalysis)
            self.assertEqual(result.description, "测试场景")
            self.assertEqual(result.quality_score, 85)
            self.assertIn("轻微模糊", result.issues)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    @patch.object(VisionAnalyzer, '_call_claude')
    @patch.object(VisionAnalyzer, '_read_image_as_base64')
    def test_analyze_frame_parse_error(self, mock_read_base64, mock_call_claude):
        """测试帧分析JSON解析失败时的处理"""
        mock_read_base64.return_value = "mock_base64_data"
        # Return non-JSON response
        mock_call_claude.return_value = "这是一段无法解析为JSON的纯文本描述"

        analyzer = VisionAnalyzer(api_key=self.api_key)

        # Create a temporary test image
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
            temp_path = f.name

        try:
            from PIL import Image
            img = Image.new('RGB', (100, 100), color='red')
            img.save(temp_path)

            result = analyzer.analyze_frame(temp_path)

            self.assertIsInstance(result, FrameAnalysis)
            self.assertEqual(result.description, "这是一段无法解析为JSON的纯文本描述")
            self.assertEqual(result.quality_score, 0.0)
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    @patch('core.analyzer.VideoAnalyzer')
    @patch.object(VisionAnalyzer, '_extract_frame')
    @patch.object(VisionAnalyzer, 'analyze_frame')
    def test_analyze_video(self, mock_analyze_frame, mock_extract_frame, mock_video_analyzer):
        """测试视频分析（mock相关调用）"""
        # Setup mocks
        mock_metadata = MagicMock()
        mock_metadata.duration = 10.0
        mock_analyzer_instance = MagicMock()
        mock_analyzer_instance.get_metadata.return_value = mock_metadata
        mock_video_analyzer.return_value = mock_analyzer_instance

        mock_extract_frame.return_value = True

        mock_frame_analysis = FrameAnalysis(
            frame_number=0,
            timestamp=0.0,
            description="测试帧",
            quality_score=80.0,
            issues=[]
        )
        mock_analyze_frame.return_value = mock_frame_analysis

        analyzer = VisionAnalyzer(api_key=self.api_key)

        # Create a temporary video file
        with tempfile.NamedTemporaryFile(suffix='.mp4', delete=False) as f:
            temp_video_path = f.name

        try:
            # Create temp directory structure
            temp_dir = Path(temp_video_path).parent / ".vision_temp"
            temp_dir.mkdir(exist_ok=True)

            result = analyzer.analyze_video(temp_video_path, interval=5.0, max_frames=10)

            self.assertIsInstance(result, VideoAnalysis)
            self.assertIsInstance(result.frame_analyses, list)
            self.assertIsInstance(result.summary, str)
            self.assertGreaterEqual(result.overall_quality, 0.0)

            # Cleanup temp dir
            try:
                if temp_dir.exists():
                    for f in temp_dir.iterdir():
                        f.unlink()
                    temp_dir.rmdir()
            except OSError:
                pass
        finally:
            if os.path.exists(temp_video_path):
                os.remove(temp_video_path)

    @patch.object(VisionAnalyzer, '_extract_frame')
    def test_analyze_video_file_not_found(self, mock_extract_frame):
        """测试视频文件不存在时抛出异常"""
        analyzer = VisionAnalyzer(api_key=self.api_key)

        with self.assertRaises(FileNotFoundError) as context:
            analyzer.analyze_video("nonexistent/video.mp4")

        self.assertIn("视频文件不存在", str(context.exception))

    def test_generate_suggestions(self):
        """测试建议生成"""
        analyzer = VisionAnalyzer(api_key=self.api_key)

        # Create mock VideoAnalysis with low quality frames
        frame_analyses = [
            FrameAnalysis(frame_number=0, timestamp=0.0, description="场景1", quality_score=45.0, issues=["模糊"]),
            FrameAnalysis(frame_number=1, timestamp=5.0, description="场景2", quality_score=40.0, issues=["过曝"]),
            FrameAnalysis(frame_number=2, timestamp=10.0, description="场景3", quality_score=55.0, issues=[]),
        ]

        analysis = VideoAnalysis(
            total_frames=3,
            frame_analyses=frame_analyses,
            summary="测试摘要",
            overall_quality=46.67
        )

        suggestions = analyzer.generate_suggestions(analysis)

        self.assertIsInstance(suggestions, list)
        self.assertGreater(len(suggestions), 0)

        # Check suggestion structure
        for suggestion in suggestions:
            self.assertIsInstance(suggestion, Suggestion)
            self.assertIn(suggestion.category, ['quality', 'content', 'edit'])
            self.assertIn(suggestion.priority, ['high', 'medium', 'low'])

    def test_generate_suggestions_high_quality(self):
        """测试高质量视频的建议生成"""
        analyzer = VisionAnalyzer(api_key=self.api_key)

        frame_analyses = [
            FrameAnalysis(frame_number=0, timestamp=0.0, description="场景1", quality_score=85.0, issues=[]),
            FrameAnalysis(frame_number=1, timestamp=5.0, description="场景2", quality_score=90.0, issues=[]),
        ]

        analysis = VideoAnalysis(
            total_frames=2,
            frame_analyses=frame_analyses,
            summary="高质量视频",
            overall_quality=87.5
        )

        suggestions = analyzer.generate_suggestions(analysis)

        # Should have content-related suggestion since scenes are unique
        self.assertIsInstance(suggestions, list)

    def test_generate_suggestions_empty_analysis(self):
        """测试空分析结果的建议生成"""
        analyzer = VisionAnalyzer(api_key=self.api_key)

        analysis = VideoAnalysis(
            total_frames=0,
            frame_analyses=[],
            summary="无分析结果",
            overall_quality=0.0
        )

        suggestions = analyzer.generate_suggestions(analysis)

        self.assertIsInstance(suggestions, list)
        self.assertEqual(len(suggestions), 0)

    @patch.object(VisionAnalyzer, '_call_claude')
    @patch.object(VisionAnalyzer, '_read_image_as_base64')
    def test_describe_scene(self, mock_read_base64, mock_call_claude):
        """测试场景描述"""
        mock_read_base64.return_value = "mock_base64_data"
        mock_call_claude.return_value = "这是一个温馨的室内场景，光线柔和，环境舒适。"

        analyzer = VisionAnalyzer(api_key=self.api_key)

        # Create a temporary test image
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
            temp_path = f.name

        try:
            from PIL import Image
            img = Image.new('RGB', (100, 100), color='blue')
            img.save(temp_path)

            result = analyzer.describe_scene(temp_path)

            self.assertIsInstance(result, str)
            self.assertEqual(result, "这是一个温馨的室内场景，光线柔和，环境舒适。")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    @patch.object(VisionAnalyzer, '_call_claude')
    @patch.object(VisionAnalyzer, '_read_image_as_base64')
    def test_describe_scene_with_context(self, mock_read_base64, mock_call_claude):
        """测试带上下文的场景描述"""
        mock_read_base64.return_value = "mock_base64_data"
        mock_call_claude.return_value = "这是一个精彩的篮球比赛场景。"

        analyzer = VisionAnalyzer(api_key=self.api_key)

        # Create a temporary test image
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
            temp_path = f.name

        try:
            from PIL import Image
            img = Image.new('RGB', (100, 100), color='green')
            img.save(temp_path)

            context = {
                'video_title': 'NBA Finals 2024',
                'scene_type': '体育比赛',
                'additional_info': '第4节关键时刻'
            }

            result = analyzer.describe_scene(temp_path, context=context)

            self.assertIsInstance(result, str)
            mock_call_claude.assert_called_once()
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_describe_scene_file_not_found(self):
        """测试场景描述文件不存在"""
        analyzer = VisionAnalyzer(api_key=self.api_key)

        with self.assertRaises(FileNotFoundError) as context:
            analyzer.describe_scene("nonexistent/image.jpg")

        self.assertIn("图片文件不存在", str(context.exception))

    def test_frame_analysis_dataclass(self):
        """测试 FrameAnalysis 数据类"""
        analysis = FrameAnalysis(
            frame_number=5,
            timestamp=12.5,
            description="测试描述",
            quality_score=75.0,
            issues=["轻微模糊", "噪点"]
        )

        self.assertEqual(analysis.frame_number, 5)
        self.assertEqual(analysis.timestamp, 12.5)
        self.assertEqual(analysis.description, "测试描述")
        self.assertEqual(analysis.quality_score, 75.0)
        self.assertEqual(analysis.issues, ["轻微模糊", "噪点"])

    def test_frame_analysis_default_issues(self):
        """测试 FrameAnalysis 默认 issues 为空列表"""
        analysis = FrameAnalysis(
            frame_number=0,
            timestamp=0.0,
            description="无问题帧",
            quality_score=100.0
        )

        self.assertEqual(analysis.issues, [])

    def test_video_analysis_dataclass(self):
        """测试 VideoAnalysis 数据类"""
        frame_analyses = [
            FrameAnalysis(frame_number=0, timestamp=0.0, description="帧1", quality_score=80.0),
            FrameAnalysis(frame_number=1, timestamp=5.0, description="帧2", quality_score=85.0),
        ]

        analysis = VideoAnalysis(
            total_frames=2,
            frame_analyses=frame_analyses,
            summary="测试摘要",
            overall_quality=82.5
        )

        self.assertEqual(analysis.total_frames, 2)
        self.assertEqual(len(analysis.frame_analyses), 2)
        self.assertEqual(analysis.summary, "测试摘要")
        self.assertEqual(analysis.overall_quality, 82.5)

    def test_video_analysis_default_frame_analyses(self):
        """测试 VideoAnalysis 默认 frame_analyses 为空列表"""
        analysis = VideoAnalysis()

        self.assertEqual(analysis.frame_analyses, [])

    def test_suggestion_dataclass(self):
        """测试 Suggestion 数据类"""
        suggestion = Suggestion(
            category="quality",
            priority="high",
            title="画质优化建议",
            description="建议进行降噪处理",
            timestamp_start=5.0,
            timestamp_end=10.0
        )

        self.assertEqual(suggestion.category, "quality")
        self.assertEqual(suggestion.priority, "high")
        self.assertEqual(suggestion.title, "画质优化建议")
        self.assertEqual(suggestion.description, "建议进行降噪处理")
        self.assertEqual(suggestion.timestamp_start, 5.0)
        self.assertEqual(suggestion.timestamp_end, 10.0)

    def test_suggestion_optional_timestamps(self):
        """测试 Suggestion 可选时间戳"""
        suggestion = Suggestion(
            category="content",
            priority="low",
            title="内容建议"
        )

        self.assertIsNone(suggestion.timestamp_start)
        self.assertIsNone(suggestion.timestamp_end)


if __name__ == "__main__":
    unittest.main()
