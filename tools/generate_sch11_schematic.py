import json
import shutil
import sqlite3
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = [
    ("left", ROOT / "pcb-hitbox-joy-left-100x100.eprj2"),
    ("right", ROOT / "pcb-hitbox-joy-right-100x100.eprj2"),
    ("left", ROOT / "pcb-hitbox-joy-left-schematic-only.eprj2"),
    ("right", ROOT / "pcb-hitbox-joy-right-schematic-only.eprj2"),
]


LEFT = {
    "title": "pcb-hitbox-joy-left-100x100 schematic",
    "notes": [
        "CN1 pin order: 1:GND 2:LEFT 3:RIGHT 4:DOWN 5:UP",
        "J1 is 12-pin FFC, 1:1 to right board",
        "Left board has no RP2040-Zero",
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
            "name": "12Pin FFC to right board",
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
            "name": "Left switches, other side to POWER_GND",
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
    "title": "pcb-hitbox-joy-right-100x100 schematic",
    "notes": [
        "A1 is RP2040-Zero, intended for bottom side placement",
        "OLED VCC connects to 3V3, not 5V",
        "J1 is 12-pin FFC, 1:1 to left board",
    ],
    "blocks": [
        {
            "ref": "J1",
            "name": "12Pin FFC from left board",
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
            "name": "RP2040-Zero module pads used",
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
            "name": "0.91 inch SSD1306 I2C OLED",
            "pins": [
                ("GND", "POWER_GND", "GND"),
                ("VCC", "3V3", "3.3V only"),
                ("SCL", "OLED_SCL", "I2C clock"),
                ("SDA", "OLED_SDA", "I2C data"),
            ],
        },
        {
            "ref": "SW",
            "name": "Right switches, other side to POWER_GND",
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


class SchBuilder:
    def __init__(self):
        self.next_id = 1
        self.rows = [
            ["DOCTYPE", "SCH", "1.1"],
            ["HEAD", {"originX": 0, "originY": 0, "version": "2.1.20.89e71804", "maxId": 1}],
            ["FONTSTYLE", "st_title", None, None, None, 18, 0, 0, 0, None, 1, 0],
            ["FONTSTYLE", "st_head", None, None, None, 12, 0, 0, 0, None, 1, 0],
            ["FONTSTYLE", "st_body", None, None, None, 9, 0, 0, 0, None, 1, 0],
            ["FONTSTYLE", "st_note", None, None, None, 10, 0, 0, 0, None, 1, 0],
            ["LINESTYLE", "st_line", None, 0, None, 1, None],
        ]

    def eid(self):
        value = f"e{self.next_id}"
        self.next_id += 1
        return value

    def text(self, x, y, value, style="st_body"):
        self.rows.append(["TEXT", self.eid(), x, y, 0, value, style, 0])

    def rect(self, x1, y1, x2, y2):
        self.rows.append(["RECT", self.eid(), x1, y1, x2, y2, 0, 0, 0, "st_line", 0])

    def line(self, x1, y1, x2, y2):
        self.rows.append(["POLY", self.eid(), [x1, y1, x2, y2], False, "st_line", 0])

    def source(self):
        self.rows[1][1]["maxId"] = self.next_id
        return "\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in self.rows)


def draw_block(builder, block, x, y, w):
    row_h = 20
    h = 68 + row_h * len(block["pins"])
    builder.rect(x, y, x + w, y + h)
    builder.text(x + 10, y + 22, f"{block['ref']}  {block['name']}", "st_head")
    builder.text(x + 10, y + 48, "Pin", "st_body")
    builder.text(x + 82, y + 48, "Net", "st_body")
    builder.text(x + 218, y + 48, "Meaning", "st_body")
    for idx, (pin, net, meaning) in enumerate(block["pins"]):
        yy = y + 70 + row_h * idx
        builder.text(x + 10, yy, str(pin), "st_body")
        builder.text(x + 82, yy, net, "st_body")
        builder.text(x + 218, yy, meaning, "st_body")
        builder.line(x + 70, yy + 1, x + 205, yy + 1)
    return h


def build_source(side_data):
    builder = SchBuilder()
    builder.text(60, 44, side_data["title"], "st_title")
    y = 76
    for note in side_data["notes"]:
        builder.text(70, y, "- " + note, "st_note")
        y += 20
    col_x = [60, 430]
    y_at_col = [150, 150]
    for idx, block in enumerate(side_data["blocks"]):
        col = idx % 2
        h = draw_block(builder, block, col_x[col], y_at_col[col], 340)
        y_at_col[col] += h + 34
    return builder.source()


def update_project(side, path, stamp):
    side_data = LEFT if side == "left" else RIGHT
    source = build_source(side_data)
    backup = path.with_suffix(path.suffix + f".bak-sch11-{stamp}")
    shutil.copy2(path, backup)
    con = sqlite3.connect(path)
    try:
        cur = con.cursor()
        cur.execute("update documents set dataStr=?, updated_at=datetime('now') where docType=1", (source,))
        con.commit()
    finally:
        con.close()
    return {"project": str(path), "backup": str(backup), "sch_length": len(source)}


def inspect(path):
    con = sqlite3.connect(path)
    try:
        cur = con.cursor()
        source = cur.execute("select dataStr from documents where docType=1 limit 1").fetchone()[0]
    finally:
        con.close()
    counts = {}
    for line in source.splitlines():
        if not line.strip():
            continue
        typ = json.loads(line)[0]
        counts[typ] = counts.get(typ, 0) + 1
    return {"length": len(source), "first": source.splitlines()[0], "counts": counts}


def main():
    missing = [str(path) for _, path in PROJECTS if not path.exists()]
    if missing:
        raise SystemExit("missing projects: " + ", ".join(missing))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    updated = [update_project(side, path, stamp) for side, path in PROJECTS]
    checks = {str(path): inspect(path) for _, path in PROJECTS}
    print(json.dumps({"updated": updated, "checks": checks}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
