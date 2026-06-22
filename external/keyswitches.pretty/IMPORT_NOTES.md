# Imported open-source keyboard switch footprint

Source: https://github.com/daprice/keyswitches.pretty
Footprint: Kailh_socket_MX_optional.kicad_mod
Description: MX-style keyswitch with support for optional Kailh socket.

Use for all keyboard switch interfaces in this project after importing into EasyEDA.
Important: This is MX/PG1511-compatible, not Choc/PG1350.

Recommended EasyEDA import:
- Home / File import -> KiCad
- Select this .pretty folder or the Kailh_socket_MX_optional.kicad_mod file
- Import into Project Library or Personal Library
- Create/associate a 2-pin switch symbol device named SW_Kailh_socket_MX_optional
- Use footprint Kailh_socket_MX_optional for every SW key component

Pin usage:
- Pin 1: key signal net
- Pin 2: POWER_GND/GND
- Socket pads are on PCB bottom side; MX switch inserts from top side.
