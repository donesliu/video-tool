# Video Tools

> 智能视频分析与剪辑工具

## 项目简介

Video Tools 是一个可在终端运行的视频分析和剪辑工具，集成AI视觉分析能力，让用户能够：

- 分析视频文件的元数据和质量
- **AI观看视频并生成时间线描述**
- **通过自然语言指令执行视频剪辑操作**
- 获取AI提供的视频修改建议

## 功能特性

- **视频分析**: 元数据提取、质量分析、场景检测、关键帧提取
- **AI时间线描述**: AI连续观看视频，生成带时间戳的场景叙事
- **自然语言编辑**: "骑车部分只保留开头和结尾"等语义指令
- **AI智能建议**: 基于分析结果，AI给出具体的修改建议
- **视频剪辑**: 剪切、拼接、格式转换、缩放裁剪、音频处理
- **命令行交互**: 简洁易用的CLI界面，支持交互式操作

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 安装FFmpeg

确保系统已安装FFmpeg并添加到PATH环境变量。

### 基本用法

```bash
# 分析视频
python main.py analyze /path/to/video.mp4

# AI描述视频时间线
python main.py describe /path/to/video.mp4

# 自然语言编辑
python main.py edit "cut from 10 to 30 seconds" -v /path/to/video.mp4 -o cut.mp4

# 语义编辑（先描述再编辑）
python main.py edit "骑车部分只保留开头和结尾" -v /path/to/video.mp4 --describe -o output.mp4

# 交互式模式
python main.py interactive
```

### 自然语言编辑示例

```bash
# 先描述视频，了解内容
$ video-tools describe input.mp4
视频时间线 (总时长: 2分30秒):
  [0:00-0:15] 骑车穿过城市街道
  [0:15-0:30] 进入室内场景
  [0:30-1:00] 骑车下山

# 根据时间线给出编辑指令
$ video-tools edit "骑车部分只保留开头和结尾" -v input.mp4 -o output.mp4
编辑成功!
输出文件: output.mp4
```

## 项目结构

```
video-tools/
├── core/           # 核心功能模块
├── ai/             # AI集成模块
│   ├── vision.py   # AI视觉分析（VisionAnalyzer, VideoDescriber）
│   └── nl_editor.py # 自然语言编辑（NLVideoEditor）
├── utils/          # 工具函数
├── tests/          # 测试文件
├── docs/           # 文档
├── config/         # 配置文件
└── main.py         # 程序入口
```

## 开发指南

详见 [docs/usage.md](docs/usage.md)

## 文档

- [需求文档](SPEC.md) - 功能需求和规格说明
- [架构文档](docs/architecture.md) - 技术架构设计
- [API文档](docs/api.md) - 模块API参考
- [使用指南](docs/usage.md) - 详细使用说明
- [测试计划](docs/test-plan.md) - 测试用例和计划

## 许可证

MIT License

## 版本

当前版本: v0.3.0
