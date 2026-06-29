"""数据库操作层 — SQLite 存储剪贴板历史"""

import sqlite3
import os
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "clipboard.db")


def _ensure_dir() -> None:
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)


def _connect() -> sqlite3.Connection:
    _ensure_dir()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """建表（程序启动时调用）"""
    conn = _connect()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS clipboard_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            type        TEXT    NOT NULL,
            content     TEXT,
            image_path  TEXT,
            created_at  TEXT    NOT NULL,
            is_pinned   INTEGER DEFAULT 0
        )
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_created_at
        ON clipboard_history(created_at DESC)
    """)
    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_is_pinned
        ON clipboard_history(is_pinned)
    """)
    conn.commit()
    conn.close()


def add_text(content: str) -> int:
    """添加一条文字记录，返回新记录的 id"""
    conn = _connect()
    now = datetime.now().isoformat(sep=" ", timespec="seconds")
    cur = conn.execute(
        "INSERT INTO clipboard_history (type, content, created_at) VALUES (?, ?, ?)",
        ("text", content, now),
    )
    conn.commit()
    row_id = cur.lastrowid
    conn.close()
    return row_id


def add_image(image_path: str) -> int:
    """添加一条图片记录，返回新记录的 id"""
    conn = _connect()
    now = datetime.now().isoformat(sep=" ", timespec="seconds")
    cur = conn.execute(
        "INSERT INTO clipboard_history (type, image_path, created_at) VALUES (?, ?, ?)",
        ("image", image_path, now),
    )
    conn.commit()
    row_id = cur.lastrowid
    conn.close()
    return row_id


def get_all(search: str = "") -> list[dict]:
    """查询所有记录，支持关键词搜索文字内容"""
    conn = _connect()
    if search.strip():
        rows = conn.execute(
            "SELECT * FROM clipboard_history WHERE type='text' AND content LIKE ? "
            "ORDER BY is_pinned DESC, created_at DESC",
            (f"%{search}%",),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM clipboard_history ORDER BY is_pinned DESC, created_at DESC"
        ).fetchall()
    result = [dict(r) for r in rows]
    conn.close()
    return result


def get_by_id(record_id: int) -> dict | None:
    """根据 id 查询单条记录"""
    conn = _connect()
    row = conn.execute(
        "SELECT * FROM clipboard_history WHERE id=?", (record_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def set_pin(record_id: int, pinned: bool) -> None:
    """设置置顶状态"""
    conn = _connect()
    conn.execute(
        "UPDATE clipboard_history SET is_pinned=? WHERE id=?",
        (1 if pinned else 0, record_id),
    )
    conn.commit()
    conn.close()


def delete(record_id: int) -> dict | None:
    """删除一条记录，返回被删记录（以便清理图片文件）"""
    conn = _connect()
    row = conn.execute(
        "SELECT * FROM clipboard_history WHERE id=?", (record_id,)
    ).fetchone()
    if row is None:
        conn.close()
        return None
    conn.execute("DELETE FROM clipboard_history WHERE id=?", (record_id,))
    conn.commit()
    conn.close()
    return dict(row)


def delete_all() -> list[dict]:
    """清空所有记录，返回所有图片路径列表以便清理"""
    conn = _connect()
    image_rows = conn.execute(
        "SELECT image_path FROM clipboard_history WHERE type='image'"
    ).fetchall()
    paths = [r["image_path"] for r in image_rows if r["image_path"]]
    conn.execute("DELETE FROM clipboard_history")
    conn.commit()
    conn.close()
    return paths


def delete_expired(retention_days: int) -> list[dict]:
    """删除超过保留天数的非置顶记录，返回被删记录列表"""
    cutoff = (datetime.now() - timedelta(days=retention_days)).isoformat(
        sep=" ", timespec="seconds"
    )
    conn = _connect()
    rows = conn.execute(
        "SELECT * FROM clipboard_history WHERE is_pinned=0 AND created_at < ?",
        (cutoff,),
    ).fetchall()
    deleted = [dict(r) for r in rows]
    conn.execute(
        "DELETE FROM clipboard_history WHERE is_pinned=0 AND created_at < ?",
        (cutoff,),
    )
    conn.commit()
    conn.close()
    return deleted


def count() -> int:
    """返回记录总数"""
    conn = _connect()
    row = conn.execute("SELECT COUNT(*) as cnt FROM clipboard_history").fetchone()
    conn.close()
    return row["cnt"]
