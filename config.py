"""配置管理模块 — 读写 data/config.json"""

import json
import os

DEFAULT_CONFIG = {
    "retention_days": 3,
    "hotkey": "ctrl+shift+v",
    "auto_start": True,
}

CONFIG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "config.json")


def _ensure_data_dir() -> None:
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)


def load() -> dict:
    """加载配置，文件不存在时返回默认值"""
    _ensure_data_dir()
    if not os.path.exists(CONFIG_PATH):
        save(DEFAULT_CONFIG)
        return dict(DEFAULT_CONFIG)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    merged = dict(DEFAULT_CONFIG)
    merged.update(data)
    return merged


def save(config: dict) -> None:
    """保存配置到文件"""
    _ensure_data_dir()
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def get(key: str):
    """读取单个配置项"""
    return load().get(key)


def set_(key: str, value) -> None:
    """设置单个配置项并保存"""
    cfg = load()
    cfg[key] = value
    save(cfg)
