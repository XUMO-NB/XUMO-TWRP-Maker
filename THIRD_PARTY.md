# 第三方与设备素材

本源码包未捆绑第三方 wheel、运行时或 ramdisk。引用项目名称不表示获得其背书、商标权或再授权。

| 组件 | 用途 | 再分发时核对 |
| --- | --- | --- |
| CPython / Tcl/Tk | 解释器与窗口系统 | Python 发行版的 LICENSE 和随附的 Tcl/Tk 许可 |
| CustomTkinter / darkdetect / tkinterdnd2（含 tkdnd） | GUI、外观与拖放 | 每个 wheel 中的 LICENSE、NOTICE 及原生库声明 |
| Pillow | 图标与图像支持 | wheel 所附许可证，包括捆绑库 |
| PyInstaller / hooks-contrib / altgraph / packaging / pefile / pywin32-ctypes / setuptools | 分析、构建与引导 | 各发行版自身许可；PyInstaller 引导程序的例外条款不能用于替其他依赖授权 |
| Team Win Recovery Project (TWRP)、Android 及设备厂商素材 | 自备 ramdisk 可能含有的程序、主题、字体、内核或设备文件 | 按具体文件的上游版本核实作者、许可证、源码提供义务及设备固件的分发权 |

构建的 exe 目录可能包含第三方代码、原生库和用户提供的资源。公开它之前，请根据实际产物留存所有必要声明并履行相应义务。无法确认来源或授权的素材应排除，不要仅附本项目 MIT 许可证后发布。
