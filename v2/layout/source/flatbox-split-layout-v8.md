# Flatbox Split Planar Layout v8

This is a placement drawing and coordinate source. It is not a routed PCB.

## Main Changes From v7

- Both 12Pin FPC connectors are moved upward:
  - Left `J1`: `(97.4, 7.0)`
  - Right `FPC1`: `(2.6, 7.0)`
- Button positions, OLED position, and RP2040-Zero position are unchanged from v7.

## Geometry Check

- Left board: no component is outside the `100 x 100 mm` board outline.
- Right board: no component is outside the `100 x 100 mm` board outline.
- Circular keycap overlap count: `0`.
- Nearest left-board keycap clearance: `SW6-SW1 = 0.50 mm`.
- Nearest right-board top-row keycap clearance: `SW7-SW8 = 0.50 mm`.
- `FPC1` to `SW7` approximate actual clearance is about `4.0 mm` after moving upward.
- `J1` remains inside the left board with about `2.65 mm` top body margin.
- `SW16` clearances:
  - `SW16-SW12`: center distance about `24.3 mm`, keycap clearance about `1.8 mm`.
  - `SW16-SW11`: center distance about `27.1 mm`, keycap clearance about `4.6 mm`.
  - `SW16-SW15`: center distance about `29.7 mm`, keycap clearance about `7.2 mm`.

## Why Not One Long Cross-Seam Key

One large horizontal OPT_UP key across the two PCBs is mechanically possible only with a shared plate, stabilizer/guide structure, and a keycap that bridges the seam. Electrically it would still be one net, but mechanically it is much riskier than two separate switches. For this revision, two adjacent OPT_UP buttons are recommended.

## Left Board Coordinates

| Ref | Role | Side | X | Y |
|---|---|---|---:|---:|
| SW4 | UP | front | 63.0 | 16.0 |
| SW6 | AUX_LEFT | front | 17.0 | 43.0 |
| SW1 | LEFT | front | 40.0 | 39.5 |
| SW2 | DOWN | front | 63.0 | 40.5 |
| SW3 | RIGHT | front | 86.0 | 45.0 |
| SW5 | OPT_UP_L | front | 86.0 | 86.0 |
| CN1 | joystick 5Pin | front | 10.0 | 65.0 |
| J1 | 12Pin FFC | back | 97.4 | 7.0 |
| OLED1 | 0.91 OLED | front | 24.0 | 14.0 |

## Right Board Coordinates

| Ref | Role | Side | X | Y |
|---|---|---|---:|---:|
| FPC1 | 12Pin FFC | back | 2.6 | 7.0 |
| U1 | RP2040-Zero | back | 86.0 | 89.0 |
| SW7 | SQUARE | front | 17.0 | 20.7 |
| SW8 | TRIANGLE | front | 40.0 | 17.2 |
| SW9 | R1 | front | 63.0 | 16.0 |
| SW10 | L1 | front | 86.0 | 17.2 |
| SW11 | CROSS | front | 17.0 | 44.7 |
| SW12 | CIRCLE | front | 40.0 | 41.2 |
| SW13 | R2 | front | 63.0 | 40.0 |
| SW14 | L2 | front | 86.0 | 41.2 |
| SW15 | OPT_UP_R | front | 14.0 | 86.0 |
| SW16 | OPT_2 | front | 35.0 | 65.0 |

## Size Legend

| Item | Physical/body size | Pad/hole envelope | Notes |
|---|---:|---:|---|
| MX switch/key | 22.5mm keycap circle; 15.6 x 15.6mm body frame | 16.4 x 12.8mm | Pad envelope measured from current EasyEDA footprint. |
| CN1 5Pin | 11.5 x 14.9mm shown after rotation | 4.0 x 13.0mm approximate | Body dimensions from EasyEDA properties. |
| 12Pin FFC | 5.0 x 8.5mm shown vertically | 3.2 x 8.7mm approximate | Back-side placement in this layout. |
| OLED1 | 38.0 x 12.0mm | 2.0 x 9.2mm pin row | Display window 22.384 x 5.584mm. |
| RP2040-Zero | 18.0 x 24.0mm | same placement envelope | Back side, USB toward top. |

## Files

- `flatbox-split-layout-v8.json`
- `flatbox-split-layout-v8.svg`
- `flatbox-split-layout-v8.md`
- Preview PNG: `../previews/flatbox-split-layout-v8-reference.png`
- Routing preview PNG: `../previews/flatbox-split-layout-v8-routing-plan.png`
