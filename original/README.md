# FF04MOD BLOCK I 原作资料

[Audibly Tacit 的 MakerWorld 发布页](https://makerworld.com/en/models/2377491-ff04mod-block-i)提供原始模型和装配指南。原作者在[发布说明](https://www.reddit.com/r/3Dprinting/comments/1r0tiik/ff04mod_block_i_my_printable_sff_case_build_for_a/)和指南中致谢 [Qiyun](https://makerworld.com/en/@qiyun)。下载和使用上游文件时，请遵守原作页面标示的许可。

本目录只跟踪本说明和 [inventory.json](inventory.json)。清单记录原文件名、SHA-256、打印朝向与装配变换。原作文件由使用者在本地取得。

## 哪些情况下需要下载

| 目的 | 所需资料 |
| --- | --- |
| 打开现有 FreeCAD、STEP，重建 RX 系列或制作试片 | 无需额外文件 |
| 打印通风顶盖 | 从原作取得 `Case Top Cover Mesh Ver 2 3mf.3mf`，作为 19 号网片。按原作说明切片，配合 17 和 18 号件使用 |
| 打印封闭顶盖 | 使用仓库打印包的 A4，无需网片 |
| 从头重建 5070 Ti | 需下载并解压原作的 22 个 STL |
| 查阅安装顺序 | 在原作页面查看 FF04MOD BLOCK I Build Guide |

## 本地放置方法

将解压后的网格直接放在本目录的 `FF04MOD+BLOCK+I/` 下，避免多套一层目录。示例中的文件名与下载时一致，部分模型带有两个 `.stl` 后缀。

```text
original/
├── README.md
├── inventory.json
├── FF04MOD+BLOCK+I/
│   ├── Base Labeled V2.stl.stl
│   ├── Case Top Cover Mesh Ver 2 3mf.3mf
│   └── …其余模型
└── FFO4MODBlockI Build Guide.pdf
```

[5070 Ti 预处理脚本](../5070Ti/source/prepare.py)按清单顺序逐个检查 STL 的文件名和 SHA-256。提示文件不匹配时，请先检查解压路径、重复扩展名和上游版本。不同版本的网格可能需要重新标定装配变换。

[返回 FF04](../README.md)
