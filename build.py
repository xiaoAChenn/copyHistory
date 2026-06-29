"""PyInstaller 打包脚本 — 生成可独立运行的程序目录"""

import PyInstaller.__main__
import os
import shutil
import glob
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(ROOT, "venv", "Lib", "site-packages")
QT6 = os.path.join(VENV, "PyQt6", "Qt6")
QT_BIN = os.path.join(QT6, "bin")

# 清理旧构建
for d in ["dist", "build"]:
    p = os.path.join(ROOT, d)
    try:
        if os.path.exists(p):
            shutil.rmtree(p)
    except PermissionError:
        print(f"警告：无法清理 {p}，文件可能被占用")

for f in os.listdir(ROOT):
    if f.endswith(".spec"):
        try:
            os.remove(os.path.join(ROOT, f))
        except Exception:
            pass

# 构建参数 — 不收集 PyQt6 二进制，我们手动处理
PyInstaller.__main__.run([
    os.path.join(ROOT, "main.py"),
    "--onedir",
    "--windowed",
    "--name=历史粘贴板",
    "--clean",
    "--noconfirm",
    # 排除冲突的 Qt DLL，避免 PyInstaller 收集错误版本的 MSVC 运行时
    f"--exclude-module=PyQt6.sip",
    "--hidden-import=win32timezone",
    "--hidden-import=PIL.Image",
    "--hidden-import=pynput.keyboard._win32",
    "--hidden-import=pynput.mouse._win32",
    "--hidden-import=pythoncom",
    "--hidden-import=pywintypes",
])

# === 手动部署所有依赖 ===
dist_base = os.path.join(ROOT, "dist", "历史粘贴板")
internal = os.path.join(dist_base, "_internal")

# 1. 复制 PyQt6 的所有 .pyd 文件
pyd_src = os.path.join(VENV, "PyQt6")
for name in glob.glob(os.path.join(pyd_src, "*.pyd")):
    shutil.copy2(name, os.path.join(internal, "PyQt6"))
# 同时复制到 internal 根目录（确保 Python 能找到）
for name in glob.glob(os.path.join(pyd_src, "*.pyd")):
    shutil.copy2(name, internal)

# 2. 复制 Qt6 所有二进制文件到 internal 根目录
for name in glob.glob(os.path.join(QT_BIN, "*.dll")):
    shutil.copy2(name, internal)

# 3. 复制 platforms 插件到 internal/platforms
plat_src = os.path.join(QT6, "plugins", "platforms")
plat_dst = os.path.join(internal, "platforms")
os.makedirs(plat_dst, exist_ok=True)
for name in os.listdir(plat_src):
    src = os.path.join(plat_src, name)
    if os.path.isfile(src):
        shutil.copy2(src, plat_dst)

# 4. 复制 PyQt6 的 .py 源码（含 __init__.py 的 find_qt()）
for name in glob.glob(os.path.join(pyd_src, "*.py")):
    shutil.copy2(name, os.path.join(internal, "PyQt6"))

print("\n打包完成！输出: " + dist_base)
print(f"  Qt DLLs: {len(glob.glob(os.path.join(internal, 'Qt6*.dll')))} 个")
print(f"  PyQt6 .pyd: {len(glob.glob(os.path.join(internal, 'PyQt6', '*.pyd')))} 个")
