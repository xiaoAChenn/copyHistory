# 技术规范 — 历史粘贴板

## 1. 运行时环境

| 项目 | 要求 |
|------|------|
| 操作系统 | Windows 10/11 (x64) |
| Python | 3.11+ |
| 包管理 | pip + venv |

## 2. Python 依赖

```
PyQt6>=6.5
pywin32>=305
pynput>=1.7.6
Pillow>=10.0
```

## 3. 数据库设计

### 3.1 数据库文件

`data/clipboard.db` — SQLite3 数据库

### 3.2 表结构

```sql
CREATE TABLE IF NOT EXISTS clipboard_history (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    type        TEXT    NOT NULL,  -- 'text' 或 'image'
    content     TEXT,              -- type='text' 时存储文字内容
    image_path  TEXT,              -- type='image' 时存储图片相对路径
    created_at  TEXT    NOT NULL,  -- ISO 8601 时间戳
    is_pinned   INTEGER DEFAULT 0  -- 0=未置顶, 1=已置顶
);

CREATE INDEX IF NOT EXISTS idx_created_at ON clipboard_history(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_is_pinned ON clipboard_history(is_pinned);
```

### 3.3 查询约定

- 列表查询：`ORDER BY is_pinned DESC, created_at DESC`
- 搜索查询：`WHERE type='text' AND content LIKE ?`
- 清理查询：`DELETE WHERE is_pinned=0 AND created_at < ?`

## 4. 配置文件

### 4.1 文件位置

`data/config.json`

### 4.2 数据结构

```json
{
  "retention_days": 3,
  "hotkey": "ctrl+shift+v",
  "auto_start": true
}
```

### 4.3 默认值

| 键 | 默认值 | 说明 |
|----|--------|------|
| retention_days | 3 | 1/3/5 天 |
| hotkey | ctrl+shift+v | 全局快捷键 |
| auto_start | true | 开机自启 |

## 5. 模块接口

### 5.1 Database 类

```python
class Database:
    def __init__(self, db_path: str)
    def add_text(self, content: str) -> int
    def add_image(self, image_path: str) -> int
    def get_all(self, search: str = "") -> list[dict]
    def pin(self, id: int, pinned: bool)
    def delete(self, id: int)
    def delete_expired(self, before_days: int) -> int
    def count(self) -> int
```

### 5.2 ClipboardMonitor 类

```python
class ClipboardMonitor(QThread):
    signal_new_item = pyqtSignal(dict)
    def run()
    def stop()
```

### 5.3 CleanupService 类

```python
class CleanupService(QTimer):
    def check_and_clean()
```

## 6. 线程模型

```
┌─────────────────┐     ┌──────────────────┐
│  主线程 (UI)     │     │  监控线程          │
│  - QApplication  │◄────│  - ClipboardMonitor│
│  - MainWindow    │信号  │  - 300ms 轮询      │
│  - TrayIcon      │     └──────────────────┘
│  - CleanupService│
└─────────────────┘
```

- 剪贴板监控在独立 QThread 中运行
- 通过 pyqtSignal 线程安全地通知 UI 线程
- CleanupService 使用 QTimer 在主线程执行

## 7. 错误处理策略

| 场景 | 处理方式 |
|------|----------|
| 剪贴板打开失败 | 静默重试，不弹窗 |
| 数据库写入失败 | 记录日志，不影响监控 |
| 图片保存失败 | 跳过该条记录 |
| 托盘图标加载失败 | 仍可窗口运行 |
| 快捷键注册冲突 | 提示用户更换 |

## 8. 打包配置 (PyInstaller)

```python
# build.py
PyInstaller.__main__.run([
    'main.py',
    '--onefile',
    '--windowed',
    '--name=历史粘贴板',
    '--add-data=data;data',
])
```
