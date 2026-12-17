# FF04 · ASUS PRIME RX 9070

**[参数化机壳与内置硬件](cad/FF04_PRIME_2x3x_Adaptive.FCStd)**　·　[机壳 STEP](step/FF04_PRIME_2x3x_Adaptive.step)　·　[STL 打印包](print/FF04_PRIME_2x3x_Adaptive_Print.zip)　·　[P1S 分盘 3MF](print/FF04_PRIME_2x3x_Adaptive_P1S.3mf)　·　[返回 FF04 目录](../README.md)

当前仅按 **PRIME RX 9070 OC 双 8-pin** 试装。[XT 暂停支持](#xt-暂停支持)。机壳沿用 `2x3x` 文件名，下载链接不变。各目录只放当前文件，历史版本可从 Git 查看。

- [cad](cad/) 提供原生模型和装配核对文件。[step](step/) 用于交换模型，[print](print/) 提供试片与打印件。
- [source](source/) 保存生成与检查脚本，[measurements](measurements/) 保存实测资料和照片。[checks](checks/) 和 [preview](preview/) 分别存放检查报告与预览。

| 型号 | FF04 装配核对 | 独立显卡 | 交换文件 | 依据 |
| --- | --- | --- | --- | --- |
| PRIME RX 9070 OC | [双 8-pin 装配](cad/FF04_RX9070_Check.FCStd) | [FreeCAD](cad/PRIME_RX9070_O16G.FCStd) | [STEP](step/PRIME_RX9070_O16G.step) | [用户实测单](measurements/RX9070_Measure_实测.pdf)、[实拍照片](measurements/photos/)与[模型预览](preview/preview.png) |

从主板侧看，SFX 电源靠左，风扇朝外壳进风，模组口朝右。显卡第三把风扇的气流可经背板窗和上中梁，通向上壳右侧格栅。[查看风道、支架和过线孔](#sfx-电源与风道)。

## 在机壳里检查干涉

选中模型树中的组，按 **空格** 切换。可先隐藏 03 壳体与导风板，显示 06 双弯头和 08 至 12 组，再逐一打开要检查的外壳。07 是可打印试片。以下硬件组默认隐藏，机壳 STEP 和打印包均不包含它们。

![主板侧的上下壳格栅、电源风扇、显卡贯穿窗和交流插头占位](preview/hardware.png)

| 组 | 建模依据与核对项 |
| --- | --- |
| 08 显卡 | [独立显卡](cad/PRIME_RX9070_O16G.FCStd)拆挡板后的 56 个部件，含两端封板、圆角倒角和 PCIe 侧裙板。按原装配坐标内嵌，无需外部文件。修改 `Fit` 不改变这张卡的几何。 |
| 09 标准 SFX | 外形 125 × 100 × 63.5 mm，位于 X=70–170、Y=71–134.5、Z=219–344。风扇朝外壳（+Y），C14 和开关在左（+X），模组口在右（−X）。风扇参考 [SF750](https://www.corsair.com/ww/en/p/psu/cp-9020284-na/sf-series-sf750-fully-modular-80-plus-platinum-sfx-power-supply-cp-9020284-na) 的 Ø92 规格。 |
| 10 Mini-ITX | 170 × 170 × 1.6 mm，沿用下中梁的四个孔。6 mm 铜柱从 Y=58 顶到 PCB 背面 Y=64，后置 I/O 朝底座。插座、内存、供电散热片和接口仅代表一种可能的布局。 |
| 11 CPU 下压散热器 | 参照 [IS-67-XT](https://www.idcooling.com/product/detail?id=395&name=IS-67-XT+BLACK) 的 120 × 120 × 67 mm 外形和 15 mm 风扇，向主板送风。按 CPU 顶面比 PCB 正面高 8 mm 估算，风扇外面到达 Y=140.6。 |
| 12 SFX 插头 | 两端各伸出 22 mm，按低矮 C13 弯头及全部模组口插满估算。插座布局和包胶尺寸仅供核对，未建软线和弯曲半径。 |

在 **00 · Fit → 08 ITX** 按实际主板修改 `CpuX`、`CpuZ`（机箱坐标），CPU 和散热器会一起移动。`CoolerHeight` 从 CPU 顶面起量，包含风扇，须大于 35 mm。模型固定底座、热管与风扇厚度，通过鳍片高度调整总高。

**CPU 位置会影响限高。** 示例 X=100、Z=115 mm 时，67 mm 散热器与两种下壳均无实体交叠。将 Z 改成 113.5 mm，扇框就和带屏下壳内沿交叠约 33.37 mm³。请按实际主板测量 CPU 中心、顶面高度和内存高度。

## SFX 电源与风道

![上壳开孔、上中梁与橙色托架、电源和插头占位](preview/upper.png)

- **安装与交流线。** 05 上中梁、06 下托、07 上压板与 09 带屏上壳或 A2 无屏上壳配套使用。左侧壁有排风孔和低矮 C13 插头凹位。沿上中梁左侧三个线夹布线，试合下托的两个限位角和上压板，检查插头与侧壁的间隙。
- **模组线。** 右侧留给插头和出线。下托设有 46 × 42 mm 圆角过线孔和两道扎带槽。线束尽量向下穿过托架，避开显卡贯穿窗。

![上下壳格栅正视和斜视，左右两组上壳长孔齐顶齐底](preview/rear.png)

两种上壳的背面格栅均覆盖 Z=235.5–331.5 mm。两组长孔齐顶齐底，中间留出竖向装饰槽。左侧起 12 列与下壳共用中心线、11 mm 列距和交错顺序，右端再延伸两列。上壳背面孔宽 6.8 mm，下壳和侧面孔宽 6 mm，端部均为 R2。

[风道检查](source/check_airflow.py)沿 +Y 计算直通投影。上中梁完全让开约 4,746 mm² 的显卡背板窗。扣除电源遮挡后约剩 3,269 mm²，经过格栅后约剩 1,792 mm²，插满模组插头后约剩 1,314 mm²。电源风扇投影圆内的通孔约为 2,768 mm²。两种上壳的[计算结果](checks/case_checks.json)一致。投影未计软线、滤网与气流转弯，热风回流、实际温度和支架承重仍需实测。

## Bambu Studio 分盘

用 Bambu Studio 打开 [P1S 工程](print/FF04_PRIME_2x3x_Adaptive_P1S.3mf)，保留原始位置。**先打第 15 盘的三件试片**，确认弯头和孔位后再选整机用盘。25 件中包含互斥的替换件，请勿直接打印全部 15 盘。

| 选择 | 打印盘号 |
| --- | --- |
| 无屏、封闭顶盖 | 第 01–10 盘，共 16 件。预计约 1.24 kg、43 小时 39 分钟，不含试片 |
| 改为带屏 | 用第 11、12、13 盘替换第 03、02、09 盘，其余不变 |
| 改为通风顶盖 | 用第 14 盘替换第 08 盘，另备[原作 19 号网片](../original/README.md) |

![15 盘的零件编号、预计耗时和材料重量](preview/plates.png)

项目使用 P1S、0.4 mm 喷嘴、纹理 PEI 板、ABS-GF、0.24 mm 层高、4 道墙、15% 填充和自动树状支撑。仅在平台内旋转、平移现有打印件。未移植参考件的手绘接缝、局部层高或防翘耳。全部 15 盘已在 Bambu Studio 试切，尚未实打。工程不含 G-code，请根据实际机器、耗材和支撑设置重新切片，检查首层边缘和支撑接触面。

## 试装前先确认

![双 8-pin 侧窗修改前后，长孔与电源口之间保留 9.55 mm 壳壁](preview/power-window.png)

**请用窗口长 42.5 mm 的 T1 复核新上壳。** 旧版 T1 的窗口长 76.05 mm，会漏掉靠近窗边的干涉。T2、T3 可以沿用。

[装机手册中的测量卡图解](../README.md#t1-供电尺找零点) · [四页速查 PDF（A4 横版）](../docs/FF04-RX9070-Gauges-zh-CN.pdf)

按 100% 打印同一套打印包里 `00_Test` 的三件试片，或选 P1S 第 15 盘。断电取卡，记下原厂 I/O 挡板内侧的安装面 A，再拆下挡板。图中橙色试片取自机壳模型的 07 组，显卡取自 08 组。

### T1 供电尺

短挡边够不到挡板。用直尺平贴外排两根安装柱 E1、E2 的端面，伸到供电侧。让短挡边朝卡尾的内面与直尺贴柱的那面齐平，尺身沿卡长放直。

![T1 供电尺用直尺从 E1、E2 引出安装面 A](preview/gauge-t1-datum.png)

从 A 起跳过 165.7 mm 的刻口，后两道分别对准 P1、P2 中心（185.7、205.7 mm）。两只弯头一起试，检查卡扣、凸缘和窗边。

![T1 对准 P1、P2，右图绿色块按 CAD 单只宽 18.5 mm 示意](preview/gauge-t1-power.png)

**接头实测与 CAD 占位。** PRIME RX 9070 OC 使用的 180° 弯头样件补测为 30.4 × 18 mm。按 30.4 mm 沿卡厚、18 mm 沿卡长计算，两个插座中心距 20 mm，弯头之间留 2 mm，42.5 mm 窗口两端各留 2.25 mm。样件超出 W 侧 8 mm、B 侧 14.5 mm，背板侧余量为 2 mm。CAD 仍用 18.5 mm 宽的占位，图中两只之间留 1.5 mm。实装时请将卡扣和凸缘计入最大外宽。

### T2 视频端试片

正对视频端，风扇朝上。先对齐三个 DP 和一个 HDMI，再看内排四个横长孔和外排两个竖长孔能否同时露出孔心。右上圆孔用于连接底座。试片厚 1.6 mm，正式端板 02 厚 3.5 mm，显示线能否插到底还要用 02 复核。

![T2 贴合视频端，检查四个接口和两排六个孔心](preview/gauge-t2-io.png)

### T3 卡尾试片

正对卡尾，背板 B 朝上，试片留边较长的一端朝供电侧 W。让三个长孔同时对准尾柱，试片应自然平贴。首尾孔距实测 57 mm，模型按两段各 28.5 mm 等分。不要拧螺钉拉正。

![T3 贴合卡尾，检查 51.7 mm 首孔位置、57 mm 跨距和 10.5 mm 背板偏距](preview/gauge-t3-tail.png)

卡尾至顶框下表面有 1.5 mm 余量。请确认尾柱端面、螺纹、垫片和有效啮合深度。模型中的 Ø3 量规只检查机壳通孔，不能据此选显卡螺钉。

## XT 暂停支持

靠近挡板的第三座按[普通版侧视图](https://dlcdnwebimgs.asus.com/gain/f5ff7b01-dff3-429f-97b6-95082e282e9a/w1000)与 [XT 侧视图](https://dlcdnwebimgs.asus.com/gain/646b2021-fa91-489a-817d-a79624999f3f/w1000)估计，中心距挡板内面 165.7 mm。按现有弯头宽度和走线假设，[机壳实体检查](checks/case_checks.json)发现第三个弯头与两种下壳各重叠约 **1,662.61 mm³**，与两种上壳各重叠约 **1,553.30 mm³**。向内走线还会遇到以下问题。

- 将回折段直接延伸至 X=55，与 04 下中梁重叠约 **389.57 mm³**。
- 回折段在 X=14.65 处绕开下中梁，仍与 Mini-ITX 主板的 PCB 重叠约 **451.76 mm³**。交叠发生在 Y=64 至 65.5、Z=199.95 至 207.26 附近。

以上两种走线均未通过检查。第三座和弯头外形尚未实测。[XT 装配核对](cad/FF04_RX9070XT_Check.FCStd)包含当前机壳的 18 个主体零件，不含主板。[机壳检查脚本](source/check_case.py)另将第三个弯头与主板求交。[独立卡](cad/PRIME_RX9070XT_O16G.FCStd)、[STEP](step/PRIME_RX9070XT_O16G.step)、[预览](preview/preview_XT.png)和[显卡检查报告](checks/checks_XT.json)仅供复核。机壳 06 组只提供双口弯头和网片。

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

[原始测量点图](measurements/measure.html)及[空白打印单](measurements/RX9070_Measure.pdf)标有拍照估值，供定位测点时对照。实测数据以用户填好的 PDF 和 [measurements.py](source/measurements.py) 为准。内构、鳍片、扇叶、接口伸出量、PCIe 细节和原厂挡板均为安装近似。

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

机壳保持 204 × 150 × 369 的原有外形。机壳本体不含外露弯头。

- 01 底座工具孔、02 端板和 16 顶框按实测孔心重定位。9 根 Ø3 量规均通过，四个视频口的金属外形投影均可穿过端板。未校验显示线插头包胶。
- 09、A2 上壳的双 8-pin 侧窗沿卡长为 Z=217.95–260.45，净长 42.5 mm。侧壁从 Y=52 开到 67.5，按 CAD 单只宽 18.5 mm 的占位，上下两端和背板侧各留 2 mm。08、A1 下壳已补齐接缝处的缺口。
- 上方长孔下端上移 5.3 mm，范围为 Z=270–333.25，保留孔宽 10.3 mm 和 R4.9 圆角。长孔和侧窗之间沿 Z 留有 9.55 mm 实体。
- 04 下中梁设台阶，保留 X = 20.15、Z = 197.10 的 ITX 固定孔及孔心半径 4.49 范围内的原有环壁。已核对接缝定位榫与 X = 7、Y = 77 的接缝螺孔。05 上中梁与理线台同步让位。
- [普通版检查](checks/checks.json)使用 FreeCAD 回读显卡 FCStd 和 STEP，对带屏通风版的 1,008 对显卡部件与机壳实体求交，未发现超过 0.00001 mm³ 的交叠。
- [机壳检查](checks/case_checks.json)核对了孔位、接头、接缝和 18 个机箱 STEP 实体。默认位置下，电源、插头占位和机壳之间未发现实体交叠。[打印件检查](checks/print_checks.json)记录 25 个 STL 的回读结果，带屏、无屏与两种顶盖的四种原位组合均无可测体积交叠。打印姿态回转后，导风板与上壳接触处有小于 0.001 mm³ 的数值重叠。实际装配路径、线束弹性、打印和实物公差仍需试装。

## 在 FreeCAD 中调整

- 在独立卡或核对文件中编辑 **00 · RX**。FirstSocket 和 SecondSocket 始终对应普通版的 P1 和 P2，XTNear 是 XT 新增的一座。更改 PlugWidth 可查看接头厚度沿 Z 的变化。04 组为转接头和布线包络，05 组可单独显示检查量规。卡长是基于额定长度的小量校正，散热组件按尾端定位。显卡外罩宽厚固定。
- 在机壳的 **00 · Fit** 中，`FirstSocket`、`SecondSocket` 与 `PlugWidth` 决定双弯头的上下边界，`RearOverhang` 决定后缘。`EndMargin` 控制侧窗三边余量，默认 2 mm。T1 窗口跟随侧窗上下边界，`XTNear` 只控制 T1 的近端参考刻口。侧窗上缘升高时，上方长孔会从下端缩短，至少留出 5 mm 壳壁。04、05 中梁另保留原有的内部走线空间。
- 各文件独立。修改显卡参数不会改写机壳或其它文件。需要统一重建时，在 [measurements.py](source/measurements.py) 调整输入值，然后按下方顺序生成。打印包和 STEP 都是静态导出。

## 重建与检查

在 `RX9070` 目录执行。下方示例在临时目录生成 `cad/`、`step/`、`checks/` 和 `print/`。不指定 `RX_OUTPUT` 时脚本直接更新本目录的同名文件。手工调整过的几何请先同步到源码，验证后再覆盖交付文件。预览图和测量资料独立保存。

[机壳基础特征](source/case_features.py)和[实测适配](source/chassis.py)共同生成机壳。[核对模型脚本](source/fit_hardware.py)调用独立显卡生成器并建立电源、主板、散热器与插头占位。带 `--xt` 的命令用于复核第三个接头的干涉。重建只需要本目录的 [source](source/) 和上级的 [inventory.json](../original/inventory.json)，现有 FCStd 可独立打开。示例使用 macOS 版 FreeCAD 26.3 自带的 Python，网格检查和打包使用独立的 Python 3.12 环境。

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

### 重新摆盘

先按上述步骤生成打印 ZIP，再在同一个网格环境安装 Shapely。默认从随附的 P1S 工程读取全局设置，按 [arrange_3mf.py](source/arrange_3mf.py) 的分盘表重新载入 ZIP 中的 25 个 STL。脚本会检查平台禁区和零件间距，调用 Bambu Studio 生成缩略图，核对盘名与零件后写入 `$RX_OUTPUT/print/`。

```sh
uv pip install --python "$WORK/venv/bin/python" shapely==2.2.0
"$WORK/venv/bin/python" -B source/arrange_3mf.py
```

可用 `--studio` 指定 Bambu Studio 可执行文件，或用 `--template` 指定可信的 P1S 单耗材 3MF。换模板会带入该工程的打印机、工艺和耗材设置。模型、参数或排布变动后请重新试切并更新分盘图。
