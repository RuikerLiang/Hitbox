import collections
import copy
import json
import math
import shutil
import sqlite3
import time
import uuid
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "pcb-hitbox-joy.eprj2"
LEFT_OUT = ROOT / "pcb-hitbox-joy-left-100x100.eprj2"
RIGHT_OUT = ROOT / "pcb-hitbox-joy-right-100x100.eprj2"

MM = 1 / 0.0254
BOARD_MM = 100.0
BOARD_MIL = BOARD_MM * MM
TRACE_W = 10.0
FFC_Y_MM = 80.0


def uid(n=16):
    return uuid.uuid4().hex[:n]


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def parse_rows(src):
    rows = []
    for line in src.splitlines():
        if not line.strip():
            continue
        parts = line.split("||")
        try:
            meta = json.loads(parts[0])
        except Exception:
            continue
        payload = None
        if len(parts) > 1 and parts[1]:
            raw = parts[1]
            if raw.endswith("|"):
                raw = raw[:-1]
            if raw:
                try:
                    payload = json.loads(raw)
                except Exception:
                    payload = raw
        rows.append((meta, payload))
    return rows


def serialize(meta, payload=None):
    if payload is None:
        return f"{dumps(meta)}|||"
    return f"{dumps(meta)}||{dumps(payload)}|"


def mm_to_mil(v):
    return v * MM


def xy_mm(x, y):
    return mm_to_mil(x), -BOARD_MIL + mm_to_mil(y)


def payload_xy_mm(payload):
    return payload["x"] / MM, (payload["y"] + BOARD_MIL) / MM


def rotate(x, y, deg):
    r = math.radians(deg)
    return x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)


def transform_pad(comp_payload, pad_payload):
    lx = pad_payload["centerX"]
    ly = pad_payload["centerY"]
    # Bottom-side components are mirrored in X before rotation.
    if comp_payload.get("layerId") == 2:
        lx = -lx
    rx, ry = rotate(lx, ly, comp_payload.get("angle", 0) or 0)
    return comp_payload["x"] + rx, comp_payload["y"] + ry


def load_project():
    con = sqlite3.connect(SRC)
    cur = con.cursor()
    pcb = cur.execute("select dataStr from documents where docType=3 limit 1").fetchone()[0]
    rows = parse_rows(pcb)
    components_data = {
        row[0]: row[1]
        for row in cur.execute("select uuid,dataStr from components")
    }
    con.close()
    return pcb, rows, components_data


def index_source(rows, component_libs):
    attrs = collections.defaultdict(list)
    attrs_map = collections.defaultdict(dict)
    comps = {}
    padnets = collections.defaultdict(list)
    for meta, payload in rows:
        typ = meta.get("type")
        if typ == "ATTR" and isinstance(payload, dict):
            parent = payload.get("parentId")
            attrs[parent].append((meta, payload))
            attrs_map[parent][payload.get("key")] = payload.get("value")
        elif typ == "COMPONENT" and isinstance(payload, dict):
            comps[meta["id"]] = {"meta": meta, "payload": payload}
        elif typ == "PAD_NET":
            try:
                arr = json.loads(meta["id"])
                comp_id = arr[1]
                padnets[comp_id].append((meta, payload, arr))
            except Exception:
                pass
    by_designator = {}
    for cid, comp in comps.items():
        d = attrs_map[cid].get("Designator")
        if d:
            comp["attrs"] = attrs[cid]
            comp["attrs_map"] = attrs_map[cid]
            comp["padnets"] = padnets[cid]
            by_designator[d] = comp

    footprint_pads = {}
    for fp_uuid, data in component_libs.items():
        pads = {}
        for meta, payload in parse_rows(data):
            if meta.get("type") == "PAD" and isinstance(payload, dict):
                pads[meta["id"]] = payload
        footprint_pads[fp_uuid] = pads
    return by_designator, footprint_pads


def clone_component(designator, comp, x_mm, y_mm, angle=None, layer=None):
    new_comp = copy.deepcopy(comp)
    x, y = xy_mm(x_mm, y_mm)
    new_comp["payload"]["x"] = round(x, 4)
    new_comp["payload"]["y"] = round(y, 4)
    if angle is not None:
        new_comp["payload"]["angle"] = angle
    if layer is not None:
        new_comp["payload"]["layerId"] = layer
    # Normalize visible attributes close to component origin and mirror silkscreen for bottom side.
    for _, attr in new_comp["attrs"]:
        key = attr.get("key")
        if key == "Designator":
            attr["value"] = designator
            text_x, text_y = xy_mm(x_mm, max(2.5, min(97.5, y_mm - 4.0)))
            attr["x"] = round(text_x, 4)
            attr["y"] = round(text_y, 4)
            attr["angle"] = 0
        if layer == 2 and attr.get("layerId") in (3, 5):
            attr["layerId"] = 9
    return new_comp


def make_component_rows(comp):
    rows = [(copy.deepcopy(comp["meta"]), copy.deepcopy(comp["payload"]))]
    rows.extend((copy.deepcopy(m), copy.deepcopy(p)) for m, p in comp["attrs"])
    for meta, payload, arr in comp["padnets"]:
        payload = copy.deepcopy(payload) if isinstance(payload, dict) else payload
        if isinstance(payload, dict) and payload.get("padNet") == "power_GND":
            payload["padNet"] = "POWER_GND"
        rows.append((copy.deepcopy(meta), payload))
    return rows


def get_component_net_pads(comp, footprint_pads):
    fp = comp["attrs_map"].get("Footprint") or comp["attrs_map"].get("FootprintName")
    pads = footprint_pads.get(fp, {})
    out = collections.defaultdict(list)
    for _, payload, arr in comp["padnets"]:
        if not isinstance(payload, dict):
            continue
        net = payload.get("padNet")
        if not net:
            continue
        if net == "power_GND":
            net = "POWER_GND"
        pad_id = arr[3]
        if pad_id in pads:
            out[net].append((pad_id, pads[pad_id]))
    return out


def abs_component_pad(comp, footprint_pads, net=None, pin=None):
    fp = comp["attrs_map"].get("Footprint") or comp["attrs_map"].get("FootprintName")
    pads = footprint_pads.get(fp, {})
    candidates = []
    for _, payload, arr in comp["padnets"]:
        if not isinstance(payload, dict):
            continue
        pnet = payload.get("padNet")
        if pnet == "power_GND":
            pnet = "POWER_GND"
        if net is not None and pnet != net:
            continue
        if pin is not None and str(arr[2]) != str(pin):
            continue
        pad_id = arr[3]
        if pad_id in pads:
            x, y = transform_pad(comp["payload"], pads[pad_id])
            candidates.append((x, y, pad_id))
    if not candidates:
        raise KeyError(f"pad not found: {comp['attrs_map'].get('Designator')} net={net} pin={pin}")
    # Prefer SMD bottom pads for Choc socket signal/ground where available, otherwise first pad.
    candidates.sort(key=lambda item: (0 if pads[item[2]].get("layerId") == 2 else 1, item[2]))
    return candidates[0][0], candidates[0][1]


def pad_row(prefix, net, x_mm, y_mm, num, layer=12, smd=False, w_mm=1.8, h_mm=1.8, hole_mm=1.0):
    x, y = xy_mm(x_mm, y_mm)
    if smd:
        hole = {"holeType": "ROUND", "width": 0, "height": 0}
        default = {"padType": "RECT", "width": mm_to_mil(w_mm), "height": mm_to_mil(h_mm), "radius": 0}
        plated = True
    else:
        hole = {"holeType": "ROUND", "width": mm_to_mil(hole_mm), "height": mm_to_mil(hole_mm)}
        default = {"padType": "ELLIPSE", "width": mm_to_mil(w_mm), "height": mm_to_mil(h_mm)}
        plated = True
    meta = {"type": "PAD", "ticket": 1, "id": f"{prefix}_{num}"}
    payload = {
        "partitionId": None,
        "groupId": "",
        "locked": False,
        "zIndex": 1,
        "netName": net,
        "layerId": layer,
        "num": str(num),
        "centerX": round(x, 4),
        "centerY": round(y, 4),
        "padAngle": 90,
        "hole": hole,
        "defaultPad": default,
        "specialPad": [],
        "padOffsetX": 0,
        "padOffsetY": 0,
        "relativeAngle": 90,
        "plated": plated,
        "padType": "NORMAL",
        "topSolderExpansion": 0,
        "bottomSolderExpansion": 0,
        "topPasteExpansion": 0 if smd else None,
        "bottomPasteExpansion": 0 if smd else None,
        "connectMode": None,
        "spokeSpace": None,
        "spokeWidth": None,
        "spokeAngle": None,
        "unusedInnerLayers": [],
    }
    return meta, payload


def ffc_pads(prefix, x_mm, y_center_mm):
    nets = [
        "POWER_GND",
        "LEFT",
        "RIGHT",
        "DOWN",
        "UP",
        "OPT1",
        "OPT2",
        "OPT3",
        "OPT4",
        "OPT5",
        "OPT6",
        "POWER_GND",
    ]
    rows = []
    centers = {}
    pitch = 1.27
    start = y_center_mm - pitch * (len(nets) - 1) / 2
    for i, net in enumerate(nets, 1):
        y = start + (i - 1) * pitch
        row = pad_row(prefix, net, x_mm, y, i, layer=2, smd=True, w_mm=1.7, h_mm=0.55, hole_mm=0)
        row[1]["padAngle"] = 0
        rows.append(row)
        centers[net + f"#{i}"] = (row[1]["centerX"], row[1]["centerY"])
        centers.setdefault(net, (row[1]["centerX"], row[1]["centerY"]))
    return rows, centers


def oled_pads(prefix, x0_mm, y_mm):
    nets = ["POWER_GND", "3V3", "OLED_SCL", "OLED_SDA"]
    names = ["GND", "VCC", "SCL", "SDA"]
    rows = []
    centers = {}
    for i, (net, name) in enumerate(zip(nets, names), 1):
        x = x0_mm + (i - 1) * 2.54
        row = pad_row(prefix, net, x, y_mm, name, layer=12, smd=False, w_mm=1.8, h_mm=1.8, hole_mm=0.9)
        rows.append(row)
        centers[net] = (row[1]["centerX"], row[1]["centerY"])
    return rows, centers


def line_rows(prefix, net, points_mm, layer=2, width=TRACE_W):
    rows = []
    pts = [xy_mm(x, y) for x, y in points_mm]
    for idx, ((x1, y1), (x2, y2)) in enumerate(zip(pts, pts[1:]), 1):
        if abs(x1 - x2) < 0.01 and abs(y1 - y2) < 0.01:
            continue
        meta = {"type": "LINE", "ticket": 1, "id": f"{prefix}_{idx:03d}_{uid(6)}"}
        payload = {
            "partitionId": "",
            "groupId": 0,
            "netName": net,
            "layerId": layer,
            "startX": round(x1, 4),
            "startY": round(y1, 4),
            "endX": round(x2, 4),
            "endY": round(y2, 4),
            "width": width,
            "locked": False,
            "zIndex": 1,
        }
        rows.append((meta, payload))
    return rows


def line_abs_rows(prefix, net, points, layer=2, width=TRACE_W):
    rows = []
    for idx, ((x1, y1), (x2, y2)) in enumerate(zip(points, points[1:]), 1):
        if abs(x1 - x2) < 0.01 and abs(y1 - y2) < 0.01:
            continue
        rows.append((
            {"type": "LINE", "ticket": 1, "id": f"{prefix}_{idx:03d}_{uid(6)}"},
            {
                "partitionId": "",
                "groupId": 0,
                "netName": net,
                "layerId": layer,
                "startX": round(x1, 4),
                "startY": round(y1, 4),
                "endX": round(x2, 4),
                "endY": round(y2, 4),
                "width": width,
                "locked": False,
                "zIndex": 1,
            },
        ))
    return rows


def via_row(prefix, net, x_mm, y_mm):
    x, y = xy_mm(x_mm, y_mm)
    return (
        {"type": "VIA", "ticket": 1, "id": f"{prefix}_{uid(8)}"},
        {
            "partitionId": "",
            "groupId": 0,
            "netName": net,
            "ruleName": "",
            "centerX": round(x, 4),
            "centerY": round(y, 4),
            "holeDiameter": mm_to_mil(0.30),
            "viaDiameter": mm_to_mil(0.65),
            "viaType": "NORMAL",
            "topSolderExpansion": -1000,
            "bottomSolderExpansion": -1000,
            "locked": False,
            "unusedInnerLayers": [],
        },
    )


def to_mm_point(pt):
    return pt[0] / MM, (pt[1] + BOARD_MIL) / MM


def route_manhattan(prefix, net, start_abs, end_abs, lane_x_mm=None, lane_y_mm=None, layer=2):
    sx, sy = to_mm_point(start_abs)
    ex, ey = to_mm_point(end_abs)
    if lane_x_mm is not None:
        rows = []
        if abs(sx - lane_x_mm) > 0.01:
            rows.extend(line_rows(f"{prefix}_b1", net, [(sx, sy), (lane_x_mm, sy)], layer=2))
        if abs(sy - ey) > 0.01:
            rows.append(via_row(f"{prefix}_v1", net, lane_x_mm, sy))
            rows.extend(line_rows(f"{prefix}_t", net, [(lane_x_mm, sy), (lane_x_mm, ey)], layer=1))
            rows.append(via_row(f"{prefix}_v2", net, lane_x_mm, ey))
        if abs(ex - lane_x_mm) > 0.01:
            rows.extend(line_rows(f"{prefix}_b2", net, [(lane_x_mm, ey), (ex, ey)], layer=2))
        return rows
    elif lane_y_mm is not None:
        pts = [(sx, sy), (sx, lane_y_mm), (ex, lane_y_mm), (ex, ey)]
    else:
        pts = [(sx, sy), (ex, sy), (ex, ey)]
    return line_rows(prefix, net, pts, layer=layer)


def route_channel_x(prefix, net, start_abs, end_abs, lane_x_mm, approach_y_mm, pre_x_mm=None, escape_y_mm=None):
    sx, sy = to_mm_point(start_abs)
    ex, ey = to_mm_point(end_abs)
    if pre_x_mm is None:
        pre_x_mm = ex - 2.0 if ex >= lane_x_mm else ex + 2.0
    pre_x_mm = max(2.0, min(98.0, pre_x_mm))
    rows = []
    if escape_y_mm is not None and abs(escape_y_mm - sy) > 0.01:
        rows.append(via_row(f"{prefix}_v0", net, sx, sy))
        rows.extend(line_rows(f"{prefix}_t0", net, [(sx, sy), (sx, escape_y_mm)], layer=1))
        rows.append(via_row(f"{prefix}_v0b", net, sx, escape_y_mm))
        start_y = escape_y_mm
    else:
        start_y = sy
    rows.extend(line_rows(f"{prefix}_b1", net, [(sx, start_y), (lane_x_mm, start_y)], layer=2))
    rows.append(via_row(f"{prefix}_v1", net, lane_x_mm, start_y))
    rows.extend(line_rows(f"{prefix}_t1", net, [(lane_x_mm, start_y), (lane_x_mm, approach_y_mm)], layer=1))
    rows.append(via_row(f"{prefix}_v2", net, lane_x_mm, approach_y_mm))
    rows.extend(line_rows(f"{prefix}_b2", net, [(lane_x_mm, approach_y_mm), (pre_x_mm, approach_y_mm)], layer=2))
    rows.append(via_row(f"{prefix}_v3", net, pre_x_mm, approach_y_mm))
    rows.extend(line_rows(f"{prefix}_t2", net, [(pre_x_mm, approach_y_mm), (pre_x_mm, ey)], layer=1))
    rows.append(via_row(f"{prefix}_v4", net, pre_x_mm, ey))
    rows.extend(line_rows(f"{prefix}_b3", net, [(pre_x_mm, ey), (ex, ey)], layer=2))
    return rows


def rect_poly_path(x0, y0, x1, y1):
    return [x0, y1, "L", x1, y1, x1, y0, x0, y0, x0, y1]


def board_outline_rows():
    r = mm_to_mil(7)
    w = BOARD_MIL
    h = BOARD_MIL
    path = [
        r, 0,
        "L", w - r, 0,
        "ARC", -90, w, -r,
        "L", w, -h + r,
        "ARC", -90, w - r, -h,
        "L", r, -h,
        "ARC", -90, 0, -h + r,
        "L", 0, -r,
        "ARC", -90, r, 0,
    ]
    return [(
        {"type": "POLY", "ticket": 1, "id": "board_outline"},
        {
            "layerId": 11,
            "groupId": "",
            "locked": False,
            "zIndex": 1,
            "partitionId": None,
            "polyType": "BOARD_OUTLINE",
            "netName": "",
            "width": 5.90551,
            "path": [round(v, 4) if isinstance(v, float) else v for v in path],
            "specialColor": None,
        },
    )]


def pour_rows():
    margin = mm_to_mil(1.0)
    x0 = margin
    x1 = BOARD_MIL - margin
    y0 = -BOARD_MIL + margin
    y1 = -margin
    return [(
        {"type": "POUR", "ticket": 1, "id": "pour_gnd"},
        {
            "partitionId": "",
            "groupId": 0,
            "netName": "POWER_GND",
            "layerId": 2,
            "width": 0.2,
            "name": "POUR_GND_BOTTOM",
            "order": 1,
            "path": [rect_poly_path(x0, y0, x1, y1)],
            "pourType": {"pourType": "SOLID", "fineness": 0},
            "keepIsland": False,
            "locked": False,
            "zIndex": 900,
        },
    )]


def string_row(text, x_mm, y_mm, layer=3, size=1.2, angle=0):
    x, y = xy_mm(x_mm, y_mm)
    return (
        {"type": "STRING", "ticket": 1, "id": f"str_{uid(8)}"},
        {
            "layerId": layer,
            "groupId": "",
            "locked": False,
            "zIndex": 1,
            "partitionId": None,
            "x": round(x, 4),
            "y": round(y, 4),
            "text": text,
            "origin": "CENTER_MIDDLE",
            "fontFamily": "default",
            "fontSize": mm_to_mil(size),
            "strokeWidth": 5.90551,
            "italic": False,
            "expansion": 0,
            "angle": angle,
            "reverse": False,
            "mirror": False,
            "specialColor": None,
        },
    )


def net_rows(nets):
    return [({"type": "NET", "ticket": 1, "id": dumps(["NET", n])}, None) for n in nets]


def sch_common_payload():
    return {
        "partId": "",
        "groupId": 0,
        "locked": False,
    }


def sch_text(text, x, y, size=14, bold=False, align=0):
    payload = sch_common_payload()
    payload.update({
        "zIndex": 10,
        "positionX": x,
        "positionY": y,
        "rotation": 0,
        "value": text,
        "color": None,
        "fillColor": None,
        "fontFamily": "default",
        "fontSize": size,
        "strikeout": False,
        "underline": False,
        "italic": False,
        "fontWeight": bool(bold),
        "vAlign": 1,
        "hAlign": align,
    })
    return ({"type": "TEXT", "ticket": 1, "id": f"sch_text_{uid(8)}"}, payload)


def sch_rect(x1, y1, x2, y2):
    payload = sch_common_payload()
    payload.update({
        "zIndex": 1,
        "dotX1": x1,
        "dotY1": y1,
        "dotX2": x2,
        "dotY2": y2,
        "radiusX": 0,
        "radiusY": 0,
        "rotation": 0,
        "strokeColor": None,
        "strokeStyle": 0,
        "fillColor": "",
        "strokeWidth": None,
        "fillStyle": 1,
    })
    return ({"type": "RECT", "ticket": 1, "id": f"sch_rect_{uid(8)}"}, payload)


def sch_wire(net, points):
    wire_id = f"sch_wire_{uid(8)}"
    payload = sch_common_payload()
    payload.update({
        "zIndex": 2,
        "dots": [[coord for point in points for coord in point]],
        "strokeColor": None,
        "strokeStyle": 0,
        "fillColor": "",
        "strokeWidth": None,
        "fillStyle": 1,
    })
    attr = sch_common_payload()
    attr.update({
        "zIndex": 3,
        "parentId": wire_id,
        "key": "NET",
        "value": net,
        "keyVisible": False,
        "valueVisible": True,
        "positionX": points[0][0] + 6,
        "positionY": points[0][1] - 8,
        "rotation": 0,
        "color": None,
        "fillColor": None,
        "fontFamily": "default",
        "fontSize": 10,
        "strikeout": False,
        "underline": False,
        "italic": False,
        "fontWeight": False,
        "vAlign": 1,
        "hAlign": 0,
    })
    return [
        ({"type": "WIRE", "ticket": 1, "id": wire_id}, payload),
        ({"type": "ATTR", "ticket": 1, "id": f"sch_attr_{uid(8)}"}, attr),
    ]


def build_schematic_source(side, doc_uuid):
    rows = [
        (
            {"type": "DOCHEAD", "ticket": 1},
            {"docType": "SCH_PAGE", "uuid": doc_uuid, "client": "codex-split-generator"},
        ),
        (
            {"type": "CANVAS", "ticket": 2, "id": "CANVAS"},
            {"originX": 0, "originY": 0, "unit": "0.01inch"},
        ),
    ]

    if side == "left":
        title = "pcb-hitbox-joy-left-100x100 schematic overview"
        blocks = [
            ("CN1 JST-XH 5Pin joystick", 80, 110, 250, 230),
            ("FFC 12Pin to right board", 430, 90, 610, 270),
            ("Left switches", 80, 310, 610, 520),
        ]
        nets = [
            ("POWER_GND", "CN1-1, FFC-1/12, switch common"),
            ("LEFT", "CN1-2, SW7, FFC-2"),
            ("RIGHT", "CN1-3, SW9, FFC-3"),
            ("DOWN", "CN1-4, SW8, FFC-4"),
            ("UP", "CN1-5, SW18, FFC-5"),
            ("OPT1", "SW1, FFC-6"),
            ("OPT2", "SW2, FFC-7"),
            ("OPT3", "SW3, FFC-8"),
            ("OPT4", "SW4, FFC-9"),
            ("OPT5", "SW5, FFC-10"),
            ("OPT6", "SW6, FFC-11"),
        ]
    else:
        title = "pcb-hitbox-joy-right-100x100 schematic overview"
        blocks = [
            ("FFC 12Pin from left board", 70, 90, 250, 300),
            ("RP2040-Zero bottom side", 390, 80, 620, 390),
            ("0.91 OLED I2C front side", 70, 420, 300, 520),
            ("Right action switches", 390, 430, 620, 590),
        ]
        nets = [
            ("POWER_GND", "FFC-1/12, A1-23, OLED-GND"),
            ("3V3", "A1-21, OLED-VCC"),
            ("OLED_SCL", "A1-2, OLED-SCL"),
            ("OLED_SDA", "A1-1, OLED-SDA"),
            ("LEFT", "FFC-2, A1-14"),
            ("RIGHT", "FFC-3, A1-12"),
            ("DOWN", "FFC-4, A1-13"),
            ("UP", "FFC-5, A1-11"),
            ("OPT1", "FFC-6, A1-15"),
            ("OPT2", "FFC-7, A1-16"),
            ("OPT3", "FFC-8, A1-17"),
            ("OPT4", "FFC-9, A1-18"),
            ("OPT5", "FFC-10, A1-19"),
            ("OPT6", "FFC-11, A1-20"),
            ("TRIANGLE", "SW11, A1-7"),
            ("CIRCLE", "SW15, A1-8"),
            ("SQUARE", "SW10, A1-9"),
            ("CROSS", "SW14, A1-10"),
            ("L1", "SW13, A1-3"),
            ("L2", "SW17, A1-4"),
            ("R1", "SW12, A1-5"),
            ("R2", "SW16, A1-6"),
        ]

    rows.append(sch_text(title, 60, 50, size=18, bold=True))
    for label, x1, y1, x2, y2 in blocks:
        rows.append(sch_rect(x1, y1, x2, y2))
        rows.append(sch_text(label, x1 + 10, y1 + 22, size=12))

    y = 650
    rows.append(sch_text("Net connection summary", 60, y - 35, size=15, bold=True))
    for idx, (net, desc) in enumerate(nets):
        yy = y + idx * 28
        rows.extend(sch_wire(net, [(80, yy), (260, yy)]))
        rows.append(sch_text(net, 90, yy - 12, size=10))
        rows.append(sch_text(desc, 290, yy - 12, size=10))

    ret = []
    for i, (meta, payload) in enumerate(rows, 1):
        meta = copy.deepcopy(meta)
        meta["ticket"] = i
        ret.append(serialize(meta, payload))
    return "\n".join(ret)


def build_pcb_source(rows, dynamic_rows, nets, doc_uuid, title):
    drop = {"COMPONENT", "ATTR", "ELE_PLACEHOLDER", "PAD_NET", "POLY", "STRING", "LINE", "VIA", "POUR", "POURED", "NET"}
    out = []
    now = int(time.time() * 1000)
    for meta, payload in rows:
        typ = meta.get("type")
        if typ in drop:
            continue
        meta = copy.deepcopy(meta)
        payload = copy.deepcopy(payload)
        if typ == "DOCHEAD" and isinstance(payload, dict):
            payload["uuid"] = doc_uuid
            payload["updateTime"] = now
            payload["version"] = str(now)
        out.append((meta, payload))
    out.extend(net_rows(nets))
    out.extend(board_outline_rows())
    out.extend(dynamic_rows)
    out.extend(pour_rows())
    # Reticket monotonically to keep EasyEDA happy.
    ret = []
    for i, (meta, payload) in enumerate(out, 1):
        meta = copy.deepcopy(meta)
        meta["ticket"] = i
        if "firstTicket" in meta:
            meta["firstTicket"] = i
        ret.append(serialize(meta, payload))
    return "\n".join(ret)


def component_position_map(side):
    if side == "left":
        # Preserve the original Flatbox rev5 left-side geometry as much as a
        # 100x100 board allows. The values are an affine projection of the
        # source pcb-hitbox-joy.eprj2 CN1/SW1..SW9/SW18 positions, with a little
        # extra margin for the bottom-right mounting hole.
        return {
            "SW1": (15.6, 92.0, 90, 1),
            "SW2": (24.3, 92.0, 90, 1),
            "SW3": (33.1, 92.0, 90, 1),
            "SW4": (44.4, 92.0, 90, 1),
            "SW5": (53.2, 92.0, 90, 1),
            "SW6": (61.9, 92.0, 90, 1),
            "SW18": (82.0, 14.0, 0, 1),
            "SW7": (17.9, 72.1, 0, 1),
            "SW8": (43.4, 72.0, 0, 1),
            "SW9": (66.7, 61.8, 0, 1),
            "CN1": (10.0, 45.5, -270, 1),
            "H1": (7, 7, 0, 1),
            "H2": (93, 7, 0, 1),
            "H3": (7, 93, 0, 1),
            "H4": (93, 93, 0, 1),
        }
    # The action button cluster is projected from the source SW10..SW17
    # positions into x=12..88 and visual top y=23..65. A1 and OLED are new
    # placement decisions: keep A1 on the bottom side near the USB/top edge,
    # but low enough that the RP2040-Zero footprint pads stay inside 100 mm.
    return {
        "A1": (74.0, 84.0, 0, 2),
        "SW11": (39.1, 69.9, 0, 1),      # TRIANGLE
        "SW12": (63.6, 70.0, 0, 1),      # R1
        "SW13": (88.0, 69.8, 0, 1),      # L1
        "SW14": (12.0, 28.0, 0, 1),      # CROSS
        "SW15": (34.4, 38.9, 0, 1),      # CIRCLE
        "SW16": (58.8, 38.9, 0, 1),      # R2
        "SW10": (16.7, 58.5, 0, 1),      # SQUARE
        "SW17": (83.4, 38.9, 0, 1),      # L2
        "H1": (7, 7, 0, 1),
        "H2": (93, 7, 0, 1),
        "H3": (7, 93, 0, 1),
        "H4": (93, 93, 0, 1),
    }


def make_side(side, rows, by_designator, footprint_pads):
    posmap = component_position_map(side)
    comps = {}
    dyn = []
    for d, (x, y, ang, layer) in posmap.items():
        source_d = d
        # Reuse existing mounting-hole components; only four are needed per board.
        if d.startswith("H"):
            source_d = d
        comp = clone_component(d, by_designator[source_d], x, y, ang, layer)
        comps[d] = comp

    if side == "right":
        # Add the OLED nets to otherwise unused RP2040-Zero edge pads before
        # serializing component rows.
        a1 = comps["A1"]
        for _, payload, arr in a1["padnets"]:
            if isinstance(payload, dict):
                if arr[2] == "1":
                    payload["padNet"] = "OLED_SDA"
                elif arr[2] == "2":
                    payload["padNet"] = "OLED_SCL"
                elif arr[2] == "21":
                    payload["padNet"] = "3V3"
                elif arr[2] == "23":
                    payload["padNet"] = "POWER_GND"
                elif payload.get("padNet") == "power_GND":
                    payload["padNet"] = "POWER_GND"

    for comp in comps.values():
        dyn.extend(make_component_rows(comp))

    if side == "left":
        ffc_rows_, ffc = ffc_pads("LFFC", 96.0, FFC_Y_MM)
        dyn.extend(ffc_rows_)
        dyn.extend([
            string_row("FFC 1:GND 2:L 3:R 4:D 5:U 6-11:OPT 12:GND", 58, 52, layer=9, size=1.0),
            string_row("CN1 JOYSTICK", 13, 78, layer=3, size=1.1, angle=90),
        ])
        # Route FFC to switches and CN1.
        signal_to_switch = {
            "LEFT": "SW7",
            "DOWN": "SW8",
            "RIGHT": "SW9",
            "UP": "SW18",
            "OPT1": "SW1",
            "OPT2": "SW2",
            "OPT3": "SW3",
            "OPT4": "SW4",
            "OPT5": "SW5",
            "OPT6": "SW6",
        }
        lanes = {"LEFT": 88, "RIGHT": 84, "DOWN": 80, "UP": 76, "OPT1": 72, "OPT2": 68, "OPT3": 64, "OPT4": 60, "OPT5": 56, "OPT6": 52}
        approach = {"LEFT": 62, "RIGHT": 59, "DOWN": 56, "UP": 53, "OPT1": 86, "OPT2": 83, "OPT3": 80, "OPT4": 77, "OPT5": 74, "OPT6": 71}
        pre = {"LEFT": 18, "RIGHT": 65, "DOWN": 42, "UP": 48, "OPT1": 10, "OPT2": 25, "OPT3": 40, "OPT4": 55, "OPT5": 70, "OPT6": 85}
        cn_lanes = {"LEFT": 94, "RIGHT": 91, "DOWN": 89.5, "UP": 85}
        cn_approach = {"LEFT": 37, "RIGHT": 40, "DOWN": 43, "UP": 46}
        cn_pre = {"LEFT": 7, "RIGHT": 10, "DOWN": 13, "UP": 16}
        for net, sw in signal_to_switch.items():
            start = ffc[net]
            end = abs_component_pad(comps[sw], footprint_pads, net)
            dyn.extend(route_channel_x(f"L_{net}_SW", net, start, end, lanes[net], approach[net], pre_x_mm=pre[net]))
            if net in {"LEFT", "RIGHT", "DOWN", "UP"}:
                cn = abs_component_pad(comps["CN1"], footprint_pads, net)
                dyn.extend(route_channel_x(f"L_{net}_CN", net, start, cn, cn_lanes[net], cn_approach[net], pre_x_mm=cn_pre[net]))
        nets = ["POWER_GND", "LEFT", "RIGHT", "DOWN", "UP", "OPT1", "OPT2", "OPT3", "OPT4", "OPT5", "OPT6"]
    else:
        ffc_rows_, ffc = ffc_pads("RFFC", 4.0, FFC_Y_MM)
        dyn.extend(ffc_rows_)
        oled_rows_, oled = oled_pads("OLED", 18.0, 84.0)
        dyn.extend(oled_rows_)
        dyn.extend([
            string_row("0.91 OLED", 27, 74, layer=3, size=1.2),
            string_row("GND VCC SCL SDA", 29.5, 87.2, layer=3, size=0.9),
            string_row("RP2040-Zero BOTTOM", 62, 96, layer=9, size=1.0),
            string_row("USB-C TOP EDGE", 72, 98, layer=3, size=1.0),
        ])
        a1 = comps["A1"]
        # Route left FFC nets to A1 pins.
        a1_pin_for_net = {
            "LEFT": 14,
            "RIGHT": 12,
            "DOWN": 13,
            "UP": 11,
            "OPT1": 15,
            "OPT2": 16,
            "OPT3": 17,
            "OPT4": 18,
            "OPT5": 19,
            "OPT6": 20,
            "L1": 3,
            "L2": 4,
            "R1": 5,
            "R2": 6,
            "TRIANGLE": 7,
            "CIRCLE": 8,
            "SQUARE": 9,
            "CROSS": 10,
            "OLED_SDA": 1,
            "OLED_SCL": 2,
            "3V3": 21,
            "POWER_GND": 23,
        }
        ffc_lanes = {
            "LEFT": 9, "RIGHT": 12, "DOWN": 15, "UP": 18,
            "OPT1": 21, "OPT2": 24, "OPT3": 27, "OPT4": 30, "OPT5": 33, "OPT6": 36,
        }
        ffc_approach = {
            "LEFT": 14, "RIGHT": 17, "DOWN": 20, "UP": 23,
            "OPT1": 26, "OPT2": 29, "OPT3": 32, "OPT4": 35, "OPT5": 38, "OPT6": 41,
        }
        ffc_pre = {"LEFT": 61.8, "RIGHT": 56.8, "DOWN": 59.3, "UP": 54.2, "OPT1": 65, "OPT2": 69, "OPT3": 71, "OPT4": 74, "OPT5": 77, "OPT6": 80}
        for net in ["LEFT", "RIGHT", "DOWN", "UP", "OPT1", "OPT2", "OPT3", "OPT4", "OPT5", "OPT6"]:
            start = ffc[net]
            end = abs_component_pad(a1, footprint_pads, pin=a1_pin_for_net[net])
            dyn.extend(route_channel_x(f"R_FFC_{net}", net, start, end, ffc_lanes[net], ffc_approach[net], pre_x_mm=ffc_pre[net]))
        switch_for_net = {
            "SQUARE": "SW10",
            "TRIANGLE": "SW11",
            "R1": "SW12",
            "L1": "SW13",
            "CROSS": "SW14",
            "CIRCLE": "SW15",
            "R2": "SW16",
            "L2": "SW17",
        }
        for net, sw in switch_for_net.items():
            start = abs_component_pad(comps[sw], footprint_pads, net)
            end = abs_component_pad(a1, footprint_pads, pin=a1_pin_for_net[net])
            lane = {
                "SQUARE": 92, "TRIANGLE": 88, "R1": 84, "L1": 82.5,
                "CROSS": 76, "CIRCLE": 72, "R2": 70.5, "L2": 64,
            }[net]
            action_approach = {
                "SQUARE": 52, "TRIANGLE": 55, "R1": 58, "L1": 61,
                "CROSS": 64, "CIRCLE": 67, "R2": 70, "L2": 73,
            }[net]
            action_pre = {
                "SQUARE": 46, "TRIANGLE": 46.5, "R1": 50.0, "L1": 54.5,
                "CROSS": 51.0, "CIRCLE": 58, "R2": 61, "L2": 64,
            }[net]
            action_escape = {
                "SQUARE": 18, "TRIANGLE": 69, "R1": 74, "L1": 78,
                "CROSS": 43, "CIRCLE": 47, "R2": 51, "L2": 31,
            }[net]
            dyn.extend(route_channel_x(f"R_SW_{net}", net, start, end, lane, action_approach, pre_x_mm=action_pre, escape_y_mm=action_escape))
        oled_pin_for_net = {"OLED_SDA": 1, "OLED_SCL": 2, "3V3": 21, "POWER_GND": 23}
        for net, start in oled.items():
            end = abs_component_pad(a1, footprint_pads, pin=oled_pin_for_net[net])
            idx = list(oled.keys()).index(net)
            oled_lane = {"POWER_GND": 40, "3V3": 44, "OLED_SCL": 48, "OLED_SDA": 52}[net]
            oled_pre = {"POWER_GND": 65.2, "3V3": 69.2, "OLED_SCL": 50.5, "OLED_SDA": 46.8}[net]
            dyn.extend(route_channel_x(
                f"R_OLED_{net}", net, start, end,
                oled_lane,
                88 - idx * 3,
                pre_x_mm=oled_pre,
                escape_y_mm=91 + idx * 1.2,
            ))
        nets = [
            "POWER_GND", "3V3", "OLED_SDA", "OLED_SCL",
            "LEFT", "RIGHT", "DOWN", "UP", "OPT1", "OPT2", "OPT3", "OPT4", "OPT5", "OPT6",
            "L1", "L2", "R1", "R2", "TRIANGLE", "CIRCLE", "SQUARE", "CROSS",
        ]
    return dyn, nets, comps


def replace_project_ids(db_path, project_name):
    con = sqlite3.connect(db_path)
    cur = con.cursor()
    old_project = cur.execute("select uuid from projects limit 1").fetchone()[0]
    old_branch = cur.execute("select branch_uuid from projects limit 1").fetchone()[0]
    old_sheet = cur.execute("select uuid from documents where docType=1 limit 1").fetchone()[0]
    old_pcb = cur.execute("select uuid from documents where docType=3 limit 1").fetchone()[0]
    old_sch = cur.execute("select uuid from schematics limit 1").fetchone()[0]
    old_panel = "520e555b08510a4e"
    old_board = "7fdfaf2344db6de0"
    mapping = {
        old_project: uuid.uuid4().hex + uuid.uuid4().hex,
        old_branch: uuid.uuid4().hex,
        "82e488ce7a624c69b88d37c245050078": uuid.uuid4().hex,
        old_sheet: uid(16),
        old_pcb: uid(16),
        old_sch: uid(16),
        old_panel: uid(16),
        old_board: uid(16),
    }
    tables = [row[0] for row in cur.execute("select name from sqlite_master where type='table'").fetchall()]
    for table in tables:
        cols = cur.execute(f"pragma table_info({table})").fetchall()
        text_cols = [c[1] for c in cols if c[2].upper() in {"TEXT", "VARCHAR", "CHAR", "DATETIME"} or "varchar" in c[2].lower()]
        for col in text_cols:
            for old, new in mapping.items():
                try:
                    cur.execute(f'update "{table}" set "{col}"=replace("{col}", ?, ?) where "{col}" is not null', (old, new))
                except sqlite3.OperationalError:
                    pass
    cur.execute("update projects set name=?", (project_name,))
    # Human-facing names.
    cur.execute("update projects set boards=?", (json.dumps({mapping[old_board]: "Board1"}, separators=(",", ":")),))
    cur.execute("update documents set title='pcb1', display_title='PCB1' where docType=3")
    cur.execute("update documents set title='p1', display_title='P1' where docType=1")
    con.commit()
    new_pcb = mapping[old_pcb]
    new_sheet = mapping[old_sheet]
    con.close()
    return new_pcb, new_sheet


def write_project(out_path, project_name, pcb_source, side):
    shutil.copy2(SRC, out_path)
    new_pcb_uuid, new_sheet_uuid = replace_project_ids(out_path, project_name)
    con = sqlite3.connect(out_path)
    cur = con.cursor()
    # Ensure DOCHEAD uuid matches the newly replaced PCB uuid.
    rows = parse_rows(pcb_source)
    for meta, payload in rows:
        if meta.get("type") == "DOCHEAD" and isinstance(payload, dict):
            payload["uuid"] = new_pcb_uuid
    final_source = "\n".join(serialize(m, p) for m, p in rows)
    cur.execute("update documents set dataStr=?, updated_at=datetime('now') where docType=3", (final_source,))
    cur.execute(
        "update documents set dataStr=?, updated_at=datetime('now') where docType=1",
        (build_schematic_source(side, new_sheet_uuid),),
    )
    con.commit()
    con.close()
    return new_pcb_uuid


def segment_intersection(a, b, c, d):
    def orient(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    def onseg(p, q, r):
        return min(p[0], r[0]) - 1e-6 <= q[0] <= max(p[0], r[0]) + 1e-6 and min(p[1], r[1]) - 1e-6 <= q[1] <= max(p[1], r[1]) + 1e-6
    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)
    if abs(o1) < 1e-6 and onseg(a, c, b):
        return True
    if abs(o2) < 1e-6 and onseg(a, d, b):
        return True
    if abs(o3) < 1e-6 and onseg(c, a, d):
        return True
    if abs(o4) < 1e-6 and onseg(c, b, d):
        return True
    return (o1 > 0) != (o2 > 0) and (o3 > 0) != (o4 > 0)


def validate_project(path):
    con = sqlite3.connect(path)
    cur = con.cursor()
    pcb = cur.execute("select dataStr from documents where docType=3 limit 1").fetchone()[0]
    schematic = cur.execute("select dataStr from documents where docType=1 limit 1").fetchone()[0]
    rows = parse_rows(pcb)
    counts = collections.Counter(m.get("type") for m, _ in rows)
    board = []
    pads = []
    lines = []
    strings = []
    components = {}
    for meta, payload in rows:
        if meta.get("type") == "POLY" and isinstance(payload, dict) and payload.get("polyType") == "BOARD_OUTLINE":
            path_items = payload.get("path", [])
            i = 0
            while i < len(path_items):
                item = path_items[i]
                if item == "L":
                    if i + 2 < len(path_items):
                        board.append((path_items[i + 1], path_items[i + 2]))
                    i += 3
                    continue
                if item == "ARC":
                    if i + 3 < len(path_items):
                        board.append((path_items[i + 2], path_items[i + 3]))
                    i += 4
                    continue
                if isinstance(item, (int, float)) and i + 1 < len(path_items) and isinstance(path_items[i + 1], (int, float)):
                    board.append((item, path_items[i + 1]))
                    i += 2
                    continue
                i += 1
        if meta.get("type") == "COMPONENT" and isinstance(payload, dict):
            components[meta["id"]] = {"payload": payload, "attrs": []}
        if meta.get("type") == "ATTR" and isinstance(payload, dict) and payload.get("parentId") in components:
            components[payload["parentId"]]["attrs"].append(payload)
        if meta.get("type") == "PAD" and isinstance(payload, dict):
            pads.append(payload)
        if meta.get("type") == "LINE" and isinstance(payload, dict):
            lines.append(payload)
        if meta.get("type") == "STRING" and isinstance(payload, dict):
            strings.append(payload)
    xs = [p[0] for p in board]
    ys = [p[1] for p in board]
    size = ((max(xs) - min(xs)) / MM, (max(ys) - min(ys)) / MM)
    bounds = (min(xs), min(ys), max(xs), max(ys))

    def inside(x, y, margin=1.0):
        return bounds[0] - margin <= x <= bounds[2] + margin and bounds[1] - margin <= y <= bounds[3] + margin

    out_pads = []
    for p in pads:
        x = p["centerX"] / MM
        y = (p["centerY"] + BOARD_MIL) / MM
        if x < -0.01 or x > BOARD_MM + 0.01 or y < -0.01 or y > BOARD_MM + 0.01:
            out_pads.append((p.get("num"), p.get("netName"), x, y))
    out_designators = []
    for comp in components.values():
        for attr in comp["attrs"]:
            if attr.get("key") != "Designator":
                continue
            if not inside(attr.get("x", 0), attr.get("y", 0)):
                out_designators.append(attr.get("value"))
    out_strings = [
        payload.get("text")
        for payload in strings
        if not inside(payload.get("x", 0), payload.get("y", 0))
    ]
    intersections = []
    by_layer = collections.defaultdict(list)
    for line in lines:
        a = (line["startX"], line["startY"])
        b = (line["endX"], line["endY"])
        by_layer[line["layerId"]].append((line["netName"], a, b, line["id"] if "id" in line else ""))
    for layer, segs in by_layer.items():
        for i in range(len(segs)):
            for j in range(i + 1, len(segs)):
                n1, a, b, id1 = segs[i]
                n2, c, d, id2 = segs[j]
                if n1 == n2:
                    continue
                if a in (c, d) or b in (c, d):
                    continue
                if segment_intersection(a, b, c, d):
                    intersections.append((layer, n1, n2))
                    if len(intersections) > 20:
                        break
            if len(intersections) > 20:
                break
    con.close()
    return {
        "counts": dict(counts),
        "size": size,
        "out_pads": out_pads,
        "out_designators": out_designators,
        "out_strings": out_strings,
        "intersections": intersections,
        "schematic_length": len(schematic),
    }


def main():
    if not SRC.exists():
        raise SystemExit(f"missing source: {SRC}")
    stamp = time.strftime('%Y%m%d-%H%M%S')
    backup = SRC.with_suffix(SRC.suffix + f".bak-split-{stamp}")
    shutil.copy2(SRC, backup)
    output_backups = []
    for out in (LEFT_OUT, RIGHT_OUT):
        if out.exists():
            out_backup = out.with_suffix(out.suffix + f".bak-regen-{stamp}")
            shutil.copy2(out, out_backup)
            output_backups.append(str(out_backup))
    pcb, rows, libs = load_project()
    by_designator, footprint_pads = index_source(rows, libs)
    left_dyn, left_nets, _ = make_side("left", rows, by_designator, footprint_pads)
    right_dyn, right_nets, _ = make_side("right", rows, by_designator, footprint_pads)
    left_src = build_pcb_source(rows, left_dyn, left_nets, "LEFTPCBPLACEHOLDER", "left")
    right_src = build_pcb_source(rows, right_dyn, right_nets, "RIGHTPCBPLACEHOLDER", "right")
    write_project(LEFT_OUT, "pcb-hitbox-joy-left-100x100", left_src, "left")
    write_project(RIGHT_OUT, "pcb-hitbox-joy-right-100x100", right_src, "right")
    report = {
        "backup": str(backup),
        "output_backups": output_backups,
        "left": str(LEFT_OUT),
        "right": str(RIGHT_OUT),
        "left_check": validate_project(LEFT_OUT),
        "right_check": validate_project(RIGHT_OUT),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
