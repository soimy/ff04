# FF04 · PRIME 5070 Ti

[打开 FreeCAD 机壳](FF04_PRIME_5070Ti.FCStd) · [下载 STEP 压缩包](FF04_PRIME_5070Ti.step.zip) · [返回 FF04 目录](../README.md)

这是按 [FF04 原始文件](../original/README.md) 重建的 5070 Ti 版，保留 16-pin 装饰盖。默认显示 18 个主件。STEP 压缩包需先解压。RX 9070 和 9070 XT 的零件与打印包请从[共用版目录](../RX9070/README.md)取用。

## 从原始网格重建

先按[原作导入方法](../original/README.md)把 22 个 STL 放到仓库内的 `original/FF04MOD+BLOCK+I/`。直接打开现有模型无需下载这些文件。

在本目录执行。使用 macOS 版 FreeCAD 26.3 和独立的 Python 3.12 环境。所有中间文件、FCStd 和 STEP 都写入临时目录，现有模型保持原样。

```sh
WORK="$(mktemp -d)"
FC=/Applications/FreeCAD.app/Contents/Resources
uv venv "$WORK/venv" --python 3.12
uv pip install --python "$WORK/venv/bin/python" numpy==2.5.5 trimesh==5.2.5 manifold3d==4.0.0 scipy==1.18.1 networkx==3.7
mkdir -p "$WORK/profile" "$WORK/model"
"$WORK/venv/bin/python" source/prepare.py "$WORK/model"
(
  cd source
  export FREECAD_USER_HOME="$WORK/profile" PYTHONPATH="$FC/lib" QT_QPA_PLATFORM=offscreen
  "$FC/bin/python" -B solids.py "$WORK/model"
  "$FC/bin/python" -B -c 'import build; build.run_in_dedicated_process()' "$WORK/model"
  "$FC/bin/python" -B exchange.py "$WORK/model"
  "$FC/bin/python" -B verify.py "$WORK/model/FF04_PRIME_5070Ti.FCStd"
)
echo "$WORK/model"
```
