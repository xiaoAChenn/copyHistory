"""全局快捷键管理器 — 基于 pynput 的全局热键监听"""

from PyQt6.QtCore import QObject, pyqtSignal
from pynput import keyboard
from pynput.keyboard import Key, KeyCode


# 修饰键映射（使用规范形式，匹配左右两侧）
_KEY_MAP = {
    "ctrl": Key.ctrl,
    "shift": Key.shift,
    "alt": Key.alt,
    "win": Key.cmd,
}


def _parse_hotkey(hotkey_str: str) -> frozenset:
    """将 'ctrl+shift+v' 转为 pynput 的按键集合"""
    parts = hotkey_str.lower().strip().split("+")
    keys = set()
    for p in parts:
        p = p.strip()
        if p in _KEY_MAP:
            keys.add(_KEY_MAP[p])
        elif len(p) == 1:
            keys.add(KeyCode.from_char(p))
        else:
            try:
                keys.add(getattr(Key, p))
            except AttributeError:
                pass
    return frozenset(keys)


class HotkeyManager(QObject):
    """全局热键管理器，pynput 后台监听"""

    triggered = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._listener: keyboard.GlobalHotKeys | None = None
        self._current_hotkey: str = "ctrl+shift+v"
        self._start_listener()

    def set_hotkey(self, hotkey_str: str) -> None:
        """更换快捷键"""
        self._current_hotkey = hotkey_str
        self._stop_listener()
        self._start_listener()

    def current_hotkey(self) -> str:
        return self._current_hotkey

    def _start_listener(self) -> None:
        try:
            keys = _parse_hotkey(self._current_hotkey)
            self._listener = keyboard.GlobalHotKeys({keys: self._on_triggered})
            self._listener.start()
        except Exception:
            self._listener = None

    def _stop_listener(self) -> None:
        if self._listener is not None:
            try:
                self._listener.stop()
            except Exception:
                pass
            self._listener = None

    def _on_triggered(self) -> None:
        self.triggered.emit()
