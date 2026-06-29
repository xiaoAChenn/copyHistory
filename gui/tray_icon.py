"""系统托盘模块 — 任务栏图标与右键菜单"""

from PyQt6.QtWidgets import QSystemTrayIcon, QMenu
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor, QFont, QAction
from PyQt6.QtCore import Qt


def _make_icon() -> QIcon:
    """绘制一个简易剪贴板图标（32x32）"""
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # 灰色圆角矩形背景
    painter.setBrush(QColor("#555555"))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawRoundedRect(2, 4, 28, 24, 5, 5)

    # 白色线条表示文字
    painter.setBrush(QColor("#FFFFFF"))
    painter.drawRoundedRect(7, 10, 18, 3, 1, 1)
    painter.drawRoundedRect(7, 15, 14, 3, 1, 1)
    painter.drawRoundedRect(7, 20, 16, 3, 1, 1)

    painter.end()
    return QIcon(pixmap)


class TrayIcon(QSystemTrayIcon):

    def __init__(self, main_window, parent=None):
        super().__init__(parent)
        self._window = main_window
        self.setIcon(_make_icon())
        self.setToolTip("历史粘贴板")

        # 右键菜单
        menu = QMenu()

        show_action = QAction("打开主面板")
        show_action.triggered.connect(self._show_window)
        menu.addAction(show_action)

        menu.addSeparator()

        settings_action = QAction("设置...")
        settings_action.triggered.connect(self._open_settings)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("退出")
        quit_action.triggered.connect(self._quit)
        menu.addAction(quit_action)

        self.setContextMenu(menu)

        # 左键点击
        self.activated.connect(self._on_activated)

    def _on_activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            self._toggle_window()

    def _show_window(self) -> None:
        self._window.show()
        self._window.raise_()
        self._window.activateWindow()

    def _toggle_window(self) -> None:
        if self._window.isVisible() and self._window.isActiveWindow():
            self._window.hide()
        else:
            self._show_window()

    def _open_settings(self) -> None:
        from gui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(self._window)
        dlg.exec()

    def _quit(self) -> None:
        from PyQt6.QtWidgets import QApplication
        QApplication.instance().quit()
