# Hitbox Project

> Warning: v1 is deprecated for fabrication. The MX-compatible switch footprint
> used by this version has a suspected mirror/orientation problem. Do not use
> v1 PCB files for ordering, production, or new derivatives unless every switch
> footprint has been independently replaced and verified.

This repository collects the PCB, case, firmware notes, and external references for the split 100 x 100 mm hitbox controller project.

## Directory Layout

| Path | Purpose |
| --- | --- |
| `case/` | Acrylic/CNC enclosure source, scripts, previews, reports, and case archives. |
| `pcb/` | Current EasyEDA projects, Gerber exports, and PCB archives. |
| `docs/` | Build notes, checklists, images, previews, and reference notes. |
| `firmware/` | Project-owned firmware source/config work only. |
| `external/` | Third-party projects, imported libraries, HXXH package, and downloaded UF2 artifacts. |
| `layout/` | Planar layout source files and printable previews. |
| `scripts/` | Repeatable project scripts. |
| `tools/` | Local helper tools. |
| `archive/` | Temporary or superseded root-level outputs. |

## Current PCB Projects

- Left board: `pcb/current/pcb-hitbox-joy-left-schematic-only.eprj2`
- Right board: `pcb/current/pcb-hitbox-joy-right-100x100-clean.eprj2`

Historical PCB files and imported references are under `pcb/archive/`.

## External References

- `external/flatbox`: upstream Flatbox submodule.
- `external/hxxh`: HXXH acrylic/CNC and Gerber reference package.
- `external/keyswitches.pretty`: imported KiCad switch footprint library.
- `external/gp2040-ce`: downloaded GP2040-CE UF2 release artifacts.

Initialize submodules with:

```powershell
git submodule update --init --recursive
```

Refresh the GP2040-CE FlatboxRev5 UF2 with:

```powershell
.\scripts\download-gp2040ce.ps1
```

## Planning Rule

Before changing layout, PCB placement, schematic pin maps, or case geometry, update and follow `plan.md`.
