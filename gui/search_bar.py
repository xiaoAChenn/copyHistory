"""搜索栏组件 — 带防抖的实时搜索输入框"""

from PyQt6.QtWidgets import QLineEdit
from PyQt6.QtCore import QTimer, pyqtSignal
from PyQt6.QtGui import QFont


class SearchBar(QLineEdit):
    """搜索输入框，输入内容后 300ms 防抖触发搜索"""

    search_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setPlaceholderText("搜索历史记录...")
        self.setClearButtonEnabled(True)
        font = QFont("Microsoft YaHei", 12)
        self.setFont(font)
        self.setFixedHeight(40)

        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(300)
        self._debounce.timeout.connect(self._emit_search)
        self.textChanged.connect(self._on_text_changed)

        self.setStyleSheet("""
            QLineEdit {
                border: 1px solid #CCCCCC;
                border-radius: 8px;
                padding: 6px 12px;
                background: #FAFAFA;
                color: #1A1A1A;
            }
            QLineEdit:focus {
                border-color: #333333;
                background: #FFFFFF;
            }
        """)

    def _on_text_changed(self, text: str) -> None:
        self._debounce.start()

    def _emit_search(self) -> None:
        self.search_changed.emit(self.text())
