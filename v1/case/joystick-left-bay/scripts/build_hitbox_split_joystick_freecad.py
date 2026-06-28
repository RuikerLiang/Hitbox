from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import FreeCAD as App
import Part


MIL_TO_MM = 0.0254


JOYSTICK_BAY_WIDTH = 120.0
BUTTON_AREA_WIDTH = 222.0
CASE_WIDTH = JOYSTICK_BAY_WIDTH + BUTTON_AREA_WIDTH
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
TOP_STACK_HEIGHT = 14.6

BUTTON_AREA_X0 = JOYSTICK_BAY_WIDTH
JOYSTICK_SOURCE_BAY_X0 = 0.0
JOYSTICK_CENTER = (JOYSTICK_SOURCE_BAY_X0 + JOYSTICK_BAY_WIDTH / 2.0, CASE_HEIGHT / 2.0)
JOYSTICK_MOUNT_HOLE_SPACING = (85.0, 40.0)
JOYSTICK_CENTER_HOLE_DIAMETER = 30.0
JOYSTICK_MOUNT_HOLE_DIAMETER = 4.2
JOYSTICK_MOUNTING_PLATE = (95.0, 53.0, 1.6)
JOYSTICK_BODY_ENVELOPE = (70.0, 60.0, 38.0)
JOYSTICK_PODIUM_HEIGHT = 35.0
JOYSTICK_PODIUM_TOP_THICKNESS = 3.0
JOYSTICK_PODIUM_WALL = 5.0
JOYSTICK_TOP_Z = TOP_STACK_HEIGHT + JOYSTICK_PODIUM_HEIGHT + JOYSTICK_PODIUM_TOP_THICKNESS
JOYSTICK_SHAFT_DIAMETER = 9.0
JOYSTICK_SHAFT_LENGTH = 32.5
JOYSTICK_BALLTOP_DIAMETER = 35.0


LAYERS = [
    ("L1_bottom_screw_plate_1mm", 1.0, "#d1d5db", 68),
    ("L2_back_component_clearance_3mm", 3.0, "#fde68a", 62),
    ("L3_switch_controller_frame_2mm", 2.0, "#86efac", 62),
    ("L4_pcb_height_side_rails_1_6mm", 1.6, "#e9d5ff", 66),
    ("L5_square_key_oled_plate_4mm", 4.0, "#93c5fd", 58),
    ("L6_top_round_key_plate_3mm", 3.0, "#bfdbfe", 55),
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
        "mx_top_body": (15.6, 15.6, 8.0),
        "socket_back_body": (10.90, 5.88, 3.05),
        "socket_back_offset": (0.635, 3.81),
        "square_cut": (16.6, 16.6),
        "round_cut": 23.0,
    },
    "OLED1": {"body": (38.0, 12.0, 3.0), "display": (24.0, 7.0), "origin_offset": (14.0, 0.0)},
    "CN1": {"body": (11.5, 14.9, 8.5), "clearance": (17.0, 22.0)},
    "J1": {"body": (5.0, 8.5, 2.2), "clearance": (10.0, 14.0)},
    "FPC1": {"body": (5.0, 8.5, 2.2), "clearance": (10.0, 14.0)},
    "U1": {"body": (24.0, 18.0, 4.0), "clearance": (30.0, 24.0), "usb": (8.0, 10.0, 4.0)},
}


SCREW_HOLES = [
    (6.0, 6.0),
    (111.0, 6.0),
    (216.0, 6.0),
    (228.0, 6.0),
    (336.0, 6.0),
    (6.0, 60.0),
    (216.0, 60.0),
    (336.0, 60.0),
    (6.0, 114.0),
    (111.0, 114.0),
    (216.0, 114.0),
    (228.0, 114.0),
    (336.0, 114.0),
]


def mil_x(value: float) -> float:
    return float(value) * MIL_TO_MM


def mil_y(value: float) -> float:
    return -float(value) * MIL_TO_MM


def component_xy(board_side: str, component: dict) -> tuple[float, float]:
    x = mil_x(component["x"])
    y = mil_y(component["y"])
    if board_side == "left":
        return BUTTON_AREA_X0 + PCB_MARGIN_X + x, PCB_MARGIN_Y + y
    return BUTTON_AREA_X0 + PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP + x, PCB_MARGIN_Y + y


def board_origin(board_side: str) -> tuple[float, float]:
    if board_side == "left":
        return BUTTON_AREA_X0 + PCB_MARGIN_X, PCB_MARGIN_Y
    return BUTTON_AREA_X0 + PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP, PCB_MARGIN_Y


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


def add_sphere(doc, name: str, center_x: float, center_y: float, center_z: float, diameter: float, color: str, transparency: int):
    shape = Part.makeSphere(diameter / 2.0, App.Vector(center_x, center_y, center_z))
    return add_shape(doc, name, shape, color, transparency)


def joystick_mount_points() -> list[tuple[float, float]]:
    cx, cy = JOYSTICK_CENTER
    dx = JOYSTICK_MOUNT_HOLE_SPACING[0] / 2.0
    dy = JOYSTICK_MOUNT_HOLE_SPACING[1] / 2.0
    return [
        (cx - dx, cy - dy),
        (cx + dx, cy - dy),
        (cx - dx, cy + dy),
        (cx + dx, cy + dy),
    ]


def cut_joystick_top_holes(shape: Part.Shape, z: float, thickness: float) -> Part.Shape:
    cx, cy = JOYSTICK_CENTER
    shape = cut_round_hole(shape, cx, cy, JOYSTICK_CENTER_HOLE_DIAMETER, z, thickness)
    for x, y in joystick_mount_points():
        shape = cut_round_hole(shape, x, y, JOYSTICK_MOUNT_HOLE_DIAMETER, z, thickness)
    return shape


def cut_joystick_body_clearance(shape: Part.Shape, z: float, thickness: float) -> Part.Shape:
    cx, cy = JOYSTICK_CENTER
    return cut_rect(shape, cx, cy, JOYSTICK_BODY_ENVELOPE[0] + 12.0, JOYSTICK_BODY_ENVELOPE[1] + 12.0, z, thickness)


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


def connector_components(export_data: dict) -> list[tuple[str, dict, float, float]]:
    result = []
    for side, comp in collect_components(export_data):
        ref = comp.get("designator") or ""
        if ref in {"CN1", "J1", "FPC1", "U1", "OLED1"}:
            x, y = component_xy(side, comp)
            if ref == "OLED1":
                ox, oy = COMPONENT_ENVELOPES["OLED1"]["origin_offset"]
                x += ox
                y += oy
            result.append((side, comp, x, y))
    return result


def build_acrylic_layer(export_data: dict, layer_name: str, z: float, thickness: float) -> Part.Shape:
    shape = make_rounded_rect_face(CASE_WIDTH, CASE_HEIGHT, CASE_RADIUS).extrude(App.Vector(0, 0, thickness))
    shape.translate(App.Vector(0, 0, z))

    for x, y in SCREW_HOLES:
        shape = cut_round_hole(shape, x, y, 3.2, z, thickness)

    if layer_name.startswith("L2") or layer_name.startswith("L3"):
        for _, comp, x, y in connector_components(export_data):
            ref = comp.get("designator") or ""
            if ref in {"CN1", "J1", "FPC1", "U1"}:
                width, height = COMPONENT_ENVELOPES[ref]["clearance"]
                shape = cut_rect(shape, x, y, width, height, z, thickness)
        for _, _, x, y in switch_centers(export_data):
            shape = cut_rect(shape, x, y, 18.0, 18.0, z, thickness)

    if layer_name.startswith("L4"):
        bay_center_x = BUTTON_AREA_X0 + PCB_MARGIN_X + (PCB_WIDTH * 2 + PCB_SEAM_GAP) / 2.0
        bay_center_y = PCB_MARGIN_Y + PCB_HEIGHT / 2.0
        shape = cut_rect(shape, bay_center_x, bay_center_y, PCB_WIDTH * 2 + PCB_SEAM_GAP + 0.8, PCB_HEIGHT + 0.8, z, thickness)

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


def build_pcb_shape(board_data: dict, side: str) -> Part.Shape:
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
    for side, ref, x, y in switch_centers(export_data):
        width, height, depth = COMPONENT_ENVELOPES["SW"]["mx_top_body"]
        add_box(doc, f"{ref}_mx_top_body_envelope", x, y, PCB_Z + PCB_THICKNESS, width, height, depth, "#22c55e", 70)
        socket_w, socket_h, socket_depth = COMPONENT_ENVELOPES["SW"]["socket_back_body"]
        offset_x, offset_y = COMPONENT_ENVELOPES["SW"]["socket_back_offset"]
        add_box(
            doc,
            f"{ref}_kailh_mx_socket_back_envelope",
            x + offset_x,
            y + offset_y,
            PCB_Z - socket_depth,
            socket_w,
            socket_h,
            socket_depth,
            "#f59e0b",
            48,
        )
        add_cylinder(doc, f"{ref}_keycap_22_5mm_clearance", x, y, 14.6, 22.5, 2.0, "#60a5fa", 84)

    socket_depth = COMPONENT_ENVELOPES["SW"]["socket_back_body"][2]
    clearance_notes["SW1-SW16 Kailh MX socket"] = {
        "assumed_height_mm": socket_depth,
        "available_below_pcb_mm": PCB_Z - SEALED_BOTTOM_THICKNESS,
        "fits_below_stack": socket_depth <= PCB_Z - SEALED_BOTTOM_THICKNESS,
    }

    for side, comp, x, y in connector_components(export_data):
        ref = comp.get("designator") or ""
        if ref == "OLED1":
            width, height, depth = COMPONENT_ENVELOPES[ref]["body"]
            add_box(doc, "OLED1_front_module_envelope", x, y, 11.6, width, height, depth, "#111827", 35)
        elif ref in {"CN1", "J1", "FPC1", "U1"}:
            width, height, depth = COMPONENT_ENVELOPES[ref]["body"]
            z = PCB_Z - depth
            add_box(doc, f"{ref}_back_component_envelope", x, y, z, width, height, depth, "#ef4444", 58)
            available = PCB_Z - SEALED_BOTTOM_THICKNESS
            clearance_notes[ref] = {
                "assumed_height_mm": depth,
                "available_below_pcb_mm": available,
                "fits_below_stack": depth <= available,
            }
            if ref == "U1":
                usb_w, usb_h, usb_d = COMPONENT_ENVELOPES[ref]["usb"]
                add_box(doc, "U1_usb_right_exit_reference", x + width / 2.0 + usb_w / 2.0, y, z + 0.4, usb_w, usb_h, usb_d, "#f97316", 45)
    return clearance_notes


def add_reference_axes(doc) -> None:
    seam_x = BUTTON_AREA_X0 + PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP / 2.0
    line = Part.makeBox(0.35, PCB_HEIGHT + 4.0, 0.25, App.Vector(seam_x - 0.175, PCB_MARGIN_Y - 2.0, 14.9))
    add_shape(doc, "reference_center_seam_between_pcbs", line, "#dc2626", 15)


def joystick_bay_screw_holes() -> list[tuple[float, float]]:
    x0 = JOYSTICK_SOURCE_BAY_X0 - 0.01
    x1 = JOYSTICK_SOURCE_BAY_X0 + JOYSTICK_BAY_WIDTH + 0.01
    return [(x, y) for x, y in SCREW_HOLES if x0 <= x <= x1]


def build_raised_podium_wall() -> Part.Shape:
    z = TOP_STACK_HEIGHT
    shape = make_rounded_rect_face(JOYSTICK_BAY_WIDTH, CASE_HEIGHT, CASE_RADIUS).extrude(
        App.Vector(0, 0, JOYSTICK_PODIUM_HEIGHT)
    )
    shape.translate(App.Vector(JOYSTICK_SOURCE_BAY_X0, 0, z))
    inner_w = JOYSTICK_BAY_WIDTH - JOYSTICK_PODIUM_WALL * 2.0
    inner_h = CASE_HEIGHT - JOYSTICK_PODIUM_WALL * 2.0
    shape = cut_rect(shape, JOYSTICK_CENTER[0], JOYSTICK_CENTER[1], inner_w, inner_h, z, JOYSTICK_PODIUM_HEIGHT)
    shape = cut_joystick_body_clearance(shape, z, JOYSTICK_PODIUM_HEIGHT)
    for x, y in joystick_bay_screw_holes():
        shape = cut_round_hole(shape, x, y, 3.2, z, JOYSTICK_PODIUM_HEIGHT)
    return shape


def build_raised_podium_top_plate() -> Part.Shape:
    z = TOP_STACK_HEIGHT + JOYSTICK_PODIUM_HEIGHT
    shape = make_rounded_rect_face(JOYSTICK_BAY_WIDTH, CASE_HEIGHT, CASE_RADIUS).extrude(
        App.Vector(0, 0, JOYSTICK_PODIUM_TOP_THICKNESS)
    )
    shape.translate(App.Vector(JOYSTICK_SOURCE_BAY_X0, 0, z))
    shape = cut_joystick_top_holes(shape, z, JOYSTICK_PODIUM_TOP_THICKNESS)
    for x, y in joystick_bay_screw_holes():
        shape = cut_round_hole(shape, x, y, 3.2, z, JOYSTICK_PODIUM_TOP_THICKNESS)
    return shape


def add_joystick_envelopes(doc) -> dict:
    cx, cy = JOYSTICK_CENTER
    plate_w, plate_h, plate_t = JOYSTICK_MOUNTING_PLATE
    add_box(doc, "JLF_P1_mounting_plate_reference_95x53x1_6", cx, cy, JOYSTICK_TOP_Z, plate_w, plate_h, plate_t, "#9ca3af", 24)

    body_w, body_h, body_depth = JOYSTICK_BODY_ENVELOPE
    add_box(
        doc,
        "JLF_JLX_body_clearance_envelope_70x60x38",
        cx,
        cy,
        JOYSTICK_TOP_Z - body_depth,
        body_w,
        body_h,
        body_depth,
        "#111827",
        52,
    )
    add_cylinder(doc, "JLF_dustwasher_reference_40mm", cx, cy, JOYSTICK_TOP_Z + plate_t, 40.0, 1.5, "#111827", 35)
    add_cylinder(doc, "JLF_shaft_reference_9x32_5mm", cx, cy, JOYSTICK_TOP_Z + plate_t, JOYSTICK_SHAFT_DIAMETER, JOYSTICK_SHAFT_LENGTH, "#111827", 10)
    add_sphere(
        doc,
        "JLF_balltop_reference_35mm",
        cx,
        cy,
        JOYSTICK_TOP_Z + plate_t + JOYSTICK_SHAFT_LENGTH + JOYSTICK_BALLTOP_DIAMETER / 2.0,
        JOYSTICK_BALLTOP_DIAMETER,
        "#111827",
        0,
    )

    return {
        "center_x_mm_source": cx,
        "center_y_mm_source": cy,
        "visual_center_x_after_orientation_mm": cx,
        "visual_center_y_after_orientation_mm": CASE_HEIGHT - cy,
        "right_side_bottom_z_mm": 0.0,
        "right_side_top_z_mm": TOP_STACK_HEIGHT,
        "podium_wall_bottom_z_mm": TOP_STACK_HEIGHT,
        "podium_wall_top_z_mm": TOP_STACK_HEIGHT + JOYSTICK_PODIUM_HEIGHT,
        "podium_top_z_mm": JOYSTICK_TOP_Z,
        "body_bottom_z_mm": JOYSTICK_TOP_Z - body_depth,
        "fits_body_depth": (JOYSTICK_TOP_Z - body_depth) >= TOP_STACK_HEIGHT,
    }


def write_report(path: Path, export_data: dict, clearance_notes: dict, joystick_notes: dict) -> None:
    left = next(b for b in export_data["boards"] if b["side"] == "left")
    right = next(b for b in export_data["boards"] if b["side"] == "right")
    left_size = board_size_from_outline(left["data"])
    right_size = board_size_from_outline(right["data"])
    total_thickness = sum(layer[1] for layer in LAYERS)
    switch_count = len(switch_centers(export_data))

    rows = []
    z = 0.0
    for name, thickness, _, _ in LAYERS:
        rows.append(f"| {name} | {thickness:.1f} | {z:.1f}-{z + thickness:.1f} |")
        z += thickness

    notes = []
    for ref, note in sorted(clearance_notes.items()):
        fit = "yes" if note["fits_below_stack"] else "no"
        notes.append(
            f"| {ref} | {note['assumed_height_mm']:.2f} | {note['available_below_pcb_mm']:.2f} | {fit} |"
        )

    text = f"""# Hitbox Split PCB Acrylic + Raised Left Joystick Podium FreeCAD Assembly Check

Source API export: `case/joystick-left-bay/source/hitbox-split-pcb-api-export.json`

## PCB Source

- Left project: `{left['data']['projectName']}`
- Right project: `{right['data']['projectName']}`
- Left board outline from EDA: `{left_size[0]:.3f} x {left_size[1]:.3f} mm`, corner radius `{left_size[2]:.3f} mm`
- Right board outline from EDA: `{right_size[0]:.3f} x {right_size[1]:.3f} mm`, corner radius `{right_size[2]:.3f} mm`
- PCB thickness modeled: `{PCB_THICKNESS:.1f} mm`
- PCB placement inside acrylic case source coordinates: left at `x={BUTTON_AREA_X0 + PCB_MARGIN_X:.1f}, y={PCB_MARGIN_Y:.1f}, z={PCB_Z:.1f}`, right at `x={BUTTON_AREA_X0 + PCB_MARGIN_X + PCB_WIDTH + PCB_SEAM_GAP:.1f}, y={PCB_MARGIN_Y:.1f}, z={PCB_Z:.1f}`
- PCB seam gap modeled: `{PCB_SEAM_GAP:.1f} mm`
- Switch/key positions modeled from EDA components: `{switch_count}`
- Assembly display orientation: `{ASSEMBLY_ORIENTATION}` (`x'=x`, `y'={CASE_HEIGHT:.1f}-y`). This keeps the finished FreeCAD preview vertically oriented without swapping the left and right PCBs; source EasyEDA coordinates are unchanged.

## Acrylic Stack

- Base/right-side case outline: `{CASE_WIDTH:.1f} x {CASE_HEIGHT:.1f} mm`, corner radius `{CASE_RADIUS:.1f} mm`
- Visual layout after orientation: left joystick bay `{JOYSTICK_BAY_WIDTH:.1f} mm` wide, right button/PCB area `{BUTTON_AREA_WIDTH:.1f} mm` wide.
- Right-side thin stack height: `{total_thickness:.1f} mm`
- L4 is adjusted to `1.6 mm` to match the actual PCB thickness.

| Layer | Thickness mm | Z range mm |
|---|---:|---:|
{chr(10).join(rows)}

## Joystick Bay

The joystick bay is modeled for Sanwa JLF/JLX-compatible arcade joystick geometry.
The photo-supplied joystick appears to use the same metal mounting-plate pattern and 5-pin harness style.
This version is the raised-podium version: the right-side base and the joystick bay share the same bottom plane at `z=0.0 mm`; only the joystick area rises upward above the thin base.

- Visual joystick bay width after orientation: `{JOYSTICK_BAY_WIDTH:.1f} mm`
- Visual joystick center after orientation: `x={joystick_notes['visual_center_x_after_orientation_mm']:.1f}, y={joystick_notes['visual_center_y_after_orientation_mm']:.1f} mm`
- Source joystick center before orientation: `x={joystick_notes['center_x_mm_source']:.1f}, y={joystick_notes['center_y_mm_source']:.1f} mm`
- Shared bottom plane with right side: `z={joystick_notes['right_side_bottom_z_mm']:.1f} mm`
- Right-side top surface: `z={joystick_notes['right_side_top_z_mm']:.1f} mm`
- Joystick podium wall: `height {JOYSTICK_PODIUM_HEIGHT:.1f} mm`, `z={joystick_notes['podium_wall_bottom_z_mm']:.1f}..{joystick_notes['podium_wall_top_z_mm']:.1f} mm`
- Joystick podium top plate: `{JOYSTICK_PODIUM_TOP_THICKNESS:.1f} mm`, top at `z={joystick_notes['podium_top_z_mm']:.1f} mm`
- Top center shaft hole: `diameter {JOYSTICK_CENTER_HOLE_DIAMETER:.1f} mm`
- Mounting holes: `{JOYSTICK_MOUNT_HOLE_SPACING[0]:.1f} x {JOYSTICK_MOUNT_HOLE_SPACING[1]:.1f} mm`, `diameter {JOYSTICK_MOUNT_HOLE_DIAMETER:.1f} mm`
- Mounting plate reference: `{JOYSTICK_MOUNTING_PLATE[0]:.1f} x {JOYSTICK_MOUNTING_PLATE[1]:.1f} x {JOYSTICK_MOUNTING_PLATE[2]:.1f} mm`
- Body clearance envelope: `{JOYSTICK_BODY_ENVELOPE[0]:.1f} x {JOYSTICK_BODY_ENVELOPE[1]:.1f} x {JOYSTICK_BODY_ENVELOPE[2]:.1f} mm`
- Shaft reference: `{JOYSTICK_SHAFT_DIAMETER:.1f} mm` diameter x `{JOYSTICK_SHAFT_LENGTH:.1f} mm` length
- Balltop reference: `{JOYSTICK_BALLTOP_DIAMETER:.1f} mm` diameter
- Body bottom is `z={joystick_notes['body_bottom_z_mm']:.1f} mm`; fit above thin base: `{'yes' if joystick_notes['fits_body_depth'] else 'no'}`
- The previous full-width bottom-padding version has been archived. This active version no longer pads the entire underside.
- 5Pin connector clearance is intentionally ignored in this version, per current design decision.

## Back-Side Component Clearance

This is a first-pass envelope check. Replace envelope heights with exact datasheet/STEP values when available.
The Kailh MX hot-swap socket envelope is based on the local Kailh/JLC datasheet `docs/component-models/datasheets/C2803348_CPG151101S11.pdf` and the extracted reference image `docs/component-models/reference-images/kailh_profile_dimensions.png`: body `10.90 x 5.88 mm`, below-PCB thickness `3.05 mm`.
Because L1 is kept as a closed bottom screw plate, the effective internal clearance below the PCB is measured from the top of L1 to the PCB bottom: `{PCB_Z - SEALED_BOTTOM_THICKNESS:.1f} mm`.

| Ref | Assumed height below PCB mm | Available below PCB mm | Fits in lower stack |
|---|---:|---:|---|
{chr(10).join(notes)}

## Modeling Notes

- The PCB board body and large component holes are modeled from EasyEDA API geometry.
- Small stitching vias are not boolean-cut through the PCB solid to keep FreeCAD responsive.
- Acrylic screw holes are preliminary M3 clearance holes, placed outside the two PCB footprints.
- Square switch openings, round keycap openings, OLED window, FPC/JST/RP2040 clearance pockets are first-pass mechanical envelopes, not production DXF yet.
- Each MX key now has separate front-side switch-body and back-side Kailh socket envelopes. The socket envelope uses the real datasheet thickness; the top switch/keycap envelope remains a clearance approximation until the exact switch and keycap STEP models are available.
"""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build_model(api_export: Path, out_fcstd: Path, out_step: Path, out_report: Path) -> None:
    export_data = json.loads(api_export.read_text(encoding="utf-8-sig"))
    doc = App.newDocument("Hitbox_Split_Acrylic_PCB_Assembly")
    export_objects = []

    z = 0.0
    for name, thickness, color, transparency in LAYERS:
        shape = build_acrylic_layer(export_data, name, z, thickness)
        obj = add_shape(doc, name, shape, color, transparency)
        export_objects.append(obj)
        z += thickness

    podium_wall = add_shape(doc, "raised_joystick_podium_wall_35mm", build_raised_podium_wall(), "#64748b", 58)
    podium_top = add_shape(doc, "raised_joystick_podium_top_plate_3mm", build_raised_podium_top_plate(), "#94a3b8", 42)
    export_objects.extend([podium_wall, podium_top])

    for board in export_data["boards"]:
        side = board["side"]
        pcb_shape = build_pcb_shape(board["data"], side)
        obj = add_shape(doc, f"{side}_pcb_from_easyeda_api_100x100", pcb_shape, "#14532d", 35)
        export_objects.append(obj)

    clearance_notes = add_component_envelopes(doc, export_data)
    joystick_notes = add_joystick_envelopes(doc)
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

    write_report(out_report, export_data, clearance_notes, joystick_notes)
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
