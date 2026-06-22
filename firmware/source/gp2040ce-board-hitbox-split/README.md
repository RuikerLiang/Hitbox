# HitboxSplit GP2040-CE Board Config

This directory stores the project-owned copy of the custom GP2040-CE board config.

Build usage:

```bash
cd /mnt/d/zkr/WorkSpace/hitbox
source firmware/env/archlinux-gp2040ce.sh
mkdir -p "$GP2040CE_ROOT/configs/HitboxSplit"
cp firmware/source/gp2040ce-board-hitbox-split/BoardConfig.h "$GP2040CE_ROOT/configs/HitboxSplit/BoardConfig.h"
cd "$GP2040CE_ROOT"
cmake -S . -B "$HITBOX_ROOT/firmware/build/gp2040ce-hitboxsplit" -G Ninja
cmake --build "$HITBOX_ROOT/firmware/build/gp2040ce-hitboxsplit"
```

Current policy:

- `SW5` and `SW15` are duplicate `UP`.
- `SW6` is `S1`.
- `SW16` is `S2`.
- OLED I2C uses `SDA=GP13`, `SCL=GP12`.
