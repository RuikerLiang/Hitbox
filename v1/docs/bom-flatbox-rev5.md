# Flatbox Rev5 BOM

当前 BOM 对齐 `external/flatbox/hardware-rev5/README.md`，目标是先做基础 Flatbox rev5，不做 RGB/OLED/passthrough。

| 类别 | 物料 | 数量 | 备注 |
| --- | --- | ---: | --- |
| PCB | Flatbox rev5 PCB | 1 | 用 `external/flatbox/hardware-rev5/pcb/Flatbox-rev5-gerber.zip` 下单，1.6 mm FR-4。 |
| 主控 | Waveshare RP2040-Zero | 1 | 焊到 Flatbox 主 PCB 上。 |
| 轴体 | Kailh Choc v1 low profile switch | 12 | 按手感选红/白/茶等，注意是 Choc v1。 |
| 热插拔座 | Kailh Choc v1 hotswap socket | 12 | 可选；如果使用，底壳要选 hotswap 版本。 |
| 键帽 | Choc 键帽或 Flatbox 3D 打印键帽 | 12 | 3D 打印键帽在 `external/flatbox/3d-printed-buttoncaps/`。 |
| 辅助键 | 6x6 tact switch | 6 | 3D 打印壳用 6x6x5 mm；CNC 壳用 6x6x7 mm 或 6x6x8 mm。 |
| 外壳 | 3D printed top + bottom | 1 套 | `Flatbox-rev5-Top.stl` + `Flatbox-rev5-Bottom.stl`；热插拔用 `Bottom-hotswap.stl`。 |
| 螺丝 | M3x6 flat head screw | 7 | 顶底壳固定。 |
| 防滑 | 橡胶脚垫或 EVA 防滑垫 | 若干 | 薄型 leverless 很轻，底部防滑很关键。 |
| 工具 | 电烙铁、锡丝、助焊剂、镊子、万用表 | 1 套 | 每焊完一类元件都做通断/短路检查。 |
| 固件 | GP2040-CE FlatboxRev5 UF2 | 1 | 用 `scripts/download-gp2040ce.ps1` 下载，文件名应包含 `FlatboxRev5`。 |
| USB | USB-C 数据线 | 1 | 需要能传数据，不要只支持充电。 |

## 采购注意

- 不要把 Choc v1 和 Choc v2 混用；rev5 原始 PCB 面向 Choc v1。
- 如果计划热插拔，外壳、轴座、轴体要一起确认，避免普通底壳顶住轴座。
- PCB 下单通常会有最低数量，可能一次拿到 5 片左右。
- 第一次制作建议先 3D 打印外壳；CNC 铝壳等验证手感和孔位后再做。

