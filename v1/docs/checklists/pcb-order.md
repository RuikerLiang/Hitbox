# PCB / Case Order Checklist

## PCB

- [ ] Gerber 使用 `external/flatbox/hardware-rev5/pcb/Flatbox-rev5-gerber.zip`。
- [ ] PCB 厚度为 1.6 mm。
- [ ] 数量符合板厂最低下单量。
- [ ] 订单备注没有误写成其他 Flatbox revision。
- [ ] 下单前确认 submodule commit：`git -C external/flatbox rev-parse HEAD`。

## 3D 打印

- [ ] 顶壳：`Flatbox-rev5-Top.stl`。
- [ ] 不热插拔底壳：`Flatbox-rev5-Bottom.stl`。
- [ ] 热插拔底壳：`Flatbox-rev5-Bottom-hotswap.stl`。
- [ ] 层高先用 0.20 mm。
- [ ] 顶壳倒置打印。
- [ ] 底壳正常方向打印。
- [ ] 确认不需要支撑后再切片。

## 采购联动

- [ ] 如果买了 Choc hotswap socket，打印 hotswap 底壳。
- [ ] 如果不买 hotswap socket，直接焊 Choc v1 轴体。
- [ ] 辅助 tact switch 高度匹配外壳：3D 打印壳用 6x6x5 mm。

