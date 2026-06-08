# Firmware

当前固件路线是 GP2040-CE 官方发布的 FlatboxRev5 UF2。

下载：

```powershell
.\scripts\download-gp2040ce.ps1
```

脚本会写入 `firmware/downloads/`，该目录被 `.gitignore` 忽略，因为 UF2 可以从官方 release 重复下载。

## 重要规则

- Flatbox rev5 使用 `FlatboxRev5` UF2。
- 不要使用 `WaveshareZero` UF2；主控虽然是 Waveshare RP2040-Zero，但 Flatbox rev5 的引脚映射不一样。
- 如果改用 Flatbox Rev 5 USB Passthrough，下载时使用：

```powershell
.\scripts\download-gp2040ce.ps1 -Passthrough
```

## 手动下载链接

- GP2040-CE releases: https://github.com/OpenStickCommunity/GP2040-CE/releases
- GP2040-CE downloads: https://gp2040-ce.info/downloads/

