# XUMO TWRP Maker v1.3.0

作者：许莫（XUMO） · QQ群：1082635912

面向 SL8541E 手表的 Windows recovery 镜像生成工具。读取目标设备原厂 recovery 中的内核和设备树，配合另备的 TWRP ramdisk 写到新的镜像文件。软件不连接设备，不代刷。请使用原文件的副本并另选输出路径；生成成功并不代表设备会接受签名、分区大小正确或触摸可用。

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
