import json
import math
from pathlib import Path
from xml.sax.saxutils import escape


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "case" / "background"
LAYOUT_JSON = ROOT / "layout" / "source" / "flatbox-split-layout-v8.json"


CASE = {"w": 222.0, "h": 120.0, "r": 6.0}
LEFT_PCB = {"x": 10.0, "y": 10.0, "w": 100.0, "h": 100.0}
RIGHT_PCB = {"x": 111.0, "y": 10.0, "w": 100.0, "h": 100.0}
PCB_ASSEMBLY = {
    "x": LEFT_PCB["x"],
    "y": LEFT_PCB["y"],
    "w": RIGHT_PCB["x"] + RIGHT_PCB["w"] - LEFT_PCB["x"],
    "h": 100.0,
}
PAPER_MARGIN = {"x_left": 1.5, "x_right": 2.5, "y_top": 1.5, "y_bottom": 1.5}
PAPER = {
    "x": PCB_ASSEMBLY["x"] - PAPER_MARGIN["x_left"],
    "y": PCB_ASSEMBLY["y"] - PAPER_MARGIN["y_top"],
    "w": PCB_ASSEMBLY["w"] + PAPER_MARGIN["x_left"] + PAPER_MARGIN["x_right"],
    "h": PCB_ASSEMBLY["h"] + PAPER_MARGIN["y_top"] + PAPER_MARGIN["y_bottom"],
    "r": 4.0,
}

MX_BODY_CUT = 17.0
OLED_CUT = {"w": 40.0, "h": 14.0}
CN1_CUT = {"w": 14.0, "h": 17.5}
SCREW_CUT_D = 4.4

BUTTON_LABELS = {
    "SW1": {"gamepad": "D-LEFT", "role": "LEFT"},
    "SW2": {"gamepad": "D-DOWN", "role": "DOWN"},
    "SW3": {"gamepad": "D-RIGHT", "role": "RIGHT"},
    "SW4": {"gamepad": "D-UP", "role": "UP"},
    "SW5": {"gamepad": "UP2-L", "role": "OPT_UP_L"},
    "SW6": {"gamepad": "LS", "role": "AUX_LEFT"},
    "SW7": {"gamepad": "X", "role": "SQUARE"},
    "SW8": {"gamepad": "Y", "role": "TRIANGLE"},
    "SW9": {"gamepad": "RB", "role": "R1"},
    "SW10": {"gamepad": "LB", "role": "L1"},
    "SW11": {"gamepad": "A", "role": "CROSS"},
    "SW12": {"gamepad": "B", "role": "CIRCLE"},
    "SW13": {"gamepad": "RT", "role": "R2"},
    "SW14": {"gamepad": "LT", "role": "L2"},
    "SW15": {"gamepad": "UP2-R", "role": "OPT_UP_R"},
    "SW16": {"gamepad": "RS", "role": "OPT_2"},
}


def load_layout():
    return json.loads(LAYOUT_JSON.read_text(encoding="utf-8"))


def global_center(board_name, component):
    board_offset = LEFT_PCB if board_name == "left" else RIGHT_PCB
    return {
        "x": board_offset["x"] + component["center"]["x"],
        "y": board_offset["y"] + component["center"]["y"],
    }


def rect_from_center(cx, cy, w, h, **extra):
    return {"x": cx - w / 2, "y": cy - h / 2, "w": w, "h": h, **extra}


def rounded_rect_path(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    return (
        f"M {x + r:.3f} {y:.3f} "
        f"L {x + w - r:.3f} {y:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x + w:.3f} {y + r:.3f} "
        f"L {x + w:.3f} {y + h - r:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x + w - r:.3f} {y + h:.3f} "
        f"L {x + r:.3f} {y + h:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x:.3f} {y + h - r:.3f} "
        f"L {x:.3f} {y + r:.3f} "
        f"A {r:.3f} {r:.3f} 0 0 1 {x + r:.3f} {y:.3f} Z"
    )


def svg_rect(r, cls, attrs=""):
    return (
        f'<rect class="{cls}" x="{r["x"]:.3f}" y="{r["y"]:.3f}" '
        f'width="{r["w"]:.3f}" height="{r["h"]:.3f}" {attrs}/>'
    )


def svg_text(x, y, text, cls="label", anchor="middle"):
    return (
        f'<text class="{cls}" x="{x:.3f}" y="{y:.3f}" '
        f'text-anchor="{anchor}">{escape(text)}</text>'
    )


def build_geometry():
    cuts = []
    refs = []
    labels = []
    button_labels = []

    # Board references.
    refs.append({"type": "rounded_rect", "id": "left_pcb", "x": LEFT_PCB["x"], "y": LEFT_PCB["y"], "w": LEFT_PCB["w"], "h": LEFT_PCB["h"], "r": 3.0})
    refs.append({"type": "rounded_rect", "id": "right_pcb", "x": RIGHT_PCB["x"], "y": RIGHT_PCB["y"], "w": RIGHT_PCB["w"], "h": RIGHT_PCB["h"], "r": 3.0})

    # Current split-case screw holes that pass through this paper layer.
    screw_holes = [(6.0, 6.0), (111.0, 6.0), (216.0, 6.0), (6.0, 60.0), (216.0, 60.0), (6.0, 114.0), (111.0, 114.0), (216.0, 114.0), (111.0, 60.0)]
    for x, y in screw_holes:
        if PAPER["x"] < x < PAPER["x"] + PAPER["w"] and PAPER["y"] < y < PAPER["y"] + PAPER["h"]:
            cuts.append({"type": "circle", "id": f"case_screw_{x:g}_{y:g}", "role": "case screw clearance", "x": x, "y": y, "d": SCREW_CUT_D})

    for board_name, board in layout["boards"].items():
        for c in board["components"]:
            center = global_center(board_name, c)
            ref = c["ref"]
            side = c.get("side", "front")
            role = c.get("role", "")
            if c["type"] == "mx_switch_socket":
                cuts.append({
                    "type": "rect",
                    "id": ref,
                    "role": f"MX switch body clearance: {role}",
                    **rect_from_center(center["x"], center["y"], MX_BODY_CUT, MX_BODY_CUT),
                })
                refs.append({
                    "type": "circle",
                    "id": f"{ref}_keycap",
                    "role": "22.5mm keycap envelope reference, not a cut",
                    "x": center["x"],
                    "y": center["y"],
                    "d": c["keycap_diameter"],
                })
                mapped = BUTTON_LABELS.get(ref, {"gamepad": ref, "role": role})
                button_labels.append({
                    "ref": ref,
                    "gamepad": mapped["gamepad"],
                    "role": mapped["role"],
                    "x": center["x"],
                    "y": center["y"],
                })
            elif ref == "OLED1":
                cuts.append({
                    "type": "rect",
                    "id": ref,
                    "role": "OLED module body clearance; visible display window is smaller",
                    **rect_from_center(center["x"], center["y"], OLED_CUT["w"], OLED_CUT["h"]),
                })
                refs.append({
                    "type": "rect",
                    "id": "OLED1_visible_window",
                    "role": "OLED visible display window reference, not a cut",
                    **rect_from_center(center["x"], center["y"], 24.0, 7.0),
                })
                labels.append((center["x"], center["y"] - 9.0, "OLED"))
            elif ref == "CN1":
                cuts.append({
                    "type": "rect",
                    "id": ref,
                    "role": "5Pin joystick connector body clearance",
                    **rect_from_center(center["x"], center["y"], CN1_CUT["w"], CN1_CUT["h"]),
                })
                labels.append((center["x"], center["y"] - 11.0, "CN1"))
            elif side == "back":
                body = c.get("body", {"w": 0, "h": 0})
                refs.append({
                    "type": "rect",
                    "id": ref,
                    "role": f"back-side component reference only: {role}",
                    **rect_from_center(center["x"], center["y"], body["w"], body["h"]),
                })
                labels.append((center["x"], center["y"] - body.get("h", 0) / 2 - 2.0, ref))

    return {"cuts": cuts, "refs": refs, "labels": labels, "button_labels": button_labels}


def svg_shape(shape, cls):
    if shape["type"] == "circle":
        return f'<circle class="{cls}" cx="{shape["x"]:.3f}" cy="{shape["y"]:.3f}" r="{shape["d"] / 2:.3f}"/>'
    if shape["type"] == "rect":
        return svg_rect(shape, cls)
    if shape["type"] == "rounded_rect":
        return f'<path class="{cls}" d="{rounded_rect_path(shape["x"], shape["y"], shape["w"], shape["h"], shape["r"])}"/>'
    raise ValueError(shape["type"])


def render_svg(a4=False):
    geom = build_geometry()
    if a4:
        page_w, page_h = 297.0, 210.0
        tx = (page_w - CASE["w"]) / 2
        ty = 20.0
        view_box = f"0 0 {page_w} {page_h}"
        pre = f'<g transform="translate({tx:.3f},{ty:.3f})">'
        post = "</g>"
    else:
        page_w, page_h = CASE["w"], CASE["h"]
        view_box = f"0 0 {page_w} {page_h}"
        pre = "<g>"
        post = "</g>"

    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{page_w}mm" height="{page_h}mm" viewBox="{view_box}">',
        "<style>",
        ".case{fill:none;stroke:#9aa4b2;stroke-width:0.25;stroke-dasharray:2 1}",
        ".paper{fill:#fff8d6;stroke:#d946ef;stroke-width:0.35}",
        ".pcb{fill:none;stroke:#64748b;stroke-width:0.25;stroke-dasharray:1.5 1}",
        ".cut{fill:rgba(239,68,68,0.13);stroke:#ef4444;stroke-width:0.28}",
        ".keycap{fill:none;stroke:#2563eb;stroke-width:0.22;stroke-dasharray:1 1}",
        ".backref{fill:rgba(248,113,113,0.10);stroke:#b91c1c;stroke-width:0.22;stroke-dasharray:1.5 1}",
        ".label{font-family:Arial, sans-serif;font-size:2.7px;fill:#0f172a}",
        ".small{font-family:Arial, sans-serif;font-size:2.3px;fill:#334155}",
        ".buttonLabel{font-family:Arial, sans-serif;font-weight:700;font-size:3.0px;fill:#111827}",
        ".buttonRole{font-family:Arial, sans-serif;font-size:1.9px;fill:#475569}",
        ".ruler{stroke:#334155;stroke-width:0.25}",
        "</style>",
    ]
    if a4:
        parts.append(svg_text(148.5, 10.0, "Background paper cut template - print at 100%, no scaling", "label"))
        parts.append('<line class="ruler" x1="30" y1="190" x2="80" y2="190"/>')
        parts.append(svg_text(55, 196, "50 mm check ruler", "small"))
    parts.append(pre)
    parts.append(f'<path class="case" d="{rounded_rect_path(0, 0, CASE["w"], CASE["h"], CASE["r"])}"/>')
    parts.append(f'<path class="paper" d="{rounded_rect_path(PAPER["x"], PAPER["y"], PAPER["w"], PAPER["h"], PAPER["r"])}"/>')
    for ref in geom["refs"]:
        if ref["id"] in ("left_pcb", "right_pcb"):
            parts.append(svg_shape(ref, "pcb"))
        elif ref["type"] == "circle":
            parts.append(svg_shape(ref, "keycap"))
        else:
            parts.append(svg_shape(ref, "backref"))
    for cut in geom["cuts"]:
        parts.append(svg_shape(cut, "cut"))
    seam_x = (LEFT_PCB["x"] + LEFT_PCB["w"] + RIGHT_PCB["x"]) / 2
    parts.append(f'<line class="pcb" x1="{seam_x:.3f}" y1="{PAPER["y"]:.3f}" x2="{seam_x:.3f}" y2="{PAPER["y"] + PAPER["h"]:.3f}"/>')
    parts.append(svg_text(seam_x, PAPER["y"] - 1.5, "PCB seam / 1mm gap", "small"))
    for x, y, text in geom["labels"]:
        parts.append(svg_text(x, y, text, "small"))
    for label in geom["button_labels"]:
        parts.append(svg_text(label["x"], label["y"] - 10.2, label["gamepad"], "buttonLabel"))
        parts.append(svg_text(label["x"], label["y"] + 12.7, label["role"], "buttonRole"))
    parts.append(post)
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def dxf_header():
    return ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]


def dxf_footer():
    return ["0", "ENDSEC", "0", "EOF"]


def dy(y):
    return CASE["h"] - y


def dxf_line(lines, layer, x1, y1, x2, y2):
    lines += ["0", "LINE", "8", layer, "10", f"{x1:.4f}", "20", f"{dy(y1):.4f}", "30", "0", "11", f"{x2:.4f}", "21", f"{dy(y2):.4f}", "31", "0"]


def dxf_circle(lines, layer, x, y, r):
    lines += ["0", "CIRCLE", "8", layer, "10", f"{x:.4f}", "20", f"{dy(y):.4f}", "30", "0", "40", f"{r:.4f}"]


def dxf_arc(lines, layer, cx, cy, r, start, end):
    # SVG/top-left angles are converted by mirroring Y. The visual shape remains correct.
    lines += ["0", "ARC", "8", layer, "10", f"{cx:.4f}", "20", f"{dy(cy):.4f}", "30", "0", "40", f"{r:.4f}", "50", f"{(-end) % 360:.4f}", "51", f"{(-start) % 360:.4f}"]


def dxf_rect(lines, layer, x, y, w, h):
    dxf_line(lines, layer, x, y, x + w, y)
    dxf_line(lines, layer, x + w, y, x + w, y + h)
    dxf_line(lines, layer, x + w, y + h, x, y + h)
    dxf_line(lines, layer, x, y + h, x, y)


def dxf_text(lines, layer, x, y, text, height=2.5, align="M"):
    lines += [
        "0", "TEXT",
        "8", layer,
        "10", f"{x:.4f}",
        "20", f"{dy(y):.4f}",
        "30", "0",
        "40", f"{height:.4f}",
        "1", text,
        "50", "0",
        "72", "1" if align == "M" else "0",
        "11", f"{x:.4f}",
        "21", f"{dy(y):.4f}",
        "31", "0",
        "73", "2" if align == "M" else "0",
    ]


def dxf_rounded_rect(lines, layer, x, y, w, h, r):
    dxf_line(lines, layer, x + r, y, x + w - r, y)
    dxf_line(lines, layer, x + w, y + r, x + w, y + h - r)
    dxf_line(lines, layer, x + w - r, y + h, x + r, y + h)
    dxf_line(lines, layer, x, y + h - r, x, y + r)
    dxf_arc(lines, layer, x + w - r, y + r, r, 270, 360)
    dxf_arc(lines, layer, x + w - r, y + h - r, r, 0, 90)
    dxf_arc(lines, layer, x + r, y + h - r, r, 90, 180)
    dxf_arc(lines, layer, x + r, y + r, r, 180, 270)


def render_dxf():
    geom = build_geometry()
    lines = dxf_header()
    dxf_rounded_rect(lines, "REFERENCE_CASE", 0, 0, CASE["w"], CASE["h"], CASE["r"])
    dxf_rounded_rect(lines, "OUTER_CUT", PAPER["x"], PAPER["y"], PAPER["w"], PAPER["h"], PAPER["r"])
    dxf_rounded_rect(lines, "REFERENCE_PCB", LEFT_PCB["x"], LEFT_PCB["y"], LEFT_PCB["w"], LEFT_PCB["h"], 3)
    dxf_rounded_rect(lines, "REFERENCE_PCB", RIGHT_PCB["x"], RIGHT_PCB["y"], RIGHT_PCB["w"], RIGHT_PCB["h"], 3)
    seam_x = (LEFT_PCB["x"] + LEFT_PCB["w"] + RIGHT_PCB["x"]) / 2
    dxf_line(lines, "REFERENCE_PCB", seam_x, PAPER["y"], seam_x, PAPER["y"] + PAPER["h"])
    for ref in geom["refs"]:
        if ref["id"] in ("left_pcb", "right_pcb"):
            continue
        if ref["type"] == "circle":
            dxf_circle(lines, "REFERENCE_KEYCAP", ref["x"], ref["y"], ref["d"] / 2)
        elif ref["type"] == "rect":
            dxf_rect(lines, "REFERENCE_BACKSIDE", ref["x"], ref["y"], ref["w"], ref["h"])
    for cut in geom["cuts"]:
        if cut["type"] == "circle":
            dxf_circle(lines, "PAPER_CUTOUT", cut["x"], cut["y"], cut["d"] / 2)
        elif cut["type"] == "rect":
            dxf_rect(lines, "PAPER_CUTOUT", cut["x"], cut["y"], cut["w"], cut["h"])
    for label in geom["button_labels"]:
        dxf_text(lines, "PRINT_LABEL", label["x"], label["y"] - 10.2, label["gamepad"], 2.6)
        dxf_text(lines, "REFERENCE_LABEL", label["x"], label["y"] + 12.7, label["role"], 1.8)
    lines += dxf_footer()
    return "\n".join(lines) + "\n"


def write_plan():
    geom = build_geometry()
    cut_rows = []
    for c in geom["cuts"]:
        if c["type"] == "circle":
            cut_rows.append(f'| {c["id"]} | circle | center ({c["x"]:.2f}, {c["y"]:.2f}) | D {c["d"]:.2f} | {c["role"]} |')
        else:
            cut_rows.append(f'| {c["id"]} | rectangle | x {c["x"]:.2f}, y {c["y"]:.2f} | {c["w"]:.2f} x {c["h"]:.2f} | {c["role"]} |')
    label_rows = []
    for item in geom["button_labels"]:
        label_rows.append(f'| {item["ref"]} | {item["role"]} | {item["gamepad"]} | center ({item["x"]:.2f}, {item["y"]:.2f}) |')
    return f"""# Background Paper Plan

This folder contains the background-paper template for the current split Hitbox case.

## Coordinate Basis

- Unit: mm.
- Case reference size: 222 x 120.
- Current split PCB boards: two 100 x 100 PCBs with a 1mm seam gap.
- Current acrylic draft places the left PCB at x=10, y=10 and the right PCB at x=111, y=10.
- PCB assembly envelope including the 1mm seam gap: x={PCB_ASSEMBLY["x"]:.1f}, y={PCB_ASSEMBLY["y"]:.1f}, w={PCB_ASSEMBLY["w"]:.1f}, h={PCB_ASSEMBLY["h"]:.1f}.
- Background paper outer contour: x={PAPER["x"]:.1f}, y={PAPER["y"]:.1f}, w={PAPER["w"]:.1f}, h={PAPER["h"]:.1f}, corner radius {PAPER["r"]:.1f}.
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
{chr(10).join(cut_rows)}

## Printed Button Labels

These labels are for the printed/background artwork. `PRINT_LABEL` in the DXF is not part of the cut geometry.

| Ref | Electrical/PCB role | Printed gamepad label | Position |
|---|---|---|---|
{chr(10).join(label_rows)}

## Notes

- MX switch holes use 17.0 x 17.0mm square clearance. This clears the 15.6 x 15.6mm switch body/frame while staying hidden under the 22.5mm keycap envelope.
- OLED cutout clears the module body. The visible display window is shown only as a reference in the SVG.
- CN1 cutout clears the 5Pin connector body. If the cable path conflicts with the final acrylic side wall, add an edge slot later in the acrylic layer, not in the paper unless installation requires it.
- FPC connectors and the RP2040-Zero are on the back side, so they are shown as dashed references and are not removed from the paper.
- Action-button labels use Xbox/common gamepad naming: `CROSS=A`, `CIRCLE=B`, `SQUARE=X`, `TRIANGLE=Y`, `L1=LB`, `R1=RB`, `L2=LT`, `R2=RT`.
- `SW6`/`SW16` are labeled `LS`/`RS` as provisional auxiliary labels. `SW5` and `SW15` are labeled `UP2-L`/`UP2-R` because their current schematic roles are duplicate/up-option buttons.
"""


def write_source():
    return {
        "units": "mm",
        "case": CASE,
        "left_pcb": LEFT_PCB,
        "right_pcb": RIGHT_PCB,
        "pcb_assembly": PCB_ASSEMBLY,
        "paper": PAPER,
        "paper_margin_around_pcb": PAPER_MARGIN,
        "assumptions": {
            "paper_position": "one continuous sheet above the two PCB boards, below the transparent top acrylic area in the current 222x120 acrylic draft",
            "front_side_components_cut": True,
            "back_side_components_cut": False,
            "mx_switch_cutout": f"{MX_BODY_CUT} x {MX_BODY_CUT} mm square",
            "screw_cutout_diameter": SCREW_CUT_D,
            "button_label_mapping": BUTTON_LABELS,
        },
        "geometry": build_geometry(),
    }


if __name__ == "__main__":
    layout = load_layout()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "background-paper-template.svg").write_text(render_svg(False), encoding="utf-8")
    (OUT / "background-paper-a4-1to1.svg").write_text(render_svg(True), encoding="utf-8")
    (OUT / "background-paper-cut.dxf").write_text(render_dxf(), encoding="utf-8")
    (OUT / "background-paper-plan.md").write_text(write_plan(), encoding="utf-8")
    (OUT / "background-paper-source.json").write_text(json.dumps(write_source(), indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote background paper files to {OUT}")
