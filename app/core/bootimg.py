# -*- coding: utf-8 -*-
"""ANDROID! 启动镜像的解析与打包。"""

import hashlib
import struct

from .errors import NoDeviceTree, NotBootImage

MAGIC = b"ANDROID!"
FDT_MAGIC = b"\xd0\x0d\xfe\xed"


class BootImage(object):
    """一个已解析的 ANDROID! 镜像。"""

    def __init__(self):
        self.raw = b""
        self.page_size = 2048
        self.kernel_size = 0
        self.kernel_addr = 0
        self.ramdisk_size = 0
        self.ramdisk_addr = 0
        self.second_addr = 0
        self.tags_addr = 0
        self.os_version = 0
        self.name = b""
        self.cmdline = b""
        self.kernel = b""
        self.ramdisk = b""
        self.trailer = b""
        self.dtb = b""
        self.dtb_offset = -1
        self.ramdisk_offset = 0

    # ---------------------------------------------------------------- 解析
    @classmethod
    def load(cls, path):
        with open(path, "rb") as f:
            data = f.read()
        return cls.from_bytes(data, path)

    @classmethod
    def from_bytes(cls, data, path=""):
        if len(data) < 2048 or data[:8] != MAGIC:
            raise NotBootImage(path)
        self = cls()
        self.raw = data
        u = lambda o: struct.unpack_from("<I", data, o)[0]
        self.kernel_size = u(8)
        self.kernel_addr = u(12)
        self.ramdisk_size = u(16)
        self.ramdisk_addr = u(20)
        self.second_addr = u(28)
        self.tags_addr = u(32)
        self.page_size = u(36) or 2048
        self.os_version = u(44)
        self.name = data[48:64]
        self.cmdline = data[64:576].split(b"\x00")[0]

        p = self.page_size
        self.kernel = data[p:p + self.kernel_size]
        kend = p + pad(self.kernel_size, p)
        self.ramdisk_offset = kend
        self.ramdisk = data[kend:kend + self.ramdisk_size]
        rend = kend + pad(self.ramdisk_size, p)

        fdt = data.find(FDT_MAGIC, rend)
        if fdt >= 0:
            total = struct.unpack_from(">I", data, fdt + 4)[0]
            self.dtb_offset = fdt
            self.dtb = data[fdt:fdt + total]
            self.trailer = data[rend:fdt]
        return self

    # ---------------------------------------------------------------- 信息
    @property
    def has_dtb(self):
        return len(self.dtb) > 0

    def require_dtb(self):
        if not self.has_dtb:
            raise NoDeviceTree()
        return self.dtb

    def panel_count(self):
        """粗略数一下 DTB 里的面板节点数（用于界面展示）。"""
        if not self.has_dtb:
            return 0
        blob = self.dtb
        n, i = 0, 0
        while True:
            i = blob.find(b"lcd", i)
            if i < 0:
                break
            # 只统计形如 lcdXXXXX@ 的节点名
            if blob[i:i + 3] == b"lcd" and blob[i + 3:i + 4].isdigit():
                n += 1
                i += 3
            else:
                i += 1
        return n

    def describe(self):
        return {
            "page": self.page_size,
            "kernel": self.kernel_size,
            "ramdisk": self.ramdisk_size,
            "dtb": len(self.dtb),
            "panels": self.panel_count(),
            "cmdline": self.cmdline.decode("utf-8", "replace"),
        }

    # ---------------------------------------------------------------- 组装
    def pack(self, new_ramdisk, cmdline_extra="buildvariant=eng", trim=True, limit=None):
        """用新的 ramdisk 重新组装镜像，返回 bytes。"""
        p = self.page_size
        kernel = self.kernel
        dtb = self.dtb
        trailer = self.trailer
        if len(trailer) < p:
            trailer = trailer + b"\x00" * (p - len(trailer))
        trailer = trailer[:p]

        cmd = self.cmdline
        if cmdline_extra:
            cmd = cmd + b" " + cmdline_extra.encode()

        kpad = pad(len(kernel), p)
        rpad = pad(len(new_ramdisk), p)
        dtb_pad = pad(len(dtb), p)

        sha = hashlib.sha1()
        sha.update(kernel)
        sha.update(struct.pack("<I", len(kernel)))
        sha.update(new_ramdisk)
        sha.update(struct.pack("<I", len(new_ramdisk)))
        sha.update(struct.pack("<I", 0))
        sha.update(struct.pack("<I", 0))

        hdr = bytearray(p)
        hdr[0:8] = MAGIC

        def put(o, v):
            struct.pack_into("<I", hdr, o, v)

        put(8, len(kernel))
        put(12, self.kernel_addr)
        put(16, len(new_ramdisk))
        put(20, self.ramdisk_addr)
        put(24, 0)
        put(28, self.second_addr)
        put(32, self.tags_addr)
        put(36, p)
        put(40, dtb_pad + p)
        put(44, self.os_version)
        hdr[48:64] = self.name.ljust(16, b"\x00")[:16]
        hdr[64:576] = cmd.ljust(512, b"\x00")[:512]
        hdr[576:608] = (sha.digest() + b"\x00" * 12)[:32]

        body = bytearray(hdr)
        body += kernel + b"\x00" * (kpad - len(kernel))
        body += new_ramdisk + b"\x00" * (rpad - len(new_ramdisk))
        body += trailer
        body += dtb + b"\x00" * (dtb_pad - len(dtb))
        body += b"\x00" * p          # AVB 区清零

        total = limit or len(self.raw)
        if len(body) > total:
            from .errors import TooLarge
            raise TooLarge(len(body), total)
        body += b"\x00" * (total - len(body))

        if trim:
            # 关键：必须对齐到 ANDROID! 的 page_size（本平台 2048），不是 512。
            # 实测（XH011 2026-11-27）：512 对齐产出 32,823,808 B（%2048 = 512），
            # 刷入时 UI 走完 31.25 MB 后卡死；2048 对齐的 32,827,392 B 可正常刷入。
            # FDL2 按 page_size 为单位写，最后一页不满会永远等不到 ACK。
            # 下限 = DTB 结束向上取整到 page，再加一整页（AVB 区占位）。
            # 这一页不能省：实测成功版 32,827,392 B = 该值；少一页会得到 32,825,344 B。
            dtb_end = len(hdr) + kpad + rpad + len(trailer) + len(dtb)
            floor = ((dtb_end + p - 1) // p) * p + p
            end = len(body)
            while end > floor and body[end - 1] == 0:
                end -= 1
            end = max(end, floor)
            # 最终必须补齐到 FDL2 数据块(39936)与 page_size(2048) 的公倍数 79872。
            # 实测三次结果（XH011 2026-11-27）：
            #   32,827,392 = 411 × 79872   -> 刷入成功
            #   32,823,808 = 410 × 79872 + 76288 -> 卡在 31.25MB
            #   36,700,160 = 459 × 79872 + 38912 -> 卡在 99%
            # 只要最后一次 MIDST_DATA 不满一整块，FDL2 就永远等不到 ACK。
            unit = 79872
            end = ((end + unit - 1) // unit) * unit
            if end < len(body):
                body = body[:end]
            elif end > len(body):
                body = body + b"\x00" * (end - len(body))

        return bytes(body)


def pad(n, p):
    return ((n + p - 1) // p) * p
