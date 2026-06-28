# Flatbox Split Planar Layout v13 - Adjusted Components, Near-Corner Holes

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Intent

- Keep all `SW*` switch centers identical to v9.
- Move the OLED/LED module down so the left-board top-left screw can return to the true corner.
- Move RP2040-Zero up so the right-board bottom-right screw can return to the true corner.
- Move FPC connectors to better cable locations without moving keys.
- Move the right-board upper screw to a more practical right-edge location.

## Switch Position Check

All `SW*` switch centers are identical to v9.

## Adjusted Components

| Board | Ref | X mm | Y mm | Change |
|---|---|---:|---:|---|
| left | OLED1 | 24 | 24 | moved down so LH1 can be top-left corner |
| left | J1 | 70 | 65 | moved farther from inner seam edge, 30mm clearance |
| right | FPC1 | 14 | 65 | moved into SW16-to-left-edge gap |
| right | U1 | 86 | 70 | moved up so RH4 can be bottom-right corner |

## Mounting Holes

Hole assumption remains M3 clearance / NPTH planning: `3.2 mm` drill and `7.0 mm` keepout/head clearance circle.

| Board | Hole | X mm | Y mm | Nearest key | Key margin | Nearest component | Component margin |
|---|---|---:|---:|---|---:|---|---:|
| left | LH1 | 6 | 6 | SW6 | 23.85 mm | OLED1 | 8.5 mm |
| left | LH2 | 94 | 6 | SW4 | 17.82 mm | OLED1 | 48.89 mm |
| left | LH3 | 6 | 94 | SW6 | 37.42 mm | CN1 | 18.05 mm |
| left | LH4 | 72 | 94 | SW5 | 1.37 mm | J1 | 21.25 mm |
| right | RH1 | 6 | 6 | SW7 | 3.61 mm | FPC1 | 51.53 mm |
| right | RH2 | 94 | 55 | SW14 | 1.2 mm | U1 | 2.5 mm |
| right | RH3 | 6 | 72 | SW15 | 1.37 mm | FPC1 | 2.65 mm |
| right | RH4 | 94 | 94 | SW14 | 38.65 mm | U1 | 11.5 mm |

Keycap overlap check: no keycap pair has less than `0.5 mm` clearance in this v13 planning layout.

## Files

- `flatbox-split-layout-v13-adjusted-components-near-corners.json`
- `flatbox-split-layout-v13-adjusted-components-near-corners.svg`
- `flatbox-split-layout-v13-adjusted-components-near-corners.md`
