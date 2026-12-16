# FF04 维护指南

本文件适用于整个仓库。文档优先使用中文，保留 FreeCAD 对象名、参数名、零件编号和文件名。尺寸用 mm，体积用 mm³。

## 先确定修改对象

- 从 [README](README.md) 选择型号。RX 9070 使用双 8-pin 机壳。XT 暂停支持，独立显卡、装配核对文件和报告用于复核第三个接头的干涉。5070 Ti 是单独的 16-pin 方案。
- 修改实测值时以 [实测单](RX9070/measurements/RX9070_Measure_实测.pdf) 为依据，更新 `RX9070/source/measurements.py` 和对应说明。保留原始读数与坐标转换的区别。XT 第三座位置和弯头宽度仍是估计值。新增数据注明型号、测量基准与来源。
- 机壳基础特征在 `case_features.py`，实测孔位、开口和接头在 `chassis.py`，内置硬件参考在 `fit_hardware.py`。显卡及装配核对由 `build.py` 生成。模型树中 `Fit` 控制机壳，`RX` 控制显卡。核对文件中的机壳是快照，修改机壳后需更新两款核对文件。
- 保留 `PartID`、`BuildSet`、`SourceSTL` 和表达式所用的内部名称。涉及固定孔或接头时，检查底座工具孔、端板、上下中梁、两种外壳、顶框和三种试片。

## 重建与验证

1. 先检查 `git status --short`。在临时目录重建，避免覆盖手工编辑过的 FCStd。用独立的 FreeCAD Python 进程运行脚本，部分入口会主动退出进程。
2. 按 [RX 重建步骤](RX9070/README.md#重建与检查) 设置 `RX_OUTPUT`。先运行 `chassis.py`，再分别以默认参数和 `--xt` 运行 `build.py` 和 `verify.py`，然后运行 `check_case.py` 和 `print_compatible.py`。最后一步使用独立的网格环境。
3. 核对两份显卡及装配报告、机壳和打印报告。默认机壳有 18 个主件、4 个替换件、3 个试片。公开 ZIP 包含 25 个 STL 和 README.txt。实体检查和网格回读的公差以脚本为准。报告数字模型结果时明确尚需实物验证的部分。
4. 5070 Ti 的重建方法见 [5070Ti/README.md](5070Ti/README.md)。导入前检查 22 个 STL 的指纹。只有在重新核定零件顺序和装配变换后才能更换 `original/inventory.json`。
5. 验证后在原路径更新受影响的交付文件。历史版本由 Git 管理，不另建版本目录或复制整套模型。更新对应的检查记录和预览。仅改文档或目录时核对相对链接、测量页照片引用和脚本路径，无需刷新无关的 CAD 文件。

## 公开仓库边界

- `original/` 只提交来源说明和 `inventory.json`。原作 STL、3MF、指南和含原网片的完整包留在本地。请同时检查 ZIP 内部，参见[来源与导入方法](original/README.md)。
- `.local/` 用于私人原件。发布照片前清除定位及设备元数据，检查序列号。发布实测单前检查批注者和附件，保留读数和测点。不要提交个人路径、FreeCAD 自动备份、缓存和临时网格。
- 提交前检查 `git diff --cached --check`、`git diff --cached --stat` 和 `git ls-files original`。保留来源说明，MIT 仅覆盖本项目的原创部分。
