# 架构设计文档

> **文档版本**: v0.2.0
> **最后更新**: 2026-03-19
> **状态**: 已完善

---

## 1. 技术架构概述

### 1.1 系统架构图

```
┌─────────────────────────────────────────────────────────────────────┐
│                         CLI Interface Layer                          │
│                           (core/cli.py)                             │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────────────────┐    │
│  │ analyze │  │  cut    │  │ concat  │  │     interactive     │    │
│  └────┬────┘  └────┬────┘  └────┬────┘  └──────────┬──────────┘    │
└───────┼────────────┼───────────┼──────────────────┼───────────────┘
        │            │           │                  │
┌───────▼────────────▼───────────▼──────────────────▼───────────────┐
│                          Core Module Layer                          │
│  ┌─────────────────────┐  ┌─────────────────────┐  ┌───────────┐  │
│  │   VideoAnalyzer     │  │    VideoEditor      │  │   CLI     │  │
│  │   (core/analyzer)   │  │    (core/editor)    │  │ (core/cli)│  │
│  │  ┌───────────────┐  │  │  ┌───────────────┐  │  └───────────┘  │
│  │  │VideoMetadata  │  │  │  │  EditConfig   │  │                  │
│  │  │QualityReport  │  │  │  └───────────────┘  │                  │
│  │  │Scene          │  │  └─────────────────────┘                  │
│  │  └───────────────┘  │                                           │
│  │  ┌───────────────┐  │  ┌─────────────────────┐  ┌───────────┐  │
│  │  │FFmpegWrapper │  │  │   FFmpegWrapper     │  │   Utils   │  │
│  │  └───────────────┘  │  │    (utils/ffmpeg)   │  │(utils/*)  │  │
│  └─────────────────────┘  └─────────────────────┘  └───────────┘  │
└─────────────────────────────────────────────────────────────────────┘
        │                      │
┌───────▼───────────────────────────────────────▼───────────────────┐
│                           AI Module Layer                           │
│                        (ai/vision.py)                                │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐   │
│  │FrameAnalysis │  │VideoAnalysis│  │      Suggestion         │   │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────────────┐   │
│  │                    VisionAnalyzer                            │   │
│  │  - analyze_frame()    - analyze_video()                      │   │
│  │  - generate_suggestions() - describe_scene()                 │   │
│  └─────────────────────────────────────────────────────────────┘   │
└───────────────────────────────┬─────────────────────────────────────┘
                                │
┌───────────────────────────────▼─────────────────────────────────────┐
│                        External Services                             │
│  ┌──────────────────┐              ┌──────────────────────────┐     │
│  │      FFmpeg      │              │      Claude API          │     │
│  │  - ffprobe       │              │  - Vision Analysis       │     │
│  │  - ffmpeg        │              │  - Scene Description     │     │
│  └──────────────────┘              └──────────────────────────┘     │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 2. 模块依赖关系图

### 2.1 模块依赖ASCII图

```
                    ┌──────────────────┐
                    │      main.py      │
                    │   (入口模块)       │
                    └────────┬─────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                        CLI Interface Layer                           │
│                         ┌──────────┐                                │
│                         │  core/   │                                │
│                         │   cli.py  │                                │
│                         └────┬─────┘                                │
└──────────────────────────────┼──────────────────────────────────────┘
                               │
          ┌────────────────────┼────────────────────┐
          │                    │                    │
          ▼                    ▼                    ▼
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  core/analyzer  │  │   core/editor   │  │   core/cli.py   │
│      .py        │  │       .py       │  │  (已在上层)      │
└────────┬────────┘  └────────┬────────┘  └─────────────────┘
         │                    │
         │    ┌────────────────┴────────────────┐
         │    │                                 │
         ▼    ▼                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        Utils Layer (共享工具)                        │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐     │
│  │ utils/ffmpeg.py │  │ utils/file_utils│  │   utils/config  │     │
│  │  (FFmpeg封装)    │  │   (文件工具)     │  │    (配置工具)   │     │
│  └────────┬────────┘  └─────────────────┘  └─────────────────┘     │
└───────────┼───────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     AI Module Layer                                  │
│  ┌─────────────────┐                                               │
│  │   ai/vision.py  │◄────── 依赖 anthropic SDK                      │
│  └────────┬────────┘                                               │
└───────────┼───────────────────────────────────────────────────────────┘
            │
            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     External Services                                │
│  ┌─────────────────┐            ┌─────────────────┐                │
│  │     FFmpeg      │            │   Claude API    │                │
│  │ (本地可执行文件)  │            │  (远程API服务)    │                │
│  └─────────────────┘            └─────────────────┘                │
└─────────────────────────────────────────────────────────────────────┘
```

### 2.2 类依赖关系

```
main.py
    └── CLI

CLI
    ├── VideoAnalyzer
    ├── VideoEditor
    └── VideoMetadata, QualityReport (数据类型)

VideoAnalyzer
    └── FFmpegWrapper (utils/ffmpeg.py)

VideoEditor
    ├── FFmpegWrapper (utils/ffmpeg.py)
    └── EditConfig (数据类型)

FFmpegWrapper
    └── subprocess (标准库)

VisionAnalyzer (ai/vision.py)
    ├── VideoAnalyzer (core/analyzer.py)
    ├── Anthropic SDK
    ├── PIL (图像处理)
    └── FrameAnalysis, VideoAnalysis, Suggestion (数据类型)
```

---

## 3. 类图设计

### 3.1 核心类结构

```
┌─────────────────────────────────────────────────────────────────────┐
│                              @dataclass                              │
│                           VideoMetadata                               │
├─────────────────────────────────────────────────────────────────────┤
│  + duration: float          # 视频时长（秒）                          │
│  + width: int                # 视频宽度                               │
│  + height: int               # 视频高度                               │
│  + fps: float                # 帧率                                   │
│  + codec: str                # 视频编码                               │
│  + bitrate: int              # 码率                                   │
│  + audio_codec: str          # 音频编码                               │
│  + file_size: int            # 文件大小                               │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                              @dataclass                              │
│                            QualityReport                             │
├─────────────────────────────────────────────────────────────────────┤
│  + brightness: float        # 亮度 (0.0-1.0)                        │
│  + contrast: float           # 对比度 (0.0-1.0)                      │
│  + saturation: float        # 饱和度 (0.0-1.0)                       │
│  + sharpness: float          # 清晰度 (0.0-1.0)                      │
│  + noise_level: float        # 噪点等级 (0.0-1.0)                     │
│  + overall_score: float     # 综合评分 (0.0-1.0)                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                              @dataclass                              │
│                               Scene                                   │
├─────────────────────────────────────────────────────────────────────┤
│  + start_time: float         # 场景开始时间                          │
│  + end_time: float           # 场景结束时间                          │
│  + scene_type: str           # 场景类型: "cut", "fade", "dissolve"  │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                              @dataclass                              │
│                            EditConfig                                │
├─────────────────────────────────────────────────────────────────────┤
│  + output_format: str         # 默认: "mp4"                          │
│  + video_codec: str           # 默认: "libx264"                      │
│  + audio_codec: str           # 默认: "aac"                          │
│  + crf: int                   # 质量参数, 默认: 23                   │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.2 FFmpegWrapper 类

```
┌─────────────────────────────────────────────────────────────────────┐
│                         FFmpegWrapper                                │
│                         (utils/ffmpeg.py)                            │
├─────────────────────────────────────────────────────────────────────┤
│  - ffmpeg_path: str           # ffmpeg可执行文件路径                   │
│  - ffprobe_path: str          # ffprobe可执行文件路径                 │
│  - timeout: int               # 超时时间(秒)                          │
├─────────────────────────────────────────────────────────────────────┤
│  + probe(video_path: str) -> Dict[str, Any]                         │
│  + get_duration(video_path: str) -> float                           │
│  + extract_frame(video_path: str, timestamp: float,                  │
│                  output_path: str) -> str                            │
│  + extract_frames(video_path: str, timestamps: List[float],        │
│                   output_dir: str) -> List[str]                      │
│  + cut_video(video_path: str, start: float, end: float,             │
│               output_path: str) -> str                               │
│  + concatenate_videos(video_paths: List[str],                        │
│                       output_path: str) -> str                       │
│  + convert_format(input_path: str, output_path: str,                │
│                   codec: Optional[str], bitrate: Optional[str])     │
│                   -> str                                              │
│  + extract_audio(video_path: str, output_path: str) -> str          │
│  + add_audio(video_path: str, audio_path: str, output_path: str,     │
│              volume: float) -> str                                   │
│  + resize_video(video_path: str, width: int, height: int,           │
│                 output_path: str) -> str                              │
│  + crop_video(video_path: str, x: int, y: int, width: int,          │
│               height: int, output_path: str) -> str                   │
│  + get_video_info(video_path: str) -> Dict[str, Any]                │
├─────────────────────────────────────────────────────────────────────┤
│  - _run_command(cmd: List[str], capture_output: bool) -> CompletedProcess│
│  - _run_ffmpeg(cmd: List[str]) -> None                               │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │   FFmpegError    │
                    │    (Exception)   │
                    └─────────────────┘
```

### 3.3 VideoAnalyzer 类

```
┌─────────────────────────────────────────────────────────────────────┐
│                          VideoAnalyzer                               │
│                           (core/)                                    │
├─────────────────────────────────────────────────────────────────────┤
│  - video_path: str             # 视频文件路径                         │
│  - ffmpeg: FFmpegWrapper       # FFmpeg封装实例                       │
├─────────────────────────────────────────────────────────────────────┤
│  + get_metadata() -> VideoMetadata                                  │
│  + analyze_quality() -> QualityReport                               │
│  + detect_scenes() -> List[Scene]                                   │
│  + extract_keyframes(count: int = 10) -> List[str]                   │
├─────────────────────────────────────────────────────────────────────┤
│  - _analyze_frame_pixels(frame_path: str) -> Dict[str, float]       │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.4 VideoEditor 类

```
┌─────────────────────────────────────────────────────────────────────┐
│                           VideoEditor                                │
│                          (core/editor.py)                            │
├─────────────────────────────────────────────────────────────────────┤
│  - config: EditConfig            # 剪辑配置                          │
│  - ffmpeg: FFmpegWrapper         # FFmpeg封装实例                     │
│  - default_input_path: Optional[str]  # 默认输入路径                 │
├─────────────────────────────────────────────────────────────────────┤
│  + cut(start: float, end: float, output_path: str,                  │
│        input_path: Optional[str] = None) -> str                      │
│  + concatenate(clips: List[str], output_path: str) -> str           │
│  + convert(input_path: str, output_format: str,                     │
│            output_path: str) -> str                                   │
│  + resize(width: int, height: int, output_path: str,                 │
│           input_path: Optional[str] = None) -> str                    │
│  + crop(x: int, y: int, width: int, height: int,                    │
│         output_path: str, input_path: Optional[str] = None) -> str   │
│  + extract_audio(output_path: str,                                  │
│                  input_path: Optional[str] = None) -> str            │
│  + add_audio(audio_path: str, output_path: str,                      │
│              input_path: Optional[str] = None,                       │
│              volume: float = 1.0) -> str                              │
├─────────────────────────────────────────────────────────────────────┤
│  - _get_input_path(input_path: Optional[str]) -> str                │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.5 VisionAnalyzer 类

```
┌─────────────────────────────────────────────────────────────────────┐
│                          VisionAnalyzer                              │
│                           (ai/vision.py)                             │
├─────────────────────────────────────────────────────────────────────┤
│  - api_key: Optional[str]       # API密钥                           │
│  - _client: Optional[Anthropic]  # Anthropic客户端(延迟初始化)       │
├─────────────────────────────────────────────────────────────────────┤
│  + analyze_frame(frame_path: str) -> FrameAnalysis                  │
│  + analyze_video(video_path: str, interval: float = 5.0,           │
│                  max_frames: int = 50) -> VideoAnalysis              │
│  + generate_suggestions(analysis: VideoAnalysis) -> List[Suggestion]│
│  + describe_scene(frame_path: str,                                   │
│                   context: Optional[Dict[str, Any]] = None) -> str  │
├─────────────────────────────────────────────────────────────────────┤
│  + client: Anthropic (property, 延迟初始化)                          │
│  - _read_image_as_base64(image_path: str) -> str                    │
│  - _call_claude(image_base64: str, prompt: str,                      │
│                  timeout: float = 30.0) -> str                       │
│  - _parse_frame_response(response_text: str) -> FrameAnalysis        │
│  - _extract_frame(video_path: str, timestamp: float,                │
│                   output_path: str) -> bool                          │
│  - _generate_summary(frame_analyses: List[FrameAnalysis]) -> str   │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                            FrameAnalysis                             │
│                              @dataclass                              │
├─────────────────────────────────────────────────────────────────────┤
│  + frame_number: int             # 帧编号                            │
│  + timestamp: float              # 时间戳                             │
│  + description: str              # 帧描述                             │
│  + quality_score: float          # 质量评分 (0-100)                   │
│  + issues: List[str]             # 发现的问题列表                     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                           VideoAnalysis                              │
│                              @dataclass                              │
├─────────────────────────────────────────────────────────────────────┤
│  + total_frames: int              # 总帧数                            │
│  + frame_analyses: List[FrameAnalysis]  # 各帧分析结果               │
│  + summary: str                   # 视频摘要                          │
│  + overall_quality: float        # 整体质量 (0-100)                  │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│                            Suggestion                                │
│                              @dataclass                              │
├─────────────────────────────────────────────────────────────────────┤
│  + category: str                  # 类别: "edit", "quality", "content"│
│  + priority: str                 # 优先级: "high", "medium", "low"   │
│  + title: str                    # 建议标题                           │
│  + description: str             # 建议描述                           │
│  + timestamp_start: Optional[float]  # 相关开始时间                   │
│  + timestamp_end: Optional[float]    # 相关结束时间                   │
└─────────────────────────────────────────────────────────────────────┘
```

### 3.6 CLI 类

```
┌─────────────────────────────────────────────────────────────────────┐
│                              CLI                                     │
│                          (core/cli.py)                               │
├─────────────────────────────────────────────────────────────────────┤
│  - parser: ArgumentParser         # 参数解析器                       │
├─────────────────────────────────────────────────────────────────────┤
│  + __init__() -> None                                             │
│  + run(args: Optional[List[str]] = None) -> int                     │
│  + parse_args(args: Optional[List[str]]) -> Namespace              │
│  + interactive_mode() -> None                                       │
├─────────────────────────────────────────────────────────────────────┤
│  - _build_parser() -> ArgumentParser                                │
│  - _handle_analyze(args: Namespace) -> int                          │
│  - _handle_cut(args: Namespace) -> int                              │
│  - _handle_concat(args: Namespace) -> int                           │
│  - _handle_convert(args: Namespace) -> int                          │
│  - _format_analyze_result(metadata: VideoMetadata,                  │
│                           quality: QualityReport,                    │
│                           format: str) -> str                        │
│  - _format_file_size(size: int) -> str                              │
│  - _write_output(output_path: str, content: str) -> None            │
│  - _interactive_analyze(video_path: str) -> None                    │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 4. 数据流图

### 4.1 视频分析流程

```
┌─────────────────────────────────────────────────────────────────────┐
│                         视频分析流程                                  │
└─────────────────────────────────────────────────────────────────────┘

  用户输入
     │
     ▼
┌─────────────┐
│  视频文件    │
│  (.mp4等)   │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        VideoAnalyzer                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────────┐   │
│  │ get_metadata │     │analyze_quality│    │  detect_scenes   │   │
│  └──────┬───────┘     └──────┬───────┘    └────────┬─────────┘   │
│         │                    │                      │              │
│         ▼                    ▼                      ▼              │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────────┐   │
│  │FFmpegWrapper │     │   采样帧     │     │  帧间差异计算     │   │
│  │   .probe()   │     │ (temp_dir)   │     │  (MSE算法)       │   │
│  └──────┬───────┘     └──────┬───────┘    └────────┬─────────┘   │
│         │                    │                      │              │
│         ▼                    ▼                      ▼              │
│  ┌──────────────┐     ┌──────────────┐     ┌──────────────────┐   │
│  │  解析元数据    │     │ _analyze_    │     │   场景边界检测    │   │
│  │  (duration,  │     │ frame_pixels │     │   (阈值判断)     │   │
│  │   width,etc) │     │   (PIL,     │     │                  │   │
│  │              │     │   numpy)    │     │                  │   │
│  └──────┬───────┘     └──────┬───────┘    └────────┬─────────┘   │
│         │                    │                      │              │
│         └─────────┬──────────┴──────────────────────┘              │
│                   │                                                  │
│                   ▼                                                  │
│         ┌──────────────────┐                                        │
│         │  VideoMetadata   │◄──────┐                                │
│         │  QualityReport   │       │                                │
│         │  List[Scene]     │       │                                │
│         └────────┬─────────┘       │                                │
│                  │                  │                                │
└──────────────────┼──────────────────┼────────────────────────────────┘
                   │                  │
                   ▼                  ▼
         ┌──────────────────┐ ┌──────────────────┐
         │   CLI 格式化输出   │ │   JSON/Markdown  │
         │   (text格式)      │ │    报告输出       │
         └──────────────────┘ └──────────────────┘
```

### 4.2 AI视频分析流程

```
┌─────────────────────────────────────────────────────────────────────┐
│                        AI视频分析流程                                 │
└─────────────────────────────────────────────────────────────────────┘

  用户输入
     │
     ▼
┌─────────────┐
│  视频文件    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      VisionAnalyzer.analyze_video                    │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    帧采样阶段                                 │   │
│  │  - interval: 采样间隔(默认5秒)                                 │   │
│  │  - max_frames: 最大帧数(默认50)                                │   │
│  │  - 使用 VideoAnalyzer 提取帧                                   │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              │                                       │
│                              ▼                                       │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    单帧分析循环                               │   │
│  │  for each frame:                                             │   │
│  │    1. extract_frame() - 提取帧到临时文件                       │   │
│  │    2. _read_image_as_base64() - 转换为base64                   │   │
│  │    3. _call_claude() - 调用Claude API                         │   │
│  │    4. _parse_frame_response() - 解析响应                       │   │
│  │    5. 清理临时文件                                             │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              │                                       │
│                              ▼                                       │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                  结果汇总阶段                                  │   │
│  │  - 计算 overall_quality (平均分)                              │   │
│  │  - _generate_summary() - 生成摘要                             │   │
│  │  - 返回 VideoAnalysis                                          │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                                                                      │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
                 ┌─────────────────────────┐
                 │  FrameAnalysis List     │
                 │  VideoAnalysis          │
                 │  Suggestion List        │
                 └─────────────────────────┘
```

### 4.3 视频剪辑流程

```
┌─────────────────────────────────────────────────────────────────────┐
│                        视频剪辑流程                                   │
└─────────────────────────────────────────────────────────────────────┘

  ┌─────────────┐
  │  cut 命令   │
  └──────┬──────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      VideoEditor.cut                                 │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  参数验证: start >= 0, end > start                                   │
│         │                                                           │
│         ▼                                                           │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                    FFmpegWrapper.cut_video                   │   │
│  │                                                              │   │
│  │  ffmpeg -ss {start} -i {input} -t {duration} -c copy {out}   │   │
│  │                                                              │   │
│  │  - 使用 -c copy 实现快速剪切(不重编码)                         │   │
│  │  - 输出路径: 用户指定                                         │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              │                                       │
└──────────────────────────────┼───────────────────────────────────────┘
                               │
                               ▼
                    ┌─────────────────┐
                    │   输出视频文件   │
                    │  (指定时间段)    │
                    └─────────────────┘


  ┌─────────────┐
  │ concat 命令  │
  └──────┬──────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   VideoEditor.concatenate                            │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  参数验证: len(clips) >= 2                                           │
│         │                                                           │
│         ▼                                                           │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │              FFmpegWrapper.concatenate_videos                │   │
│  │                                                              │   │
│  │  1. 创建临时列表文件: {output}.list.txt                        │   │
│  │  2. 写入: file 'path1'\n file 'path2'\n ...                   │   │
│  │  3. 执行: ffmpeg -f concat -safe 0 -i {list} -c copy {out}    │   │
│  │  4. 删除临时列表文件                                          │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              │                                       │
└──────────────────────────────┼───────────────────────────────────────┘
                               │
                               ▼
                    ┌─────────────────┐
                    │   输出视频文件   │
                    │  (拼接后的)     │
                    └─────────────────┘


  ┌─────────────┐
  │convert 命令  │
  └──────┬──────┘
         │
         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    VideoEditor.convert                               │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  参数验证: output_format 非空                                        │
│         │                                                           │
│         ▼                                                           │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │              FFmpegWrapper.convert_format                     │   │
│  │                                                              │   │
│  │  ffmpeg -i {input} [-c:v {codec}] [-b:v {bitrate}] {output}   │   │
│  │                                                              │   │
│  │  - MP4默认使用 libx264 编码                                    │   │
│  │  - 其他格式保持原始编码或指定编码                               │   │
│  └──────────────────────────────────────────────────────────────┘   │
│                              │                                       │
└──────────────────────────────┼───────────────────────────────────────┘
                               │
                               ▼
                    ┌─────────────────┐
                    │   输出视频文件   │
                    │  (新格式)       │
                    └─────────────────┘
```

---

## 5. 错误处理机制

### 5.1 异常类层次结构

```
┌─────────────────────────────────────────────────────────────────────┐
│                        异常类层次结构                                 │
└─────────────────────────────────────────────────────────────────────┘

                    ┌─────────────┐
                    │  Exception  │  (Python内置)
                    │  (基类)     │
                    └──────┬──────┘
                           │
           ┌───────────────┼───────────────┐
           │               │               │
           ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │   IOError   │ │    OSError  │ │ValueError   │
    │  (文件IO)   │ │  (系统错误)  │ │ (参数错误)  │
    └─────────────┘ └─────────────┘ └─────────────┘
           │               │
           └───────┬───────┘
                   │
                   ▼
           ┌─────────────┐
           │ FFmpegError │  (utils/ffmpeg.py)
           │  视频处理异常 │
           └──────┬──────┘
                  │
                  ├── Command failed (returncode != 0)
                  ├── Command timed out
                  ├── Executable not found
                  └── Parse error (JSON解析失败)

           ┌─────────────┐
           │  RuntimeError│  (ai/vision.py)
           │  AI调用异常  │
           └──────┬──────┘
                  │
                  ├── API timeout (APITimeoutError)
                  └── API error (APIError)
```

### 5.2 错误处理策略表

| 错误类型 | 异常类 | 处理策略 | 重试机制 | 用户提示 |
|----------|--------|----------|----------|----------|
| 文件不存在 | `FileNotFoundError` | 抛出异常，终止操作 | 无 | "视频文件不存在: {path}" |
| FFmpeg不可用 | `FFmpegError` | 抛出异常，提示安装 | 无 | "FFmpeg未安装或不在PATH中" |
| FFmpeg执行失败 | `FFmpegError` | 捕获并重新抛出 | 无 | "FFmpeg处理失败: {error}" |
| FFmpeg超时 | `FFmpegError` | 超时后终止 | 无 | "处理超时({timeout}秒)" |
| API超时 | `TimeoutError` | 重试3次 | 3次重试 | "Claude API超时，正在重试..." |
| API错误 | `RuntimeError` | 记录错误，返回错误结果 | 无 | "API调用失败: {detail}" |
| 参数无效 | `ValueError` | 抛出异常，终止操作 | 无 | "参数错误: {detail}" |
| 无效时间范围 | `ValueError` | 抛出异常，终止操作 | 无 | "时间范围无效: start={}, end={}" |
| 视频格式不支持 | `FFmpegError` | 抛出异常，提示转换 | 无 | "不支持的格式，建议转换为MP4" |
| 磁盘空间不足 | `OSError` | 捕获并抛出 | 无 | "磁盘空间不足" |

### 5.3 各模块错误处理详情

#### VideoAnalyzer 错误处理

```python
def get_metadata(self) -> VideoMetadata:
    """获取视频元数据"""
    try:
        info = self.ffmpeg.get_video_info(self.video_path)
        # 解析并返回 VideoMetadata
    except FFmpegError as e:
        raise RuntimeError(f"获取视频元数据失败: {e}")
    except FileNotFoundError:
        raise FileNotFoundError(f"视频文件不存在: {self.video_path}")

def analyze_quality(self) -> QualityReport:
    """分析视频质量"""
    try:
        # 创建临时目录
        temp_dir = tempfile.mkdtemp(prefix="video_analysis_")
        # 分析...
    finally:
        # 清理临时文件
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)
```

#### VideoEditor 错误处理

```python
def cut(self, start: float, end: float, output_path: str, ...) -> str:
    """剪切视频片段"""
    # 参数验证
    if start < 0:
        raise ValueError(f"开始时间必须大于等于0，当前值: {start}")
    if end <= start:
        raise ValueError(f"结束时间必须大于开始时间，start={start}, end={end}")

    try:
        return self.ffmpeg.cut_video(...)
    except FFmpegError as e:
        raise RuntimeError(f"视频剪切失败: {e}")
```

#### VisionAnalyzer 错误处理

```python
def _call_claude(self, image_base64: str, prompt: str, timeout: float = 30.0) -> str:
    """调用Claude API"""
    try:
        response = self.client.messages.create(...)
        return response.content[0].text
    except APITimeoutError:
        # 重试机制
        for retry in range(3):
            try:
                response = self.client.messages.create(...)
                return response.content[0].text
            except APITimeoutError:
                if retry == 2:
                    raise TimeoutError(f"Claude API调用超时（已重试3次）")
    except APIError as e:
        raise RuntimeError(f"Claude API调用失败: {e}")

def analyze_frame(self, frame_path: str) -> FrameAnalysis:
    """分析单帧画面"""
    try:
        # ...
    except Exception as e:
        # 发生错误时返回包含错误的默认结果，而不是抛出异常
        return FrameAnalysis(
            description=f"分析失败: {str(e)}",
            quality_score=0.0,
            issues=[str(e)]
        )
```

### 5.4 CLI 错误处理

```python
def run(self, args: Optional[List[str]] = None) -> int:
    """执行CLI命令"""
    try:
        parsed = self.parse_args(args)
        # 根据命令类型分发处理
        if parsed.command == "analyze":
            return self._handle_analyze(parsed)
        # ...
    except KeyboardInterrupt:
        print("\n\n操作已取消")
        return 0
    except Exception as e:
        print(f"错误: {e}")
        return 1

def _handle_analyze(self, args: argparse.Namespace) -> int:
    """处理 analyze 命令"""
    if not os.path.isfile(args.video_path):
        print(f"错误: 视频文件不存在: {args.video_path}")
        return 1

    try:
        analyzer = VideoAnalyzer(args.video_path)
        metadata = analyzer.get_metadata()
        quality = analyzer.analyze_quality()
        # ...
        return 0
    except NotImplementedError as e:
        print(f"分析功能尚未实现: {e}")
        return 1
    except Exception as e:
        print(f"分析失败: {e}")
        return 1
```

---

## 6. 配置文件结构

### 6.1 settings.yaml 完整配置

```yaml
# Video Tools 配置文件

# FFmpeg 配置
ffmpeg:
  path: "ffmpeg"                    # FFmpeg可执行文件路径
  timeout: 300                       # 处理超时时间（秒）
  temp_dir: "./temp"                 # 临时文件目录

# AI 配置
ai:
  provider: "claude"                 # AI服务提供商 (claude/openai)
  model: "claude-opus-4-6"           # 使用的模型
  max_tokens: 1024                    # 最大输出token数
  temperature: 0.7                   # 生成温度

# 视频分析配置
analysis:
  quality_threshold: 0.7             # 质量评分阈值
  scene_change_threshold: 0.5       # 场景切换检测阈值
  keyframe_count: 10                 # 提取关键帧数量
  supported_formats:                 # 支持的视频格式
    - mp4
    - avi
    - mov
    - mkv
    - flv
    - wmv

# 视频剪辑配置
editor:
  default_format: "mp4"            # 默认输出格式
  default_codec: "libx264"          # 默认视频编码
  default_audio_codec: "aac"       # 默认音频编码
  crf: 23                           # 视频质量 (0-51, 越低越好)

# CLI 配置
cli:
  verbose: true                     # 详细输出模式
  color: true                       # 彩色输出
  confirm_destructive: true         # 危险操作需要确认

# 日志配置
logging:
  level: "INFO"                     # 日志级别 (DEBUG/INFO/WARNING/ERROR)
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: "./video-tools.log"        # 日志文件路径
```

---

## 7. 扩展性设计

### 7.1 AI Provider 扩展

当前仅支持 Claude，通过接口抽象可扩展其他AI服务：

```python
# 未来扩展示例
class BaseVisionAnalyzer:
    """视觉分析器基类"""
    def analyze_frame(self, frame_path: str) -> FrameAnalysis:
        raise NotImplementedError

    def analyze_video(self, video_path: str, ...) -> VideoAnalysis:
        raise NotImplementedError

class ClaudeVisionAnalyzer(BaseVisionAnalyzer):
    """Claude视觉分析器"""
    pass

class OpenAIVisionAnalyzer(BaseVisionAnalyzer):
    """OpenAI视觉分析器"""
    pass
```

### 7.2 视频处理后端扩展

当前使用FFmpeg，可通过抽象接口支持其他后端：

```python
# 未来扩展示例
class VideoProcessingBackend:
    """视频处理后端基类"""
    def cut(self, video_path: str, start: float, end: float) -> str:
        raise NotImplementedError

    def concatenate(self, clips: List[str]) -> str:
        raise NotImplementedError

class FFmpegBackend(VideoProcessingBackend):
    """FFmpeg后端"""
    pass

class MoviePyBackend(VideoProcessingBackend):
    """MoviePy后端"""
    pass
```

---

## 8. 目录结构

```
video-tools/
├── main.py                 # 主入口
├── requirements.txt        # 依赖清单
├── config/
│   └── settings.yaml       # 配置文件
├── core/
│   ├── __init__.py
│   ├── analyzer.py         # 视频分析模块
│   ├── editor.py           # 视频剪辑模块
│   └── cli.py              # 命令行界面
├── ai/
│   ├── __init__.py
│   └── vision.py           # AI视觉分析
├── utils/
│   ├── __init__.py
│   ├── ffmpeg.py           # FFmpeg封装
│   └── file_utils.py       # 文件工具
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py
│   ├── test_editor.py
│   └── test_cli.py
└── docs/
    ├── architecture.md      # 本文档
    ├── api.md               # API文档
    ├── usage.md             # 使用指南
    └── test-plan.md         # 测试计划
```

---

*文档版本: v0.2.0 | 最后更新: 2026-03-19*
