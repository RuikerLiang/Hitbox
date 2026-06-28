# Flatbox Split Planar Layout v16 - RH2 Lowered

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Intent

- Preserve v15 switch, component, and M3 binding-post assumptions.
- Move only right-board `RH2` down by `1.0 mm`, from `(94, 55)` to `(94, 56)`, because the previous head/keepout circle was visually too close to `SW14` / `L2`.
- Keep `RH2` at the right edge support position while avoiding the `U1` / RP2040-Zero back-side envelope below it.

## Preview Assumptions

| Item | Value | Meaning |
|---|---:|---|
| Thread | M3 | Internal screw thread size. |
| Female barrel outer diameter | 5.0 mm | Must be verified from the purchased screw drawing. |
| PCB/acrylic through-hole | 5.2 mm | 5.0 mm barrel + about 0.2 mm clearance. |
| Head diameter estimate | 7.5 mm | Flat head / low-profile head preview diameter. |
| Keepout/head planning circle | 8.0 mm | Head plus small placement margin. |

If the purchased binding post has a barrel OD larger than `5.0 mm` or a head larger than `7.5 mm`, this layout must be regenerated with that exact size.

## Position Change From v15

| Board | Hole | v15 X | v15 Y | v16 X | v16 Y | Change |
|---|---|---:|---:|---:|---:|---|
| right | RH2 | 94 | 55 | 94 | 56 | Down 1.0 mm |

All other switch, component, and mounting-hole centers are unchanged from v15.

## Binding Post Hole Clearance Check

| Board | Hole | X mm | Y mm | Key margin | Nearest key | Component margin | Nearest component | Drill edge margin | Head edge margin |
|---|---|---:|---:|---:|---|---:|---|---:|---:|
| left | LH1 | 6 | 6 | 23.35 mm | SW6 | 8 mm | OLED1 | 3.4 mm | 2 mm |
| left | LH2 | 94 | 6 | 17.32 mm | SW4 | 48.39 mm | OLED1 | 3.4 mm | 2 mm |
| left | LH3 | 6 | 94 | 36.92 mm | SW6 | 17.55 mm | CN1 | 3.4 mm | 2 mm |
| left | LH4 | 62 | 94 | 10.05 mm | SW5 | 21.35 mm | J1 | 3.4 mm | 2 mm |
| right | RH1 | 6 | 6 | 3.11 mm | SW7 | 51.03 mm | FPC1 | 3.4 mm | 2 mm |
| right | RH2 | 94 | 56 | 1.57 mm | SW14 | 1 mm | U1 | 3.4 mm | 2 mm |
| right | RH3 | 42 | 94 | 13.87 mm | SW15 | 31.34 mm | U1 | 3.4 mm | 2 mm |
| right | RH4 | 94 | 94 | 38.15 mm | SW14 | 11 mm | U1 | 3.4 mm | 2 mm |

Notes:

- `RH2` key clearance near `SW14` improves to about `1.57 mm` under the 8.0 mm keepout assumption.
- `RH2` component clearance to `U1` is now about `1.0 mm`; moving it farther down at the same X would start consuming the RP2040-Zero envelope.
- This preview is suitable for visual/layout checking, but the final PCB and acrylic design should use exact screw dimensions from the item listing or datasheet.

## Files

- `flatbox-split-layout-v16-rh2-lowered.json`
- `flatbox-split-layout-v16-rh2-lowered.svg`
- `flatbox-split-layout-v16-rh2-lowered.md`
