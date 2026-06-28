# Hitbox Split GP2040-CE Firmware Plan

This file is the firmware-side plan for the current custom split PCB.

Source of truth:

- PCB/layout plan: `D:\zkr\WorkSpace\hitbox\plan.md`
- Left PCB project: `D:\zkr\WorkSpace\hitbox\pcb\current\pcb-hitbox-joy-left-schematic-only.eprj2`
- Right PCB project: `D:\zkr\WorkSpace\hitbox\pcb\current\pcb-hitbox-joy-right-100x100-clean.eprj2`

## Recommended Firmware Strategy

Use GP2040-CE, but treat the current board as a custom RP2040-Zero board.

Do not rely on the default `FlatboxRev5` pin map for the final build. The current PCB uses a custom split-board FPC, extra UP/option buttons, and OLED pins that must be explicitly mapped.

Implementation should happen in two stages:

1. Bring-up stage: flash a compatible GP2040-CE RP2040-Zero/FlatboxRev5 UF2, enter Web Configurator, manually set GPIO/input/peripheral mapping, and verify every physical input.
2. Final stage: create a custom GP2040-CE board configuration so a clean flash already contains the correct pin mapping, OLED mapping, and default behavior.

`arm-none-eabi-gcc` can be part of the toolchain, but it is not the whole firmware workflow. Use the GP2040-CE build system instead of writing a bare RP2040 USB gamepad firmware from scratch.

Project-local Arch WSL environment:

```bash
cd /mnt/d/zkr/WorkSpace/hitbox
source firmware/env/archlinux-gp2040ce.sh
```

This sets `PICO_SDK_PATH` to `external/pico-sdk` for the current shell only. Do not write this into `~/.bashrc`, `~/.zshrc`, or other global shell config.

For the early bring-up build, default to `SKIP_WEBBUILD=TRUE` so Node/npm are not required. For a release-quality build that regenerates the built-in Web Configurator, install Node/npm and set `SKIP_WEBBUILD=FALSE`.

Arch Linux package note:

- Minimal early bring-up: do not install Node/npm; keep `SKIP_WEBBUILD=TRUE`.
- If Web Configurator assets must be rebuilt: install `nodejs-lts-iron npm`.
- `nodejs-lts-iron` provides `nodejs=20.20.2` and satisfies `npm`'s `nodejs>=20.17.0` dependency.
- Arch also packages `pnpm`, `yarn`, `bun`, and `deno`, but GP2040-CE's documented build path uses NodeJS/NPM; these are not a lower-risk drop-in replacement for this project.

## Electrical Input Assumption

All switch inputs are active-low:

- One side of each switch goes to one GPIO.
- The other side goes to `POWER_GND`.
- Firmware enables pull-ups and treats a grounded GPIO as pressed.

This matches GP2040-CE's normal button wiring model.

## OLED / I2C Mapping

OLED is a 4-pin I2C module on the left board, routed through the 12-pin FPC to U1 on the right board.

| OLED pin | Net | RP2040 GPIO |
|---|---|---:|
| GND | POWER_GND | - |
| VCC | 3V3 | - |
| SCL | OLED_SCL | GP12 |
| SDA | OLED_SDA | GP13 |

Set OLED VCC to `3V3`, not `5V`.

For a common 0.91 inch SSD1306 module, start with SSD1306 I2C settings. Confirm whether the module is `128x32` or `128x64` before finalizing the display configuration.

## Physical Net To GPIO Plan

| Physical ref / net | Role | RP2040 GPIO | GP2040-CE logical target |
|---|---|---:|---|
| SW1 / LEFT | Direction left | GP27 | Left |
| SW2 / DOWN | Direction down | GP26 | Down |
| SW3 / RIGHT | Direction right | GP15 | Right |
| SW4 / UP | Direction up | GP14 | Up |
| SW5 / OPT_UP_L | left thumb/up duplicate | GP29 | See duplicate-UP note |
| SW6 / AUX_LEFT | aux left | GP28 | S1 / Select / Back |
| SW7 / SQUARE | action | GP7 | B3 / Square / X |
| SW8 / TRIANGLE | action | GP6 | B4 / Triangle / Y |
| SW9 / R1 | shoulder | GP5 | R1 |
| SW10 / L1 | shoulder | GP4 | L1 |
| SW11 / CROSS | action | GP11 | B1 / Cross / A |
| SW12 / CIRCLE | action | GP10 | B2 / Circle / B |
| SW13 / R2 | shoulder | GP9 | R2 |
| SW14 / L2 | shoulder | GP8 | L2 |
| SW15 / OPT_UP_R | right thumb/up duplicate | GP3 | See duplicate-UP note |
| SW16 / OPT_2 | option 2 | GP2 | S2 / Start / Options |
| OLED_SCL | OLED clock | GP12 | I2C SCL |
| OLED_SDA | OLED data | GP13 | I2C SDA |
| RESERVED_1 | future | GP0 | unused |
| RESERVED_2 | future | GP1 | unused |

## Duplicate-UP Decision

The PCB currently has three UP-related physical controls:

- `SW4 / UP`
- `SW5 / OPT_UP_L`
- `SW15 / OPT_UP_R`

There are two viable firmware policies:

### Policy A: Treat SW5 and SW15 as real duplicate UP buttons

Best if the two lower thumb buttons should both act as jump/up.

Implementation options:

- If GP2040-CE Web Configurator allows assigning multiple GPIOs to the same logical input in the current release, map `GP14`, `GP29`, and `GP3` all to `Up`.
- If the configurator only allows one GPIO per logical input, implement this in a custom GP2040-CE board/input layer by OR-ing `GP14`, `GP29`, and `GP3` into the logical `Up` state.
- Hardware alternative for a future PCB revision: tie SW5/SW15 directly to the `UP` net instead of giving them separate GPIOs.

### Policy B: Treat SW5 and SW15 as extra buttons

Best if duplicate UP causes ruleset or usability concerns.

Suggested mapping:

- `SW5 / GP29` -> `L3` or `A1`
- `SW15 / GP3` -> `R3` or `A2`
- `SW16 / GP2` -> `S2`
- `SW6 / GP28` -> `S1`

For the current physical layout, Policy A is the intended default unless you decide otherwise.

## 12-Pin FPC Signal Plan

The FPC is only a transport between boards; firmware only sees the final RP2040 GPIOs.

| FPC pin | Net |
|---:|---|
| 1 | POWER_GND |
| 2 | 3V3 |
| 3 | OLED_SCL |
| 4 | OLED_SDA |
| 5 | UP |
| 6 | RIGHT |
| 7 | DOWN |
| 8 | LEFT |
| 9 | AUX_LEFT |
| 10 | OPT_UP_L |
| 11 | POWER_GND |
| 12 | POWER_GND |

## Bring-Up Procedure

1. Before first custom firmware testing, be ready to recover with `flash_nuke.uf2` and BOOTSEL.
2. Flash a compatible GP2040-CE UF2 to the RP2040-Zero module.
3. Enter Web Configurator.
4. Configure GPIO pin mapping using the table above.
5. Configure OLED peripheral mapping:
   - SDA = GP13
   - SCL = GP12
   - VCC = 3V3 at hardware level
6. Configure display type/layout for the actual OLED module.
7. Save, reboot, and test in a gamepad tester.
8. Verify each physical switch:
   - Direction cluster: SW1-SW4
   - Thumb/up duplicate policy: SW5 and SW15
   - Aux/start/select: SW6 and SW16
   - Action buttons: SW7-SW14
9. Record the verified config export under `firmware/configs/`.

## Final Custom Build Deliverables

When the physical PCB is confirmed, create these project-owned firmware files:

- `firmware/source/gp2040ce-board-hitbox-split/BoardConfig.h`
- `firmware/source/gp2040ce-board-hitbox-split/README.md`
- `firmware/configs/hitbox-split-gpio-map.md`
- `firmware/configs/hitbox-split-webconfig-export.json`
- `firmware/build/GP2040-CE_*_HitboxSplit.uf2`

The final UF2 should boot with correct pins after a clean flash, without relying on manual Web Configurator remapping.

## Open Checks Before Final Firmware

- Confirm GP29 is actually exposed and usable on the exact RP2040-Zero module used in the PCB.
- Confirm whether GP2040-CE Web Configurator in the selected version supports multiple GPIOs for one logical input.
- Confirm OLED controller and resolution: SSD1306/SH1106/SH1107 and 128x32/128x64.
- Decide final policy for `SW5` and `SW15`: duplicate UP or extra buttons.
- Decide whether `SW6` should be `S1`, `L3`, or another auxiliary input.
- Decide whether `SW16` should be `S2`, `A1`, or another auxiliary input.
