# File Utilities Module
# 文件处理工具

import os
import shutil
from typing import List, Optional
from pathlib import Path


def ensure_dir(path: str) -> str:
    """
    确保目录存在，不存在则创建

    Args:
        path: 目录路径

    Returns:
        str: 目录路径

    Raises:
        ValueError: 路径无效时
    """
    if not path:
        raise ValueError("路径不能为空")

    path_obj = Path(path)

    # 如果是文件路径，获取其父目录
    if path_obj.is_file():
        path_obj = path_obj.parent

    path_obj.mkdir(parents=True, exist_ok=True)
    return str(path_obj)


def get_file_extension(path: str) -> str:
    """
    获取文件扩展名（不含点）

    Args:
        path: 文件路径

    Returns:
        str: 扩展名（不含点），无扩展名返回空字符串
    """
    if not path:
        return ""

    path_obj = Path(path)
    ext = path_obj.suffix
    # 去掉前导点
    return ext[1:] if ext.startswith('.') else ext


def get_file_size(path: str) -> int:
    """
    获取文件大小（字节）

    Args:
        path: 文件路径

    Returns:
        int: 文件大小（字节）

    Raises:
        FileNotFoundError: 文件不存在时
        ValueError: 路径无效时
    """
    if not path:
        raise ValueError("路径不能为空")

    path_obj = Path(path)
    if not path_obj.exists():
        raise FileNotFoundError(f"文件不存在: {path}")

    if path_obj.is_dir():
        raise ValueError(f"路径是目录而非文件: {path}")

    return path_obj.stat().st_size


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小为人类可读格式（如 1.5MB）

    Args:
        size_bytes: 字节大小

    Returns:
        str: 格式化后的字符串（如 1.5MB, 2.3GB）
    """
    if size_bytes < 0:
        return "0B"

    units = ['B', 'KB', 'MB', 'GB', 'TB', 'PB']
    unit_index = 0
    size = float(size_bytes)

    while size >= 1024.0 and unit_index < len(units) - 1:
        size /= 1024.0
        unit_index += 1

    if unit_index == 0:
        return f"{int(size)}{units[unit_index]}"
    else:
        return f"{size:.2f}{units[unit_index]}"


def list_video_files(directory: str, extensions: Optional[List[str]] = None) -> List[str]:
    """
    列出目录下的视频文件

    Args:
        directory: 目录路径
        extensions: 允许的扩展名列表（如 ['mp4', 'avi', 'mkv']），
                    为 None 时使用默认视频扩展名

    Returns:
        List[str]: 视频文件路径列表（按修改时间排序）
    """
    if not directory:
        raise ValueError("目录路径不能为空")

    dir_path = Path(directory)
    if not dir_path.exists():
        raise FileNotFoundError(f"目录不存在: {directory}")

    if not dir_path.is_dir():
        raise ValueError(f"路径不是目录: {directory}")

    # 默认视频扩展名
    if extensions is None:
        extensions = ['mp4', 'avi', 'mkv', 'mov', 'wmv', 'flv', 'webm', 'm4v', 'mpg', 'mpeg', '3gp', 'ts']

    # 统一转为小写
    extensions = [ext.lower() if not ext.startswith('.') else ext[1:].lower() for ext in extensions]

    video_files = []
    for ext in extensions:
        # 使用 glob 模式匹配
        pattern = f"*.{ext}"
        video_files.extend(dir_path.glob(pattern))
        # 同时匹配大写扩展名
        pattern_upper = f"*.{ext.upper()}"
        video_files.extend(dir_path.glob(pattern_upper))

    # 去重并按修改时间排序
    unique_files = list(set(video_files))
    unique_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

    return [str(f) for f in unique_files]


def clean_temp_files(temp_dir: str) -> int:
    """
    清理临时文件目录

    Args:
        temp_dir: 临时目录路径

    Returns:
        int: 删除的文件数量

    Raises:
        FileNotFoundError: 目录不存在时
        ValueError: 路径无效或指向文件时
    """
    if not temp_dir:
        raise ValueError("临时目录路径不能为空")

    dir_path = Path(temp_dir)
    if not dir_path.exists():
        raise FileNotFoundError(f"目录不存在: {temp_dir}")

    if not dir_path.is_dir():
        raise ValueError(f"路径不是目录: {temp_dir}")

    count = 0
    try:
        # 遍历目录内容
        for item in dir_path.iterdir():
            try:
                if item.is_file():
                    item.unlink()
                    count += 1
                elif item.is_dir():
                    # 递归删除子目录
                    shutil.rmtree(item)
                    count += 1
            except (PermissionError, OSError):
                # 忽略无法删除的文件
                continue
    except (PermissionError, OSError):
        # 忽略访问错误
        pass

    return count


def copy_file(src: str, dst: str) -> str:
    """
    复制文件

    Args:
        src: 源文件路径
        dst: 目标文件路径（可以是完整路径或目录路径）

    Returns:
        str: 目标文件路径

    Raises:
        FileNotFoundError: 源文件不存在时
        ValueError: 路径无效时
    """
    if not src:
        raise ValueError("源文件路径不能为空")

    if not dst:
        raise ValueError("目标文件路径不能为空")

    src_path = Path(src)
    if not src_path.exists():
        raise FileNotFoundError(f"源文件不存在: {src}")

    if not src_path.is_file():
        raise ValueError(f"源路径不是文件: {src}")

    dst_path = Path(dst)

    # 如果目标路径是目录，则在目录下创建同名文件
    if dst_path.is_dir() or dst.endswith(os.sep) or '.' not in Path(dst).name:
        dst_path = dst_path / src_path.name

    # 确保目标目录存在
    dst_path.parent.mkdir(parents=True, exist_ok=True)

    # 复制文件
    shutil.copy2(src, dst_path)

    return str(dst_path)
