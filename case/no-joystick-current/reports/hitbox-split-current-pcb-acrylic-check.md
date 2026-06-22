# Hitbox Split PCB Acrylic FreeCAD Assembly Check

Source API export: `case/source/hitbox-split-pcb-api-export.json`

## PCB Source

- Left project: `pcb-hitbox-joy-left-schematic-only`
- Right project: `pcb-hitbox-joy-right-100x100-clean`
- Left board outline from EDA: `100.000 x 100.000 mm`, corner radius `3.000 mm`
- Right board outline from EDA: `100.000 x 100.000 mm`, corner radius `3.000 mm`
- Bare PCB body source: Gerber/Excellon when available; EasyEDA API geometry is used only as fallback.
- PCB thickness modeled: `1.6 mm`
- PCB placement inside acrylic case: left at `x=10.0, y=10.0, z=6.0`, right at `x=111.0, y=10.0, z=6.0`
- PCB seam gap modeled: `1.0 mm`
- Switch/key positions modeled from EDA components: `16`
- Assembly display orientation: `mirror_y` (`x'=x`, `y'=120.0-y`). This only changes the FreeCAD mechanical preview orientation; source EDA coordinates are unchanged.

### Gerber PCB Model Readback

| Side | Source | Board size | Board cutouts | Modeled drill holes / total drill hits | Drill modeling rule |
|---|---|---:|---:|---:|---|
| left | `D:/zkr/WorkSpace/hitbox/pcb/gerber/hitbox-left-100x100-gerber` | 100.000 x 100.000 | 0 | 51/661 | >= 0.8 mm |
| right | `D:/zkr/WorkSpace/hitbox/pcb/gerber/hitbox-right-100x100-gerber` | 100.000 x 100.000 | 1 | 70/116 | >= 0.8 mm |

## Acrylic Stack

- Outer case outline: `222.0 x 120.0 mm`, corner radius `6.0 mm`
- Total acrylic stack height: `14.6 mm`
- L4 is adjusted to `1.6 mm` to match the actual PCB thickness.

| Layer | Thickness mm | Z range mm |
|---|---:|---:|
| L1_bottom_screw_plate_1mm | 1.0 | 0.0-1.0 |
| L2_back_component_clearance_3mm | 3.0 | 1.0-4.0 |
| L3_switch_controller_frame_2mm | 2.0 | 4.0-6.0 |
| L4_pcb_height_side_rails_1_6mm | 1.6 | 6.0-7.6 |
| L5_square_key_oled_plate_4mm | 4.0 | 7.6-11.6 |
| L6_top_round_key_plate_3mm | 3.0 | 11.6-14.6 |

## Back-Side Component Clearance

This is a first-pass envelope check. Replace envelope heights with exact datasheet/STEP values when available.
The Kailh MX hot-swap socket envelope is based on the local Kailh/JLC datasheet `docs/component-models/datasheets/C2803348_CPG151101S11.pdf` and the extracted reference image `docs/component-models/reference-images/kailh_profile_dimensions.png`: body `10.90 x 5.88 mm`, below-PCB thickness `3.05 mm`.
Because L1 is kept as a closed bottom screw plate, the effective internal clearance below the PCB is measured from the top of L1 to the PCB bottom: `5.0 mm`.

| Ref | Assumed height below PCB mm | Available below PCB mm | Fits in lower stack |
|---|---:|---:|---|
| CN1 | 8.50 | 5.00 | no |
| FPC1 | 2.20 | 5.00 | yes |
| J1 | 2.20 | 5.00 | yes |
| SW1-SW16 Kailh MX socket | 3.05 | 5.00 | yes |
| U1 | 4.00 | 5.00 | yes |

## Modeling Notes

- The PCB board body is modeled from Gerber board outline plus Excellon drills when those files are present.
- Tiny stitching vias below `0.8 mm` are not boolean-cut through the PCB solid to keep FreeCAD responsive; mechanically relevant switch, socket, connector, and mounting holes are modeled.
- Acrylic screw holes are preliminary M3 clearance holes, placed outside the two PCB footprints.
- Square switch openings, round keycap openings, OLED window, FPC/JST/RP2040 clearance pockets are first-pass mechanical envelopes, not production DXF yet.
- Each MX key now has separate front-side switch-body and back-side Kailh socket envelopes. The socket envelope uses the real datasheet thickness; the top switch/keycap envelope remains a clearance approximation until the exact switch and keycap STEP models are available.
