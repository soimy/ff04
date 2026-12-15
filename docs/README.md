# FF04 装机手册

[中文 PDF](FF04-Guide-zh-CN.pdf) · [English PDF](FF04-Guide-en.pdf) · [中文网页版](../README.md) · [English web guide](../README.en.md)

## 如何同步两个 PDF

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

认件图来自共用机壳的 25 个 FreeCAD 实体，逐件调整视角和显示比例。修改几何或编号后，请同步检查图中的零件和两份 README 的说明。供电图分为[中文](../RX9070/measurements/Power_layout.svg)和[英文](images/power-en.svg)。
