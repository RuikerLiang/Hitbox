import json
import sqlite3
import sys
import time
from pathlib import Path

import generate_split_100x100 as gen
import repair_split_projects_with_easyeda_api as repair


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = [
    ROOT / "pcb-hitbox-joy-left-100x100.eprj2",
    ROOT / "pcb-hitbox-joy-right-100x100.eprj2",
]


def line_row(prefix, index, item):
    return (
        {"type": "LINE", "ticket": 1, "id": f"{prefix}_ar_l_{index:04d}_{gen.uid(6)}"},
        {
            "partitionId": "",
            "groupId": 0,
            "netName": item["net"],
            "layerId": int(item["layer"]),
            "startX": round(float(item["startX"]), 4),
            "startY": round(float(item["startY"]), 4),
            "endX": round(float(item["endX"]), 4),
            "endY": round(float(item["endY"]), 4),
            "width": float(item.get("width", repair.TRACE_WIDTH_MIL)),
            "locked": False,
            "zIndex": 1,
        },
    )


def via_row(prefix, index, item):
    return (
        {"type": "VIA", "ticket": 1, "id": f"{prefix}_ar_v_{index:04d}_{gen.uid(6)}"},
        {
            "partitionId": "",
            "groupId": 0,
            "netName": item["net"],
            "ruleName": "",
            "centerX": round(float(item["x"]), 4),
            "centerY": round(float(item["y"]), 4),
            "holeDiameter": float(item.get("holeDiameter", repair.VIA_HOLE_MIL)),
            "viaDiameter": float(item.get("diameter", repair.VIA_DIAMETER_MIL)),
            "viaType": "NORMAL",
            "topSolderExpansion": -1000,
            "bottomSolderExpansion": -1000,
            "locked": False,
            "unusedInnerLayers": [],
        },
    )


def reticket(rows):
    out = []
    for i, (meta, payload) in enumerate(rows, 1):
        meta = dict(meta)
        meta["ticket"] = i
        if "firstTicket" in meta:
            meta["firstTicket"] = i
        out.append(gen.serialize(meta, payload))
    return "\n".join(out)


def apply_project(path):
    payload = repair.load_payload(path)
    autoroute = payload["summary"]["autoroute"]
    blocking_failures = [f for f in autoroute["failures"] if f.get("net") != "POWER_GND"]
    if blocking_failures:
        raise RuntimeError(f"{path.name}: autoroute failures: {blocking_failures}")

    con = sqlite3.connect(path)
    pcb_source = con.execute("select dataStr from documents where docType=3 limit 1").fetchone()[0]
    rows = [
        (meta, item)
        for meta, item in gen.parse_rows(pcb_source)
        if meta.get("type") not in {"LINE", "VIA"}
    ]
    prefix = "L" if "left" in path.name else "R"
    rows.extend(line_row(prefix, i, item) for i, item in enumerate(payload["lines"], 1))
    rows.extend(via_row(prefix, i, item) for i, item in enumerate(payload["vias"], 1))
    con.execute(
        "update documents set dataStr=?, updated_at=datetime('now') where docType=3",
        (reticket(rows),),
    )
    con.commit()
    con.close()
    return {
        "project": str(path),
        "autoroute": autoroute,
        "check": gen.validate_project(path),
    }


def main():
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backups = []
    results = []
    for path in PROJECTS:
        if not path.exists():
            raise SystemExit(f"missing project: {path}")
        backup = path.with_suffix(path.suffix + f".bak-autoroute-{stamp}")
        backup.write_bytes(path.read_bytes())
        backups.append(str(backup))
        results.append(apply_project(path))
    report = {"backups": backups, "results": results}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    main()
