from __future__ import annotations

import json
import math
import re
import sys
from functools import lru_cache
from pathlib import Path

import FreeCAD as App
import Part


MIL_TO_MM = 0.0254
DRILL_MODEL_MIN_DIAMETER = 0.8

PROJECT_ROOT = Path(__file__).resolve().parents[3]
GERBER_DIRS = {
    "left": PROJECT_ROOT / "pcb" / "gerber" / "hitbox-left-100x100-gerber",
    "right": PROJECT_ROOT / "pcb" / "gerber" / "hitbox-right-100x100-gerber",
}
RP2040_ZERO_STEP = PROJECT_ROOT / "docs" / "component-models" / "step" / "RP2040_Zero.stp"
OLED_GENERIC_STEP = PROJECT_ROOT / "docs" / "component-models" / "step" / "SSD1306_OLED-0.91-128x32.step"


CASE_WIDTH = 222.0
CASE_HEIGHT = 120.0
CASE_RADIUS = 6.0
PCB_WIDTH = 100.0
PCB_HEIGHT = 100.0
PCB_RADIUS = 3.0
PCB_THICKNESS = 1.6
PCB_MARGIN_X = 10.0
PCB_MARGIN_Y = 10.0
PCB_SEAM_GAP = 1.0
PCB_Z = 6.0
ASSEMBLY_ORIENTATION = "mirror_y"
SEALED_BOTTOM_THICKNESS = 1.0
PCB_POCKET_CLEARANCE = 0.30
FPC_CABLE_CHANNEL_WIDTH = 30.0
FPC_CABLE_CHANNEL_HEIGHT = 24.0
RP2040_ZERO_EMBED_DEPTH = PCB_THICKNESS
RP2040_ZERO_TOTAL_STEP_HEIGHT = 5.341
MX_SWITCH_BELOW_PCB_DEPTH = 3.20
MX_SWITCH_TOP_Z = PCB_Z + PCB_THICKNESS + 14.75
KEYCAP_CLEARANCE_DIAMETER = 22.5
KEYCAP_CLEARANCE_HEIGHT = 2.0
KEYCAP_CLEARANCE_GAP = 0.30
KEYCAP_CLEARANCE_Z = MX_SWITCH_TOP_Z + KEYCAP_CLEARANCE_GAP
TOP_PLATE_START_Z = 1.0 + 5.0 + PCB_THICKNESS + 4.0
TOP_ROUND_KEY_PLATE_THICKNESS = round(KEYCAP_CLEARANCE_Z - TOP_PLATE_START_Z, 2)


LAYERS = [
    ("L1_bottom_screw_plate_1mm", 1.0, "#d1d5db", 68),
    ("L2_L3_back_component_switch_clearance_5mm", 5.0, "#fde68a", 62),
    ("L4_pcb_height_side_rails_1_6mm", 1.6, "#e9d5ff", 66),
    ("L5_square_key_oled_plate_4mm", 4.0, "#93c5fd", 58),
    ("L6_top_round_key_plate_11_05mm", TOP_ROUND_KEY_PLATE_THICKNESS, "#bfdbfe", 55),
]


SWITCH_REFS = {
    "SW1",
    "SW2",
    "SW3",
    "SW4",
    "SW5",
    "SW6",
    "SW7",
    "SW8",
    "SW9",
    "SW10",
    "SW11",
    "SW12",
    "SW13",
    "SW14",
    "SW15",
    "SW16",
}


COMPONENT_ENVELOPES = {
    "SW": {
        # MX-compatible switch body. The current FreeCAD model uses a parametric
        # body/stem/pin representation; these dimensions remain as cutout refs.
        "mx_top_body": (15.6, 15.6, 10.4),
        "socket_back_body": (10.90, 5.88, 3.05),
        "socket_back_offset": (0.635, 3.81),
        "square_cut": (16.6, 16.6),
        "round_cut": 23.0,
    },
    "OLED1": {
        "body": (38.0, 12.0, 2.6),
        "display": (24.0, 7.0),
        "active_area": (22.384, 5.584),
        "glass": (26.0, 8.0, 0.7),
        "pin_row_origin": (-14.0, 0.0),
        "pin_pitch": 2.54,
        "origin_offset": (14.0, 0.0),
    },
    # CN1 is intentionally ignored in this no-joystick case: the 5Pin connector is not mounted.
    "J1": {"body": (5.0, 8.5, 2.2), "clearance": (10.0, 14.0)},
    "FPC1": {"body": (5.0, 8.5, 2.2), "clearance": (10.0, 14.0)},
    "U1": {"body": (24.724, 18.017, 5.341), "clearance": (31.0, 25.0), "usb": (8.0, 10.0, 4.16)},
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


def component_xy(board_side: str, component: dict) -> tuple[float, float]:
    x = mil_x(component["x"])
    y = mil_y(component["y"])
    if board_side == "left":
        return PCB_MARGIN_X + x, PCB_MARGIN_Y + y
    return PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP + x, PCB_MARGIN_Y + y


def board_origin(board_side: str) -> tuple[float, float]:
    if board_side == "left":
        return PCB_MARGIN_X, PCB_MARGIN_Y
    return PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP, PCB_MARGIN_Y


def make_rounded_rect_face(width: float, height: float, radius: float) -> Part.Face:
    radius = min(radius, width / 2.0, height / 2.0)
    z_axis = App.Vector(0, 0, 1)
    edges = [
        Part.makeLine(App.Vector(radius, 0, 0), App.Vector(width - radius, 0, 0)),
        Part.makeCircle(radius, App.Vector(width - radius, radius, 0), z_axis, 270, 360),
        Part.makeLine(App.Vector(width, radius, 0), App.Vector(width, height - radius, 0)),
        Part.makeCircle(radius, App.Vector(width - radius, height - radius, 0), z_axis, 0, 90),
        Part.makeLine(App.Vector(width - radius, height, 0), App.Vector(radius, height, 0)),
        Part.makeCircle(radius, App.Vector(radius, height - radius, 0), z_axis, 90, 180),
        Part.makeLine(App.Vector(0, height - radius, 0), App.Vector(0, radius, 0)),
        Part.makeCircle(radius, App.Vector(radius, radius, 0), z_axis, 180, 270),
    ]
    return Part.Face(Part.Wire(edges))


def set_view(obj, color_hex: str, transparency: int) -> None:
    try:
        color_hex = color_hex.lstrip("#")
        obj.ViewObject.ShapeColor = tuple(int(color_hex[i : i + 2], 16) / 255.0 for i in (0, 2, 4))
        obj.ViewObject.Transparency = transparency
    except Exception:
        pass


def orient_shape(shape: Part.Shape) -> Part.Shape:
    if ASSEMBLY_ORIENTATION != "mirror_y":
        return shape
    matrix = App.Matrix()
    matrix.A22 = -1.0
    matrix.A24 = CASE_HEIGHT
    return shape.transformGeometry(matrix)


def add_shape(doc, name: str, shape: Part.Shape, color: str, transparency: int = 0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = orient_shape(shape)
    obj.Label = name
    set_view(obj, color, transparency)
    return obj


def cut_round_hole(shape: Part.Shape, x: float, y: float, diameter: float, z: float, thickness: float) -> Part.Shape:
    cutter = Part.makeCylinder(
        diameter / 2.0,
        thickness + 2.0,
        App.Vector(x, y, z - 1.0),
        App.Vector(0, 0, 1),
    )
    return shape.cut(cutter)


def cut_rect(shape: Part.Shape, center_x: float, center_y: float, width: float, height: float, z: float, thickness: float) -> Part.Shape:
    cutter = Part.makeBox(
        width,
        height,
        thickness + 2.0,
        App.Vector(center_x - width / 2.0, center_y - height / 2.0, z - 1.0),
    )
    return shape.cut(cutter)


def add_box(doc, name: str, center_x: float, center_y: float, z: float, width: float, height: float, depth: float, color: str, transparency: int):
    shape = Part.makeBox(width, height, depth, App.Vector(center_x - width / 2.0, center_y - height / 2.0, z))
    return add_shape(doc, name, shape, color, transparency)


def add_cylinder(doc, name: str, center_x: float, center_y: float, z: float, diameter: float, height: float, color: str, transparency: int):
    shape = Part.makeCylinder(diameter / 2.0, height, App.Vector(center_x, center_y, z), App.Vector(0, 0, 1))
    return add_shape(doc, name, shape, color, transparency)


def local_box(center_x: float, center_y: float, z: float, width: float, height: float, depth: float) -> Part.Shape:
    return Part.makeBox(width, height, depth, App.Vector(center_x - width / 2.0, center_y - height / 2.0, z))


def local_cylinder(center_x: float, center_y: float, z: float, diameter: float, height: float) -> Part.Shape:
    return Part.makeCylinder(diameter / 2.0, height, App.Vector(center_x, center_y, z), App.Vector(0, 0, 1))


def place_local_shape(shape: Part.Shape, center_x: float, center_y: float, rotation_deg: float = 0.0) -> Part.Shape:
    placed = shape.copy()
    if rotation_deg:
        placed.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), rotation_deg)
    placed.translate(App.Vector(center_x, center_y, 0))
    return placed


def make_mx_switch_precise_shape(center_x: float, center_y: float, rotation_deg: float = 0.0) -> Part.Shape:
    """Parametric MX-compatible switch model aligned to the Kailh_socket_MX_optional footprint.

    The geometry is intentionally lightweight so sixteen switches remain usable
    in FreeCAD. It models the body tiers, cross stem, center post, side locating
    posts, and two metal switch legs instead of a single clearance block.
    """
    pcb_top = PCB_Z + PCB_THICKNESS
    shapes = [
        # Lower and upper plastic housings above the PCB/top plate area.
        local_box(0.0, 0.0, pcb_top, 15.60, 15.60, 5.20),
        local_box(0.0, 0.0, pcb_top + 5.20, 13.80, 13.80, 3.85),
        local_box(0.0, 0.0, pcb_top + 9.05, 8.00, 8.00, 1.35),
        # Plunger and MX cross stem.
        local_cylinder(0.0, 0.0, pcb_top + 10.40, 5.45, 1.15),
        local_box(0.0, 0.0, pcb_top + 11.55, 4.10, 1.30, 3.20),
        local_box(0.0, 0.0, pcb_top + 11.55, 1.30, 4.10, 3.20),
        # Through-PCB center post and side locating posts.
        local_cylinder(0.0, 0.0, PCB_Z - 3.00, 3.90, 3.05),
        local_cylinder(-5.08, 0.0, PCB_Z - 2.10, 1.65, 2.15),
        local_cylinder(5.08, 0.0, PCB_Z - 2.10, 1.65, 2.15),
        # Electrical pins matching the MX through-hole positions in the footprint.
        local_cylinder(2.54, -5.08, PCB_Z - 3.20, 1.05, 3.45),
        local_cylinder(-3.81, -2.54, PCB_Z - 3.20, 1.05, 3.45),
    ]
    return place_local_shape(Part.makeCompound(shapes), center_x, center_y, rotation_deg)


def make_kailh_mx_socket_precise_shape(center_x: float, center_y: float, rotation_deg: float = 0.0) -> Part.Shape:
    """Parametric Kailh CPG151101S11 hot-swap socket model.

    Dimensions are derived from the local Kailh/JLC datasheet and the imported
    Kailh_socket_MX_optional footprint: body 10.90 x 5.88 x 3.05 mm, body center
    offset (0.635, 3.81), and SMD pads at (-6.29, 5.08)/(7.56, 2.54).
    """
    socket_w, socket_h, socket_depth = COMPONENT_ENVELOPES["SW"]["socket_back_body"]
    offset_x, offset_y = COMPONENT_ENVELOPES["SW"]["socket_back_offset"]
    z0 = PCB_Z - socket_depth
    shapes = [
        # Main black plastic body from datasheet profile.
        local_box(offset_x, offset_y, z0, socket_w, socket_h, socket_depth),
        # Slightly raised contact pockets within the plastic body.
        local_box(-3.85, 5.08, z0 + 0.25, 2.80, 2.30, socket_depth - 0.50),
        local_box(5.10, 2.54, z0 + 0.25, 2.80, 2.30, socket_depth - 0.50),
        # Exposed solder/contact pads from the KiCad footprint.
        local_box(-6.29, 5.08, PCB_Z - 0.18, 2.55, 2.50, 0.18),
        local_box(7.56, 2.54, PCB_Z - 0.18, 2.55, 2.50, 0.18),
        # Contact mouth references where the switch legs enter the socket.
        local_cylinder(-3.81, -2.54, z0 + 0.15, 1.35, socket_depth - 0.30),
        local_cylinder(2.54, -5.08, z0 + 0.15, 1.35, socket_depth - 0.30),
    ]
    return place_local_shape(Part.makeCompound(shapes), center_x, center_y, rotation_deg)


def make_oled_precise_shapes(center_x: float, center_y: float, rotation_deg: float = 0.0) -> list[tuple[str, Part.Shape, str, int]]:
    """Parametric HS91L02W2C01 / 0.91in 128x32 I2C OLED module model.

    The local C5248081 datasheet gives PCB size 38 x 12 x 2.6 mm and active
    area 22.384 x 5.584 mm. The downloaded generic STEP is kept as a reference,
    but it reads back as 40.5 mm long, so this assembly uses the datasheet-sized
    model for the actual enclosure fit check.
    """
    data = COMPONENT_ENVELOPES["OLED1"]
    width, height, total_depth = data["body"]
    active_w, active_h = data["active_area"]
    glass_w, glass_h, glass_depth = data["glass"]
    pin_x, pin_y = data["pin_row_origin"]
    pin_pitch = data["pin_pitch"]
    z0 = 11.6
    pcb_depth = 1.0
    active_depth = 0.08
    pin_pad_depth = 0.12

    def placed(shape: Part.Shape) -> Part.Shape:
        return place_local_shape(shape, center_x, center_y, rotation_deg)

    pcb_shape = local_box(0.0, 0.0, z0, width, height, pcb_depth)
    glass_shape = local_box(0.0, 0.0, z0 + pcb_depth, glass_w, glass_h, glass_depth)
    active_shape = local_box(0.0, 0.0, z0 + pcb_depth + glass_depth + 0.01, active_w, active_h, active_depth)
    pad_shapes = []
    for index in range(4):
        y = pin_y + (index - 1.5) * pin_pitch
        pad_shapes.append(local_cylinder(pin_x, y, z0 + pcb_depth + 0.02, 1.55, pin_pad_depth))
        pad_shapes.append(local_cylinder(pin_x, y, z0 - 0.15, 0.75, pcb_depth + 0.30))

    return [
        ("pcb_38x12x2_6_precise_model", placed(pcb_shape), "#064e3b", 42),
        ("glass_precise_model", placed(glass_shape), "#111827", 18),
        ("active_area_22_384x5_584_precise_model", placed(active_shape), "#38bdf8", 12),
        ("pin_row_precise_model", placed(Part.makeCompound(pad_shapes)), "#facc15", 18),
    ]


def board_size_from_outline(board_data: dict) -> tuple[float, float, float]:
    outline = next((p for p in board_data.get("polylines", []) if int(p.get("layer", -1)) == 11), None)
    if not outline:
        return PCB_WIDTH, PCB_HEIGHT, PCB_RADIUS
    nums = []
    for item in outline.get("polygon", []):
        if isinstance(item, (int, float)):
            nums.append(float(item))
    xs = [mil_x(v) for i, v in enumerate(nums) if i % 3 != 2]
    # Easier and safer for the current EasyEDA rounded-rect source: read extents from all coordinate-looking values.
    raw = outline.get("polygon", [])
    coords = []
    i = 0
    while i < len(raw):
        token = raw[i]
        if isinstance(token, (int, float)) and i + 1 < len(raw) and isinstance(raw[i + 1], (int, float)):
            coords.append((mil_x(raw[i]), mil_y(raw[i + 1])))
            i += 2
            continue
        if token in ("L",):
            i += 1
            continue
        if token in ("ARC", "CARC") and i + 3 < len(raw):
            # token, angle, endX, endY
            if isinstance(raw[i + 2], (int, float)) and isinstance(raw[i + 3], (int, float)):
                coords.append((mil_x(raw[i + 2]), mil_y(raw[i + 3])))
            i += 4
            continue
        i += 1
    if not coords:
        return PCB_WIDTH, PCB_HEIGHT, PCB_RADIUS
    min_x = min(p[0] for p in coords)
    max_x = max(p[0] for p in coords)
    min_y = min(p[1] for p in coords)
    max_y = max(p[1] for p in coords)
    radius = abs(mil_x(raw[0])) if raw and isinstance(raw[0], (int, float)) else PCB_RADIUS
    return round(max_x - min_x, 3), round(max_y - min_y, 3), round(radius, 3)


def gerber_coordinate_scale(path: Path) -> float:
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        match = re.search(r"%FSLAX(\d)(\d)Y(\d)(\d)\*%", raw.strip())
        if match:
            return 10 ** -int(match.group(2))
    return 1e-6


def polygon_area(points: list[tuple[float, float]]) -> float:
    if len(points) < 3:
        return 0.0
    total = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        total += x1 * y2 - x2 * y1
    return abs(total) / 2.0


def make_face_from_points(points: list[tuple[float, float]]) -> Part.Face:
    if len(points) < 3:
        raise ValueError("Need at least 3 points for a face")
    closed = list(points)
    if math.hypot(closed[0][0] - closed[-1][0], closed[0][1] - closed[-1][1]) > 0.001:
        closed.append(closed[0])
    edges = []
    for start, end in zip(closed, closed[1:]):
        if math.hypot(start[0] - end[0], start[1] - end[1]) <= 0.001:
            continue
        edges.append(Part.makeLine(App.Vector(start[0], start[1], 0), App.Vector(end[0], end[1], 0)))
    return Part.Face(Part.Wire(edges))


def parse_gerber_outline(path: Path) -> dict:
    scale = gerber_coordinate_scale(path)
    x = y = None
    mode = "G01"
    paths: list[list[tuple[float, float]]] = []
    current: list[tuple[float, float]] = []

    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip().rstrip("*")
        if not line or line.startswith("G04") or line.startswith("%") or line.startswith("D"):
            continue
        if "G01" in line:
            mode = "G01"
        elif "G02" in line:
            mode = "G02"
        elif "G03" in line:
            mode = "G03"
        mx = re.search(r"X(-?\d+)", line)
        my = re.search(r"Y(-?\d+)", line)
        mi = re.search(r"I(-?\d+)", line)
        mj = re.search(r"J(-?\d+)", line)
        md = re.search(r"D(\d+)", line)
        sx = mx.group(1) if mx else None
        sy = my.group(1) if my else None
        si = mi.group(1) if mi else None
        sj = mj.group(1) if mj else None
        sd = md.group(1) if md else None
        if sx is None and sy is None and sd is None:
            continue
        nx = x if sx is None else int(sx) * scale
        ny = y if sy is None else -int(sy) * scale
        if sd == "02":
            if current:
                paths.append(current)
            x, y = nx, ny
            current = [(x, y)]
        elif sd == "01":
            if x is None or y is None:
                x, y = nx, ny
                current = [(x, y)]
                continue
            if mode in {"G02", "G03"} and si is not None and sj is not None:
                cx = x + int(si) * scale
                cy = y - int(sj) * scale
                radius = math.hypot(x - cx, y - cy)
                a0 = math.atan2(y - cy, x - cx)
                a1 = math.atan2(ny - cy, nx - cx)
                if mode == "G02":
                    if a1 >= a0:
                        a1 -= 2 * math.pi
                else:
                    if a1 <= a0:
                        a1 += 2 * math.pi
                steps = max(4, int(abs(a1 - a0) * radius / 0.08))
                for i in range(1, steps + 1):
                    a = a0 + (a1 - a0) * i / steps
                    current.append((cx + radius * math.cos(a), cy + radius * math.sin(a)))
            else:
                current.append((nx, ny))
            x, y = nx, ny
    if current:
        paths.append(current)

    closed_paths = [
        p
        for p in paths
        if len(p) >= 4 and math.hypot(p[0][0] - p[-1][0], p[0][1] - p[-1][1]) <= 0.05
    ]
    if not closed_paths:
        raise RuntimeError(f"No closed board-outline paths parsed from {path}")

    outer = max(closed_paths, key=polygon_area)
    xs = [p[0] for p in outer]
    ys = [p[1] for p in outer]
    min_x, min_y = min(xs), min(ys)
    width = max(xs) - min_x
    height = max(ys) - min_y

    shifted_outer = [(px - min_x, py - min_y) for px, py in outer]
    cutouts = []
    for p in closed_paths:
        if p is outer:
            continue
        sx = [pt[0] for pt in p]
        sy = [pt[1] for pt in p]
        cutouts.append(
            {
                "points": [(px - min_x, py - min_y) for px, py in p],
                "bbox": [min(sx) - min_x, min(sy) - min_y, max(sx) - min_x, max(sy) - min_y],
                "area": polygon_area(p),
            }
        )

    return {
        "source": str(path),
        "width": round(width, 3),
        "height": round(height, 3),
        "bbox": [round(min_x, 3), round(min_y, 3), round(min_x + width, 3), round(min_y + height, 3)],
        "outer_points": shifted_outer,
        "cutouts": cutouts,
    }


def parse_drill_file(path: Path, plated: bool, origin_x: float, origin_y: float) -> list[dict]:
    if not path.exists():
        return []
    tools: dict[str, float] = {}
    active_tool: str | None = None
    holes: list[dict] = []
    in_header = True
    tool_re = re.compile(r"^(T\d+)C([\d.]+)")
    coord_re = re.compile(r"^X(-?[\d.]+)Y(-?[\d.]+)")

    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        if line == "%":
            in_header = False
            continue
        tool_match = tool_re.match(line)
        if tool_match:
            tools[tool_match.group(1)] = float(tool_match.group(2))
            continue
        if not in_header and re.fullmatch(r"T\d+", line):
            active_tool = line
            continue
        coord_match = coord_re.match(line)
        if not in_header and coord_match and active_tool:
            raw_x = float(coord_match.group(1))
            raw_y = -float(coord_match.group(2))
            holes.append(
                {
                    "x": raw_x - origin_x,
                    "y": raw_y - origin_y,
                    "diameter": tools[active_tool],
                    "tool": active_tool,
                    "plated": plated,
                    "source": path.name,
                }
            )
    return holes


def collect_gerber_pcb_data(side: str) -> dict | None:
    gerber_dir = GERBER_DIRS.get(side)
    if not gerber_dir or not gerber_dir.exists():
        return None
    outline = parse_gerber_outline(gerber_dir / "Gerber_BoardOutlineLayer.GKO")
    origin_x, origin_y = outline["bbox"][0], outline["bbox"][1]
    holes = []
    holes.extend(parse_drill_file(gerber_dir / "Drill_NPTH_Through.DRL", False, origin_x, origin_y))
    holes.extend(parse_drill_file(gerber_dir / "Drill_PTH_Through.DRL", True, origin_x, origin_y))
    holes.extend(parse_drill_file(gerber_dir / "Drill_PTH_Through_Via.DRL", True, origin_x, origin_y))
    modeled_holes = [h for h in holes if float(h["diameter"]) >= DRILL_MODEL_MIN_DIAMETER]
    return {
        "side": side,
        "source_dir": str(gerber_dir),
        "outline": outline,
        "holes": holes,
        "modeled_holes": modeled_holes,
    }


def collect_components(export_data: dict) -> list[tuple[str, dict]]:
    components = []
    for board in export_data["boards"]:
        side = board["side"]
        for component in board["data"]["components"]:
            components.append((side, component))
    return components


def switch_centers(export_data: dict) -> list[tuple[str, str, float, float]]:
    centers = []
    for side, comp in collect_components(export_data):
        ref = comp.get("designator") or ""
        if ref in SWITCH_REFS:
            x, y = component_xy(side, comp)
            centers.append((side, ref, x, y))
    return centers


def component_rotation(component: dict) -> float:
    for key in ("rotation", "rotate", "angle"):
        if key in component and component.get(key) is not None:
            return float(component.get(key) or 0.0)
    return 0.0


def switch_instances(export_data: dict) -> list[tuple[str, str, float, float, float]]:
    instances = []
    for side, comp in collect_components(export_data):
        ref = comp.get("designator") or ""
        if ref in SWITCH_REFS:
            x, y = component_xy(side, comp)
            instances.append((side, ref, x, y, component_rotation(comp)))
    return instances


def connector_components(export_data: dict) -> list[tuple[str, dict, float, float]]:
    result = []
    for side, comp in collect_components(export_data):
        ref = comp.get("designator") or ""
        if ref in {"J1", "FPC1", "U1", "OLED1"}:
            x, y = component_xy(side, comp)
            if ref == "OLED1":
                ox, oy = COMPONENT_ENVELOPES["OLED1"]["origin_offset"]
                x += ox
                y += oy
            result.append((side, comp, x, y))
    return result


def fpc_cable_channel_center(export_data: dict) -> tuple[float, float] | None:
    centers = {
        comp.get("designator"): (x, y)
        for _, comp, x, y in connector_components(export_data)
        if comp.get("designator") in {"J1", "FPC1"}
    }
    if "J1" not in centers or "FPC1" not in centers:
        return None
    seam_x = PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP / 2.0
    y = (centers["J1"][1] + centers["FPC1"][1]) / 2.0
    return seam_x, y


def build_acrylic_layer(export_data: dict, layer_name: str, z: float, thickness: float) -> Part.Shape:
    shape = make_rounded_rect_face(CASE_WIDTH, CASE_HEIGHT, CASE_RADIUS).extrude(App.Vector(0, 0, thickness))
    shape.translate(App.Vector(0, 0, z))

    for x, y in SCREW_HOLES:
        shape = cut_round_hole(shape, x, y, 3.2, z, thickness)

    if layer_name.startswith("L2"):
        for _, comp, x, y in connector_components(export_data):
            ref = comp.get("designator") or ""
            if ref in {"J1", "FPC1", "U1"}:
                width, height = COMPONENT_ENVELOPES[ref]["clearance"]
                shape = cut_rect(shape, x, y, width, height, z, thickness)
        for _, _, x, y in switch_centers(export_data):
            shape = cut_rect(shape, x, y, 18.0, 18.0, z, thickness)
        channel = fpc_cable_channel_center(export_data)
        if channel:
            shape = cut_rect(
                shape,
                channel[0],
                channel[1],
                FPC_CABLE_CHANNEL_WIDTH,
                FPC_CABLE_CHANNEL_HEIGHT,
                z,
                thickness,
            )

    if layer_name.startswith("L4"):
        for side in ("left", "right"):
            ox, oy = board_origin(side)
            shape = cut_rect(
                shape,
                ox + PCB_WIDTH / 2.0,
                oy + PCB_HEIGHT / 2.0,
                PCB_WIDTH + PCB_POCKET_CLEARANCE,
                PCB_HEIGHT + PCB_POCKET_CLEARANCE,
                z,
                thickness,
            )
        channel = fpc_cable_channel_center(export_data)
        if channel:
            shape = cut_rect(
                shape,
                channel[0],
                channel[1],
                FPC_CABLE_CHANNEL_WIDTH,
                FPC_CABLE_CHANNEL_HEIGHT,
                z,
                thickness,
            )

    if layer_name.startswith("L5"):
        for _, _, x, y in switch_centers(export_data):
            width, height = COMPONENT_ENVELOPES["SW"]["square_cut"]
            shape = cut_rect(shape, x, y, width, height, z, thickness)
        for _, comp, x, y in connector_components(export_data):
            ref = comp.get("designator") or ""
            if ref == "OLED1":
                width, height, _ = COMPONENT_ENVELOPES["OLED1"]["body"]
                shape = cut_rect(shape, x, y, width + 1.0, height + 1.0, z, thickness)

    if layer_name.startswith("L6"):
        for _, _, x, y in switch_centers(export_data):
            shape = cut_round_hole(shape, x, y, COMPONENT_ENVELOPES["SW"]["round_cut"], z, thickness)
        for _, comp, x, y in connector_components(export_data):
            ref = comp.get("designator") or ""
            if ref == "OLED1":
                width, height = COMPONENT_ENVELOPES["OLED1"]["display"]
                shape = cut_rect(shape, x, y, width, height, z, thickness)

    return shape


@lru_cache(maxsize=1)
def rp2040_zero_step_shape() -> Part.Shape | None:
    if not RP2040_ZERO_STEP.exists():
        return None
    try:
        import Import

        source_doc = App.newDocument("RP2040_Zero_STEP_Source")
        Import.insert(str(RP2040_ZERO_STEP), source_doc.Name)
        source_doc.recompute()
        obj = source_doc.getObject("RP2040_ZERO_ASM")
        if obj is None or not hasattr(obj, "Shape"):
            candidates = [o for o in source_doc.Objects if hasattr(o, "Shape") and o.Shape.BoundBox.XLength < 1000]
            obj = max(candidates, key=lambda o: o.Shape.BoundBox.XLength * o.Shape.BoundBox.YLength * o.Shape.BoundBox.ZLength)
        shape = obj.Shape.copy()
        App.closeDocument(source_doc.Name)
        return shape
    except Exception as exc:
        print(f"warning: failed to load RP2040-Zero STEP: {exc}")
        try:
            App.closeDocument("RP2040_Zero_STEP_Source")
        except Exception:
            pass
        return None


def place_rp2040_zero_step_shape(center_x: float, center_y: float) -> Part.Shape | None:
    shape = rp2040_zero_step_shape()
    if shape is None:
        return None
    shape = shape.copy()
    bb = shape.BoundBox
    shape.translate(
        App.Vector(
            -(bb.XMin + bb.XLength / 2.0),
            -(bb.YMin + bb.YLength / 2.0),
            0.0,
        )
    )
    # Flip the module so the side that previously protruded below the main PCB
    # now rises into the right PCB cutout. The top of the module is limited to
    # the top face of the main PCB, so the modeled embedded depth is 1.6 mm.
    shape.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180.0)
    shape.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90.0)
    bb = shape.BoundBox
    target_z_max = PCB_Z + RP2040_ZERO_EMBED_DEPTH
    shape.translate(
        App.Vector(
            center_x - (bb.XMin + bb.XLength / 2.0),
            center_y - (bb.YMin + bb.YLength / 2.0),
            target_z_max - bb.ZMax,
        )
    )
    return shape


def build_gerber_pcb_shape(gerber_data: dict, side: str) -> Part.Shape:
    outline = gerber_data["outline"]
    face = make_face_from_points(outline["outer_points"])
    shape = face.extrude(App.Vector(0, 0, PCB_THICKNESS))

    for cutout in outline["cutouts"]:
        try:
            cutter = make_face_from_points(cutout["points"]).extrude(App.Vector(0, 0, PCB_THICKNESS + 0.4))
            cutter.translate(App.Vector(0, 0, -0.2))
            shape = shape.cut(cutter)
        except Exception:
            x0, y0, x1, y1 = cutout["bbox"]
            shape = shape.cut(
                Part.makeBox(
                    x1 - x0,
                    y1 - y0,
                    PCB_THICKNESS + 0.4,
                    App.Vector(x0, y0, -0.2),
                )
            )

    seen: set[tuple[int, int, int]] = set()
    for hole in gerber_data["modeled_holes"]:
        x = float(hole["x"])
        y = float(hole["y"])
        diameter = float(hole["diameter"])
        key = (round(x * 1000), round(y * 1000), round(diameter * 1000))
        if key in seen:
            continue
        seen.add(key)
        shape = cut_round_hole(shape, x, y, diameter, 0.0, PCB_THICKNESS)

    ox, oy = board_origin(side)
    shape.translate(App.Vector(ox, oy, PCB_Z))
    return shape


def build_pcb_shape(board_data: dict, side: str, gerber_data: dict | None = None) -> Part.Shape:
    if gerber_data:
        return build_gerber_pcb_shape(gerber_data, side)

    width, height, radius = board_size_from_outline(board_data)
    face = make_rounded_rect_face(width, height, radius)
    shape = face.extrude(App.Vector(0, 0, PCB_THICKNESS))

    seen: set[tuple[int, int, int]] = set()
    for component in board_data["components"]:
        for pad in component.get("pads", []):
            hole = pad.get("hole")
            if not hole:
                continue
            diameter = float(hole[1]) * MIL_TO_MM
            if diameter < 1.0:
                continue
            x = mil_x(pad["x"])
            y = mil_y(pad["y"])
            key = (round(x * 100), round(y * 100), round(diameter * 100))
            if key in seen:
                continue
            seen.add(key)
            shape = cut_round_hole(shape, x, y, diameter, 0.0, PCB_THICKNESS)

    ox, oy = board_origin(side)
    shape.translate(App.Vector(ox, oy, PCB_Z))
    return shape


def add_component_envelopes(doc, export_data: dict) -> dict:
    clearance_notes = {}
    for side, ref, x, y, rotation in switch_instances(export_data):
        add_shape(
            doc,
            f"{ref}_mx_switch_precise_model",
            make_mx_switch_precise_shape(x, y, rotation),
            "#22c55e",
            50,
        )
        add_shape(
            doc,
            f"{ref}_kailh_mx_socket_precise_model",
            make_kailh_mx_socket_precise_shape(x, y, rotation),
            "#f59e0b",
            35,
        )
        add_cylinder(
            doc,
            f"{ref}_keycap_22_5mm_clearance",
            x,
            y,
            KEYCAP_CLEARANCE_Z,
            KEYCAP_CLEARANCE_DIAMETER,
            KEYCAP_CLEARANCE_HEIGHT,
            "#60a5fa",
            84,
        )

    socket_depth = COMPONENT_ENVELOPES["SW"]["socket_back_body"][2]
    clearance_notes["SW1-SW16 MX switch pins/posts"] = {
        "assumed_height_mm": MX_SWITCH_BELOW_PCB_DEPTH,
        "available_below_pcb_mm": PCB_Z - SEALED_BOTTOM_THICKNESS,
        "fits_below_stack": MX_SWITCH_BELOW_PCB_DEPTH <= PCB_Z - SEALED_BOTTOM_THICKNESS,
    }
    clearance_notes["SW1-SW16 Kailh MX socket"] = {
        "assumed_height_mm": socket_depth,
        "available_below_pcb_mm": PCB_Z - SEALED_BOTTOM_THICKNESS,
        "fits_below_stack": socket_depth <= PCB_Z - SEALED_BOTTOM_THICKNESS,
    }

    for side, comp, x, y in connector_components(export_data):
        ref = comp.get("designator") or ""
        if ref == "OLED1":
            for suffix, shape, color, transparency in make_oled_precise_shapes(x, y, component_rotation(comp)):
                add_shape(doc, f"OLED1_{suffix}", shape, color, transparency)
        elif ref == "U1":
            step_shape = place_rp2040_zero_step_shape(x, y)
            depth = max(0.0, RP2040_ZERO_TOTAL_STEP_HEIGHT - RP2040_ZERO_EMBED_DEPTH)
            if step_shape is not None:
                obj = add_shape(doc, "U1_RP2040_Zero_official_STEP_flipped_embedded", step_shape, "#dc2626", 20)
                try:
                    obj.ViewObject.DisplayMode = "Shaded"
                except Exception:
                    pass
            else:
                width, height, depth = COMPONENT_ENVELOPES[ref]["body"]
                add_box(doc, f"{ref}_back_component_envelope", x, y, PCB_Z - depth, width, height, depth, "#ef4444", 58)
            available = PCB_Z - SEALED_BOTTOM_THICKNESS
            clearance_notes[ref] = {
                "assumed_height_mm": depth,
                "available_below_pcb_mm": available,
                "fits_below_stack": depth <= available,
            }
        elif ref in {"J1", "FPC1"}:
            width, height, depth = COMPONENT_ENVELOPES[ref]["body"]
            z = PCB_Z - depth
            add_box(doc, f"{ref}_back_component_envelope", x, y, z, width, height, depth, "#ef4444", 58)
            available = PCB_Z - SEALED_BOTTOM_THICKNESS
            clearance_notes[ref] = {
                "assumed_height_mm": depth,
                "available_below_pcb_mm": available,
                "fits_below_stack": depth <= available,
            }

    channel = fpc_cable_channel_center(export_data)
    if channel:
        add_box(
            doc,
            "FPC_cable_clearance_between_pcbs_reference",
            channel[0],
            channel[1],
            SEALED_BOTTOM_THICKNESS,
            FPC_CABLE_CHANNEL_WIDTH,
            FPC_CABLE_CHANNEL_HEIGHT,
            PCB_Z - SEALED_BOTTOM_THICKNESS,
            "#06b6d4",
            78,
        )

    return clearance_notes


def add_reference_axes(doc) -> None:
    seam_x = PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP / 2.0
    reference_z = sum(layer[1] for layer in LAYERS) + 0.30
    line = Part.makeBox(0.35, PCB_HEIGHT + 4.0, 0.25, App.Vector(seam_x - 0.175, PCB_MARGIN_Y - 2.0, reference_z))
    add_shape(doc, "reference_center_seam_between_pcbs", line, "#dc2626", 15)


def write_report(path: Path, export_data: dict, clearance_notes: dict, gerber_data_by_side: dict[str, dict | None]) -> None:
    left = next(b for b in export_data["boards"] if b["side"] == "left")
    right = next(b for b in export_data["boards"] if b["side"] == "right")
    left_size = board_size_from_outline(left["data"])
    right_size = board_size_from_outline(right["data"])
    total_thickness = sum(layer[1] for layer in LAYERS)
    switch_count = len(switch_centers(export_data))

    rows = []
    z = 0.0
    for name, thickness, _, _ in LAYERS:
        rows.append(f"| {name} | {thickness:.2f} | {z:.2f}-{z + thickness:.2f} |")
        z += thickness

    notes = []
    for ref, note in sorted(clearance_notes.items()):
        fit = "yes" if note["fits_below_stack"] else "no"
        notes.append(
            f"| {ref} | {note['assumed_height_mm']:.2f} | {note['available_below_pcb_mm']:.2f} | {fit} |"
        )

    gerber_rows = []
    for side in ("left", "right"):
        gerber_data = gerber_data_by_side.get(side)
        if not gerber_data:
            gerber_rows.append(f"| {side} | EasyEDA API fallback | - | - | - | - |")
            continue
        outline = gerber_data["outline"]
        gerber_rows.append(
            "| {side} | `{source}` | {width:.3f} x {height:.3f} | {cutouts} | {modeled}/{total} | >= {threshold:.1f} mm |".format(
                side=side,
                source=Path(gerber_data["source_dir"]).as_posix(),
                width=float(outline["width"]),
                height=float(outline["height"]),
                cutouts=len(outline["cutouts"]),
                modeled=len(gerber_data["modeled_holes"]),
                total=len(gerber_data["holes"]),
                threshold=DRILL_MODEL_MIN_DIAMETER,
            )
        )

    text = f"""# Hitbox Split PCB Acrylic FreeCAD Assembly Check

Source API export: `case/no-joystick-current/source/hitbox-split-pcb-api-export.json`

## PCB Source

- Left project: `{left['data']['projectName']}`
- Right project: `{right['data']['projectName']}`
- Left board outline from EDA: `{left_size[0]:.3f} x {left_size[1]:.3f} mm`, corner radius `{left_size[2]:.3f} mm`
- Right board outline from EDA: `{right_size[0]:.3f} x {right_size[1]:.3f} mm`, corner radius `{right_size[2]:.3f} mm`
- Bare PCB body source: Gerber/Excellon when available; EasyEDA API geometry is used only as fallback.
- PCB thickness modeled: `{PCB_THICKNESS:.1f} mm`
- PCB placement inside acrylic case: left at `x={PCB_MARGIN_X:.1f}, y={PCB_MARGIN_Y:.1f}, z={PCB_Z:.1f}`, right at `x={PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP:.1f}, y={PCB_MARGIN_Y:.1f}, z={PCB_Z:.1f}`
- PCB seam gap modeled: `{PCB_SEAM_GAP:.1f} mm`
- Switch/key positions modeled from EDA components: `{switch_count}`
- Assembly display orientation: `{ASSEMBLY_ORIENTATION}` (`x'=x`, `y'={CASE_HEIGHT:.1f}-y`). This only changes the FreeCAD mechanical preview orientation; source EDA coordinates are unchanged.
- CN1/5Pin joystick connector is intentionally not modeled or cut in this no-joystick case version.

### Gerber PCB Model Readback

| Side | Source | Board size | Board cutouts | Modeled drill holes / total drill hits | Drill modeling rule |
|---|---|---:|---:|---:|---|
{chr(10).join(gerber_rows)}

## Acrylic Stack

- Outer case outline: `{CASE_WIDTH:.1f} x {CASE_HEIGHT:.1f} mm`, corner radius `{CASE_RADIUS:.1f} mm`
- Total acrylic stack height: `{total_thickness:.2f} mm`
- L4 is adjusted to `1.6 mm` to match the actual PCB thickness.
- L2/L3 are modeled as the current merged `5.0 mm` lower clearance layer.
- L6 is thickened so its top surface reaches the keycap clearance bottom plane.

| Layer | Thickness mm | Z range mm |
|---|---:|---:|
{chr(10).join(rows)}

## Back-Side Component Clearance

This is a first-pass mechanical fit check using exact available component geometry where available.
Each MX key now uses a parametric MX-compatible switch model instead of a single body block. The model includes a 15.60 x 15.60 mm housing, upper housing, MX cross stem, center post, side locating posts, and electrical pins aligned to `Kailh_socket_MX_optional`.
The blue keycap cylinders are 22.5 mm diameter top-clearance references placed at `z={KEYCAP_CLEARANCE_Z:.2f}-{KEYCAP_CLEARANCE_Z + KEYCAP_CLEARANCE_HEIGHT:.2f} mm`, above the MX stem top at `z={MX_SWITCH_TOP_Z:.2f} mm`, so they no longer intersect the switch model.
The Kailh MX hot-swap socket model is parametric and based on the local Kailh/JLC datasheet `docs/component-models/datasheets/C2803348_CPG151101S11.pdf`, the extracted reference image `docs/component-models/reference-images/kailh_profile_dimensions.png`, and the imported footprint `external/keyswitches.pretty/Kailh_socket_MX_optional.kicad_mod`: body `10.90 x 5.88 x 3.05 mm`, body offset `(0.635, 3.81)`, SMD pads at `(-6.29, 5.08)` and `(7.56, 2.54)`.
The OLED model is parametric and based on local datasheet `docs/component-models/datasheets/C5248081_HS91L02W2C01.pdf`: PCB/module size `38 x 12 x 2.6 mm`, active area `22.384 x 5.584 mm`, 4Pin order `GND/VCC/SCL/SDA`. A generic open-source STEP reference was also downloaded to `{OLED_GENERIC_STEP.relative_to(PROJECT_ROOT).as_posix()}`, but it reads back as about `40.5 mm` long, so it is not used as the fit authority for this enclosure.
The RP2040-Zero module is imported from the official STEP file `{RP2040_ZERO_STEP.relative_to(PROJECT_ROOT).as_posix()}`; its bounding-box thickness is modeled as `{RP2040_ZERO_TOTAL_STEP_HEIGHT:.3f} mm`. It is flipped so `{RP2040_ZERO_EMBED_DEPTH:.1f} mm` rises into the right PCB cutout, leaving about `{RP2040_ZERO_TOTAL_STEP_HEIGHT - RP2040_ZERO_EMBED_DEPTH:.3f} mm` below the main PCB bottom.
Because L1 is kept as a closed bottom screw plate, the effective internal clearance below the PCB is measured from the top of L1 to the PCB bottom: `{PCB_Z - SEALED_BOTTOM_THICKNESS:.1f} mm`.

| Ref | Assumed height below PCB mm | Available below PCB mm | Fits in lower stack |
|---|---:|---:|---|
{chr(10).join(notes)}

## Modeling Notes

- The PCB board body is modeled from Gerber board outline plus Excellon drills when those files are present.
- Tiny stitching vias below `{DRILL_MODEL_MIN_DIAMETER:.1f} mm` are not boolean-cut through the PCB solid to keep FreeCAD responsive; mechanically relevant switch, socket, connector, and mounting holes are modeled.
- Acrylic screw holes are preliminary M3 clearance holes, placed outside the two PCB footprints. The top seam screw was split into two holes at x=86 mm and x=136 mm to avoid the FPC cable channel.
- L4 uses two individual PCB locating pockets with `{PCB_POCKET_CLEARANCE:.2f} mm` total nominal clearance per PCB, plus a seam-side FPC cable channel.
- The FPC cable channel reference is `{FPC_CABLE_CHANNEL_WIDTH:.1f} x {FPC_CABLE_CHANNEL_HEIGHT:.1f} mm` around the board seam.
- Square switch openings, round keycap openings, OLED window, FPC/JST/RP2040 clearance pockets are first-pass mechanical envelopes, not final fabrication approval.
- Each MX key now has separate front-side MX switch and back-side Kailh socket parametric models. These replace the older simple box envelopes in the FreeCAD assembly; the blue keycap cylinders remain above-stem clearance references.
- OLED1 now has separate PCB, glass, active-area, and 4Pin pad-row parametric objects instead of the older single black body envelope.
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_model(api_export: Path, out_fcstd: Path, out_step: Path, out_report: Path) -> None:
    export_data = json.loads(api_export.read_text(encoding="utf-8-sig"))
    gerber_data_by_side: dict[str, dict | None] = {}
    for side in ("left", "right"):
        try:
            gerber_data_by_side[side] = collect_gerber_pcb_data(side)
        except Exception as exc:
            print(f"warning: falling back to EasyEDA API PCB body for {side}: {exc}")
            gerber_data_by_side[side] = None

    doc = App.newDocument("Hitbox_Split_Acrylic_PCB_Assembly")
    export_objects = []

    z = 0.0
    for name, thickness, color, transparency in LAYERS:
        shape = build_acrylic_layer(export_data, name, z, thickness)
        obj = add_shape(doc, name, shape, color, transparency)
        export_objects.append(obj)
        z += thickness

    for board in export_data["boards"]:
        side = board["side"]
        pcb_shape = build_pcb_shape(board["data"], side, gerber_data_by_side.get(side))
        source_name = "gerber" if gerber_data_by_side.get(side) else "easyeda_api"
        obj = add_shape(doc, f"{side}_pcb_from_{source_name}_100x100", pcb_shape, "#14532d", 35)
        export_objects.append(obj)

    clearance_notes = add_component_envelopes(doc, export_data)
    add_reference_axes(doc)

    doc.recompute()
    out_fcstd.parent.mkdir(parents=True, exist_ok=True)
    out_step.parent.mkdir(parents=True, exist_ok=True)
    doc.saveAs(str(out_fcstd))

    step_objects = [obj for obj in doc.Objects if hasattr(obj, "Shape")]
    try:
        import Import

        Import.export(step_objects, str(out_step))
    except Exception:
        Part.export([obj.Shape for obj in step_objects], str(out_step))

    write_report(out_report, export_data, clearance_notes, gerber_data_by_side)
    print(f"Wrote {out_fcstd}")
    print(f"Wrote {out_step}")
    print(f"Wrote {out_report}")


def main(argv: list[str]) -> int:
    if len(argv) != 5:
        print("usage: build_hitbox_split_freecad.py <api-export.json> <out.FCStd> <out.step> <out-report.md>")
        return 2
    build_model(Path(argv[1]), Path(argv[2]), Path(argv[3]), Path(argv[4]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
