"""程序入口 — 历史粘贴板"""

import sys
import os

# 在 PyInstaller 打包环境下，预先设置 Qt DLL 搜索路径
_frozen = getattr(sys, "frozen", False)
if _frozen:
    _meipass = getattr(sys, "_MEIPASS", "")
    _paths = [
        _meipass,
        os.path.join(_meipass, "PyQt6"),
        os.path.join(_meipass, "PyQt6", "Qt6"),
        os.path.join(_meipass, "PyQt6", "Qt6", "bin"),
    ]
    for _p in _paths:
        if os.path.isdir(_p):
            try:
                os.add_dll_directory(_p)
            except (OSError, AttributeError):
                pass
            if _p not in os.environ.get("PATH", ""):
                os.environ["PATH"] = _p + os.pathsep + os.environ.get("PATH", "")

from PyQt6.QtWidgets import QApplication
import database
import config
from clipboard_monitor import ClipboardMonitor
from cleanup_service import CleanupService
from hotkey_manager import HotkeyManager
from gui.main_window import MainWindow
from gui.tray_icon import TrayIcon


def main() -> None:
    database.init_db()

    app = QApplication(sys.argv)
    app.setApplicationName("历史粘贴板")
    app.setQuitOnLastWindowClosed(False)

    # ---- 主窗口 ----
    window = MainWindow()

    # ---- 全局快捷键 ----
    hotkey_mgr = HotkeyManager()
    cfg = config.load()
    hotkey_mgr.set_hotkey(cfg.get("hotkey", "ctrl+shift+v"))
    hotkey_mgr.triggered.connect(lambda: _toggle_window(window))

    # 将 hotkey_manager 挂到 window 上，方便 settings dialog 访问
    window._hotkey_manager = hotkey_mgr

    # ---- 系统托盘 ----
    tray = TrayIcon(window)

    # 需要在 TrayIcon 中打开设置时传入 hotkey_manager
    # 重写 _open_settings 引用
    def open_settings_with_hotkey():
        from gui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(window, hotkey_manager=hotkey_mgr)
        dlg.exec()

    tray._open_settings = open_settings_with_hotkey
    tray.show()

    # ---- 剪贴板监控 ----
    monitor = ClipboardMonitor()

    def on_new_item(item: dict) -> None:
        if item["type"] == "text":
            database.add_text(item["content"])
        elif item["type"] == "image":
            database.add_image(item["image_path"])
        window.refresh()

    monitor.signal_new_item.connect(on_new_item)
    monitor.start()

    # ---- 清理服务 ----
    cleaner = CleanupService()
    cleaner.check_and_clean()
    cleaner.start()

    # ---- 启动 ----
    window.show()
    print(f"[启动] 记录数：{database.count()}，配置：{cfg}")

    sys.exit(app.exec())


def _toggle_window(window: MainWindow) -> None:
    if window.isVisible() and window.isActiveWindow():
        window.hide()
    else:
        window.show()
        window.raise_()
        window.activateWindow()


if __name__ == "__main__":
    main()
