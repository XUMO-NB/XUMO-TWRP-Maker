# -*- coding: utf-8 -*-
"""核心业务：把通用 ramdisk 注入目标机的原厂 recovery。"""

import os
import tempfile

from . import bootimg, ramdisk, theme
from .errors import NotWritable, TooLarge, ToolError, hsize


class Builder(object):
    def __init__(self, universal_ramdisk_path):
        self.rd_path = universal_ramdisk_path
        self._rd_cache = None

    # ------------------------------------------------------------ ramdisk
    def universal_ramdisk(self, log=None):
        if self._rd_cache is None:
            if not os.path.exists(self.rd_path):
                raise ToolError("找不到通用 ramdisk：\n%s" % self.rd_path)
            with open(self.rd_path, "rb") as f:
                blob = f.read()
            raw = ramdisk.decompress(blob)
            entries = ramdisk.parse(raw)
            changed = theme.strip_roundscreen(entries)
            if changed and log:
                log("已移除圆屏配置：%s" % ", ".join(n for n, _ in changed))
            new_raw = ramdisk.build(entries)
            self._rd_cache = ramdisk.compress(new_raw)
            if log:
                log("通用 ramdisk 就绪：%s（%d 个文件）" % (hsize(len(self._rd_cache)), len(entries)))
        return self._rd_cache

    # ------------------------------------------------------------ 分析
    def inspect(self, path):
        img = bootimg.BootImage.load(path)
        info = img.describe()
        info["has_dtb"] = img.has_dtb
        return img, info

    # ------------------------------------------------------------ 生成
    def build(self, src_path, out_path, part_size=None, trim=True,
              cmdline_extra="buildvariant=eng", log=None):
        log = log or (lambda s: None)
        img = bootimg.BootImage.load(src_path)
        img.require_dtb()
        log("已读取：%s" % os.path.basename(src_path))
        log("内核 %s ｜ 原 ramdisk %s ｜ DTB %s ｜ 面板 %d 块" % (
            hsize(img.kernel_size), hsize(img.ramdisk_size), hsize(len(img.dtb)),
            img.panel_count()))

        rd = self.universal_ramdisk(log=log)
        log("正在组装…")
        blob = img.pack(rd, cmdline_extra=cmdline_extra, trim=trim, limit=part_size or None)
        log("组装完成：%s" % hsize(len(blob)))

        # 写临时文件再原子替换，避免写一半失败留下坏文件
        out_dir = os.path.dirname(os.path.abspath(out_path)) or "."
        try:
            os.makedirs(out_dir, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=out_dir, suffix=".tmp")
            os.close(fd)
            with open(tmp, "wb") as f:
                f.write(blob)
            os.replace(tmp, out_path)
        except OSError as e:
            raise NotWritable(out_path, str(e))

        # 自检：重新解析一遍产物
        check = bootimg.BootImage.load(out_path)
        if check.kernel != img.kernel:
            raise ToolError("自检失败：内核与原镜像不一致")
        if check.dtb[:len(img.dtb)] != img.dtb:
            raise ToolError("自检失败：DTB 与原镜像不一致")
        log("自检通过：内核、DTB 与原镜像一致 ✓")

        # 实测结论（XH011 真机 2026-11-27）：
        # 镜像恰好写满分区（size == part_size）时，FDL2 会在 EXEC_DATA 阶段返回
        # BSL_REP_INCOMPATIBLE_PARTITION，工具界面表现为「卡 99%」。
        # 只截掉尾部零填充（size < part_size）就能正常刷入。
        # 所以这里把「写满」这件事显式暴露给界面，让用户看到警告。
        full = bool(part_size) and len(blob) >= part_size
        if full:
            try:
                log("警告：镜像写满了整个分区，实测会导致刷写末尾报 INCOMPATIBLE_PARTITION", "#FF5252")
            except TypeError:
                log("警告：镜像写满了整个分区，实测会导致刷写末尾报 INCOMPATIBLE_PARTITION")

        return {
            "path": out_path,
            "size": len(blob),
            "part_size": part_size or 0,
            "full": full,
            "kernel": check.kernel_size,
            "dtb": len(check.dtb),
            "panels": check.panel_count(),
        }
