# FF04 · ASUS PRIME RX 9070 / 9070 XT

**[共用参数化机壳](cad/FF04_PRIME_2x3x_Adaptive.FCStd)**　·　[机壳 STEP](step/FF04_PRIME_2x3x_Adaptive.step)　·　[试装打印包](print/FF04_PRIME_2x3x_Adaptive_Print.zip)　·　[接头与走线剖面图](measurements/Power_layout.svg)

两款显卡共用一套机壳，每次装一张卡。选择对应的核对模型，可以直接查看显卡、转接头和机壳的位置。两个核对文件使用同一版机壳的静态副本，机壳改尺寸请编辑上方的共用参数化文件。[返回 FF04 目录](../README.md)。

| 型号 | FF04 装配核对 | 独立显卡 | 交换文件 | 依据 |
| --- | --- | --- | --- | --- |
| PRIME RX 9070 OC | [双 8-pin 装配](cad/FF04_RX9070_Check.FCStd) | [FreeCAD](cad/PRIME_RX9070_O16G.FCStd) | [STEP](step/PRIME_RX9070_O16G.step) | [用户实测单](measurements/RX9070_Measure_实测.pdf)与[实拍照片](measurements/photos/) |
| PRIME RX 9070 XT OC | [三 8-pin 装配](cad/FF04_RX9070XT_Check.FCStd) | [FreeCAD](cad/PRIME_RX9070XT_O16G.FCStd) | [STEP](step/PRIME_RX9070XT_O16G.step) | 官方外廓与侧视图，孔位沿用普通版，尚未实测 |

| RX 9070 | RX 9070 XT |
| --- | --- |
| ![双插座显卡模型](preview/preview.png) | ![三插座显卡模型](preview/preview_XT.png) |

## 试装前先确认

1. 沿用 FF04 拆下原厂 I/O 挡板的安装方式。先打印包内 **00_Test** 的 T1、T2、T3，检查插座、接口端和尾端。T1 短挡边贴原厂挡板内侧安装面。从该端起有三个刻口，RX 9070 对后两处，XT 对三处。请勿混用旧版试片、底座、两端固定件、中梁或上下壳。
2. **XT 新增的插座在靠视频接口的一侧。** [华硕普通版规格](https://www.asus.com/us/motherboards-components/graphics-cards/prime/prime-rx9070-o16g/techspec/)与 [XT 规格](https://www.asus.com/us/motherboards-components/graphics-cards/prime/prime-rx9070xt-o16g/techspec/)均为 312 × 130 × 50 mm。对比[普通版侧视图](https://dlcdnwebimgs.asus.com/gain/f5ff7b01-dff3-429f-97b6-95082e282e9a/w1000)和 [XT 侧视图](https://dlcdnwebimgs.asus.com/gain/646b2021-fa91-489a-817d-a79624999f3f/w1000)，后两座相对外罩的位置一致。按实测中心距 20 向前推一档，XT 三座中心距挡板内面暂取 **165.7、185.7、205.7 mm**。拿到 XT 后优先量第一座，复核另外两座和两端孔位。
3. **单个弯头沿卡长的最大宽度仍按 18.5 mm 估算**，相邻两只之间剩 1.5 mm。量宽度时包括卡扣及凸缘。已实测普通版弯头外伸 W 侧 8、B 侧 14.5，但这两个值无法确定弯头的整个截面。
4. **XT 近端的线束须绕过下中梁主板孔。** 从 W 向卡内 18.65 mm 后，模型将出线限制在机箱 Y = 59 到 65.5 的 6.5 mm 通道内，距中梁背面 1 mm。若把 13.5 mm 厚的矩形包络直接延伸到 X = 55，会与下中梁交叠约 390 mm³。请核对硬壳伸入长度、线束厚度、固定螺钉及实际转弯空间。若实际线束无法按图绕行，需要调整走线或转接头。
5. 卡尾至顶框下表面余量 1.5 mm。确认尾柱端面、螺纹、垫片和有效啮合深度，避免拉弯显卡。Ø3 量规仅用于检验机壳孔的通行空间。显卡螺纹规格没有实测。

![插座中心位置与 XT 线束绕行示意](measurements/Power_layout.svg)

## 从实测单到模型

单位均为 mm。X 从供电侧 W 指向金手指，Y 从风扇指向背板 B，Z 从视频接口端 A 指向卡尾。机箱坐标以 W = −4、B = 51、A = 43.5 为基准。外罩宽厚暂沿用标称 130 × 50，宽度含金手指。原厂挡板单列且默认隐藏。独立显卡 STEP 不含挡板、机壳及外接线。

| 实测项目 | 普通版原始读数 | 机箱坐标或参数 |
| --- | --- | --- |
| W 至外排 E1、E2 | 43、85 | X = 39、81 |
| B 至外排、内排、视频口 | 35.6、17、8.9 | Y = 15.4、34、42.1 |
| W 至 I1 至 I4 | 43、64、85、107 | X = 39、60、81、103。视频口 X 暂按内排孔对齐 |
| B 至 T 排，W 至 T1，T1 至 T3 | 10.5、51.7、57 | Y = 40.5，X = 47.7、76.2、104.7，按等距处理 |
| A 至 P1、P2、卡尾、金手指起点 | 185.7、205.7、312、46 | Z = 229.2、249.2、355.5、89.5 |
| B 至端子中心 H，W 至口面 D | 10.6、0 | SocketY = 40.4，SocketX = −4，插座口与 W 齐平 |
| 弯头最大外伸 | 超出 W 8，超出 B 14.5 | X 最小 −12，Y 最大 65.5。含弯头外露的整机名义宽度为 212 |

[原始测量点图](measurements/measure.html)及[空白打印单](measurements/RX9070_Measure.pdf)保留上一版照片估值作为对照。实测数据以用户填好的 PDF 和 [measurements.py](source/measurements.py) 为准。内构、鳍片、扇叶、接口伸出量、PCIe 细节和原厂挡板均为安装近似。

### 外罩端部

| 视频接口端 | 卡尾 |
| --- | --- |
| ![接口上方的折形封板与热管开口](preview/io.png) | ![横筋沿卡尾圆角转至 PCIe 侧](preview/tail.png) |

两端横筋下方均有连续的塑料封板。接口端为热管、内排固定柱和视频口留出阶梯形开口。供电侧卷边的外圆角 R14 与内圆角 R11.6 同心，端部倒角沿圆弧延伸。模型树中的 `PortGrille` 和 `TailGrille` 保留原有名称，安装柱让位孔跟随 **RX** 的孔位参数。

端部细节按普通版实拍 IMG_1438、IMG_1439 估算。封板底厚约 1.4 mm，横筋凸起约 1.2 mm。沿显卡厚度方向，筋距约 4.25 mm。倒角暂取 1.8 mm。XT 沿用这组外观尺寸，两款的安装基准与孔位保持不变。

### PCIe 侧底面

![底面四条长筋、三处支撑和两个排风窗](preview/bottom.png)

按普通版[底面正视图](measurements/photos/IMG_1430.jpeg)和[斜视图](measurements/photos/IMG_1431.jpeg)估算，`SideRibs` 的四条长筋沿卡长延伸，筋间保留连续塑料壁，短筋延伸到三处支撑上。以视频接口端 A 为起点，两段排风窗沿卡长分别约在 15.5–145.5 mm 和 160.5–283 mm。中间支撑宽约 15 mm，位于金手指尾钩之后。普通版和 XT 共用这段外罩，模型中支撑与 PCB 的间隙约为 0.2 mm，尚未实测。

## 机壳修改与核对结果

共用机壳保持 204 × 150 × 369 的原有外形。机壳本体不含外露弯头。

- 01 底座工具孔、02 端板和 16 顶框按实测孔心重定位。9 根 Ø3 量规均通过，四个视频口的金属外形投影均可穿过端板。未校验显示线插头包胶。
- 新增插座跨越 Z = 209 的接缝。带屏和无屏的上下壳均已让位。侧窗 Z = 194.95 至 271，沿卡长共 76.05。上端与原束线窗连通。按当前接头宽度，普通版距开口两端余 25、12.55，XT 余 5、12.55。接缝处的开口至 Y = 66.5，距假设接头后缘 1。
- 04 下中梁设台阶，保留 X = 20.15、Z = 197.10 的 ITX 固定孔及孔心半径 4.49 范围内的原有环壁。已核对接缝定位榫与 X = 7、Y = 77 的接缝螺孔。05 上中梁与理线台同步让位。
- [普通版检查](checks/checks.json)与 [XT 检查](checks/checks_XT.json)使用 FreeCAD 回读显卡 FCStd 和 STEP。对带屏通风版分别进行 1,008 和 1,044 对显卡部件与机壳实体求交。按上述线束通道未发现超过 0.00001 mm³ 的交叠。两款模型均做过位置和宽度改动测试。
- [共用机壳检查](checks/case_checks.json)核对了孔位、接头、接缝和 18 个机箱 STEP 实体。[打印件检查](checks/print_checks.json)记录 25 个 STL 的回读结果，带屏、无屏与两种顶盖的四种原位组合均无可测体积交叠。打印姿态回转后，导风板与上壳接触处有小于 0.001 mm³ 的数值重叠。实际装配路径、线束弹性、打印和实物公差仍需试装。

## 在 FreeCAD 中调整

- 在独立卡或核对文件中编辑 **00 · RX**。FirstSocket 和 SecondSocket 始终对应普通版的 P1 和 P2，XTNear 是 XT 新增的一座。更改 PlugWidth 可查看接头厚度沿 Z 的变化。04 组为转接头和布线包络，05 组可单独显示检查量规。卡长是基于额定长度的小量校正，散热组件按尾端定位。显卡外罩宽厚固定。
- 在共用机壳的 **00 · Fit** 中可调整插座中心、PlugWidth、Outboard、RearOverhang 和壳体参数。06 组内有简化显卡、三只接头与 SFX 参考体，07 组是试片。XTNear 驱动近端开口和 T1 刻口，远端开口至少延伸到 Z = 271。接缝、台阶边界单独可调，避免削到定位榫和主板孔。
- 各文件独立。修改显卡参数不会改写共用机壳或其它文件。需要统一重建时，在 [measurements.py](source/measurements.py) 调整输入值，然后按下方顺序生成。打印包和 STEP 都是静态导出。

## 重建与检查

在 `RX9070` 目录执行。下方示例在临时目录生成 `cad/`、`step/`、`checks/` 和 `print/`。不指定 `RX_OUTPUT` 时脚本会写入本目录的同名子目录，请先另存手动修改的模型。预览图和测量资料独立保存。

[机壳基础特征](source/case_features.py)和[实测适配](source/chassis.py)共同生成机壳。重建只需要本目录的 [source](source/) 和上级的 [inventory.json](../original/inventory.json)，现有 FCStd 可独立打开。示例使用 macOS 版 FreeCAD 26.3 自带的 Python，网格检查和打包使用独立的 Python 3.12 环境。

```sh
WORK="$(mktemp -d)"
FC=/Applications/FreeCAD.app/Contents/Resources
mkdir -p "$WORK/profile"
uv venv "$WORK/venv" --python 3.12
uv pip install --python "$WORK/venv/bin/python" numpy==2.5.5 trimesh==5.2.5 manifold3d==4.0.0 scipy==1.18.1 networkx==3.7
export RX_OUTPUT="$WORK/output"
(
  export FREECAD_USER_HOME="$WORK/profile" PYTHONPATH="$FC/lib" QT_QPA_PLATFORM=offscreen
  "$FC/bin/python" -B source/chassis.py
  "$FC/bin/python" -B source/build.py
  "$FC/bin/python" -B source/build.py --xt
  "$FC/bin/python" -B source/verify.py
  "$FC/bin/python" -B source/verify.py --xt
  "$FC/bin/python" -B source/check_case.py "$WORK/meshes"
)
"$WORK/venv/bin/python" -B source/print_compatible.py "$WORK/meshes"
echo "$RX_OUTPUT"
```

如果只想复现随附的打印包，先创建上述临时目录和 Python 环境，设置 `RX_OUTPUT` 后依次执行 `mkdir -p "$RX_OUTPUT"` 和 `cp -R cad "$RX_OUTPUT/"`。然后在上述 FreeCAD 环境中只运行 `check_case.py`，退出该环境后运行 `print_compatible.py`。公开打印包包含 25 个 STL 和一份 README.txt。完整重建时，FreeCAD 重新划分三角面，个别 STL 的面数可能变化。

公开包保留 FF04 MOD BLOCK I 的打印朝向。通风盖的 19 号网片和装配指南由 Audibly Tacit 在 [MakerWorld](https://makerworld.com/en/models/2377491-ff04mod-block-i) 提供，按[原作资料说明](../original/README.md)另行取得。封闭顶盖可直接打印 A4。
