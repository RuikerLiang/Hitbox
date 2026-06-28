# External Dependencies

This directory contains third-party sources, downloaded release artifacts, and reference packages that should not live in the project root.

| Path | Type | Purpose |
| --- | --- | --- |
| `external/flatbox` | git submodule | Upstream Flatbox hardware reference. |
| `external/hxxh` | unpacked third-party package | HXXH acrylic/CNC and Gerber reference package. |
| `external/keyswitches.pretty` | imported footprint library | KiCad MX/Kailh switch socket footprint source. |
| `external/gp2040-ce` | downloaded release artifact area | GP2040-CE UF2 files and notes. |
| `external/pico-sdk` | local SDK checkout | Raspberry Pi Pico SDK for custom firmware builds; ignored by git and reproducible. |

Submodule sync:

```powershell
git submodule update --init --recursive
```

Downloaded UF2 files are reproducible with `scripts/download-gp2040ce.ps1` and are ignored under `external/gp2040-ce/downloads/`.

The Pico SDK checkout is also local/reproducible:

```powershell
wsl.exe -d archlinux --cd /mnt/d/zkr/WorkSpace/hitbox -- bash -lc "git clone https://github.com/raspberrypi/pico-sdk.git external/pico-sdk && git -C external/pico-sdk submodule update --init"
```
