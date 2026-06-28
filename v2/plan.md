# Hitbox v2 Plan

## Scope

v2 starts from PCB-level redesign. Do not change the case first; the case should follow the finalized v2 PCB mechanical geometry.

## Required PCB Changes

1. Add mounting screw holes.
   - Define screw count, diameter, keepout, and relation to the acrylic/CNC stack before routing.
   - Prefer mounting holes that can also help locate the PCB mechanically inside the case.

2. Replace MX normal switch footprint with Kailh low-profile footprint.
   - Confirm exact switch family before replacing footprints.
   - Update schematic devices so schematic-to-PCB import remains valid.
   - Recheck keycap clearance and case layer heights after footprint change.

3. Remove excessive GND stitching vias.
   - Keep functional GND return and a small number of useful stitching vias.
   - Avoid dense via grids that complicate production review and visual layout.

4. Add silkscreen artwork.
   - Keep artwork on silkscreen layers only unless intentionally using copper/mask art.
   - Check minimum silkscreen line width and clearance before Gerber export.

## Starting References

- v1 project record: `v1/plan.md`
- v1 left PCB: `v1/pcb/current/pcb-hitbox-joy-left-schematic-only.eprj2`
- v1 right PCB: `v1/pcb/current/pcb-hitbox-joy-right-100x100-clean.eprj2`
- v1 case model: `v1/case/no-joystick-current/freecad/hitbox-split-current-pcb-acrylic.FCStd`

## Current Status

PCB baseline copied from v1 on 2026-06-23.

Copied into `v2/pcb/`:

- `current/pcb-hitbox-joy-left-schematic-only.eprj2`
- `current/pcb-hitbox-joy-right-100x100-clean.eprj2`
- `gerber/` reference exports from v1

Not copied:

- `v1/pcb/archive/`
- v1 root-level 0-byte PCB stubs

No v2 PCB edits have been made yet. The copied EasyEDA projects are still v1-derived internally and should be renamed or saved as v2 projects before substantial edits.

## Mounting-Hole Layout Draft

Layout copied from v1 into `v2/layout/` on 2026-06-23. Historical `v1/layout/archive/` was not copied.

Current v2 mounting-hole planning files:

- `layout/source/flatbox-split-layout-v17-u1-lowered-for-rh2-clearance.json`
- `layout/source/flatbox-split-layout-v17-u1-lowered-for-rh2-clearance.svg`
- `layout/source/flatbox-split-layout-v17-u1-lowered-for-rh2-clearance.md`

The earlier `v9-mounting-holes` files remain as the original key-fixed mounting-hole draft. The `v10-corner-mounting-holes` files moved keys to force four-corner holes and should not be used as the current baseline. The `v11-fpc-clearance` files added FPC spacing on top of v10, but still inherit those key moves.

Recommended PCB mounting holes: `4` per board, `8` total.

Current fastener assumption: M3 binding post / Chicago screw / 子母螺丝 preview.

- Thread: `M3`
- Female barrel OD assumption: `5.0 mm`
- PCB/acrylic through-hole: `5.2 mm`
- Head diameter estimate: `7.5 mm`
- Head/keepout planning circle: `8.0 mm`

These dimensions are a preview. Before PCB/CNC release, regenerate this layout using the exact purchased screw dimensions.

Current rule: keep all `SW*` switch centers identical to v9. Only non-key components may move to improve screw placement and cable clearance.

Current v17 binding-post mounting holes:

| Board | Hole | X | Y |
|---|---:|---:|---:|
| Left | LH1 | 6.0 | 6.0 |
| Left | LH2 | 94.0 | 6.0 |
| Left | LH3 | 6.0 | 94.0 |
| Left | LH4 | 62.0 | 94.0 |
| Right | RH1 | 6.0 | 6.0 |
| Right | RH2 | 94.0 | 56.0 |
| Right | RH3 | 42.0 | 94.0 |
| Right | RH4 | 94.0 | 94.0 |

Main screw-hole avoid zones:

- Left: `OLED1`, `J1`, `CN1`, and all `SW1..SW6` keycap/footprint envelopes.
- Right: `FPC1`, `U1`/RP2040-Zero USB area, and all `SW7..SW16` keycap/footprint envelopes.

v13 component adjustments:

- Left `OLED1` moved down to `(24, 24)` so `LH1` can return to the true top-left corner.
- Left `J1` 12Pin FPC connector moved to `(70, 65)`, `30 mm` inward from the left-board inner seam edge.
- Right `FPC1` 12Pin FPC connector moved to `(14, 65)`, in the gap between v9 `SW16` and the left edge.
- Right `U1`/RP2040-Zero moved up to `(86, 70)` so `RH4` can return to the true bottom-right corner.
- Right upper screw `RH2` moved to `(94, 55)`, giving a practical right-edge support point without moving the action keys.

v14 lower-hole safety adjustment:

- Left `LH4` moved from `(72, 94)` to `(62, 94)`, increasing nearest-key clearance from `SW5` to about `10.55 mm`.
- Right `RH3` moved from `(6, 72)` to `(42, 94)`, placing it to the right of `SW15` and increasing nearest-key clearance to about `14.37 mm`.
- No switch or component centers changed from v13; only these two mounting holes changed.

v15 M3 binding-post preview:

- Hole centers are unchanged from v14.
- All mounting holes are reinterpreted as M3 binding-post holes.
- The visible preview uses `5.2 mm` through-holes and `8.0 mm` head/keepout circles.

v16 RH2 adjustment:

- Right `RH2` moved from `(94, 55)` to `(94, 56)`.
- No switch, component, or other mounting-hole centers changed from v15.
- This improves the visual and calculated clearance from `SW14` / `L2`, while leaving about `1.0 mm` planning clearance to `U1` below it.

v17 U1 clearance adjustment:

- Right `U1` / RP2040-Zero moved from `(86, 70)` to `(86, 72)`.
- `RH2` remains at `(94, 56)`, so its `SW14` clearance and right-edge support geometry are unchanged from v16.
- This increases `RH2` to `U1` planning clearance from about `1.0 mm` to about `3.0 mm`.
- `RH4` to `U1` planning clearance remains about `9.0 mm`, so the bottom-right support point is still usable.

Current clearance check:

- No keycap pair has less than `0.5 mm` clearance in the planning layout.
- Tightest screw/keycap margin is about `1.57 mm` near right-board `RH2` after moving it down to `(94, 56)`.
- Tightest screw/component margin is about `3.0 mm` near right-board `RH2` and `U1`.
- All hole and head edge margins remain positive under the preview dimensions.
