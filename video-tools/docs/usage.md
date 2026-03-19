# 使用指南

> **文档版本**: v0.3.0
> **最后更新**: 2026-03-20
> **状态**: 已完善

---

## 目录

- [1. 安装指南](#1-安装指南)
- [2. 环境配置](#2-环境配置)
- [3. 快速开始](#3-快速开始)
- [4. 自然语言视频编辑](#4-自然语言视频编辑)
- [5. CLI命令详解](#5-cli命令详解)
- [6. 常见问题](#6-常见问题)
- [7. 使用示例](#7-使用示例)

---

## 1. 安装指南

### 1.1 系统要求

| 项目 | 要求 |
|------|------|
| Python | 3.10 或更高版本 |
| FFmpeg | 最新稳定版 |
| 操作系统 | Windows 11 / macOS 10.15+ / Ubuntu 20.04+ |
| 内存 | 最少 4GB，推荐 8GB 或以上 |
| 磁盘空间 | 最少 2GB（用于临时文件和处理） |

### 1.2 Windows 安装步骤

#### 步骤 1: 安装 Python

1. 访问 [Python 官网](https://www.python.org/downloads/)
2. 下载 Python 3.10 或更高版本的 Windows 安装程序
3. 运行安装程序，**务必勾选** "Add Python to PATH"
4. 验证安装:

```powershell
python --version
pip --version
```

#### 步骤 2: 安装 FFmpeg

**方式 A: 使用 winget (推荐)**

```powershell
winget install FFmpeg.FFmpeg
```

**方式 B: 使用 Chocolatey**

```powershell
choco install ffmpeg
```

**方式 C: 手动安装**

1. 访问 [FFmpeg 官网](https://ffmpeg.org/download.html)
2. 下载 Windows 构建版本 (essentials/build)
3. 解压到合适目录 (如 `C:\Program Files\FFmpeg`)
4. 将 `bin` 目录添加到系统 PATH
5. 验证安装:

```powershell
ffmpeg -version
ffprobe -version
```

#### 步骤 3: 克隆项目并安装依赖

```powershell
# 克隆项目
git clone <repository_url>
cd video-tools

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
.\venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

### 1.3 macOS 安装步骤

#### 步骤 1: 安装 Python

macOS 通常已预装 Python，可使用 Homebrew 安装:

```bash
# 安装 Homebrew (如果尚未安装)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装 Python
brew install python@3.10
```

#### 步骤 2: 安装 FFmpeg

```bash
# 使用 Homebrew 安装
brew install ffmpeg

# 验证安装
ffmpeg -version
```

#### 步骤 3: 克隆项目并安装依赖

```bash
# 克隆项目
git clone <repository_url>
cd video-tools

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 1.4 Linux (Ubuntu/Debian) 安装步骤

#### 步骤 1: 安装 Python

```bash
sudo apt update
sudo apt install python3.10 python3.10-venv python3-pip
```

#### 步骤 2: 安装 FFmpeg

```bash
sudo apt install ffmpeg

# 验证安装
ffmpeg -version
```

#### 步骤 3: 克隆项目并安装依赖

```bash
# 克隆项目
git clone <repository_url>
cd video-tools

# 创建虚拟环境
python3 -m venv venv

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 1.5 验证安装

安装完成后，运行以下命令验证:

```bash
# 进入项目目录
cd video-tools

# 激活虚拟环境 (Windows)
.\venv\Scripts\activate
# 或 Linux/macOS
source venv/bin/activate

# 验证 Python 模块导入
python -c "from core.analyzer import VideoAnalyzer; print('OK')"

# 验证 FFmpeg
ffmpeg -version | head -1

# 查看 CLI 帮助
python main.py --help
```

预期输出:

```
usage: video-tools [-h] {analyze,cut,concat,convert,interactive} ...
```

---

## 2. 环境配置

### 2.1 环境变量配置

#### 必须配置

| 环境变量 | 说明 | 获取方式 |
|----------|------|----------|
| `CLAUDE_API_KEY` | Claude API 密钥 | [ Anthropic Console](https://console.anthropic.com/) |

**配置方法**:

**Windows (PowerShell)**:

```powershell
# 临时设置 (当前会话有效)
$env:CLAUDE_API_KEY = "sk-ant-api03-xxxxx"

# 永久设置
[System.Environment]::SetEnvironmentVariable("CLAUDE_API_KEY", "sk-ant-api03-xxxxx", [System.EnvironmentVariableTarget]::User)
```

**Windows (CMD)**:

```cmd
setx CLAUDE_API_KEY "sk-ant-api03-xxxxx"
```

**Linux/macOS**:

```bash
# 临时设置 (当前会话有效)
export CLAUDE_API_KEY="sk-ant-api03-xxxxx"

# 永久设置 (添加到 ~/.bashrc 或 ~/.zshrc)
echo 'export CLAUDE_API_KEY="sk-ant-api03-xxxxx"' >> ~/.bashrc
source ~/.bashrc
```

#### 可选配置

| 环境变量 | 默认值 | 说明 |
|----------|--------|------|
| `FFMPEG_PATH` | "ffmpeg" | FFmpeg 可执行文件路径 |
| `FFPROBE_PATH` | "ffprobe" | FFprobe 可执行文件路径 |
| `VIDEO_TOOLS_TEMP` | "./temp" | 临时文件目录 |

### 2.2 配置文件

编辑 `config/settings.yaml` 来自定义配置:

```yaml
# FFmpeg 配置
ffmpeg:
  path: "ffmpeg"                    # FFmpeg路径
  timeout: 300                       # 超时时间（秒）
  temp_dir: "./temp"                 # 临时文件目录

# AI 配置
ai:
  provider: "claude"
  model: "claude-opus-4-6"
  max_tokens: 1024
  temperature: 0.7

# 视频分析配置
analysis:
  quality_threshold: 0.7
  scene_change_threshold: 0.5
  keyframe_count: 10
  supported_formats:
    - mp4
    - avi
    - mov
    - mkv
    - flv
    - wmv

# 视频剪辑配置
editor:
  default_format: "mp4"
  default_codec: "libx264"
  default_audio_codec: "aac"
  crf: 23

# 日志配置
logging:
  level: "INFO"
  file: "./video-tools.log"
```

### 2.3 API密钥获取

1. 访问 [Anthropic Console](https://console.anthropic.com/)
2. 注册账户或登录
3. 在 API Keys 页面创建新的 API Key
4. 复制密钥并配置到环境变量

---

## 3. 快速开始

### 3.1 基本用法

#### 分析视频

```bash
python main.py analyze input.mp4
```

**示例输出**:

```
正在分析视频: input.mp4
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

#### 剪切视频

```bash
python main.py cut input.mp4 --start 10 --end 30 --output cut.mp4
```

**示例输出**:

```
[FFmpeg] Cutting video from 10.0s to 30.0s (20.0s)
[FFmpeg] Video cut saved: cut.mp4
视频剪切成功!
输出文件: cut.mp4
时间范围: 10.0秒 -> 30.0秒
```

#### 拼接视频

```bash
python main.py concat clip1.mp4 clip2.mp4 clip3.mp4 --output merged.mp4
```

**示例输出**:

```
[FFmpeg] Concatenating 3 videos
[FFmpeg] Videos concatenated: merged.mp4
视频拼接成功!
输出文件: merged.mp4
已拼接 3 个片段
```

#### 格式转换

```bash
python main.py convert input.avi --format mp4 --output output.mp4
```

**示例输出**:

```
[FFmpeg] Converting input.avi to output.mp4 (codec: libx264)
[FFmpeg] Conversion complete: output.mp4
视频格式转换成功!
输出文件: output.mp4
目标格式: mp4
```

### 3.2 交互式模式

```bash
python main.py interactive
```

**示例会话**:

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

## 4. 自然语言视频编辑

### 4.1 概述

Video Tools 支持通过自然语言描述来编辑视频，无需用户指定具体的命令参数。系统会：

1. **理解意图** - AI 解析自然语言命令
2. **检测场景** - AI 分析视频内容，识别时间线
3. **执行操作** - 将命令转换为具体的剪辑操作

### 4.2 AI视频描述

首先，AI 可以"观看"视频并生成时间线描述：

```bash
video-tools describe input.mp4
```

**输出示例**：

```
视频时间线 (总时长: 2分30秒):
  [0:00-0:15] 骑车穿过城市街道
  [0:15-0:30] 进入室内场景
  [0:30-1:00] 骑车下山
  [1:00-1:15] 到达目的地

概要: 视频主要场景为户外，共4个片段
```

### 4.3 自然语言编辑命令

根据描述的视频内容，使用自然语言给出编辑指令：

```bash
# 基本编辑
video-tools edit "cut from 10 to 30 seconds" -v input.mp4 -o cut.mp4

# 语义理解编辑
video-tools edit "骑车部分只保留开头和结尾" -v input.mp4 -o output.mp4

# 先描述再编辑
video-tools edit "只保留开头和结尾" -v input.mp4 --describe -o output.mp4
```

### 4.4 支持的命令类型

| 命令类型 | 示例 | 说明 |
|----------|------|------|
| 剪切 | "cut from 10 to 30 seconds" | 剪切指定时间段 |
| 缩放 | "resize to 720p" | 调整分辨率 |
| 转换 | "convert to mp4" | 转换格式 |
| 提取音频 | "extract audio" | 提取音轨 |
| 复合操作 | "骑车部分只保留开头和结尾" | 复杂语义操作 |

### 4.5 复合操作示例

**场景**: 用户想对视频中"骑车"的部分进行处理，只保留每个骑车段落的开头和结尾（删除中间部分）。

```
用户: "骑车部分只保留开头和结尾"
      ↓
AI 理解: 需要识别视频中所有"骑车"的片段
      ↓
检测结果: [0:00-0:15]骑车, [0:30-1:00]骑车
      ↓
对每个骑车段保留30%开头+30%结尾
      ↓
拼接输出 → final.mp4
```

### 4.6 工作流程

```
1. 描述视频 → 建立时间线上下文
   video-tools describe input.mp4
   输出:
     [0:00-0:15] 骑车穿过城市街道
     [0:30-1:00] 骑车下山

2. 根据时间线给出编辑指令
   video-tools edit "骑车部分只保留开头和结尾" -v input.mp4 -d -o output.mp4

3. AI 自动执行复合剪辑
   - 识别骑车片段: [0:00-0:15], [0:30-1:00]
   - 处理每个片段的头尾
   - 拼接输出
```

---

## 5. CLI命令详解

### 5.1 analyze - 视频分析

分析视频的元数据、质量和场景。

```bash
video-tools analyze <video_path> [options]
```

**参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| video_path | string | 是 | 视频文件路径 |

**选项**:

| 选项 | 缩写 | 类型 | 默认值 | 说明 |
|------|------|------|--------|------|
| --output | -o | string | - | 输出结果文件路径 |
| --format | -f | string | text | 输出格式: json/markdown/text |

**示例**:

```bash
# 基本分析
video-tools analyze input.mp4

# 输出JSON格式
video-tools analyze input.mp4 --format json

# 输出Markdown格式
video-tools analyze input.mp4 -f markdown

# 保存到文件
video-tools analyze input.mp4 --output result.txt
```

### 4.2 cut - 视频剪切

剪切视频的指定片段。

```bash
video-tools cut <video_path> [options]
```

**参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| video_path | string | 是 | 视频文件路径 |

**选项**:

| 选项 | 缩写 | 类型 | 必需 | 说明 |
|------|------|------|------|------|
| --start | -s | float | 是 | 开始时间（秒） |
| --end | -e | float | 是 | 结束时间（秒） |
| --output | -o | string | 是 | 输出文件路径 |

**示例**:

```bash
# 剪切10-30秒
video-tools cut input.mp4 --start 10 --end 30 --output cut.mp4

# 从头开始
video-tools cut input.mp4 -s 0 -e 10 -o intro.mp4
```

### 4.3 concat - 视频拼接

拼接多个视频片段。

```bash
video-tools concat <clips...> [options]
```

**参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| clips | string[] | 是 | 视频片段路径（至少2个） |

**选项**:

| 选项 | 缩写 | 类型 | 必需 | 说明 |
|------|------|------|------|------|
| --output | -o | string | 是 | 输出文件路径 |

**示例**:

```bash
# 拼接3个片段
video-tools concat clip1.mp4 clip2.mp4 clip3.mp4 --output merged.mp4
```

### 4.4 convert - 格式转换

转换视频格式。

```bash
video-tools convert <video_path> [options]
```

**参数**:

| 参数 | 类型 | 必需 | 说明 |
|------|------|------|------|
| video_path | string | 是 | 视频文件路径 |

**选项**:

| 选项 | 缩写 | 类型 | 必需 | 说明 |
|------|------|------|------|------|
| --format | -f | string | 是 | 目标格式 |
| --output | -o | string | 是 | 输出文件路径 |

**示例**:

```bash
# AVI转MP4
video-tools convert input.avi -f mp4 -o output.mp4

# MOV转MP4
video-tools convert input.mov --format mp4 --output output.mp4
```

### 4.5 interactive - 交互模式

启动交互式命令行界面。

```bash
video-tools interactive
```

**交互命令**:

- 输入视频路径: 分析该视频
- `quit` / `exit` / `q`: 退出程序

---

## 6. 常见问题

### Q1: FFmpeg not found

**问题**: 运行时报错 `FFmpegError: Executable not found: ffmpeg`

**原因**: FFmpeg 未安装或未添加到系统 PATH

**解决方法**:

**Windows**:

```powershell
# 检查 FFmpeg 是否安装
where ffmpeg

# 如果没有，使用 winget 安装
winget install FFmpeg.FFmpeg

# 或手动添加到 PATH
$env:PATH += ";C:\Program Files\FFmpeg\bin"
```

**Linux/macOS**:

```bash
# 检查 FFmpeg 是否安装
which ffmpeg

# Ubuntu/Debian
sudo apt update && sudo apt install ffmpeg

# macOS
brew install ffmpeg
```

---

### Q2: API key invalid

**问题**: 报错 `ValueError: API key未提供。请设置CLAUDE_API_KEY环境变量或在初始化时传入api_key参数。`

**原因**: 未设置 `CLAUDE_API_KEY` 环境变量

**解决方法**:

```bash
# Linux/macOS
export CLAUDE_API_KEY="sk-ant-api03-xxxxx"

# Windows (PowerShell)
$env:CLAUDE_API_KEY = "sk-ant-api03-xxxxx"
```

---

### Q3: 视频格式不支持

**问题**: 报错 `FFmpegError: Command failed`

**原因**: 视频格式不受支持或文件损坏

**解决方法**:

```bash
# 先转换为MP4格式
video-tools convert input.xyz --format mp4 --output temp.mp4

# 然后对转换后的文件进行分析
video-tools analyze temp.mp4
```

---

### Q4: 磁盘空间不足

**问题**: 报错 `OSError: [Errno 28] No space left on device`

**原因**: 临时文件目录空间不足

**解决方法**:

```bash
# 清理临时文件
rm -rf ./temp

# 或更改临时文件目录
export VIDEO_TOOLS_TEMP=/path/to/large/disk/temp
```

---

### Q5: 内存不足 (OOM)

**问题**: 处理大文件时程序崩溃

**原因**: 视频文件过大，内存不足以处理

**解决方法**:

1. 使用流式处理（当前版本自动使用）
2. 先将大文件分割为小片段处理
3. 增加系统虚拟内存

---

### Q6: 权限拒绝

**问题**: 报错 `Permission denied`

**原因**: 没有写入输出目录的权限

**解决方法**:

```bash
# 检查目录权限
ls -la output_directory

# 修改权限
chmod 755 output_directory

# 或使用有权限的目录
video-tools cut input.mp4 -s 10 -e 20 -o /home/user/output/cut.mp4
```

---

### Q7: Import Error

**问题**: 报错 `ModuleNotFoundError: No module named 'xxx'`

**原因**: 依赖未安装

**解决方法**:

```bash
# 重新安装依赖
pip install -r requirements.txt

# 或安装特定依赖
pip install Pillow numpy scipy anthropic
```

---

### Q8: 超时错误

**问题**: 报错 `FFmpegError: Command timed out`

**原因**: 视频处理时间超过默认超时时间

**解决方法**:

编辑 `config/settings.yaml`:

```yaml
ffmpeg:
  timeout: 600  # 增加到600秒
```

或修改代码中的超时设置:

```python
from utils.ffmpeg import FFmpegWrapper

ffmpeg = FFmpegWrapper(timeout=600)
```

---

## 7. 使用示例

### 6.1 完整视频分析工作流

```bash
# 1. 分析视频
video-tools analyze input.mp4 --output analysis.txt

# 2. 检测场景
# (通过 analyze 命令的输出查看场景信息)

# 3. 剪切需要的片段
video-tools cut input.mp4 -s 10 -e 30 -o scene1.mp4
video-tools cut input.mp4 -s 45 -e 60 -o scene2.mp4

# 4. 拼接片段
video-tools concat scene1.mp4 scene2.mp4 -o final.mp4

# 5. 调整尺寸（如需要）
video-tools convert final.mp4 --format mp4 -o final_720p.mp4
```

### 6.2 批量处理

```bash
# 处理目录下所有MP4文件
for file in *.mp4; do
    echo "处理: $file"
    video-tools analyze "$file" --output "${file%.mp4}_analysis.txt"
done
```

### 6.3 使用 Python API

```python
from core.analyzer import VideoAnalyzer
from core.editor import VideoEditor
from ai.vision import VisionAnalyzer

# 分析视频
analyzer = VideoAnalyzer("input.mp4")
metadata = analyzer.get_metadata()
quality = analyzer.analyze_quality()
print(f"质量评分: {quality.overall_score}")

# 剪辑视频
editor = VideoEditor()
editor.cut(10, 30, "cut.mp4", "input.mp4")

# AI分析
vision = VisionAnalyzer()
result = vision.analyze_video("input.mp4")
print(f"AI分析: {result.summary}")
```

### 6.4 输出格式示例

#### JSON 输出

```json
{
  "metadata": {
    "duration": 120.5,
    "width": 1920,
    "height": 1080,
    "fps": 30.0,
    "codec": "h264",
    "bitrate": 5000000,
    "audio_codec": "aac",
    "file_size": 78645000
  },
  "quality": {
    "brightness": 0.52,
    "contrast": 0.65,
    "saturation": 0.58,
    "sharpness": 0.72,
    "noise_level": 0.15,
    "overall_score": 0.6825
  }
}
```

#### Markdown 输出

```markdown
# 视频分析报告

## 基本信息
- 时长: 120.50 秒
- 分辨率: 1920 x 1080
- 帧率: 30.00 fps
- 视频编码: h264
- 音频编码: aac
- 码率: 5000 kbps
- 文件大小: 75.00 MB

## 质量分析
- 亮度: 0.52
- 对比度: 0.65
- 饱和度: 0.58
- 清晰度: 0.72
- 噪点等级: 0.15
- 综合评分: 68.25/100
```

---

## 附录

### A. 支持的视频格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| MP4 | .mp4 | 最常用，推荐使用 |
| AVI | .avi | 较老但广泛支持 |
| MOV | .mov | QuickTime格式 |
| MKV | .mkv | Matroska容器 |
| FLV | .flv | Flash视频 |
| WMV | .wmv | Windows Media |

### B. 支持的音频格式

| 格式 | 扩展名 | 说明 |
|------|--------|------|
| AAC | .aac, .m4a | 推荐使用 |
| MP3 | .mp3 | 广泛支持 |
| WAV | .wav | 无损音频 |
| OGG | .ogg | 开源格式 |

### C. 联系方式

- 问题反馈: [GitHub Issues](https://github.com/your-repo/video-tools/issues)
- 文档改进: [GitHub PR](https://github.com/your-repo/video-tools/pulls)

---

*文档版本: v0.2.0 | 最后更新: 2026-03-19*
