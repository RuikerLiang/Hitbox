# Flatbox Split Planar Layout v14 - Safer Bottom Holes

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Intent

- Preserve all v13 component positions and all v9 switch centers.
- Move `LH4` away from `SW5` so the left lower support has safer key clearance.
- Move `RH3` to the right side of `SW15` on the lower edge so it has safer key clearance.

## Changes From v13

| Board | Hole | v13 X | v13 Y | v14 X | v14 Y | Reason |
|---|---|---:|---:|---:|---:|---|
| left | LH4 | 72 | 94 | 62 | 94 | Moved left to increase clearance from SW5. |
| right | RH3 | 6 | 72 | 42 | 94 | Moved to the right of SW15 on the lower edge. |

## Position Preservation Check

All `SW*` switch centers are unchanged from v13 and remain identical to v9.

All non-hole components are unchanged from v13.

## Mounting Holes

Hole assumption remains M3 clearance / NPTH planning: `3.2 mm` drill and `7.0 mm` keepout/head clearance circle.

| Board | Hole | X mm | Y mm | Nearest key | Key margin | Nearest component | Component margin |
|---|---|---:|---:|---|---:|---|---:|
| left | LH1 | 6 | 6 | SW6 | 23.85 mm | OLED1 | 8.5 mm |
| left | LH2 | 94 | 6 | SW4 | 17.82 mm | OLED1 | 48.89 mm |
| left | LH3 | 6 | 94 | SW6 | 37.42 mm | CN1 | 18.05 mm |
| left | LH4 | 62 | 94 | SW5 | 10.55 mm | J1 | 21.85 mm |
| right | RH1 | 6 | 6 | SW7 | 3.61 mm | FPC1 | 51.53 mm |
| right | RH2 | 94 | 55 | SW14 | 1.2 mm | U1 | 2.5 mm |
| right | RH3 | 42 | 94 | SW15 | 14.37 mm | U1 | 31.84 mm |
| right | RH4 | 94 | 94 | SW14 | 38.65 mm | U1 | 11.5 mm |

Focused bottom-hole safety improvements:

- `LH4` nearest key is `SW5`, with about `10.55 mm` keepout margin.
- `RH3` nearest key is `SW15`, with about `14.37 mm` keepout margin.

Keycap overlap check: no keycap pair has less than `0.5 mm` clearance in this v14 planning layout.

## Files

- `flatbox-split-layout-v14-safer-bottom-holes.json`
- `flatbox-split-layout-v14-safer-bottom-holes.svg`
- `flatbox-split-layout-v14-safer-bottom-holes.md`
