# Flatbox Split Planar Layout v11 - FPC Clearance

This is a v2 placement drawing and coordinate source. It is not a routed PCB and does not update EasyEDA PCB files by itself.

## Main Changes From v10

- Kept the v10 four-corner M3 mounting-hole pattern.
- Moved the 12Pin FPC connectors inward from the inner seam edge to about `25 mm` so the cable has bend and placement space.
- Moved right-board `SW16` from `(35,65)` to `(50,65)` to clear the relocated right-board FPC connector.

## FPC Connector Coordinates

| Board | Ref | X mm | Y mm | Distance from inner seam edge | Notes |
|---|---|---:|---:|---:|---|
| left | J1 | 75 | 65 | 25 mm | 100 - x = seam clearance |
| right | FPC1 | 25 | 65 | 25 mm | x - 0 = seam clearance |

Recommended cable planning zone in the SVG preview is a `50 x 12 mm` cyan band centered around the connector pair, from assembly `x=75..125`, `y=59..71`.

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
| left | J1 | left_to_right_12pin | 75 | 65 | back | Moved to 25mm inward from the left-board inner seam edge (100-75=25mm) so the 12Pin FPC cable has a bend/placement zone. |
| left | OLED1 | 0.91_oled_i2c | 32 | 14 | front | Moved inward from upper-left so LH1 can be a real corner mounting hole. Bbox is x=13..51, y=8..20. |
| right | FPC1 | right_to_left_12pin | 25 | 65 | back | Moved to 25mm inward from the right-board inner seam edge (25-0=25mm) so the 12Pin FPC cable has a bend/placement zone. |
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
| right | SW16 | OPT_2 | 50 | 65 | front | Moved right from x=35 to x=50 to clear the relocated 12Pin FPC connector and cable zone. |

## Mounting Holes

The corner mounting holes are unchanged from v10: each board uses `(6,6)`, `(94,6)`, `(6,94)`, `(94,94)`, with `3.2 mm` drill and `7.0 mm` keepout.

## Clearance Check

| Board | Hole | X mm | Y mm | Nearest key | Key margin | Nearest component | Component margin |
|---|---|---:|---:|---|---:|---|---:|
| left | H1 | 6 | 6 | SW6 | 23.85 mm | OLED1 | 3.78 mm |
| left | H2 | 94 | 6 | SW4 | 13.89 mm | OLED1 | 39.55 mm |
| left | H3 | 6 | 94 | SW6 | 37.42 mm | CN1 | 18.05 mm |
| left | H4 | 94 | 94 | SW5 | 4.95 mm | J1 | 26.25 mm |
| right | H1 | 6 | 6 | SW7 | 2.69 mm | FPC1 | 53.68 mm |
| right | H2 | 94 | 6 | SW10 | 1.37 mm | U1 | 51.5 mm |
| right | H3 | 6 | 94 | SW15 | 4.95 mm | FPC1 | 26.25 mm |
| right | H4 | 94 | 94 | SW14 | 36.38 mm | U1 | 11.5 mm |

Keycap overlap check: no keycap pair has less than `0.5 mm` clearance in this v11 planning layout.

Nearest FPC-body-to-switch-body checks:

| Board | FPC | Nearest switch | Body-to-body clearance |
|---|---|---|---:|
| left | J1 | SW3 | 7.98 mm |
| left | J1 | SW5 | 8.95 mm |
| left | J1 | SW2 | 12.57 mm |
| right | FPC1 | SW11 | 8.25 mm |
| right | FPC1 | SW15 | 8.95 mm |
| right | FPC1 | SW12 | 12.1 mm |

## Files

- `flatbox-split-layout-v11-fpc-clearance.json`
- `flatbox-split-layout-v11-fpc-clearance.svg`
- `flatbox-split-layout-v11-fpc-clearance.md`
