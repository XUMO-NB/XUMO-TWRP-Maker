# -*- coding: utf-8 -*-
"""TWRP 主题的圆屏配置处理。

重要：不要改 resolution / screen_width / screen_height。
TWRP 会读取 <resolution> 并按实际屏幕等比缩放；改写这些值会破坏 107 个
按 320x320 设计坐标系写死的行高/列宽变量，导致界面错位。
只删除 <roundscreen>，让方屏不受圆屏偏移影响。
"""

import re

ROUNDSCREEN = re.compile(r"^[ \t]*<roundscreen[^>]*/>[ \t]*\r?\n?", re.MULTILINE)
THEME_FILES = ("twres/ui.xml", "twres/splash.xml")


def strip_roundscreen(entries):
    """从 cpio 条目里删掉 <roundscreen>，返回 (改动列表, 是否改过)。"""
    changed = []
    for e in entries:
        name = e["name"].lstrip("./")
        if name not in THEME_FILES:
            continue
        if (e["mode"] & 0xF000) != 0x8000:
            continue
        try:
            txt = e["data"].decode("utf-8")
        except UnicodeDecodeError:
            continue
        new, n = ROUNDSCREEN.subn("", txt)
        if n:
            e["data"] = new.encode("utf-8")
            changed.append((name, n))
    return changed


def detect_resolution(entries):
    """从 ui.xml 里读设计分辨率，用于界面显示。"""
    for e in entries:
        if e["name"].lstrip("./") != "twres/ui.xml":
            continue
        try:
            txt = e["data"].decode("utf-8")
        except UnicodeDecodeError:
            return None
        m = re.search(r'<resolution\s+width="(\d+)"\s+height="(\d+)"', txt)
        if m:
            return (int(m.group(1)), int(m.group(2)))
    return None
