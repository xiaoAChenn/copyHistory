"""过期清理服务 — 定时删除超过保留天数的非置顶记录"""

import os

from PyQt6.QtCore import QTimer

import database
import config


class CleanupService(QTimer):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.timeout.connect(self.check_and_clean)
        # 启动时立即执行一次，之后每 1 小时执行
        self.setInterval(60 * 60 * 1000)

    def check_and_clean(self) -> int:
        """执行清理，返回删除的条数"""
        days = config.get("retention_days")
        deleted = database.delete_expired(days)

        # 清理图片文件
        for record in deleted:
            if record.get("image_path") and os.path.exists(record["image_path"]):
                try:
                    os.remove(record["image_path"])
                except OSError:
                    pass

        return len(deleted)
