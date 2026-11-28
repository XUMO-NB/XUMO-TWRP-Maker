# -*- coding: utf-8 -*-
"""统一异常类型，每个异常都带一句可以直接显示给用户的中文说明。"""


class ToolError(Exception):
    """所有可预期的业务异常基类。message 会原样显示在界面上。"""


class NotBootImage(ToolError):
    def __init__(self, path=""):
        super().__init__("这不是 recovery / boot 镜像（文件头不是 ANDROID!）\n\n文件：%s" % path)


class NoDeviceTree(ToolError):
    def __init__(self):
        super().__init__(
            "这个镜像里没有设备树（DTB）。\n\n"
            "没有 DTB 就无法确定屏幕和触摸，生成出来的 TWRP 一定黑屏，已拒绝生成。"
        )


class TooLarge(ToolError):
    def __init__(self, need, limit):
        super().__init__(
            "生成的内容需要 %s，超过了分区大小 %s。\n\n"
            "请把「分区大小」改成实际值，或勾选「截掉尾部零填充」。"
            % (hsize(need), hsize(limit))
        )


class BadRamdisk(ToolError):
    def __init__(self, why=""):
        super().__init__("通用 ramdisk 读取失败：%s" % (why or "格式不对"))


class NotWritable(ToolError):
    def __init__(self, path, why):
        super().__init__("无法写入输出文件：\n%s\n\n原因：%s" % (path, why))


def hsize(n):
    """人类可读的字节数。"""
    n = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return ("%d %s" % (n, unit)) if unit == "B" else ("%.2f %s" % (n, unit))
        n /= 1024
    return "%d B" % n
