# Flatbox Split Planar Layout v9 - Mounting Holes

This is a v2 placement drawing and coordinate source. It is not a routed PCB.

## Main Changes From v8

- Copied v8 layout as the baseline.
- Added preliminary PCB mounting-hole positions for v2.
- Hole assumption:
  - Drill: `3.2 mm`, suitable for M3 clearance / NPTH planning.
  - Keepout/head planning circle: `7.0 mm` diameter.
  - Minimum center-to-board-edge target: `6.0 mm`.

## Recommended Hole Count

Use `4` mounting holes per PCB, `8` total.

Reasoning:

- Each PCB is `100 x 100 mm`, and both boards carry hand-load through the switches.
- Four holes per board are much better for anti-rattle and anti-flex than three.
- More than four per board is not worth it now because the layout is dense near OLED, FPC, RP2040-Zero, and the key clusters.

## Proposed Left Board Mounting Holes

| Hole | X | Y | Reason |
|---|---:|---:|---|
| LH1 | 6.0 | 30.0 | Left upper/mid support; avoids OLED1 and SW6 keycap. |
| LH2 | 82.0 | 6.0 | Upper-right support; avoids SW4 and J1/FPC connector. |
| LH3 | 6.0 | 94.0 | Lower-left support; avoids CN1 and SW6. |
| LH4 | 62.0 | 94.0 | Lower-center support; avoids SW5 keycap. |

## Proposed Right Board Mounting Holes

| Hole | X | Y | Reason |
|---|---:|---:|---|
| RH1 | 25.0 | 6.0 | Upper-left support; avoids FPC1, SW7, and SW8. |
| RH2 | 94.0 | 60.0 | Right-edge mid support; avoids SW14 and U1. |
| RH3 | 6.0 | 66.0 | Lower-left support; avoids SW11, SW15, and SW16. |
| RH4 | 64.0 | 94.0 | Lower support away from RP2040-Zero USB/module area. |

## Clearance Check

Clearance values below are approximate keepout-to-keepout margins using:

- keycap radius: `11.25 mm`
- mounting-hole keepout radius: `3.5 mm`

| Board | Hole | Nearest key | Key keepout margin | Nearest component | Component keepout margin |
|---|---|---|---:|---|---:|
| Left | LH1 | SW6 | 2.28 mm | OLED1 | 6.50 mm |
| Left | LH2 | SW4 | 6.72 mm | J1 | 9.40 mm |
| Left | LH3 | SW6 | 37.42 mm | CN1 | 18.05 mm |
| Left | LH4 | SW5 | 10.55 mm | CN1 | 47.52 mm |
| Right | RH1 | SW7 | 1.99 mm | FPC1 | 16.40 mm |
| Right | RH2 | SW14 | 5.68 mm | U1 | 16.50 mm |
| Right | RH3 | SW15 | 6.79 mm | FPC1 | 51.26 mm |
| Right | RH4 | SW16 | 26.26 mm | U1 | 6.50 mm |

## Components To Avoid

Left board:

- `OLED1`: occupies the upper-left area, so do not put a screw in the normal top-left corner.
- `J1`: the 12Pin FPC connector is near the upper-right seam; keep the screw left of it.
- `CN1`: even if 5Pin is not populated, keep its pad/body area clear until the v2 decision is final.
- `SW1..SW6`: keep at least the keycap circle plus screw-head keepout clear.

Right board:

- `FPC1`: blocks the normal top-left corner.
- `U1` / RP2040-Zero and USB: blocks the lower-right corner.
- `SW7..SW14`: top/action cluster leaves little room near the top edge.
- `SW15` and `SW16`: avoid the lower-left/center action area.

## Files

- `flatbox-split-layout-v9-mounting-holes.json`
- `flatbox-split-layout-v9-mounting-holes.svg`
- `flatbox-split-layout-v9-mounting-holes.md`
