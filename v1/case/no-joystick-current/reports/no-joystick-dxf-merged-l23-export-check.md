# No-Joystick Acrylic DXF Export

Generated from `case/no-joystick-current/source/hitbox-split-pcb-api-export.json` and the same geometry rules as `scripts/build_hitbox_split_freecad.py`.

Coordinate orientation matches the FreeCAD preview after the Y-axis mirror orientation (`x'=x`, `y'=120.0-y`).

- Outer size: `222.0 x 120.0 mm`
- Corner radius: `6.0 mm`
- Screw holes: `9` holes, `3.2 mm` diameter. Top seam screw is split to `(86, 6)` and `(136, 6)` source coordinates to avoid the FPC cable channel.
- Individual layer output directory: `v1/case/no-joystick-current/dxf-merged-l23`
- Export mode: `merged-l23`
- Combined preview: `hitbox-split-no-joy-merged-l23-combined-preview.dxf`

| File | Thickness | Outer | Circle cuts | Rect cuts |
|---|---:|---:|---:|---:|
| `L1_bottom_screw_plate_1mm.dxf` | 1.00 mm | 1 | 9 | 0 |
| `L2_L3_back_component_switch_clearance_5mm.dxf` | 5.00 mm | 1 | 9 | 20 |
| `L4_pcb_height_side_rails_1_6mm.dxf` | 1.60 mm | 1 | 9 | 3 |
| `L5_square_key_oled_plate_4mm.dxf` | 4.00 mm | 1 | 9 | 17 |
| `L6_top_round_key_plate_11_05mm.dxf` | 11.05 mm | 1 | 25 | 1 |

Notes:

- These DXFs are 2D cut geometry for the current no-joystick enclosure draft, not a final fabrication approval.
- `CUT_OUTER` contains the outer contour; `CUT_INNER` contains holes and pockets; `REF_TEXT` is labeling only.
- L4 is `1.6 mm` because it is the PCB-height rail layer around the two `100 x 100 mm` PCB bodies.
- L6 is `11.05 mm` in this draft so the top surface reaches the keycap clearance bottom plane. For fabrication, split this into available stock thicknesses if `11.05 mm` acrylic is not available.
- CN1/5Pin joystick connector clearance is intentionally omitted in this no-joystick case version.
- L4 uses two individual PCB locating pockets with `0.30 mm` total nominal clearance per PCB, plus a `30.0 x 24.0 mm` seam FPC cable channel.
- In `merged-l23` mode, the former L2 `3.0 mm` and L3 `2.0 mm` layers are exported as one `5.0 mm` layer because their 2D cut geometry is identical.
