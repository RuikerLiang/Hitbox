from __future__ import annotations

import json
import math
import re
import zipfile
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GERBER_ZIP = ROOT / "external/flatbox/hardware-rev5/pcb/Flatbox-rev5-gerber.zip"
OUT_DIR = ROOT / "hardware/acrylic/flatbox-rev5"


OUTER_W = 218.0
OUTER_H = 126.0
PCB_W = 210.0
PCB_H = 120.0
PCB_OFFSET_X = (OUTER_W - PCB_W) / 2.0
PCB_OFFSET_Y = (OUTER_H - PCB_H) / 2.0

CORNER_R = 8.0
SCREW_HOLE_D = 3.2
SCREW_COUNTERSINK_GUIDE_D = 6.4
SMALL_BUTTON_HOLE_D = 24.0
BIG_BUTTON_HOLE_D = 30.0
AUX_HOLE_W = 7.2
AUX_HOLE_H = 7.2
FRAME_CAVITIES = [
    # Keep outer borders and a center rib around the middle screw.
    (18.0, 22.0, 72.0, 88.0),
    (110.0, 22.0, 90.0, 88.0),
]


@dataclass(frozen=True)
class Pt:
    x: float
    y: float


def read_zip_text(name: str) -> str:
    with zipfile.ZipFile(GERBER_ZIP) as zf:
        return zf.read(name).decode("utf-8", errors="ignore")


def parse_excellon(text: str) -> tuple[dict[str, float], list[tuple[str, float, float, float]]]:
    tools: dict[str, float] = {}
    current: str | None = None
    hits: list[tuple[str, float, float, float]] = []
    curx: float | None = None
    cury: float | None = None
    for line in text.splitlines():
        line = line.strip()
        match = re.match(r"T(\d+)C([0-9.]+)", line, re.I)
        if match:
            tools["T" + match.group(1).zfill(2)] = float(match.group(2))
            continue
        match = re.match(r"T(\d+)\b", line, re.I)
        if match:
            current = "T" + match.group(1).zfill(2)
            continue
        mx = re.search(r"X([+-]?[0-9.]+)", line, re.I)
        my = re.search(r"Y([+-]?[0-9.]+)", line, re.I)
        if mx:
            curx = float(mx.group(1))
        if my:
            cury = float(my.group(1))
        if current and (mx or my) and curx is not None and cury is not None:
            hits.append((current, curx, cury, tools[current]))
    return tools, hits


def to_panel_point(raw_x: float, raw_y: float) -> Pt:
    # Gerber board outline is x=40..250, y=-150..-30.
    # Convert to PCB local 0..210 / 0..120, then add acrylic case margin.
    local_x = raw_x - 40.0
    local_y = -raw_y - 30.0
    return Pt(local_x + PCB_OFFSET_X, local_y + PCB_OFFSET_Y)


def grouped_aux_centers(pth_t02_points: list[Pt]) -> list[Pt]:
    # Tact switch pins appear as 2 x 2 pin groups. Group by nearby x center.
    xs = sorted(set(round(p.x, 3) for p in pth_t02_points))
    groups: list[list[float]] = []
    for x in xs:
        if not groups or x - groups[-1][-1] >= 5.4:
            groups.append([x])
        else:
            groups[-1].append(x)
    centers: list[Pt] = []
    for group in groups:
        points = [p for p in pth_t02_points if round(p.x, 3) in group]
        if len(points) >= 2:
            centers.append(Pt(sum(p.x for p in points) / len(points), sum(p.y for p in points) / len(points)))
    return centers


def rev5_geometry() -> dict[str, list[Pt]]:
    _, npth = parse_excellon(read_zip_text("Flatbox-rev5-NPTH.drl"))
    _, pth = parse_excellon(read_zip_text("Flatbox-rev5-PTH.drl"))
    npth_by_tool: dict[str, list[Pt]] = {}
    pth_by_tool: dict[str, list[Pt]] = {}
    for tool, x, y, _dia in npth:
        npth_by_tool.setdefault(tool, []).append(to_panel_point(x, y))
    for tool, x, y, _dia in pth:
        pth_by_tool.setdefault(tool, []).append(to_panel_point(x, y))

    switch_centers = npth_by_tool["T03"]
    # The thumb/up button is the low-center larger cap in the rev5 layout.
    big_button = max(switch_centers, key=lambda p: (p.y, -p.x))
    small_buttons = [p for p in switch_centers if p != big_button]
    aux_centers = grouped_aux_centers(pth_by_tool["T02"])
    screw_centers = npth_by_tool["T04"]

    return {
        "small_buttons": small_buttons,
        "big_buttons": [big_button],
        "aux_buttons": aux_centers,
        "screws": screw_centers,
    }


class Dxf:
    def __init__(self) -> None:
        self.entities: list[str] = []

    def add_line(self, p1: Pt, p2: Pt, layer: str) -> None:
        self.entities.append(
            f"0\nLINE\n8\n{layer}\n10\n{p1.x:.4f}\n20\n{p1.y:.4f}\n30\n0\n"
            f"11\n{p2.x:.4f}\n21\n{p2.y:.4f}\n31\n0\n"
        )

    def add_circle(self, c: Pt, r: float, layer: str) -> None:
        self.entities.append(f"0\nCIRCLE\n8\n{layer}\n10\n{c.x:.4f}\n20\n{c.y:.4f}\n30\n0\n40\n{r:.4f}\n")

    def add_arc(self, c: Pt, r: float, a1: float, a2: float, layer: str) -> None:
        self.entities.append(
            f"0\nARC\n8\n{layer}\n10\n{c.x:.4f}\n20\n{c.y:.4f}\n30\n0\n40\n{r:.4f}\n"
            f"50\n{a1:.4f}\n51\n{a2:.4f}\n"
        )

    def add_text(self, p: Pt, text: str, layer: str = "ANNOTATION", size: float = 4.0) -> None:
        self.entities.append(
            f"0\nTEXT\n8\n{layer}\n10\n{p.x:.4f}\n20\n{p.y:.4f}\n30\n0\n40\n{size:.4f}\n1\n{text}\n"
        )

    def save(self, path: Path) -> None:
        path.write_text("0\nSECTION\n2\nENTITIES\n" + "".join(self.entities) + "0\nENDSEC\n0\nEOF\n", encoding="ascii")


def shift(points: list[Pt], dx: float, dy: float) -> list[Pt]:
    return [Pt(p.x + dx, p.y + dy) for p in points]


def add_rounded_rect(dxf: Dxf, x: float, y: float, w: float, h: float, r: float, layer: str) -> None:
    dxf.add_line(Pt(x + r, y), Pt(x + w - r, y), layer)
    dxf.add_line(Pt(x + w, y + r), Pt(x + w, y + h - r), layer)
    dxf.add_line(Pt(x + w - r, y + h), Pt(x + r, y + h), layer)
    dxf.add_line(Pt(x, y + h - r), Pt(x, y + r), layer)
    dxf.add_arc(Pt(x + w - r, y + r), r, 270, 360, layer)
    dxf.add_arc(Pt(x + w - r, y + h - r), r, 0, 90, layer)
    dxf.add_arc(Pt(x + r, y + h - r), r, 90, 180, layer)
    dxf.add_arc(Pt(x + r, y + r), r, 180, 270, layer)


def add_rounded_slot(dxf: Dxf, c: Pt, w: float, h: float, layer: str) -> None:
    x = c.x - w / 2.0
    y = c.y - h / 2.0
    r = min(w, h) / 2.0
    add_rounded_rect(dxf, x, y, w, h, r, layer)


def add_layer_geometry(dxf: Dxf, name: str, ox: float, oy: float, geom: dict[str, list[Pt]], kind: str) -> None:
    cut = f"CUT_{name}"
    guide = f"GUIDE_{name}"
    add_rounded_rect(dxf, ox, oy, OUTER_W, OUTER_H, CORNER_R, cut)
    dxf.add_text(Pt(ox, oy - 8), name)
    screws = shift(geom["screws"], ox, oy)
    for p in screws:
        dxf.add_circle(p, SCREW_HOLE_D / 2.0, cut)
    if kind in {"top", "art"}:
        for p in shift(geom["small_buttons"], ox, oy):
            dxf.add_circle(p, SMALL_BUTTON_HOLE_D / 2.0, cut)
        for p in shift(geom["big_buttons"], ox, oy):
            dxf.add_circle(p, BIG_BUTTON_HOLE_D / 2.0, cut)
        for p in shift(geom["aux_buttons"], ox, oy):
            add_rounded_slot(dxf, p, AUX_HOLE_W, AUX_HOLE_H, cut)
        for p in screws:
            dxf.add_circle(p, SCREW_COUNTERSINK_GUIDE_D / 2.0, guide)
    elif kind == "frame":
        # Clearance frame for the underside of PCB/components. Two cavities keep
        # the center screw rib connected to the outer border.
        for x, y, w, h in FRAME_CAVITIES:
            add_rounded_rect(dxf, ox + x, oy + y, w, h, 3.0, cut)
        for p in screws:
            dxf.add_circle(p, SCREW_COUNTERSINK_GUIDE_D / 2.0, guide)
    elif kind == "bottom":
        # Bottom plate is solid except screw holes. Add board outline as guide.
        add_rounded_rect(dxf, ox + PCB_OFFSET_X, oy + PCB_OFFSET_Y, PCB_W, PCB_H, 3.0, guide)
    else:
        raise ValueError(kind)


def svg_circle(c: Pt, r: float, stroke: str, fill: str = "none", width: float = 0.7) -> str:
    return f'<circle cx="{c.x:.2f}" cy="{c.y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def make_svg(path: Path, geom: dict[str, list[Pt]]) -> None:
    scale = 3.0
    pad = 24.0
    cols = 2
    rows = 3
    gap_x = 38.0
    gap_y = 34.0
    w = pad * 2 + cols * OUTER_W * scale + (cols - 1) * gap_x * scale
    h = pad * 2 + rows * (OUTER_H + 16.0) * scale + (rows - 1) * gap_y * scale

    def tr(p: Pt, ox: float, oy: float) -> Pt:
        return Pt((p.x + ox) * scale + pad, (p.y + oy) * scale + pad)

    layers = [
        ("L1 top clear", "top"),
        ("L2 art cover", "art"),
        ("L3 spacer frame", "frame"),
        ("L4 spacer frame", "frame"),
        ("L5 spacer frame", "frame"),
        ("L6 bottom", "bottom"),
    ]
    parts: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}">',
        '<rect width="100%" height="100%" fill="#fbfaf7"/>',
        '<style>text{font-family:Arial,sans-serif;font-size:13px;fill:#222}.cut{fill:none;stroke:#111;stroke-width:1.1}.guide{fill:none;stroke:#2b6cb0;stroke-width:.7;stroke-dasharray:5 4}</style>',
    ]
    for i, (name, kind) in enumerate(layers):
        row, col = divmod(i, cols)
        ox = col * (OUTER_W + gap_x)
        oy = row * (OUTER_H + 16.0 + gap_y)
        x = ox * scale + pad
        y = oy * scale + pad
        parts.append(f'<text x="{x:.2f}" y="{y - 7:.2f}">{name}</text>')
        parts.append(f'<rect class="cut" x="{x:.2f}" y="{y:.2f}" width="{OUTER_W*scale:.2f}" height="{OUTER_H*scale:.2f}" rx="{CORNER_R*scale:.2f}"/>')
        for p0 in geom["screws"]:
            parts.append(svg_circle(tr(p0, ox, oy), SCREW_HOLE_D / 2.0 * scale, "#111"))
        if kind in {"top", "art"}:
            for p0 in geom["small_buttons"]:
                parts.append(svg_circle(tr(p0, ox, oy), SMALL_BUTTON_HOLE_D / 2.0 * scale, "#111"))
            for p0 in geom["big_buttons"]:
                parts.append(svg_circle(tr(p0, ox, oy), BIG_BUTTON_HOLE_D / 2.0 * scale, "#111"))
            for p0 in geom["aux_buttons"]:
                c = tr(p0, ox, oy)
                parts.append(f'<rect class="cut" x="{c.x-AUX_HOLE_W/2*scale:.2f}" y="{c.y-AUX_HOLE_H/2*scale:.2f}" width="{AUX_HOLE_W*scale:.2f}" height="{AUX_HOLE_H*scale:.2f}" rx="{AUX_HOLE_W/2*scale:.2f}"/>')
        elif kind == "frame":
            for x, y, w, h in FRAME_CAVITIES:
                parts.append(f'<rect class="cut" x="{(ox+x)*scale+pad:.2f}" y="{(oy+y)*scale+pad:.2f}" width="{w*scale:.2f}" height="{h*scale:.2f}" rx="{3*scale:.2f}"/>')
        elif kind == "bottom":
            parts.append(f'<rect class="guide" x="{(ox+PCB_OFFSET_X)*scale+pad:.2f}" y="{(oy+PCB_OFFSET_Y)*scale+pad:.2f}" width="{PCB_W*scale:.2f}" height="{PCB_H*scale:.2f}" rx="{3*scale:.2f}"/>')
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    geom = rev5_geometry()

    layers = [
        ("L1_TOP_CLEAR", "top"),
        ("L2_ART_COVER", "art"),
        ("L3_SPACER_FRAME", "frame"),
        ("L4_SPACER_FRAME", "frame"),
        ("L5_SPACER_FRAME", "frame"),
        ("L6_BOTTOM", "bottom"),
    ]
    dxf = Dxf()
    gap_x = 38.0
    gap_y = 34.0
    for i, (name, kind) in enumerate(layers):
        row, col = divmod(i, 2)
        ox = col * (OUTER_W + gap_x)
        oy = row * (OUTER_H + 18.0 + gap_y)
        add_layer_geometry(dxf, name, ox, oy, geom, kind)
    dxf_path = OUT_DIR / "flatbox-rev5-acrylic-v0.dxf"
    dxf.save(dxf_path)

    svg_path = OUT_DIR / "flatbox-rev5-acrylic-v0.svg"
    make_svg(svg_path, geom)

    manifest = {
        "units": "mm",
        "outer_size": [OUTER_W, OUTER_H],
        "pcb_size": [PCB_W, PCB_H],
        "pcb_offset": [PCB_OFFSET_X, PCB_OFFSET_Y],
        "assumptions": {
            "small_button_hole_diameter": SMALL_BUTTON_HOLE_D,
            "big_button_hole_diameter": BIG_BUTTON_HOLE_D,
            "aux_hole_size": [AUX_HOLE_W, AUX_HOLE_H],
            "screw_hole_diameter": SCREW_HOLE_D,
            "generated_from": str(GERBER_ZIP.relative_to(ROOT)),
        },
        "points": {
            name: [[round(p.x, 3), round(p.y, 3)] for p in pts]
            for name, pts in geom.items()
        },
    }
    (OUT_DIR / "flatbox-rev5-acrylic-v0-manifest.json").write_text(
        json.dumps(manifest, indent=2),
        encoding="utf-8",
    )
    print(dxf_path)
    print(svg_path)


if __name__ == "__main__":
    main()
