# No-Joystick Acrylic DXF Export

Generated from `case/no-joystick-current/source/hitbox-split-pcb-api-export.json` and the same geometry rules as `scripts/build_hitbox_split_freecad.py`.

Coordinate orientation matches the FreeCAD preview after the Y-axis mirror orientation (`x'=x`, `y'=120.0-y`).

- Outer size: `222.0 x 120.0 mm`
- Corner radius: `6.0 mm`
- Screw holes: `3.2 mm`
- Individual layer output directory: `case/no-joystick-current/dxf`
- Export mode: `standard`
- Combined preview: `hitbox-split-no-joy-combined-preview.dxf`

| File | Thickness | Outer | Circle cuts | Rect cuts |
|---|---:|---:|---:|---:|
| `L1_bottom_screw_plate_1mm.dxf` | 1.0 mm | 1 | 8 | 0 |
| `L2_back_component_clearance_3mm.dxf` | 3.0 mm | 1 | 8 | 20 |
| `L3_switch_controller_frame_2mm.dxf` | 2.0 mm | 1 | 8 | 20 |
| `L4_pcb_height_side_rails_1_6mm.dxf` | 1.6 mm | 1 | 8 | 1 |
| `L5_square_key_oled_plate_4mm.dxf` | 4.0 mm | 1 | 8 | 17 |
| `L6_top_round_key_plate_3mm.dxf` | 3.0 mm | 1 | 24 | 1 |

Notes:

- These DXFs are 2D cut geometry for the current no-joystick enclosure draft, not a final fabrication approval.
- `CUT_OUTER` contains the outer contour; `CUT_INNER` contains holes and pockets; `REF_TEXT` is labeling only.
- L4 is `1.6 mm` because it is the PCB-height rail layer around the two `100 x 100 mm` PCB bodies.
- In `merged-l23` mode, the former L2 `3.0 mm` and L3 `2.0 mm` layers are exported as one `5.0 mm` layer because their 2D cut geometry is identical.
