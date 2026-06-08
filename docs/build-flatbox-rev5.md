# Flatbox Rev5 Build Guide

## 1. 准备源文件

先同步 submodule：

```powershell
git submodule update --init --recursive
```

本项目使用的 Flatbox rev5 文件位于：

| 用途 | 路径 |
| --- | --- |
| 官方 rev5 说明 | `external/flatbox/hardware-rev5/README.md` |
| PCB Gerber | `external/flatbox/hardware-rev5/pcb/Flatbox-rev5-gerber.zip` |
| 普通底壳 | `external/flatbox/hardware-rev5/3d-printed-case/Flatbox-rev5-Bottom.stl` |
| 热插拔底壳 | `external/flatbox/hardware-rev5/3d-printed-case/Flatbox-rev5-Bottom-hotswap.stl` |
| 顶壳 | `external/flatbox/hardware-rev5/3d-printed-case/Flatbox-rev5-Top.stl` |
| 键帽 | `external/flatbox/3d-printed-buttoncaps/` |

## 2. 下单 PCB 与打印外壳

PCB：

- 使用 `Flatbox-rev5-gerber.zip`。
- PCB 厚度选 1.6 mm。
- 其他参数先用板厂默认值，只按偏好选择颜色。

3D 打印：

- 层高可先用 0.20 mm。
- 顶壳倒置打印。
- 底壳正常方向打印。
- Flatbox 官方说明这两个外壳件不需要支撑。
- 使用热插拔座时，底壳选 `Flatbox-rev5-Bottom-hotswap.stl`。

## 3. 下载固件

```powershell
.\scripts\download-gp2040ce.ps1
```

脚本会从 OpenStickCommunity/GP2040-CE 最新 release 中选择 `FlatboxRev5` UF2。刷机前检查文件名：

```text
GP2040-CE_<version>_FlatboxRev5.uf2
```

不要使用 `WaveshareZero` UF2。虽然主控是 Waveshare RP2040-Zero，但 Flatbox rev5 的 GPIO 映射不同。

## 4. 焊接顺序

1. 检查空 PCB 外观、短路和断线风险。
2. 焊 RP2040-Zero 到主 PCB，确认 USB 口方向。
3. 如果做热插拔，焊 12 个 Choc hotswap socket。
4. 如果不做热插拔，焊 12 个 Choc v1 轴体。
5. 焊 6 个 6x6 tact switch。
6. 每完成一类元件，用万用表检查电源和 GND 是否短路。

## 5. 刷机与测试

1. 按住 RP2040-Zero 的 BOOT，按 RESET 或插入 USB。
2. 电脑出现 `RPI-RP2` 盘后，把 FlatboxRev5 UF2 复制进去。
3. 等设备自动重启。
4. 用 Gamepad Tester、Steam 输入或 GP2040-CE Web Config 检查输入。
5. 装壳前先测试每个按键。

## 6. 装壳

结构顺序：

```text
键帽
Choc 轴体
主 PCB
底壳
防滑垫
```

螺丝孔第一次装配不要强拧；先轻轻旋入给塑料孔攻牙。装完后检查所有键帽回弹是否蹭壳。

