# API 参考文档

> **文档版本**: v0.3.0
> **最后更新**: 2026-03-20
> **状态**: 已完善

---

## 目录

- [1. 数据类型](#1-数据类型)
- [2. FFmpegWrapper 类](#2-ffmpegwrapper-类)
- [3. VideoAnalyzer 类](#3-videoanalyzer-类)
- [4. VideoEditor 类](#4-videoeditor-类)
- [5. VisionAnalyzer 类](#5-visionanalyzer-类)
- [6. VideoDescriber 类](#6-videodescriber-类)
- [7. NLVideoEditor 类](#7-nlvideditor-类)
- [8. CLI 类](#8-cli-类)
- [9. 异常类](#9-异常类)

---

## 1. 数据类型

### 1.1 VideoMetadata

视频元数据结构体。

```python
@dataclass
class VideoMetadata:
    duration: float      # 视频时长（秒）
    width: int          # 视频宽度（像素）
    height: int         # 视频高度（像素）
    fps: float           # 帧率（fps）
    codec: str           # 视频编码（如 "h264", "vp9"）
    bitrate: int         # 码率（bps）
    audio_codec: str     # 音频编码（如 "aac", "mp3"）
    file_size: int       # 文件大小（字节）
```

**示例**:

```python
from core.analyzer import VideoMetadata

metadata = VideoMetadata(
    duration=120.5,
    width=1920,
    height=1080,
    fps=30.0,
    codec="h264",
    bitrate=5000000,
    audio_codec="aac",
    file_size=75000000
)
```

---

### 1.2 QualityReport

质量分析报告结构体。

```python
@dataclass
class QualityReport:
    brightness: float     # 亮度 (0.0-1.0, 0.5为最佳)
    contrast: float        # 对比度 (0.0-1.0, 越高越好)
    saturation: float     # 饱和度 (0.0-1.0, 越高越好)
    sharpness: float       # 清晰度 (0.0-1.0, 越高越好)
    noise_level: float    # 噪点等级 (0.0-1.0, 越低越好)
    overall_score: float  # 综合评分 (0.0-1.0)
```

**评分说明**:
- 0.0-0.3: 较差
- 0.3-0.6: 一般
- 0.6-0.8: 良好
- 0.8-1.0: 优秀

---

### 1.3 Scene

场景结构体。

```python
@dataclass
class Scene:
    start_time: float     # 场景开始时间（秒）
    end_time: float       # 场景结束时间（秒）
    scene_type: str       # 场景类型: "cut", "fade", "dissolve"
```

**scene_type 值说明**:
- `"cut"`: 硬切
- `"fade"`: 淡入淡出
- `"dissolve"`: 叠化/交叉溶解

---

### 1.4 EditConfig

剪辑配置结构体。

```python
@dataclass
class EditConfig:
    output_format: str     # 默认输出格式: "mp4"
    video_codec: str       # 默认视频编码: "libx264"
    audio_codec: str       # 默认音频编码: "aac"
    crf: int              # 质量参数: 0-51 (越低质量越好, 默认23)
```

---

### 1.5 FrameAnalysis

单帧AI分析结果。

```python
@dataclass
class FrameAnalysis:
    frame_number: int              # 帧编号
    timestamp: float               # 时间戳（秒）
    description: str               # 场景描述
    quality_score: float           # 质量评分 (0-100)
    issues: List[str]              # 发现的问题列表
```

---

### 1.6 VideoAnalysis

视频整体AI分析结果。

```python
@dataclass
class VideoAnalysis:
    total_frames: int                          # 分析的总帧数
    frame_analyses: List[FrameAnalysis]       # 各帧分析结果
    summary: str                              # 视频摘要
    overall_quality: float                    # 整体质量 (0-100)
```

---

### 1.7 Suggestion

修改建议结构体。

```python
@dataclass
class Suggestion:
    category: str               # 类别: "edit", "quality", "content"
    priority: str               # 优先级: "high", "medium", "low"
    title: str                  # 建议标题
    description: str            # 建议描述
    timestamp_start: Optional[float]  # 相关开始时间
    timestamp_end: Optional[float]    # 相关结束时间
```

---

### 1.8 SceneSegment

场景片段结构体。

```python
@dataclass
class SceneSegment:
    start_time: float           # 片段开始时间（秒）
    end_time: float           # 片段结束时间（秒）
    description: str           # 场景描述
    confidence: float         # 置信度 (0.0-1.0)
    keywords: List[str]        # 关键词列表
```

---

### 1.9 TimelineSegment

视频时间线片段。

```python
@dataclass
class TimelineSegment:
    start_time: float          # 开始时间（秒）
    end_time: float          # 结束时间（秒）
    description: str          # 场景描述，如"骑车穿过街道"
    scene_type: str           # 场景类型: "outdoor", "indoor", "action", "dialog", "static", "travel"
    keywords: List[str]       # 关键词列表

    def to_text(self) -> str:
        """转换为可读文本，如"[0:00-0:15] 骑车穿过街道" """
```

**方法**:

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `to_text()` | str | 返回格式化的时间线文本 |

---

### 1.10 VideoTimeline

视频时间线。

```python
@dataclass
class VideoTimeline:
    total_duration: float                    # 视频总时长（秒）
    segments: List[TimelineSegment]         # 时间线片段列表
    summary: str                            # 视频概要
    generated_at: str                      # 生成时间（ISO格式）

    def to_text(self) -> str:
        """返回多行时间线文本"""

    def find_by_keyword(self, keyword: str) -> List[TimelineSegment]:
        """根据关键词查找匹配的片段"""
```

**方法**:

| 方法 | 返回值 | 说明 |
|------|--------|------|
| `to_text()` | str | 返回格式化的时间线文本 |
| `find_by_keyword(keyword)` | List[TimelineSegment] | 查找包含关键词的片段 |

**示例**:

```python
timeline = VideoTimeline(...)
print(timeline.to_text())
# 输出:
# 视频时间线 (总时长: 2分30秒):
#   [0:00-0:15] 骑车穿过城市街道
#   [0:15-0:30] 进入室内场景
#   [0:30-1:00] 骑车下山
#
# 概要: 视频主要场景为户外，共4个片段

# 查找关键词
matches = timeline.find_by_keyword("骑车")
for seg in matches:
    print(f"{seg.start_time:.1f}s - {seg.end_time:.1f}s: {seg.description}")
```

---

### 1.11 Intent

自然语言解析后的编辑意图。

```python
@dataclass
class Intent:
    operation: str             # 操作类型: cut, concatenate, convert, resize, crop, extract_audio, add_audio, compound
    confidence: float         # 置信度 (0.0-1.0)
    parameters: Dict[str, Any]  # 操作参数字典
    ambiguity: List[str]      # 模糊之处列表
    needs_clarification: bool  # 是否需要进一步确认
```

---

### 1.12 ExecutionResult

编辑执行结果。

```python
@dataclass
class ExecutionResult:
    success: bool              # 是否成功
    output_path: str           # 输出文件路径
    error: str                 # 错误信息（如果有）
    warnings: List[str]      # 警告列表
```

---

## 2. FFmpegWrapper 类

FFmpeg命令行工具封装类。

**位置**: `utils/ffmpeg.py`

**构造函数**:

```python
def __init__(
    self,
    ffmpeg_path: str = "ffmpeg",
    ffprobe_path: str = "ffprobe",
    timeout: int = 300
)
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| ffmpeg_path | str | "ffmpeg" | ffmpeg可执行文件路径 |
| ffprobe_path | str | "ffprobe" | ffprobe可执行文件路径 |
| timeout | int | 300 | 命令执行超时时间（秒） |

**示例**:

```python
from utils.ffmpeg import FFmpegWrapper

# 使用默认配置
ffmpeg = FFmpegWrapper()

# 自定义路径
ffmpeg = FFmpegWrapper(
    ffmpeg_path="/usr/local/bin/ffmpeg",
    ffprobe_path="/usr/local/bin/ffprobe",
    timeout=600
)
```

---

### 2.1 probe()

探测视频信息。

```python
def probe(self, video_path: str) -> Dict[str, Any]
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**返回**: 包含视频信息的字典，包含 `format` 和 `streams` 键。

**异常**:
- `FFmpegError`: 探测失败时抛出

**示例**:

```python
info = ffmpeg.probe("input.mp4")
print(info["format"]["duration"])
```

---

### 2.2 get_duration()

获取视频时长。

```python
def get_duration(self, video_path: str) -> float
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**返回**: 视频时长（秒）

**异常**:
- `FFmpegError`: 获取时长失败时抛出

**示例**:

```python
duration = ffmpeg.get_duration("input.mp4")
print(f"视频时长: {duration:.2f}秒")
```

---

### 2.3 extract_frame()

提取单帧图片。

```python
def extract_frame(
    self,
    video_path: str,
    timestamp: float,
    output_path: str
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |
| timestamp | float | 时间戳（秒） |
| output_path | str | 输出图片路径 |

**返回**: 输出图片路径

**异常**:
- `FFmpegError`: 提取失败时抛出

**示例**:

```python
frame_path = ffmpeg.extract_frame("input.mp4", 5.5, "frame_005.jpg")
```

---

### 2.4 extract_frames()

提取多帧图片。

```python
def extract_frames(
    self,
    video_path: str,
    timestamps: List[float],
    output_dir: str
) -> List[str]
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |
| timestamps | List[float] | 时间戳列表 |
| output_dir | str | 输出目录 |

**返回**: 输出的图片路径列表

**异常**:
- `FFmpegError`: 提取失败时抛出

**示例**:

```python
timestamps = [0.0, 5.0, 10.0, 15.0, 20.0]
frame_paths = ffmpeg.extract_frames("input.mp4", timestamps, "./frames/")
```

---

### 2.5 cut_video()

剪切视频片段。

```python
def cut_video(
    self,
    video_path: str,
    start: float,
    end: float,
    output_path: str
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |
| start | float | 开始时间（秒） |
| end | float | 结束时间（秒） |
| output_path | str | 输出文件路径 |

**返回**: 输出文件路径

**异常**:
- `FFmpegError`: 剪切失败时抛出

**示例**:

```python
output = ffmpeg.cut_video("input.mp4", 10.0, 30.0, "cut.mp4")
```

---

### 2.6 concatenate_videos()

拼接视频片段。

```python
def concatenate_videos(
    self,
    video_paths: List[str],
    output_path: str
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_paths | List[str] | 视频文件路径列表 |
| output_path | str | 输出文件路径 |

**返回**: 输出文件路径

**异常**:
- `FFmpegError`: 拼接失败时抛出

**示例**:

```python
clips = ["clip1.mp4", "clip2.mp4", "clip3.mp4"]
output = ffmpeg.concatenate_videos(clips, "merged.mp4")
```

---

### 2.7 convert_format()

转换视频格式。

```python
def convert_format(
    self,
    input_path: str,
    output_path: str,
    codec: Optional[str] = None,
    bitrate: Optional[str] = None
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| input_path | str | 输入文件路径 |
| output_path | str | 输出文件路径 |
| codec | Optional[str] | 视频编码（如 "libx264"） |
| bitrate | Optional[str] | 码率（如 "1M", "500k"） |

**返回**: 输出文件路径

**异常**:
- `FFmpegError`: 转换失败时抛出

**示例**:

```python
# 转换为MP4
ffmpeg.convert_format("input.avi", "output.mp4")

# 指定编码和码率
ffmpeg.convert_format(
    "input.mp4",
    "output.mp4",
    codec="libx265",
    bitrate="2M"
)
```

---

### 2.8 extract_audio()

提取音频。

```python
def extract_audio(self, video_path: str, output_path: str) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |
| output_path | str | 输出音频路径 |

**返回**: 输出音频路径

**异常**:
- `FFmpegError`: 提取失败时抛出

**示例**:

```python
audio_path = ffmpeg.extract_audio("input.mp4", "audio.aac")
```

---

### 2.9 add_audio()

添加音频到视频。

```python
def add_audio(
    self,
    video_path: str,
    audio_path: str,
    output_path: str,
    volume: float = 1.0
) -> str
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| video_path | str | - | 视频文件路径 |
| audio_path | str | - | 音频文件路径 |
| output_path | str | - | 输出文件路径 |
| volume | float | 1.0 | 音量倍率（1.0为原始音量） |

**返回**: 输出文件路径

**异常**:
- `FFmpegError`: 添加音频失败时抛出

**示例**:

```python
# 原始音量
ffmpeg.add_audio("video.mp4", "bgm.mp3", "output.mp4")

# 半音量
ffmpeg.add_audio("video.mp4", "bgm.mp3", "output.mp4", volume=0.5)

# 两倍音量
ffmpeg.add_audio("video.mp4", "bgm.mp3", "output.mp4", volume=2.0)
```

---

### 2.10 resize_video()

调整视频尺寸。

```python
def resize_video(
    self,
    video_path: str,
    width: int,
    height: int,
    output_path: str
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |
| width | int | 目标宽度 |
| height | int | 目标高度 |
| output_path | str | 输出文件路径 |

**返回**: 输出文件路径

**异常**:
- `FFmpegError`: 调整失败时抛出

**示例**:

```python
ffmpeg.resize_video("input.mp4", 1280, 720, "output.mp4")
```

---

### 2.11 crop_video()

裁剪视频画面。

```python
def crop_video(
    self,
    video_path: str,
    x: int,
    y: int,
    width: int,
    height: int,
    output_path: str
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |
| x | int | 裁剪区域左上角X坐标 |
| y | int | 裁剪区域左上角Y坐标 |
| width | int | 裁剪区域宽度 |
| height | int | 裁剪区域高度 |
| output_path | str | 输出文件路径 |

**返回**: 输出文件路径

**异常**:
- `FFmpegError`: 裁剪失败时抛出

**示例**:

```python
# 从(100, 100)开始，裁剪400x300区域
ffmpeg.crop_video("input.mp4", 100, 100, 400, 300, "output.mp4")
```

---

### 2.12 get_video_info()

获取视频详细信息。

```python
def get_video_info(self, video_path: str) -> Dict[str, Any]
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**返回**: 包含详细信息的字典，包括:
- `duration`: 时长（秒）
- `width`: 视频宽度
- `height`: 视频高度
- `fps`: 帧率
- `codec`: 视频编码
- `bitrate`: 码率
- `audio_codec`: 音频编码
- `audio_bitrate`: 音频码率
- `audio_sample_rate`: 音频采样率
- `audio_channels`: 音频声道数
- `file_size`: 文件大小（字节）
- `format`: 容器格式

**异常**:
- `FFmpegError`: 获取信息失败时抛出

**示例**:

```python
info = ffmpeg.get_video_info("input.mp4")
print(f"分辨率: {info['width']}x{info['height']}")
print(f"帧率: {info['fps']:.2f}fps")
print(f"编码: {info['codec']}")
```

---

## 3. VideoAnalyzer 类

视频分析器。

**位置**: `core/analyzer.py`

**构造函数**:

```python
def __init__(self, video_path: str)
```

| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**示例**:

```python
from core.analyzer import VideoAnalyzer

analyzer = VideoAnalyzer("input.mp4")
```

---

### 3.1 get_metadata()

获取视频元数据。

```python
def get_metadata(self) -> VideoMetadata
```

**返回**: `VideoMetadata` 对象

**异常**:
- `FileNotFoundError`: 视频文件不存在
- `RuntimeError`: 获取元数据失败

**示例**:

```python
analyzer = VideoAnalyzer("input.mp4")
metadata = analyzer.get_metadata()

print(f"时长: {metadata.duration:.2f}秒")
print(f"分辨率: {metadata.width}x{metadata.height}")
print(f"帧率: {metadata.fps}fps")
print(f"编码: {metadata.codec}")
print(f"文件大小: {metadata.file_size / 1024 / 1024:.2f}MB")
```

---

### 3.2 analyze_quality()

分析视频画面质量。

```python
def analyze_quality(self) -> QualityReport
```

**返回**: `QualityReport` 对象，包含各维度评分和综合评分

**算法说明**:
1. 从视频中均匀采样10帧（视频时长不足10秒时按实际时长采样）
2. 对每帧进行像素分析，计算亮度、对比度、饱和度、清晰度、噪点
3. 计算所有帧的平均值作为最终评分

**示例**:

```python
analyzer = VideoAnalyzer("input.mp4")
report = analyzer.analyze_quality()

print(f"亮度: {report.brightness:.2f}")
print(f"对比度: {report.contrast:.2f}")
print(f"饱和度: {report.saturation:.2f}")
print(f"清晰度: {report.sharpness:.2f}")
print(f"噪点: {report.noise_level:.2f}")
print(f"综合评分: {report.overall_score:.2f}/100")
```

---

### 3.3 detect_scenes()

检测视频场景切换。

```python
def detect_scenes(self) -> List[Scene]
```

**返回**: `Scene` 对象列表

**算法说明**:
1. 以每秒2帧的频率采样
2. 计算相邻帧的灰度图均方误差（MSE）
3. 当MSE超过阈值（0.05）时判定为场景切换
4. 根据MSE大小判断切换类型：<0.2为fade，否则为cut或dissolve

**示例**:

```python
analyzer = VideoAnalyzer("input.mp4")
scenes = analyzer.detect_scenes()

for i, scene in enumerate(scenes):
    print(f"场景{i+1}: {scene.start_time:.2f}s - {scene.end_time:.2f}s ({scene.scene_type})")
```

---

### 3.4 extract_keyframes()

提取关键帧。

```python
def extract_keyframes(self, count: int = 10) -> List[str]
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| count | int | 10 | 提取的关键帧数量 |

**返回**: 关键帧图片路径列表

**说明**: 关键帧在视频时间轴上均匀分布

**示例**:

```python
analyzer = VideoAnalyzer("input.mp4")
keyframes = analyzer.extract_keyframes(count=10)

for i, path in enumerate(keyframes):
    print(f"关键帧{i+1}: {path}")
```

---

## 4. VideoEditor 类

视频剪辑器。

**位置**: `core/editor.py`

**构造函数**:

```python
def __init__(
    self,
    config: Optional[EditConfig] = None,
    default_input_path: Optional[str] = None
)
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| config | Optional[EditConfig] | None | 剪辑配置，默认为标准配置 |
| default_input_path | Optional[str] | None | 默认输入视频路径 |

**示例**:

```python
from core.editor import VideoEditor, EditConfig

# 使用默认配置
editor = VideoEditor()

# 自定义配置
config = EditConfig(
    output_format="mp4",
    video_codec="libx265",
    crf=20
)
editor = VideoEditor(config=config)

# 设置默认输入路径
editor = VideoEditor(default_input_path="input.mp4")
```

---

### 4.1 cut()

剪切视频片段。

```python
def cut(
    self,
    start: float,
    end: float,
    output_path: str,
    input_path: Optional[str] = None
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| start | float | 开始时间（秒），必须 >= 0 |
| end | float | 结束时间（秒），必须 > start |
| output_path | str | 输出文件路径 |
| input_path | Optional[str] | 输入文件路径，若未指定则使用实例化时的默认路径 |

**返回**: 输出文件路径

**异常**:
- `ValueError`: 时间参数无效

**示例**:

```python
editor = VideoEditor()

# 方式1: 在方法中指定输入路径
editor.cut(10.0, 30.0, "cut.mp4", "input.mp4")

# 方式2: 使用默认输入路径
editor = VideoEditor(default_input_path="input.mp4")
editor.cut(10.0, 30.0, "cut.mp4")
```

---

### 4.2 concatenate()

拼接多个视频片段。

```python
def concatenate(self, clips: List[str], output_path: str) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| clips | List[str] | 视频片段路径列表，至少需要2个 |
| output_path | str | 输出文件路径 |

**返回**: 输出文件路径

**异常**:
- `ValueError`: 片段列表为空或不足

**示例**:

```python
editor = VideoEditor()
editor.concatenate(
    ["clip1.mp4", "clip2.mp4", "clip3.mp4"],
    "merged.mp4"
)
```

---

### 4.3 convert()

转换视频格式。

```python
def convert(
    self,
    input_path: str,
    output_format: str,
    output_path: str
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| input_path | str | 输入文件路径 |
| output_format | str | 目标格式（如 "mp4", "avi", "mkv"） |
| output_path | str | 输出文件路径 |

**返回**: 输出文件路径

**异常**:
- `ValueError`: 输出格式为空

**示例**:

```python
editor = VideoEditor()
editor.convert("input.avi", "mp4", "output.mp4")
```

---

### 4.4 resize()

调整视频尺寸。

```python
def resize(
    self,
    width: int,
    height: int,
    output_path: str,
    input_path: Optional[str] = None
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| width | int | 目标宽度，必须 > 0 |
| height | int | 目标高度，必须 > 0 |
| output_path | str | 输出文件路径 |
| input_path | Optional[str] | 输入文件路径 |

**返回**: 输出文件路径

**异常**:
- `ValueError`: 尺寸参数无效

**示例**:

```python
editor = VideoEditor()

# 调整到720p
editor.resize(1280, 720, "output_720p.mp4", "input.mp4")

# 调整到480p
editor.resize(640, 480, "output_480p.mp4", "input.mp4")
```

---

### 4.5 crop()

裁剪视频画面。

```python
def crop(
    self,
    x: int,
    y: int,
    width: int,
    height: int,
    output_path: str,
    input_path: Optional[str] = None
) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| x | int | 裁剪区域左上角X坐标，必须 >= 0 |
| y | int | 裁剪区域左上角Y坐标，必须 >= 0 |
| width | int | 裁剪区域宽度，必须 > 0 |
| height | int | 裁剪区域高度，必须 > 0 |
| output_path | str | 输出文件路径 |
| input_path | Optional[str] | 输入文件路径 |

**返回**: 输出文件路径

**异常**:
- `ValueError`: 裁剪参数无效

**示例**:

```python
editor = VideoEditor()

# 裁剪中心区域
editor.crop(100, 100, 400, 300, "cropped.mp4", "input.mp4")
```

---

### 4.6 extract_audio()

提取音频。

```python
def extract_audio(self, output_path: str, input_path: Optional[str] = None) -> str
```

| 参数 | 类型 | 说明 |
|------|------|------|
| output_path | str | 输出音频文件路径 |
| input_path | Optional[str] | 输入文件路径 |

**返回**: 输出文件路径

**示例**:

```python
editor = VideoEditor()
editor.extract_audio("audio.aac", "input.mp4")
```

---

### 4.7 add_audio()

添加音频到视频。

```python
def add_audio(
    self,
    audio_path: str,
    output_path: str,
    input_path: Optional[str] = None,
    volume: float = 1.0
) -> str
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| audio_path | str | - | 音频文件路径 |
| output_path | str | - | 输出文件路径 |
| input_path | Optional[str] | None | 视频文件路径 |
| volume | float | 1.0 | 音量倍率，0.5为半音量，2.0为两倍 |

**返回**: 输出文件路径

**异常**:
- `ValueError`: 音量参数无效

**示例**:

```python
editor = VideoEditor()

# 原始音量
editor.add_audio("bgm.mp3", "output_with_audio.mp4", "input.mp4")

# 半音量背景音乐
editor.add_audio("bgm.mp3", "output_soft.mp4", "input.mp4", volume=0.3)
```

---

## 5. VisionAnalyzer 类

AI视觉分析器，使用Claude API进行AI视觉分析。

**位置**: `ai/vision.py`

**构造函数**:

```python
def __init__(self, api_key: Optional[str] = None)
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| api_key | Optional[str] | None | API密钥，若未指定则从环境变量 `CLAUDE_API_KEY` 获取 |

**异常**:
- `ValueError`: 未提供API密钥且环境变量中也没有

**示例**:

```python
from ai.vision import VisionAnalyzer

# 从环境变量获取API密钥
analyzer = VisionAnalyzer()

# 直接传入API密钥
analyzer = VisionAnalyzer(api_key="sk-ant-...")
```

---

### 5.1 analyze_frame()

分析单帧画面。

```python
def analyze_frame(self, frame_path: str) -> FrameAnalysis
```

| 参数 | 类型 | 说明 |
|------|------|------|
| frame_path | str | 帧图片路径 |

**返回**: `FrameAnalysis` 对象

**说明**: 调用Claude API对单张图片进行视觉分析，返回描述、质量评分和问题列表。

**示例**:

```python
analyzer = VisionAnalyzer()
result = analyzer.analyze_frame("frame_0050.jpg")

print(f"描述: {result.description}")
print(f"质量评分: {result.quality_score}/100")
if result.issues:
    print(f"问题: {', '.join(result.issues)}")
```

---

### 5.2 analyze_video()

分析整个视频。

```python
def analyze_video(
    self,
    video_path: str,
    interval: float = 5.0,
    max_frames: int = 50
) -> VideoAnalysis
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| video_path | str | - | 视频文件路径 |
| interval | float | 5.0 | 采样间隔（秒） |
| max_frames | int | 50 | 最大分析帧数 |

**返回**: `VideoAnalysis` 对象

**说明**:
1. 使用 `VideoAnalyzer` 提取关键帧
2. 对每帧调用 `analyze_frame()` 进行AI分析
3. 汇总分析结果，生成摘要

**异常**:
- `FileNotFoundError`: 视频文件不存在

**示例**:

```python
analyzer = VisionAnalyzer()

# 每5秒分析一帧，最多50帧
result = analyzer.analyze_video("input.mp4", interval=5.0, max_frames=50)

print(f"分析帧数: {result.total_frames}")
print(f"整体质量: {result.overall_quality:.1f}/100")
print(f"摘要: {result.summary}")

# 查看每帧详情
for frame in result.frame_analyses[:5]:
    print(f"  帧{frame.frame_number}: {frame.description}")
```

---

### 5.3 generate_suggestions()

基于分析结果生成修改建议。

```python
def generate_suggestions(self, analysis: VideoAnalysis) -> List[Suggestion]
```

| 参数 | 类型 | 说明 |
|------|------|------|
| analysis | VideoAnalysis | 视频分析结果 |

**返回**: `Suggestion` 对象列表，按优先级排序

**示例**:

```python
analyzer = VisionAnalyzer()
analysis = analyzer.analyze_video("input.mp4")
suggestions = analyzer.generate_suggestions(analysis)

for s in suggestions:
    print(f"[{s.priority.upper()}] {s.title}")
    print(f"  {s.description}")
    if s.timestamp_start is not None:
        print(f"  时间范围: {s.timestamp_start:.1f}s - {s.timestamp_end:.1f}s")
```

---

### 5.4 describe_scene()

用自然语言描述场景。

```python
def describe_scene(
    self,
    frame_path: str,
    context: Optional[Dict[str, Any]] = None
) -> str
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| frame_path | str | - | 帧图片路径 |
| context | Optional[Dict[str, Any]] | None | 可选的上下文信息 |

**返回**: 场景描述文本

**context 可选键**:
- `video_title`: 视频标题
- `scene_type`: 场景类型
- `additional_info`: 附加信息

**示例**:

```python
analyzer = VisionAnalyzer()

# 基础描述
description = analyzer.describe_scene("frame_0050.jpg")
print(description)

# 带上下文
description = analyzer.describe_scene("frame_0050.jpg", {
    "video_title": "产品发布会",
    "scene_type": "开场",
    "additional_info": "这是视频的开场镜头"
})
print(description)
```

---

### 5.5 find_matching_segments()

根据描述查找视频中匹配的场景片段。

```python
def find_matching_segments(
    self,
    video_path: str,
    description: str,
    interval: float = 5.0,
    max_segments: int = 20
) -> List[SceneSegment]
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| video_path | str | - | 视频文件路径 |
| description | str | - | 场景描述关键词，如"骑车"、"室内" |
| interval | float | 5.0 | 采样间隔（秒） |
| max_segments | int | 20 | 最大返回片段数 |

**返回**: `SceneSegment` 对象列表

**示例**:

```python
analyzer = VisionAnalyzer()
segments = analyzer.find_matching_segments("input.mp4", "骑车")

for seg in segments:
    print(f"{seg.start_time:.1f}s - {seg.end_time:.1f}s: {seg.description}")
```

---

## 6. VideoDescriber 类

AI视频描述器，使用Claude API连续观看视频并生成时间线描述。

**位置**: `ai/vision.py`

**构造函数**:

```python
def __init__(self, api_key: Optional[str] = None)
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| api_key | Optional[str] | None | API密钥，若未指定则从环境变量 `CLAUDE_API_KEY` 获取 |

**示例**:

```python
from ai.vision import VideoDescriber

describer = VideoDescriber()
timeline = describer.describe_video("input.mp4", interval=3.0)
print(timeline.to_text())
```

---

### 6.1 describe_video()

描述视频并生成时间线。

```python
def describe_video(
    self,
    video_path: str,
    interval: float = 3.0,
    max_frames: int = 60
) -> VideoTimeline
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| video_path | str | - | 视频文件路径 |
| interval | float | 3.0 | 采样间隔（秒） |
| max_frames | int | 60 | 最大采样帧数 |

**返回**: `VideoTimeline` 对象

**示例**:

```python
describer = VideoDescriber()

# 每3秒采样一次，最多60帧
timeline = describer.describe_video("input.mp4", interval=3.0)

print(timeline.to_text())
# 输出:
# 视频时间线 (总时长: 2分30秒):
#   [0:00-0:15] 骑车穿过城市街道
#   [0:15-0:30] 进入室内场景
#   [0:30-1:00] 骑车下山
#
# 概要: 视频主要场景为户外，共4个片段
```

---

## 7. NLVideoEditor 类

自然语言视频编辑器，使用Claude API将自然语言命令转换为具体的视频编辑操作。

**位置**: `ai/nl_editor.py`

**构造函数**:

```python
def __init__(
    self,
    api_key: Optional[str] = None,
    default_input_path: Optional[str] = None,
    timeline: Optional[VideoTimeline] = None
)
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| api_key | Optional[str] | None | API密钥 |
| default_input_path | Optional[str] | None | 默认输入视频路径 |
| timeline | Optional[VideoTimeline] | None | 视频时间线，用于上下文感知编辑 |

**示例**:

```python
from ai.nl_editor import NLVideoEditor

editor = NLVideoEditor()
result = editor.edit("cut from 10 to 30 seconds", "input.mp4", "output.mp4")
print(result.success, result.output_path)
```

---

### 7.1 describe_video()

生成视频时间线描述。

```python
def describe_video(self, video_path: str, interval: float = 3.0) -> VideoTimeline
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| video_path | str | - | 视频文件路径 |
| interval | float | 3.0 | 采样间隔（秒） |

**返回**: `VideoTimeline` 对象

**示例**:

```python
editor = NLVideoEditor()
timeline = editor.describe_video("input.mp4")
print(timeline.to_text())
```

---

### 7.2 parse()

解析自然语言命令。

```python
def parse(self, nl_command: str, video_path: str) -> Intent
```

| 参数 | 类型 | 说明 |
|------|------|------|
| nl_command | str | 自然语言命令 |
| video_path | str | 视频文件路径 |

**返回**: `Intent` 对象

**示例**:

```python
editor = NLVideoEditor()
intent = editor.parse("cut from 10 to 30 seconds", "input.mp4")
print(intent.operation, intent.parameters)
# 输出: cut {'start': 10.0, 'end': 30.0}
```

---

### 7.3 execute()

执行编辑操作。

```python
def execute(self, intent: Intent, video_path: str, output_path: Optional[str] = None) -> ExecutionResult
```

| 参数 | 类型 | 说明 |
|------|------|------|
| intent | Intent | 编辑意图 |
| video_path | str | 输入视频路径 |
| output_path | Optional[str] | 输出路径 |

**返回**: `ExecutionResult` 对象

---

### 7.4 edit()

一键执行自然语言编辑（解析+执行）。

```python
def edit(self, nl_command: str, video_path: str, output_path: Optional[str] = None) -> ExecutionResult
```

| 参数 | 类型 | 说明 |
|------|------|------|
| nl_command | str | 自然语言命令 |
| video_path | str | 输入视频路径 |
| output_path | Optional[str] | 输出路径 |

**返回**: `ExecutionResult` 对象

**支持的命令**:

| 命令示例 | 操作 | 说明 |
|----------|------|------|
| "cut from 10 to 30 seconds" | cut | 剪切指定时间段 |
| "resize to 720p" | resize | 调整到720p分辨率 |
| "convert to mp4" | convert | 转换为MP4格式 |
| "extract audio" | extract_audio | 提取音频 |
| "骑车部分只保留开头和结尾" | compound | 复合操作：保留骑车段的头尾 |

**复合操作示例**:

```python
editor = NLVideoEditor()

# 先描述视频，建立上下文
timeline = editor.describe_video("input.mp4")
print(timeline.to_text())

# 基于时间线上下文执行编辑
result = editor.edit("骑车部分只保留开头和结尾", "input.mp4", "output.mp4")
print(result.success, result.output_path)
```

---

### 7.5 get_timeline()

获取当前视频时间线。

```python
def get_timeline(self) -> Optional[VideoTimeline]
```

**返回**: `VideoTimeline` 或 `None`

---

### 7.6 set_timeline()

设置视频时间线。

```python
def set_timeline(self, timeline: VideoTimeline) -> None
```

**示例**:

```python
editor = NLVideoEditor()
editor.set_timeline(timeline)
result = editor.edit("只保留开头和结尾", "input.mp4", "output.mp4")
```

---

## 8. CLI 类

命令行界面。

**位置**: `core/cli.py`

**构造函数**:

```python
def __init__(self)
```

**示例**:

```python
from core.cli import CLI

cli = CLI()
exit_code = cli.run()
```

---

### 6.1 run()

执行CLI命令。

```python
def run(self, args: Optional[List[str]] = None) -> int
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| args | Optional[List[str]] | None | 命令行参数列表，默认为 `sys.argv` |

**返回**: 退出代码（0表示成功，1表示失败）

**示例**:

```python
# 使用sys.argv
cli = CLI()
sys.exit(cli.run())

# 自定义参数
cli = CLI()
exit_code = cli.run(["analyze", "video.mp4", "--format", "json"])
```

---

### 6.2 parse_args()

解析命令行参数。

```python
def parse_args(self, args: Optional[List[str]] = None) -> argparse.Namespace
```

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| args | Optional[List[str]] | None | 命令行参数列表 |

**返回**: 解析后的 `Namespace` 对象

---

### 6.3 interactive_mode()

启动交互式模式。

```python
def interactive_mode(self) -> None
```

**交互命令**:
- 输入视频路径：分析该视频
- 输入 `quit` / `exit` / `q`：退出交互模式

---

## 7. CLI 命令详解

### 7.1 analyze 命令

分析视频文件。

```bash
video-tools analyze <video_path> [options]
```

**位置参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**选项**:
| 选项 | 缩写 | 类型 | 默认值 | 说明 |
|------|------|------|--------|------|
| --output | -o | str | - | 输出结果文件路径 |
| --format | -f | str | text | 输出格式 (json/markdown/text) |

**示例**:

```bash
# 基本分析
video-tools analyze input.mp4

# 输出为JSON格式
video-tools analyze input.mp4 --format json

# 保存到文件
video-tools analyze input.mp4 --output result.txt

# 保存为Markdown
video-tools analyze input.mp4 -f markdown -o report.md
```

**输出示例 (text格式)**:

```
==================================================
视频分析结果
==================================================

【基本信息】
  时长: 120.50 秒
  分辨率: 1920 x 1080
  帧率: 30.00 fps
  视频编码: h264
  音频编码: aac
  码率: 5000 kbps
  文件大小: 75.00 MB

【质量分析】
  亮度: 0.52
  对比度: 0.65
  饱和度: 0.58
  清晰度: 0.72
  噪点等级: 0.15
  综合评分: 68.25/100
==================================================
```

---

### 7.2 cut 命令

剪切视频片段。

```bash
video-tools cut <video_path> --start <seconds> --end <seconds> --output <output_path>
```

**位置参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**选项**:
| 选项 | 缩写 | 类型 | 必需 | 说明 |
|------|------|------|------|------|
| --start | -s | float | 是 | 开始时间（秒） |
| --end | -e | float | 是 | 结束时间（秒） |
| --output | -o | str | 是 | 输出文件路径 |

**示例**:

```bash
# 剪切10-30秒
video-tools cut input.mp4 --start 10 --end 30 --output cut.mp4

# 简写形式
video-tools cut input.mp4 -s 10 -e 30 -o cut.mp4
```

**输出示例**:

```
[FFmpeg] Cutting video from 10.0s to 30.0s (20.0s)
[FFmpeg] Video cut saved: cut.mp4
视频剪切成功!
输出文件: cut.mp4
时间范围: 10.0秒 -> 30.0秒
```

---

### 7.3 concat 命令

拼接视频片段。

```bash
video-tools concat <clip1> <clip2> ... --output <output_path>
```

**位置参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| clips | List[str] | 视频片段路径列表（至少2个） |

**选项**:
| 选项 | 缩写 | 类型 | 必需 | 说明 |
|------|------|------|------|------|
| --output | -o | str | 是 | 输出文件路径 |

**示例**:

```bash
# 拼接3个片段
video-tools concat clip1.mp4 clip2.mp4 clip3.mp4 --output merged.mp4

# 简写形式
video-tools concat clip1.mp4 clip2.mp4 clip3.mp4 -o merged.mp4
```

**输出示例**:

```
[FFmpeg] Concatenating 3 videos
[FFmpeg] Videos concatenated: merged.mp4
视频拼接成功!
输出文件: merged.mp4
已拼接 3 个片段
```

---

### 7.4 convert 命令

转换视频格式。

```bash
video-tools convert <video_path> --format <format> --output <output_path>
```

**位置参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**选项**:
| 选项 | 缩写 | 类型 | 必需 | 说明 |
|------|------|------|------|------|
| --format | -f | str | 是 | 目标格式（如 mp4, avi, mkv） |
| --output | -o | str | 是 | 输出文件路径 |

**示例**:

```bash
# AVI转MP4
video-tools convert input.avi --format mp4 --output output.mp4

# 简写形式
video-tools convert input.avi -f mp4 -o output.mp4
```

**输出示例**:

```
[FFmpeg] Converting input.avi to output.mp4 (codec: libx264)
[FFmpeg] Conversion complete: output.mp4
视频格式转换成功!
输出文件: output.mp4
目标格式: mp4
```

---

### 7.5 interactive 命令

启动交互式模式。

```bash
video-tools interactive
```

**示例**:

```bash
video-tools interactive
```

**交互示例**:

```
=== Video Tools 交互式模式 ===
输入视频路径开始分析，或输入 'quit' 退出

>>> input.mp4

正在分析: input.mp4

==================================================
视频分析结果
==================================================

【基本信息】
  文件: input.mp4
  时长: 120.50 秒
  分辨率: 1920 x 1080
  帧率: 30.00 fps
  视频编码: h264
  音频编码: aac
  文件大小: 75.00 MB

【质量分析】
  综合评分: 68.25/100
  亮度: 0.52
  对比度: 0.65
  ...

>>> quit
再见!
```

---

### 7.6 describe 命令

AI描述视频时间线。

```bash
video-tools describe <video_path> [options]
```

**位置参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| video_path | str | 视频文件路径 |

**选项**:
| 选项 | 缩写 | 类型 | 默认值 | 说明 |
|------|------|------|--------|------|
| --interval | -i | float | 3.0 | 采样间隔（秒） |
| --output | -o | str | - | 输出文件路径 |

**示例**:

```bash
# 描述视频（每3秒采样一次）
video-tools describe input.mp4

# 指定采样间隔
video-tools describe input.mp4 --interval 5.0

# 保存时间线到文件
video-tools describe input.mp4 --output timeline.txt
```

**输出示例**:

```
正在分析视频: input.mp4
这可能需要几分钟，请耐心等待...

视频时间线 (总时长: 2分30秒):
  [0:00-0:15] 骑车穿过城市街道
  [0:15-0:30] 进入室内场景
  [0:30-1:00] 骑车下山
  [1:00-1:15] 到达目的地

概要: 视频主要场景为户外，共4个片段
```

---

### 7.7 edit 命令

自然语言编辑视频。

```bash
video-tools edit [command] [options]
```

**位置参数**:
| 参数 | 类型 | 说明 |
|------|------|------|
| command | str | 自然语言编辑命令（可选） |

**选项**:
| 选项 | 缩写 | 类型 | 默认值 | 说明 |
|------|------|------|--------|------|
| --video | -v | str | - | 必需：输入视频文件路径 |
| --output | -o | str | - | 输出文件路径 |
| --describe | -d | flag | - | 先描述视频再编辑 |

**示例**:

```bash
# 基本编辑
video-tools edit "cut from 10 to 30 seconds" -v input.mp4 -o cut.mp4

# 先描述视频，再编辑
video-tools edit "骑车部分只保留开头和结尾" -v input.mp4 --describe -o output.mp4

# 不指定命令，仅描述视频
video-tools edit -v input.mp4 --describe
```

**先描述再编辑的输出示例**:

```
正在分析视频内容...

视频时间线:
视频时间线 (总时长: 2分30秒):
  [0:00-0:15] 骑车穿过城市街道
  [0:15-0:30] 进入室内场景
  [0:30-1:00] 骑车下山

请输入编辑命令（如：'骑车部分只保留开头和结尾'）
```

**支持的命令**:

| 命令示例 | 说明 |
|----------|------|
| "cut from 10 to 30 seconds" | 剪切10-30秒 |
| "resize to 720p" | 调整为720p |
| "convert to mp4" | 转换为MP4 |
| "extract audio" | 提取音频 |
| "骑车部分只保留开头和结尾" | 复合操作 |
| "删除中间部分" | 删除中间，保留头尾 |

---

## 8. 异常类

### 8.1 FFmpegError

FFmpeg操作异常。

```python
class FFmpegError(Exception):
    """FFmpeg操作异常"""
    pass
```

**触发场景**:
- FFmpeg/FFprobe命令执行失败
- 命令执行超时
- JSON解析失败

**示例**:

```python
from utils.ffmpeg import FFmpegWrapper, FFmpegError

ffmpeg = FFmpegWrapper()
try:
    ffmpeg.extract_frame("nonexistent.mp4", 0, "frame.jpg")
except FFmpegError as e:
    print(f"FFmpeg错误: {e}")
```

---

## 9. 完整使用示例

### 9.1 视频分析完整流程

```python
from core.analyzer import VideoAnalyzer

# 初始化分析器
analyzer = VideoAnalyzer("input.mp4")

# 获取元数据
metadata = analyzer.get_metadata()
print(f"视频: {metadata.width}x{metadata.height} @ {metadata.fps}fps")
print(f"时长: {metadata.duration:.2f}秒")

# 分析质量
quality = analyzer.analyze_quality()
print(f"质量评分: {quality.overall_score:.2f}/100")

# 检测场景
scenes = analyzer.detect_scenes()
print(f"检测到 {len(scenes)} 个场景")

# 提取关键帧
keyframes = analyzer.extract_keyframes(count=10)
print(f"提取了 {len(keyframes)} 个关键帧")
```

### 9.2 视频剪辑完整流程

```python
from core.editor import VideoEditor

editor = VideoEditor()

# 剪切
editor.cut(10.0, 30.0, "cut.mp4", "input.mp4")

# 拼接
editor.concatenate(["clip1.mp4", "clip2.mp4"], "merged.mp4")

# 格式转换
editor.convert("input.avi", "mp4", "output.mp4")

# 调整尺寸
editor.resize(1280, 720, "resized.mp4", "input.mp4")

# 裁剪
editor.crop(100, 100, 400, 300, "cropped.mp4", "input.mp4")

# 提取音频
editor.extract_audio("audio.aac", "input.mp4")

# 添加音频
editor.add_audio("bgm.mp3", "with_audio.mp4", "input.mp4", volume=0.5)
```

### 9.3 AI分析完整流程

```python
from ai.vision import VisionAnalyzer

analyzer = VisionAnalyzer()

# 分析单帧
frame_result = analyzer.analyze_frame("frame.jpg")
print(f"描述: {frame_result.description}")
print(f"评分: {frame_result.quality_score}/100")

# 分析整个视频
video_result = analyzer.analyze_video("input.mp4", interval=5.0)
print(f"整体质量: {video_result.overall_quality:.1f}/100")
print(f"摘要: {video_result.summary}")

# 生成建议
suggestions = analyzer.generate_suggestions(video_result)
for s in suggestions:
    print(f"[{s.priority}] {s.title}: {s.description}")

# 场景描述
description = analyzer.describe_scene("frame.jpg", {
    "video_title": "产品发布会"
})
print(description)
```

---

*文档版本: v0.2.0 | 最后更新: 2026-03-19*
