# -*- coding: utf-8 -*-
"""TWRP Maker 入口（命令行启动，便于调试）。"""

import os
import sys

# 让打包后的 exe 也能找到 app 包
BASE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
if BASE not in sys.path:
    sys.path.insert(0, BASE)


def resource(*parts):
    """定位打包进 exe 的资源。"""
    if getattr(sys, "frozen", False):
        return os.path.join(BASE, *parts)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), *parts)


def main():
    ramdisk = resource("resources", "universal_ramdisk.bin")
    if not os.path.exists(ramdisk):
        try:
            import tkinter.messagebox as mb
            import tkinter as tk
            r = tk.Tk(); r.withdraw()
            mb.showerror("缺少资源", "找不到通用 ramdisk：\n%s\n\n请确认 resources 文件夹完整。" % ramdisk)
        except Exception:
            print("缺少资源: %s" % ramdisk)
        return 1

    from app.ui.main_window import run
    run(ramdisk)
    return 0


if __name__ == "__main__":
    sys.exit(main())
