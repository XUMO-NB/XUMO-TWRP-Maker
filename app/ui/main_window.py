# -*- coding: utf-8 -*-
"""主窗口：customtkinter 深色界面。"""

import os
import queue
import threading
import traceback

import customtkinter as ctk
from tkinter import filedialog, messagebox

from ..core.builder import Builder
from ..core.errors import ToolError, hsize
from .. import version as VERSION

BG = "#16161A"
CARD = "#1F1F24"
CARD_HI = "#26262C"
ACCENT = "#0090CA"
ACCENT_HI = "#00A8EC"
OK = "#76FF03"
ERR = "#FF5252"
FG = "#E8E8EC"
FG_DIM = "#8A8A94"

FONT = "Microsoft YaHei UI"


class MainWindow(ctk.CTk):
    def __init__(self, ramdisk_path):
        super().__init__()
        self.builder = Builder(ramdisk_path)
        self.src_path = None
        self.busy = False
        self.q = queue.Queue()

        self.title(VERSION.full_title())
        self.geometry("780x660")
        # 最小尺寸按内容实测：标题 40 + 拖拽区 110 + 信息卡 110 + 选项 150 + 日志 90 + 悬浮按钮 64 + 边距
        self.minsize(700, 620)
        self.configure(fg_color=BG)

        ctk.set_appearance_mode("dark")
        self._build_ui()
        self._boot()
        self.after(80, self._drain)

    def _boot(self):
        """启动时在日志里打版本和作者信息。"""
        self.write("%s  (build %s)" % (VERSION.full_title(), VERSION.BUILD_DATE), ACCENT)
        self.write(VERSION.AUTHOR_LINE, OK)
        self.write("内核/DTB 取自原厂 recovery，ramdisk 为通用 TWRP", FG_DIM)

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        root = ctk.CTkFrame(self, fg_color="transparent")
        root.pack(fill="both", expand=True, padx=18, pady=(14, 16))

        # 标题栏
        head = ctk.CTkFrame(root, fg_color="transparent", height=40)
        head.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(head, text=VERSION.APP_NAME, font=(FONT, 22, "bold"),
                     text_color=FG).pack(side="left")
        ctk.CTkLabel(head, text=VERSION.APP_DESC, font=(FONT, 12),
                     text_color=FG_DIM).pack(side="left", padx=(10, 0), pady=(6, 0))
        about = ctk.CTkButton(head, text="关于", width=52, height=24, font=(FONT, 11),
                              fg_color="#26262C", hover_color="#33333C",
                              text_color=FG_DIM, corner_radius=6,
                              command=self.show_about)
        about.pack(side="right", pady=(6, 0), padx=(0, 8))
        ctk.CTkLabel(head, text=VERSION.short(), font=(FONT, 11),
                     text_color=FG_DIM).pack(side="right", pady=(6, 0), padx=(0, 10))
        ctk.CTkLabel(head, text=VERSION.AUTHOR_LINE, font=(FONT, 11),
                     text_color=ACCENT).pack(side="right", pady=(6, 0))

        # 拖拽区
        self.drop = ctk.CTkFrame(root, fg_color=CARD, corner_radius=12,
                                 border_width=2, border_color="#2E2E36")
        self.drop.pack(fill="x", pady=(0, 12))
        self.drop.pack_propagate(False)
        self.drop.configure(height=110)

        self.drop_hint = ctk.CTkLabel(
            self.drop, text="把原厂 recovery.img 拖到这里\n\n或点击此区域选择文件",
            font=(FONT, 13), text_color=FG_DIM, justify="center")
        self.drop_hint.pack(expand=True)

        for w in (self.drop, self.drop_hint):
            w.bind("<Button-1>", lambda e: self.pick_file())
        self.drop.bind("<Enter>", lambda e: self.drop.configure(border_color=ACCENT))
        self.drop.bind("<Leave>", lambda e: self.drop.configure(border_color="#2E2E36"))

        self._enable_dnd()

        # 信息卡片
        self.info_card = ctk.CTkFrame(root, fg_color=CARD, corner_radius=12)
        self.info_card.pack(fill="x", pady=(0, 12))
        inner = ctk.CTkFrame(self.info_card, fg_color="transparent")
        inner.pack(fill="x", padx=16, pady=12)

        self.lbl_file = self._kv(inner, "基础镜像", "尚未选择")
        self.lbl_kernel = self._kv(inner, "内核", "—")
        self.lbl_dtb = self._kv(inner, "设备树", "—")

        # 选项
        opt = ctk.CTkFrame(root, fg_color=CARD, corner_radius=12)
        opt.pack(fill="x", pady=(0, 12))
        oi = ctk.CTkFrame(opt, fg_color="transparent")
        oi.pack(fill="x", padx=16, pady=12)

        row1 = ctk.CTkFrame(oi, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(row1, text="分区大小", font=(FONT, 12), text_color=FG_DIM,
                     width=76, anchor="w").pack(side="left")
        self.ent_size = ctk.CTkEntry(row1, width=150, height=30,
                                     font=(FONT, 12), placeholder_text="留空 = 原镜像大小")
        self.ent_size.pack(side="left")
        ctk.CTkLabel(row1, text="字节", font=(FONT, 12), text_color=FG_DIM
                     ).pack(side="left", padx=(8, 0))

        self.var_trim = ctk.BooleanVar(value=True)
        self.var_eng = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(oi, text="截掉尾部零填充（适配 32 MiB 等小分区）",
                        variable=self.var_trim, font=(FONT, 12),
                        text_color=FG, fg_color=ACCENT, hover_color=ACCENT_HI,
                        checkbox_width=18, checkbox_height=18
                        ).pack(anchor="w", pady=(0, 6))
        ctk.CTkCheckBox(oi, text="追加 buildvariant=eng（TWRP 需要）",
                        variable=self.var_eng, font=(FONT, 12),
                        text_color=FG, fg_color=ACCENT, hover_color=ACCENT_HI,
                        checkbox_width=18, checkbox_height=18).pack(anchor="w")

        # 日志
        self.log = ctk.CTkTextbox(root, height=140, font=("Consolas", 11),
                                  fg_color="#0C0C10", text_color="#B8B8C2",
                                  corner_radius=10, border_width=0, wrap="word",
                                  scrollbar_button_color="#26262C",
                                  scrollbar_button_hover_color="#33333C")
        # 底部留出悬浮按钮的高度（56 = 按钮 44 + 上下留白），日志不会压到按钮下面
        self.log.pack(fill="both", expand=True, pady=(0, 56))
        self.log.configure(state="disabled")

        # 按钮：用 place 悬浮在窗口底部，不参与 pack 布局。
        # 这样窗口被压小、或因系统缩放导致可用高度不足时，按钮也不会被挤掉。
        self.btn = ctk.CTkButton(root, text="生 成   T W R P", height=44,
                                 font=(FONT, 15, "bold"), corner_radius=10,
                                 fg_color=ACCENT, hover_color=ACCENT_HI,
                                 command=self.start)
        self.btn.place(relx=0.0, rely=1.0, anchor="sw", relwidth=1.0, y=2)
        # 兜底：窗口尺寸变化时重新贴到底部（place 已随父容器自适应，这里只是保险）
        root.bind("<Configure>", self._reposition_button)
        self._float_root = root

    def show_about(self):
        messagebox.showinfo(
            "关于",
            "%s\n\n%s\n\n%s\n\n%s" % (
                VERSION.full_title(), VERSION.APP_DESC,
                VERSION.AUTHOR_LINE,
                VERSION.COPYRIGHT),
            parent=self)

    def _reposition_button(self, event=None):
        """确保悬浮按钮始终贴在底部并保持满宽（应对 DPI 缩放 / 窗口拉伸）。"""
        try:
            self.btn.place_configure(relx=0.0, rely=1.0, anchor="sw", relwidth=1.0, y=2)
        except Exception:
            pass

    def _kv(self, parent, key, val):
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=1)
        ctk.CTkLabel(row, text=key, font=(FONT, 12), text_color=FG_DIM,
                     width=76, anchor="w").pack(side="left")
        lbl = ctk.CTkLabel(row, text=val, font=(FONT, 12), text_color=FG, anchor="w")
        lbl.pack(side="left", fill="x", expand=True)
        return lbl

    def _enable_dnd(self):
        try:
            from tkinterdnd2 import DND_FILES
            self.drop.drop_target_register(DND_FILES)
            self.drop.dnd_bind("<<Drop>>", self._on_drop)
        except Exception:
            pass   # 没装 tkinterdnd2 就只支持点选

    # ------------------------------------------------------------------ 事件
    def _on_drop(self, event):
        raw = event.data.strip()
        if raw.startswith("{"):
            raw = raw[1:raw.find("}")] if "}" in raw else raw[1:]
        if raw:
            self.load(raw)

    def pick_file(self):
        if self.busy:
            return
        p = filedialog.askopenfilename(
            title="选择原厂 recovery 镜像",
            filetypes=[("镜像文件", "*.img *.bin"), ("所有文件", "*.*")])
        if p:
            self.load(p)

    def load(self, path):
        if self.busy:
            return
        try:
            img, info = self.builder.inspect(path)
        except ToolError as e:
            messagebox.showerror("无法读取", str(e), parent=self)
            self.write("[错误] %s" % str(e).splitlines()[0], ERR)
            return
        except Exception as e:
            messagebox.showerror("无法读取", "读取失败：%s" % e, parent=self)
            return

        self.src_path = path
        self.drop.configure(border_color=ACCENT)
        self.drop_hint.configure(
            text="✓  %s" % os.path.basename(path), text_color=OK)
        self.lbl_file.configure(text=os.path.basename(path), text_color=FG)
        self.lbl_kernel.configure(text="%s  (%d 字节)" % (hsize(info["kernel"]), info["kernel"]))
        if info["has_dtb"]:
            self.lbl_dtb.configure(
                text="%s  /  %d 块面板" % (hsize(info["dtb"]), info["panels"]),
                text_color=FG)
        else:
            self.lbl_dtb.configure(text="缺失（无法生成）", text_color=ERR)
        self.write("已载入 %s" % os.path.basename(path), FG_DIM)

    # ------------------------------------------------------------------ 生成
    def start(self):
        if self.busy:
            return
        if not self.src_path:
            messagebox.showwarning("请先选择文件", "请先拖入或选择一个原厂 recovery.img", parent=self)
            return

        size_txt = self.ent_size.get().strip()
        limit = None
        if size_txt:
            try:
                limit = int(size_txt)
                if limit < 1024 * 1024:
                    raise ValueError
            except ValueError:
                messagebox.showerror("分区大小无效", "请输入字节数，例如 36700160", parent=self)
                return

        out = filedialog.asksaveasfilename(
            title="保存 TWRP 镜像", defaultextension=".img",
            initialfile="twrp_%s.img" % os.path.splitext(os.path.basename(self.src_path))[0],
            filetypes=[("镜像文件", "*.img")])
        if not out:
            return

        self.busy = True
        self.btn.configure(state="disabled", text="生成中…")
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

        t = threading.Thread(target=self._work, args=(out, limit), daemon=True)
        t.start()

    def _work(self, out, limit):
        try:
            r = self.builder.build(
                self.src_path, out, part_size=limit,
                trim=self.var_trim.get(),
                cmdline_extra="buildvariant=eng" if self.var_eng.get() else "",
                log=lambda s: self.q.put(("log", s, FG_DIM)))
            self.q.put(("done", r, None))
        except ToolError as e:
            self.q.put(("fail", str(e), None))
        except Exception:
            self.q.put(("fail", "未预期的错误：\n" + traceback.format_exc(limit=3), None))

    # ------------------------------------------------------------------ 队列
    def write(self, text, color=FG_DIM):
        """写日志。用 tag 实现逐行着色（CTkTextbox 底层是 Text，可访问 _textbox）。"""
        self.log.configure(state="normal")
        try:
            tb = self.log._textbox
            tag = "c_" + color.lstrip("#")
            if tag not in tb.tag_names():
                tb.tag_configure(tag, foreground=color)
            tb.insert("end", text + "\n", tag)
        except Exception:
            self.log.insert("end", text + "\n")
        self.log.see("end")
        self.log.configure(state="disabled")

    def _drain(self):
        # 窗口已关闭时停止轮询，否则 Tk 会报 invalid command name（after 回调打到已销毁的控件）
        try:
            if not self.winfo_exists():
                return
        except Exception:
            return
        try:
            while True:
                kind, payload, color = self.q.get_nowait()
                if kind == "log":
                    self.write("· " + payload, color or FG_DIM)
                elif kind == "done":
                    self.write("完成：%s（%s）" % (payload["path"], hsize(payload["size"])), OK)
                    self.write("由 %s 生成　QQ群 %s" % (VERSION.AUTHOR, VERSION.QQ_GROUP), FG_DIM)
                    self._finish()
                    if payload.get("full"):
                        self.write("警告：镜像写满分区，实测会卡在 99%", ERR)
                        messagebox.showwarning(
                            "镜像写满了分区",
                            "已生成，但镜像大小恰好等于分区大小。\n\n"
                            "实测结论：写满分区时 FDL2 会在收尾阶段返回\n"
                            "INCOMPATIBLE_PARTITION，表现为工具卡在 99%。\n\n"
                            "建议勾选「截掉尾部零填充」重新生成，\n"
                            "这样镜像会小于分区，可以正常刷入。",
                            parent=self)
                    else:
                        messagebox.showinfo(
                            "生成成功",
                            "已生成：\n%s\n\n大小 %s\n\n"
                            "刷入命令：\nw recovery <文件名>\nrst\n\n"
                            "由 %s 生成\n%s" % (
                                payload["path"], hsize(payload["size"]),
                                VERSION.full_title(), VERSION.AUTHOR_LINE),
                            parent=self)
                elif kind == "fail":
                    self.write("失败：" + payload.splitlines()[0], ERR)
                    self._finish()
                    messagebox.showerror("生成失败", payload, parent=self)
        except queue.Empty:
            pass
        try:
            if self.winfo_exists():
                self.after(80, self._drain)
        except Exception:
            pass

    def _finish(self):
        self.busy = False
        self.btn.configure(state="normal", text="生 成   T W R P")


def run(ramdisk_path):
    ctk.set_appearance_mode("dark")
    app = MainWindow(ramdisk_path)
    app.mainloop()
