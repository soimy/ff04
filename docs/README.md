# FF04 装机手册

[中文 PDF](FF04-Guide-zh-CN.pdf) · [English PDF](FF04-Guide-en.pdf) · [中文网页版](../README.md) · [English web guide](../README.en.md)

## 测量卡图解

[中文操作步骤](../README.md#t1-供电尺找零点) · [English instructions](../README.en.md#t1-set-the-zero-point) · [四页横版速查 PDF](FF04-RX9070-Gauges-zh-CN.pdf)

两份装机手册的第 4–7 页依次说明 T1 找零点、T1 试弯头、T2 视频端和 T3 卡尾。四幅标注图位于 [RX9070/preview](../RX9070/preview/) 下，文件名以 `gauge-` 开头。横版速查 PDF 单独维护，图示、实测尺寸或试片变化时需一并核对。

## 如何同步中英文装机手册

正文直接取自仓库根目录的两份 README。先改 Markdown，再重新导出。装机手册中每个二级标题单独占一页，封面的目录由这些标题自动生成。图里的编号对应打印包中的文件名前缀。

在仓库根目录执行下面的命令。示例使用 Node.js 24 或更新版本，依赖装在临时目录里。两份手册会写回 `docs/`。

```sh
WORK="$(mktemp -d)"
npm install --prefix "$WORK" --no-audit --no-fund marked@17.0.5 playwright@1.62.1
cp docs/export.mjs "$WORK/"
"$WORK/node_modules/.bin/playwright" install chromium
node "$WORK/export.mjs"
```

本机已有 Chrome 时可以跳过安装 Chromium 的步骤，改用 `CHROME_PATH="/path/to/chrome" node "$WORK/export.mjs"`。中文排版需要系统提供苹方或 Noto Sans CJK SC。不同字体会影响换行。脚本会检查图片、仓库路径和页面高度。导出后再检查目录、表格、图片和页脚。

## 认件图

[试片](images/gauges.png) · [替换件](images/options.png) · [底座与前面板](images/base.png) · [中梁与电源](images/spine.png) · [顶框与顶盖](images/lid.png)

认件图来自 RX 9070 机壳的 25 个 FreeCAD 实体，逐件调整视角和显示比例。修改几何或编号后，请同步检查图中的零件和两份 README 的说明。电源朝向、模组线过孔和上壳格栅见 [SFX 电源与风道](../RX9070/README.md#sfx-电源与风道)。
