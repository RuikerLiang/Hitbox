# Hitbox Split Layout Plan

## Fabrication Warning

v1 is deprecated for PCB fabrication. The MX-compatible switch footprint used
in this revision has a suspected mirror/orientation problem, so v1 should not
be used for PCB ordering, production, or new layout derivatives. Use v2 as the
active redesign baseline.

## Background Paper Layer

Current background paper files are in `case/background/`.

- Source plan: `case/background/background-paper-plan.md`
- Source geometry: `case/background/background-paper-source.json`
- 1:1 SVG template: `case/background/background-paper-template.svg`
- A4 1:1 print check: `case/background/background-paper-a4-1to1.svg`
- DXF cut file: `case/background/background-paper-cut.dxf`
- Generator: `case/background/generate_background_paper.py`

Background paper coordinate basis:

- Current acrylic draft reference: `222 x 120 mm`.
- Split PCB boards: left `100 x 100 mm`, right `100 x 100 mm`, with a `1 mm` seam gap.
- PCB placement in case coordinates: left PCB `x=10, y=10`; right PCB `x=111, y=10`.
- PCB assembly envelope: `x=10, y=10, w=201, h=100`.
- Background paper outer contour: `x=8.5, y=8.5, w=205, h=103`, corner radius `4`.
- Paper margin around PCB assembly: left `1.5 mm`, right `2.5 mm`, top `1.5 mm`, bottom `1.5 mm`.
- Actual paper cutouts include the MX switch body clearances, OLED body clearance, CN1 5Pin connector body clearance, and the center case screw hole at `(111, 60)`.
- Back-side FPC connectors and RP2040-Zero are reference-only in the background template; they are not cut from the paper unless the stack design changes.
- Printed labels are included on the background artwork SVG and as `PRINT_LABEL`/`REFERENCE_LABEL` layers in the DXF. These text layers are not cut geometry.

Current printed button label map:

| Ref | Net / role | Printed label |
|---|---|---|
| `SW1` | `LEFT` | `D-LEFT` |
| `SW2` | `DOWN` | `D-DOWN` |
| `SW3` | `RIGHT` | `D-RIGHT` |
| `SW4` | `UP` | `D-UP` |
| `SW5` | `OPT_UP_L` | `UP2-L` |
| `SW6` | `AUX_LEFT` | `LS` |
| `SW7` | `SQUARE` | `X` |
| `SW8` | `TRIANGLE` | `Y` |
| `SW9` | `R1` | `RB` |
| `SW10` | `L1` | `LB` |
| `SW11` | `CROSS` | `A` |
| `SW12` | `CIRCLE` | `B` |
| `SW13` | `R2` | `RT` |
| `SW14` | `L2` | `LT` |
| `SW15` | `OPT_UP_R` | `UP2-R` |
| `SW16` | `OPT_2` | `RS` |

`SW6=LS` and `SW16=RS` are provisional auxiliary labels. `SW5/SW15` remain `UP2-L/UP2-R` because their current schematic roles are duplicate/up-option buttons, not stick-click buttons.

Before revising the acrylic stack around the PCB area, regenerate/check these background files so the paper layer remains aligned with the current `layout/source/flatbox-split-layout-v8.json` coordinates.
本文件是当前分体 Hitbox 平面布局的基准文档。后续每次修改布局、PCB 元件位置、亚克力/CAD 外壳位置之前，都必须先参考本文件，再更新本文件中的版本、坐标和检查结果。

当前基准版本：`flatbox-split-layout-v8`

## Reference Image

![Flatbox split planar layout v8](layout/previews/flatbox-split-layout-v8-reference.png)

可编辑/可检查源文件：

- `layout/source/flatbox-split-layout-v8.json`
- `layout/source/flatbox-split-layout-v8.svg`
- `layout/source/flatbox-split-layout-v8.md`
- `layout/previews/flatbox-split-layout-v8-reference.png`

## PCB Project Paths

当前有效 PCB 工程位于 `pcb/` 目录，不直接放在项目根目录：

- Left project: `D:\zkr\WorkSpace\hitbox\pcb\current\pcb-hitbox-joy-left-schematic-only.eprj2`
- Right project: `D:\zkr\WorkSpace\hitbox\pcb\current\pcb-hitbox-joy-right-100x100-clean.eprj2`
- Archive directory: `D:\zkr\WorkSpace\hitbox\pcb\archive`

后续修改 schematic 或 PCB 时，默认只修改上述两个有效工程；旧版本和备份文件应放入 `pcb/archive/`。

## Repository Structure And Firmware Build Environment

Current repository structure:

| Path | Purpose |
|---|---|
| `case/` | Acrylic/CNC enclosure source, scripts, previews, reports, and case archives. |
| `pcb/` | Current EasyEDA projects, Gerber exports, and PCB archives. |
| `pcb/current/` | The only active left/right EasyEDA projects. |
| `pcb/archive/` | Old PCB projects, imported EDA references, backups, and empty stubs. |
| `docs/` | Build notes, checklists, images, previews, and reference notes. |
| `firmware/` | Project-owned firmware source/config work only. |
| `firmware/configs/` | GPIO maps, Web Config exports, and firmware planning notes. |
| `firmware/env/` | Project-local shell environment scripts. |
| `firmware/source/` | Future custom GP2040-CE board config/source wrapper. |
| `external/` | Third-party projects, reference packages, SDKs, footprint libraries, and downloaded artifacts. |
| `external/flatbox/` | Upstream Flatbox submodule/reference. |
| `external/hxxh/` | HXXH acrylic/CNC and Gerber reference package. |
| `external/keyswitches.pretty/` | Imported KiCad MX/Kailh switch socket footprint source. |
| `external/gp2040-ce/` | GP2040-CE release artifacts now; future source checkout may also live here. |
| `external/pico-sdk/` | Raspberry Pi Pico SDK checkout; ignored by git and reproducible. |
| `layout/` | Planar layout source files and printable previews. |
| `archive/` | Temporary or superseded root-level outputs. |
| `scripts/` | Repeatable project scripts. |
| `tools/` | Local helper tools. |

Firmware source/config files currently added for the custom board:

- `firmware/source/gp2040ce-board-hitbox-split/BoardConfig.h`
- `firmware/configs/hitbox-split-gp2040ce-plan.md`
- `firmware/env/archlinux-gp2040ce.sh`
- `firmware/env/gp2040ce-python-constraints.txt`
- `firmware/scripts/build-gp2040ce-hitboxsplit.sh`

Project-local firmware environment verified on 2026-06-22:

| Item | Project-local path | Version / note |
|---|---|---|
| GP2040-CE source | `external/gp2040-ce/GP2040-CE` | `v0.7.12` |
| Pico SDK | `external/pico-sdk` | tag `2.1.1`; submodules initialized |
| Node/npm | `external/node-v20.20.2-linux-x64` | Node `v20.20.2`, npm `10.8.2` |
| Python | `external/python/cpython-3.12.13-linux-x86_64-gnu` | installed by `uv`; avoids Arch Python 3.14 wheel/build issues |
| ARM toolchain | `external/arm-gnu-toolchain-15.2.rel1-x86_64-arm-none-eabi` | Arm GNU Toolchain `15.2.Rel1` |
| Build output | `firmware/build/gp2040ce-hitboxsplit-sdk211-gcc16` | ignored by git |

The environment is shell-local only. Do not write `PICO_SDK_PATH`,
`GP2040CE_ROOT`, or toolchain paths into `~/.bashrc`, `~/.zshrc`, or other
global shell configuration.

Primary build command from Windows:

```powershell
wsl.exe -d archlinux --cd /mnt/d/zkr/WorkSpace/hitbox -- bash firmware/scripts/build-gp2040ce-hitboxsplit.sh /mnt/d/zkr/WorkSpace/hitbox/firmware/build/gp2040ce-hitboxsplit-sdk211-gcc16
```

Latest verified firmware artifacts:

| File | Size |
|---|---:|
| `firmware/build/gp2040ce-hitboxsplit-sdk211-gcc16/GP2040-CE_0.7.12_HitboxSplit.uf2` | `2401792` bytes |
| `firmware/build/gp2040ce-hitboxsplit-sdk211-gcc16/GP2040-CE_0.7.12_HitboxSplit.bin` | `1200880` bytes |
| `firmware/build/gp2040ce-hitboxsplit-sdk211-gcc16/GP2040-CE_0.7.12_HitboxSplit.elf` | `21413288` bytes |

Build notes:

- The build script applies a small Pico SDK 2.1.1 compatibility fix for Arch
  GCC 16 by ensuring `tools/pioasm/pio_types.h` and `output_format.h` include
  `<cstdint>`.
- `firmware/env/gp2040ce-python-constraints.txt` pins `setuptools<81` because
  GP2040-CE/nanopb still imports deprecated `pkg_resources`.
- `BoardConfig.h` uses `#undef` before overriding `I2C0_*` macros so OLED I2C
  settings do not spam duplicate-definition warnings.
- npm audit warnings are from upstream Web Config front-end dependencies. They
  are not a firmware build blocker.

Web Config / WebView role:

- In this project, "webview" effectively means GP2040-CE Web Configurator
  assets, not a Windows WebView runtime.
- GP2040-CE builds the web UI from `www/`, compresses it with
  `www/makefsdata.js`, and embeds it into firmware as `lib/httpd/fsdata.c`.
- When the controller enters Web Config mode, the firmware exposes a small web
  server over USB/RNDIS so a browser can configure pins, input mode, SOCD,
  OLED/display options, add-ons, LEDs, profiles, and backups without reflashing.
- It is important during bring-up because the PCB pin plan and OLED behavior
  may still need validation. After the layout and firmware config are frozen,
  it is less critical, but keeping it enabled is still useful for field
  adjustment.
- For GP2040-CE `v0.7.12`, a release build should keep WebBuild enabled so
  `fsdata.c` is generated. Skipping WebBuild before `fsdata.c` exists causes
  build failure.

## Reference PCB Projects

These two projects are the current hardware references. Use them for comparison only; keep the active editable work in the two `pcb/current/` projects listed above.

| Reference | Local path | Editable source | Controller / chip | Notes |
|---|---|---|---|---|
| Flatbox rev5 | `external/flatbox/hardware-rev5/` | KiCad source archive exists in `extras/Flatbox-rev5-kicad.zip`; production Gerber is in `pcb/Flatbox-rev5-gerber.zip` | Waveshare `RP2040-Zero` module, based on RP2040 | Rev5 README says the RP2040-Zero board is soldered onto the main PCB. Use `GP2040-CE FlatboxRev5` firmware, not the generic Waveshare Zero mapping. |
| HXXH Hitbox V1 Gerber-only reference | `external/hxxh/制板文件/Gerber_PCB_Hitbox_v1/` and `external/hxxh/制板文件/Gerber_PCB_Hitbox_v1.zip` | Gerber only; no editable EDA project found in this package | Raspberry Pi Pico-style controller board, based on RP2040 | Evidence: `external/hxxh/清单.xlsx` lists a separate controller board item, and bundled firmware is `external/hxxh/烧录固件/GP2040-CE_0.7.4_Pico.uf2`. Treat this as a Pico/RP2040 reference, not an RP2040-Zero footprint reference. |

## EasyEDA API Access Rule

- 访问、检查和修改当前 EasyEDA 工程时，默认只通过 EasyEDA API Bridge。
- 不直接解析或写入 `.eprj2`/SQLite 工程文件，除非 API 无法连接、用户明确同意，并且先备份工程文件。
- 当前 API Bridge 窗口对应关系：
  - `pcb-hitbox-joy-left-schematic-only`: schematic page active.
  - `pcb-hitbox-joy-right-100x100-clean`: schematic page active.
- 当前阶段只修改/规划 schematic 的位号、网络名、接口 pin map；不在 EasyEDA PCB 中自动布线。
- PCB 走线只在本文件和 `layout/source/*routing-plan.svg` 中做视觉模拟，真实 PCB 走线后续由用户手动完成。

## Coordinate System

- 单位：`mm`
- 左板尺寸：`100 x 100 mm`
- 右板尺寸：`100 x 100 mm`
- 拼合总尺寸：`200 x 100 mm`
- 每块板的局部原点：各自左上角
- X 轴：向右为正
- Y 轴：向下为正
- 拼合坐标：
  - 左板：全局 `x = 0..100`
  - 右板：全局 `x = 100..200`
  - 中缝：全局 `x = 100`

## Layout Rules

- 本布局是平面摆位基准，不是已布线 PCB。
- 后续修改必须保留 `100 x 100 mm` 左右独立板约束，除非明确决定放弃免费尺寸目标。
- 圆形键帽外径当前按 `22.5 mm` 计算。
- 按键中心距必须优先避免圆形键帽重叠，推荐保留至少 `0.5 mm` 键帽间隙。
- 绿色框表示 MX 轴体/封装主体参考尺寸。
- 紫色虚线框表示焊盘/孔位包络参考尺寸。
- 红色虚线框表示背面元件。
- 正式放置 PCB 元件时，以坐标表为第一参考，以 SVG/PNG 作为视觉校验。

## Schematic Numbering And Net Plan

### Switch Ref Plan

所有 MX 按键 schematic 器件应使用：

- Component: `SW_Kailh_MX_optional_2pin`
- Symbol: `SW_PB_ESW_1`
- Footprint: `Kailh_socket_MX_optional`
- Pin rule: pin `1` = signal net, pin `2` = `POWER_GND`

Left board target refs:

| Ref | Net | Role |
|---|---|---|
| SW1 | LEFT | left direction |
| SW2 | DOWN | down direction |
| SW3 | RIGHT | right direction |
| SW4 | UP | up direction |
| SW5 | OPT_UP_L | left-board bottom option/up duplicate |
| SW6 | AUX_LEFT | left-board auxiliary |

Right board target refs:

| Ref | Net | Role |
|---|---|---|
| SW7 | SQUARE | action key |
| SW8 | TRIANGLE | action key |
| SW9 | R1 | shoulder key |
| SW10 | L1 | shoulder key |
| SW11 | CROSS | action key |
| SW12 | CIRCLE | action key |
| SW13 | R2 | shoulder key |
| SW14 | L2 | shoulder key |
| SW15 | OPT_UP_R | right-board bottom option/up duplicate |
| SW16 | OPT_2 | extra option key |

Current API check note:

- Left schematic already has `SW1..SW6`, `CN1`, `J1`, and `OLED1` as real schematic parts.
- Right schematic currently has valid MX switch devices, but the right-board designators still need cleanup to match `SW7..SW16`.
- Do not judge schematic correctness from PCB placement yet; PCB placement is intentionally manual for a later step.

### CN1 Joystick 5Pin Plan

CN1 remains on the left board.

| CN1 Pin | Net |
|---:|---|
| 1 | POWER_GND |
| 2 | LEFT |
| 3 | RIGHT |
| 4 | DOWN |
| 5 | UP |

CN1 direction nets are shared with `SW1..SW4`; this allows either the joystick or the MX direction keys to drive the same inputs.

### 12Pin FPC Cross-Board Pin Plan

J1 on the left board and FPC1 on the right board must use the same 1:1 top-to-bottom pin order. This pin order is chosen so top-area OLED lines stay near the top, direction lines sit in the middle, and lower auxiliary signals stay lower, reducing crossings and likely vias.

| FPC Pin | Net | Routing reason |
|---:|---|---|
| 1 | POWER_GND | top return near OLED and connector shield area |
| 2 | 3V3 | OLED power, top-side route |
| 3 | OLED_SCL | OLED I2C, top-side route |
| 4 | OLED_SDA | OLED I2C, top-side route |
| 5 | UP | nearest upper direction signal |
| 6 | RIGHT | right-side direction signal, closest to seam |
| 7 | DOWN | middle direction signal |
| 8 | LEFT | lower/middle direction signal |
| 9 | AUX_LEFT | left auxiliary switch signal |
| 10 | OPT_UP_L | lower left option signal |
| 11 | POWER_GND | switch common return |
| 12 | POWER_GND | spare/return; may become reserved if another signal is needed |

If the FPC schematic symbol exposes extra shell/mechanical pins beyond the 12 electrical pins, mark them intentionally as `NC_SHIELD`/no-connect or tie them to `POWER_GND` consistently. Do not leave accidental unconnected electrical pins. API check on 2026-06-20 found left `J1` pins `13/14` are already `NC`, while right `FPC1` pins `13/14` are not `NC`; fix the right schematic later by making pins `13/14` match the left side.

### OLED Plan

OLED1 is on the left board and routes through FPC to U1 on the right board.

| OLED Pin | Net |
|---|---|
| GND | POWER_GND |
| VCC | 3V3 |
| SCL | OLED_SCL |
| SDA | OLED_SDA |

OLED power must stay `3V3`; do not connect OLED VCC to 5V.

### U1 RP2040-Zero Schematic Pin Plan

U1 stays on the right board. Schematic planning target:

- Connect all left-board signals from FPC1 to U1 GPIO/power pins.
- Connect all right-board switch signals directly to U1 GPIO pins.
- Keep all switch common pins on `POWER_GND`.
- Do not use `5V` for OLED power.

API check on 2026-06-20 shows the current U1 symbol pin names:

| U1 Pin | Symbol pin name | Planned net | Reason |
|---:|---|---|---|
| 21 | 3V3 | 3V3 | OLED VCC and FPC pin 2 power |
| 22 | GND | POWER_GND | common return |
| 20 | GP29 | OPT_UP_L | reversed FPC/OLED GPIO bundle |
| 19 | GP28 | AUX_LEFT | reversed FPC/OLED GPIO bundle |
| 14 | GP13 | OLED_SDA | reversed FPC/OLED GPIO bundle |
| 13 | GP12 | OLED_SCL | reversed FPC/OLED GPIO bundle |
| 23 | 5V | NC/reserved | do not connect OLED VCC to 5V |

The earlier shorthand `19=3V3, 20=SCL, 21=SDA` is not compatible with the current U1 symbol pin names. Use the table above unless the RP2040-Zero device/symbol is replaced.

Proposed signal GPIO assignment for schematic numbering and later manual PCB routing:

| Net | Source | U1 Pin | U1 GPIO | Routing reason |
|---|---|---:|---|---|
| OLED_SCL | FPC1 pin 3 / OLED SCL | 13 | GP12 | FPC/OLED GPIO order reversed on U1 side |
| OLED_SDA | FPC1 pin 4 / OLED SDA | 14 | GP13 | FPC/OLED GPIO order reversed on U1 side |
| UP | FPC1 pin 5 / SW4 / CN1 pin 5 | 15 | GP14 | FPC/OLED GPIO order reversed on U1 side |
| RIGHT | FPC1 pin 6 / SW3 / CN1 pin 3 | 16 | GP15 | FPC/OLED GPIO order reversed on U1 side |
| DOWN | FPC1 pin 7 / SW2 / CN1 pin 4 | 17 | GP26 | FPC/OLED GPIO order reversed on U1 side |
| LEFT | FPC1 pin 8 / SW1 / CN1 pin 2 | 18 | GP27 | FPC/OLED GPIO order reversed on U1 side |
| AUX_LEFT | FPC1 pin 9 / SW6 | 19 | GP28 | FPC/OLED GPIO order reversed on U1 side |
| OPT_UP_L | FPC1 pin 10 / SW5 | 20 | GP29 | FPC/OLED GPIO order reversed on U1 side |
| SQUARE | SW7 | 8 | GP7 | right upper row, swapped to lower-row U1 lane |
| TRIANGLE | SW8 | 7 | GP6 | right upper row, swapped to lower-row U1 lane |
| R1 | SW9 | 6 | GP5 | right upper row, swapped to lower-row U1 lane |
| L1 | SW10 | 5 | GP4 | right upper row, swapped to lower-row U1 lane |
| CROSS | SW11 | 12 | GP11 | right lower row, swapped to upper-row U1 lane |
| CIRCLE | SW12 | 11 | GP10 | right lower row, swapped to upper-row U1 lane |
| R2 | SW13 | 10 | GP9 | right lower row, swapped to upper-row U1 lane |
| L2 | SW14 | 9 | GP8 | right lower row, swapped to upper-row U1 lane |
| OPT_UP_R | SW15 | 4 | GP3 | lower option route to U1 |
| OPT_2 | SW16 | 3 | GP2 | lower option route to U1 |
| RESERVED_1 | spare | 1 | GP0 | leave for future |
| RESERVED_2 | spare | 2 | GP1 | leave for future |

This GPIO plan is chosen for routing order first. Firmware mapping must be updated to match these GPIO choices.

2026-06-20 API update: right-board schematic only was changed so U1-side nets for `SW7..SW10` and `SW11..SW14` are swapped. Switch-side net names stay unchanged; PCB placement and routing were not modified.

2026-06-20 API update: right-board schematic only was changed so the FPC/OLED GPIO bundle on U1 pins `13..20` is reversed: `13 OLED_SCL`, `14 OLED_SDA`, `15 UP`, `16 RIGHT`, `17 DOWN`, `18 LEFT`, `19 AUX_LEFT`, `20 OPT_UP_L`. FPC connector pin order, power nets, PCB placement, and routing were not modified.

## Routing Planning Only

Routing is not to be executed in EasyEDA PCB during this phase. Use this as a visual/manual-routing guide.

Routing simulation image:

- `layout/source/flatbox-split-layout-v8-routing-plan.svg`
- `layout/previews/flatbox-split-layout-v8-routing-plan.png`

Hard routing rules:

1. Two traces on the same copper layer must not cross.
2. If two routes must cross in the 2D sketch, one route must be moved to the other copper layer and the planned layer change must be marked with a via pair.
3. Do not route signal traces through the FPC pad field, OLED pin row, MX socket pad holes, or CN1 pin row.
4. Keep every signal's schematic pin number consistent with the tables above before manual PCB routing.
5. Treat `POWER_GND` as a pour/fill net later, but schematic must still connect every switch pin `2` and all connector ground pins to `POWER_GND`.

Layer colors in the routing simulation:

| Color | Meaning | Same-layer crossing allowed? |
|---|---|---|
| Blue | top-layer signal corridor | No |
| Purple | bottom-layer signal corridor | No |
| Green | power/OLED corridor | No |
| Orange | local right-board key fanout | No |
| White circle | planned via/layer change | only at the marked via |

Left-board routing plan:

| Route group | Pins/Nets | Suggested layer | Manual routing note |
|---|---|---|---|
| OLED to J1 | OLED `GND/VCC/SCL/SDA` to J1 pins `1..4` | top | run as four parallel top-edge lanes, no switch trace crosses this bundle on top |
| upper direction | `UP` to J1 pin `5`; `RIGHT` to J1 pin `6` | top | approach J1 from the right/top side in two separated lanes |
| lower left signals | `DOWN/LEFT/AUX_LEFT/OPT_UP_L` to J1 pins `7..10` | bottom | use ordered lower/right fanout lanes; if they visually cross top lanes, place vias at the marked transition points |
| grounds | J1 pins `1/11/12`, CN1 pin `1`, every MX pin `2` | pour + short stubs | do not rely on visual airwires; all grounds must share the same `POWER_GND` net |

Current left-board copper pour implementation:

| Pour name | Net | Layer | Fill | Preserve silos | Polygon | Notes |
|---|---|---:|---|---|---|---|
| LEFT_TOP_POWER_GND | POWER_GND | 1 top | solid | false | rounded inset polygon, offset `0.8 mm`, radius `2.2 mm`, 12 segments/corner | Full-board top auxiliary ground pour follows the same rounded inset as the bottom pour. Top pour is intended for local ground fill around OLED/CN1/J1 and should be tied to bottom ground with vias during final manual routing if needed. |
| LEFT_BOTTOM_POWER_GND | POWER_GND | 2 bottom | solid | false | rounded inset polygon, offset `0.8 mm`, radius `2.2 mm`, 12 segments/corner | Full-board bottom ground pour follows the R3 rounded board outline inward. This replaced the earlier rectangular pour because DRC reported copper-filled-to-board-outline clearance errors at the corners. |

Current right-board copper pour implementation:

| Pour name | Net | Layer | Fill | Preserve silos | Polygon | Notes |
|---|---|---:|---|---|---|---|
| RIGHT_TOP_POWER_GND | POWER_GND | 1 top | solid | false | rounded inset polygon, offset `0.8 mm`, radius `2.2 mm`, 12 segments/corner | Full-board top auxiliary ground pour follows the same rounded inset as the left board. It is intended as local ground fill around FPC1, right-side switches, and U1. |
| RIGHT_BOTTOM_POWER_GND | POWER_GND | 2 bottom | solid | false | rounded inset polygon, offset `0.8 mm`, radius `2.2 mm`, 12 segments/corner | Full-board bottom main ground pour follows the R3 rounded board outline inward. |

Right-board routing plan:

| Route group | Pins/Nets | Suggested layer | Manual routing note |
|---|---|---|---|
| FPC power/OLED | FPC1 pins `1/2` to U1 pins `22/21`; FPC1 pins `3/4` to U1 pins `13/14` | top edge | connector order is unchanged; U1-side OLED GPIOs are reversed into pins `13/14` |
| FPC button bundle | FPC1 pins `5..10` to U1 pins `15..20` | bottom | connector order is unchanged; U1-side left-board GPIOs are reversed into pins `15..20` |
| right upper/lower keys | upper row `SW7..SW10` pin `1` to U1 pins `8..5`; lower row `SW11..SW14` pin `1` to U1 pins `12..9` | top/local | schematic pin swap is already applied; route by this U1-side order and do not cross orange lanes on the same layer |
| lower option keys | SW15/SW16 pin `1` to U1 pins `4/3` | top/local or bottom with vias | keep clear of the FPC bottom bundle; use vias if the lower route must pass under another top route |

Recommended FPC fanout order is fixed by connector pin number, from top/upper lanes to lower lanes: `1 POWER_GND`, `2 3V3`, `3 OLED_SCL`, `4 OLED_SDA`, `5 UP`, `6 RIGHT`, `7 DOWN`, `8 LEFT`, `9 AUX_LEFT`, `10 OPT_UP_L`, `11 POWER_GND`, `12 POWER_GND`.

## Left Board Components

| Ref | Role | Side | X | Y | Notes |
|---|---|---|---:|---:|---|
| SW4 | UP | front | 63.0 | 16.0 | 上方向键 |
| SW6 | AUX_LEFT | front | 17.0 | 43.0 | 左侧辅助键 |
| SW1 | LEFT | front | 40.0 | 39.5 | 左方向 |
| SW2 | DOWN | front | 63.0 | 40.5 | 下方向 |
| SW3 | RIGHT | front | 86.0 | 45.0 | 右方向 |
| SW5 | OPT_UP_L | front | 86.0 | 86.0 | 左板底部 OPT_UP |
| CN1 | joystick_5pin | back | 14.0 | 65.0 | 5Pin joystick connector; PCB rotation `90 deg`; user-corrected direction; back-side placement; body kept inside left board. |
| J1 | left_to_right_12pin | back | 94.0 | 7.7 | 左板 12Pin FPC，靠上中缝；用户调整朝向后 PCB rotation `270 deg`，焊盘包络完整在板框内 |
| OLED1 | 0.91_oled_i2c | front | 10.0 | 14.0 | 左板左上角屏幕；左移避免与 SW4 重叠 |

## Right Board Components

| Ref | Role | Side | X | Y | Notes |
|---|---|---|---:|---:|---|
| FPC1 | right_to_left_12pin | back | 5.0 | 7.0 | 右板 12Pin FPC，靠上中缝；右移后完整封装在板框内 |
| U1 | RP2040-Zero | back | 86.106 | 84.709 | 右板右下，USB 向右出线；为布线向上调整后仍完整在板框内 |
| SW7 | SQUARE | front | 17.0 | 20.7 | 动作键 |
| SW8 | TRIANGLE | front | 40.0 | 17.2 | 动作键 |
| SW9 | R1 | front | 63.0 | 16.0 | 动作键，Y 与左板 SW4 对齐 |
| SW10 | L1 | front | 86.0 | 17.2 | 动作键 |
| SW11 | CROSS | front | 17.0 | 44.7 | 动作键 |
| SW12 | CIRCLE | front | 40.0 | 41.2 | 动作键 |
| SW13 | R2 | front | 63.0 | 40.0 | 动作键 |
| SW14 | L2 | front | 86.0 | 41.2 | 动作键 |
| SW15 | OPT_UP_R | front | 14.0 | 86.0 | 右板底部 OPT_UP，与左板 SW5 的 Y 对齐 |
| SW16 | OPT_2 | front | 35.0 | 65.0 | 位于 SW15、SW11、SW12 之间 |

## Component Size Assumptions

| Item | Physical/body size | Pad/hole envelope | Notes |
|---|---:|---:|---|
| MX switch/key | `22.5 mm` keycap circle; `15.6 x 15.6 mm` body frame | `16.4 x 12.8 mm` | Pad envelope measured from current EasyEDA footprint. |
| CN1 5Pin | `11.5 x 14.9 mm` shown after rotation | about `4.0 x 13.0 mm` | Back-side S5B-XH-A(LF)(SN). Schematic pin map is `1 POWER_GND, 2 LEFT, 3 RIGHT, 4 DOWN, 5 UP`; current physical order is listed below. |
| 12Pin FPC | `5.0 x 8.5 mm` shown vertically | about `3.2 x 8.7 mm` | Back-side placement. |
| OLED1 | `38.0 x 12.0 mm` | `2.0 x 9.2 mm` pin row | Display window `22.384 x 5.584 mm`; I2C pin order currently `GND, VCC, SCL, SDA`. |
| RP2040-Zero | `18.0 x 24.0 mm` placement envelope | same placement envelope | Back side, USB exits right. |

## Geometry Check For v8

- 2026-06-21 EasyEDA API update: both left and right PCB documents use one layer `11` `POLY/Polyline` board outline each, using four straight segments plus four `ARC -90` corner segments. This keeps the current EasyEDA arc-based rounded-corner scheme while flipping the corner arcs outward after `ARC 90` rendered as inward/concave corners.
- Left board: no component is outside the `100 x 100 mm` board outline.
- Right board: no component is outside the `100 x 100 mm` board outline.
- Circular keycap overlap count: `0`.
- Nearest left-board keycap clearance: `SW1-SW2`, about `0.52 mm`.
- `OLED1` moved to `x=10.0, y=14.0 mm`; the screen footprint no longer overlaps the `SW4` area.
- `CN1` is placed on the back side at `x=14.0, y=65.0 mm` with PCB rotation `90 deg`, preserving the user-corrected connector direction and moving the body safely inside the left-board edge. Top-to-bottom physical pin order is `UP / DOWN / RIGHT / LEFT / POWER_GND`.
- 2026-06-20 API recheck for left board outline: board-outline layer has exactly one closed group, `68` line segments, `0` open endpoints, and `100.0 x 100.0 mm` extents. No old rectangular duplicate board outline was detected or deleted.
- Left board bottom copper pour adjusted by DRC on 2026-06-20: `LEFT_BOTTOM_POWER_GND`, net `POWER_GND`, layer `2` bottom, solid fill, preserve silos `false`, rounded inset polygon offset `0.8 mm` from the R3 board outline with inner radius `2.2 mm` and 12 segments per corner. This fixes the previous `Copper Region(Filled) to Track/board-outline` corner clearance errors from the rectangular pour.
- Left board top copper pour added on 2026-06-20: `LEFT_TOP_POWER_GND`, net `POWER_GND`, layer `1` top, solid fill, preserve silos `false`, same rounded inset polygon as the bottom pour.
- Left board J1 pins `11/12` are tied into `POWER_GND` with two short 6mil bottom-layer rightward stubs from the FPC pads to the adjacent ground copper. Leftward stubs were rejected because they violated clearance to the existing `OPT_UP_L` bottom trace.
- Current left-board API DRC after top and bottom pours plus the J1 `11/12` stubs reports `0` errors. `PCB_PrimitivePoured.getAll()` returns `1` after the API operation. In the EasyEDA PCB view, still run `Shift+B` (`rebuild all copper`) before final Gerber export after any later manual routing.
- Nearest right-board keycap clearance: `SW8-SW9`, about `0.53 mm`.
- `FPC1` full footprint left margin after PCB placement: about `0.74 mm`.
- `FPC1` pad left margin after PCB placement: about `2.46 mm`.
- `FPC1` to `SW7` approximate footprint clearance after right shift: about `1.1 mm`.
- `U1` moved to `x=86.106, y=84.709 mm`, back side, rotation `90 deg`. API check reports U1 pad envelope `x=74.800..97.812 mm`, `y=75.611..93.807 mm`, right pad margin about `2.188 mm`, bottom pad margin about `6.193 mm`. The nominal RP2040-Zero body envelope is still close to the right edge, about `1.894 mm`; this is acceptable for right-side USB exit if the enclosure has a side cutout centered near `y=84.7 mm` and no screw post/rib inside the U1 keepout.
- `J1` moved to `x=94.0, y=7.7 mm`, back side, rotation `270 deg` after user-corrected orientation. API check reports J1 pad envelope `x=92.563..96.288 mm`, `y=2.009..13.391 mm`, top pad margin about `2.009 mm`, right pad margin about `3.712 mm`. Pin order remains `1..12` from top to bottom, matching the planned FPC net order.
- Right board top and bottom copper pours added on 2026-06-20: `RIGHT_TOP_POWER_GND` on layer `1` and `RIGHT_BOTTOM_POWER_GND` on layer `2`, both net `POWER_GND`, solid fill, preserve silos `false`, rounded inset polygon offset `0.8 mm` with inner radius `2.2 mm` and 12 segments per corner. API check after creation shows `2` pour boundaries and no copper-region-to-board-outline clearance error.
- Right board FPC1 pins `11/12` are tied into `POWER_GND` with two short 6mil bottom-layer rightward stubs from the FPC pads to the adjacent ground copper, mirroring the left-board J1 ground-stub fix.
- Current right-board API DRC after final manual routing and Gerber export on `2026-06-21 16:22` reports `0` errors. `PCB_PrimitivePour.getAll()` reports `2` pours: top `POWER_GND` and bottom `POWER_GND`. Exported right-board Gerber is `D:\zkr\WorkSpace\hitbox\pcb\gerber\hitbox-right-final-check-20260621-162200.zip`.
- Right-board final Gerber check on `2026-06-21 16:22`: `Gerber_BoardOutlineLayer.GKO` main outline is exactly `100.000 x 100.000 mm` with `R3.0 mm` rounded corners. The intentional internal rectangular through-hole/cutout is inside the board at about `x=76.708..98.279 mm`, `y=77.724..89.916 mm`. Copper, solder mask, paste mask, assembly, and drill coordinates are inside the `100 x 100 mm` board. Bottom silkscreen has one non-electrical overhang at about `x=100.452..101.102 mm`, `y=93.244..94.133 mm`; this is a fabrication-preview warning only and should be moved/clipped before a cosmetically clean final order if required.
- `SW16` clearances:
  - `SW16-SW12`: center distance about `24.3 mm`, keycap clearance about `1.8 mm`.
  - `SW16-SW11`: center distance about `27.1 mm`, keycap clearance about `4.6 mm`.
  - `SW16-SW15`: center distance about `29.7 mm`, keycap clearance about `7.2 mm`.

## Current PCB Edge And Coordinate Snapshot

Source: EasyEDA API verification on `2026-06-20` after both board outlines were changed to rounded corners and CN1 was moved to the back side, then after CN1 direction was manually corrected and its position was moved to `x=14.0, y=65.0 mm`.
Units are `mm`. Layer `1` = front/top, layer `2` = back/bottom, layer `11` = board outline.
`Pad margin` is the minimum distance from any pad/hole envelope of that component to the board edge.
Keycap edge checks assume a `22.5 mm` circular keycap envelope.
Board outline corner radius is `R3.0 mm`. Current EasyEDA API state on 2026-06-21 uses one board-outline `POLY/Polyline` per board on layer `11`, with a closed path made from four straight segments plus four `ARC -90` corner segments. The source corner endpoints are based on `3937.0079 mil x 3937.0079 mil`, equal to `100.0 x 100.0 mm`, with radius `118.1102 mil`, equal to `3.0 mm`. EasyEDA `calculateBBox` reports `4173.2284 mil x 4173.2284 mil` for this outward-arc source; verify the final manufacturing preview before ordering. Earlier 2026-06-20 versions used smooth line-segment approximations: `16` segments per corner, `68` total board-outline line segments per board. Local backups before this change:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-left-schematic-only.eprj2.bak-rounded-20260620-162556`
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-right-100x100-clean.eprj2.bak-rounded-20260620-162556`
Backup before moving CN1 to back side:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-left-schematic-only.eprj2.bak-cn1-back-20260620-163746`
Backup after manual CN1 direction correction and before this CN1 position change:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-left-schematic-only.eprj2.bak-cn1-orientation-before-position-20260620-164228`
Backup before left-board outline recheck and bottom copper pour creation:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-left-schematic-only.eprj2.bak-border-pour-20260620-190420`
Backup before DRC-driven rounded pour adjustment:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-left-schematic-only.eprj2.bak-drc-pour-20260620-191423`
Backup before left-board top copper pour:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-left-schematic-only.eprj2.bak-top-pour-20260620-193134`
Backup before adding final rightward J1 11/12 ground stubs:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-left-schematic-only.eprj2.bak-top-pour-gnd-stubs-20260620-193600`
Backup before right-board top/bottom copper pour creation:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-right-100x100-clean.eprj2.bak-right-pours-20260620-194157`
Backup before adding final rightward FPC1 11/12 ground stubs:
`D:\zkr\WorkSpace\hitbox\pcb\archive\pcb-hitbox-joy-right-100x100-clean.eprj2.bak-right-pour-gnd-stubs-20260620-194603`
Backup before 2026-06-21 API round 100x100 outline normalization:
`D:\zkr\WorkSpace\hitbox\pcb\archive\api-round-100x100-outline-20260621-160353`
Backup before 2026-06-21 outward arc flip:
`D:\zkr\WorkSpace\hitbox\pcb\archive\flip-outline-arc-outward-20260621-161051`

### Board Outlines

| Board | Project | Outline layer | Shape | Radius | Segments | Open endpoints | Min X | Max X | Min Y | Max Y | Width | Height |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Left | `pcb-hitbox-joy-left-schematic-only` | 11 | rounded rectangle POLY path, `ARC -90` | 3.0 | 4 lines + 4 arcs | closed | 0.0 endpoint basis | 100.0 endpoint basis | 0.0 endpoint basis | 100.0 endpoint basis | 100.0 endpoint basis | 100.0 endpoint basis |
| Right | `pcb-hitbox-joy-right-100x100-clean` | 11 | rounded rectangle POLY path, `ARC -90` | 3.0 | 4 lines + 4 arcs | closed | 0.0 endpoint basis | 100.0 endpoint basis | 0.0 endpoint basis | 100.0 endpoint basis | 100.0 endpoint basis | 100.0 endpoint basis |

### Left Board Verified Placement

| Ref | X | Y | Layer | Rotation | Pads inside board | Pad margin |
|---|---:|---:|---:|---:|---|---:|
| CN1 | 14.0 | 65.0 | 2 | 90 | yes | 13.238 |
| J1 | 94.0 | 7.7 | 2 | 270 | yes | 2.009 |
| OLED1 | 10.0 | 14.0 | 1 | 0 | yes | 9.200 |
| SW1 | 40.0 | 39.5 | 1 | 0 | yes | 31.166 |
| SW2 | 63.0 | 40.5 | 1 | 0 | yes | 29.434 |
| SW3 | 86.0 | 45.0 | 1 | 0 | yes | 6.434 |
| SW4 | 63.0 | 16.0 | 1 | 0 | yes | 9.751 |
| SW5 | 86.0 | 86.0 | 1 | 0 | yes | 6.434 |
| SW6 | 17.0 | 43.0 | 1 | 0 | yes | 8.166 |

### Right Board Verified Placement

| Ref | X | Y | Layer | Rotation | Pads inside board | Pad margin |
|---|---:|---:|---:|---:|---|---:|
| FPC1 | 5.0 | 7.0 | 2 | 90 | yes | 1.561 |
| SW7 | 17.0 | 20.7 | 1 | 0 | yes | 8.166 |
| SW8 | 40.0 | 17.2 | 1 | 0 | yes | 10.950 |
| SW9 | 63.0 | 16.0 | 1 | 0 | yes | 9.751 |
| SW10 | 86.0 | 17.2 | 1 | 0 | yes | 6.434 |
| SW11 | 17.0 | 44.7 | 1 | 0 | yes | 8.166 |
| SW12 | 40.0 | 41.2 | 1 | 0 | yes | 31.166 |
| SW13 | 63.0 | 40.0 | 1 | 0 | yes | 29.434 |
| SW14 | 86.0 | 41.2 | 1 | 0 | yes | 6.434 |
| SW15 | 14.0 | 86.0 | 1 | 0 | yes | 5.164 |
| SW16 | 35.0 | 65.0 | 1 | 0 | yes | 26.165 |
| U1 | 86.106 | 84.709 | 2 | 90 | yes | 2.188 |

### Edge And Keycap Summary

| Board | Minimum pad margin | Minimum keycap edge margin | Nearest keycap pair | Nearest keycap clearance | Keycap overlaps |
|---|---|---|---|---:|---|
| Left | `J1`, 2.009 mm | `SW3`, 2.750 mm | `SW1-SW2` | 0.522 mm | none |
| Right | `FPC1`, 1.561 mm | `SW10`, 2.750 mm | `SW8-SW9` | 0.531 mm | none |

### CN1 Current Physical Pin Order

CN1 is on the left board at `x=14.0, y=65.0`, back/bottom layer, rotation `90 deg`.
The current top-to-bottom physical order is:

| Physical order | Pin | Net | X | Y |
|---:|---:|---|---:|---:|
| 1 | 5 | UP | 14.0 | 60.000 |
| 2 | 4 | DOWN | 14.0 | 62.499 |
| 3 | 3 | RIGHT | 14.0 | 65.001 |
| 4 | 2 | LEFT | 14.0 | 67.501 |
| 5 | 1 | POWER_GND | 14.0 | 70.000 |

## Future Modification Procedure

1. 先读 `plan.md`，确认当前基准版本和坐标。
2. 从当前基准版本派生新版本，例如 `flatbox-split-layout-v9.*`。
3. 修改坐标后，必须检查：
   - 是否仍在 `100 x 100 mm` 板框内。
   - 圆形键帽是否重叠。
   - FPC、OLED、CN1、RP2040-Zero 是否和按键/板边冲突。
4. 更新新版本的 `json/svg/md`。
5. 同步更新本 `plan.md` 的当前基准版本、图片、坐标和检查结果。

## Acrylic / FreeCAD Enclosure Development Plan

This section is the working plan for deriving the new acrylic/CNC enclosure from the existing HXXH five-layer acrylic design and then adapting it to the current two-PCB layout.

### Source And Output Paths

- Original HXXH acrylic source: `D:\zkr\WorkSpace\hitbox\external\hxxh\亚克力\V1正式版亚克力.dxf`
- Original HXXH DWG source: `D:\zkr\WorkSpace\hitbox\external\hxxh\亚克力\V1正式版亚克力.dwg`
- Derived enclosure workspace: `D:\zkr\WorkSpace\hitbox\case\`
- Copied DXF source for scripts: `D:\zkr\WorkSpace\hitbox\case\source\hxxh-v1-original.dxf`
- FreeCAD binary: `D:\zkr\FreeCAD\FreeCAD_1.1.1-Windows-x86_64-py311\FreeCAD.exe`
- FreeCAD command binary: `D:\zkr\FreeCAD\FreeCAD_1.1.1-Windows-x86_64-py311\FreeCADCmd.exe`
- Current left PCB: `D:\zkr\WorkSpace\hitbox\pcb\current\pcb-hitbox-joy-left-schematic-only.eprj2`
- Current right PCB: `D:\zkr\WorkSpace\hitbox\pcb\current\pcb-hitbox-joy-right-100x100-clean.eprj2`

### Development Order

1. Preserve the original HXXH files. Do not edit the original DWG/DXF in `external\hxxh\亚克力`.
2. Copy the HXXH DXF into `case\source` with an ASCII filename so Python/FreeCAD scripts can read it reliably.
3. Build a first-pass 3D stack preview of the original HXXH acrylic design before changing geometry.
4. Inspect the original stack order, thickness, layer openings, screw holes, and internal clearance.
5. Add the current two 100 x 100 mm PCBs as reference solids in FreeCAD.
6. Add component clearance envelopes for MX sockets, RP2040-Zero, OLED, FPC connectors, 5Pin connector, USB exit, and keycaps.
7. Only after the original stack and component clearances are understood, derive new acrylic DXF/FreeCAD files for the two-PCB layout.

### Coordinate And Mechanical Rules

- Units: millimeters.
- Current PCB assembly footprint: left PCB `100 x 100 mm`, right PCB `100 x 100 mm`, assembled width `200 mm`.
- PCB thickness assumption: `1.6 mm`.
- Middle seam target: `0.5-1.0 mm` physical assembly gap unless later changed.
- Preserve a five-layer acrylic stack unless a later plan explicitly changes the layer count.
- Use the PCB coordinate table above as the XY placement source for new openings.
- For FreeCAD inspection, every component should be modeled as a bounding box or STEP model with real height.
- A valid enclosure preview must verify both XY fit and Z-height clearance.

### Initial Component Envelopes For Clearance Checks

| Component | Placement side | Envelope / model source | Clearance note |
|---|---|---|---|
| PCB left/right | internal | `100 x 100 x 1.6 mm` box | Include seam gap and screw alignment. |
| MX hot-swap socket / switch footprint | top-side switch area | footprint body plus keycap circle from layout | Top holes must match keycap and switch access. |
| Round keycap | top side | current layout keycap envelope `22.5 mm` diameter | Preserve no-overlap spacing from layout plan. |
| RP2040-Zero | right PCB bottom/back | STEP if available, otherwise measured bounding box | Must clear bottom/spacer stack and leave USB exit. |
| OLED module | left/top reference in current plan unless later moved | approx. `38 x 12 mm` front module envelope | Needs top window and internal clearance. |
| 12Pin FPC connector | board edge / back depending placement | approx. connector body plus latch access | Needs cable insertion and latch access, not only body clearance. |
| CN1 5Pin connector | left PCB back/bottom edge | JST-XH style body and cable bend envelope | Needs left-side cable exit and solder access. |

### Required Preview Outputs

- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack.FCStd`
- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack.step`
- `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-v1-stack-preview.html`
- `D:\zkr\WorkSpace\hitbox\case\reports\hxxh-v1-stack-check.md`

### Acceptance Check For The First HXXH Preview

- Shows the original HXXH layer stack from bottom to top.
- Lists the detected panel outlines and approximate dimensions.
- Separates full-size plates from local spacer/clearance pieces where visible.
- Shows layer thicknesses used in the preview and marks uncertain assumptions.
- Does not claim manufacturing-ready geometry until real DXF contours and cutouts are fully validated.

### Next Step After HXXH Preview

After the first preview is confirmed visually, generate a derived FreeCAD model that includes the two current PCBs and component envelopes. Then update the acrylic layer DXFs from a structured `layout.yaml` or equivalent coordinate export instead of manually moving isolated CAD lines.

### HXXH V1 First-Pass Stack Preview Result

Generated on 2026-06-22 from `case\source\hxxh-v1-original.dxf`.

| Stack order | ID | Thickness | Approx. size | Cutouts detected |
|---:|---|---:|---:|---:|
| 0 | `bottom_plate_3mm` | 3.0 mm | 210.0 x 170.0 mm | 8 circles, 0 rectangles |
| 1 | `inner_plate_1mm` | 1.0 mm | 210.0 x 170.0 mm | 8 circles, 0 rectangles |
| 2 | `local_strip_1_5mm` | 1.5 mm | 210.0 x 59.7 mm | 3 circles, 0 rectangles |
| 3 | `clearance_plate_2mm` | 2.0 mm | 210.0 x 170.0 mm | 8 circles, 13 rectangles |
| 4 | `main_frame_4mm` | 4.0 mm | 210.0 x 170.0 mm | 8 circles, 15 rectangles |
| 5 | `top_plate_3mm` | 3.0 mm | 210.0 x 170.0 mm | 23 circles, 5 rectangles |

Generated files:

- `D:\zkr\WorkSpace\hitbox\case\source\hxxh-v1-stack-data.json`
- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack.FCStd`
- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack.step`
- `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-v1-stack-preview.html`
- `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-v1-stack-preview.svg`
- `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-v1-stack-preview.png`
- `D:\zkr\WorkSpace\hitbox\case\reports\hxxh-v1-stack-check.md`

Important assumption: the 1.5 mm local strip is detected correctly as a separate acrylic part, but its exact XY placement inside the final stack still needs manual confirmation before production DXF derivation.

### HXXH V1 Corrected Video-Based Stack Order

This section supersedes the earlier label-based HXXH stack reconstruction. The correct working order is based on the assembly video interpretation provided by the user.

Bottom to top:

| Layer | Model ID | Source DXF slot | Thickness | Physical role | Notes |
|---:|---|---|---:|---|---|
| 1 | `L1_bottom_screw_plate_1mm` | `top_mid` | 1.0 mm | Bottom plate with screw holes only | This is the lowest plate in the corrected model. |
| 2 | `L2_chip_clearance_base_3mm` | `bottom_right` | 3.0 mm | Bottom-derived plate with controller/chip corner clearance | Includes a line-geometry corner cutout that was missed by the earlier closed-polyline-only extraction. |
| 3 | `L3_switch_controller_frame_4mm` | `bottom_left` | 4.0 mm | Plate for embedding switch bottoms and controller body | Includes key square cutouts plus controller/body line-geometry openings. |
| 4 | `L4_palm_rest_half_plate_1_5mm` | `top_right` | 1.5 mm | Lower-half palm-rest plate sharing height with PCB | The PCB is not modeled yet; later the PCB solid should sit in the same height region. |
| 5 | `L5_square_key_oled_plate_2mm` | `bottom_mid` | 2.0 mm | Top plate with square key openings and OLED/opening features | Includes closed rectangle cutouts and line-geometry openings. |
| 6 | `L6_top_round_key_plate_3mm` | `top_left` | 3.0 mm | Top plate with round key openings | This is the visible upper key opening plate. |

Corrected generated files:

- `D:\zkr\WorkSpace\hitbox\case\source\hxxh-v1-stack-data.json`
- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack.FCStd`
- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack.step`
- `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-v1-stack-preview.html`
- `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-v1-stack-preview.svg`
- `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-v1-stack-preview.png`
- `D:\zkr\WorkSpace\hitbox\case\reports\hxxh-v1-stack-check.md`

Implementation note: line-geometry rectangular openings are now explicitly modeled for controller/chip/OLED/aux clearances, because the original HXXH DXF does not express all of these openings as closed polylines.

### HXXH V1 L3/L5 Correction

The previous corrected video-based stack still had L3 and L5 reversed. Current valid order is now:

| Layer | Model ID | Source DXF slot | Thickness | Z range in FreeCAD | Physical role |
|---:|---|---|---:|---:|---|
| 1 | `L1_bottom_screw_plate_1mm` | `top_mid` | 1.0 mm | 0.0-1.0 mm | Bottom plate with screw holes only. |
| 2 | `L2_chip_clearance_base_3mm` | `bottom_right` | 3.0 mm | 1.0-4.0 mm | Bottom-derived plate with chip/controller corner cutout. |
| 3 | `L3_switch_controller_frame_2mm` | `bottom_mid` | 2.0 mm | 4.0-6.0 mm | Switch/controller embedding plate. |
| 4 | `L4_palm_rest_half_plate_1_5mm` | `top_right` | 1.5 mm | 6.0-7.5 mm | Lower-half palm-rest plate, later aligned with PCB height. |
| 5 | `L5_square_key_oled_plate_4mm` | `bottom_left` | 4.0 mm | 7.5-11.5 mm | Square key and OLED/opening plate. |
| 6 | `L6_top_round_key_plate_3mm` | `top_left` | 3.0 mm | 11.5-14.5 mm | Top round-key opening plate. |

FreeCAD thickness verification: each `L*` object is modeled as a real solid with its own Z height. Open `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack.FCStd` in FreeCAD, select a layer, and inspect `Shape -> BoundBox -> ZLength` or use the Measure tool to confirm thickness.

### HXXH Gerber PCB FreeCAD Model

A bare-PCB 3D model has been generated from the HXXH Gerber package for enclosure clearance testing.

Source Gerber copy:

- `D:\zkr\WorkSpace\hitbox\case\source\hxxh-gerber-pcb\Gerber_BoardOutlineLayer.GKO`
- `D:\zkr\WorkSpace\hitbox\case\source\hxxh-gerber-pcb\Drill_NPTH_Through.DRL`
- `D:\zkr\WorkSpace\hitbox\case\source\hxxh-gerber-pcb\Drill_PTH_Through.DRL`
- `D:\zkr\WorkSpace\hitbox\case\source\hxxh-gerber-pcb\Drill_PTH_Through_Via.DRL`

Generated files:

- Standalone PCB FreeCAD model: `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-gerber-pcb.FCStd`
- Standalone PCB STEP: `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-gerber-pcb.step`
- Acrylic stack with Gerber PCB inserted: `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack-with-gerber-pcb.FCStd`
- Acrylic stack with Gerber PCB STEP: `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-stack-with-gerber-pcb.step`
- Import report: `D:\zkr\WorkSpace\hitbox\case\reports\hxxh-gerber-pcb-check.md`
- 2D placement preview: `D:\zkr\WorkSpace\hitbox\case\preview\hxxh-gerber-pcb-preview.png`

Model facts:

- Gerber PCB board size: `210.0 x 120.0 mm`
- PCB thickness used for clearance: `1.6 mm`
- Board-outline cutouts from GKO: `30`
- Drill holes from Excellon: `90` total, including `20` NPTH and `70` PTH/via
- Drill diameters: `0.305, 1.0, 4.0, 5.151 mm`
- Assembly offset inside HXXH acrylic stack: `x=0.0 mm`, `y=50.0 mm`, `z=6.0 mm`
- Resulting PCB bounding box in acrylic stack: `x=0..210 mm`, `y=50..170 mm`, `z=6.0..7.6 mm`

Limit: this model is generated from Gerber and Excellon only. It contains board body, board-outline slots, and drill holes; it does not contain component 3D models or mounted component heights.

### HXXH Complete FreeCAD Assembly Entry Point

Use this file as the primary HXXH test assembly from now on:

- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-complete.FCStd`
- `D:\zkr\WorkSpace\hitbox\case\freecad\hxxh-v1-complete.step`

This complete model contains:

- `L1_bottom_screw_plate_1mm`
- `L2_chip_clearance_base_3mm`
- `L3_switch_controller_frame_2mm`
- `L4_palm_rest_half_plate_1_5mm`
- `L5_square_key_oled_plate_4mm`
- `L6_top_round_key_plate_3mm`
- `hxxh_gerber_pcb_in_acrylic_stack`

FreeCAD navigation preference has been set to `Gui::GestureNavigationStyle` in `C:\Users\MR\AppData\Roaming\FreeCAD\v1-1\user.cfg`, so left drag should rotate and right drag should pan after FreeCAD starts with this configuration.

### Hitbox Split Current PCB Acrylic FreeCAD Draft

Generated on 2026-06-22 from live EasyEDA API data for the current two-board PCB projects.

Source API export:

- `D:\zkr\WorkSpace\hitbox\case\source\hitbox-split-pcb-api-export.json`

Generated FreeCAD / STEP / report:

- `D:\zkr\WorkSpace\hitbox\case\freecad\hitbox-split-current-pcb-acrylic.FCStd`
- `D:\zkr\WorkSpace\hitbox\case\freecad\hitbox-split-current-pcb-acrylic.step`
- `D:\zkr\WorkSpace\hitbox\case\reports\hitbox-split-current-pcb-acrylic-check.md`

Generator script:

- `D:\zkr\WorkSpace\hitbox\case\scripts\build_hitbox_split_freecad.py`

Model rules used in this draft:

- Left PCB source project: `pcb-hitbox-joy-left-schematic-only`
- Right PCB source project: `pcb-hitbox-joy-right-100x100-clean`
- Both PCB outlines were read from EasyEDA API layer 11 and verified as `100.000 x 100.000 mm`, `R3.000 mm`.
- Acrylic outer outline: `222.0 x 120.0 mm`, `R6.0 mm`.
- PCB placement: left at `x=10.0, y=10.0, z=6.0 mm`; right at `x=111.0, y=10.0, z=6.0 mm`.
- PCB seam gap: `1.0 mm`.
- PCB thickness: `1.6 mm`.
- Acrylic stack height: `22.65 mm`.
- L4 was changed from HXXH's `1.5 mm` to `1.6 mm` so it matches PCB thickness and avoids top-plate interference. In the no-joystick model this is the layer named `L4_pcb_height_side_rails_1_6mm`; it replaces the HXXH half-height palm-rest strip role with rails around the two 100 x 100 mm PCB bodies.
- 2026-06-22 orientation correction: the generated FreeCAD assembly now uses Y-axis mirror orientation only: `x'=x`, `y'=120.0-y`. This keeps the correct vertical direction without swapping the visual left and right halves; source EasyEDA coordinates and PCB placement rules remain unchanged.
- Verification after Y mirror: case bounding box remains `222.0 x 120.0 mm`; Z ranges are now `0.0-22.65 mm`; visual PCB bboxes are left board at `x=10.0-110.0, y=10.0-110.0` and right board at `x=111.0-211.0, y=10.0-110.0`.
- 2026-06-22 switch/socket height correction: each `Kailh_socket_MX_optional` key now has separate front-side MX switch-body and back-side Kailh MX hot-swap socket envelopes in FreeCAD. The back-side socket uses the local Kailh/JLC datasheet dimensions from `D:\zkr\WorkSpace\hitbox\docs\component-models\datasheets\C2803348_CPG151101S11.pdf` and `D:\zkr\WorkSpace\hitbox\docs\component-models\reference-images\kailh_profile_dimensions.png`: body `10.90 x 5.88 mm`, below-PCB thickness `3.05 mm`.
- Because `L1_bottom_screw_plate_1mm` stays closed, below-PCB clearance is measured from `z=1.0` to PCB bottom `z=6.0`, so available back-side clearance is `5.0 mm`. Verification: all `SW1..SW16` socket envelopes occupy `z=2.95-6.00 mm`, so the hot-swap sockets fit without cutting through the bottom plate. `CN1` remains the known non-fitting envelope at `8.5 mm` unless the real connector height/orientation is changed.
- 2026-06-22 Gerber PCB import correction: the no-joystick FreeCAD assembly now models both bare PCB bodies from the exported Gerber board outline plus Excellon drills instead of the earlier EasyEDA API rounded-rectangle fallback. Tiny stitching vias below `0.8 mm` are skipped for FreeCAD performance; mechanically relevant switch/socket/connector/mounting holes are cut. Readback: `left_pcb_from_gerber_100x100` bbox `x=10.0-110.0, y=10.0-110.0, z=6.0-7.6`, `121` faces; `right_pcb_from_gerber_100x100` bbox `x=111.0-211.0, y=10.0-110.0, z=6.0-7.6`, `144` faces. Gerber report: left board `100.000 x 100.000`, `0` board cutouts, `51/661` modeled drill hits; right board `100.000 x 100.000`, `1` board cutout, `70/116` modeled drill hits.

Draft six-layer acrylic order:

| Layer | Thickness | Z range | Role |
|---|---:|---:|---|
| `L1_bottom_screw_plate_1mm` | `1.0 mm` | `0.0-1.0` | Bottom screw plate. |
| `L2_back_component_clearance_3mm` | `3.0 mm` | `1.0-4.0` | Back-side component clearance layer. |
| `L3_switch_controller_frame_2mm` | `2.0 mm` | `4.0-6.0` | Switch/socket/controller embedding clearance. |
| `L4_pcb_height_side_rails_1_6mm` | `1.6 mm` | `6.0-7.6` | Side rails around the two PCB bodies. |
| `L5_square_key_oled_plate_4mm` | `4.0 mm` | `7.6-11.6` | Square switch and OLED pocket plate. |
| `L6_top_round_key_plate_11_05mm` | `11.05 mm` | `11.6-22.65` | Thickened top round keycap opening plate; top surface aligns with the keycap clearance bottom plane. |

Preliminary screw-hole plan:

- M3 clearance holes, `3.2 mm` diameter.
- Source-coordinate centers: `(6,6)`, `(86,6)`, `(136,6)`, `(216,6)`, `(6,60)`, `(216,60)`, `(6,114)`, `(111,114)`, `(216,114)`.
- The former top seam screw `(111,6)` is split into `(86,6)` and `(136,6)` because `(111,6)` falls inside the FPC cable channel source bbox `x=95.5..125.5, y=5.35..29.35`. In the mirrored FreeCAD/DXF view, the new top holes appear at `(86,114)` and `(136,114)`.
- These holes are outside the two `100 x 100 mm` PCB footprints, not through the PCB.

Known first-pass clearance issue:

- `CN1` back-side 5Pin connector was modeled as `8.5 mm` tall below PCB.
- Available space below PCB is currently `5.0 mm` when `L1_bottom_screw_plate_1mm` stays closed.
- Result: `CN1` is marked as not fitting in the lower stack until the real connector height/exit direction is confirmed or a bottom/side clearance opening is enlarged.

Modeling simplifications:

- Large PCB component holes are cut from the PCB body.
- Small stitching vias are not boolean-cut through the PCB solid to keep FreeCAD responsive.
- MX switches, Kailh MX hot-swap sockets, and OLED1 are now parameterized mechanical models instead of single envelope boxes. FPC/JST/keycap objects remain clearance references unless exact STEP models are later added.
- This is a mechanical preview, not production DXF output yet.

### Case Project Split And Joystick Variant

2026-06-22 update:

- Current no-joystick case version is saved at `D:\zkr\WorkSpace\hitbox\case\no-joystick-current`.
- New joystick-bay case version is saved at `D:\zkr\WorkSpace\hitbox\case\joystick-left-bay`.
- Historical loose case folders/files were moved under `D:\zkr\WorkSpace\hitbox\case\archive\pre-project-split-20260622-032707`.
- The former joystick full-width bottom-padding version was saved at `D:\zkr\WorkSpace\hitbox\case\archive\joystick-left-bay-bottom-padding-20260622-152941`.
- `case` root is now intentionally limited to `archive`, `no-joystick-current`, and `joystick-left-bay`.

No-joystick current files:

- `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\freecad\hitbox-split-current-pcb-acrylic.FCStd`
- `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\freecad\hitbox-split-current-pcb-acrylic.step`
- `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\reports\hitbox-split-current-pcb-acrylic-check.md`
- `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\scripts\build_hitbox_split_freecad.py`
- `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\dxf-merged-l23\`
- `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\reports\no-joystick-dxf-merged-l23-export-check.md`
- `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\scripts\export_no_joy_acrylic_dxf.py`

No-joystick DXF export status:

- Latest export on 2026-06-22 from `case/no-joystick-current/source/hitbox-split-pcb-api-export.json`.
- Coordinate orientation matches the current FreeCAD preview after the Y-axis mirror orientation: `x'=x`, `y'=120.0-y`.
- The old separate `dxf\` output was removed; only `dxf-merged-l23\` is kept.
- Output includes five physical-layer DXFs plus `hitbox-split-no-joy-merged-l23-combined-preview.dxf`.
- Outer size is `222.0 x 120.0 mm`, corner radius `6.0 mm`, screw holes `3.2 mm`.
- Entity readback check with `ezdxf` passed after the FPC-channel screw fix: L1, merged L2/L3, L4, and L6 each read back `9` M3 screw holes. The displayed hole centers are `(6,6)`, `(6,60)`, `(6,114)`, `(86,114)`, `(111,6)`, `(136,114)`, `(216,6)`, `(216,60)`, `(216,114)`. The FPC channel source bbox is `x=95.5..125.5, y=5.35..29.35`, and no screw source center falls inside it.
- 2026-06-22 L2/L3 review: `L2_back_component_clearance_3mm.dxf` and `L3_switch_controller_frame_2mm.dxf` were compared entity-by-entity after ignoring text labels. The cut geometry is identical, so they can be manufactured as one `5.0 mm` layer if 5 mm acrylic/CNC stock is acceptable.
- L2/L3 merge thickness is `3.0 + 2.0 = 5.0 mm` because the existing stack keeps PCB bottom at `z=6.0 mm` and sealed bottom L1 top at `z=1.0 mm`. It is not caused by one single 5 mm part. The relevant lower-side parts are the MX switch pins/posts (`3.20 mm` below PCB), `Kailh_socket_MX_optional` hot-swap sockets (`3.05 mm` below PCB), FPC/J1 connectors (`2.20 mm`), and the RP2040-Zero module after embedded placement (`3.741 mm` below PCB).
- 2026-06-22 STEP update: `CN1` is no longer modeled or cut in the no-joystick case because the 5Pin connector is not installed. `U1` is imported from `docs/component-models/step/RP2040_Zero.stp`; current readback object is `U1_RP2040_Zero_official_STEP_flipped_embedded`, bbox `x=184.744..209.468, y=16.282..34.300, z=2.259..7.600`, size `24.724 x 18.017 x 5.341 mm`.
- 2026-06-22 RP2040-Zero flip/embed update: the module is flipped so the side that previously protruded below the main PCB now rises into the right PCB cutout. The model embeds `1.600 mm` into the PCB cutout (`z=6.000..7.600`) and leaves `3.741 mm` below the PCB (`z=2.259..6.000`). With sealed L1, available lower clearance is `5.0 mm`, so U1 now fits the lower stack in the FreeCAD model. This assumes the real right-PCB cutout fully clears the flipped module body and USB/board orientation matches the physical soldering plan.
- 2026-06-22 MX model update: each `SW1..SW16` now has `*_mx_switch_precise_model` and `*_kailh_mx_socket_precise_model` objects in the FreeCAD assembly. Readback counts are `16` MX switch models, `16` Kailh socket models, and `0` old MX/socket envelope objects. Representative bbox readback: `SW1_mx_switch_precise_model` is `15.6 x 15.6 mm`, `z=2.800..22.350`; `SW1_kailh_mx_socket_precise_model` is `16.4 x 12.999 mm`, `z=2.950..6.000`. The switch model includes housing, upper housing, MX cross stem, center post, side locating posts, and electrical pins. The socket model uses Kailh/JLC datasheet dimensions plus `external/keyswitches.pretty/Kailh_socket_MX_optional.kicad_mod` pad positions.
- 2026-06-22 keycap/top-plate fit correction: blue `SW*_keycap_22_5mm_clearance` cylinders are only 22.5 mm top-side keycap clearance references. They sit at `z=22.650..24.650 mm`, leaving `0.300 mm` over the switch model top at `z=22.350 mm`. L6 was thickened from `3.0 mm` to `11.05 mm`, so the top acrylic surface now ends at `z=22.650 mm` and visually meets the keycap clearance bottom plane. If fabricated, split the `11.05 mm` top plate into available stock thicknesses such as `8+3 mm`, `6+5 mm`, or a CNC-machined custom thickness.
- 2026-06-22 OLED model update: `OLED1_front_module_envelope` has been replaced by 4 parametric objects based on `docs/component-models/datasheets/C5248081_HS91L02W2C01.pdf`. Datasheet text gives PCB/module size `38 x 12 x 2.6 mm`, active area `22.384 x 5.584 mm`, and pin order `GND/VCC/SCL/SDA`. Readback: `OLED1_pcb_38x12x2_6_precise_model` bbox `x=15.0..53.0, y=90.0..102.0, z=11.6..12.6`; `OLED1_glass_precise_model` bbox `x=21.0..47.0, y=92.0..100.0, z=12.6..13.3`; `OLED1_active_area_22_384x5_584_precise_model` bbox `x=22.808..45.192, y=93.208..98.792, z=13.31..13.39`; `OLED1_pin_row_precise_model` bbox `x=18.45..20.775, y=90.848..101.152, z=11.45..12.75`. A generic open-source 0.91 OLED STEP was downloaded to `docs/component-models/step/SSD1306_OLED-0.91-128x32.step` for reference, but it read back as about `40.5 mm` long, so the datasheet-sized parametric model is the enclosure fit authority.
- Merged export generated at `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\dxf-merged-l23\`.
- Merged export report: `D:\zkr\WorkSpace\hitbox\case\no-joystick-current\reports\no-joystick-dxf-merged-l23-export-check.md`.
- Merged layer name: `L2_L3_back_component_switch_clearance_5mm.dxf`; it has `1` outer contour, `9` screw holes, and `20` rectangular clearance openings.
- L4 PCB locating pocket rule: two separate `100.30 x 100.30 mm` PCB pockets, one per PCB, plus a `30.0 x 24.0 mm` FPC cable channel at the seam. This gives about `0.30 mm` total XY clearance per PCB. It should reduce visible rattle compared with the former single large PCB bay, but final hand feel still depends on screw clamping/top plate pressure or added PCB mounting holes.
- 2026-06-22 palm-rest reference removal: `palm_rest_zone_reference_not_extra_layer` was removed from the no-joystick FreeCAD assembly because its position was not yet correct. No palm-rest layer or raised palm-rest geometry is currently included in the active no-joystick model. Re-add it later only after the top-side hand-rest outline is redesigned.

Joystick-left-bay files:

- `D:\zkr\WorkSpace\hitbox\case\joystick-left-bay\freecad\hitbox-split-joystick-left-bay.FCStd`
- `D:\zkr\WorkSpace\hitbox\case\joystick-left-bay\freecad\hitbox-split-joystick-left-bay.step`
- `D:\zkr\WorkSpace\hitbox\case\joystick-left-bay\reports\hitbox-split-joystick-left-bay-check.md`
- `D:\zkr\WorkSpace\hitbox\case\joystick-left-bay\scripts\build_hitbox_split_joystick_freecad.py`

Joystick variant mechanical assumptions:

- The supplied photos match the Sanwa JLF/JLX-compatible arcade lever style: ball top, square metal mounting plate, and 5Pin harness interface.
- 5Pin connector clearance is intentionally ignored in this case version because the current no-joystick PCB build can leave the 5Pin connector unused.
- Final FreeCAD view places the joystick bay on the visual left.
- Total visual case size: `342 x 120 mm`.
- Left visual joystick bay width: `120 mm`; right button/PCB area: `222 mm`.
- Joystick visual center: `(60, 60) mm`.
- Top shaft opening: `30 mm` diameter.
- Mounting holes: `85 x 40 mm`, `4.2 mm` diameter.
- Mounting plate reference: `95 x 53 x 1.6 mm`.
- Body clearance envelope: `70 x 60 x 38 mm`.
- Current active joystick structure is the raised-podium version, not the full-width bottom-padding version.
- Shared bottom plane with the right side: `z=0.0 mm`.
- Right-side thin stack remains `14.6 mm` high.
- Raised joystick podium wall: `35.0 mm`, from `z=14.6..49.6 mm`.
- Raised joystick podium top plate: `3.0 mm`, from `z=49.6..52.6 mm`.
- Joystick body envelope bottom: `z=14.6 mm`; the `38.0 mm` body fits entirely above the thin base.
- Shaft reference: `9 x 32.5 mm`.
- Balltop reference: `35 mm` diameter.
- 2026-06-22 verification for the active raised-podium model: `raised_joystick_podium_wall_35mm` bbox is `x=0..120, y=0..120, z=14.6..49.6`; `raised_joystick_podium_top_plate_3mm` bbox is `x=0..120, y=0..120, z=49.6..52.6`; `JLF_JLX_body_clearance_envelope_70x60x38` bbox is `x=25..95, y=30..90, z=14.6..52.6`.
- 2026-06-22 left/right orientation correction: joystick-bay FreeCAD also uses Y-axis mirror orientation only: `x'=x`, `y'=120.0-y`. The source joystick bay is now at `x=0..120`, and the PCB/button area starts at `x=120`; readback bboxes are left PCB `x=130.0-230.0, y=10.0-110.0`, right PCB `x=231.0-331.0, y=10.0-110.0`, seam marker `x=230.325-230.675`, `OLED1_front_module_envelope` `x=135.0-173.0, y=90.0-102.0`, and `CN1_back_component_envelope` `x=138.25-149.75, y=37.55-52.45`.

Reference sources used for the joystick assumptions:

- Focus Attack support page for Sanwa JLF-P1 mounting plate measurements: `https://support.focusattack.com/hc/en-us/articles/360015744451-Sanwa-JLF-P1-Mounting-Plate-Measurements`
- Sanwa Denshi JLF/JLX product family pages should be used before production to confirm the exact purchased lever variant and any plate differences.
- 3D model search target for a more exact future model: `Sanwa JLF-TP-8YT STEP`, `Sanwa JLX-TP-8YT STEP`, or `Sanwa JLF P1 mounting plate STEP`.
