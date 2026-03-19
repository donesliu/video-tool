# CLI Module
# 命令行界面模块

import argparse
import os
import sys
import json
from typing import Optional, List

from core.analyzer import VideoAnalyzer, VideoMetadata, QualityReport
from core.editor import VideoEditor
from ai.nl_editor import NLVideoEditor


class CLI:
    """命令行界面"""

    def __init__(self):
        """初始化CLI"""
        self.parser = self._build_parser()

    def _build_parser(self) -> argparse.ArgumentParser:
        """
        构建命令行解析器

        Returns:
            ArgumentParser: 参数解析器
        """
        parser = argparse.ArgumentParser(
            prog="video-tools",
            description="智能视频分析与剪辑工具"
        )

        subparsers = parser.add_subparsers(dest="command", help="可用命令")

        # analyze 命令
        analyze_parser = subparsers.add_parser("analyze", help="分析视频")
        analyze_parser.add_argument("video_path", help="视频文件路径")
        analyze_parser.add_argument("--output", "-o", help="输出结果文件路径")
        analyze_parser.add_argument("--format", "-f", choices=["json", "markdown", "text"],
                                    default="text", help="输出格式")

        # cut 命令
        cut_parser = subparsers.add_parser("cut", help="剪切视频")
        cut_parser.add_argument("video_path", help="视频文件路径")
        cut_parser.add_argument("--start", "-s", type=float, required=True, help="开始时间（秒）")
        cut_parser.add_argument("--end", "-e", type=float, required=True, help="结束时间（秒）")
        cut_parser.add_argument("--output", "-o", required=True, help="输出文件路径")

        # concat 命令
        concat_parser = subparsers.add_parser("concat", help="拼接视频")
        concat_parser.add_argument("clips", nargs="+", help="视频片段路径列表")
        concat_parser.add_argument("--output", "-o", required=True, help="输出文件路径")

        # convert 命令
        convert_parser = subparsers.add_parser("convert", help="转换视频格式")
        convert_parser.add_argument("video_path", help="视频文件路径")
        convert_parser.add_argument("--format", "-f", required=True, help="目标格式")
        convert_parser.add_argument("--output", "-o", required=True, help="输出文件路径")

        # interactive 命令
        subparsers.add_parser("interactive", help="交互式模式")

        # describe 命令
        describe_parser = subparsers.add_parser("describe", help="AI描述视频时间线")
        describe_parser.add_argument("video_path", help="视频文件路径")
        describe_parser.add_argument("--interval", "-i", type=float, default=3.0, help="采样间隔（秒），默认3秒")
        describe_parser.add_argument("--output", "-o", help="输出文件路径")

        # edit 命令
        edit_parser = subparsers.add_parser("edit", help="自然语言编辑视频")
        edit_parser.add_argument("command", nargs="?", help="自然语言编辑命令")
        edit_parser.add_argument("--video", "-v", required=True, help="输入视频文件路径")
        edit_parser.add_argument("--output", "-o", help="输出文件路径")
        edit_parser.add_argument("--describe", "-d", action="store_true", help="先描述视频再编辑")

        return parser

    def parse_args(self, args: Optional[List[str]] = None) -> argparse.Namespace:
        """
        解析命令行参数

        Args:
            args: 命令行参数列表

        Returns:
            Namespace: 解析结果
        """
        return self.parser.parse_args(args)

    def run(self, args: Optional[List[str]] = None) -> int:
        """
        执行CLI命令

        Args:
            args: 命令行参数列表

        Returns:
            int: 退出代码
        """
        parsed = self.parse_args(args)

        if not parsed.command:
            self.parser.print_help()
            return 0

        if parsed.command == "analyze":
            return self._handle_analyze(parsed)
        elif parsed.command == "cut":
            return self._handle_cut(parsed)
        elif parsed.command == "concat":
            return self._handle_concat(parsed)
        elif parsed.command == "convert":
            return self._handle_convert(parsed)
        elif parsed.command == "describe":
            return self._handle_describe(parsed)
        elif parsed.command == "interactive":
            self.interactive_mode()
            return 0
        elif parsed.command == "edit":
            return self._handle_edit(parsed)

        return 0

    def _handle_analyze(self, args: argparse.Namespace) -> int:
        """
        处理 analyze 命令

        Args:
            args: 解析后的参数

        Returns:
            int: 退出代码
        """
        video_path = args.video_path

        if not os.path.isfile(video_path):
            print(f"错误: 视频文件不存在: {video_path}")
            return 1

        print(f"正在分析视频: {video_path}")

        try:
            analyzer = VideoAnalyzer(video_path)
            metadata = analyzer.get_metadata()
            quality = analyzer.analyze_quality()

            result = self._format_analyze_result(metadata, quality, args.format)

            if args.output:
                self._write_output(args.output, result)
                print(f"结果已保存到: {args.output}")
            else:
                print(result)

            return 0
        except NotImplementedError as e:
            print(f"分析功能尚未实现: {e}")
            return 1
        except Exception as e:
            print(f"分析失败: {e}")
            return 1

    def _handle_cut(self, args: argparse.Namespace) -> int:
        """
        处理 cut 命令

        Args:
            args: 解析后的参数

        Returns:
            int: 退出代码
        """
        video_path = args.video_path

        if not os.path.isfile(video_path):
            print(f"错误: 视频文件不存在: {video_path}")
            return 1

        try:
            editor = VideoEditor()
            output_path = editor.cut(args.start, args.end, args.output)
            print(f"视频剪切成功!")
            print(f"输出文件: {output_path}")
            print(f"时间范围: {args.start}秒 -> {args.end}秒")
            return 0
        except NotImplementedError as e:
            print(f"剪切功能尚未实现: {e}")
            return 1
        except Exception as e:
            print(f"剪切失败: {e}")
            return 1

    def _handle_concat(self, args: argparse.Namespace) -> int:
        """
        处理 concat 命令

        Args:
            args: 解析后的参数

        Returns:
            int: 退出代码
        """
        clips = args.clips

        for clip in clips:
            if not os.path.isfile(clip):
                print(f"错误: 视频片段不存在: {clip}")
                return 1

        try:
            editor = VideoEditor()
            output_path = editor.concatenate(clips, args.output)
            print(f"视频拼接成功!")
            print(f"输出文件: {output_path}")
            print(f"已拼接 {len(clips)} 个片段")
            return 0
        except NotImplementedError as e:
            print(f"拼接功能尚未实现: {e}")
            return 1
        except Exception as e:
            print(f"拼接失败: {e}")
            return 1

    def _handle_convert(self, args: argparse.Namespace) -> int:
        """
        处理 convert 命令

        Args:
            args: 解析后的参数

        Returns:
            int: 退出代码
        """
        video_path = args.video_path

        if not os.path.isfile(video_path):
            print(f"错误: 视频文件不存在: {video_path}")
            return 1

        try:
            editor = VideoEditor()
            output_path = editor.convert(video_path, args.format, args.output)
            print(f"视频格式转换成功!")
            print(f"输出文件: {output_path}")
            print(f"目标格式: {args.format}")
            return 0
        except NotImplementedError as e:
            print(f"转换功能尚未实现: {e}")
            return 1
        except Exception as e:
            print(f"转换失败: {e}")
            return 1

    def _handle_describe(self, args: argparse.Namespace) -> int:
        """
        处理 describe 命令

        Args:
            args: 解析后的参数

        Returns:
            int: 退出代码
        """
        video_path = args.video_path

        if not os.path.isfile(video_path):
            print(f"错误: 视频文件不存在: {video_path}")
            return 1

        try:
            print(f"正在分析视频: {video_path}")
            print("这可能需要几分钟，请耐心等待...\n")

            nl_editor = NLVideoEditor()
            timeline = nl_editor.describe_video(video_path, interval=args.interval)

            # 显示时间线
            print(timeline.to_text())

            # 保存到文件
            if args.output:
                self._write_output(args.output, timeline.to_text())
                print(f"\n时间线已保存到: {args.output}")

            return 0

        except ValueError as e:
            print(f"配置错误: {e}")
            return 1
        except Exception as e:
            print(f"描述失败: {e}")
            return 1

    def _handle_edit(self, args: argparse.Namespace) -> int:
        """
        处理 edit 命令

        Args:
            args: 解析后的参数

        Returns:
            int: 退出代码
        """
        video_path = args.video

        if not os.path.isfile(video_path):
            print(f"错误: 视频文件不存在: {video_path}")
            return 1

        try:
            nl_editor = NLVideoEditor(default_input_path=video_path)

            # 如果指定了 --describe，先描述视频
            if args.describe:
                print("正在分析视频内容...\n")
                timeline = nl_editor.describe_video(video_path)
                print("视频时间线:")
                print(timeline.to_text())
                print()

                if not args.command:
                    print("请输入编辑命令（如：'骑车部分只保留开头和结尾'）")
                    return 0
                print(f"正在执行: {args.command}")
            else:
                if not args.command:
                    print("错误: 请提供编辑命令")
                    return 1
                print(f"正在解析命令: {args.command}")

            result = nl_editor.edit(args.command, video_path, args.output)

            if result.success:
                print(f"编辑成功!")
                print(f"输出文件: {result.output_path}")
                if result.warnings:
                    print(f"警告: {', '.join(result.warnings)}")
                return 0
            else:
                print(f"编辑失败: {result.error}")
                if result.warnings:
                    print(f"警告: {', '.join(result.warnings)}")
                return 1

        except ValueError as e:
            print(f"配置错误: {e}")
            return 1
        except Exception as e:
            print(f"编辑失败: {e}")
            return 1

    def _format_analyze_result(self, metadata: VideoMetadata, quality: QualityReport,
                                format: str) -> str:
        """
        格式化分析结果

        Args:
            metadata: 视频元数据
            quality: 质量报告
            format: 输出格式

        Returns:
            str: 格式化后的结果
        """
        if format == "json":
            result = {
                "metadata": {
                    "duration": metadata.duration,
                    "width": metadata.width,
                    "height": metadata.height,
                    "fps": metadata.fps,
                    "codec": metadata.codec,
                    "bitrate": metadata.bitrate,
                    "audio_codec": metadata.audio_codec,
                    "file_size": metadata.file_size
                },
                "quality": {
                    "brightness": quality.brightness,
                    "contrast": quality.contrast,
                    "saturation": quality.saturation,
                    "sharpness": quality.sharpness,
                    "noise_level": quality.noise_level,
                    "overall_score": quality.overall_score
                }
            }
            return json.dumps(result, indent=2, ensure_ascii=False)

        elif format == "markdown":
            lines = [
                "# 视频分析报告",
                "",
                "## 基本信息",
                f"- 时长: {metadata.duration:.2f} 秒",
                f"- 分辨率: {metadata.width} x {metadata.height}",
                f"- 帧率: {metadata.fps:.2f} fps",
                f"- 视频编码: {metadata.codec}",
                f"- 音频编码: {metadata.audio_codec}",
                f"- 码率: {metadata.bitrate} kbps",
                f"- 文件大小: {self._format_file_size(metadata.file_size)}",
                "",
                "## 质量分析",
                f"- 亮度: {quality.brightness:.2f}",
                f"- 对比度: {quality.contrast:.2f}",
                f"- 饱和度: {quality.saturation:.2f}",
                f"- 清晰度: {quality.sharpness:.2f}",
                f"- 噪点等级: {quality.noise_level:.2f}",
                f"- 综合评分: {quality.overall_score:.2f}/100",
                ""
            ]
            return "\n".join(lines)

        else:  # text
            lines = [
                "=" * 50,
                "视频分析结果",
                "=" * 50,
                "",
                "【基本信息】",
                f"  时长: {metadata.duration:.2f} 秒",
                f"  分辨率: {metadata.width} x {metadata.height}",
                f"  帧率: {metadata.fps:.2f} fps",
                f"  视频编码: {metadata.codec}",
                f"  音频编码: {metadata.audio_codec}",
                f"  码率: {metadata.bitrate} kbps",
                f"  文件大小: {self._format_file_size(metadata.file_size)}",
                "",
                "【质量分析】",
                f"  亮度: {quality.brightness:.2f}",
                f"  对比度: {quality.contrast:.2f}",
                f"  饱和度: {quality.saturation:.2f}",
                f"  清晰度: {quality.sharpness:.2f}",
                f"  噪点等级: {quality.noise_level:.2f}",
                f"  综合评分: {quality.overall_score:.2f}/100",
                "=" * 50
            ]
            return "\n".join(lines)

    def _format_file_size(self, size: int) -> str:
        """
        格式化文件大小

        Args:
            size: 文件大小（字节）

        Returns:
            str: 格式化后的大小字符串
        """
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} PB"

    def _write_output(self, output_path: str, content: str) -> None:
        """
        写入输出文件

        Args:
            output_path: 输出文件路径
            content: 文件内容
        """
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(content)

    def interactive_mode(self) -> None:
        """启动交互式模式"""
        print("=== Video Tools 交互式模式 ===")
        print("输入视频路径开始分析，或输入自然语言命令进行编辑，或输入 'quit' 退出\n")

        current_video: Optional[str] = None

        while True:
            try:
                user_input = input(">>> ").strip()

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("再见!")
                    break

                if not user_input:
                    continue

                # 检查是否是视频文件路径
                if os.path.isfile(user_input):
                    current_video = user_input
                    self._interactive_analyze(current_video)
                elif current_video:
                    # 使用自然语言编辑
                    self._interactive_edit(user_input, current_video)
                else:
                    print("请先输入视频文件路径，或直接输入自然语言编辑命令")

            except KeyboardInterrupt:
                print("\n再见!")
                break
            except EOFError:
                print("\n再见!")
                break
            except Exception as e:
                print(f"错误: {e}")

    def _interactive_analyze(self, video_path: str) -> None:
        """
        交互模式下分析视频

        Args:
            video_path: 视频文件路径
        """
        print(f"\n正在分析: {video_path}")

        try:
            analyzer = VideoAnalyzer(video_path)
            metadata = analyzer.get_metadata()
            quality = analyzer.analyze_quality()

            print("\n" + "=" * 50)
            print("视频分析结果")
            print("=" * 50)
            print(f"\n【基本信息】")
            print(f"  文件: {os.path.basename(video_path)}")
            print(f"  时长: {metadata.duration:.2f} 秒")
            print(f"  分辨率: {metadata.width} x {metadata.height}")
            print(f"  帧率: {metadata.fps:.2f} fps")
            print(f"  视频编码: {metadata.codec}")
            print(f"  音频编码: {metadata.audio_codec}")
            print(f"  文件大小: {self._format_file_size(metadata.file_size)}")

            print(f"\n【质量分析】")
            print(f"  综合评分: {quality.overall_score:.2f}/100")
            print(f"  亮度: {quality.brightness:.2f}")
            print(f"  对比度: {quality.contrast:.2f}")
            print(f"  饱和度: {quality.saturation:.2f}")
            print(f"  清晰度: {quality.sharpness:.2f}")
            print(f"  噪点等级: {quality.noise_level:.2f}")
            print("=" * 50 + "\n")

        except NotImplementedError as e:
            print(f"分析功能尚未实现: {e}")
        except Exception as e:
            print(f"分析失败: {e}")

    def _interactive_edit(self, command: str, video_path: str) -> None:
        """
        交互模式下使用自然语言编辑视频

        Args:
            command: 自然语言命令
            video_path: 视频文件路径
        """
        print(f"\n正在执行: {command}")

        try:
            nl_editor = NLVideoEditor(default_input_path=video_path)
            result = nl_editor.edit(command, video_path)

            if result.success:
                print(f"编辑成功!")
                print(f"输出文件: {result.output_path}")
                if result.warnings:
                    print(f"警告: {', '.join(result.warnings)}")
            else:
                print(f"编辑失败: {result.error}")
                if result.warnings:
                    print(f"警告: {', '.join(result.warnings)}")

        except ValueError as e:
            print(f"配置错误: {e}")
        except Exception as e:
            print(f"编辑失败: {e}")


def main():
    """CLI入口函数"""
    cli = CLI()
    sys.exit(cli.run())


if __name__ == "__main__":
    main()
