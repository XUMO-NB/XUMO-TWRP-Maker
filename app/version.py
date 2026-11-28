# -*- coding: utf-8 -*-
"""版本唯一来源。改版本只改这里，其余（exe 属性、界面、README、zip 名）都由构建脚本同步。

改版本的正确方式：
    python build/set_version.py 1.3.0 "修复了 xxx"

不要手改 BUILD/日期，脚本会按当地时间自动填。
"""

# ---- 以下由 build/set_version.py 自动维护，勿手改 ----
VERSION = (1, 3, 0, 0)
VERSION_STR = "1.3.0"
BUILD_DATE = "2026-11-28"
# ----------------------------------------------------

APP_NAME = "TWRP Maker"
APP_DESC = "SL8541E 手表 TWRP 生成器"
COMPANY = "XUMO"
COPYRIGHT = "Copyright © 2026 许莫（XUMO）"

# ---- 作者信息（会显示在界面、日志、生成成功提示、exe 属性里）----
AUTHOR = "许莫（XUMO）"
QQ_GROUP = "1082635912"
AUTHOR_LINE = "工具作者：%s　QQ群：%s" % (AUTHOR, QQ_GROUP)


def full_title():
    return "%s v%s" % (APP_NAME, VERSION_STR)


def short():
    return "v" + VERSION_STR


def version_tuple_str():
    return ".".join(str(x) for x in VERSION)
