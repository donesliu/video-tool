# Tests for Natural Language Video Editor
# 自然语言视频编辑器测试

import pytest
from unittest.mock import patch, MagicMock
from dataclasses import dataclass

from ai.nl_editor import NLVideoEditor, Intent, ExecutionResult


class TestNLVideoEditor:
    """NLVideoEditor测试类"""

    def test_init_with_api_key(self):
        """测试使用API密钥初始化"""
        editor = NLVideoEditor(api_key="test-key")
        assert editor.api_key == "test-key"

    def test_init_without_api_key_raises(self):
        """测试未提供API密钥时抛出异常"""
        with patch.dict('os.environ', {}, clear=True):
            with pytest.raises(ValueError, match="API key未提供"):
                NLVideoEditor()

    def test_size_map_known_sizes(self):
        """测试已知尺寸映射"""
        assert NLVideoEditor.SIZE_MAP["720p"] == (1280, 720)
        assert NLVideoEditor.SIZE_MAP["1080p"] == (1920, 1080)
        assert NLVideoEditor.SIZE_MAP["4k"] == (3840, 2160)

    def test_parse_time_string_first_seconds(self):
        """测试解析 'first N seconds' """
        editor = NLVideoEditor(api_key="test-key")
        result = editor._parse_time_string("first 10 seconds", duration=120.0)
        assert result == 0.0

    def test_parse_time_string_last_seconds(self):
        """测试解析 'last N seconds' """
        editor = NLVideoEditor(api_key="test-key")
        result = editor._parse_time_string("last 30 seconds", duration=120.0)
        assert result == 90.0

    def test_parse_time_string_middle(self):
        """测试解析 'middle section' """
        editor = NLVideoEditor(api_key="test-key")
        result = editor._parse_time_string("middle section", duration=120.0)
        assert result == 60.0

    def test_parse_time_string_numeric(self):
        """测试解析纯数字时间"""
        editor = NLVideoEditor(api_key="test-key")
        result = editor._parse_time_string("45.5", duration=120.0)
        assert result == 45.5

    def test_resolve_params_with_relative_time(self):
        """测试解析相对时间参数"""
        editor = NLVideoEditor(api_key="test-key")
        metadata = {"duration": 120.0, "width": 1920, "height": 1080}
        params = {"start": "first 10 seconds", "end": "last 30 seconds"}
        resolved = editor._resolve_params(params, metadata)
        assert resolved["start"] == 0.0
        assert resolved["end"] == 90.0

    def test_resolve_params_with_size_key(self):
        """测试解析尺寸关键字"""
        editor = NLVideoEditor(api_key="test-key")
        metadata = {"duration": 120.0, "width": 1920, "height": 1080}
        params = {"width": "720p", "height": "720p"}
        resolved = editor._resolve_params(params, metadata)
        assert resolved["width"] == 1280
        assert resolved["height"] == 720

    def test_build_intent_valid_operation(self):
        """测试构建有效操作的Intent"""
        editor = NLVideoEditor(api_key="test-key")
        data = {
            "operation": "cut",
            "confidence": 0.95,
            "parameters": {"start": 10.0, "end": 30.0},
            "ambiguity": [],
            "needs_clarification": False
        }
        intent = editor._build_intent(data)
        assert intent.operation == "cut"
        assert intent.confidence == 0.95
        assert intent.parameters == {"start": 10.0, "end": 30.0}
        assert intent.needs_clarification is False

    def test_build_intent_unknown_operation(self):
        """测试构建未知操作的Intent"""
        editor = NLVideoEditor(api_key="test-key")
        data = {
            "operation": "invalid_op",
            "confidence": 0.5
        }
        intent = editor._build_intent(data)
        assert intent.operation == "unknown"

    def test_parse_response_valid_json(self):
        """测试解析有效的JSON响应"""
        editor = NLVideoEditor(api_key="test-key")
        response = '{"operation": "cut", "confidence": 0.9, "parameters": {"start": 5.0}, "ambiguity": [], "needs_clarification": false}'
        intent = editor._parse_response(response)
        assert intent.operation == "cut"
        assert intent.confidence == 0.9

    def test_parse_response_json_in_text(self):
        """测试解析文本中包含的JSON"""
        editor = NLVideoEditor(api_key="test-key")
        response = '根据您的命令，我解析出：\n{"operation": "resize", "confidence": 0.85, "parameters": {"width": 1280, "height": 720}, "ambiguity": [], "needs_clarification": false}\n这就是我理解的操作。'
        intent = editor._parse_response(response)
        assert intent.operation == "resize"

    def test_parse_response_invalid(self):
        """测试解析无效响应"""
        editor = NLVideoEditor(api_key="test-key")
        response = "这是一段无法解析的文本"
        intent = editor._parse_response(response)
        assert intent.operation == "unknown"
        assert intent.needs_clarification is True


class TestIntent:
    """Intent数据类测试"""

    def test_intent_creation(self):
        """测试Intent创建"""
        intent = Intent(
            operation="cut",
            confidence=0.95,
            parameters={"start": 10.0, "end": 30.0},
            ambiguity=["需要确认裁剪点"],
            needs_clarification=True
        )
        assert intent.operation == "cut"
        assert intent.confidence == 0.95
        assert intent.parameters == {"start": 10.0, "end": 30.0}
        assert intent.ambiguity == ["需要确认裁剪点"]
        assert intent.needs_clarification is True


class TestExecutionResult:
    """ExecutionResult数据类测试"""

    def test_execution_result_success(self):
        """测试成功的执行结果"""
        result = ExecutionResult(
            success=True,
            output_path="/path/to/output.mp4",
            warnings=["some warning"]
        )
        assert result.success is True
        assert result.output_path == "/path/to/output.mp4"
        assert result.warnings == ["some warning"]
        assert result.error == ""

    def test_execution_result_failure(self):
        """测试失败的执行结果"""
        result = ExecutionResult(
            success=False,
            error="Something went wrong"
        )
        assert result.success is False
        assert result.error == "Something went wrong"
        assert result.output_path == ""


class TestNLVideoEditorExecute:
    """NLVideoEditor执行相关测试"""

    @patch('ai.nl_editor.VideoEditor')
    def test_execute_cut_operation(self, mock_editor_class):
        """测试执行cut操作"""
        mock_editor = MagicMock()
        mock_editor_class.return_value = mock_editor

        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="cut",
            confidence=0.95,
            parameters={"start": 10.0, "end": 30.0}
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is True
        mock_editor.cut.assert_called_once()

    @patch('ai.nl_editor.VideoEditor')
    def test_execute_resize_operation(self, mock_editor_class):
        """测试执行resize操作"""
        mock_editor = MagicMock()
        mock_editor_class.return_value = mock_editor

        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="resize",
            confidence=0.9,
            parameters={"width": 1280, "height": 720}
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is True
        mock_editor.resize.assert_called_once()

    def test_execute_needs_clarification(self):
        """测试需要确认的命令"""
        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="cut",
            confidence=0.5,
            needs_clarification=True,
            ambiguity=["时间点不明确"]
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is False
        assert "需要进一步确认" in result.error

    def test_execute_unknown_operation(self):
        """测试未知操作"""
        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="unknown",
            confidence=0.0
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is False
        assert "无法识别" in result.error

    @patch('ai.nl_editor.VideoEditor')
    def test_execute_extract_audio_operation(self, mock_editor_class):
        """测试执行extract_audio操作"""
        mock_editor = MagicMock()
        mock_editor_class.return_value = mock_editor

        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="extract_audio",
            confidence=0.95,
            parameters={}
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp3")

        assert result.success is True
        mock_editor.extract_audio.assert_called_once()

    @patch('ai.nl_editor.VideoEditor')
    def test_execute_add_audio_operation(self, mock_editor_class):
        """测试执行add_audio操作"""
        mock_editor = MagicMock()
        mock_editor_class.return_value = mock_editor

        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="add_audio",
            confidence=0.95,
            parameters={"audio_path": "/path/to/audio.mp3", "volume": 1.5}
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is True
        mock_editor.add_audio.assert_called_once()

    def test_execute_add_audio_missing_audio_path(self):
        """测试add_audio缺少音频路径"""
        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="add_audio",
            confidence=0.95,
            parameters={}  # 缺少audio_path
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is False
        assert "未指定音频文件路径" in result.error

    @patch('ai.nl_editor.VideoEditor')
    def test_execute_crop_operation(self, mock_editor_class):
        """测试执行crop操作"""
        mock_editor = MagicMock()
        mock_editor_class.return_value = mock_editor

        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="crop",
            confidence=0.9,
            parameters={"x": 0, "y": 0, "width": 640, "height": 480}
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is True
        mock_editor.crop.assert_called_once()

    def test_execute_crop_invalid_size(self):
        """测试crop无效尺寸"""
        editor = NLVideoEditor(api_key="test-key")
        intent = Intent(
            operation="crop",
            confidence=0.9,
            parameters={"x": 0, "y": 0, "width": 0, "height": 480}  # width为0无效
        )

        result = editor.execute(intent, "/path/to/input.mp4", "/path/to/output.mp4")

        assert result.success is False
        assert "裁剪尺寸无效" in result.error


class TestNLVideoEditorCompound:
    """NLVideoEditor复合操作测试"""

    def test_is_compound_operation_with_keep_head_and_tail(self):
        """测试识别'只保留开头和结尾'"""
        editor = NLVideoEditor(api_key="test-key")
        assert editor._is_compound_operation("只保留开头和结尾") is True
        assert editor._is_compound_operation("保留开头和结尾") is True
        assert editor._is_compound_operation("删除中间部分") is True

    def test_is_compound_operation_negative(self):
        """测试非复合操作返回False"""
        editor = NLVideoEditor(api_key="test-key")
        assert editor._is_compound_operation("cut from 10 to 30") is False
        assert editor._is_compound_operation("resize to 720p") is False

    def test_extract_scene_keyword(self):
        """测试提取场景关键词"""
        editor = NLVideoEditor(api_key="test-key")
        assert editor._extract_scene_keyword("骑车部分只保留开头和结尾") == "骑车"
        assert editor._extract_scene_keyword("室内场景删除中间") == "室内"
        assert editor._extract_scene_keyword("cut from 10 to 30") is None

    @patch('ai.nl_editor.VideoAnalyzer')
    def test_parse_compound_intent(self, mock_analyzer_class):
        """测试解析复合操作意图"""
        mock_analyzer = MagicMock()
        mock_meta = MagicMock()
        mock_meta.duration = 120.0
        mock_meta.width = 1920
        mock_meta.height = 1080
        mock_meta.fps = 30.0
        mock_analyzer.get_metadata.return_value = mock_meta
        mock_analyzer_class.return_value = mock_analyzer

        editor = NLVideoEditor(api_key="test-key")
        intent = editor._parse_compound_intent("骑车部分只保留开头和结尾", "/path/to/video.mp4")

        assert intent.operation == "compound"
        assert intent.confidence == 0.9
        assert intent.parameters["keep_parts"] == "head_and_tail"
        assert intent.parameters["scene_keyword"] == "骑车"

    @patch('ai.nl_editor.VideoAnalyzer')
    def test_parse_compound_intent_head_only(self, mock_analyzer_class):
        """测试解析只保留开头的复合操作"""
        mock_analyzer = MagicMock()
        mock_meta = MagicMock()
        mock_meta.duration = 120.0
        mock_analyzer.get_metadata.return_value = mock_meta
        mock_analyzer_class.return_value = mock_analyzer

        editor = NLVideoEditor(api_key="test-key")
        intent = editor._parse_compound_intent("骑车部分只保留开头", "/path/to/video.mp4")

        assert intent.operation == "compound"
        assert intent.parameters["keep_parts"] == "head_only"

    @patch('ai.nl_editor.VideoAnalyzer')
    def test_parse_compound_intent_no_keyword(self, mock_analyzer_class):
        """测试解析无场景关键词的复合操作"""
        mock_analyzer = MagicMock()
        mock_meta = MagicMock()
        mock_meta.duration = 120.0
        mock_analyzer.get_metadata.return_value = mock_meta
        mock_analyzer_class.return_value = mock_analyzer

        editor = NLVideoEditor(api_key="test-key")
        intent = editor._parse_compound_intent("只保留开头和结尾", "/path/to/video.mp4")

        assert intent.operation == "compound"
        assert intent.parameters["scene_keyword"] is None
        assert intent.parameters["keep_parts"] == "head_and_tail"
