# Flatbox Split Planar Layout v12 - v9 Keys, Near-Corner Holes

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Intent

- Revert the switch/key placement to v9 and keep all switch centers unchanged.
- Keep the 12Pin FPC connectors about `25 mm` inward from the inner seam edge.
- Place screw holes as close to the four corners as possible under those constraints.
- Do not move switches to make screw holes fit.

## Switch Position Check

All `SW*` switch centers are identical to v9.

## FPC Adjustment

| Board | Ref | X mm | Y mm | Seam distance | Reason |
|---|---|---:|---:|---:|---|
| left | J1 | 75 | 65 | 25 mm | Keeps about 25mm from seam. |
| right | FPC1 | 25 | 80 | 25 mm | Y is moved down to avoid v9 SW16 without moving switches. |

## Mounting Holes

Hole assumption remains M3 clearance / NPTH planning: `3.2 mm` drill and `7.0 mm` keepout/head clearance circle.

| Board | Hole | X mm | Y mm | Corner distance | Nearest key | Key margin | Nearest component | Component margin |
|---|---|---:|---:|---:|---|---:|---|---:|
| left | LH1 | 6 | 24.5 | 18.5 mm | SW6 | 6.77 mm | OLED1 | 1 mm |
| left | LH2 | 94 | 6 | 0 mm | SW4 | 17.82 mm | OLED1 | 47.54 mm |
| left | LH3 | 6 | 94 | 0 mm | SW6 | 37.42 mm | CN1 | 18.05 mm |
| left | LH4 | 72 | 94 | 22 mm | SW5 | 1.37 mm | J1 | 21.26 mm |
| right | RH1 | 6 | 6 | 0 mm | SW7 | 3.61 mm | FPC1 | 68.18 mm |
| right | RH2 | 74 | 27.5 | 29.36 mm | SW10 | 1.06 mm | U1 | 49 mm |
| right | RH3 | 6 | 72 | 22 mm | SW15 | 1.37 mm | FPC1 | 13.42 mm |
| right | RH4 | 94 | 75.5 | 18.5 mm | SW14 | 20.47 mm | U1 | 1 mm |

Keycap overlap check: no keycap pair has less than `0.5 mm` clearance in this v12 planning layout.

## Files

- `flatbox-split-layout-v12-v9-keys-near-corner-holes.json`
- `flatbox-split-layout-v12-v9-keys-near-corner-holes.svg`
- `flatbox-split-layout-v12-v9-keys-near-corner-holes.md`
