"""主面板窗口 — 历史记录卡片列表"""

import os
import io

from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QScrollArea, QLabel, QMessageBox,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QPixmap
import win32clipboard
import win32con

import database
from gui.card_widget import CardWidget
from gui.search_bar import SearchBar


class MainWindow(QMainWindow):
    """剪贴板历史主面板"""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("历史粘贴板")
        self.resize(440, 640)
        self.setMinimumSize(340, 420)

        self._cards: list[CardWidget] = []
        self._toast_timer: QTimer | None = None

        self._setup_ui()
        self._load_records()

    def _setup_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 12, 12, 12)
        root.setSpacing(10)

        # 搜索栏
        self.search_bar = SearchBar()
        self.search_bar.search_changed.connect(self._on_search)
        root.addWidget(self.search_bar)

        # 滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        scroll.setStyleSheet("QScrollArea { background: transparent; }")

        self.card_container = QWidget()
        self.card_container.setObjectName("cardContainer")
        self.card_layout = QVBoxLayout(self.card_container)
        self.card_layout.setContentsMargins(0, 0, 0, 0)
        self.card_layout.setSpacing(8)

        # 空状态提示
        self.empty_label = QLabel("暂无历史记录\n\n按 Ctrl+C 复制内容后会自动出现在这里")
        self.empty_label.setFont(QFont("Microsoft YaHei", 12))
        self.empty_label.setStyleSheet("color: #BBBBBB; padding: 60px 20px;")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.card_layout.addWidget(self.empty_label)

        self.card_layout.addStretch()

        scroll.setWidget(self.card_container)
        root.addWidget(scroll, stretch=1)

        # 底部状态栏
        self.status_label = QLabel()
        self.status_label.setFont(QFont("Microsoft YaHei", 10))
        self.status_label.setStyleSheet("color: #999999; padding: 4px 0;")
        root.addWidget(self.status_label)

        self.setStyleSheet("""
            QMainWindow {
                background: #FFFFFF;
            }
            QWidget#cardContainer {
                background: transparent;
            }
            QScrollBar:vertical {
                background: transparent;
                width: 6px;
            }
            QScrollBar::handle:vertical {
                background: #CCCCCC;
                border-radius: 3px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0;
            }
        """)

    # ---- 数据加载 ----

    def _load_records(self, search: str = "") -> None:
        self._clear_cards()
        records = database.get_all(search)

        self.empty_label.setVisible(len(records) == 0)

        for r in records:
            card = CardWidget(r)
            card.clicked.connect(self._on_card_clicked)
            card.pin_toggled.connect(self._on_pin_toggled)
            card.delete_requested.connect(self._on_delete)
            # 插入到 stretch 之前
            self.card_layout.insertWidget(self.card_layout.count() - 1, card)
            self._cards.append(card)
        self._update_status()

    def _clear_cards(self) -> None:
        for card in self._cards:
            self.card_layout.removeWidget(card)
            card.deleteLater()
        self._cards.clear()

    def _update_status(self) -> None:
        total = database.count()
        self.status_label.setText(f"共 {total} 条记录")

    # ---- 交互处理 ----

    def _on_search(self, text: str) -> None:
        self._load_records(text)

    def _on_card_clicked(self, record: dict) -> None:
        if record["type"] == "text":
            self._copy_text_to_clipboard(record.get("content", ""))
            self._show_toast("已复制到剪贴板")
        elif record["type"] == "image":
            img_path = record.get("image_path", "")
            if os.path.exists(img_path):
                self._copy_image_to_clipboard(img_path)
                self._show_toast("图片已复制到剪贴板")

    def _on_pin_toggled(self, record_id: int, pinned: bool) -> None:
        database.set_pin(record_id, pinned)
        self._load_records(self.search_bar.text())

    def _on_delete(self, record_id: int) -> None:
        deleted = database.delete(record_id)
        if deleted and deleted.get("image_path"):
            img_path = deleted["image_path"]
            if os.path.exists(img_path):
                try:
                    os.remove(img_path)
                except OSError:
                    pass
        self._load_records(self.search_bar.text())

    def _show_toast(self, message: str) -> None:
        """在状态栏短暂显示提示"""
        self.status_label.setText(message)
        if self._toast_timer is not None:
            self._toast_timer.stop()
        self._toast_timer = QTimer(self)
        self._toast_timer.setSingleShot(True)
        self._toast_timer.timeout.connect(self._update_status)
        self._toast_timer.start(1500)

    # ---- 剪贴板写入 ----

    def _copy_text_to_clipboard(self, text: str) -> None:
        try:
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardText(text, win32con.CF_UNICODETEXT)
            win32clipboard.CloseClipboard()
        except Exception:
            try:
                win32clipboard.CloseClipboard()
            except Exception:
                pass

    def _copy_image_to_clipboard(self, image_path: str) -> None:
        try:
            from PIL import Image as PILImage
            img = PILImage.open(image_path).convert("RGB")
            output = io.BytesIO()
            img.save(output, format="BMP")
            bmp_data = output.getvalue()[14:]

            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32con.CF_DIB, bmp_data)
            win32clipboard.CloseClipboard()
        except Exception:
            try:
                win32clipboard.CloseClipboard()
            except Exception:
                pass

    # ---- 窗口事件 ----

    def closeEvent(self, event) -> None:
        """关闭窗口时隐藏到托盘而非退出"""
        event.ignore()
        self.hide()

    # ---- 公开方法 ----

    def refresh(self) -> None:
        self._load_records(self.search_bar.text())
