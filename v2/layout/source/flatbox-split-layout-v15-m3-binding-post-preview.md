# Flatbox Split Planar Layout v15 - M3 Binding Post Preview

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Intent

- Preserve all v14 component, switch, and mounting-hole center positions.
- Preview the same layout using M3 binding post / Chicago screw / 子母螺丝 hardware.
- Show the larger barrel through-hole and head/keepout envelope before committing this to PCB and acrylic DXF.

## Preview Assumptions

| Item | Value | Meaning |
|---|---:|---|
| Thread | M3 | Internal screw thread size. |
| Female barrel outer diameter | 5.0 mm | Must be verified from the purchased screw drawing. |
| PCB/acrylic through-hole | 5.2 mm | 5.0 mm barrel + about 0.2 mm clearance. |
| Head diameter estimate | 7.5 mm | Flat head / low-profile head preview diameter. |
| Keepout/head planning circle | 8.0 mm | Head plus small placement margin. |

If the purchased binding post has a barrel OD larger than `5.0 mm` or a head larger than `7.5 mm`, this layout must be regenerated with that exact size.

## Position Preservation Check

All mounting-hole centers are unchanged from v14; only hole/keepout dimensions changed.

## Binding Post Hole Clearance Check

| Board | Hole | X mm | Y mm | Key margin | Nearest key | Component margin | Nearest component | Drill edge margin | Head edge margin |
|---|---|---:|---:|---:|---|---:|---|---:|---:|
| left | LH1 | 6 | 6 | 23.35 mm | SW6 | 8 mm | OLED1 | 3.4 mm | 2 mm |
| left | LH2 | 94 | 6 | 17.32 mm | SW4 | 48.39 mm | OLED1 | 3.4 mm | 2 mm |
| left | LH3 | 6 | 94 | 36.92 mm | SW6 | 17.55 mm | CN1 | 3.4 mm | 2 mm |
| left | LH4 | 62 | 94 | 10.05 mm | SW5 | 21.35 mm | J1 | 3.4 mm | 2 mm |
| right | RH1 | 6 | 6 | 3.11 mm | SW7 | 51.03 mm | FPC1 | 3.4 mm | 2 mm |
| right | RH2 | 94 | 55 | 0.7 mm | SW14 | 2 mm | U1 | 3.4 mm | 2 mm |
| right | RH3 | 42 | 94 | 13.87 mm | SW15 | 31.34 mm | U1 | 3.4 mm | 2 mm |
| right | RH4 | 94 | 94 | 38.15 mm | SW14 | 11 mm | U1 | 3.4 mm | 2 mm |

Notes:

- The tightest key clearance is `RH2` near `SW14`, about `0.7 mm` under the 8.0 mm keepout assumption.
- All edge margins remain positive: the 5.2 mm through-hole has about `3.4 mm` clearance to the nearest board edge at corner holes; the 8.0 mm head/keepout circle has about `2.0 mm` edge clearance.
- This preview is suitable for visual/layout checking, but the final PCB and acrylic design should use exact screw dimensions from the item listing or datasheet.

## Files

- `flatbox-split-layout-v15-m3-binding-post-preview.json`
- `flatbox-split-layout-v15-m3-binding-post-preview.svg`
- `flatbox-split-layout-v15-m3-binding-post-preview.md`
