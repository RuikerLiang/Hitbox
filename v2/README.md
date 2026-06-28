# Hitbox v2

v2 is the next PCB-level redesign.

Primary PCB changes:

- add mounting screw holes;
- switch from MX normal switch/socket footprints to Kailh low-profile footprints;
- reduce excessive GND stitching vias;
- add custom silkscreen artwork.

Start from the v1 projects as reference, but keep new EasyEDA projects, Gerbers, and generated mechanical files under this `v2/` directory.

The initial v2 PCB baseline was copied from `v1/pcb/current` and `v1/pcb/gerber` on 2026-06-23. Historical `v1/pcb/archive` files were intentionally not copied.

The initial v2 layout baseline was copied from `v1/layout/source` and `v1/layout/previews` on 2026-06-23. The current mounting-hole and FPC-clearance planning baseline is `layout/source/flatbox-split-layout-v17-u1-lowered-for-rh2-clearance.*`; it preserves v16 switch and mounting-hole positions, keeps right-board `RH2` at `(94,56)`, and moves `U1` / RP2040-Zero from `(86,70)` to `(86,72)` to increase RH2 clearance. It previews M3 binding post / Chicago screw hardware with enlarged `5.2 mm` through-holes and `8.0 mm` head keepouts. v10/v11 moved keys to force corner holes and are not the current baseline.

## Directory Layout

| Path | Purpose |
| --- | --- |
| `pcb/` | v2 EasyEDA projects, PCB exports, Gerbers, and PCB-side reports. |
| `case/` | v2 case/CNC/FreeCAD/DXF work after PCB geometry is stable. |
| `docs/` | v2 component notes, screenshots, datasheets, and manufacturing notes. |
| `layout/` | v2 printable layout previews and coordinate planning files. |
| `firmware/` | v2 firmware mapping notes if GPIO assignments change. |
| `scripts/` | v2-specific generation/conversion scripts. |
| `tools/` | v2-specific local helper tools. |
| `external/` | v2-specific imported references not shared with v1. |
