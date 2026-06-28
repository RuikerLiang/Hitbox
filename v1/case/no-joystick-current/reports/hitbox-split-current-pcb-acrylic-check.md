# Hitbox Split PCB Acrylic FreeCAD Assembly Check

Source API export: `case/no-joystick-current/source/hitbox-split-pcb-api-export.json`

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
- CN1/5Pin joystick connector is intentionally not modeled or cut in this no-joystick case version.

### Gerber PCB Model Readback

| Side | Source | Board size | Board cutouts | Modeled drill holes / total drill hits | Drill modeling rule |
|---|---|---:|---:|---:|---|
| left | `D:/zkr/WorkSpace/hitbox/v1/pcb/gerber/hitbox-left-100x100-gerber` | 100.000 x 100.000 | 0 | 51/661 | >= 0.8 mm |
| right | `D:/zkr/WorkSpace/hitbox/v1/pcb/gerber/hitbox-right-100x100-gerber` | 100.000 x 100.000 | 1 | 70/116 | >= 0.8 mm |

## Acrylic Stack

- Outer case outline: `222.0 x 120.0 mm`, corner radius `6.0 mm`
- Total acrylic stack height: `22.65 mm`
- L4 is adjusted to `1.6 mm` to match the actual PCB thickness.
- L2/L3 are modeled as the current merged `5.0 mm` lower clearance layer.
- L6 is thickened so its top surface reaches the keycap clearance bottom plane.

| Layer | Thickness mm | Z range mm |
|---|---:|---:|
| L1_bottom_screw_plate_1mm | 1.00 | 0.00-1.00 |
| L2_L3_back_component_switch_clearance_5mm | 5.00 | 1.00-6.00 |
| L4_pcb_height_side_rails_1_6mm | 1.60 | 6.00-7.60 |
| L5_square_key_oled_plate_4mm | 4.00 | 7.60-11.60 |
| L6_top_round_key_plate_11_05mm | 11.05 | 11.60-22.65 |

## Back-Side Component Clearance

This is a first-pass mechanical fit check using exact available component geometry where available.
Each MX key now uses a parametric MX-compatible switch model instead of a single body block. The model includes a 15.60 x 15.60 mm housing, upper housing, MX cross stem, center post, side locating posts, and electrical pins aligned to `Kailh_socket_MX_optional`.
The blue keycap cylinders are 22.5 mm diameter top-clearance references placed at `z=22.65-24.65 mm`, above the MX stem top at `z=22.35 mm`, so they no longer intersect the switch model.
The Kailh MX hot-swap socket model is parametric and based on the local Kailh/JLC datasheet `docs/component-models/datasheets/C2803348_CPG151101S11.pdf`, the extracted reference image `docs/component-models/reference-images/kailh_profile_dimensions.png`, and the imported footprint `external/keyswitches.pretty/Kailh_socket_MX_optional.kicad_mod`: body `10.90 x 5.88 x 3.05 mm`, body offset `(0.635, 3.81)`, SMD pads at `(-6.29, 5.08)` and `(7.56, 2.54)`.
The OLED model is parametric and based on local datasheet `docs/component-models/datasheets/C5248081_HS91L02W2C01.pdf`: PCB/module size `38 x 12 x 2.6 mm`, active area `22.384 x 5.584 mm`, 4Pin order `GND/VCC/SCL/SDA`. A generic open-source STEP reference was also downloaded to `docs/component-models/step/SSD1306_OLED-0.91-128x32.step`, but it reads back as about `40.5 mm` long, so it is not used as the fit authority for this enclosure.
The RP2040-Zero module is imported from the official STEP file `docs/component-models/step/RP2040_Zero.stp`; its bounding-box thickness is modeled as `5.341 mm`. It is flipped so `1.6 mm` rises into the right PCB cutout, leaving about `3.741 mm` below the main PCB bottom.
Because L1 is kept as a closed bottom screw plate, the effective internal clearance below the PCB is measured from the top of L1 to the PCB bottom: `5.0 mm`.

| Ref | Assumed height below PCB mm | Available below PCB mm | Fits in lower stack |
|---|---:|---:|---|
| FPC1 | 2.20 | 5.00 | yes |
| J1 | 2.20 | 5.00 | yes |
| SW1-SW16 Kailh MX socket | 3.05 | 5.00 | yes |
| SW1-SW16 MX switch pins/posts | 3.20 | 5.00 | yes |
| U1 | 3.74 | 5.00 | yes |

## Modeling Notes

- The PCB board body is modeled from Gerber board outline plus Excellon drills when those files are present.
- Tiny stitching vias below `0.8 mm` are not boolean-cut through the PCB solid to keep FreeCAD responsive; mechanically relevant switch, socket, connector, and mounting holes are modeled.
- Acrylic screw holes are preliminary M3 clearance holes, placed outside the two PCB footprints. The top seam screw was split into two holes at x=86 mm and x=136 mm to avoid the FPC cable channel.
- L4 uses two individual PCB locating pockets with `0.30 mm` total nominal clearance per PCB, plus a seam-side FPC cable channel.
- The FPC cable channel reference is `30.0 x 24.0 mm` around the board seam.
- Square switch openings, round keycap openings, OLED window, FPC/JST/RP2040 clearance pockets are first-pass mechanical envelopes, not final fabrication approval.
- Each MX key now has separate front-side MX switch and back-side Kailh socket parametric models. These replace the older simple box envelopes in the FreeCAD assembly; the blue keycap cylinders remain above-stem clearance references.
- OLED1 now has separate PCB, glass, active-area, and 4Pin pad-row parametric objects instead of the older single black body envelope.
