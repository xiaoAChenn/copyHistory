"""单条历史卡片组件 — 支持文字和图片两种类型"""

import os

from PyQt6.QtWidgets import (
    QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QSizePolicy,
)
from PyQt6.QtCore import Qt, QSize, pyqtSignal
from PyQt6.QtGui import QPixmap, QFont, QCursor


class CardWidget(QFrame):
    """一条剪贴板历史记录卡片"""

    clicked = pyqtSignal(dict)
    pin_toggled = pyqtSignal(int, bool)
    delete_requested = pyqtSignal(int)

    def __init__(self, record: dict, parent=None):
        super().__init__(parent)
        self._record = record.copy()
        self._setup_ui()
        self._apply_styles()

    def _setup_ui(self) -> None:
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(12, 10, 8, 10)
        main_layout.setSpacing(10)

        # 左侧内容区域
        if self._record["type"] == "image":
            self._build_image_card(main_layout)
        else:
            self._build_text_card(main_layout)

        # 右侧操作区域
        action_layout = QVBoxLayout()
        action_layout.setSpacing(4)

        pin_char = "◆" if self._record["is_pinned"] else "◇"
        pin_hint = "取消置顶" if self._record["is_pinned"] else "置顶"
        pin_btn = QPushButton(pin_char)
        pin_btn.setFixedSize(QSize(28, 28))
        pin_btn.setToolTip(pin_hint)
        pin_btn.setObjectName("pinBtnOn" if self._record["is_pinned"] else "pinBtnOff")
        pin_btn.clicked.connect(self._on_pin)
        action_layout.addWidget(pin_btn)

        del_btn = QPushButton("✕")
        del_btn.setFixedSize(QSize(28, 28))
        del_btn.setToolTip("删除")
        del_btn.setObjectName("deleteBtn")
        del_btn.clicked.connect(lambda: self.delete_requested.emit(self._record["id"]))
        action_layout.addWidget(del_btn)

        action_layout.addStretch()
        main_layout.addLayout(action_layout)

    def _build_text_card(self, main_layout: QHBoxLayout) -> None:
        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)

        text = self._record.get("content", "")
        first_line = text.split("\n")[0]
        if len(first_line) > 60:
            first_line = first_line[:60] + "..."

        title = QLabel(first_line)
        title.setObjectName("cardTitle")
        title.setFont(QFont("Microsoft YaHei", 12))
        title.setWordWrap(False)
        content_layout.addWidget(title)

        if "\n" in text or len(text) > 60:
            rest = text[len(first_line):].strip()
            if rest:
                preview_text = rest[:50].replace("\n", " ")
                if len(rest) > 50:
                    preview_text += "..."
                preview = QLabel(preview_text)
                preview.setObjectName("cardPreview")
                content_layout.addWidget(preview)

        ts_label = QLabel(self._record["created_at"])
        ts_label.setObjectName("timestamp")
        ts_label.setFont(QFont("Microsoft YaHei", 10))
        content_layout.addWidget(ts_label)

        main_layout.addLayout(content_layout, stretch=1)
        self.setFixedHeight(72)

    def _build_image_card(self, main_layout: QHBoxLayout) -> None:
        content_layout = QVBoxLayout()
        content_layout.setSpacing(4)

        img_path = self._record.get("image_path", "")
        if os.path.exists(img_path):
            thumb = QLabel()
            pixmap = QPixmap(img_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaledToWidth(300, Qt.TransformationMode.SmoothTransformation)
                if pixmap.height() > 40:
                    pixmap = pixmap.copy(0, 0, pixmap.width(), min(pixmap.height(), 40))
                thumb.setPixmap(pixmap)
            thumb.setObjectName("imageThumb")
            content_layout.addWidget(thumb)
        else:
            title = QLabel("图片（已丢失）")
            title.setObjectName("cardTitle")
            title.setFont(QFont("Microsoft YaHei", 12))
            content_layout.addWidget(title)

        ts_label = QLabel(self._record["created_at"])
        ts_label.setObjectName("timestamp")
        ts_label.setFont(QFont("Microsoft YaHei", 10))
        content_layout.addWidget(ts_label)

        main_layout.addLayout(content_layout, stretch=1)
        self.setFixedHeight(72)

    def _apply_styles(self) -> None:
        self.setStyleSheet("""
            CardWidget {
                background: #F5F5F5;
                border-radius: 8px;
                border: 1px solid transparent;
            }
            CardWidget:hover {
                background: #EBEBEB;
                border-color: #D0D0D0;
            }
            QLabel#cardTitle {
                color: #1A1A1A;
            }
            QLabel#cardPreview {
                color: #888888;
                font-size: 11px;
            }
            QLabel#timestamp {
                color: #999999;
            }
            QPushButton#pinBtnOn {
                background: transparent;
                border: none;
                color: #FFB800;
                font-size: 16px;
            }
            QPushButton#pinBtnOff {
                background: transparent;
                border: none;
                color: #CCCCCC;
                font-size: 16px;
            }
            QPushButton#pinBtnOff:hover {
                color: #FFB800;
            }
            QPushButton#deleteBtn {
                background: transparent;
                border: none;
                color: #CCCCCC;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton#deleteBtn:hover {
                color: #E53935;
            }
        """)

    def _on_pin(self) -> None:
        new_state = not self._record["is_pinned"]
        self._record["is_pinned"] = new_state
        self.pin_toggled.emit(self._record["id"], new_state)

    def mousePressEvent(self, event) -> None:
        self.clicked.emit(self._record)
        super().mousePressEvent(event)
