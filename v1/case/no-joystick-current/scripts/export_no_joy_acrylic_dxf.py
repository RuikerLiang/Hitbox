from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Iterable

import ezdxf


MIL_TO_MM = 0.0254

CASE_WIDTH = 222.0
CASE_HEIGHT = 120.0
CASE_RADIUS = 6.0
PCB_WIDTH = 100.0
PCB_HEIGHT = 100.0
PCB_MARGIN_X = 10.0
PCB_MARGIN_Y = 10.0
PCB_SEAM_GAP = 1.0
PCB_POCKET_CLEARANCE = 0.30
FPC_CABLE_CHANNEL_WIDTH = 30.0
FPC_CABLE_CHANNEL_HEIGHT = 24.0
TOP_ROUND_KEY_PLATE_THICKNESS = 11.05

LAYERS = [
    ("L1_bottom_screw_plate_1mm", 1.0),
    ("L2_back_component_clearance_3mm", 3.0),
    ("L3_switch_controller_frame_2mm", 2.0),
    ("L4_pcb_height_side_rails_1_6mm", 1.6),
    ("L5_square_key_oled_plate_4mm", 4.0),
    ("L6_top_round_key_plate_11_05mm", TOP_ROUND_KEY_PLATE_THICKNESS),
]

MERGED_L23_LAYERS = [
    ("L1_bottom_screw_plate_1mm", 1.0),
    ("L2_L3_back_component_switch_clearance_5mm", 5.0),
    ("L4_pcb_height_side_rails_1_6mm", 1.6),
    ("L5_square_key_oled_plate_4mm", 4.0),
    ("L6_top_round_key_plate_11_05mm", TOP_ROUND_KEY_PLATE_THICKNESS),
]

SWITCH_REFS = {f"SW{i}" for i in range(1, 17)}

COMPONENT_ENVELOPES = {
    "SW": {
        "square_clearance": (18.0, 18.0),
        "square_cut": (16.6, 16.6),
        "round_cut": 23.0,
    },
    "OLED1": {"body": (38.0, 12.0), "display": (24.0, 7.0), "origin_offset": (14.0, 0.0)},
    # CN1 is intentionally ignored in this no-joystick case: the 5Pin connector is not mounted.
    "J1": {"clearance": (10.0, 14.0)},
    "FPC1": {"clearance": (10.0, 14.0)},
    "U1": {"clearance": (31.0, 25.0)},
}

SCREW_HOLES = [
    (6.0, 6.0),
    (86.0, 6.0),
    (136.0, 6.0),
    (216.0, 6.0),
    (6.0, 60.0),
    (216.0, 60.0),
    (6.0, 114.0),
    (111.0, 114.0),
    (216.0, 114.0),
]


def mil_x(value: float) -> float:
    return float(value) * MIL_TO_MM


def mil_y(value: float) -> float:
    return -float(value) * MIL_TO_MM


def orient_point(x: float, y: float) -> tuple[float, float]:
    # Match the FreeCAD preview: keep left/right unchanged and flip only Y.
    return x, CASE_HEIGHT - y


def component_xy(board_side: str, component: dict) -> tuple[float, float]:
    x = mil_x(component["x"])
    y = mil_y(component["y"])
    if board_side == "left":
        return PCB_MARGIN_X + x, PCB_MARGIN_Y + y
    return PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP + x, PCB_MARGIN_Y + y


def collect_components(export_data: dict) -> list[tuple[str, dict]]:
    components = []
    for board in export_data["boards"]:
        side = board["side"]
        for component in board["data"].get("components", []):
            components.append((side, component))
    return components


def switch_centers(export_data: dict) -> list[tuple[str, float, float]]:
    centers = []
    for side, comp in collect_components(export_data):
        ref = comp.get("designator") or ""
        if ref in SWITCH_REFS:
            x, y = component_xy(side, comp)
            centers.append((ref, *orient_point(x, y)))
    return sorted(centers)


def connector_centers(export_data: dict) -> list[tuple[str, float, float]]:
    result = []
    for side, comp in collect_components(export_data):
        ref = comp.get("designator") or ""
        if ref not in {"J1", "FPC1", "U1", "OLED1"}:
            continue
        x, y = component_xy(side, comp)
        if ref == "OLED1":
            ox, oy = COMPONENT_ENVELOPES["OLED1"]["origin_offset"]
            x += ox
            y += oy
        result.append((ref, *orient_point(x, y)))
    return sorted(result)


def fpc_cable_channel_center(export_data: dict) -> tuple[float, float] | None:
    centers = {ref: (x, y) for ref, x, y in connector_centers(export_data) if ref in {"J1", "FPC1"}}
    if "J1" not in centers or "FPC1" not in centers:
        return None
    seam_x, seam_y_source = orient_point(PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP / 2.0, 0.0)
    y = (centers["J1"][1] + centers["FPC1"][1]) / 2.0
    return seam_x, y


def add_layers(doc: ezdxf.EzDxf) -> None:
    for name, color in [
        ("CUT_OUTER", 1),
        ("CUT_INNER", 3),
        ("REF_TEXT", 7),
        ("REF_DIM", 5),
    ]:
        if name not in doc.layers:
            doc.layers.add(name, color=color)


def add_rounded_rect(msp, x: float, y: float, width: float, height: float, radius: float, layer: str) -> None:
    radius = min(radius, width / 2.0, height / 2.0)
    bulge = math.tan(math.radians(90.0) / 4.0)
    points = [
        (x + radius, y, 0.0),
        (x + width - radius, y, bulge),
        (x + width, y + radius, 0.0),
        (x + width, y + height - radius, bulge),
        (x + width - radius, y + height, 0.0),
        (x + radius, y + height, bulge),
        (x, y + height - radius, 0.0),
        (x, y + radius, bulge),
    ]
    msp.add_lwpolyline(points, format="xyb", close=True, dxfattribs={"layer": layer})


def add_rect(msp, cx: float, cy: float, width: float, height: float, layer: str) -> None:
    x0 = cx - width / 2.0
    y0 = cy - height / 2.0
    points = [(x0, y0), (x0 + width, y0), (x0 + width, y0 + height), (x0, y0 + height)]
    msp.add_lwpolyline(points, close=True, dxfattribs={"layer": layer})


def add_circle(msp, cx: float, cy: float, diameter: float, layer: str) -> None:
    msp.add_circle((cx, cy), diameter / 2.0, dxfattribs={"layer": layer})


def add_label(msp, text: str, x: float, y: float, height: float = 2.5) -> None:
    msp.add_text(text, dxfattribs={"layer": "REF_TEXT", "height": height}).set_placement((x, y))


def draw_layer(msp, export_data: dict, layer_name: str, offset_x: float = 0.0, offset_y: float = 0.0) -> dict:
    counts = {"outer": 0, "circles": 0, "rectangles": 0}

    def p(x: float, y: float) -> tuple[float, float]:
        return x + offset_x, y + offset_y

    add_rounded_rect(msp, offset_x, offset_y, CASE_WIDTH, CASE_HEIGHT, CASE_RADIUS, "CUT_OUTER")
    counts["outer"] += 1

    for x, y in SCREW_HOLES:
        rx, ry = orient_point(x, y)
        add_circle(msp, *p(rx, ry), 3.2, "CUT_INNER")
        counts["circles"] += 1

    if layer_name.startswith("L2") or layer_name.startswith("L3"):
        for ref, x, y in connector_centers(export_data):
            if ref in {"J1", "FPC1", "U1"}:
                width, height = COMPONENT_ENVELOPES[ref]["clearance"]
                add_rect(msp, *p(x, y), width, height, "CUT_INNER")
                counts["rectangles"] += 1
        for _, x, y in switch_centers(export_data):
            width, height = COMPONENT_ENVELOPES["SW"]["square_clearance"]
            add_rect(msp, *p(x, y), width, height, "CUT_INNER")
            counts["rectangles"] += 1
        channel = fpc_cable_channel_center(export_data)
        if channel:
            add_rect(msp, *p(*channel), FPC_CABLE_CHANNEL_WIDTH, FPC_CABLE_CHANNEL_HEIGHT, "CUT_INNER")
            counts["rectangles"] += 1

    if layer_name.startswith("L4"):
        for side in ("left", "right"):
            if side == "left":
                source_x = PCB_MARGIN_X + PCB_WIDTH / 2.0
            else:
                source_x = PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP + PCB_WIDTH / 2.0
            source_y = PCB_MARGIN_Y + PCB_HEIGHT / 2.0
            x, y = orient_point(source_x, source_y)
            add_rect(
                msp,
                *p(x, y),
                PCB_WIDTH + PCB_POCKET_CLEARANCE,
                PCB_HEIGHT + PCB_POCKET_CLEARANCE,
                "CUT_INNER",
            )
            counts["rectangles"] += 1
        channel = fpc_cable_channel_center(export_data)
        if channel:
            add_rect(msp, *p(*channel), FPC_CABLE_CHANNEL_WIDTH, FPC_CABLE_CHANNEL_HEIGHT, "CUT_INNER")
            counts["rectangles"] += 1

    if layer_name.startswith("L5"):
        for _, x, y in switch_centers(export_data):
            width, height = COMPONENT_ENVELOPES["SW"]["square_cut"]
            add_rect(msp, *p(x, y), width, height, "CUT_INNER")
            counts["rectangles"] += 1
        for ref, x, y in connector_centers(export_data):
            if ref == "OLED1":
                width, height = COMPONENT_ENVELOPES["OLED1"]["body"]
                add_rect(msp, *p(x, y), width + 1.0, height + 1.0, "CUT_INNER")
                counts["rectangles"] += 1

    if layer_name.startswith("L6"):
        for _, x, y in switch_centers(export_data):
            add_circle(msp, *p(x, y), COMPONENT_ENVELOPES["SW"]["round_cut"], "CUT_INNER")
            counts["circles"] += 1
        for ref, x, y in connector_centers(export_data):
            if ref == "OLED1":
                width, height = COMPONENT_ENVELOPES["OLED1"]["display"]
                add_rect(msp, *p(x, y), width, height, "CUT_INNER")
                counts["rectangles"] += 1

    add_label(msp, layer_name, offset_x + 4.0, offset_y + CASE_HEIGHT + 5.0)
    return counts


def new_doc() -> ezdxf.EzDxf:
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    add_layers(doc)
    return doc


def write_single_layer(export_data: dict, out_dir: Path, layer_name: str, thickness: float) -> dict:
    doc = new_doc()
    msp = doc.modelspace()
    counts = draw_layer(msp, export_data, layer_name)
    add_label(msp, f"thickness {thickness:.2f} mm", 4.0, CASE_HEIGHT + 9.0, 2.0)
    path = out_dir / f"{layer_name}.dxf"
    doc.saveas(path)
    return {"file": path.name, "thickness": thickness, **counts}


def write_combined(export_data: dict, out_dir: Path, layers: list[tuple[str, float]], filename: str) -> Path:
    doc = new_doc()
    msp = doc.modelspace()
    spacing_x = CASE_WIDTH + 20.0
    spacing_y = CASE_HEIGHT + 25.0
    for idx, (layer_name, thickness) in enumerate(layers):
        col = idx % 2
        row = idx // 2
        ox = col * spacing_x
        oy = row * spacing_y
        draw_layer(msp, export_data, layer_name, ox, oy)
        add_label(msp, f"{thickness:.2f} mm", ox + 4.0, oy + CASE_HEIGHT + 9.0, 2.0)
    path = out_dir / filename
    doc.saveas(path)
    return path


def write_report(path: Path, rows: Iterable[dict], combined: Path, mode: str) -> None:
    table = [
        "| File | Thickness | Outer | Circle cuts | Rect cuts |",
        "|---|---:|---:|---:|---:|",
    ]
    for row in rows:
        table.append(
            f"| `{row['file']}` | {row['thickness']:.2f} mm | {row['outer']} | {row['circles']} | {row['rectangles']} |"
        )
    text = f"""# No-Joystick Acrylic DXF Export

Generated from `case/no-joystick-current/source/hitbox-split-pcb-api-export.json` and the same geometry rules as `scripts/build_hitbox_split_freecad.py`.

Coordinate orientation matches the FreeCAD preview after the Y-axis mirror orientation (`x'=x`, `y'={CASE_HEIGHT:.1f}-y`).

- Outer size: `{CASE_WIDTH:.1f} x {CASE_HEIGHT:.1f} mm`
- Corner radius: `{CASE_RADIUS:.1f} mm`
- Screw holes: `9` holes, `3.2 mm` diameter. Top seam screw is split to `(86, 6)` and `(136, 6)` source coordinates to avoid the FPC cable channel.
- Individual layer output directory: `{combined.parent.as_posix()}`
- Export mode: `{mode}`
- Combined preview: `{combined.name}`

{chr(10).join(table)}

Notes:

- These DXFs are 2D cut geometry for the current no-joystick enclosure draft, not a final fabrication approval.
- `CUT_OUTER` contains the outer contour; `CUT_INNER` contains holes and pockets; `REF_TEXT` is labeling only.
- L4 is `1.6 mm` because it is the PCB-height rail layer around the two `100 x 100 mm` PCB bodies.
- L6 is `11.05 mm` in this draft so the top surface reaches the keycap clearance bottom plane. For fabrication, split this into available stock thicknesses if `11.05 mm` acrylic is not available.
- CN1/5Pin joystick connector clearance is intentionally omitted in this no-joystick case version.
- L4 uses two individual PCB locating pockets with `{PCB_POCKET_CLEARANCE:.2f} mm` total nominal clearance per PCB, plus a `{FPC_CABLE_CHANNEL_WIDTH:.1f} x {FPC_CABLE_CHANNEL_HEIGHT:.1f} mm` seam FPC cable channel.
- In `merged-l23` mode, the former L2 `3.0 mm` and L3 `2.0 mm` layers are exported as one `5.0 mm` layer because their 2D cut geometry is identical.
"""
    path.write_text(text, encoding="utf-8")


def export_layer_set(
    export_data: dict,
    out_dir: Path,
    report_path: Path,
    layers: list[tuple[str, float]],
    combined_filename: str,
    mode: str,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = [write_single_layer(export_data, out_dir, name, thickness) for name, thickness in layers]
    combined = write_combined(export_data, out_dir, layers, combined_filename)
    write_report(report_path, rows, combined, mode)
    print(f"Wrote {len(rows)} layer DXFs to {out_dir}")
    print(f"Wrote {combined}")
    print(f"Wrote {report_path}")


def export(api_export: Path, out_dir: Path, report_path: Path, mode: str = "standard") -> None:
    export_data = json.loads(api_export.read_text(encoding="utf-8-sig"))
    if mode == "merged-l23":
        export_layer_set(
            export_data,
            out_dir,
            report_path,
            MERGED_L23_LAYERS,
            "hitbox-split-no-joy-merged-l23-combined-preview.dxf",
            mode,
        )
        return
    export_layer_set(
        export_data,
        out_dir,
        report_path,
        LAYERS,
        "hitbox-split-no-joy-combined-preview.dxf",
        mode,
    )


def main(argv: list[str]) -> int:
    if len(argv) not in {4, 5}:
        print("usage: export_no_joy_acrylic_dxf.py <api-export.json> <out-dxf-dir> <out-report.md> [standard|merged-l23]")
        return 2
    mode = argv[4] if len(argv) == 5 else "standard"
    if mode not in {"standard", "merged-l23"}:
        print(f"unsupported mode: {mode}")
        return 2
    export(Path(argv[1]), Path(argv[2]), Path(argv[3]), mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
