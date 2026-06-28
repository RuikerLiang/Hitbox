# Assembly Test Checklist

## 焊接前

- [ ] PCB 外观无明显断线、划伤、桥连。
- [ ] RP2040-Zero USB 口方向与 Flatbox README 图片一致。
- [ ] 万用表确认 5V/3V3/GND 没有短路。

## 刷机

- [ ] 进入 BOOTSEL 后电脑出现 `RPI-RP2`。
- [ ] UF2 文件名包含 `FlatboxRev5`。
- [ ] UF2 复制后设备自动重启。
- [ ] 电脑识别为手柄或可进入 GP2040-CE Web Config。

## 输入测试

| 输入 | 结果 |
| --- | --- |
| Left |  |
| Down |  |
| Right |  |
| Up / Jump |  |
| B1 |  |
| B2 |  |
| B3 |  |
| B4 |  |
| L1 |  |
| R1 |  |
| L2 |  |
| R2 |  |
| Start |  |
| Select |  |
| Home |  |
| Capture / Aux |  |
| L3 |  |
| R3 |  |

## SOCD / 模式

- [ ] Left + Right 输出符合预期。
- [ ] Up + Down 输出符合预期。
- [ ] PC 使用模式记录：`__________`。
- [ ] SOCD 模式记录：`__________`。
- [ ] 断电重插后输入模式保持。

## 装壳后

- [ ] 所有键帽回弹顺畅。
- [ ] 螺丝没有顶住 PCB 或造成外壳翘曲。
- [ ] 底部防滑垫稳定。
- [ ] 连续按压 5 分钟没有丢输入或卡键。

