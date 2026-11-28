# XUMO TWRP Maker v1.3.0

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/XUMO-NB/XUMO-TWRP-Maker?label=release)](https://github.com/XUMO-NB/XUMO-TWRP-Maker/releases/latest)

**作者：许莫（XUMO） · QQ群：[1082635912](https://qm.qq.com/q/1082635912)**

面向 SL8541E 手表的 Windows recovery 镜像生成工具。读取目标设备原厂 recovery 的内核与设备树，配合适配的 TWRP ramdisk 写出新的 recovery 镜像。**不连接设备、不代刷。**

> ⚠️ **刷机有风险。** 请先完整备份原机分区（至少 boot、recovery），并自行承担操作后果。生成成功不代表设备一定能启动。

![界面](screenshot.png)

## 直接使用（Windows x64，免安装 Python）

1. 打开 [最新版本下载页](https://github.com/XUMO-NB/XUMO-TWRP-Maker/releases/latest)。
2. 下载 `TwrpMaker_v*.zip`，**完整解压**（不要只拖出 exe，运行时目录必须一起保留）。
3. 双击 `TwrpMaker.exe`，把目标机型的**原厂 recovery.img** 拖进窗口。
4. 点「生成 TWRP」，产物写到同目录。
5. 用你的刷机工具写入 recovery 分区，**保留原厂 recovery 备份**。

包内已含适配 SL8541E 的通用 ramdisk。不同机型的屏幕、触摸与分区大小仍需自行确认。

## 版本对应关系

| Release | 源码 | 说明 |
|---|---|---|
| [v1.3.0](https://github.com/XUMO-NB/XUMO-TWRP-Maker/releases/tag/v1.3.0) | 本仓库 `main` 分支 | 第一个公开发布，含主界面署名与完整包 |

Release 里的 `TwrpMaker_v1.3.0.zip` 就是本仓库当前 `main` 构建出来的程序，源码与二进制一一对应。

## 常见问题

### 刷入卡在 99% / 显示 31.25 MB 后停住

先排除工具层问题，**不要急着怀疑镜像**：

1. 拔线 → 手表长按电源 15 秒 → 等 5 秒 → 重新进下载模式。
2. 重新走一遍 fdl1 / fdl2。
3. 同一份镜像再刷一次。

多数情况是设备连接状态不干净。如果换用 **spd_dump 的 FDL** 能刷、而某些刷机工具的 FDL 不行，则是 FDL 侧的镜像校验差异，与生成的镜像无关。

### 报 `BSL_REP_INCOMPATIBLE_PARTITION`

这是刷机工具/FDL 在写入阶段返回的校验失败，常见于使用了别的机型特意修改过的 FDL。**换回工具自带的 FDL，或改用 spd_dump**。

### 生成的镜像能刷进去但黑屏 / 触摸失灵

说明内核与 DTB 和目标机不匹配。本工具的内核与设备树**取自你提供的原厂 recovery**，所以务必用目标机自己的原厂 recovery.img，不要跨机型混用。

### 能否用来解锁或 root

不能。本工具只生成 recovery 镜像，不处理 bootloader 解锁、AVB 签名或 root。

### 支持哪些机型

理论上适用于所有 SL8541E（sp9832e）平台的 Android 8.1 设备。实际验证过的机型请见群里反馈；不同机型的分辨率、触摸 IC、分区大小都要自行确认。

## 目录结构

```
TwrpMaker.pyw        GUI 入口
TwrpMaker.py         调试入口
app/version.py       版本与作者信息的唯一来源
app/core/            boot 镜像解析、ramdisk、主题、构建
app/ui/              界面
build_release.py     打包脚本
package_source.py    生成源码 ZIP
resources/           运行所需的 ramdisk（本仓库不含，需自备）
```

## 反馈

- 优先加 QQ 群：**1082635912**（作者：许莫 / XUMO）
- 或在 [Issues](https://github.com/XUMO-NB/XUMO-TWRP-Maker/issues) 提交，请附：工具版本、机型、原厂 recovery 来源、完整报错。

## 从干净源码构建（Windows x64 / cmd）

1. 解压源码包，进入包含本 README 的目录。需要 CPython 3.12 x64（参考运行时 3.12.14，安装时包含 Tcl/Tk、pip、venv）。核心解析只依赖标准库；GUI 使用 CustomTkinter，拖放使用 tkinterdnd2；Pillow 生成图标，PyInstaller 生成目录版程序。依赖版本见 requirements.txt。
2. 创建隔离环境并安装依赖。若使用内网/离线环境，请先从可信来源准备对应版本和平台的 wheel，校验并留存各 wheel 的 SHA-256。安装命令不会上传源码。

~~~bat
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pip check
~~~

   离线安装时第二行改用：

~~~bat
.venv\Scripts\python -m pip install --no-index --find-links wheels -r requirements.txt
~~~

3. **自行准备合法取得、适配目标设备的 gzip 压缩 newc cpio ramdisk**，放在 `resources/universal_ramdisk.bin`。本包无此文件，也不会联网下载。v1.3.0 原工程输入指纹（仅作比对）：SHA-256 `16c6c6d3af9a0818e27e963db041b04ceaa88d6d70f78fbfb2f8377ba818bc1f`。不同输入会生成不同程序/镜像。
4. 从源码运行或打包：

~~~bat
.venv\Scripts\python TwrpMaker.py
.venv\Scripts\python build_release.py
~~~

   脚本相对自身定位资源和构建目录，不依赖作者电脑或全局 7-Zip。产物是 `dist/TwrpMaker/TwrpMaker.exe` 及同目录依赖，不能只复制 exe。脚本拒绝覆盖已有产物；需要重建时使用新解压的源码目录。此处可复现的是输入与构建步骤，不承诺跨 Python、Windows、wheel 或素材版本的 exe 逐字节一致。

## 重新生成源码 ZIP

只需标准库，不需要镜像或 GUI 依赖：

~~~bat
py -3.12 -B package_source.py
~~~

在上一级目录生成 XUMO-TwrpMaker-source_v1.3.0.zip，仅收录脚本中明确列出的文本文件。相同文件字节会生成相同 ZIP（固定顺序、时间和属性，无压缩器差异）；已存在的同名文件只校验不覆盖。

## 许可与上传

MIT **只适用于许莫（XUMO）有权授权的原创代码和文档**，再分发须保留许可和版权声明。TWRP、设备内核、设备树、固件、主题及依赖包各自适用原许可；本包不提供它们的再授权。见 LICENSE 与 THIRD_PARTY.md。

由维护者自行操作：先重新生成源码 ZIP，解压至新的空目录，核对只有白名单文本。确认权利和许可证后，登录自己的 GitHub 帐号，新建或选择已核实归属的仓库，在仓库根目录上传解压后源码（不要上传整个工作区）。核对变更列表后提交；需要发布下载包时，在该提交创建 v1.3.0 标签与 Release，仅附已校验的源码 ZIP 和 SHA-256。不要附带本地资源、构建产物、镜像、日志、凭据或 wheel 缓存。未确认资源再分发权时不要上传带该资源的程序。本说明不预设账号或仓库地址。
