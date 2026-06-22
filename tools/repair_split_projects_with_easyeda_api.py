import collections
import heapq
import json
import math
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import generate_split_100x100 as gen


ROOT = Path(__file__).resolve().parents[1]
LEFT_PROJECT = ROOT / "pcb-hitbox-joy-left-100x100.eprj2"
RIGHT_PROJECT = ROOT / "pcb-hitbox-joy-right-100x100.eprj2"
BRIDGE = "http://127.0.0.1:49620"
BOARD_MIL = gen.BOARD_MIL
MM = gen.MM
GRID_MM = 0.25
TRACE_WIDTH_MIL = 6.0
VIA_HOLE_MIL = gen.mm_to_mil(0.30)
VIA_DIAMETER_MIL = gen.mm_to_mil(0.65)


def http_json(path, data=None, timeout=60):
    url = f"{BRIDGE}{path}"
    if data is None:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    body = json.dumps(data, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} from {path}: {detail}") from exc


def normalize_net(net):
    if not net:
        return ""
    if net == "power_GND":
        return "POWER_GND"
    return net


def flip_layer_for_bottom_component(layer):
    if layer == 1:
        return 2
    if layer == 2:
        return 1
    if layer == 3:
        return 4
    if layer == 4:
        return 3
    return layer


def apply_local_transform(component_payload, x, y):
    if component_payload.get("layerId") == 2:
        x = -x
    rx, ry = gen.rotate(x, y, component_payload.get("angle", 0) or 0)
    return component_payload["x"] + rx, component_payload["y"] + ry


def pad_shape(default_pad):
    pad_type = (default_pad or {}).get("padType", "ELLIPSE")
    width = float((default_pad or {}).get("width", 60))
    height = float((default_pad or {}).get("height", width))
    if pad_type == "RECT":
        return ["RECT", width, height, float((default_pad or {}).get("radius", 0) or 0)]
    if pad_type == "OVAL":
        return ["OVAL", width, height]
    return ["ELLIPSE", width, height]


def pad_hole(hole):
    hole = hole or {}
    width = float(hole.get("width", 0) or 0)
    height = float(hole.get("height", width) or width)
    if width <= 0 or height <= 0:
        return ["ROUND", 0]
    if hole.get("holeType") == "SLOT" or abs(width - height) > 0.001:
        return ["SLOT", min(width, height), max(width, height)]
    return ["ROUND", width]


def pad_rotation(component_payload, pad_payload):
    angle = float(component_payload.get("angle", 0) or 0) + float(pad_payload.get("padAngle", 0) or 0)
    return round(angle % 360, 4)


def line_segments_from_poly_path(path):
    out_lines = []
    out_arcs = []
    i = 0
    current = None
    while i < len(path):
        item = path[i]
        if isinstance(item, (int, float)) and i + 1 < len(path):
            current = (float(item), float(path[i + 1]))
            i += 2
            continue
        if item == "L":
            i += 1
            while i + 1 < len(path) and isinstance(path[i], (int, float)) and isinstance(path[i + 1], (int, float)):
                target = (float(path[i]), float(path[i + 1]))
                if current is not None:
                    out_lines.append([current[0], current[1], target[0], target[1]])
                current = target
                i += 2
            continue
        if item == "ARC" and current is not None and i + 3 < len(path):
            angle = float(path[i + 1])
            target = (float(path[i + 2]), float(path[i + 3]))
            out_arcs.append([current[0], current[1], target[0], target[1], angle])
            current = target
            i += 4
            continue
        i += 1
    return out_lines, out_arcs


def load_payload(project_path):
    con = sqlite3.connect(project_path)
    pcb_source = con.execute("select dataStr from documents where docType=3 limit 1").fetchone()[0]
    component_libs = {row[0]: row[1] for row in con.execute("select uuid,dataStr from components")}
    con.close()

    rows = gen.parse_rows(pcb_source)
    components = {}
    attrs = collections.defaultdict(dict)
    padnets = collections.defaultdict(list)
    free_pads = []
    route_lines = []
    vias = []
    outline_lines = []
    outline_arcs = []
    pour_polygons = []

    for meta, payload in rows:
        typ = meta.get("type")
        if typ == "COMPONENT" and isinstance(payload, dict):
            components[meta["id"]] = payload
        elif typ == "ATTR" and isinstance(payload, dict):
            attrs[payload.get("parentId")][payload.get("key")] = payload.get("value")
        elif typ == "PAD_NET":
            try:
                arr = json.loads(meta["id"])
            except Exception:
                continue
            padnets[arr[1]].append((arr, payload))
        elif typ == "PAD" and isinstance(payload, dict):
            free_pads.append(payload)
        elif typ == "LINE" and isinstance(payload, dict):
            route_lines.append(payload)
        elif typ == "VIA" and isinstance(payload, dict):
            vias.append(payload)
        elif typ == "POLY" and isinstance(payload, dict) and payload.get("polyType") == "BOARD_OUTLINE":
            lines, arcs = line_segments_from_poly_path(payload.get("path", []))
            outline_lines.extend(lines)
            outline_arcs.extend(arcs)
        elif typ == "POUR" and isinstance(payload, dict):
            for poly in payload.get("path", []):
                pour_polygons.append(poly)

    footprint_pads = {}
    for fp_uuid, source in component_libs.items():
        pads = {}
        for meta, payload in gen.parse_rows(source):
            if meta.get("type") == "PAD" and isinstance(payload, dict):
                pads[meta["id"]] = payload
        footprint_pads[fp_uuid] = pads

    api_pads = []
    comp_summary = {}
    for comp_id, comp_payload in components.items():
        comp_attrs = attrs[comp_id]
        designator = comp_attrs.get("Designator") or comp_id
        footprint = comp_attrs.get("Footprint") or comp_attrs.get("FootprintName")
        pads = footprint_pads.get(footprint, {})
        net_by_pad_id = {}
        for arr, payload in padnets[comp_id]:
            if not isinstance(payload, dict):
                continue
            net = normalize_net(payload.get("padNet"))
            if net:
                net_by_pad_id[arr[3]] = net
        comp_summary[designator] = {"footprint": footprint, "pads": len(pads), "layer": comp_payload.get("layerId")}
        selected_pad_ids = set()
        by_pin = collections.defaultdict(list)
        for arr, payload in padnets[comp_id]:
            if not isinstance(payload, dict):
                continue
            net = normalize_net(payload.get("padNet"))
            pad_id = arr[3]
            if net and pad_id in pads:
                by_pin[str(arr[2])].append(pad_id)
        for candidates in by_pin.values():
            candidates.sort(key=lambda pid: (0 if pads[pid].get("layerId") == 2 else 1, pid))
            selected_pad_ids.add(candidates[0])

        for pad_id, pad_payload in pads.items():
            # The source footprints are "optional" hybrids: they contain both
            # routed pads and alternate pads/mechanical holes. When flattened as
            # free pads, EasyEDA DRC cannot understand the component-level intent
            # and reports the unused alternates as shorts/clearance errors. Keep
            # only the pad actually targeted by the generated routes, plus the
            # four board mounting holes.
            if not designator.startswith("H") and pad_id not in selected_pad_ids:
                continue
            x, y = apply_local_transform(comp_payload, pad_payload.get("centerX", 0), pad_payload.get("centerY", 0))
            layer = int(pad_payload.get("layerId", 12))
            if comp_payload.get("layerId") == 2:
                layer = flip_layer_for_bottom_component(layer)
            num = str(pad_payload.get("num") or f"{designator}.{pad_id}")
            shape = pad_shape(pad_payload.get("defaultPad"))
            if designator == "A1":
                shape = ["RECT", gen.mm_to_mil(1.35), gen.mm_to_mil(1.0), 20.0]
            api_pads.append({
                "source": f"{designator}:{pad_id}",
                "layer": layer,
                "num": num,
                "x": round(x, 4),
                "y": round(y, 4),
                "rotation": pad_rotation(comp_payload, pad_payload),
                "shape": shape,
                "net": net_by_pad_id.get(pad_id, normalize_net(pad_payload.get("netName"))),
                "hole": pad_hole(pad_payload.get("hole")),
                "metallization": bool(pad_payload.get("plated", True)),
            })

    for pad_payload in free_pads:
        api_pads.append({
            "source": str(pad_payload.get("num", "")),
            "layer": int(pad_payload.get("layerId", 12)),
            "num": str(pad_payload.get("num", "")),
            "x": round(float(pad_payload.get("centerX", 0)), 4),
            "y": round(float(pad_payload.get("centerY", 0)), 4),
            "rotation": round(float(pad_payload.get("padAngle", 0) or 0) % 360, 4),
            "shape": pad_shape(pad_payload.get("defaultPad")),
            "net": normalize_net(pad_payload.get("netName")),
            "hole": pad_hole(pad_payload.get("hole")),
            "metallization": bool(pad_payload.get("plated", True)),
        })

    if not outline_lines and not outline_arcs:
        outline_lines = [
            [0, 0, BOARD_MIL, 0],
            [BOARD_MIL, 0, BOARD_MIL, -BOARD_MIL],
            [BOARD_MIL, -BOARD_MIL, 0, -BOARD_MIL],
            [0, -BOARD_MIL, 0, 0],
        ]

    if not pour_polygons:
        margin = gen.mm_to_mil(1.0)
        pour_polygons = [["R", margin, -BOARD_MIL + margin, BOARD_MIL - 2 * margin, BOARD_MIL - 2 * margin, 0, 0]]

    payload = {
        "projectFile": str(project_path),
        "pads": api_pads,
        "lines": [],
        "vias": [{
            "net": normalize_net(via.get("netName")),
            "x": round(float(via.get("centerX", 0)), 4),
            "y": round(float(via.get("centerY", 0)), 4),
            "holeDiameter": float(via.get("holeDiameter", gen.mm_to_mil(0.3)) or gen.mm_to_mil(0.3)),
            "diameter": float(via.get("viaDiameter", gen.mm_to_mil(0.65)) or gen.mm_to_mil(0.65)),
        } for via in vias],
        "outlineLines": outline_lines,
        "outlineArcs": outline_arcs,
        "pours": [{
            "net": "POWER_GND",
            "layer": 2,
            "polygon": poly,
            "name": "POUR_GND_BOTTOM",
            "lineWidth": 6,
        } for poly in pour_polygons],
        "summary": {
            "components": comp_summary,
            "padCount": len(api_pads),
            "lineCount": len(route_lines),
            "viaCount": len(vias),
            "outlineLineCount": len(outline_lines),
            "outlineArcCount": len(outline_arcs),
            "pourCount": len(pour_polygons),
        },
    }
    autoroute_payload(payload)
    return payload


def mil_to_mm_x(x):
    return x / MM


def mil_to_mm_y(y):
    return (y + BOARD_MIL) / MM


def mm_to_board_mil(x_mm, y_mm):
    return round(gen.mm_to_mil(x_mm), 4), round(-BOARD_MIL + gen.mm_to_mil(y_mm), 4)


def pad_layers(layer):
    if int(layer) == 12:
        return (1, 2)
    if int(layer) in (1, 2):
        return (int(layer),)
    return (1, 2)


def pad_dimensions_mm(pad):
    shape = pad.get("shape") or ["ELLIPSE", 60, 60]
    width = float(shape[1] if len(shape) > 1 else 60) / MM
    height = float(shape[2] if len(shape) > 2 else shape[1] if len(shape) > 1 else 60) / MM
    hole = pad.get("hole") or ["ROUND", 0]
    if len(hole) > 1:
        width = max(width, float(hole[1] or 0) / MM)
        height = max(height, float(hole[2] if len(hole) > 2 else hole[1] or 0) / MM)
    return width, height


def grid_cell(x_mm, y_mm):
    return int(round(x_mm / GRID_MM)), int(round(y_mm / GRID_MM))


def cell_mm(ix, iy):
    return ix * GRID_MM, iy * GRID_MM


def segment_cells(a, b):
    ax, ay = a
    bx, by = b
    dx = bx - ax
    dy = by - ay
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        yield ax + round(dx * i / steps), ay + round(dy * i / steps)


def line_of_sight(a, b, layer, net, passable):
    ax, ay = a
    bx, by = b
    if ax != bx and ay != by:
        return False
    for ix, iy in segment_cells(a, b):
        if not passable(ix, iy, layer, net):
            return False
    return True


def simplify_path(states, passable):
    if len(states) <= 2:
        return states
    simplified = [states[0]]
    anchor = states[0]
    prev = states[1]
    for state in states[2:]:
        if state[2] != anchor[2] or not line_of_sight((anchor[0], anchor[1]), (state[0], state[1]), state[2], None, lambda x, y, layer, _net: passable(x, y, layer)):
            simplified.append(prev)
            anchor = prev
        prev = state
    simplified.append(states[-1])
    return simplified


def autoroute_payload(payload):
    n = int(round(100.0 / GRID_MM))
    board_min = 1
    board_max = n - 1
    pad_info = []
    for index, pad in enumerate(payload["pads"]):
        net = normalize_net(pad.get("net"))
        x_mm = mil_to_mm_x(pad["x"])
        y_mm = mil_to_mm_y(pad["y"])
        w_mm, h_mm = pad_dimensions_mm(pad)
        layers = pad_layers(pad.get("layer", 12))
        cx, cy = grid_cell(x_mm, y_mm)
        entry = {
            "index": index,
            "net": net,
            "x_mm": x_mm,
            "y_mm": y_mm,
            "w_mm": w_mm,
            "h_mm": h_mm,
            "layers": layers,
            "cell": (max(0, min(n, cx)), max(0, min(n, cy))),
        }
        pad_info.append(entry)

    track_owner = {}
    via_owner = {}
    clearance_mm = 0.13
    track_expand_cells = 1
    via_expand_cells = 2
    blocked_cache = {}
    cache_epoch = 0

    def bump_cache():
        nonlocal cache_epoch
        cache_epoch += 1
        if len(blocked_cache) > 200000:
            blocked_cache.clear()

    def pad_blocks_cell(pad, ix, iy, layer, net):
        if layer not in pad["layers"]:
            return False
        if pad["net"] and pad["net"] == net:
            return False
        x_mm, y_mm = cell_mm(ix, iy)
        return (
            abs(x_mm - pad["x_mm"]) <= pad["w_mm"] / 2 + clearance_mm and
            abs(y_mm - pad["y_mm"]) <= pad["h_mm"] / 2 + clearance_mm
        )

    def passable(ix, iy, layer, net):
        if ix < board_min or iy < board_min or ix > board_max or iy > board_max:
            return False
        key = (cache_epoch, ix, iy, layer, net)
        cached = blocked_cache.get(key)
        if cached is not None:
            return cached
        for pad in pad_info:
            if pad_blocks_cell(pad, ix, iy, layer, net):
                blocked_cache[key] = False
                return False
        owner = track_owner.get((ix, iy, layer))
        if owner and owner != net:
            blocked_cache[key] = False
            return False
        owner = via_owner.get((ix, iy))
        if owner and owner != net:
            blocked_cache[key] = False
            return False
        blocked_cache[key] = True
        return True

    def target_passable(ix, iy, layer, net):
        if ix < board_min or iy < board_min or ix > board_max or iy > board_max:
            return False
        owner = track_owner.get((ix, iy, layer))
        if owner and owner != net:
            return False
        owner = via_owner.get((ix, iy))
        if owner and owner != net:
            return False
        return True

    def same_net_multilayer_pad_at(ix, iy, net):
        x_mm, y_mm = cell_mm(ix, iy)
        for pad in pad_info:
            if pad["net"] != net or set(pad["layers"]) != {1, 2}:
                continue
            if (
                abs(x_mm - pad["x_mm"]) <= pad["w_mm"] / 2 + 0.05 and
                abs(y_mm - pad["y_mm"]) <= pad["h_mm"] / 2 + 0.05
            ):
                return True
        return False

    def can_place_via(ix, iy, net):
        if same_net_multilayer_pad_at(ix, iy, net):
            return True
        if not passable(ix, iy, 1, net) or not passable(ix, iy, 2, net):
            return False
        for dx in range(-via_expand_cells, via_expand_cells + 1):
            for dy in range(-via_expand_cells, via_expand_cells + 1):
                if dx * dx + dy * dy > via_expand_cells * via_expand_cells + 0.1:
                    continue
                cx = ix + dx
                cy = iy + dy
                if not passable(cx, cy, 1, net) or not passable(cx, cy, 2, net):
                    return False
        return True

    def mark_disc(ix, iy, layer, net, store, radius=track_expand_cells):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if dx * dx + dy * dy <= radius * radius + 0.1:
                    store[(ix + dx, iy + dy, layer)] = net

    def mark_via(ix, iy, net):
        for dx in range(-via_expand_cells, via_expand_cells + 1):
            for dy in range(-via_expand_cells, via_expand_cells + 1):
                if dx * dx + dy * dy <= via_expand_cells * via_expand_cells + 0.1:
                    via_owner[(ix + dx, iy + dy)] = net

    def mark_path(path, net):
        for a, b in zip(path, path[1:]):
            if a[2] != b[2]:
                if not same_net_multilayer_pad_at(a[0], a[1], net):
                    mark_via(a[0], a[1], net)
                continue
            for ix, iy in segment_cells((a[0], a[1]), (b[0], b[1])):
                mark_disc(ix, iy, a[2], net, track_owner)
        bump_cache()

    def astar(net, sources, targets):
        target_set = {(t[0], t[1], t[2]) for t in targets}
        target_xy = [(t[0], t[1]) for t in targets]
        heap = []
        dist = {}
        parent = {}
        for s in sources:
            state = (s[0], s[1], s[2])
            if not passable(*state, net):
                continue
            h = min(abs(state[0] - tx) + abs(state[1] - ty) for tx, ty in target_xy)
            dist[state] = 0
            heapq.heappush(heap, (h, 0, state))
        if not heap:
            return None
        while heap:
            _, cost, state = heapq.heappop(heap)
            if cost != dist.get(state):
                continue
            if state in target_set:
                path = [state]
                while state in parent:
                    state = parent[state]
                    path.append(state)
                path.reverse()
                return path
            ix, iy, layer = state
            neighbors = [
                (ix + 1, iy, layer, 1),
                (ix - 1, iy, layer, 1),
                (ix, iy + 1, layer, 1),
                (ix, iy - 1, layer, 1),
            ]
            other = 2 if layer == 1 else 1
            if can_place_via(ix, iy, net):
                neighbors.append((ix, iy, other, 30))
            for nx, ny, nl, step_cost in neighbors:
                nstate = (nx, ny, nl)
                if nstate in target_set:
                    if not target_passable(nx, ny, nl, net):
                        continue
                elif not passable(nx, ny, nl, net):
                    continue
                ncost = cost + step_cost
                if ncost >= dist.get(nstate, 1 << 30):
                    continue
                dist[nstate] = ncost
                parent[nstate] = state
                h = min(abs(nx - tx) + abs(ny - ty) for tx, ty in target_xy)
                heapq.heappush(heap, (ncost + h, ncost, nstate))
        return None

    lines = []
    vias = []
    failures = []

    def add_line_mm(net, layer, x1_mm, y1_mm, x2_mm, y2_mm):
        x1, y1 = mm_to_board_mil(x1_mm, y1_mm)
        x2, y2 = mm_to_board_mil(x2_mm, y2_mm)
        lines.append({"net": net, "layer": layer, "startX": x1, "startY": y1, "endX": x2, "endY": y2, "width": TRACE_WIDTH_MIL})
        a = grid_cell(x1_mm, y1_mm)
        b = grid_cell(x2_mm, y2_mm)
        for ix, iy in segment_cells(a, b):
            mark_disc(ix, iy, layer, net, track_owner)
        bump_cache()

    def add_via_mm(net, x_mm, y_mm):
        x, y = mm_to_board_mil(x_mm, y_mm)
        vias.append({"net": net, "x": x, "y": y, "holeDiameter": VIA_HOLE_MIL, "diameter": VIA_DIAMETER_MIL})
        ix, iy = grid_cell(x_mm, y_mm)
        mark_via(ix, iy, net)
        bump_cache()

    terminal_by_net = collections.defaultdict(list)
    for pad in pad_info:
        net = pad["net"]
        if not net:
            continue
        x_mm, y_mm = pad["x_mm"], pad["y_mm"]
        source = payload["pads"][pad["index"]].get("source", "")
        shape = payload["pads"][pad["index"]].get("shape", [])
        is_ffc = (
            pad["layers"] == (2,)
            and len(shape) >= 3
            and abs(shape[1] / MM - 1.7) < 0.05
            and abs(shape[2] / MM - 0.55) < 0.05
            and (x_mm < 8 or x_mm > 92)
        )
        is_oled = source in {"GND", "VCC", "SCL", "SDA"} and y_mm > 75
        is_a1 = source.startswith("A1:") and pad["layers"] == (2,)
        is_cn1_direction = source.startswith("CN1:") and net in {"LEFT", "RIGHT", "DOWN", "UP"}
        is_bottom_option = source.startswith("SW") and net in {"OPT1", "OPT2", "OPT3", "OPT4", "OPT5", "OPT6"} and y_mm > 95
        is_left_down_switch = source.startswith("SW8:") and net == "DOWN"
        is_right_action_switch = False
        if is_ffc:
            start_x = x_mm + (pad["w_mm"] / 2 - 0.05 if x_mm < 50 else -pad["w_mm"] / 2 + 0.05)
            end_x = x_mm + (6.0 if x_mm < 50 else -6.0)
            add_line_mm(net, 2, start_x, y_mm, end_x, y_mm)
            cx, cy = grid_cell(end_x, y_mm)
            terminal_by_net[net].append((cx, cy, 2, pad["index"]))
        elif is_cn1_direction:
            end_x = min(99.0, x_mm + 2.5)
            add_line_mm(net, 2, x_mm, y_mm, end_x, y_mm)
            cx, cy = grid_cell(end_x, y_mm)
            terminal_by_net[net].append((cx, cy, 2, pad["index"]))
        elif is_bottom_option:
            end_x = min(99.0, x_mm + 3.0)
            add_line_mm(net, 2, x_mm, y_mm, end_x, y_mm)
            cx, cy = grid_cell(end_x, y_mm)
            terminal_by_net[net].append((cx, cy, 2, pad["index"]))
        elif is_left_down_switch:
            end_y = min(99.0, y_mm + 1.5)
            add_line_mm(net, 2, x_mm, y_mm, x_mm, end_y)
            cx, cy = grid_cell(x_mm, end_y)
            terminal_by_net[net].append((cx, cy, 2, pad["index"]))
        elif is_right_action_switch:
            end_y = max(1.0, y_mm - 3.0)
            add_line_mm(net, 2, x_mm, y_mm, x_mm, end_y)
            add_via_mm(net, x_mm, end_y)
            cx, cy = grid_cell(x_mm, end_y)
            terminal_by_net[net].append((cx, cy, 1, pad["index"]))
        elif is_oled:
            start_y = y_mm - pad["h_mm"] / 2 + 0.05
            end_y = y_mm - 7.0
            add_line_mm(net, 1, x_mm, start_y, x_mm, end_y)
            cx, cy = grid_cell(x_mm, end_y)
            terminal_by_net[net].append((cx, cy, 1, pad["index"]))
        elif is_a1:
            if net in {"UP", "RIGHT", "DOWN", "LEFT", "CROSS"}:
                start_x = x_mm
                start_y = y_mm - pad["h_mm"] / 2 + 0.05
                end_x, end_y = x_mm, max(1.0, y_mm - 2.0)
            elif net in {"L1", "L2", "R1", "R2", "TRIANGLE", "CIRCLE", "SQUARE"}:
                start_x = x_mm - pad["w_mm"] / 2 + 0.05
                start_y = y_mm
                end_x, end_y = max(1.0, x_mm - 3.0), y_mm
            elif x_mm < 50:
                start_x = x_mm - pad["w_mm"] / 2 + 0.05
                start_y = y_mm
                end_x, end_y = max(1.0, x_mm - 3.0), y_mm
            else:
                start_x = x_mm + pad["w_mm"] / 2 - 0.05
                start_y = y_mm
                end_x, end_y = min(99.0, x_mm + 3.0), y_mm
            add_line_mm(net, 2, start_x, start_y, end_x, end_y)
            add_via_mm(net, end_x, end_y)
            cx, cy = grid_cell(end_x, end_y)
            terminal_by_net[net].append((cx, cy, 1, pad["index"]))
        else:
            for layer in pad["layers"]:
                terminal_by_net[net].append((pad["cell"][0], pad["cell"][1], layer, pad["index"]))

    def emit_path(path, net):
        if not path or len(path) < 2:
            return
        simple = []
        for state in path:
            if not simple or simple[-1] != state:
                simple.append(state)
        path = simple
        start = path[0]
        seg_start = start
        prev = start
        prev_dir = None
        for state in path[1:]:
            if state[2] != prev[2]:
                if seg_start != prev:
                    x1, y1 = mm_to_board_mil(*cell_mm(seg_start[0], seg_start[1]))
                    x2, y2 = mm_to_board_mil(*cell_mm(prev[0], prev[1]))
                    lines.append({"net": net, "layer": prev[2], "startX": x1, "startY": y1, "endX": x2, "endY": y2, "width": TRACE_WIDTH_MIL})
                if not same_net_multilayer_pad_at(prev[0], prev[1], net):
                    vx, vy = mm_to_board_mil(*cell_mm(prev[0], prev[1]))
                    vias.append({"net": net, "x": vx, "y": vy, "holeDiameter": VIA_HOLE_MIL, "diameter": VIA_DIAMETER_MIL})
                seg_start = state
                prev = state
                prev_dir = None
                continue
            direction = (state[0] - prev[0], state[1] - prev[1])
            if prev_dir is not None and direction != prev_dir:
                x1, y1 = mm_to_board_mil(*cell_mm(seg_start[0], seg_start[1]))
                x2, y2 = mm_to_board_mil(*cell_mm(prev[0], prev[1]))
                if abs(x1 - x2) > 0.01 or abs(y1 - y2) > 0.01:
                    lines.append({"net": net, "layer": prev[2], "startX": x1, "startY": y1, "endX": x2, "endY": y2, "width": TRACE_WIDTH_MIL})
                seg_start = prev
            prev_dir = direction
            prev = state
        if seg_start != prev:
            x1, y1 = mm_to_board_mil(*cell_mm(seg_start[0], seg_start[1]))
            x2, y2 = mm_to_board_mil(*cell_mm(prev[0], prev[1]))
            if abs(x1 - x2) > 0.01 or abs(y1 - y2) > 0.01:
                lines.append({"net": net, "layer": prev[2], "startX": x1, "startY": y1, "endX": x2, "endY": y2, "width": TRACE_WIDTH_MIL})

    project_name = Path(payload["projectFile"]).name.lower()

    if "left" in project_name and "DOWN" in terminal_by_net:
        terms = terminal_by_net["DOWN"]
        if len(terms) >= 3:
            ffc = max(terms, key=lambda t: t[0])
            cn = min(terms, key=lambda t: t[0])
            sw = max((t for t in terms if t != ffc and t != cn), key=lambda t: t[0])
            fx, fy = cell_mm(ffc[0], ffc[1])
            sx, sy = cell_mm(sw[0], sw[1])
            cx, cy = cell_mm(cn[0], cn[1])
            inner_x = 88.0
            lane_y = max(sy, fy + 2.5)
            add_line_mm("DOWN", 2, sx, sy, inner_x, lane_y)
            add_via_mm("DOWN", inner_x, lane_y)
            add_line_mm("DOWN", 1, inner_x, lane_y, inner_x, fy)
            add_via_mm("DOWN", inner_x, fy)
            add_line_mm("DOWN", 2, inner_x, fy, fx, fy)
            add_line_mm("DOWN", 2, sx, sy, sx, cy)
            add_line_mm("DOWN", 2, sx, cy, cx, cy)
            terminal_by_net.pop("DOWN", None)

    if "left" in project_name and "UP" in terminal_by_net:
        terms = terminal_by_net["UP"]
        if len(terms) >= 3:
            ffc = max(terms, key=lambda t: t[0])
            sw = min((t for t in terms if t != ffc), key=lambda t: t[1])
            cn = min((t for t in terms if t != ffc), key=lambda t: t[0])
            fx, fy = cell_mm(ffc[0], ffc[1])
            sx, sy = cell_mm(sw[0], sw[1])
            cx, cy = cell_mm(cn[0], cn[1])
            trunk_x = sx
            add_line_mm("UP", 2, sx, sy, trunk_x, fy)
            add_line_mm("UP", 2, trunk_x, fy, fx, fy)
            add_line_mm("UP", 2, trunk_x, cy, cx, cy)
            terminal_by_net.pop("UP", None)

    if "right" in project_name and "RIGHT" in terminal_by_net:
        terms = terminal_by_net["RIGHT"]
        if len(terms) >= 2:
            left = min(terms, key=lambda t: t[0])
            right = max(terms, key=lambda t: t[0])
            sx, sy = cell_mm(left[0], left[1])
            ex, ey = cell_mm(right[0], right[1])
            channel_y = max(2.0, min(sy - 7.0, ey - 3.25))
            add_via_mm("RIGHT", sx, sy)
            add_line_mm("RIGHT", 1, sx, sy, sx, channel_y)
            add_line_mm("RIGHT", 1, sx, channel_y, ex, channel_y)
            if right[2] == 1:
                add_line_mm("RIGHT", 1, ex, channel_y, ex, ey)
            else:
                add_via_mm("RIGHT", ex, channel_y)
                add_line_mm("RIGHT", 2, ex, channel_y, ex, ey)
            terminal_by_net.pop("RIGHT", None)

    if "right" in project_name and "UP" in terminal_by_net:
        terms = terminal_by_net["UP"]
        if len(terms) >= 2:
            left = min(terms, key=lambda t: t[0])
            right = max(terms, key=lambda t: t[0])
            sx, sy = cell_mm(left[0], left[1])
            ex, ey = cell_mm(right[0], right[1])
            via1_x = min(18.0, sx + 2.0)
            via1_y = sy
            via2_x = ex
            via2_y = max(2.0, ey - 1.25)
            add_line_mm("UP", 2, sx, sy, via1_x, via1_y)
            add_via_mm("UP", via1_x, via1_y)
            add_line_mm("UP", 1, via1_x, via1_y, via1_x, via2_y)
            add_line_mm("UP", 1, via1_x, via2_y, via2_x, via2_y)
            if right[2] == 1:
                add_line_mm("UP", 1, via2_x, via2_y, ex, ey)
            else:
                add_via_mm("UP", via2_x, via2_y)
                add_line_mm("UP", 2, via2_x, via2_y, ex, ey)
            terminal_by_net.pop("UP", None)

    if False and "right" in project_name and "3V3" in terminal_by_net:
        terms = terminal_by_net["3V3"]
        a1_terms = [t for t in terms if str(payload["pads"][t[3]].get("source", "")).startswith("A1:")]
        oled_terms = [t for t in terms if str(payload["pads"][t[3]].get("source", "")) == "VCC"]
        if a1_terms and oled_terms:
            a1 = a1_terms[0]
            oled = oled_terms[0]
            ax, ay = cell_mm(a1[0], a1[1])
            ox, oy = cell_mm(oled[0], oled[1])
            rail_x = 40.0
            escape_y = max(1.0, oy - 2.0)
            rail_y = 96.0
            add_line_mm("3V3", 1, ox, oy, ox, escape_y)
            add_line_mm("3V3", 1, ox, escape_y, rail_x, escape_y)
            add_line_mm("3V3", 1, rail_x, escape_y, rail_x, rail_y)
            add_line_mm("3V3", 1, rail_x, rail_y, ax, rail_y)
            add_line_mm("3V3", 1, ax, rail_y, ax, ay)
            terminal_by_net.pop("3V3", None)

    if False and "right" in project_name:
        action_channels = {
            "CROSS": 45.0,
            "SQUARE": 48.0,
            "CIRCLE": 51.0,
            "TRIANGLE": 54.0,
            "R2": 57.0,
            "R1": 60.0,
            "L2": 78.0,
            "L1": 87.0,
        }
        for net, channel_x in action_channels.items():
            terms = terminal_by_net.get(net)
            if not terms or len(terms) < 2:
                continue
            a1_terms = [t for t in terms if str(payload["pads"][t[3]].get("source", "")).startswith("A1:")]
            sw_terms = [t for t in terms if str(payload["pads"][t[3]].get("source", "")).startswith("SW")]
            if not a1_terms or not sw_terms:
                continue
            a1 = a1_terms[0]
            sw = sw_terms[0]
            ax, ay = cell_mm(a1[0], a1[1])
            sx, sy = cell_mm(sw[0], sw[1])
            add_line_mm(net, 1, ax, ay, channel_x, ay)
            add_line_mm(net, 1, channel_x, ay, channel_x, sy)
            add_line_mm(net, 1, channel_x, sy, sx, sy)
            terminal_by_net.pop(net, None)

    if "POWER_GND" in terminal_by_net:
        terms = terminal_by_net["POWER_GND"]
        pin12_terms = [t for t in terms if str(payload["pads"][t[3]].get("source")) == "12"]
        if pin12_terms:
            pin12 = pin12_terms[0]
            sx, sy = cell_mm(pin12[0], pin12[1])
            add_via_mm("POWER_GND", sx, sy)
            if "right" in project_name:
                add_line_mm("POWER_GND", 1, sx, sy, 13.0, sy)
                add_line_mm("POWER_GND", 1, 13.0, sy, 13.0, 84.0)
                add_line_mm("POWER_GND", 1, 13.0, 84.0, 18.0, 84.0)
            else:
                add_line_mm("POWER_GND", 1, sx, sy, 86.0, sy)
                add_line_mm("POWER_GND", 1, 86.0, sy, 86.0, 92.0)
                add_line_mm("POWER_GND", 1, 86.0, 92.0, 66.4, 92.0)
            terminal_by_net["POWER_GND"] = [t for t in terms if t != pin12]
            terms = terminal_by_net["POWER_GND"]
        if "right" in project_name:
            pin1_terms = [t for t in terms if str(payload["pads"][t[3]].get("source")) == "1"]
            if pin1_terms:
                pin1 = pin1_terms[0]
                sx, sy = cell_mm(pin1[0], pin1[1])
                add_via_mm("POWER_GND", sx, sy)
                add_line_mm("POWER_GND", 1, sx, sy, 18.0, sy)
                add_line_mm("POWER_GND", 1, 18.0, sy, 18.0, 84.0)
                terminal_by_net["POWER_GND"] = [t for t in terms if t != pin1]

    net_names = [n for n in terminal_by_net if n != "POWER_GND"]
    route_priority = {
        "LEFT": 0,
        "RIGHT": 0,
        "DOWN": 0,
        "UP": 0,
        "OPT1": 1,
        "OPT2": 1,
        "OPT3": 1,
        "OPT4": 1,
        "OPT5": 1,
        "OPT6": 1,
        "OLED_SDA": 2,
        "OLED_SCL": 2,
        "3V3": 2,
        "SQUARE": 3,
        "TRIANGLE": 3,
        "CIRCLE": 3,
        "CROSS": 3,
        "L1": 3,
        "L2": 3,
        "R1": 3,
        "R2": 3,
    }
    net_names.sort(key=lambda n: (route_priority.get(n, 5), len(terminal_by_net[n]), n))
    net_names.append("POWER_GND")

    for net in net_names:
        terminals = terminal_by_net[net]
        if len(terminals) < 2:
            continue
        connected = [terminals[0][:3]]
        remaining = terminals[1:]
        while remaining:
            remaining.sort(key=lambda t: min(abs(t[0] - s[0]) + abs(t[1] - s[1]) for s in connected))
            target = remaining.pop(0)
            path = astar(net, connected, [target[:3]])
            if path is None:
                failures.append({"net": net, "target": target})
                connected.append(target[:3])
                continue
            mark_path(path, net)
            emit_path(path, net)
            connected.extend(path)
            connected.append(target[:3])

    payload["lines"] = lines
    payload["vias"] = vias
    payload["pours"] = []
    payload["summary"]["autoroute"] = {
        "gridMm": GRID_MM,
        "traceWidthMil": TRACE_WIDTH_MIL,
        "lineCount": len(lines),
        "viaCount": len(vias),
        "failureCount": len(failures),
        "failures": failures[:20],
    }


REPAIR_JS = r"""
const payload = __PAYLOAD__;
const info = await eda.dmt_Project.getCurrentProjectInfo();
const board = info.data.find(x => x.itemType === 'Board');
const tabId = await eda.dmt_EditorControl.openDocument(board.pcb.uuid);
await eda.dmt_EditorControl.activateDocument(tabId);
await new Promise(r => setTimeout(r, 300));
async function idsOf(api) {
  try {
    const ids = await api.getAllPrimitiveId();
    return Array.isArray(ids) ? ids : [];
  } catch (e) {
    return [];
  }
}
async function clearApi(api) {
  const ids = await idsOf(api);
  if (ids.length) await api.delete(ids);
  return ids.length;
}
const cleared = {};
for (const [name, api] of Object.entries({
  components: eda.pcb_PrimitiveComponent,
  lines: eda.pcb_PrimitiveLine,
  arcs: eda.pcb_PrimitiveArc,
  pads: eda.pcb_PrimitivePad,
  vias: eda.pcb_PrimitiveVia,
  fills: eda.pcb_PrimitiveFill,
  pours: eda.pcb_PrimitivePour,
})) {
  cleared[name] = await clearApi(api);
}
const created = {outlineLines:0, outlineArcs:0, pads:0, lines:0, vias:0, pours:0, errors:[]};
for (const l of payload.outlineLines) {
  try {
    await eda.pcb_PrimitiveLine.create('', 11, l[0], l[1], l[2], l[3], 6, false);
    created.outlineLines++;
  } catch (e) {
    created.errors.push({type:'outlineLine', message:String(e && e.message || e), item:l});
  }
}
for (const a of payload.outlineArcs) {
  try {
    await eda.pcb_PrimitiveArc.create('', 11, a[0], a[1], a[2], a[3], a[4], 6, undefined, false);
    created.outlineArcs++;
  } catch (e) {
    created.errors.push({type:'outlineArc', message:String(e && e.message || e), item:a});
  }
}
for (const p of payload.pads) {
  try {
    await eda.pcb_PrimitivePad.create(p.layer, p.num, p.x, p.y, p.rotation || 0, p.shape, p.net || '', p.hole, 0, 0, 0, !!p.metallization, 0, undefined, null, null, false);
    created.pads++;
  } catch (e) {
    created.errors.push({type:'pad', message:String(e && e.message || e), item:p});
  }
}
for (const v of payload.vias) {
  try {
    await eda.pcb_PrimitiveVia.create(v.net || '', v.x, v.y, v.holeDiameter, v.diameter, 'NORMAL', null, null, false);
    created.vias++;
  } catch (e) {
    created.errors.push({type:'via', message:String(e && e.message || e), item:v});
  }
}
for (const l of payload.lines) {
  try {
    await eda.pcb_PrimitiveLine.create(l.net || '', l.layer, l.startX, l.startY, l.endX, l.endY, l.width || 10, false);
    created.lines++;
  } catch (e) {
    created.errors.push({type:'line', message:String(e && e.message || e), item:l});
  }
}
for (const p of payload.pours) {
  try {
    const poly = eda.pcb_MathPolygon.createComplexPolygon(p.polygon);
    await eda.pcb_PrimitivePour.create(p.net || 'POWER_GND', p.layer || 2, poly, 'SOLID', false, p.name || 'POUR_GND_BOTTOM', 1, p.lineWidth || 6, false);
    created.pours++;
  } catch (e) {
    created.errors.push({type:'pour', message:String(e && e.message || e), item:p});
  }
}
await new Promise(r => setTimeout(r, 500));
const counts = {};
for (const [name, api] of Object.entries({
  components: eda.pcb_PrimitiveComponent,
  lines: eda.pcb_PrimitiveLine,
  arcs: eda.pcb_PrimitiveArc,
  pads: eda.pcb_PrimitivePad,
  vias: eda.pcb_PrimitiveVia,
  fills: eda.pcb_PrimitiveFill,
  pours: eda.pcb_PrimitivePour,
})) {
  counts[name] = (await idsOf(api)).length;
}
let drc = null;
try {
  drc = await eda.pcb_Drc.check(true, false, true);
} catch (e) {
  drc = {error:String(e && e.message || e)};
}
let saved = null;
try {
  saved = await eda.pcb_Document.save(board.pcb.uuid);
} catch (e) {
  saved = {error:String(e && e.message || e)};
}
return {project:info.friendlyName, pcbUuid:board.pcb.uuid, cleared, created, counts, saved, drc, summary:payload.summary};
"""


def execute(window_id, code, timeout=240):
    result = http_json("/execute", {"windowId": window_id, "code": code}, timeout=timeout)
    if not result.get("success"):
        raise RuntimeError(json.dumps(result, ensure_ascii=False))
    return result["result"]


def get_project_name(window_id):
    code = "const info=await eda.dmt_Project.getCurrentProjectInfo(); return info.friendlyName;"
    return execute(window_id, code, timeout=30)


def run():
    health = http_json("/health", timeout=10)
    if not health.get("edaConnected"):
        raise SystemExit("EasyEDA Bridge is running but no EasyEDA window is connected.")
    windows = http_json("/eda-windows", timeout=10)["windows"]
    name_to_window = {}
    for window in windows:
        if window.get("connected"):
            name_to_window[get_project_name(window["windowId"])] = window["windowId"]

    targets = {
        "pcb-hitbox-joy-left-100x100": load_payload(LEFT_PROJECT),
        "pcb-hitbox-joy-right-100x100": load_payload(RIGHT_PROJECT),
    }
    out_dir = ROOT / "output" / f"easyeda-api-repair-{time.strftime('%Y%m%d-%H%M%S')}"
    out_dir.mkdir(parents=True, exist_ok=True)

    report = {"windows": name_to_window, "results": {}}
    for project_name, payload in targets.items():
        if project_name not in name_to_window:
            raise SystemExit(f"Required EasyEDA project is not open/connected: {project_name}")
        payload_path = out_dir / f"{project_name}.payload.json"
        payload_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        code = REPAIR_JS.replace("__PAYLOAD__", json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
        report["results"][project_name] = execute(name_to_window[project_name], code, timeout=300)

    report_path = out_dir / "repair-report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"report": str(report_path), **report}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        run()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
