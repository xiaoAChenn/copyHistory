"""启动器 — 双击此文件启动历史粘贴板"""

import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
python_exe = os.path.join(ROOT, "venv", "Scripts", "pythonw.exe")
main_py = os.path.join(ROOT, "main.py")

subprocess.Popen(
    [python_exe, main_py],
    cwd=ROOT,
    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
)
