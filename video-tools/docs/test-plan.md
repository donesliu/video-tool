# 测试计划

> **文档版本**: v0.2.0
> **最后更新**: 2026-03-19
> **状态**: 已完善

---

## 目录

- [1. 测试范围](#1-测试范围)
- [2. 测试环境要求](#2-测试环境要求)
- [3. 测试用例](#3-测试用例)
- [4. 性能测试计划](#4-性能测试计划)
- [5. 验收标准](#5-验收标准)
- [6. 缺陷管理](#6-缺陷管理)
- [7. 测试执行计划](#7-测试执行计划)

---

## 1. 测试范围

### 1.1 单元测试

| 模块 | 测试文件 | 测试目标 | 覆盖功能 |
|------|----------|----------|----------|
| Analyzer | `tests/test_analyzer.py` | VideoAnalyzer | 元数据提取、质量分析、场景检测、关键帧提取 |
| Editor | `tests/test_editor.py` | VideoEditor | 剪切、拼接、格式转换、调整尺寸、裁剪、音频处理 |
| CLI | `tests/test_cli.py` | CLI | 命令解析、参数验证、输出格式化 |
| Vision | `tests/test_vision.py` | VisionAnalyzer | AI接口调用、结果解析、建议生成 |
| Utils | `tests/test_utils.py` | FFmpegWrapper | FFmpeg封装功能 |

### 1.2 集成测试

- 端到端视频分析流程
- 端到端视频剪辑流程
- CLI完整交互流程
- AI分析完整流程

### 1.3 测试覆盖率目标

| 模块 | 覆盖率目标 |
|------|------------|
| core/analyzer.py | 90%+ |
| core/editor.py | 90%+ |
| core/cli.py | 85%+ |
| ai/vision.py | 85%+ |
| utils/ffmpeg.py | 90%+ |
| **总体** | **88%+** |

---

## 2. 测试环境要求

### 2.1 硬件要求

| 项目 | 最低要求 | 推荐配置 |
|------|----------|----------|
| CPU | 双核 2GHz | 四核 3GHz+ |
| 内存 | 4GB | 8GB+ |
| 磁盘空间 | 10GB | 20GB+ SSD |
| 显卡 | 无要求 | NVIDIA GPU (用于加速) |

### 2.2 软件要求

| 项目 | 版本要求 |
|------|----------|
| Python | 3.10+ |
| FFmpeg | 最新稳定版 |
| pytest | 7.0+ |
| pytest-cov | 4.0+ |
| 操作系统 | Windows 11 / macOS 10.15+ / Ubuntu 20.04+ |

### 2.3 测试数据

#### 视频样本

| 样本名称 | 分辨率 | 时长 | 格式 | 用途 |
|----------|--------|------|------|------|
| sample_1080p.mp4 | 1920x1080 | 60s | H.264/AAC | 基准测试 |
| sample_720p.mp4 | 1280x720 | 30s | H.264/AAC | 分辨率测试 |
| sample_480p.mp4 | 854x480 | 20s | H.264/AAC | 低分辨率测试 |
| sample_4k.mp4 | 3840x2160 | 30s | H.265/AAC | 高分辨率测试 |
| sample_no_audio.mp4 | 1920x1080 | 30s | H.264 | 无音频测试 |
| sample_multi_track.mp4 | 1920x1080 | 60s | H.264/AAC | 多音轨测试 |
| avi_sample.avi | 1920x1080 | 30s | XviD/MP3 | 格式转换测试 |
| mov_sample.mov | 1920x1080 | 30s | ProRes/PCM | 格式转换测试 |

#### 图像样本

| 样本名称 | 分辨率 | 格式 | 用途 |
|----------|--------|------|------|
| bright_frame.jpg | 1920x1080 | JPEG | 亮度测试 |
| dark_frame.jpg | 1920x1080 | JPEG | 亮度测试 |
| blurry_frame.jpg | 1920x1080 | JPEG | 清晰度测试 |
| noisy_frame.jpg | 1920x1080 | JPEG | 噪点测试 |

---

## 3. 测试用例

### 3.1 VideoAnalyzer 模块

#### TC-AN-001: 提取有效视频元数据

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-AN-001 |
| **用例名称** | 提取有效视频元数据 |
| **模块** | VideoAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的 MP4 视频文件 |
| **输入** | `VideoAnalyzer("sample_1080p.mp4")` |
| **操作步骤** | 1. 创建 VideoAnalyzer 实例<br>2. 调用 `get_metadata()` |
| **预期输出** | 返回 VideoMetadata 对象，各字段正确：<br>- duration ≈ 60.0<br>- width = 1920<br>- height = 1080<br>- fps ≈ 30.0<br>- codec = "h264"<br>- audio_codec = "aac" |
| **测试验证点** | - 返回类型为 VideoMetadata<br>- duration 在 59.0-61.0 范围内<br>- width/height 精确匹配<br>- fps 在 29.0-31.0 范围内 |
| **状态** | 待实现 |

---

#### TC-AN-002: 处理不支持的格式

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-AN-002 |
| **用例名称** | 处理不支持的格式 |
| **模块** | VideoAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 存在无效/损坏的视频文件 |
| **输入** | `VideoAnalyzer("corrupted.mp4")` |
| **操作步骤** | 1. 创建 VideoAnalyzer 实例<br>2. 调用 `get_metadata()` |
| **预期输出** | 抛出 FileNotFoundError 或 RuntimeError |
| **测试验证点** | - 抛出预期异常类型<br>- 错误信息清晰 |
| **状态** | 待实现 |

---

#### TC-AN-003: 分析视频质量

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-AN-003 |
| **用例名称** | 分析视频质量 |
| **模块** | VideoAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的 MP4 视频文件 |
| **输入** | `VideoAnalyzer("sample_1080p.mp4").analyze_quality()` |
| **操作步骤** | 1. 创建 VideoAnalyzer 实例<br>2. 调用 `analyze_quality()` |
| **预期输出** | 返回 QualityReport 对象：<br>- brightness 在 0.0-1.0 范围<br>- contrast 在 0.0-1.0 范围<br>- saturation 在 0.0-1.0 范围<br>- sharpness 在 0.0-1.0 范围<br>- noise_level 在 0.0-1.0 范围<br>- overall_score 在 0.0-1.0 范围 |
| **测试验证点** | - 返回类型为 QualityReport<br>- 所有数值字段在有效范围内<br>- overall_score 计算正确 |
| **状态** | 待实现 |

---

#### TC-AN-004: 检测场景切换

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-AN-004 |
| **用例名称** | 检测场景切换 |
| **模块** | VideoAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 存在包含场景切换的视频 |
| **输入** | `VideoAnalyzer("sample_with_scenes.mp4").detect_scenes()` |
| **操作步骤** | 1. 创建 VideoAnalyzer 实例<br>2. 调用 `detect_scenes()` |
| **预期输出** | 返回 List[Scene]，每个 Scene 包含：<br>- start_time >= 0<br>- end_time > start_time<br>- scene_type 为 "cut"/"fade"/"dissolve" 之一 |
| **测试验证点** | - 返回类型为 List[Scene]<br>- 场景时间连续无重叠<br>- scene_type 有效 |
| **状态** | 待实现 |

---

#### TC-AN-005: 提取关键帧

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-AN-005 |
| **用例名称** | 提取关键帧 |
| **模块** | VideoAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 存在有效的 MP4 视频文件 |
| **输入** | `VideoAnalyzer("sample_1080p.mp4").extract_keyframes(count=10)` |
| **操作步骤** | 1. 创建 VideoAnalyzer 实例<br>2. 调用 `extract_keyframes(10)` |
| **预期输出** | 返回 List[str]，长度为10，包含有效的图片路径 |
| **测试验证点** | - 返回类型为 List[str]<br>- 返回数量为10<br>- 所有路径文件存在 |
| **状态** | 待实现 |

---

#### TC-AN-006: 无效视频路径

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-AN-006 |
| **用例名称** | 无效视频路径 |
| **模块** | VideoAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P2 |
| **前置条件** | 无 |
| **输入** | `VideoAnalyzer("nonexistent.mp4")` |
| **操作步骤** | 1. 创建 VideoAnalyzer 实例 |
| **预期输出** | 延迟错误，实际调用时抛出 FileNotFoundError |
| **测试验证点** | - 构造函数不立即检查文件<br>- 实际使用时抛出 FileNotFoundError |
| **状态** | 待实现 |

---

### 3.2 VideoEditor 模块

#### TC-ED-001: 剪切视频片段

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-001 |
| **用例名称** | 剪切视频片段 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的视频文件 |
| **输入** | `editor.cut(10.0, 30.0, "cut.mp4", "input.mp4")` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `cut(10.0, 30.0, "cut.mp4", "input.mp4")` |
| **预期输出** | 返回 "cut.mp4"，文件存在且时长约20秒 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 输出视频时长在 19-21 秒范围内 |
| **状态** | 待实现 |

---

#### TC-ED-002: 拼接两个视频

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-002 |
| **用例名称** | 拼接两个视频 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在至少2个有效的视频片段 |
| **输入** | `editor.concatenate(["clip1.mp4", "clip2.mp4"], "merged.mp4")` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `concatenate(["clip1.mp4", "clip2.mp4"], "merged.mp4")` |
| **预期输出** | 返回 "merged.mp4"，文件存在，时长为两个片段之和 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 输出视频时长 ≈ clip1时长 + clip2时长 |
| **状态** | 待实现 |

---

#### TC-ED-003: 转换视频格式

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-003 |
| **用例名称** | 转换视频格式 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在 AVI 格式视频 |
| **输入** | `editor.convert("input.avi", "mp4", "output.mp4")` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `convert("input.avi", "mp4", "output.mp4")` |
| **预期输出** | 返回 "output.mp4"，文件存在且为有效的 MP4 格式 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 输出文件可被 FFmpeg 识别为 MP4 |
| **状态** | 待实现 |

---

#### TC-ED-004: 无效时间范围

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-004 |
| **用例名称** | 无效时间范围 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 无 |
| **输入** | `editor.cut(30.0, 10.0, "cut.mp4", "input.mp4")` (start > end) |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `cut(30.0, 10.0, "cut.mp4", "input.mp4")` |
| **预期输出** | 抛出 ValueError，提示 "结束时间必须大于开始时间" |
| **测试验证点** | - 抛出 ValueError<br>- 错误信息包含 "结束时间必须大于开始时间" |
| **状态** | 待实现 |

---

#### TC-ED-005: 调整视频尺寸

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-005 |
| **用例名称** | 调整视频尺寸 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 存在有效的视频文件 |
| **输入** | `editor.resize(1280, 720, "resized.mp4", "input.mp4")` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `resize(1280, 720, "resized.mp4", "input.mp4")` |
| **预期输出** | 返回 "resized.mp4"，文件存在且分辨率为 1280x720 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 输出分辨率精确为 1280x720 |
| **状态** | 待实现 |

---

#### TC-ED-006: 裁剪视频画面

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-006 |
| **用例名称** | 裁剪视频画面 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 存在有效的视频文件 |
| **输入** | `editor.crop(100, 100, 400, 300, "cropped.mp4", "input.mp4")` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `crop(100, 100, 400, 300, "cropped.mp4", "input.mp4")` |
| **预期输出** | 返回 "cropped.mp4"，文件存在且分辨率为 400x300 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 输出分辨率精确为 400x300 |
| **状态** | 待实现 |

---

#### TC-ED-007: 提取音频

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-007 |
| **用例名称** | 提取音频 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P2 |
| **前置条件** | 存在包含音频的视频文件 |
| **输入** | `editor.extract_audio("audio.aac", "input.mp4")` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `extract_audio("audio.aac", "input.mp4")` |
| **预期输出** | 返回 "audio.aac"，文件存在且可被 ffprobe 识别为音频 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 输出文件包含音频流 |
| **状态** | 待实现 |

---

#### TC-ED-008: 添加音频

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-008 |
| **用例名称** | 添加音频 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P2 |
| **前置条件** | 存在有效的视频文件和音频文件 |
| **输入** | `editor.add_audio("bgm.mp3", "output.mp4", "input.mp4", volume=0.5)` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `add_audio("bgm.mp3", "output.mp4", "input.mp4", volume=0.5)` |
| **预期输出** | 返回 "output.mp4"，文件存在且包含音频 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 输出文件同时包含视频和音频流 |
| **状态** | 待实现 |

---

#### TC-ED-009: 拼接片段数量不足

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-ED-009 |
| **用例名称** | 拼接片段数量不足 |
| **模块** | VideoEditor |
| **测试类型** | 单元测试 |
| **优先级** | P2 |
| **前置条件** | 无 |
| **输入** | `editor.concatenate(["only_one.mp4"], "merged.mp4")` |
| **操作步骤** | 1. 创建 VideoEditor 实例<br>2. 调用 `concatenate(["only_one.mp4"], "merged.mp4")` |
| **预期输出** | 抛出 ValueError，提示需要至少2个片段 |
| **测试验证点** | - 抛出 ValueError<br>- 错误信息包含 "至少2个" |
| **状态** | 待实现 |

---

### 3.3 CLI 模块

#### TC-CLI-001: analyze 命令解析

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-CLI-001 |
| **用例名称** | analyze 命令解析 |
| **模块** | CLI |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 无 |
| **输入** | `cli.parse_args(["analyze", "video.mp4"])` |
| **操作步骤** | 1. 创建 CLI 实例<br>2. 调用 `parse_args(["analyze", "video.mp4"])` |
| **预期输出** | 返回 Namespace，command="analyze", video_path="video.mp4" |
| **测试验证点** | - command 属性为 "analyze"<br>- video_path 属性为 "video.mp4" |
| **状态** | 待实现 |

---

#### TC-CLI-002: cut 命令解析

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-CLI-002 |
| **用例名称** | cut 命令解析 |
| **模块** | CLI |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 无 |
| **输入** | `cli.parse_args(["cut", "video.mp4", "--start", "10", "--end", "30", "--output", "cut.mp4"])` |
| **操作步骤** | 1. 创建 CLI 实例<br>2. 调用 `parse_args(...)` |
| **预期输出** | 返回 Namespace，包含正确的参数值 |
| **测试验证点** | - command 为 "cut"<br>- start 为 10.0<br>- end 为 30.0<br>- output 为 "cut.mp4" |
| **状态** | 待实现 |

---

#### TC-CLI-003: concat 命令解析

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-CLI-003 |
| **用例名称** | concat 命令解析 |
| **模块** | CLI |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 无 |
| **输入** | `cli.parse_args(["concat", "clip1.mp4", "clip2.mp4", "--output", "merged.mp4"])` |
| **操作步骤** | 1. 创建 CLI 实例<br>2. 调用 `parse_args(...)` |
| **预期输出** | 返回 Namespace，clips=["clip1.mp4", "clip2.mp4"] |
| **测试验证点** | - command 为 "concat"<br>- clips 为包含2个元素的列表 |
| **状态** | 待实现 |

---

#### TC-CLI-004: convert 命令解析

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-CLI-004 |
| **用例名称** | convert 命令解析 |
| **模块** | CLI |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 无 |
| **输入** | `cli.parse_args(["convert", "video.avi", "--format", "mp4", "--output", "video.mp4"])` |
| **操作步骤** | 1. 创建 CLI 实例<br>2. 调用 `parse_args(...)` |
| **预期输出** | 返回 Namespace，包含正确的参数值 |
| **测试验证点** | - command 为 "convert"<br>- video_path 为 "video.avi"<br>- format 为 "mp4" |
| **状态** | 待实现 |

---

#### TC-CLI-005: 输出格式选项

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-CLI-005 |
| **用例名称** | 输出格式选项 |
| **模块** | CLI |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 无 |
| **输入** | `cli.parse_args(["analyze", "video.mp4", "--format", "json"])` |
| **操作步骤** | 1. 创建 CLI 实例<br>2. 调用 `parse_args(...)` |
| **预期输出** | 返回 Namespace，format="json" |
| **测试验证点** | - format 属性为 "json"<br>- 有效值为 "json", "markdown", "text" |
| **状态** | 待实现 |

---

### 3.4 VisionAnalyzer 模块

#### TC-VIS-001: 分析单帧画面

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-VIS-001 |
| **用例名称** | 分析单帧画面 |
| **模块** | VisionAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的图片文件和有效的 API 密钥 |
| **输入** | `VisionAnalyzer().analyze_frame("frame.jpg")` |
| **操作步骤** | 1. 创建 VisionAnalyzer 实例<br>2. 调用 `analyze_frame("frame.jpg")` |
| **预期输出** | 返回 FrameAnalysis 对象，包含 description, quality_score, issues |
| **测试验证点** | - 返回类型为 FrameAnalysis<br>- description 非空<br>- quality_score 在 0-100 范围 |
| **状态** | 待实现 |

---

#### TC-VIS-002: 分析整个视频

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-VIS-002 |
| **用例名称** | 分析整个视频 |
| **模块** | VisionAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的视频文件和有效的 API 密钥 |
| **输入** | `VisionAnalyzer().analyze_video("video.mp4", interval=5.0, max_frames=10)` |
| **操作步骤** | 1. 创建 VisionAnalyzer 实例<br>2. 调用 `analyze_video("video.mp4", interval=5.0, max_frames=10)` |
| **预期输出** | 返回 VideoAnalysis 对象，包含 total_frames, frame_analyses, summary, overall_quality |
| **测试验证点** | - 返回类型为 VideoAnalysis<br>- total_frames <= max_frames<br>- overall_quality 在 0-100 范围 |
| **状态** | 待实现 |

---

#### TC-VIS-003: 生成修改建议

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-VIS-003 |
| **用例名称** | 生成修改建议 |
| **模块** | VisionAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 存在有效的 VideoAnalysis 结果 |
| **输入** | `VisionAnalyzer().generate_suggestions(video_analysis)` |
| **操作步骤** | 1. 获取 VideoAnalysis 结果<br>2. 调用 `generate_suggestions(video_analysis)` |
| **预期输出** | 返回 List[Suggestion]，按优先级排序 |
| **测试验证点** | - 返回类型为 List[Suggestion]<br>- 优先级为 high/medium/low<br>- 包含 title 和 description |
| **状态** | 待实现 |

---

#### TC-VIS-004: API 密钥无效

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-VIS-004 |
| **用例名称** | API 密钥无效 |
| **模块** | VisionAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | 无有效的 API 密钥 |
| **输入** | `VisionAnalyzer(api_key="invalid_key")` |
| **操作步骤** | 1. 创建 VisionAnalyzer 实例（无效密钥）<br>2. 调用 `analyze_frame("frame.jpg")` |
| **预期输出** | 抛出 RuntimeError 或 APIError |
| **测试验证点** | - 抛出异常类型为 RuntimeError 或 APIError<br>- 错误信息包含 API 相关提示 |
| **状态** | 待实现 |

---

#### TC-VIS-005: 场景描述

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-VIS-005 |
| **用例名称** | 场景描述 |
| **模块** | VisionAnalyzer |
| **测试类型** | 单元测试 |
| **优先级** | P2 |
| **前置条件** | 存在有效的图片文件和有效的 API 密钥 |
| **输入** | `VisionAnalyzer().describe_scene("frame.jpg", context={"video_title": "发布会"})` |
| **操作步骤** | 1. 创建 VisionAnalyzer 实例<br>2. 调用 `describe_scene("frame.jpg", context={"video_title": "发布会"})` |
| **预期输出** | 返回 str，包含场景描述文本 |
| **测试验证点** | - 返回类型为 str<br>- 描述长度 > 10 字符 |
| **状态** | 待实现 |

---

### 3.5 FFmpegWrapper 模块

#### TC-FFM-001: 探测视频信息

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-FFM-001 |
| **用例名称** | 探测视频信息 |
| **模块** | FFmpegWrapper |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的视频文件 |
| **输入** | `FFmpegWrapper().probe("video.mp4")` |
| **操作步骤** | 1. 创建 FFmpegWrapper 实例<br>2. 调用 `probe("video.mp4")` |
| **预期输出** | 返回 dict，包含 "format" 和 "streams" 键 |
| **测试验证点** | - 返回类型为 dict<br>- 包含 "format" 键<br>- 包含 "streams" 键 |
| **状态** | 待实现 |

---

#### TC-FFM-002: 获取视频时长

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-FFM-002 |
| **用例名称** | 获取视频时长 |
| **模块** | FFmpegWrapper |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的视频文件 |
| **输入** | `FFmpegWrapper().get_duration("video.mp4")` |
| **操作步骤** | 1. 创建 FFmpegWrapper 实例<br>2. 调用 `get_duration("video.mp4")` |
| **预期输出** | 返回 float，时长（秒） |
| **测试验证点** | - 返回类型为 float<br>- 时长 > 0 |
| **状态** | 待实现 |

---

#### TC-FFM-003: 提取单帧

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-FFM-003 |
| **用例名称** | 提取单帧 |
| **模块** | FFmpegWrapper |
| **测试类型** | 单元测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的视频文件 |
| **输入** | `FFmpegWrapper().extract_frame("video.mp4", 5.0, "frame.jpg")` |
| **操作步骤** | 1. 创建 FFmpegWrapper 实例<br>2. 调用 `extract_frame("video.mp4", 5.0, "frame.jpg")` |
| **预期输出** | 返回 "frame.jpg"，文件存在 |
| **测试验证点** | - 返回值为输出路径<br>- 输出文件存在<br>- 文件大小 > 0 |
| **状态** | 待实现 |

---

#### TC-FFM-004: FFmpeg 不可用

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-FFM-004 |
| **用例名称** | FFmpeg 不可用 |
| **模块** | FFmpegWrapper |
| **测试类型** | 单元测试 |
| **优先级** | P1 |
| **前置条件** | FFmpeg 不在 PATH 中 |
| **输入** | `FFmpegWrapper(ffmpeg_path="nonexistent_ffmpeg").probe("video.mp4")` |
| **操作步骤** | 1. 创建 FFmpegWrapper 实例（无效路径）<br>2. 调用 `probe("video.mp4")` |
| **预期输出** | 抛出 FFmpegError |
| **测试验证点** | - 抛出 FFmpegError<br>- 错误信息包含 "not found" 或类似提示 |
| **状态** | 待实现 |

---

### 3.6 集成测试

#### TC-INT-001: 端到端视频分析

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-INT-001 |
| **用例名称** | 端到端视频分析 |
| **模块** | 集成测试 |
| **测试类型** | 集成测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的视频文件和 FFmpeg |
| **输入** | CLI 命令: `video-tools analyze sample_1080p.mp4 --format text` |
| **操作步骤** | 1. 执行 CLI 命令<br>2. 检查输出 |
| **预期输出** | 输出包含视频元数据和质量分析结果 |
| **测试验证点** | - 命令执行成功 (退出码 0)<br>- 输出包含基本信息<br>- 输出包含质量评分 |
| **状态** | 待实现 |

---

#### TC-INT-002: 端到端视频剪辑

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-INT-002 |
| **用例名称** | 端到端视频剪辑 |
| **模块** | 集成测试 |
| **测试类型** | 集成测试 |
| **优先级** | P0 |
| **前置条件** | 存在有效的视频文件和 FFmpeg |
| **输入** | CLI 命令: `video-tools cut sample_1080p.mp4 -s 10 -e 30 -o cut.mp4` |
| **操作步骤** | 1. 执行 CLI 命令<br>2. 检查输出文件 |
| **预期输出** | 生成 cut.mp4，时长约20秒 |
| **测试验证点** | - 命令执行成功 (退出码 0)<br>- 输出文件存在<br>- 输出文件时长正确 |
| **状态** | 待实现 |

---

#### TC-INT-003: CLI 完整交互流程

| 项目 | 内容 |
|------|------|
| **用例ID** | TC-INT-003 |
| **用例名称** | CLI 完整交互流程 |
| **模块** | 集成测试 |
| **测试类型** | 集成测试 |
| **优先级** | P1 |
| **前置条件** | 存在有效的视频文件 |
| **输入** | 交互式输入: `video.mp4` 然后 `quit` |
| **操作步骤** | 1. 启动交互式模式<br>2. 输入视频路径<br>3. 等待分析完成<br>4. 输入 quit |
| **预期输出** | 显示分析结果，然后退出 |
| **测试验证点** | - 程序正常启动<br>- 分析结果正常显示<br>- 可以正常退出 |
| **状态** | 待实现 |

---

## 4. 性能测试计划

### 4.1 视频分析性能

| 测试项目 | 视频规格 | 目标性能 | 可接受范围 |
|----------|---------|---------|------------|
| 1080p 60秒 分析时间 | 1920x1080, 60s, H.264 | < 15秒 | < 20秒 |
| 720p 30秒 分析时间 | 1280x720, 30s, H.264 | < 8秒 | < 12秒 |
| 4K 30秒 分析时间 | 3840x2160, 30s, H.265 | < 30秒 | < 45秒 |
| 关键帧提取 (10帧) | 1920x1080 | < 5秒 | < 8秒 |

### 4.2 视频剪辑性能

| 测试项目 | 操作 | 目标性能 | 可接受范围 |
|----------|------|---------|------------|
| 剪切 30秒 片段 | copy 模式 | < 2秒 | < 5秒 |
| 拼接 3个片段 | each 30s | < 3秒 | < 8秒 |
| 格式转换 AVI→MP4 | 30s, 1920x1080 | < 30秒 | < 60秒 |
| 调整尺寸 1080p→720p | 60s | < 20秒 | < 40秒 |

### 4.3 AI 分析性能

| 测试项目 | 帧数 | 目标性能 | 可接受范围 |
|----------|------|---------|------------|
| 单帧分析 | 1帧 | < 3秒 | < 5秒 |
| 10帧分析 | 10帧 | < 30秒 | < 45秒 |
| 50帧分析 | 50帧 | < 150秒 | < 200秒 |

### 4.4 内存使用测试

| 测试场景 | 最大内存使用 | 目标 |
|----------|-------------|------|
| 1080p 60秒分析 | < 500MB | < 1GB |
| 4K 30秒分析 | < 2GB | < 4GB |
| 连续处理 10个视频 | < 2GB | < 4GB |

---

## 5. 验收标准

### 5.1 功能验收

| 功能 | 验收标准 | 测试用例 |
|------|----------|----------|
| 视频分析 | 成功提取所有元数据字段 | TC-AN-001 |
| 质量分析 | 评分结果在合理范围内 | TC-AN-003 |
| 场景检测 | 正确识别场景边界 | TC-AN-004 |
| 关键帧提取 | 提取指定数量的有效帧 | TC-AN-005 |
| 视频剪切 | 输出时长在±1秒范围内 | TC-ED-001 |
| 视频拼接 | 输出时长为输入之和±1秒 | TC-ED-002 |
| 格式转换 | 输出文件格式正确且可播放 | TC-ED-003 |
| 尺寸调整 | 输出分辨率精确匹配 | TC-ED-005 |
| 画面裁剪 | 输出分辨率精确匹配 | TC-ED-006 |
| CLI 命令 | 所有命令正确解析 | TC-CLI-001~005 |
| AI 分析 | 返回有效分析结果 | TC-VIS-001~002 |

### 5.2 性能验收

| 指标 | 验收标准 | 测试用例 |
|------|----------|----------|
| 分析速度 | 1080p 60秒 < 15秒 | 性能测试 |
| 剪辑速度 | 剪切 30秒 < 2秒 | 性能测试 |
| 内存占用 | 1080p < 500MB | 内存测试 |
| 稳定性 | 连续运行 1小时无崩溃 | 压力测试 |

### 5.3 错误处理验收

| 错误场景 | 验收标准 | 测试用例 |
|----------|----------|----------|
| 文件不存在 | 清晰的错误提示 | TC-AN-002 |
| 参数无效 | ValueError 包含明确信息 | TC-ED-004 |
| FFmpeg 不可用 | FFmpegError + 安装提示 | TC-FFM-004 |
| API 错误 | RuntimeError + API 提示 | TC-VIS-004 |

---

## 6. 缺陷管理

### 6.1 缺陷严重级别

| 级别 | 定义 | 处理时限 |
|------|------|----------|
| **Critical** | 导致程序崩溃或数据丢失 | 24小时内修复 |
| **Major** | 核心功能完全不可用 | 3天内修复 |
| **Minor** | 非核心功能异常 | 1周内修复 |
| **Trivial** | 界面/文档问题 | 下一版本修复 |

### 6.2 缺陷报告模板

```markdown
## 缺陷报告

- **缺陷ID**: BUG-XXX
- **标题**:
- **严重级别**: Critical / Major / Minor / Trivial
- **发现日期**: YYYY-MM-DD
- **报告人**:
- **环境**:
  - OS:
  - Python:
  - FFmpeg:

### 复现步骤

1.
2.
3.

### 预期行为


### 实际行为


### 截图/日志

```

---

## 7. 测试执行计划

### 阶段 1: 开发中单元测试 (持续进行)

| 时间 | 内容 | 负责人 |
|------|------|--------|
| 开发过程中 | 随功能开发执行单元测试 | 开发人员 |
| 每日 | 本地运行单元测试 | 开发人员 |
| 每周 | 集成测试 | 测试人员 |

### 阶段 2: 功能完成后集成测试

| 时间 | 内容 | 负责人 |
|------|------|--------|
| v0.2.0 开发完成 | 完整集成测试 | 测试人员 |
| v0.3.0 开发完成 | AI 功能集成测试 | 测试人员 |
| v0.4.0 开发完成 | CLI 完整测试 | 测试人员 |

### 阶段 3: 发布前测试

| 时间 | 内容 | 负责人 |
|------|------|--------|
| 发布前1周 | 回归测试 | 测试人员 |
| 发布前3天 | 边界测试 | 测试人员 |
| 发布前1天 | 验收测试 | 测试人员 |
| 发布当天 | 最终确认 | 项目经理 |

### 测试执行命令

```bash
# 运行所有测试
pytest

# 运行指定模块测试
pytest tests/test_analyzer.py
pytest tests/test_editor.py
pytest tests/test_cli.py

# 生成覆盖率报告
pytest --cov=. --cov-report=html

# 运行性能测试
pytest tests/ -k "performance"

# 运行集成测试
pytest tests/integration/
```

---

*文档版本: v0.2.0 | 最后更新: 2026-03-19*
