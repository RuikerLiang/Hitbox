# Flatbox Split Planar Layout v10 - Corner Mounting Holes

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Main Changes From v9

- Moved all PCB mounting holes to the four corners of each `100 x 100 mm` board.
- Adjusted nearby components and switches so the four-corner screw pattern is mechanically usable.
- Preserved the 200 x 100 mm split assembly: left board + right board, straight seam at x = 100 mm.
- Kept the current MX-size envelope for planning only; v2 still intends to replace switch footprints with Kailh low-profile footprints later.

## Mounting-Hole Rule

- Hole count: `4` per board, `8` total.
- Drill: `3.2 mm`, suitable for M3 clearance / NPTH planning.
- Keepout/head planning circle: `7.0 mm` diameter.
- Center-to-board-edge distance: `6.0 mm` on both X and Y axes.

## Corner Hole Coordinates

Coordinates are local to each `100 x 100 mm` PCB, with origin at each board top-left corner.

| Board | Hole | X mm | Y mm | Drill mm | Keepout mm |
|---|---|---:|---:|---:|---:|
| left | H1 | 6 | 6 | 3.2 | 7 |
| left | H2 | 94 | 6 | 3.2 | 7 |
| left | H3 | 6 | 94 | 3.2 | 7 |
| left | H4 | 94 | 94 | 3.2 | 7 |
| right | H1 | 6 | 6 | 3.2 | 7 |
| right | H2 | 94 | 6 | 3.2 | 7 |
| right | H3 | 6 | 94 | 3.2 | 7 |
| right | H4 | 94 | 94 | 3.2 | 7 |

## Updated Component Centers

| Board | Ref | Role | X mm | Y mm | Side | Notes |
|---|---|---|---:|---:|---|---|
| left | SW4 | UP | 68 | 18 | front | Moved slightly right/down to keep clearance from OLED1 while preserving the UP arc. |
| left | SW6 | AUX_LEFT | 17 | 43 | front |  |
| left | SW1 | LEFT | 40 | 39.5 | front |  |
| left | SW2 | DOWN | 63 | 40.5 | front |  |
| left | SW3 | RIGHT | 86 | 45 | front |  |
| left | SW5 | OPT_UP_L | 76 | 86 | front | Moved inward from lower-right so LH4 can be a corner mounting hole. |
| left | CN1 | joystick_5pin | 10 | 65 | front |  |
| left | J1 | left_to_right_12pin | 97.4 | 65 | back | Moved down along the seam to free the upper-right corner mounting hole. |
| left | OLED1 | 0.91_oled_i2c | 32 | 14 | front | Moved inward from upper-left so LH1 can be a real corner mounting hole. Bbox is x=13..51, y=8..20. |
| right | FPC1 | right_to_left_12pin | 2.6 | 65 | back | Moved down along the seam to free the upper-left corner mounting hole. |
| right | U1 | rp2040_zero | 86 | 70 | back | Moved upward from the lower-right corner so RH4 can be a corner mounting hole while keeping USB to the right. |
| right | SW7 | SQUARE | 14 | 21.5 | front | Adjusted for top-left corner screw clearance while preserving action-key arc. |
| right | SW8 | TRIANGLE | 38 | 18.5 | front | Adjusted for revised top-row arc. |
| right | SW9 | R1 | 62 | 18 | front | Adjusted for revised top-row arc. |
| right | SW10 | L1 | 86 | 20 | front | Moved slightly down so RH2 can be a corner mounting hole. |
| right | SW11 | CROSS | 17 | 44.7 | front |  |
| right | SW12 | CIRCLE | 40 | 41.8 | front | Slightly adjusted to keep row spacing after top-row move. |
| right | SW13 | R2 | 63 | 41.5 | front | Slightly adjusted to keep row spacing after top-row move. |
| right | SW14 | L2 | 86 | 43.5 | front | Moved down to preserve clearance from SW10. |
| right | SW15 | OPT_UP_R | 24 | 86 | front | Moved inward from lower-left so RH3 can be a corner mounting hole. |
| right | SW16 | OPT_2 | 35 | 65 | front |  |

## Clearance Check

Clearance values are approximate keepout-to-keepout margins. Positive values mean no planned overlap.

| Board | Hole | X mm | Y mm | Nearest key | Key margin | Nearest component | Component margin |
|---|---|---:|---:|---|---:|---|---:|
| left | H1 | 6 | 6 | SW6 | 23.85 mm | OLED1 | 3.78 mm |
| left | H2 | 94 | 6 | SW4 | 13.89 mm | OLED1 | 39.55 mm |
| left | H3 | 6 | 94 | SW6 | 37.42 mm | CN1 | 18.05 mm |
| left | H4 | 94 | 94 | SW5 | 4.95 mm | J1 | 21.27 mm |
| right | H1 | 6 | 6 | SW7 | 2.69 mm | FPC1 | 51.26 mm |
| right | H2 | 94 | 6 | SW10 | 1.37 mm | U1 | 51.5 mm |
| right | H3 | 6 | 94 | SW15 | 4.95 mm | FPC1 | 21.27 mm |
| right | H4 | 94 | 94 | SW14 | 36.38 mm | U1 | 11.5 mm |

Keycap overlap check: no keycap pair has less than `0.5 mm` clearance in this v10 planning layout.

Tightest screw clearance in this draft is the right-board top-right hole `H2` near `SW10`, about `1.37 mm` keycap keepout margin. If the real screw head, washer, or keycap envelope is larger than assumed, move `SW10` slightly inward/down or use a smaller screw head.

## Files

- `flatbox-split-layout-v10-corner-mounting-holes.json`
- `flatbox-split-layout-v10-corner-mounting-holes.svg`
- `flatbox-split-layout-v10-corner-mounting-holes.md`
