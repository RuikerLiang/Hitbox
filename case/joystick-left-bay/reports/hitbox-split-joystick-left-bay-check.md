# Hitbox Split PCB Acrylic + Raised Left Joystick Podium FreeCAD Assembly Check

Source API export: `case/joystick-left-bay/source/hitbox-split-pcb-api-export.json`

## PCB Source

- Left project: `pcb-hitbox-joy-left-schematic-only`
- Right project: `pcb-hitbox-joy-right-100x100-clean`
- Left board outline from EDA: `100.000 x 100.000 mm`, corner radius `3.000 mm`
- Right board outline from EDA: `100.000 x 100.000 mm`, corner radius `3.000 mm`
- PCB thickness modeled: `1.6 mm`
- PCB placement inside acrylic case source coordinates: left at `x=130.0, y=10.0, z=6.0`, right at `x=231.0, y=10.0, z=6.0`
- PCB seam gap modeled: `1.0 mm`
- Switch/key positions modeled from EDA components: `16`
- Assembly display orientation: `mirror_y` (`x'=x`, `y'=120.0-y`). This keeps the finished FreeCAD preview vertically oriented without swapping the left and right PCBs; source EasyEDA coordinates are unchanged.

## Acrylic Stack

- Base/right-side case outline: `342.0 x 120.0 mm`, corner radius `6.0 mm`
- Visual layout after orientation: left joystick bay `120.0 mm` wide, right button/PCB area `222.0 mm` wide.
- Right-side thin stack height: `14.6 mm`
- L4 is adjusted to `1.6 mm` to match the actual PCB thickness.

| Layer | Thickness mm | Z range mm |
|---|---:|---:|
| L1_bottom_screw_plate_1mm | 1.0 | 0.0-1.0 |
| L2_back_component_clearance_3mm | 3.0 | 1.0-4.0 |
| L3_switch_controller_frame_2mm | 2.0 | 4.0-6.0 |
| L4_pcb_height_side_rails_1_6mm | 1.6 | 6.0-7.6 |
| L5_square_key_oled_plate_4mm | 4.0 | 7.6-11.6 |
| L6_top_round_key_plate_3mm | 3.0 | 11.6-14.6 |

## Joystick Bay

The joystick bay is modeled for Sanwa JLF/JLX-compatible arcade joystick geometry.
The photo-supplied joystick appears to use the same metal mounting-plate pattern and 5-pin harness style.
This version is the raised-podium version: the right-side base and the joystick bay share the same bottom plane at `z=0.0 mm`; only the joystick area rises upward above the thin base.

- Visual joystick bay width after orientation: `120.0 mm`
- Visual joystick center after orientation: `x=60.0, y=60.0 mm`
- Source joystick center before orientation: `x=60.0, y=60.0 mm`
- Shared bottom plane with right side: `z=0.0 mm`
- Right-side top surface: `z=14.6 mm`
- Joystick podium wall: `height 35.0 mm`, `z=14.6..49.6 mm`
- Joystick podium top plate: `3.0 mm`, top at `z=52.6 mm`
- Top center shaft hole: `diameter 30.0 mm`
- Mounting holes: `85.0 x 40.0 mm`, `diameter 4.2 mm`
- Mounting plate reference: `95.0 x 53.0 x 1.6 mm`
- Body clearance envelope: `70.0 x 60.0 x 38.0 mm`
- Shaft reference: `9.0 mm` diameter x `32.5 mm` length
- Balltop reference: `35.0 mm` diameter
- Body bottom is `z=14.6 mm`; fit above thin base: `yes`
- The previous full-width bottom-padding version has been archived. This active version no longer pads the entire underside.
- 5Pin connector clearance is intentionally ignored in this version, per current design decision.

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

- The PCB board body and large component holes are modeled from EasyEDA API geometry.
- Small stitching vias are not boolean-cut through the PCB solid to keep FreeCAD responsive.
- Acrylic screw holes are preliminary M3 clearance holes, placed outside the two PCB footprints.
- Square switch openings, round keycap openings, OLED window, FPC/JST/RP2040 clearance pockets are first-pass mechanical envelopes, not production DXF yet.
- Each MX key now has separate front-side switch-body and back-side Kailh socket envelopes. The socket envelope uses the real datasheet thickness; the top switch/keycap envelope remains a clearance approximation until the exact switch and keycap STEP models are available.
