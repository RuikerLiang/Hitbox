import collections
import json
import shutil
import sqlite3
import time
import uuid
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LEFT_PROJECT = ROOT / "pcb-hitbox-joy-left-100x100.eprj2"
RIGHT_PROJECT = ROOT / "pcb-hitbox-joy-right-100x100.eprj2"
SCHEMATIC_DIR = ROOT / "hardware" / "schematic"
NETLIST_JSON = SCHEMATIC_DIR / "split-100x100-netlist.json"
NETLIST_MD = SCHEMATIC_DIR / "split-100x100-schematic.md"


def uid(n=16):
    return uuid.uuid4().hex[:n]


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def serialize(meta, payload=None):
    if payload is None:
        return f"{dumps(meta)}|||"
    return f"{dumps(meta)}||{dumps(payload)}|"


def common_payload():
    return {"partId": "", "groupId": 0, "locked": False}


def text(value, x, y, size=12, bold=False, align=0):
    payload = common_payload()
    payload.update(
        {
            "zIndex": 10,
            "positionX": x,
            "positionY": y,
            "rotation": 0,
            "value": value,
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
        }
    )
    return ({"type": "TEXT", "ticket": 1, "id": f"sch_text_{uid(8)}"}, payload)


def rect(x1, y1, x2, y2):
    payload = common_payload()
    payload.update(
        {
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
        }
    )
    return ({"type": "RECT", "ticket": 1, "id": f"sch_rect_{uid(8)}"}, payload)


def wire(net, points, label=True):
    wire_id = f"sch_wire_{uid(8)}"
    payload = common_payload()
    payload.update(
        {
            "zIndex": 2,
            "dots": [[coord for point in points for coord in point]],
            "strokeColor": None,
            "strokeStyle": 0,
            "fillColor": "",
            "strokeWidth": None,
            "fillStyle": 1,
        }
    )
    rows = [({"type": "WIRE", "ticket": 1, "id": wire_id}, payload)]
    attr = common_payload()
    attr.update(
        {
            "zIndex": 3,
            "parentId": wire_id,
            "key": "NET",
            "value": net,
            "keyVisible": False,
            "valueVisible": bool(label),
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
        }
    )
    rows.append(({"type": "ATTR", "ticket": 1, "id": f"sch_attr_{uid(8)}"}, attr))
    return rows


LEFT = {
    "title": "pcb-hitbox-joy-left-100x100 schematic / net map",
    "notes": [
        "PCB is intentionally not generated here.",
        "CN1 pin order: 1:GND 2:LEFT 3:RIGHT 4:DOWN 5:UP.",
        "FFC is 12-pin 1:1 to right board.",
    ],
    "blocks": [
        {
            "ref": "CN1",
            "name": "JST-XH 5Pin joystick",
            "pins": [
                ("1", "POWER_GND", "GND"),
                ("2", "LEFT", "LEFT"),
                ("3", "RIGHT", "RIGHT"),
                ("4", "DOWN", "DOWN"),
                ("5", "UP", "UP"),
            ],
        },
        {
            "ref": "J1",
            "name": "12Pin 0.5mm FFC to right board",
            "pins": [
                ("1", "POWER_GND", "GND"),
                ("2", "LEFT", "LEFT"),
                ("3", "RIGHT", "RIGHT"),
                ("4", "DOWN", "DOWN"),
                ("5", "UP", "UP"),
                ("6", "OPT1", "OPT1"),
                ("7", "OPT2", "OPT2"),
                ("8", "OPT3", "OPT3"),
                ("9", "OPT4", "OPT4"),
                ("10", "OPT5", "OPT5"),
                ("11", "OPT6", "OPT6"),
                ("12", "POWER_GND", "GND"),
            ],
        },
        {
            "ref": "SW",
            "name": "Left board switches, other side to POWER_GND",
            "pins": [
                ("SW7", "LEFT", "direction left"),
                ("SW9", "RIGHT", "direction right"),
                ("SW8", "DOWN", "direction down"),
                ("SW18", "UP", "direction up"),
                ("SW1", "OPT1", "aux 1"),
                ("SW2", "OPT2", "aux 2"),
                ("SW3", "OPT3", "aux 3"),
                ("SW4", "OPT4", "aux 4"),
                ("SW5", "OPT5", "aux 5"),
                ("SW6", "OPT6", "aux 6"),
            ],
        },
    ],
}


RIGHT = {
    "title": "pcb-hitbox-joy-right-100x100 schematic / net map",
    "notes": [
        "PCB is intentionally not generated here.",
        "A1 is RP2040-Zero on bottom side in the intended layout.",
        "OLED VCC must connect to 3V3, not 5V.",
        "FFC is 12-pin 1:1 to left board.",
    ],
    "blocks": [
        {
            "ref": "J1",
            "name": "12Pin 0.5mm FFC from left board",
            "pins": [
                ("1", "POWER_GND", "GND"),
                ("2", "LEFT", "LEFT"),
                ("3", "RIGHT", "RIGHT"),
                ("4", "DOWN", "DOWN"),
                ("5", "UP", "UP"),
                ("6", "OPT1", "OPT1"),
                ("7", "OPT2", "OPT2"),
                ("8", "OPT3", "OPT3"),
                ("9", "OPT4", "OPT4"),
                ("10", "OPT5", "OPT5"),
                ("11", "OPT6", "OPT6"),
                ("12", "POWER_GND", "GND"),
            ],
        },
        {
            "ref": "A1",
            "name": "RP2040-Zero module pads used by this project",
            "pins": [
                ("1", "OLED_SDA", "OLED SDA"),
                ("2", "OLED_SCL", "OLED SCL"),
                ("3", "L1", "button L1"),
                ("4", "L2", "button L2"),
                ("5", "R1", "button R1"),
                ("6", "R2", "button R2"),
                ("7", "TRIANGLE", "button triangle"),
                ("8", "CIRCLE", "button circle"),
                ("9", "SQUARE", "button square"),
                ("10", "CROSS", "button cross"),
                ("11", "UP", "from FFC"),
                ("12", "RIGHT", "from FFC"),
                ("13", "DOWN", "from FFC"),
                ("14", "LEFT", "from FFC"),
                ("15", "OPT1", "from FFC"),
                ("16", "OPT2", "from FFC"),
                ("17", "OPT3", "from FFC"),
                ("18", "OPT4", "from FFC"),
                ("19", "OPT5", "from FFC"),
                ("20", "OPT6", "from FFC"),
                ("21", "3V3", "OLED power"),
                ("23", "POWER_GND", "ground"),
            ],
        },
        {
            "ref": "OLED1",
            "name": "0.91 inch SSD1306 I2C OLED header",
            "pins": [
                ("GND", "POWER_GND", "GND"),
                ("VCC", "3V3", "3.3 V only"),
                ("SCL", "OLED_SCL", "I2C clock"),
                ("SDA", "OLED_SDA", "I2C data"),
            ],
        },
        {
            "ref": "SW",
            "name": "Right board switches, other side to POWER_GND",
            "pins": [
                ("SW13", "L1", "L1"),
                ("SW17", "L2", "L2"),
                ("SW12", "R1", "R1"),
                ("SW16", "R2", "R2"),
                ("SW11", "TRIANGLE", "triangle"),
                ("SW15", "CIRCLE", "circle"),
                ("SW10", "SQUARE", "square"),
                ("SW14", "CROSS", "cross"),
            ],
        },
    ],
}


def net_summary(side_data):
    nets = collections.defaultdict(list)
    for block in side_data["blocks"]:
        for pin, net, note in block["pins"]:
            nets[net].append(f"{block['ref']}-{pin} ({note})")
    return dict(sorted(nets.items()))


def draw_block(rows, block, x, y, w):
    row_h = 20
    header_h = 44
    h = header_h + row_h * (len(block["pins"]) + 1)
    rows.append(rect(x, y, x + w, y + h))
    rows.append(text(f"{block['ref']}  {block['name']}", x + 10, y + 22, size=12, bold=True))
    yy = y + 48
    rows.append(text("Pin", x + 10, yy, size=10, bold=True))
    rows.append(text("Net", x + 80, yy, size=10, bold=True))
    rows.append(text("Meaning", x + 220, yy, size=10, bold=True))
    for pin, net, note in block["pins"]:
        yy += row_h
        rows.append(text(str(pin), x + 10, yy, size=10))
        rows.append(text(net, x + 80, yy, size=10))
        rows.append(text(note, x + 220, yy, size=10))
        rows.extend(wire(net, [(x + 70, yy + 1), (x + 200, yy + 1)], label=False))
    return h


def build_schematic_source(side_data, doc_uuid):
    rows = [
        (
            {"type": "DOCHEAD", "ticket": 1},
            {"docType": "SCH_PAGE", "uuid": doc_uuid, "client": "codex-schematic-only"},
        ),
        (
            {"type": "CANVAS", "ticket": 2, "id": "CANVAS"},
            {"originX": 0, "originY": 0, "unit": "0.01inch"},
        ),
    ]
    rows.append(text(side_data["title"], 60, 44, size=18, bold=True))
    y = 76
    for note in side_data["notes"]:
        rows.append(text(f"- {note}", 70, y, size=10))
        y += 20

    col_x = [60, 430]
    y_at_col = [150, 150]
    for idx, block in enumerate(side_data["blocks"]):
        col = idx % 2
        x = col_x[col]
        h = draw_block(rows, block, x, y_at_col[col], 340)
        y_at_col[col] += h + 34

    summary_y = max(y_at_col) + 40
    rows.append(text("Net summary", 60, summary_y, size=15, bold=True))
    yy = summary_y + 34
    for net, refs in net_summary(side_data).items():
        rows.extend(wire(net, [(80, yy), (250, yy)], label=True))
        rows.append(text(", ".join(refs), 280, yy - 8, size=9))
        yy += 24

    out = []
    for i, (meta, payload) in enumerate(rows, 1):
        meta = dict(meta)
        meta["ticket"] = i
        out.append(serialize(meta, payload))
    return "\n".join(out)


def update_project_schematic(path, side_data, stamp):
    backup = path.with_suffix(path.suffix + f".bak-schematic-{stamp}")
    shutil.copy2(path, backup)
    con = sqlite3.connect(path, timeout=10)
    try:
        cur = con.cursor()
        row = cur.execute("select uuid from documents where docType=1 limit 1").fetchone()
        if not row:
            raise RuntimeError(f"no schematic document in {path}")
        source = build_schematic_source(side_data, row[0])
        columns = [r[1] for r in cur.execute("pragma table_info(documents)").fetchall()]
        if "updated_at" in columns:
            cur.execute(
                "update documents set dataStr=?, updated_at=datetime('now') where docType=1",
                (source,),
            )
        else:
            cur.execute("update documents set dataStr=? where docType=1", (source,))
        con.commit()
        return {"project": str(path), "backup": str(backup), "schematic_length": len(source)}
    finally:
        con.close()


def write_netlist_files():
    SCHEMATIC_DIR.mkdir(parents=True, exist_ok=True)
    netlist = {
        "scope": "schematic-only split 100x100 hitbox",
        "pcb_policy": "PCB geometry/routing is not generated by this artifact.",
        "left_project": str(LEFT_PROJECT),
        "right_project": str(RIGHT_PROJECT),
        "left": {**LEFT, "nets": net_summary(LEFT)},
        "right": {**RIGHT, "nets": net_summary(RIGHT)},
    }
    NETLIST_JSON.write_text(json.dumps(netlist, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "# Split 100x100 schematic netlist",
        "",
        "This document is the source of truth for manual PCB layout.",
        "The EasyEDA PCB documents are intentionally not modified by the schematic-only update.",
        "",
    ]
    for title, side in (("Left board", LEFT), ("Right board", RIGHT)):
        lines += [f"## {title}", ""]
        for block in side["blocks"]:
            lines += [f"### {block['ref']} - {block['name']}", "", "| Pin | Net | Meaning |", "|---|---|---|"]
            for pin, net, note in block["pins"]:
                lines.append(f"| {pin} | {net} | {note} |")
            lines.append("")
        lines += ["### Nets", "", "| Net | Connected pins |", "|---|---|"]
        for net, refs in net_summary(side).items():
            lines.append(f"| {net} | {', '.join(refs)} |")
        lines.append("")
    NETLIST_MD.write_text("\n".join(lines), encoding="utf-8")
    return {"json": str(NETLIST_JSON), "markdown": str(NETLIST_MD)}


def inspect_project(path):
    con = sqlite3.connect(path)
    try:
        cur = con.cursor()
        name = cur.execute("select name from projects limit 1").fetchone()[0]
        doc = cur.execute("select uuid, length(dataStr), dataStr from documents where docType=1 limit 1").fetchone()
        source = doc[2]
        counts = collections.Counter()
        for line in source.splitlines():
            if not line.strip():
                continue
            meta = json.loads(line.split("||", 1)[0])
            counts[meta.get("type")] += 1
        return {"project_name": name, "schematic_uuid": doc[0], "schematic_length": doc[1], "counts": dict(counts)}
    finally:
        con.close()


def main():
    missing = [str(p) for p in (LEFT_PROJECT, RIGHT_PROJECT) if not p.exists()]
    if missing:
        raise SystemExit("missing project(s): " + ", ".join(missing))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    report = {
        "updated": [
            update_project_schematic(LEFT_PROJECT, LEFT, stamp),
            update_project_schematic(RIGHT_PROJECT, RIGHT, stamp),
        ],
        "netlist_files": write_netlist_files(),
        "inspection": {
            "left": inspect_project(LEFT_PROJECT),
            "right": inspect_project(RIGHT_PROJECT),
        },
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
