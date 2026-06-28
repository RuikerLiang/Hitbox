# Flatbox Split Planar Layout v17 - U1 Lowered for RH2 Clearance

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Intent

- Preserve the v16 M3 binding-post hole positions, especially `RH2` at `(94, 56)`.
- Move only right-board `U1` / RP2040-Zero down by `2.0 mm`, from `(86, 70)` to `(86, 72)`, to increase distance from `RH2`.
- Keep all `SW*`, `FPC1`, `OLED1`, `J1`, `CN1`, and mounting-hole centers unchanged from v16.

## Position Change From v16

| Board | Ref | v16 X | v16 Y | v17 X | v17 Y | Change |
|---|---|---:|---:|---:|---:|---|
| right | U1 / RP2040-Zero | 86 | 70 | 86 | 72 | Down 2.0 mm |

## Binding Post Hole Clearance Check

| Board | Hole | X mm | Y mm | Key margin | Nearest key | Component margin | Nearest component | Drill edge margin | Head edge margin |
|---|---|---:|---:|---:|---|---:|---|---:|---:|
| left | LH1 | 6 | 6 | 23.35 mm | SW6 | 8 mm | OLED1 | 3.4 mm | 2 mm |
| left | LH2 | 94 | 6 | 17.32 mm | SW4 | 48.39 mm | OLED1 | 3.4 mm | 2 mm |
| left | LH3 | 6 | 94 | 36.92 mm | SW6 | 17.55 mm | CN1 | 3.4 mm | 2 mm |
| left | LH4 | 62 | 94 | 10.05 mm | SW5 | 21.35 mm | J1 | 3.4 mm | 2 mm |
| right | RH1 | 6 | 6 | 3.11 mm | SW7 | 51.03 mm | FPC1 | 3.4 mm | 2 mm |
| right | RH2 | 94 | 56 | 1.57 mm | SW14 | 3 mm | U1 | 3.4 mm | 2 mm |
| right | RH3 | 42 | 94 | 13.87 mm | SW15 | 30.54 mm | U1 | 3.4 mm | 2 mm |
| right | RH4 | 94 | 94 | 38.15 mm | SW14 | 9 mm | U1 | 3.4 mm | 2 mm |

Notes:

- `RH2` to `U1` planning clearance increases to about `3.0 mm`.
- `RH2` to `SW14` keycap/keepout margin remains about `1.57 mm`, unchanged from v16.
- `RH4` to `U1` planning clearance remains about `9.0 mm`, so the bottom-right support point is still usable.
- This preview is suitable for visual/layout checking; final PCB and acrylic dimensions should still use the exact purchased screw dimensions and actual RP2040-Zero 3D envelope.

## Files

- `flatbox-split-layout-v17-u1-lowered-for-rh2-clearance.json`
- `flatbox-split-layout-v17-u1-lowered-for-rh2-clearance.svg`
- `flatbox-split-layout-v17-u1-lowered-for-rh2-clearance.md`
