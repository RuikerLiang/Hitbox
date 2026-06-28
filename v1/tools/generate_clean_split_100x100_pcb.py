import collections
import copy
import json
import shutil
import sqlite3
import time
from pathlib import Path

import generate_split_100x100 as gen


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = [
    ("left", ROOT / "pcb-hitbox-joy-left-100x100.eprj2"),
    ("right", ROOT / "pcb-hitbox-joy-right-100x100.eprj2"),
    ("left", ROOT / "pcb-hitbox-joy-left-schematic-only.eprj2"),
    ("right", ROOT / "pcb-hitbox-joy-right-schematic-only.eprj2"),
]


def source_project():
    pcb, rows, libs = gen.load_project()
    by_designator, footprint_pads = gen.index_source(rows, libs)
    return rows, by_designator, footprint_pads


def component_rows_clean(side, by_designator, footprint_pads):
    posmap = gen.component_position_map(side)
    comps = {}
    dynamic_rows = []
    for designator, (x, y, angle, layer) in posmap.items():
        comp = gen.clone_component(designator, by_designator[designator], x, y, angle, layer)
        comps[designator] = comp

    if side == "right":
        a1 = comps["A1"]
        for _, payload, arr in a1["padnets"]:
            if not isinstance(payload, dict):
                continue
            pin = str(arr[2])
            if pin == "1":
                payload["padNet"] = "OLED_SDA"
            elif pin == "2":
                payload["padNet"] = "OLED_SCL"
            elif pin == "21":
                payload["padNet"] = "3V3"
            elif pin == "23":
                payload["padNet"] = "POWER_GND"
            elif payload.get("padNet") == "power_GND":
                payload["padNet"] = "POWER_GND"

    for comp in comps.values():
        dynamic_rows.extend(gen.make_component_rows(comp))

    if side == "left":
        ffc_rows, _ = gen.ffc_pads("LFFC", 96.0, gen.FFC_Y_MM)
        dynamic_rows.extend(ffc_rows)
        dynamic_rows.extend(
            [
                gen.string_row("J1 FFC 1:GND 2:L 3:R 4:D 5:U 6-11:OPT 12:GND", 42, 53, layer=3, size=0.9),
                gen.string_row("CN1 JOYSTICK 1:GND 2:L 3:R 4:D 5:U", 13, 78, layer=3, size=0.9, angle=90),
                gen.string_row("LEFT 100x100 - route manually, no autoroute", 50, 6, layer=3, size=1.0),
            ]
        )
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
        ]
    else:
        ffc_rows, _ = gen.ffc_pads("RFFC", 4.0, gen.FFC_Y_MM)
        oled_rows, _ = gen.oled_pads("OLED", 18.0, 84.0)
        dynamic_rows.extend(ffc_rows)
        dynamic_rows.extend(oled_rows)
        dynamic_rows.extend(
            [
                gen.string_row("J1 FFC 1:GND 2:L 3:R 4:D 5:U 6-11:OPT 12:GND", 41, 53, layer=3, size=0.9),
                gen.string_row("OLED: GND VCC SCL SDA / VCC=3V3", 31, 87.2, layer=3, size=0.9),
                gen.string_row("RP2040-Zero on bottom side", 70, 96, layer=9, size=1.0),
                gen.string_row("RIGHT 100x100 - route manually, no autoroute", 51, 6, layer=3, size=1.0),
            ]
        )
        nets = [
            "POWER_GND",
            "3V3",
            "OLED_SDA",
            "OLED_SCL",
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
            "L1",
            "L2",
            "R1",
            "R2",
            "TRIANGLE",
            "CIRCLE",
            "SQUARE",
            "CROSS",
        ]
    return dynamic_rows, nets


def pcb_doc_uuid(path):
    con = sqlite3.connect(path)
    try:
        cur = con.cursor()
        return cur.execute("select uuid from documents where docType=3 limit 1").fetchone()[0]
    finally:
        con.close()


def update_pcb(path, side, source_rows, by_designator, footprint_pads, stamp):
    backup = path.with_suffix(path.suffix + f".bak-cleanpcb-{stamp}")
    shutil.copy2(path, backup)
    rows, nets = component_rows_clean(side, by_designator, footprint_pads)
    pcb_source = gen.build_pcb_source(source_rows, rows, nets, pcb_doc_uuid(path), f"{side}-100x100-clean")

    con = sqlite3.connect(path)
    try:
        cur = con.cursor()
        cur.execute("update documents set dataStr=?, updated_at=datetime('now') where docType=3", (pcb_source,))
        con.commit()
    finally:
        con.close()
    return {"project": str(path), "backup": str(backup), "side": side, "pcb_length": len(pcb_source)}


def validate(path):
    con = sqlite3.connect(path)
    try:
        cur = con.cursor()
        pcb = cur.execute("select dataStr from documents where docType=3 limit 1").fetchone()[0]
    finally:
        con.close()
    rows = gen.parse_rows(pcb)
    counts = collections.Counter(meta.get("type") for meta, _ in rows)
    board_points = []
    for meta, payload in rows:
        if meta.get("type") == "POLY" and isinstance(payload, dict) and payload.get("polyType") == "BOARD_OUTLINE":
            path_items = payload.get("path", [])
            idx = 0
            while idx < len(path_items):
                item = path_items[idx]
                if isinstance(item, (int, float)) and idx + 1 < len(path_items):
                    board_points.append((item, path_items[idx + 1]))
                    idx += 2
                elif item == "L" and idx + 2 < len(path_items):
                    board_points.append((path_items[idx + 1], path_items[idx + 2]))
                    idx += 3
                elif item == "ARC" and idx + 3 < len(path_items):
                    board_points.append((path_items[idx + 2], path_items[idx + 3]))
                    idx += 4
                else:
                    idx += 1
    xs = [p[0] for p in board_points]
    ys = [p[1] for p in board_points]
    size = None
    if xs and ys:
        size = [round((max(xs) - min(xs)) / gen.MM, 3), round((max(ys) - min(ys)) / gen.MM, 3)]
    return {"counts": dict(counts), "board_size_mm": size}


def main():
    missing = [str(path) for _, path in PROJECTS if not path.exists()]
    if missing:
        raise SystemExit("missing projects: " + ", ".join(missing))
    stamp = time.strftime("%Y%m%d-%H%M%S")
    source_rows, by_designator, footprint_pads = source_project()
    updated = []
    checks = {}
    for side, path in PROJECTS:
        updated.append(update_pcb(path, side, source_rows, by_designator, footprint_pads, stamp))
        checks[str(path)] = validate(path)
    print(json.dumps({"updated": updated, "checks": checks}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
