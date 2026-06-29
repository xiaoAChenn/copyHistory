"""PyInstaller 运行时钩子 — 在导入 PyQt6 前设置 DLL 搜索路径"""

import os
import sys


def _add_dll_dir(path: str) -> None:
    """将目录加入 Windows DLL 搜索路径"""
    if sys.platform != "win32":
        return
    # 添加到 PATH
    if path not in os.environ.get("PATH", ""):
        os.environ["PATH"] = path + os.pathsep + os.environ.get("PATH", "")
    # Windows 8.1+ DLL 搜索
    try:
        os.add_dll_directory(path)
    except (OSError, AttributeError):
        pass


_meipass = getattr(sys, "_MEIPASS", None)
if _meipass:
    # 主 _internal 目录
    _add_dll_dir(_meipass)

    # PyQt6/Qt6/bin 目录（Qt DLL 所在位置）
    qt6_bin = os.path.join(_meipass, "PyQt6", "Qt6", "bin")
    if os.path.isdir(qt6_bin):
        _add_dll_dir(qt6_bin)

    # PyQt6 目录本身（可能有 DLL 被复制到这里）
    pyqt6_dir = os.path.join(_meipass, "PyQt6")
    if os.path.isdir(pyqt6_dir):
        _add_dll_dir(pyqt6_dir)
