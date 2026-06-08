# Hitbox / Leverless Build Project

本仓库用于管理一台 DIY leverless 格斗控制器的制作资料。当前落地路线是 **Flatbox rev5 + GP2040-CE**：薄型 Choc v1 轴体、Flatbox rev5 PCB/外壳、Waveshare RP2040-Zero 主控、GP2040-CE FlatboxRev5 UF2 固件。

## 当前决策

- 主路线：Flatbox rev5 基础版。
- 外部硬件源文件：`external/flatbox` 作为 git submodule 固定版本。
- 固件：不把 GP2040-CE 源码作为 submodule；通过 `scripts/download-gp2040ce.ps1` 从官方 GitHub release 下载匹配的 UF2。
- 暂不引入 OpenStickCommunity/Hardware submodule；只有切换到 passthrough、Open_Core0 或大按钮 breakout 方案时再加入。

## 快速开始

```powershell
git submodule update --init --recursive
.\scripts\download-gp2040ce.ps1
```

关键文件：

- Flatbox rev5 说明：`external/flatbox/hardware-rev5/README.md`
- PCB Gerber：`external/flatbox/hardware-rev5/pcb/Flatbox-rev5-gerber.zip`
- 3D 打印外壳：`external/flatbox/hardware-rev5/3d-printed-case/`
- BOM：`docs/bom-flatbox-rev5.md`
- 制作流程：`docs/build-flatbox-rev5.md`
- Submodule 策略：`docs/submodule-strategy.md`
- 固件说明：`firmware/README.md`

## 推荐工作流

1. 先按 `docs/bom-flatbox-rev5.md` 确认物料和是否需要热插拔。
2. 用 `docs/checklists/pcb-order.md` 检查 PCB 与外壳下单项。
3. 下载 GP2040-CE FlatboxRev5 UF2，但刷机前再次确认文件名包含 `FlatboxRev5`，不要刷 `WaveshareZero`。
4. 裸板先刷固件并测试 GPIO，再焊轴体/轴座，最后装壳。
5. 装配后按 `docs/checklists/assembly-test.md` 记录每个按钮、SOCD 和输入模式。

## 为什么只把 Flatbox 做 submodule

Flatbox 的 PCB、STL、键帽和 rev5 说明是本项目的直接制作输入，固定 commit 可以保证后续复刻时拿到同一套硬件文件。GP2040-CE 目前只需要发布产物 UF2，直接下载 release 比 submodule 更轻；如果将来要改固件源码或自定义 board config，再把 GP2040-CE 作为 submodule 或 fork。

