"""剪贴板监控模块 — 后台线程检测文字和图片复制"""

import time
import os
import hashlib
from datetime import datetime

from PyQt6.QtCore import QThread, pyqtSignal
import win32clipboard
from PIL import Image
import win32con


IMAGES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "images")


def _ensure_images_dir() -> None:
    os.makedirs(IMAGES_DIR, exist_ok=True)


class ClipboardMonitor(QThread):
    signal_new_item = pyqtSignal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._running = False
        self._last_text: str | None = None
        self._last_image_hash: str | None = None

    def run(self) -> None:
        self._running = True
        self._last_text = None
        self._last_image_hash = None

        while self._running:
            try:
                self._check_clipboard()
            except Exception:
                pass
            time.sleep(0.3)

    def stop(self) -> None:
        self._running = False

    def _check_clipboard(self) -> None:
        try:
            win32clipboard.OpenClipboard()
        except Exception:
            return

        try:
            # 检查位图
            if win32clipboard.IsClipboardFormatAvailable(win32con.CF_BITMAP):
                try:
                    data_handle = win32clipboard.GetClipboardData(win32con.CF_BITMAP)
                    if data_handle:
                        self._handle_image()
                except Exception:
                    pass
            # 检查文字（图片优先，因为有时图片也有 CF_TEXT）
            elif win32clipboard.IsClipboardFormatAvailable(win32con.CF_UNICODETEXT):
                try:
                    text = win32clipboard.GetClipboardData(win32con.CF_UNICODETEXT)
                    if text and text != self._last_text:
                        self._last_text = text
                        self._last_image_hash = None
                        self.signal_new_item.emit({"type": "text", "content": text})
                except Exception:
                    pass
        finally:
            win32clipboard.CloseClipboard()

    def _handle_image(self) -> None:
        """将剪贴板位图保存为 PNG 并去重"""
        _ensure_images_dir()

        import win32ui
        import win32gui

        try:
            # 从剪贴板获取位图句柄
            win32clipboard.CloseClipboard()
            win32clipboard.OpenClipboard()
            data_handle = win32clipboard.GetClipboardData(win32con.CF_BITMAP)

            if not data_handle:
                return

            # 用 Pillow 通过 DIB 方式获取图片更可靠
            # 先用 pywin32 获取位图到内存，再用 PIL 计算哈希
            from io import BytesIO

            # 方法：从剪贴板获取图片，用 PIL ImageGrab
            from PIL import ImageGrab
            img = ImageGrab.grabclipboard()

            if img is None:
                return

            # 计算哈希去重
            img_bytes = img.tobytes()
            img_hash = hashlib.md5(img_bytes).hexdigest()
            if img_hash == self._last_image_hash:
                return
            self._last_image_hash = img_hash
            self._last_text = None

            # 保存图片
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            filename = f"clip_{timestamp}.png"
            filepath = os.path.join(IMAGES_DIR, filename)
            img.save(filepath, "PNG")

            self.signal_new_item.emit({"type": "image", "image_path": filepath})

        except Exception:
            pass
