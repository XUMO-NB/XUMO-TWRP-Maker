# -*- coding: utf-8 -*-
"""gzip + cpio(newc) 的读写。"""

import gzip
import io
import struct

from .errors import BadRamdisk


def decompress(blob):
    try:
        return gzip.decompress(blob)
    except Exception as e:
        raise BadRamdisk(str(e))


def compress(raw):
    """gzip 压缩。

    标准库写出的 GZIP 头第 9 字节（OS）是 255（unknown）。
    之前那版能刷入的镜像里这一字节是 10（NTFS/Unix），为了让产物与它逐字节一致，
    这里统一改回 10。这个字段对解压没有影响，但保持一致便于比对和复现。
    """
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=9, mtime=0) as g:
        g.write(raw)
    out = bytearray(buf.getvalue())
    if len(out) > 9 and out[0] == 0x1F and out[1] == 0x8B:
        out[9] = 0x0A
    return bytes(out)


def parse(raw):
    """返回 [(name, mode, data), ...]，含 TRAILER。"""
    out = []
    o = 0
    n = len(raw)
    while o + 110 <= n:
        if raw[o:o + 6] not in (b"070701", b"070702"):
            break
        f = lambda i: int(raw[o + 6 + i * 8: o + 14 + i * 8], 16)
        ino, mode, uid, gid, nlink, mtime = f(0), f(1), f(2), f(3), f(4), f(5)
        fsize, nsize = f(6), f(11)
        name = raw[o + 110:o + 110 + nsize - 1].decode("utf-8", "replace")
        hdr = 110 + nsize
        ds = o + hdr + ((4 - (hdr % 4)) % 4)
        out.append({
            "ino": ino, "mode": mode, "uid": uid, "gid": gid, "nlink": nlink,
            "mtime": mtime, "name": name, "data": raw[ds:ds + fsize],
        })
        o = ds + ((fsize + 3) // 4) * 4
        if name == "TRAILER!!!":
            break
    if not out:
        raise BadRamdisk("cpio 解析出 0 个条目")
    return out


def build(entries):
    buf = bytearray()
    for e in entries:
        name = e["name"].encode("utf-8", "surrogateescape")
        data = e["data"]
        head = b"070701"
        for v in (e["ino"], e["mode"], e["uid"], e["gid"], e["nlink"], e["mtime"],
                  len(data), 0, 0, 0, 0, len(name) + 1, 0):
            head += b"%08X" % (v & 0xFFFFFFFF)
        buf += head + name + b"\x00"
        while len(buf) % 4:
            buf += b"\x00"
        buf += data
        while len(buf) % 4:
            buf += b"\x00"
    if not entries or entries[-1]["name"] != "TRAILER!!!":
        name = b"TRAILER!!!"
        head = b"070701"
        for v in (0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, len(name) + 1, 0):
            head += b"%08X" % v
        buf += head + name + b"\x00"
        while len(buf) % 4:
            buf += b"\x00"
    while len(buf) % 512:
        buf += b"\x00"
    return bytes(buf)
