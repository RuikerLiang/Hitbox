from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TARGET = ROOT / "pcb-hitbox-joy.eprj2"
DEFAULT_SOURCE = ROOT / "hardware/eda/flatbox-rev5-5pin-easyeda-2026-06-10/extracted/Flatbox-rev5-kicad.epru"

EXCLUDED_NETS = {"VCC", "SCL", "SDA", "NET3", "NET4"}
EXCLUDED_TITLES = {
    "OLED-TH_L27.8-W27.2-P2.54_C9900033791",
    "Power-VCC",
    "HS96L03W2C03",
    "Ground-AGND",
}

ORIGIN_CODES = {
    "LEFT_TOP": 1,
    "LEFT_CENTER": 2,
    "LEFT_MIDDLE": 2,
    "LEFT_BOTTOM": 3,
    "CENTER_TOP": 4,
    "CENTER_CENTER": 5,
    "CENTER_MIDDLE": 5,
    "CENTER_BOTTOM": 6,
    "RIGHT_TOP": 7,
    "RIGHT_CENTER": 8,
    "RIGHT_MIDDLE": 8,
    "RIGHT_BOTTOM": 9,
}

VIA_TYPE_CODES = {
    "NORMAL": 0,
    "BLIND": 1,
    "BURIED": 2,
}


@dataclass
class Record:
    head: dict[str, Any]
    data: dict[str, Any]


@dataclass
class Doc:
    doc_type: str
    uuid: str
    records: list[Record]
    meta: dict[str, Any]

    @property
    def title(self) -> str:
        return str(self.meta.get("title") or self.uuid)


def load_epru(path: Path) -> list[Doc]:
    docs: list[Doc] = []
    current: Doc | None = None
    for line in path.read_text(encoding="utf-8").splitlines():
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
            current = Doc(str(data.get("docType")), str(data.get("uuid")), [], {})
            docs.append(current)
        if current is None:
            continue
        current.records.append(Record(head, data))
        if head.get("type") == "META":
            current.meta = data
    return docs


def jline(value: list[Any]) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def bool_int(value: Any) -> int:
    return 1 if bool(value) else 0


def parse_head_id(head: dict[str, Any]) -> Any:
    raw = head.get("id")
    if isinstance(raw, str) and raw.startswith("["):
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return raw
    return raw


def layer_id_from_head(head: dict[str, Any]) -> int:
    parsed = parse_head_id(head)
    if isinstance(parsed, list) and len(parsed) > 1:
        return int(parsed[1])
    raise ValueError(f"Cannot parse layer id from {head!r}")


def origin_code(value: Any) -> int:
    return ORIGIN_CODES.get(str(value or "LEFT_BOTTOM"), 3)


def normalize_shape(shape: dict[str, Any] | None, with_radius: bool = True) -> list[Any] | None:
    if not shape:
        return None
    typ = shape.get("holeType") or shape.get("padType") or shape.get("type")
    if typ is None:
        return None
    result: list[Any] = [typ, shape.get("width"), shape.get("height")]
    if with_radius and "radius" in shape:
        result.append(shape.get("radius"))
    return result


def convert_canvas(record: Record, footprint: bool = False) -> list[Any]:
    data = record.data
    if footprint:
        return [
            "CANVAS",
            data.get("originX", 0),
            data.get("originY", 0),
            data.get("unit", "mil"),
            data.get("gridXSize", 5),
            data.get("gridYSize", 5),
            data.get("snapXSize", 5),
            data.get("snapYSize", 5),
        ]
    grid_type = 2 if data.get("gridType") == "NONE" else 0
    multi_grid_type = 0 if data.get("multiGridType") == "NONE" else data.get("multiGridType", 0)
    return [
        "CANVAS",
        data.get("originX", 0),
        data.get("originY", 0),
        data.get("unit", "mil"),
        data.get("gridXSize", 5),
        data.get("gridYSize", 5),
        data.get("snapXSize", 5),
        data.get("snapYSize", 5),
        data.get("altSnapXSize", 5),
        data.get("altSnapYSize", 5),
        grid_type,
        multi_grid_type,
        data.get("multiGridRatio", 5),
    ]


def convert_layer(record: Record) -> list[Any]:
    data = record.data
    layer_id = layer_id_from_head(record.head)
    state = 3 if data.get("use", True) and data.get("show", True) else 2
    return [
        "LAYER",
        layer_id,
        data.get("layerType", "SIGNAL"),
        data.get("layerName", ""),
        state,
        data.get("activeColor", "#ffffff"),
        data.get("activateTransparency", 1),
        data.get("inactiveColor", data.get("activeColor", "#7f7f7f")),
        data.get("inactiveTransparency", 0.5),
    ]


def convert_layer_phys(record: Record) -> list[Any]:
    data = record.data
    parsed = parse_head_id(record.head)
    layer_id = parsed[1] if isinstance(parsed, list) and len(parsed) > 1 else 0
    return [
        "LAYER_PHYS",
        layer_id,
        data.get("material"),
        data.get("thickness", 0),
        data.get("permittivity"),
        data.get("lossTangent"),
        bool_int(data.get("isKeepIsland", True)),
    ]


def convert_component(record: Record) -> list[Any] | None:
    data = record.data
    if not isinstance(data.get("x"), (int, float)) or not isinstance(data.get("y"), (int, float)):
        return None
    return [
        "COMPONENT",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("layerId", 1),
        data.get("x"),
        data.get("y"),
        data.get("angle", data.get("rotation", 0)),
        data.get("attrs", {}),
        bool_int(data.get("locked", False)),
    ]


def convert_attr(record: Record, symbol: bool = False) -> list[Any] | None:
    data = record.data
    if symbol:
        return [
            "ATTR",
            record.head.get("id"),
            data.get("parentId", ""),
            data.get("key", ""),
            data.get("value"),
            bool(data.get("keyVisible", False)),
            bool(data.get("valueVisible", False)),
            data.get("x"),
            data.get("y"),
            data.get("rotation", data.get("angle", 0)),
            None,
            bool_int(data.get("locked", False)),
        ]
    if not data.get("key"):
        return None
    return [
        "ATTR",
        record.head.get("id"),
        data.get("groupID", data.get("groupId", 0)),
        data.get("parentId", ""),
        data.get("layerId", 3),
        data.get("x"),
        data.get("y"),
        data.get("key"),
        data.get("value"),
        bool_int(data.get("keyVisible", False)),
        bool_int(data.get("valueVisible", False)),
        data.get("fontFamily") or "default",
        data.get("fontSize", 45),
        data.get("strokeWidth", 6),
        bool_int(data.get("bold", data.get("fontWeight", False))),
        bool_int(data.get("italic", False)),
        origin_code(data.get("origin", data.get("align"))),
        data.get("angle", data.get("rotation", 0)),
        bool_int(data.get("reverse", False)),
        data.get("expansion", 0),
        bool_int(data.get("mirror", False)),
        bool_int(data.get("locked", False)),
    ]


def convert_pad_net(record: Record) -> list[Any] | None:
    parsed = parse_head_id(record.head)
    if not isinstance(parsed, list) or len(parsed) < 4:
        return None
    net = record.data.get("padNet", "")
    if net in EXCLUDED_NETS:
        return None
    return ["PAD_NET", parsed[1], parsed[2], net, parsed[3]]


def convert_poly(record: Record) -> list[Any] | None:
    data = record.data
    if "path" not in data:
        return None
    if data.get("netName") in EXCLUDED_NETS:
        return None
    return [
        "POLY",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("netName", ""),
        data.get("layerId", 1),
        data.get("width", 0),
        data.get("path"),
        bool_int(data.get("locked", False)),
    ]


def convert_fill(record: Record) -> list[Any] | None:
    data = record.data
    if "path" not in data:
        return None
    fill_style = 0 if data.get("fillStyle", "SOLID") == "SOLID" else data.get("fillStyle", 0)
    return [
        "FILL",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("netName", ""),
        data.get("layerId", 1),
        data.get("width", 0.2),
        fill_style,
        data.get("path"),
        bool_int(data.get("locked", False)),
    ]


def convert_line(record: Record) -> list[Any] | None:
    data = record.data
    if data.get("netName") in EXCLUDED_NETS:
        return None
    required = ["startX", "startY", "endX", "endY"]
    if any(key not in data for key in required):
        return None
    return [
        "LINE",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("netName", ""),
        data.get("layerId", 1),
        data.get("startX"),
        data.get("startY"),
        data.get("endX"),
        data.get("endY"),
        data.get("width", 10),
        bool_int(data.get("locked", False)),
    ]


def convert_via(record: Record) -> list[Any] | None:
    data = record.data
    if data.get("netName") in EXCLUDED_NETS:
        return None
    return [
        "VIA",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("netName", ""),
        data.get("ruleName", ""),
        data.get("centerX"),
        data.get("centerY"),
        data.get("holeDiameter"),
        data.get("viaDiameter"),
        VIA_TYPE_CODES.get(str(data.get("viaType", "NORMAL")), 0),
        data.get("topSolderExpansion"),
        data.get("bottomSolderExpansion"),
        bool_int(data.get("locked", False)),
        data.get("unusedInnerLayers", []),
    ]


def convert_pour(record: Record) -> list[Any] | None:
    data = record.data
    if data.get("netName") in EXCLUDED_NETS:
        return None
    pour_type = data.get("pourType") or {}
    return [
        "POUR",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("netName", ""),
        data.get("layerId", 1),
        data.get("width", 0.2),
        data.get("name", "POUR1"),
        data.get("order", 0),
        data.get("path", []),
        [pour_type.get("pourType", "SOLID"), pour_type.get("fineness", 0)],
        bool_int(data.get("keepIsland", False)),
        bool_int(data.get("locked", False)),
    ]


def convert_string(record: Record) -> list[Any] | None:
    data = record.data
    if "text" not in data:
        return None
    return [
        "STRING",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("layerId", 3),
        data.get("x"),
        data.get("y"),
        data.get("text", ""),
        data.get("fontFamily") or "default",
        data.get("fontSize", 45),
        data.get("strokeWidth", 6),
        bool_int(data.get("italic", False)),
        data.get("expansion", 0),
        origin_code(data.get("origin", data.get("align"))),
        data.get("angle", data.get("rotation", 0)),
        bool_int(data.get("reverse", False)),
        bool_int(data.get("mirror", False)),
        bool_int(data.get("locked", False)),
        bool_int(data.get("inverted", False)),
    ]


def convert_pad(record: Record) -> list[Any] | None:
    data = record.data
    if "centerX" not in data or "centerY" not in data:
        return None
    return [
        "PAD",
        record.head.get("id"),
        data.get("groupId", 0),
        data.get("netName", ""),
        data.get("layerId", 12),
        data.get("num", ""),
        data.get("centerX"),
        data.get("centerY"),
        data.get("padAngle", 0),
        normalize_shape(data.get("hole"), with_radius=False),
        normalize_shape(data.get("defaultPad"), with_radius=True),
        data.get("specialPad", []),
        data.get("padOffsetX", 0),
        data.get("padOffsetY", 0),
        data.get("relativeAngle", 0),
        bool_int(data.get("plated", True)),
        0,
        data.get("topSolderExpansion"),
        data.get("bottomSolderExpansion"),
        data.get("topPasteExpansion"),
        data.get("bottomPasteExpansion"),
        bool_int(data.get("locked", False)),
        data.get("connectMode"),
        data.get("spokeSpace"),
        data.get("spokeWidth"),
        data.get("spokeAngle"),
        data.get("networkList", []),
    ]


def convert_rule(record: Record) -> list[Any] | None:
    # Pro-format rule contexts are nested objects. The local .eprj2 parser
    # expects legacy array rule payloads and aborts before decoding geometry if
    # these records are copied through directly, so keep the target on default
    # PCB rules instead.
    return None


def convert_rule_selector(record: Record) -> list[Any] | None:
    return None


def convert_primitive(record: Record) -> list[Any] | None:
    parsed = parse_head_id(record.head)
    if not isinstance(parsed, list) or len(parsed) < 2:
        return None
    data = record.data
    return ["PRIMITIVE", parsed[1], bool_int(data.get("display", True)), bool_int(data.get("pick", False))]


def convert_net(record: Record) -> list[Any] | None:
    parsed = parse_head_id(record.head)
    if not isinstance(parsed, list) or len(parsed) < 2:
        return None
    name = parsed[1]
    if name in EXCLUDED_NETS:
        return None
    return ["NET", name, None, None, 1, None, 0, None]


def convert_part(record: Record) -> list[Any]:
    data = record.data
    return ["PART", record.head.get("id"), {"BBOX": data.get("BBOX", []), **({"title": data["title"]} if "title" in data else {})}]


def convert_symbol_shape(record: Record) -> list[Any] | None:
    data = record.data
    typ = record.head.get("type")
    rid = record.head.get("id")
    if typ == "RECT":
        return [
            "RECT",
            rid,
            data.get("dotX1"),
            data.get("dotY1"),
            data.get("dotX2"),
            data.get("dotY2"),
            data.get("radiusX", 0),
            data.get("radiusY", 0),
            data.get("rotation", 0),
            None,
            bool_int(data.get("locked", False)),
        ]
    if typ == "CIRCLE":
        return ["CIRCLE", rid, data.get("centerX"), data.get("centerY"), data.get("radius"), None, bool_int(data.get("locked", False))]
    if typ == "PIN":
        return [
            "PIN",
            rid,
            bool_int(data.get("display", True)),
            1,
            data.get("x"),
            data.get("y"),
            data.get("length", 10),
            data.get("rotation", 0),
            None,
            0,
            0,
            1,
        ]
    return None


def convert_pcb_or_footprint(doc: Doc, kind: str, new_title: str | None = None) -> str:
    lines: list[str] = []
    lines.append(jline(["DOCTYPE", kind, "1.7" if kind == "PCB" else "1.3"]))
    for record in doc.records:
        typ = record.head.get("type")
        converted: list[Any] | None = None
        if typ in {"DOCHEAD", "META", "ELE_PLACEHOLDER", "META_PLACEHOLDER", "POURED"}:
            continue
        if typ == "CANVAS":
            converted = convert_canvas(record, footprint=(kind == "FOOTPRINT"))
        elif typ == "LAYER":
            converted = convert_layer(record)
        elif typ == "ACTIVE_LAYER":
            converted = ["ACTIVE_LAYER", record.data.get("layerId", 1)]
        elif typ == "LAYER_PHYS":
            converted = convert_layer_phys(record)
        elif typ == "PREFERENCE":
            continue
        elif typ == "RULE":
            converted = convert_rule(record)
        elif typ == "RULE_SELECTOR":
            converted = convert_rule_selector(record)
        elif typ == "PRIMITIVE":
            converted = convert_primitive(record)
        elif typ == "SILK_OPTS":
            parsed = parse_head_id(record.head)
            layer = parsed[1] if isinstance(parsed, list) and len(parsed) > 1 else record.data.get("layerId", 3)
            converted = ["SILK_OPTS", layer, record.data.get("defaultColor"), record.data.get("baseColor")]
        elif typ == "COMPONENT":
            converted = convert_component(record)
        elif typ == "ATTR":
            converted = convert_attr(record)
        elif typ == "PAD_NET":
            converted = convert_pad_net(record)
        elif typ == "POLY":
            converted = convert_poly(record)
        elif typ == "FILL":
            converted = convert_fill(record)
        elif typ == "LINE":
            converted = convert_line(record)
        elif typ == "VIA":
            converted = convert_via(record)
        elif typ == "POUR":
            converted = convert_pour(record)
        elif typ == "STRING":
            converted = convert_string(record)
        elif typ == "PAD":
            converted = convert_pad(record)
        elif typ == "NET":
            converted = convert_net(record)
        if converted is not None:
            lines.append(jline(converted))
    return "\n".join(lines)


def convert_symbol(doc: Doc) -> str:
    lines = [
        jline(["DOCTYPE", "SYMBOL", "1.0"]),
        jline(["HEAD", {"symbolType": int(doc.meta.get("docType") or 2), "originX": 0, "originY": 0, "version": "0.13.0"}]),
    ]
    for record in doc.records:
        typ = record.head.get("type")
        converted: list[Any] | None = None
        if typ in {"DOCHEAD", "META", "ELE_PLACEHOLDER"}:
            continue
        if typ == "CANVAS":
            continue
        if typ == "PART":
            converted = convert_part(record)
        elif typ == "ATTR":
            converted = convert_attr(record, symbol=True)
        elif typ in {"RECT", "CIRCLE", "PIN"}:
            converted = convert_symbol_shape(record)
        if converted is not None:
            lines.append(jline(converted))
    return "\n".join(lines)


def minimal_schematic() -> str:
    return "\n".join(
        [
            jline(["DOCTYPE", "SCH", "1.1"]),
            jline(["HEAD", {"originX": 0, "originY": 0, "version": "2.1.20.89e71804", "maxId": 1}]),
        ]
    )


def is_excluded_pcb_record(record: Record) -> bool:
    if record.head.get("type") not in {"NET", "RULE_SELECTOR"}:
        return False
    text = json.dumps(record.head, ensure_ascii=False) + json.dumps(record.data, ensure_ascii=False)
    return any(net in text for net in EXCLUDED_NETS)


def native_line(record: Record) -> str:
    return (
        json.dumps(record.head, ensure_ascii=False, separators=(",", ":"))
        + "||"
        + (json.dumps(record.data, ensure_ascii=False, separators=(",", ":")) if record.data else "")
        + "|"
    )


def native_doc(
    doc: Doc,
    *,
    new_uuid: str | None = None,
    title: str | None = None,
    board_uuid: str | None = None,
    schematic_uuid: str | None = None,
    update_time: int | None = None,
    edit_version: str = "3.2.149.88089769",
    exclude_pcb_nets: bool = False,
) -> str:
    lines: list[str] = []
    for record in doc.records:
        if exclude_pcb_nets and is_excluded_pcb_record(record):
            continue
        head = dict(record.head)
        data = dict(record.data)
        typ = head.get("type")
        if typ == "DOCHEAD":
            if new_uuid:
                data["uuid"] = new_uuid
            if update_time is not None:
                data["updateTime"] = update_time
                data["version"] = str(update_time)
            data["editVersion"] = edit_version
        elif typ == "META":
            if title:
                data["title"] = title
            data["source"] = ""
            if board_uuid is not None:
                data["board"] = board_uuid
            if schematic_uuid is not None:
                data["schematic"] = schematic_uuid
                data["schematic_uuid"] = schematic_uuid
        lines.append(native_line(Record(head, data)))
    return "\n".join(lines)


def native_records_from_string(data_str: str) -> list[Record]:
    records: list[Record] = []
    for line in data_str.splitlines():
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
        if isinstance(head, dict):
            records.append(Record(head, data if isinstance(data, dict) else {}))
    return records


def record_type_counts(records: list[Record]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for record in records:
        typ = str(record.head.get("type"))
        counts[typ] = counts.get(typ, 0) + 1
    return dict(sorted(counts.items()))


def board_outline_size_mm(records: list[Record]) -> dict[str, float] | None:
    xs: list[float] = []
    ys: list[float] = []
    for record in records:
        if record.head.get("type") != "POLY" or record.data.get("polyType") != "BOARD_OUTLINE":
            continue
        path = record.data.get("path") or []
        cmd = "POINT"
        pending: list[float] = []
        skip_arc_angle = False
        for item in path:
            if isinstance(item, str):
                cmd = item
                pending = []
                skip_arc_angle = item == "ARC"
                continue
            if not isinstance(item, (int, float)):
                continue
            if cmd == "ARC" and skip_arc_angle:
                skip_arc_angle = False
                continue
            pending.append(float(item))
            if len(pending) == 2:
                xs.append(pending[0])
                ys.append(pending[1])
                pending = []
    if not xs or not ys:
        return None
    mil_to_mm = 0.0254
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    return {
        "width": round((max_x - min_x) * mil_to_mm, 3),
        "height": round((max_y - min_y) * mil_to_mm, 3),
        "min_x": round(min_x * mil_to_mm, 3),
        "max_x": round(max_x * mil_to_mm, 3),
        "min_y": round(min_y * mil_to_mm, 3),
        "max_y": round(max_y * mil_to_mm, 3),
    }


def find_cn1(records: list[Record]) -> dict[str, Any] | None:
    cn1_id = None
    attrs: dict[str, Any] = {}
    for record in records:
        if record.head.get("type") != "ATTR":
            continue
        if record.data.get("key") == "Designator" and record.data.get("value") == "CN1":
            cn1_id = record.data.get("parentId")
            break
    if not cn1_id:
        return None
    component = None
    pin_map: dict[str, str] = {}
    for record in records:
        typ = record.head.get("type")
        if typ == "COMPONENT" and record.head.get("id") == cn1_id:
            component = record.data
        elif typ == "ATTR" and record.data.get("parentId") == cn1_id:
            attrs[str(record.data.get("key"))] = record.data.get("value")
        elif typ == "PAD_NET":
            parsed = parse_head_id(record.head)
            if isinstance(parsed, list) and len(parsed) >= 3 and parsed[1] == cn1_id:
                pin_map[str(parsed[2])] = record.data.get("padNet", "")
    if component is None:
        return None
    return {
        "id": cn1_id,
        "raw_mm": {
            "x": round(float(component.get("x", 0)) * 0.0254, 3),
            "y": round(float(component.get("y", 0)) * 0.0254, 3),
        },
        "angle": component.get("angle"),
        "footprint_uuid": attrs.get("Footprint"),
        "device_uuid": attrs.get("Device"),
        "pins": dict(sorted(pin_map.items(), key=lambda item: int(item[0]) if item[0].isdigit() else item[0])),
    }


def table_columns(cur: sqlite3.Cursor, table: str) -> list[str]:
    return [row[1] for row in cur.execute(f'pragma table_info("{table}")')]


def insert_dict(cur: sqlite3.Cursor, table: str, values: dict[str, Any]) -> None:
    cols = table_columns(cur, table)
    filtered = {key: values.get(key) for key in cols if key in values}
    placeholders = ",".join("?" for _ in filtered)
    quoted = ",".join(f'"{key}"' for key in filtered)
    cur.execute(f'insert into "{table}" ({quoted}) values ({placeholders})', tuple(filtered.values()))


def graft_history_snapshot(cur: sqlite3.Cursor, target_branch_uuid: str, history_source: Path) -> str:
    if not history_source.exists():
        raise FileNotFoundError(history_source)
    src = sqlite3.connect(f"file:{history_source}?mode=ro", uri=True)
    src_cur = src.cursor()
    try:
        source_branch = src_cur.execute(
            "select uuid,history_uuid from branches where name='main' and history_uuid is not null limit 1"
        ).fetchone()
        if not source_branch:
            raise RuntimeError(f"No main branch history snapshot in {history_source}")
        source_branch_uuid, history_uuid = source_branch
        history_row = src_cur.execute(
            "select uuid,history_uuid,dataStr,created_at,updated_at from history_data where uuid=?",
            (history_uuid,),
        ).fetchone()
        if not history_row:
            raise RuntimeError(f"Missing history_data row {history_uuid}")
        source_table = f"project_history_{source_branch_uuid}"
        project_history_row = src_cur.execute(
            f'select uuid,parent,snapshot,key,is_lock,num,created_at,updated_at,lock_time,snapshot_num from "{source_table}" where uuid=?',
            (history_uuid,),
        ).fetchone()
        if not project_history_row:
            raise RuntimeError(f"Missing {source_table} row {history_uuid}")
    finally:
        src.close()

    target_table = f"project_history_{target_branch_uuid}"
    root_rows = cur.execute(f'select uuid from "{target_table}" where parent is null').fetchall()
    root_uuids = {str(row[0]) for row in root_rows}
    if not root_uuids:
        raise RuntimeError(f"No root history row in {target_table}")
    placeholders = ",".join("?" for _ in root_uuids)
    cur.execute(f'delete from "{target_table}" where uuid not in ({placeholders})', tuple(root_uuids))
    cur.execute(f'delete from history_data where history_uuid not in ({placeholders})', tuple(root_uuids))
    cur.execute("delete from history_data where uuid=?", (history_uuid,))
    cur.execute(
        "insert into history_data(uuid,history_uuid,dataStr,created_at,updated_at) values (?,?,?,?,?)",
        history_row,
    )
    cur.execute(f'delete from "{target_table}" where uuid=?', (history_uuid,))
    cur.execute(
        f'insert into "{target_table}"(uuid,parent,snapshot,key,is_lock,num,created_at,updated_at,lock_time,snapshot_num) values (?,?,?,?,?,?,?,?,?,?)',
        project_history_row,
    )
    cur.execute("update branches set history_uuid=? where uuid=?", (history_uuid, target_branch_uuid))
    return str(history_uuid)


def rebuild(target: Path, source: Path, backup: bool = True, history_source: Path | None = None) -> Path | None:
    if backup:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_path = target.with_name(f"{target.name}.bak-{stamp}")
        shutil.copy2(target, backup_path)
    else:
        backup_path = None

    docs = load_epru(source)
    by_type: dict[str, list[Doc]] = {}
    for doc in docs:
        by_type.setdefault(doc.doc_type, []).append(doc)

    pcb_doc = by_type["PCB"][0]
    sch_page_doc = by_type["SCH_PAGE"][0]
    footprint_docs = [doc for doc in by_type.get("FOOTPRINT", []) if doc.title not in EXCLUDED_TITLES]
    symbol_docs = [doc for doc in by_type.get("SYMBOL", []) if doc.title not in EXCLUDED_TITLES]
    device_docs = [doc for doc in by_type.get("DEVICE", []) if doc.title not in EXCLUDED_TITLES]

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    epoch_ms = int(datetime.now().timestamp() * 1000)

    con = sqlite3.connect(target)
    cur = con.cursor()
    try:
        project = cur.execute("select uuid,name,owner_uuid,creator_uuid,modifier_uuid,branch_uuid from projects").fetchone()
        if not project:
            raise RuntimeError("projects table is empty")
        project_uuid, project_name, owner_uuid, creator_uuid, modifier_uuid, branch_uuid = project

        structure_row = cur.execute("select id, structure from project_structures limit 1").fetchone()
        if not structure_row:
            raise RuntimeError("project_structures table is empty")
        structure_id, structure_text = structure_row
        structure = json.loads(structure_text)
        board_uuid = next(iter(structure["boards"]))
        schematic_uuid = next(iter(structure["schematics"]))
        sheet_uuid = next(iter(structure["sheets"]))
        pcb_uuid = next(iter(structure["pcbs"]))

        for table in ["documents", "schematics", "components", "devices", "coppers", "texts"]:
            cur.execute(f'delete from "{table}"')

        insert_dict(
            cur,
            "schematics",
            {
                "uuid": schematic_uuid,
                "description": "",
                "ticket": 3,
                "sheet_count": 1,
                "project_uuid": project_uuid,
                "name": "schematic1",
                "display_name": "Schematic1",
                "createtime": epoch_ms,
                "updatetime": epoch_ms,
                "created_at": now,
                "updated_at": now,
                "sort": sheet_uuid,
            },
        )

        insert_dict(
            cur,
            "documents",
            {
                "uuid": sheet_uuid,
                "title": "p1",
                "display_title": "P1",
                "description": "",
                "docType": 1,
                "dataStr": native_doc(
                    sch_page_doc,
                    new_uuid=sheet_uuid,
                    title="P1",
                    schematic_uuid=schematic_uuid,
                    update_time=epoch_ms,
                ),
                "sheet_id": 1,
                "ticket": 3,
                "sort_ticket": 0,
                "created_at": now,
                "updated_at": now,
                "creator_uuid": creator_uuid,
                "schematic_uuid": schematic_uuid,
                "project_uuid": project_uuid,
                "image": None,
                "parent_uuid": None,
            },
        )
        insert_dict(
            cur,
            "documents",
            {
                "uuid": pcb_uuid,
                "title": "pcb1",
                "display_title": "PCB1",
                "description": "",
                "docType": 3,
                "dataStr": native_doc(
                    pcb_doc,
                    new_uuid=pcb_uuid,
                    title="PCB1",
                    board_uuid=board_uuid,
                    update_time=epoch_ms,
                    exclude_pcb_nets=True,
                ),
                "sheet_id": 1,
                "ticket": 3,
                "sort_ticket": 0,
                "created_at": now,
                "updated_at": now,
                "creator_uuid": creator_uuid,
                "schematic_uuid": "",
                "project_uuid": project_uuid,
                "image": None,
                "parent_uuid": None,
            },
        )

        for doc in symbol_docs:
            insert_dict(
                cur,
                "components",
                {
                    "uuid": doc.uuid,
                    "title": doc.title.lower(),
                    "display_title": doc.title,
                    "description": doc.meta.get("description", "") or "",
                    "source": doc.meta.get("source", "") or "",
                    "version": "1",
                    "created_at": now,
                    "updated_at": now,
                    "ticket": 1,
                    "docType": 2,
                    "dataStr": native_doc(doc, update_time=epoch_ms),
                    "createTime": now,
                    "updateTime": now,
                    "modifier_uuid": modifier_uuid,
                    "creator_uuid": creator_uuid,
                    "owner_uuid": owner_uuid,
                    "project_uuid": project_uuid,
                    "child_tag": "",
                    "parent_tag": "",
                    "custom_tags": json.dumps(doc.meta.get("tags") or [], ensure_ascii=False),
                    "history_uuid": None,
                },
            )

        for doc in footprint_docs:
            insert_dict(
                cur,
                "components",
                {
                    "uuid": doc.uuid,
                    "title": doc.title.lower(),
                    "display_title": doc.title,
                    "description": doc.meta.get("description", "") or "",
                    "source": doc.meta.get("source", "") or "",
                    "version": "1",
                    "created_at": now,
                    "updated_at": now,
                    "ticket": 1,
                    "docType": 4,
                    "dataStr": native_doc(doc, update_time=epoch_ms),
                    "createTime": now,
                    "updateTime": now,
                    "modifier_uuid": modifier_uuid,
                    "creator_uuid": creator_uuid,
                    "owner_uuid": owner_uuid,
                    "project_uuid": project_uuid,
                    "child_tag": "",
                    "parent_tag": "",
                    "custom_tags": json.dumps(doc.meta.get("tags") or [], ensure_ascii=False),
                    "history_uuid": None,
                },
            )

        for doc in device_docs:
            attrs = doc.meta.get("attributes") or {}
            insert_dict(
                cur,
                "devices",
                {
                    "uuid": doc.uuid,
                    "description": doc.meta.get("description", "") or "",
                    "title": doc.title.lower(),
                    "display_title": doc.title,
                    "images": doc.meta.get("images", "") if isinstance(doc.meta.get("images", ""), str) else json.dumps(doc.meta.get("images", ""), ensure_ascii=False),
                    "source": doc.meta.get("source", "") or "",
                    "version": "1",
                    "ticket": 1,
                    "footprint_type": 4 if attrs.get("Footprint") else 0,
                    "symbol_type": 2 if attrs.get("Symbol") else 0,
                    "created_at": now,
                    "updated_at": now,
                    "createTime": now,
                    "updateTime": now,
                    "modifier_uuid": modifier_uuid,
                    "creator_uuid": creator_uuid,
                    "owner_uuid": owner_uuid,
                    "project_uuid": project_uuid,
                    "child_tag": "",
                    "parent_tag": "",
                    "custom_tags": json.dumps(doc.meta.get("tags") or [], ensure_ascii=False),
                    "history_uuid": None,
                },
            )

        structure["boards"][board_uuid]["title"] = "Board1"
        structure["schematics"][schematic_uuid].update(
            {"name": "Schematic1", "board": board_uuid, "source": "", "version": str(epoch_ms), "updateTime": epoch_ms}
        )
        structure["sheets"][sheet_uuid].update(
            {"title": "P1", "schematic_uuid": schematic_uuid, "source": "", "version": str(epoch_ms), "updateTime": epoch_ms}
        )
        structure["pcbs"][pcb_uuid].update(
            {"title": "PCB1", "board": board_uuid, "parent_uuid": "", "source": "", "version": str(epoch_ms), "updateTime": epoch_ms}
        )
        cur.execute(
            "update project_structures set ticket=?, structure=? where id=?",
            (999, json.dumps(structure, ensure_ascii=False, separators=(",", ":")), structure_id),
        )
        cur.execute(
            "update projects set name=?, pcb_count=?, updated_at=?, boards=?, default_sheet=? where uuid=?",
            (
                project_name or "pcb-hitbox-joy",
                1,
                now,
                json.dumps({board_uuid: "Board1"}, ensure_ascii=False, separators=(",", ":")),
                sheet_uuid,
                project_uuid,
            ),
        )
        if history_source:
            graft_history_snapshot(cur, branch_uuid, history_source)
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()
    return backup_path


def verify(target: Path) -> dict[str, Any]:
    con = sqlite3.connect(f"file:{target}?mode=ro", uri=True)
    cur = con.cursor()
    result: dict[str, Any] = {}
    result["project"] = cur.execute("select name, pcb_count from projects").fetchone()
    result["counts"] = {
        table: cur.execute(f'select count(*) from "{table}"').fetchone()[0]
        for table in ["documents", "schematics", "components", "devices", "coppers", "texts"]
    }
    pcb_row = cur.execute("select uuid,title,display_title,docType,dataStr from documents where docType=3 limit 1").fetchone()
    pcb_data = pcb_row[4] if pcb_row else ""
    records = native_records_from_string(pcb_data)
    sch_row = cur.execute("select uuid,title,display_title,docType,dataStr from documents where docType=1 limit 1").fetchone()
    sch_data = sch_row[4] if sch_row else ""
    sch_records = native_records_from_string(sch_data)
    library_titles = "\n".join(
        str(row[0])
        for row in cur.execute(
            "select display_title from components union all select display_title from devices"
        ).fetchall()
    )
    result["contains"] = {
        "CN1": "CN1" in pcb_data,
        "A1": "A1" in pcb_data,
        "S5B": "S5B-XH" in library_titles,
        "excluded_nets": any(net in pcb_data for net in EXCLUDED_NETS),
    }
    result["pcb_record_counts"] = record_type_counts(records)
    result["schematic_record_counts"] = record_type_counts(sch_records)
    result["schematic_contains"] = {
        "CN1": "CN1" in sch_data,
        "A1": "A1" in sch_data,
        "SW1": "SW1" in sch_data,
        "SW18": "SW18" in sch_data,
        "RP2040": "RP2040" in sch_data,
        "components": record_type_counts(sch_records).get("COMPONENT", 0),
    }
    result["board_outline_mm"] = board_outline_size_mm(records)
    result["cn1"] = find_cn1(records)
    result["pcb_doc"] = cur.execute("select uuid,title,display_title,docType,length(dataStr) from documents where docType=3").fetchall()
    con.close()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--history-source", type=Path, default=None)
    parser.add_argument("--no-backup", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()

    if args.verify_only:
        print(json.dumps(verify(args.target), ensure_ascii=False, indent=2))
        return

    backup_path = rebuild(args.target, args.source, backup=not args.no_backup, history_source=args.history_source)
    print(json.dumps({"target": str(args.target), "backup": str(backup_path) if backup_path else None, "verify": verify(args.target)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
