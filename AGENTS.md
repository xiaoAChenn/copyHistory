# 历史粘贴板 — 项目指引

## 项目简介

Windows 桌面剪贴板管理工具。自动记录复制（Ctrl+C）的文字和图片，提供历史查阅、搜索和快速复用。

## 规范文档索引

| 文档 | 路径 | 说明 |
|------|------|------|
| 功能需求 | [docs/requirements.md](docs/requirements.md) | 用户故事、功能清单(P0/P1/P2)、验收标准 |
| 技术规范 | [docs/tech-spec.md](docs/tech-spec.md) | Python依赖、数据库表结构、模块接口、线程模型、打包配置 |
| UI设计规范 | [docs/design-spec.md](docs/design-spec.md) | 配色、字体、卡片布局、交互状态 |
| 执行计划 | [docs/execution-plan.md](docs/execution-plan.md) | 5阶段执行步骤与验证标准 |

## 开发日志

每日开发记录存放在 [devlog/](devlog/) 目录，文件名格式 `YYYY-MM-DD.md`。

## 项目结构

```
历史粘贴/
├── AGENTS.md              # 本文件
├── main.py                # 程序入口
├── config.py              # 配置读写
├── database.py            # SQLite 数据层
├── clipboard_monitor.py   # 剪贴板后台监控
├── cleanup_service.py     # 过期清理
├── hotkey_manager.py      # 全局快捷键
├── requirements.txt       # Python 依赖
├── gui/
│   ├── __init__.py
│   ├── main_window.py     # 主面板
│   ├── card_widget.py     # 历史卡片
│   ├── search_bar.py      # 搜索栏
│   ├── settings_dialog.py # 设置对话框
│   └── tray_icon.py       # 系统托盘
├── docs/                  # 规范文档
├── devlog/                # 开发日志
└── data/                  # 运行时数据（自动创建）
    ├── clipboard.db
    └── images/
```

## 开发约定

### 代码风格
- Python 代码遵循 PEP 8
- 类名用 PascalCase，函数/变量用 snake_case
- 不做过度抽象，代码保持简洁直白

### 开发流程
1. 查看 [docs/execution-plan.md](docs/execution-plan.md) 确认当前阶段
2. 阅读对应规范文档了解具体要求
3. 完成编码后更新开发日志 `devlog/YYYY-MM-DD.md`
4. 按阶段验证标准测试功能

### 安全约束
- 所有数据存储在本地 `data/` 目录
- 不上传任何内容到网络
- 图片仅存 PNG 格式
- 剪贴板读取仅限文字和位图

### 技术栈
- Python 3.11+
- PyQt6（GUI）
- SQLite（存储）
- pywin32（剪贴板）
- pynput（全局热键）
