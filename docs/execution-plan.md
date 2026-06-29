# 分阶段执行计划 — 历史粘贴板

---

## 阶段 1：项目骨架 + 数据层

> **目标**：跑起来一个空壳，数据库可读写
> **预计文件**：requirements.txt, config.py, database.py, main.py

### 任务清单

- [ ] 1.1 创建项目目录结构（docs/ devlog/ gui/ data/）
- [ ] 1.2 编写 requirements.txt
- [ ] 1.3 编写 config.py（默认值、读取、写入 JSON）
- [ ] 1.4 编写 database.py（建表、增删改查）
- [ ] 1.5 编写 gui/__init__.py（空文件）
- [ ] 1.6 编写 main.py 骨架（QApplication 启动/退出）
- [ ] 1.7 创建开发日志 devlog/YYYY-MM-DD.md

### 验证标准

```
python main.py
# 预期：无报错退出，data/ 下生成 clipboard.db，包含 clipboard_history 表
```

---

## 阶段 2：剪贴板监控 + 清理服务

> **目标**：复制内容能被自动记录，过期数据能被清理
> **预计文件**：clipboard_monitor.py, cleanup_service.py, 修改 main.py

### 任务清单

- [ ] 2.1 编写 clipboard_monitor.py（QThread 后台轮询，支持文字+图片）
- [ ] 2.2 编写 cleanup_service.py（QTimer 定时清理）
- [ ] 2.3 集成到 main.py（启动监控线程和清理定时器）
- [ ] 2.4 更新开发日志

### 验证标准

```
# 1. 复制一段文字 → data/clipboard.db 中 type='text' 有记录
# 2. 复制一张图片 → data/images/ 下有对应 .png 文件
# 3. 手动修改数据库时间为 4 天前 → 重启程序 → 记录被清理
```

---

## 阶段 3：主窗口 GUI

> **目标**：能看到历史记录，能搜索、置顶、删除
> **预计文件**：gui/card_widget.py, gui/search_bar.py, gui/main_window.py, 修改 main.py

### 任务清单

- [ ] 3.1 编写 gui/card_widget.py（文字卡片 + 图片卡片组件）
- [ ] 3.2 编写 gui/search_bar.py（搜索输入框 + 防抖）
- [ ] 3.3 编写 gui/main_window.py（列表容器、排序、置顶、删除、重新复制）
- [ ] 3.4 集成到 main.py
- [ ] 3.5 更新开发日志

### 验证标准

```
# 1. 运行程序 → 主窗口显示所有历史卡片
# 2. 搜索 "test" → 列表实时过滤
# 3. 置顶某条 → 排序到最前
# 4. 删除某条 → 列表中消失
# 5. 点击文字卡片 → Ctrl+V 粘贴出对应文字
```

---

## 阶段 4：系统托盘 + 全局快捷键 + 设置界面

> **目标**：完整的用户交互闭环
> **预计文件**：gui/tray_icon.py, hotkey_manager.py, gui/settings_dialog.py, 修改 main.py

### 任务清单

- [ ] 4.1 编写 gui/tray_icon.py（托盘图标、右键菜单、左键显隐主窗口）
- [ ] 4.2 编写 hotkey_manager.py（pynput 全局热键监听）
- [ ] 4.3 编写 gui/settings_dialog.py（天数、快捷键、自启动、清空）
- [ ] 4.4 集成到 main.py
- [ ] 4.5 更新开发日志

### 验证标准

```
# 1. 托盘图标出现 → 右键菜单有效 → 左键切换主窗口显隐
# 2. 按 Ctrl+Shift+V → 主面板弹出
# 3. 修改设置 → 重启后设置保持
# 4. 开启自启 → 启动文件夹有快捷方式
```

---

## 阶段 5：打磨 + 打包

> **目标**：交付成品 .exe
> **预计文件**：build.py, 修改各处细节

### 任务清单

- [ ] 5.1 整体联调，修复边界问题
- [ ] 5.2 美化 UI 细节（动画、过渡效果）
- [ ] 5.3 编写 build.py 打包脚本
- [ ] 5.4 生成单文件 .exe
- [ ] 5.5 纯净环境测试
- [ ] 5.6 更新开发日志

### 验证标准

```
# 1. 双击 .exe → 托盘图标出现
# 2. 执行全部 V1-V11 验收测试
```
