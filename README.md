# FF04 · PRIME 显卡适配

用 FreeCAD 核对华硕 PRIME RX 9070 和 RX 9070 XT 装入 FF04 MOD BLOCK I 时的固定孔、供电接头和走线空间。两款显卡共用一套参数化机壳，每次安装一张。另保留 PRIME RTX 5070 Ti 的重建版。

[下载共用机壳](https://github.com/soimy/ff04/raw/refs/heads/main/RX9070/cad/FF04_PRIME_2x3x_Adaptive.FCStd) · [下载试装包](https://github.com/soimy/ff04/raw/refs/heads/main/RX9070/print/FF04_PRIME_2x3x_Adaptive_Print.zip) · [查看实测单](RX9070/measurements/RX9070_Measure_实测.pdf) · [查看接头与线束剖面](RX9070/measurements/Power_layout.svg)

![FF04 实体模型渲染，从左到右为带屏版机壳装入 XT、拆去外壳后的固定结构和独立显卡](RX9070/preview/assembly.png)

*图中为 RX 9070 XT 的 CAD 装配示意。中间隐藏了外壳和部分零件，以便查看安装位置。整机尚需实物试装。*

## 选模型

| 显卡 | 供电 | 装配与安装依据 | 独立显卡 |
| --- | --- | --- | --- |
| PRIME RX 9070 OC | 2 × 8-pin | [打开装配核对](RX9070/cad/FF04_RX9070_Check.FCStd) · 按实卡测量 | [FreeCAD](RX9070/cad/PRIME_RX9070_O16G.FCStd) · [STEP](RX9070/step/PRIME_RX9070_O16G.step) |
| PRIME RX 9070 XT OC | 3 × 8-pin | [打开装配核对](RX9070/cad/FF04_RX9070XT_Check.FCStd) · 第三座按照片推算，安装孔沿用普通版 | [FreeCAD](RX9070/cad/PRIME_RX9070XT_O16G.FCStd) · [STEP](RX9070/step/PRIME_RX9070XT_O16G.step) |
| PRIME RTX 5070 Ti | 16-pin | [独立机壳方案](5070Ti/README.md) · 从原作网格重建 | 仅有机壳与校核体 |

在 FreeCAD 中直接打开相应的 `.FCStd` 即可，查看模型无需运行脚本。装配核对文件内的机壳是静态副本。要改开孔或外壳尺寸，请打开[共用机壳](RX9070/cad/FF04_PRIME_2x3x_Adaptive.FCStd)，在模型树的 **00 · Fit** 中编辑参数。其他 CAD 软件可导入[机壳 STEP](RX9070/step/FF04_PRIME_2x3x_Adaptive.step)。

## 打印前先核对

1. **检查安装方式。** 模型按拆下显卡原厂 I/O 挡板后的安装方式设计。默认机壳宽、深、高为 **204 × 150 × 369 mm**，含外露弯头时名义宽度约 212 mm。显卡标称外廓为 312 × 130 × 50 mm。
2. **只先打印三个试片。** 解压[共用打印包](RX9070/print/FF04_PRIME_2x3x_Adaptive_Print.zip)，先用 `00_Test` 的 T1 核对插座，T2 核对视频端，T3 核对卡尾。T1 短挡边贴挡板内侧安装面。普通版对后两个刻口，XT 对全部三个。
3. **检查 XT 的第三个接头。** 靠视频端的插座中心暂取 165.7 mm，普通版两座实测为 185.7 和 205.7 mm。弯头沿卡长宽度暂取 18.5 mm。检查线束能否绕开下中梁的主板固定孔，详见[测量基准、孔位和余量](RX9070/README.md)。
4. **选择外壳和顶盖。** 带屏版采用 `01_Main` 的 01 至 18 号件。无屏版以 A1、A2、A3 替换 08、09、14 并省去 13。通风盖另需[从原作取得网片 19](original/README.md)，公开包不含该 3MF。封闭盖直接用 A4 替代 17、18、19。

## 数据和重建

- [照片与实测资料](RX9070/measurements/)包括[空白测量单](RX9070/measurements/RX9070_Measure.pdf)和[已填写的测量单](RX9070/measurements/RX9070_Measure_实测.pdf)。在本地浏览器打开 `measure.html` 可查看带测点的照片。尺寸单位均为 mm。
- [参数源文件](RX9070/source/measurements.py)把实测读数转换为机箱坐标。按 [RX 系列重建步骤](RX9070/README.md#重建与检查)生成机壳、显卡、装配、STEP 和打印包。RX 系列可直接用仓库里的数据重建。
- [检查报告](RX9070/checks/)记录两款显卡的实体干涉、9 个安装孔和 25 个 STL 的检查结果。按建模的走线路径，两款显卡均通过数字装配检查。接头实物、螺纹、线束弹性和打印公差还需试装。
- [5070 Ti 重建步骤](5070Ti/README.md#从原始网格重建)需要额外取得原作网格。参与维护前请阅读 [AGENTS.md](AGENTS.md)。

## 来源与许可

机壳以 Audibly Tacit 的 [FF04MOD BLOCK I](https://makerworld.com/en/models/2377491-ff04mod-block-i) 为基础，该作品源自 [Qiyun 的 FF04 复刻](https://makerworld.com/en/@qiyun)。感谢原作者公开装配资料。原始 STL、3MF 和装配指南请在[原作页面](https://makerworld.com/en/models/2377491-ff04mod-block-i)获取，详见[来源和导入方法](original/README.md)。

本项目的原创代码、文档及模型中的原创部分采用 [MIT License](LICENSE)。上游设计和第三方素材的权利归各自作者，原作许可不因本仓库的 MIT 许可而改变。产品名称和商标归各自权利人所有。本项目由社区独立维护。
