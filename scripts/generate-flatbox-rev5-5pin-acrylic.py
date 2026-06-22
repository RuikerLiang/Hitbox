from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable


ROOT = Path(__file__).resolve().parents[1]
BASE_SCRIPT = ROOT / "scripts/generate-flatbox-rev5-acrylic.py"
EPRU = ROOT / "hardware/eda/flatbox-rev5-5pin-easyeda-2026-06-10/extracted/Flatbox-rev5-kicad.epru"
OUT_DIR = ROOT / "hardware/acrylic/flatbox-rev5-5pin"

MIL_PER_MM = 39.37007874015748
sys.dont_write_bytecode = True

# Side notch for the JST XH 1x5 right-angle connector and its cable.
CN1_NOTCH_W = 28.0
CN1_NOTCH_H = 22.0


spec = importlib.util.spec_from_file_location("rev5_acrylic_base", BASE_SCRIPT)
if spec is None or spec.loader is None:
    raise RuntimeError(f"Cannot load base generator: {BASE_SCRIPT}")
base = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = base
spec.loader.exec_module(base)


@dataclass(frozen=True)
class Notch:
    x: float
    y: float
    w: float
    h: float


@dataclass(frozen=True)
class ConnectorInfo:
    component_id: str
    footprint_id: str | None
    device_id: str | None
    raw_xy_mm: tuple[float, float]
    panel_xy_mm: tuple[float, float]
    angle_deg: float
    pad_nets: list[tuple[str, str]]
    device_title: str | None
    device_attrs: dict[str, Any]
    footprint_bbox_mm: tuple[float, float, float, float] | None
    panel_bbox_mm: tuple[float, float, float, float] | None
    notch: Notch


def iter_epru_records(path: Path) -> Iterable[tuple[str | None, dict[str, Any], dict[str, Any]]]:
    current_uuid: str | None = None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        if "||" not in line:
            continue
        head_text, data_text = line.split("||", 1)
        if data_text.endswith("|"):
            data_text = data_text[:-1]
        try:
            head = json.loads(head_text)
            data = json.loads(data_text) if data_text else {}
        except json.JSONDecodeError:
            continue
        if head.get("type") == "DOCHEAD":
            current_uuid = data.get("uuid")
        yield current_uuid, head, data


def number_from_attr(value: str | None) -> float | None:
    if not value:
        return None
    number = ""
    for ch in value:
        if ch.isdigit() or ch in ".-":
            number += ch
        elif number:
            break
    return float(number) if number else None


def footprint_bbox(path: Path, uuid: str | None) -> tuple[float, float, float, float] | None:
    if not uuid:
        return None
    xs: list[float] = []
    ys: list[float] = []
    for current_uuid, head, data in iter_epru_records(path):
        if current_uuid != uuid or head.get("type") != "POLY":
            continue
        path_data = data.get("path", [])
        values = [v for v in path_data if isinstance(v, (int, float))]
        xs.extend(float(v) / MIL_PER_MM for v in values[0::2])
        ys.extend(float(v) / MIL_PER_MM for v in values[1::2])
    if not xs or not ys:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def rotated_panel_bbox(
    center_raw_mm: tuple[float, float],
    angle_deg: float,
    local_bbox_mm: tuple[float, float, float, float] | None,
) -> tuple[float, float, float, float] | None:
    if local_bbox_mm is None:
        return None
    min_x, min_y, max_x, max_y = local_bbox_mm
    corners = [
        (min_x, min_y),
        (max_x, min_y),
        (max_x, max_y),
        (min_x, max_y),
    ]
    angle = math.radians(angle_deg)
    ca = math.cos(angle)
    sa = math.sin(angle)
    points: list[Any] = []
    for x, y in corners:
        raw_x = center_raw_mm[0] + x * ca - y * sa
        raw_y = center_raw_mm[1] + x * sa + y * ca
        points.append(base.to_panel_point(raw_x, raw_y))
    return (
        min(p.x for p in points),
        min(p.y for p in points),
        max(p.x for p in points),
        max(p.y for p in points),
    )


def find_cn1(path: Path) -> ConnectorInfo:
    components: dict[str, dict[str, Any]] = {}
    attrs_by_parent: dict[str, dict[str, Any]] = {}
    pad_nets_by_parent: dict[str, list[tuple[str, str]]] = {}
    meta_by_uuid: dict[str, dict[str, Any]] = {}

    for current_uuid, head, data in iter_epru_records(path):
        record_type = head.get("type")
        if record_type == "META" and current_uuid:
            meta_by_uuid[current_uuid] = data
        elif record_type == "COMPONENT":
            components[head["id"]] = data
        elif record_type == "ATTR":
            parent = data.get("parentId")
            key = data.get("key")
            if parent and key:
                attrs_by_parent.setdefault(parent, {})[key] = data.get("value")
        elif record_type == "PAD_NET":
            try:
                pad_id = json.loads(head.get("id", "[]"))
            except json.JSONDecodeError:
                continue
            if len(pad_id) >= 4:
                pad_nets_by_parent.setdefault(pad_id[1], []).append((str(pad_id[2]), data.get("padNet", "")))

    candidates: list[tuple[str, dict[str, Any], dict[str, Any]]] = []
    for component_id, component in components.items():
        attrs = attrs_by_parent.get(component_id, {})
        if attrs.get("Designator") == "CN1" and isinstance(component.get("x"), (int, float)):
            candidates.append((component_id, component, attrs))

    if not candidates:
        raise RuntimeError(f"CN1 was not found in {path}")

    # The schematic symbol also has CN1. The PCB component is on layer 1 with
    # negative board Y coordinates in this imported project.
    candidates.sort(
        key=lambda item: (
            item[1].get("layerId") != 1,
            not isinstance(item[1].get("y"), (int, float)) or item[1].get("y", 0) >= 0,
        )
    )
    component_id, component, attrs = candidates[0]

    raw_x_mm = float(component["x"]) / MIL_PER_MM
    raw_y_mm = float(component["y"]) / MIL_PER_MM
    center = base.to_panel_point(raw_x_mm, raw_y_mm)
    notch_y = max(base.CORNER_R + 2.0, min(center.y - CN1_NOTCH_H / 2.0, base.OUTER_H - base.CORNER_R - CN1_NOTCH_H - 2.0))
    footprint_id = attrs.get("Footprint")
    device_id = attrs.get("Device")
    device_meta = meta_by_uuid.get(device_id or "", {})
    device_attrs = device_meta.get("attributes", {})
    fbbox = footprint_bbox(path, footprint_id)
    pbbox = rotated_panel_bbox((raw_x_mm, raw_y_mm), float(component.get("angle", 0)), fbbox)

    return ConnectorInfo(
        component_id=component_id,
        footprint_id=footprint_id,
        device_id=device_id,
        raw_xy_mm=(raw_x_mm, raw_y_mm),
        panel_xy_mm=(center.x, center.y),
        angle_deg=float(component.get("angle", 0)),
        pad_nets=sorted(pad_nets_by_parent.get(component_id, []), key=lambda item: int(item[0]) if item[0].isdigit() else 999),
        device_title=device_meta.get("title"),
        device_attrs=device_attrs,
        footprint_bbox_mm=fbbox,
        panel_bbox_mm=pbbox,
        notch=Notch(0.0, notch_y, CN1_NOTCH_W, CN1_NOTCH_H),
    )


def add_outer_with_left_notch(dxf: Any, ox: float, oy: float, notch: Notch, layer: str) -> None:
    x = ox
    y = oy
    w = base.OUTER_W
    h = base.OUTER_H
    r = base.CORNER_R
    nx = ox + notch.x
    ny = oy + notch.y
    nw = notch.w
    nh = notch.h

    dxf.add_line(base.Pt(x + r, y), base.Pt(x + w - r, y), layer)
    dxf.add_arc(base.Pt(x + w - r, y + r), r, 270, 360, layer)
    dxf.add_line(base.Pt(x + w, y + r), base.Pt(x + w, y + h - r), layer)
    dxf.add_arc(base.Pt(x + w - r, y + h - r), r, 0, 90, layer)
    dxf.add_line(base.Pt(x + w - r, y + h), base.Pt(x + r, y + h), layer)
    dxf.add_arc(base.Pt(x + r, y + h - r), r, 90, 180, layer)
    dxf.add_line(base.Pt(x, y + h - r), base.Pt(x, ny + nh), layer)
    dxf.add_line(base.Pt(x, ny + nh), base.Pt(nx + nw, ny + nh), layer)
    dxf.add_line(base.Pt(nx + nw, ny + nh), base.Pt(nx + nw, ny), layer)
    dxf.add_line(base.Pt(nx + nw, ny), base.Pt(x, ny), layer)
    dxf.add_line(base.Pt(x, ny), base.Pt(x, y + r), layer)
    dxf.add_arc(base.Pt(x + r, y + r), r, 180, 270, layer)


def add_cn1_guides(dxf: Any, ox: float, oy: float, cn1: ConnectorInfo, layer: str) -> None:
    c = base.Pt(ox + cn1.panel_xy_mm[0], oy + cn1.panel_xy_mm[1])
    dxf.add_circle(c, 0.8, layer)
    if cn1.panel_bbox_mm:
        x1, y1, x2, y2 = cn1.panel_bbox_mm
        base.add_rounded_rect(dxf, ox + x1, oy + y1, x2 - x1, y2 - y1, 1.0, layer)


def add_layer_geometry_5pin(
    dxf: Any,
    name: str,
    ox: float,
    oy: float,
    geom: dict[str, list[Any]],
    kind: str,
    cn1: ConnectorInfo,
) -> None:
    cut = f"CUT_{name}"
    guide = f"GUIDE_{name}"
    add_outer_with_left_notch(dxf, ox, oy, cn1.notch, cut)
    dxf.add_text(base.Pt(ox, oy - 8), name)
    screws = base.shift(geom["screws"], ox, oy)
    for p in screws:
        dxf.add_circle(p, base.SCREW_HOLE_D / 2.0, cut)
    if kind in {"top", "art"}:
        for p in base.shift(geom["small_buttons"], ox, oy):
            dxf.add_circle(p, base.SMALL_BUTTON_HOLE_D / 2.0, cut)
        for p in base.shift(geom["big_buttons"], ox, oy):
            dxf.add_circle(p, base.BIG_BUTTON_HOLE_D / 2.0, cut)
        for p in base.shift(geom["aux_buttons"], ox, oy):
            base.add_rounded_slot(dxf, p, base.AUX_HOLE_W, base.AUX_HOLE_H, cut)
        for p in screws:
            dxf.add_circle(p, base.SCREW_COUNTERSINK_GUIDE_D / 2.0, guide)
        add_cn1_guides(dxf, ox, oy, cn1, guide)
    elif kind == "frame":
        for x, y, w, h in base.FRAME_CAVITIES:
            base.add_rounded_rect(dxf, ox + x, oy + y, w, h, 3.0, cut)
        for p in screws:
            dxf.add_circle(p, base.SCREW_COUNTERSINK_GUIDE_D / 2.0, guide)
        add_cn1_guides(dxf, ox, oy, cn1, guide)
    elif kind == "bottom":
        base.add_rounded_rect(dxf, ox + base.PCB_OFFSET_X, oy + base.PCB_OFFSET_Y, base.PCB_W, base.PCB_H, 3.0, guide)
        add_cn1_guides(dxf, ox, oy, cn1, guide)
    else:
        raise ValueError(kind)


def svg_outer_path(x: float, y: float, w: float, h: float, r: float, notch: Notch) -> str:
    nx = x + notch.x
    ny = y + notch.y
    nw = notch.w
    nh = notch.h
    return (
        f"M {x+r:.2f} {y:.2f} "
        f"H {x+w-r:.2f} A {r:.2f} {r:.2f} 0 0 1 {x+w:.2f} {y+r:.2f} "
        f"V {y+h-r:.2f} A {r:.2f} {r:.2f} 0 0 1 {x+w-r:.2f} {y+h:.2f} "
        f"H {x+r:.2f} A {r:.2f} {r:.2f} 0 0 1 {x:.2f} {y+h-r:.2f} "
        f"V {ny+nh:.2f} H {nx+nw:.2f} V {ny:.2f} H {x:.2f} "
        f"V {y+r:.2f} A {r:.2f} {r:.2f} 0 0 1 {x+r:.2f} {y:.2f} Z"
    )


def svg_circle(c: Any, r: float, stroke: str, fill: str = "none", width: float = 0.7) -> str:
    return f'<circle cx="{c.x:.2f}" cy="{c.y:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{width}"/>'


def make_svg(path: Path, geom: dict[str, list[Any]], cn1: ConnectorInfo) -> None:
    scale = 3.0
    pad = 24.0
    cols = 2
    rows = 3
    gap_x = 38.0
    gap_y = 34.0
    w = pad * 2 + cols * base.OUTER_W * scale + (cols - 1) * gap_x * scale
    h = pad * 2 + rows * (base.OUTER_H + 16.0) * scale + (rows - 1) * gap_y * scale

    def tr(p: Any, ox: float, oy: float) -> Any:
        return base.Pt((p.x + ox) * scale + pad, (p.y + oy) * scale + pad)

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
        '<style>text{font-family:Arial,sans-serif;font-size:13px;fill:#222}.cut{fill:none;stroke:#111;stroke-width:1.1}.guide{fill:none;stroke:#2b6cb0;stroke-width:.7;stroke-dasharray:5 4}.cn1{fill:none;stroke:#d9480f;stroke-width:1.2}</style>',
    ]
    scaled_notch = Notch(cn1.notch.x * scale, cn1.notch.y * scale, cn1.notch.w * scale, cn1.notch.h * scale)
    for i, (name, kind) in enumerate(layers):
        row, col = divmod(i, cols)
        ox = col * (base.OUTER_W + gap_x)
        oy = row * (base.OUTER_H + 16.0 + gap_y)
        x = ox * scale + pad
        y = oy * scale + pad
        parts.append(f'<text x="{x:.2f}" y="{y - 7:.2f}">{name}</text>')
        parts.append(f'<path class="cut" d="{svg_outer_path(x, y, base.OUTER_W*scale, base.OUTER_H*scale, base.CORNER_R*scale, scaled_notch)}"/>')
        for p0 in geom["screws"]:
            parts.append(svg_circle(tr(p0, ox, oy), base.SCREW_HOLE_D / 2.0 * scale, "#111"))
        if kind in {"top", "art"}:
            for p0 in geom["small_buttons"]:
                parts.append(svg_circle(tr(p0, ox, oy), base.SMALL_BUTTON_HOLE_D / 2.0 * scale, "#111"))
            for p0 in geom["big_buttons"]:
                parts.append(svg_circle(tr(p0, ox, oy), base.BIG_BUTTON_HOLE_D / 2.0 * scale, "#111"))
            for p0 in geom["aux_buttons"]:
                c = tr(p0, ox, oy)
                parts.append(f'<rect class="cut" x="{c.x-base.AUX_HOLE_W/2*scale:.2f}" y="{c.y-base.AUX_HOLE_H/2*scale:.2f}" width="{base.AUX_HOLE_W*scale:.2f}" height="{base.AUX_HOLE_H*scale:.2f}" rx="{base.AUX_HOLE_W/2*scale:.2f}"/>')
        elif kind == "frame":
            for x0, y0, w0, h0 in base.FRAME_CAVITIES:
                parts.append(f'<rect class="cut" x="{(ox+x0)*scale+pad:.2f}" y="{(oy+y0)*scale+pad:.2f}" width="{w0*scale:.2f}" height="{h0*scale:.2f}" rx="{3*scale:.2f}"/>')
        elif kind == "bottom":
            parts.append(f'<rect class="guide" x="{(ox+base.PCB_OFFSET_X)*scale+pad:.2f}" y="{(oy+base.PCB_OFFSET_Y)*scale+pad:.2f}" width="{base.PCB_W*scale:.2f}" height="{base.PCB_H*scale:.2f}" rx="{3*scale:.2f}"/>')
        c = tr(base.Pt(cn1.panel_xy_mm[0], cn1.panel_xy_mm[1]), ox, oy)
        parts.append(f'<rect class="cn1" x="{(ox+cn1.notch.x)*scale+pad:.2f}" y="{(oy+cn1.notch.y)*scale+pad:.2f}" width="{cn1.notch.w*scale:.2f}" height="{cn1.notch.h*scale:.2f}"/>')
        parts.append(svg_circle(c, 0.8 * scale, "#d9480f", "#d9480f", 0.7))
    parts.append("</svg>")
    path.write_text("\n".join(parts), encoding="utf-8")


def make_preview_png(path: Path, geom: dict[str, list[Any]], cn1: ConnectorInfo) -> None:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return

    scale = 3.0
    pad = 24
    cols = 2
    rows = 3
    gap_x = 38.0
    gap_y = 34.0
    width = int(pad * 2 + cols * base.OUTER_W * scale + (cols - 1) * gap_x * scale)
    height = int(pad * 2 + rows * (base.OUTER_H + 16.0) * scale + (rows - 1) * gap_y * scale)
    image = Image.new("RGB", (width, height), "#fbfaf7")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()

    def xy(p: Any, ox: float, oy: float) -> tuple[float, float]:
        return ((p.x + ox) * scale + pad, (p.y + oy) * scale + pad)

    def ellipse_center(c: tuple[float, float], r: float, outline: str, width: int = 2) -> None:
        draw.ellipse((c[0] - r, c[1] - r, c[0] + r, c[1] + r), outline=outline, width=width)

    layers = [
        ("L1 top clear", "top"),
        ("L2 art cover", "art"),
        ("L3 spacer frame", "frame"),
        ("L4 spacer frame", "frame"),
        ("L5 spacer frame", "frame"),
        ("L6 bottom", "bottom"),
    ]
    for i, (name, kind) in enumerate(layers):
        row, col = divmod(i, cols)
        ox = col * (base.OUTER_W + gap_x)
        oy = row * (base.OUTER_H + 16.0 + gap_y)
        x = ox * scale + pad
        y = oy * scale + pad
        draw.text((x, y - 15), name, fill="#222", font=font)
        draw.rounded_rectangle((x, y, x + base.OUTER_W * scale, y + base.OUTER_H * scale), radius=base.CORNER_R * scale, outline="#111", width=3)
        notch_rect = (
            (ox + cn1.notch.x) * scale + pad,
            (oy + cn1.notch.y) * scale + pad,
            (ox + cn1.notch.x + cn1.notch.w) * scale + pad,
            (oy + cn1.notch.y + cn1.notch.h) * scale + pad,
        )
        draw.line((notch_rect[0], notch_rect[1], notch_rect[0], notch_rect[3]), fill="#fbfaf7", width=6)
        draw.line((notch_rect[0], notch_rect[1], notch_rect[2], notch_rect[1]), fill="#d9480f", width=3)
        draw.line((notch_rect[2], notch_rect[1], notch_rect[2], notch_rect[3]), fill="#d9480f", width=3)
        draw.line((notch_rect[2], notch_rect[3], notch_rect[0], notch_rect[3]), fill="#d9480f", width=3)
        for p in geom["screws"]:
            ellipse_center(xy(p, ox, oy), base.SCREW_HOLE_D / 2.0 * scale, "#111")
        if kind in {"top", "art"}:
            for p in geom["small_buttons"]:
                ellipse_center(xy(p, ox, oy), base.SMALL_BUTTON_HOLE_D / 2.0 * scale, "#111")
            for p in geom["big_buttons"]:
                ellipse_center(xy(p, ox, oy), base.BIG_BUTTON_HOLE_D / 2.0 * scale, "#111")
            for p in geom["aux_buttons"]:
                cx, cy = xy(p, ox, oy)
                draw.rounded_rectangle(
                    (
                        cx - base.AUX_HOLE_W / 2.0 * scale,
                        cy - base.AUX_HOLE_H / 2.0 * scale,
                        cx + base.AUX_HOLE_W / 2.0 * scale,
                        cy + base.AUX_HOLE_H / 2.0 * scale,
                    ),
                    radius=base.AUX_HOLE_W / 2.0 * scale,
                    outline="#111",
                    width=2,
                )
        elif kind == "frame":
            for x0, y0, w0, h0 in base.FRAME_CAVITIES:
                draw.rounded_rectangle(
                    ((ox + x0) * scale + pad, (oy + y0) * scale + pad, (ox + x0 + w0) * scale + pad, (oy + y0 + h0) * scale + pad),
                    radius=3.0 * scale,
                    outline="#111",
                    width=2,
                )
        cn1_xy = xy(base.Pt(cn1.panel_xy_mm[0], cn1.panel_xy_mm[1]), ox, oy)
        ellipse_center(cn1_xy, 2.5, "#d9480f", 3)
    image.save(path)


def write_readme(path: Path, cn1: ConnectorInfo) -> None:
    attrs = cn1.device_attrs
    lines = [
        "# Flatbox Rev5 5pin Acrylic Draft",
        "",
        "This folder contains a first-pass acrylic stacked case draft for the modified Flatbox rev5 PCB with a left-side CN1 5pin connector.",
        "",
        "Generated files:",
        "",
        "- `flatbox-rev5-5pin-acrylic-v0.dxf`: six acrylic pieces arranged in one DXF.",
        "- `flatbox-rev5-5pin-acrylic-v0.svg`: browser-viewable vector preview.",
        "- `flatbox-rev5-5pin-acrylic-v0-preview.png`: rendered preview image.",
        "- `flatbox-rev5-5pin-acrylic-v0-manifest.json`: extracted coordinates and assumptions.",
        "",
        "CN1 details extracted from the EasyEDA Pro project:",
        "",
        f"- Component id: `{cn1.component_id}`",
        f"- Footprint id: `{cn1.footprint_id}`",
        f"- Device: `{cn1.device_title or ''}`",
        f"- Panel center: `{cn1.panel_xy_mm[0]:.3f}, {cn1.panel_xy_mm[1]:.3f} mm`",
        f"- Side notch: `x={cn1.notch.x:.3f}, y={cn1.notch.y:.3f}, w={cn1.notch.w:.3f}, h={cn1.notch.h:.3f} mm`",
        f"- Pin nets: `{', '.join(f'{pin}:{net}' for pin, net in cn1.pad_nets)}`",
        f"- Metadata body size: `{attrs.get('X-Length of Bottom Edge on Board (Spacing Line)', '')} x {attrs.get('Y-Width of Bottom Edge on Board', '')}`",
        f"- Metadata board height: `{attrs.get('Z-Height of the Board', '')}`",
        "",
        "Assumptions:",
        "",
        "- Outer plate size remains `218 x 126 mm`.",
        "- Button, aux, and screw holes are generated from the stock Flatbox rev5 Gerber.",
        "- All six layers include the left-edge CN1 notch, so the connector body and the 5pin cable are not trapped by the acrylic stack.",
        "- This is a v0 mechanical draft. Confirm the real connector direction, solder side, cable bend radius, spacer height, and screw hardware before cutting finished acrylic.",
        "",
        "Regenerate:",
        "",
        "```powershell",
        "& 'C:\\Users\\MR\\.cache\\codex-runtimes\\codex-primary-runtime\\dependencies\\python\\python.exe' scripts\\generate-flatbox-rev5-5pin-acrylic.py",
        "```",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    geom = base.rev5_geometry()
    cn1 = find_cn1(EPRU)

    layers = [
        ("L1_TOP_CLEAR", "top"),
        ("L2_ART_COVER", "art"),
        ("L3_SPACER_FRAME", "frame"),
        ("L4_SPACER_FRAME", "frame"),
        ("L5_SPACER_FRAME", "frame"),
        ("L6_BOTTOM", "bottom"),
    ]
    dxf = base.Dxf()
    gap_x = 38.0
    gap_y = 34.0
    for i, (name, kind) in enumerate(layers):
        row, col = divmod(i, 2)
        ox = col * (base.OUTER_W + gap_x)
        oy = row * (base.OUTER_H + 18.0 + gap_y)
        add_layer_geometry_5pin(dxf, name, ox, oy, geom, kind, cn1)

    dxf_path = OUT_DIR / "flatbox-rev5-5pin-acrylic-v0.dxf"
    svg_path = OUT_DIR / "flatbox-rev5-5pin-acrylic-v0.svg"
    png_path = OUT_DIR / "flatbox-rev5-5pin-acrylic-v0-preview.png"
    manifest_path = OUT_DIR / "flatbox-rev5-5pin-acrylic-v0-manifest.json"

    dxf.save(dxf_path)
    make_svg(svg_path, geom, cn1)
    make_preview_png(png_path, geom, cn1)

    manifest = {
        "units": "mm",
        "outer_size": [base.OUTER_W, base.OUTER_H],
        "pcb_size": [base.PCB_W, base.PCB_H],
        "pcb_offset": [base.PCB_OFFSET_X, base.PCB_OFFSET_Y],
        "source": {
            "easyeda_project": "hardware/eda/flatbox-rev5-5pin-easyeda-2026-06-10/ProPrj_Flatbox-rev5-kicad_2026-06-10.epro2",
            "epru": "hardware/eda/flatbox-rev5-5pin-easyeda-2026-06-10/extracted/Flatbox-rev5-kicad.epru",
            "stock_rev5_gerber": str(base.GERBER_ZIP.relative_to(ROOT)),
        },
        "assumptions": {
            "small_button_hole_diameter": base.SMALL_BUTTON_HOLE_D,
            "big_button_hole_diameter": base.BIG_BUTTON_HOLE_D,
            "aux_hole_size": [base.AUX_HOLE_W, base.AUX_HOLE_H],
            "screw_hole_diameter": base.SCREW_HOLE_D,
            "cn1_notch_size": [CN1_NOTCH_W, CN1_NOTCH_H],
        },
        "cn1": {
            "component_id": cn1.component_id,
            "footprint_id": cn1.footprint_id,
            "device_id": cn1.device_id,
            "device_title": cn1.device_title,
            "raw_xy": [round(cn1.raw_xy_mm[0], 3), round(cn1.raw_xy_mm[1], 3)],
            "panel_xy": [round(cn1.panel_xy_mm[0], 3), round(cn1.panel_xy_mm[1], 3)],
            "angle_deg": cn1.angle_deg,
            "pad_nets": cn1.pad_nets,
            "footprint_bbox": [round(v, 3) for v in cn1.footprint_bbox_mm] if cn1.footprint_bbox_mm else None,
            "panel_bbox": [round(v, 3) for v in cn1.panel_bbox_mm] if cn1.panel_bbox_mm else None,
            "notch": {
                "x": round(cn1.notch.x, 3),
                "y": round(cn1.notch.y, 3),
                "w": round(cn1.notch.w, 3),
                "h": round(cn1.notch.h, 3),
            },
            "metadata": {
                "manufacturer_part": cn1.device_attrs.get("Manufacturer Part"),
                "supplier_part": cn1.device_attrs.get("Supplier Part"),
                "pitch": cn1.device_attrs.get("Pitch"),
                "mounting_type": cn1.device_attrs.get("Mounting Type"),
                "body_x": cn1.device_attrs.get("X-Length of Bottom Edge on Board (Spacing Line)"),
                "body_y": cn1.device_attrs.get("Y-Width of Bottom Edge on Board"),
                "board_height": cn1.device_attrs.get("Z-Height of the Board"),
            },
        },
        "points": {
            name: [[round(p.x, 3), round(p.y, 3)] for p in pts]
            for name, pts in geom.items()
        },
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    write_readme(OUT_DIR / "README.md", cn1)

    print(dxf_path)
    print(svg_path)
    print(png_path if png_path.exists() else "preview_png_skipped")
    print(manifest_path)


if __name__ == "__main__":
    main()
