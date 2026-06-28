# Hardware

本目录保留本项目自己的硬件备注、改版记录和制造输出。上游 Flatbox 文件不复制到这里，统一通过 submodule 引用：

```text
external/flatbox/hardware-rev5/
```

## 当前使用的上游文件

| 用途 | 上游路径 |
| --- | --- |
| PCB Gerber | `external/flatbox/hardware-rev5/pcb/Flatbox-rev5-gerber.zip` |
| 顶壳 STL | `external/flatbox/hardware-rev5/3d-printed-case/Flatbox-rev5-Top.stl` |
| 普通底壳 STL | `external/flatbox/hardware-rev5/3d-printed-case/Flatbox-rev5-Bottom.stl` |
| 热插拔底壳 STL | `external/flatbox/hardware-rev5/3d-printed-case/Flatbox-rev5-Bottom-hotswap.stl` |
| 键帽 | `external/flatbox/3d-printed-buttoncaps/` |

如果后续修改 STL、KiCad 或 Gerber，不直接改 submodule 内文件；应在本目录新建改版文件并记录来源 commit。

