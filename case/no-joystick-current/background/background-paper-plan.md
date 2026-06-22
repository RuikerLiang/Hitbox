# Background Paper Plan

This folder contains the background-paper template for the current split Hitbox case.

## Coordinate Basis

- Unit: mm.
- Case reference size: 222 x 120.
- Current split PCB boards: two 100 x 100 PCBs with a 1mm seam gap.
- Current acrylic draft places the left PCB at x=10, y=10 and the right PCB at x=111, y=10.
- PCB assembly envelope including the 1mm seam gap: x=10.0, y=10.0, w=201.0, h=100.0.
- Background paper outer contour: x=8.5, y=8.5, w=205.0, h=103.0, corner radius 4.0.
- The paper is slightly larger than the PCB assembly, but stays clear of the outer screw columns and top/bottom screw rows.
- Front-side components are cut out. Back-side components are reference only and are not cut by default.

## Files

- `background-paper-source.json`: source geometry and assumptions.
- `background-paper-template.svg`: 1:1 case-coordinate SVG template.
- `background-paper-a4-1to1.svg`: A4 landscape printable check template; print at 100%, no scaling.
- `background-paper-cut.dxf`: DXF with `OUTER_CUT` and `PAPER_CUTOUT` layers for cutting.
- `generate_background_paper.py`: generator script.

## Cutouts

| ID | Shape | Position | Size | Reason |
|---|---|---|---|---|
| case_screw_111_60 | circle | center (111.00, 60.00) | D 4.40 | case screw clearance |
| SW4 | rectangle | x 64.50, y 17.50 | 17.00 x 17.00 | MX switch body clearance: UP |
| SW6 | rectangle | x 18.50, y 44.50 | 17.00 x 17.00 | MX switch body clearance: AUX_LEFT |
| SW1 | rectangle | x 41.50, y 41.00 | 17.00 x 17.00 | MX switch body clearance: LEFT |
| SW2 | rectangle | x 64.50, y 42.00 | 17.00 x 17.00 | MX switch body clearance: DOWN |
| SW3 | rectangle | x 87.50, y 46.50 | 17.00 x 17.00 | MX switch body clearance: RIGHT |
| SW5 | rectangle | x 87.50, y 87.50 | 17.00 x 17.00 | MX switch body clearance: OPT_UP_L |
| CN1 | rectangle | x 13.00, y 66.25 | 14.00 x 17.50 | 5Pin joystick connector body clearance |
| OLED1 | rectangle | x 14.00, y 17.00 | 40.00 x 14.00 | OLED module body clearance; visible display window is smaller |
| SW7 | rectangle | x 119.50, y 22.20 | 17.00 x 17.00 | MX switch body clearance: SQUARE |
| SW8 | rectangle | x 142.50, y 18.70 | 17.00 x 17.00 | MX switch body clearance: TRIANGLE |
| SW9 | rectangle | x 165.50, y 17.50 | 17.00 x 17.00 | MX switch body clearance: R1 |
| SW10 | rectangle | x 188.50, y 18.70 | 17.00 x 17.00 | MX switch body clearance: L1 |
| SW11 | rectangle | x 119.50, y 46.20 | 17.00 x 17.00 | MX switch body clearance: CROSS |
| SW12 | rectangle | x 142.50, y 42.70 | 17.00 x 17.00 | MX switch body clearance: CIRCLE |
| SW13 | rectangle | x 165.50, y 41.50 | 17.00 x 17.00 | MX switch body clearance: R2 |
| SW14 | rectangle | x 188.50, y 42.70 | 17.00 x 17.00 | MX switch body clearance: L2 |
| SW15 | rectangle | x 116.50, y 87.50 | 17.00 x 17.00 | MX switch body clearance: OPT_UP_R |
| SW16 | rectangle | x 137.50, y 66.50 | 17.00 x 17.00 | MX switch body clearance: OPT_2 |

## Printed Button Labels

These labels are for the printed/background artwork. `PRINT_LABEL` in the DXF is not part of the cut geometry.

| Ref | Electrical/PCB role | Printed gamepad label | Position |
|---|---|---|---|
| SW4 | UP | D-UP | center (73.00, 26.00) |
| SW6 | AUX_LEFT | LS | center (27.00, 53.00) |
| SW1 | LEFT | D-LEFT | center (50.00, 49.50) |
| SW2 | DOWN | D-DOWN | center (73.00, 50.50) |
| SW3 | RIGHT | D-RIGHT | center (96.00, 55.00) |
| SW5 | OPT_UP_L | UP2-L | center (96.00, 96.00) |
| SW7 | SQUARE | X | center (128.00, 30.70) |
| SW8 | TRIANGLE | Y | center (151.00, 27.20) |
| SW9 | R1 | RB | center (174.00, 26.00) |
| SW10 | L1 | LB | center (197.00, 27.20) |
| SW11 | CROSS | A | center (128.00, 54.70) |
| SW12 | CIRCLE | B | center (151.00, 51.20) |
| SW13 | R2 | RT | center (174.00, 50.00) |
| SW14 | L2 | LT | center (197.00, 51.20) |
| SW15 | OPT_UP_R | UP2-R | center (125.00, 96.00) |
| SW16 | OPT_2 | RS | center (146.00, 75.00) |

## Notes

- MX switch holes use 17.0 x 17.0mm square clearance. This clears the 15.6 x 15.6mm switch body/frame while staying hidden under the 22.5mm keycap envelope.
- OLED cutout clears the module body. The visible display window is shown only as a reference in the SVG.
- CN1 cutout clears the 5Pin connector body. If the cable path conflicts with the final acrylic side wall, add an edge slot later in the acrylic layer, not in the paper unless installation requires it.
- FPC connectors and the RP2040-Zero are on the back side, so they are shown as dashed references and are not removed from the paper.
- Action-button labels use Xbox/common gamepad naming: `CROSS=A`, `CIRCLE=B`, `SQUARE=X`, `TRIANGLE=Y`, `L1=LB`, `R1=RB`, `L2=LT`, `R2=RT`.
- `SW6`/`SW16` are labeled `LS`/`RS` as provisional auxiliary labels. `SW5` and `SW15` are labeled `UP2-L`/`UP2-R` because their current schematic roles are duplicate/up-option buttons.
