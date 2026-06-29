"""cx_Freeze 打包脚本"""

import sys, os
from cx_Freeze import setup, Executable

ROOT = os.path.dirname(os.path.abspath(__file__))

build_options = {
    "packages": [
        "os", "sys", "sqlite3", "hashlib", "datetime", "json", "io",
        "PyQt6", "PyQt6.QtCore", "PyQt6.QtGui", "PyQt6.QtWidgets",
        "win32clipboard", "win32con", "win32gui", "win32ui",
        "PIL", "PIL.Image", "PIL.ImageGrab",
        "pynput", "pynput.keyboard", "pynput.mouse",
        "pythoncom", "pywintypes",
    ],
    "includes": [
        "database", "config", "clipboard_monitor", "cleanup_service",
        "hotkey_manager",
        "gui", "gui.main_window", "gui.card_widget", "gui.search_bar",
        "gui.settings_dialog", "gui.tray_icon",
    ],
    "include_files": [],
    "excludes": [
        "tkinter", "unittest", "email", "http", "xmlrpc",
    ],
}

executables = [
    Executable(
        os.path.join(ROOT, "main.py"),
        base="Win32GUI" if sys.platform == "win32" else None,
        target_name="历史粘贴板",
    ),
]

setup(
    name="历史粘贴板",
    version="1.0",
    description="Windows 剪贴板管理工具",
    options={"build_exe": build_options},
    executables=executables,
)
