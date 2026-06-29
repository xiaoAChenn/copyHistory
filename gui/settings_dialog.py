"""设置对话框 — 存储天数、快捷键、自启动、清空历史"""

import os
import sys

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QComboBox, QPushButton,
    QCheckBox, QMessageBox, QFrame,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

import config
import database


class SettingsDialog(QDialog):

    def __init__(self, parent=None, hotkey_manager=None):
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setFixedSize(380, 320)
        self.setStyleSheet("QDialog { background: #FFFFFF; }")

        self._cfg = config.load()
        self._hotkey_manager = hotkey_manager

        self._setup_ui()
        self._load_values()

    def _setup_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        title = QLabel("设置")
        title.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #1A1A1A;")
        layout.addWidget(title)

        # ---- 存储天数 ----
        row1 = QHBoxLayout()
        lbl1 = QLabel("存储天数")
        lbl1.setFont(QFont("Microsoft YaHei", 12))
        lbl1.setStyleSheet("color: #1A1A1A;")
        self.days_combo = QComboBox()
        self.days_combo.addItems(["1 天", "3 天", "5 天"])
        self.days_combo.setFont(QFont("Microsoft YaHei", 12))
        self.days_combo.setStyleSheet("""
            QComboBox {
                border: 1px solid #CCCCCC;
                border-radius: 4px;
                padding: 4px 8px;
                background: #FAFAFA;
            }
            QComboBox:hover {
                border-color: #333333;
            }
        """)
        row1.addWidget(lbl1)
        row1.addStretch()
        row1.addWidget(self.days_combo)
        layout.addLayout(row1)

        # ---- 快捷键 ----
        row2 = QHBoxLayout()
        lbl2 = QLabel("快捷键")
        lbl2.setFont(QFont("Microsoft YaHei", 12))
        lbl2.setStyleSheet("color: #1A1A1A;")
        self.hotkey_label = QLabel()
        self.hotkey_label.setFont(QFont("Microsoft YaHei", 12))
        self.hotkey_label.setStyleSheet("color: #888888;")
        row2.addWidget(lbl2)
        row2.addStretch()
        row2.addWidget(self.hotkey_label)
        layout.addLayout(row2)

        # ---- 开机自启 ----
        row3 = QHBoxLayout()
        lbl3 = QLabel("开机自启动")
        lbl3.setFont(QFont("Microsoft YaHei", 12))
        lbl3.setStyleSheet("color: #1A1A1A;")
        self.auto_start_check = QCheckBox("启用")
        self.auto_start_check.setFont(QFont("Microsoft YaHei", 12))
        self.auto_start_check.setStyleSheet("color: #1A1A1A;")
        row3.addWidget(lbl3)
        row3.addStretch()
        row3.addWidget(self.auto_start_check)
        layout.addLayout(row3)

        # 分隔线
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background: #E0E0E0; max-height: 1px;")
        layout.addWidget(line)

        # ---- 清空历史 ----
        clear_btn = QPushButton("清空全部历史")
        clear_btn.setFont(QFont("Microsoft YaHei", 12))
        clear_btn.setFixedHeight(36)
        clear_btn.setStyleSheet("""
            QPushButton {
                background: #FFFFFF;
                border: 1px solid #E53935;
                border-radius: 6px;
                color: #E53935;
            }
            QPushButton:hover {
                background: #FFF5F5;
            }
        """)
        clear_btn.clicked.connect(self._on_clear)
        layout.addWidget(clear_btn)

        layout.addStretch()

        # ---- 底部按钮 ----
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        cancel_btn = QPushButton("取消")
        cancel_btn.setFont(QFont("Microsoft YaHei", 12))
        cancel_btn.setFixedSize(80, 32)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background: #F5F5F5;
                border: none;
                border-radius: 6px;
                color: #555555;
            }
            QPushButton:hover {
                background: #EBEBEB;
            }
        """)
        cancel_btn.clicked.connect(self.reject)
        btn_row.addWidget(cancel_btn)

        save_btn = QPushButton("保存")
        save_btn.setFont(QFont("Microsoft YaHei", 12))
        save_btn.setFixedSize(80, 32)
        save_btn.setStyleSheet("""
            QPushButton {
                background: #1A1A1A;
                border: none;
                border-radius: 6px;
                color: #FFFFFF;
            }
            QPushButton:hover {
                background: #333333;
            }
        """)
        save_btn.clicked.connect(self._on_save)
        btn_row.addWidget(save_btn)

        layout.addLayout(btn_row)

    def _load_values(self) -> None:
        days = self._cfg.get("retention_days", 3)
        idx = {1: 0, 3: 1, 5: 2}.get(days, 1)
        self.days_combo.setCurrentIndex(idx)

        hotkey = self._cfg.get("hotkey", "ctrl+shift+v")
        display = hotkey.replace("ctrl", "Ctrl").replace("shift", "Shift").replace("alt", "Alt")
        self.hotkey_label.setText(display)

        self.auto_start_check.setChecked(self._cfg.get("auto_start", True))

    def _on_save(self) -> None:
        days_map = {0: 1, 1: 3, 2: 5}
        self._cfg["retention_days"] = days_map[self.days_combo.currentIndex()]
        self._cfg["auto_start"] = self.auto_start_check.isChecked()
        config.save(self._cfg)

        self._update_auto_start()

        # 通知主窗口刷新（应用新的存储天数清理）
        if self.parent() and hasattr(self.parent(), "refresh"):
            self.parent().refresh()

        self.accept()

    def _update_auto_start(self) -> None:
        startup_dir = os.path.join(
            os.environ.get("APPDATA", ""),
            "Microsoft", "Windows", "Start Menu", "Programs", "Startup"
        )
        shortcut_path = os.path.join(startup_dir, "历史粘贴板.lnk")

        if self._cfg.get("auto_start", True):
            try:
                import pythoncom
                from win32com.client import Dispatch

                pythoncom.CoInitialize()
                shell = Dispatch("WScript.Shell")
                shortcut = shell.CreateShortcut(shortcut_path)
                shortcut.TargetPath = sys.executable
                shortcut.Arguments = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "main.py"
                )
                shortcut.WorkingDirectory = os.path.dirname(
                    os.path.dirname(os.path.abspath(__file__))
                )
                shortcut.Save()
            except Exception:
                pass
        else:
            if os.path.exists(shortcut_path):
                try:
                    os.remove(shortcut_path)
                except OSError:
                    pass

    def _on_clear(self) -> None:
        reply = QMessageBox.question(
            self,
            "确认清空",
            "确定要清空全部历史记录吗？此操作不可恢复。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            image_paths = database.delete_all()
            for path in image_paths:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except OSError:
                        pass
            if self.parent() and hasattr(self.parent(), "refresh"):
                self.parent().refresh()
