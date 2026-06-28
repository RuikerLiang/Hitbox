from __future__ import annotations

import math
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

PAGE_W = 297.0
PAGE_H = 210.0
PT = 72.0 / 25.4

ASSEMBLY_X = (PAGE_W - 200.0) / 2.0
ASSEMBLY_Y = 55.0
LEFT_X = ASSEMBLY_X
RIGHT_X = ASSEMBLY_X + 100.0
BOARD_Y = ASSEMBLY_Y


def esc_pdf(text: str) -> str:
    return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def mm(x: float) -> float:
    return x * PT


def pdf_y(top_y_mm: float) -> float:
    return mm(PAGE_H - top_y_mm)


class Pdf:
    def __init__(self) -> None:
        self.ops: list[str] = []

    def line_width(self, w_mm: float) -> None:
        self.ops.append(f"{mm(w_mm):.3f} w")

    def stroke_rgb(self, r: float, g: float, b: float) -> None:
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} RG")

    def fill_rgb(self, r: float, g: float, b: float) -> None:
        self.ops.append(f"{r:.3f} {g:.3f} {b:.3f} rg")

    def rect(self, x: float, y: float, w: float, h: float, stroke=True, fill=False) -> None:
        op = "B" if stroke and fill else "S" if stroke else "f"
        self.ops.append(f"{mm(x):.3f} {mm(PAGE_H - y - h):.3f} {mm(w):.3f} {mm(h):.3f} re {op}")

    def line(self, x1: float, y1: float, x2: float, y2: float) -> None:
        self.ops.append(f"{mm(x1):.3f} {pdf_y(y1):.3f} m {mm(x2):.3f} {pdf_y(y2):.3f} l S")

    def circle(self, cx: float, cy: float, r: float, stroke=True, fill=False) -> None:
        k = 0.5522847498
        x = mm(cx)
        y = pdf_y(cy)
        rp = mm(r)
        c = rp * k
        self.ops.append(
            f"{x + rp:.3f} {y:.3f} m "
            f"{x + rp:.3f} {y + c:.3f} {x + c:.3f} {y + rp:.3f} {x:.3f} {y + rp:.3f} c "
            f"{x - c:.3f} {y + rp:.3f} {x - rp:.3f} {y + c:.3f} {x - rp:.3f} {y:.3f} c "
            f"{x - rp:.3f} {y - c:.3f} {x - c:.3f} {y - rp:.3f} {x:.3f} {y - rp:.3f} c "
            f"{x + c:.3f} {y - rp:.3f} {x + rp:.3f} {y - c:.3f} {x + rp:.3f} {y:.3f} c "
            f"{'B' if stroke and fill else 'S' if stroke else 'f'}"
        )

    def text(self, x: float, y: float, text: str, size: float = 3.0, align: str = "left") -> None:
        tx = mm(x)
        ty = pdf_y(y)
        approx_w = len(text) * size * 0.46 * PT
        if align == "center":
            tx -= approx_w / 2.0
        elif align == "right":
            tx -= approx_w
        self.ops.append(f"BT /F1 {mm(size):.3f} Tf {tx:.3f} {ty:.3f} Td ({esc_pdf(text)}) Tj ET")


def switches() -> tuple[list[dict], list[dict]]:
    # Left-board switch centers are copied from the current EasyEDA PCB layout.
    # EasyEDA raw PCB coordinates here use the board top edge as Y=0 and
    # negative Y downward, so printed coordinates use y_mm = -raw_y * 0.0254.
    # Coordinates below are relative to the 100 x 100 mm board's top-left corner.
    left = [
        {"ref": "SW4", "name": "OPT_UP_0", "x": 45.593, "y": 28.702},
        {"ref": "SW1", "name": "LEFT", "x": 14.732, "y": 47.498},
        {"ref": "SW2", "name": "DOWN", "x": 38.608, "y": 50.292},
        {"ref": "SW3", "name": "RIGHT", "x": 61.849, "y": 57.785},
        {"ref": "SW5", "name": "OPT_UP_1", "x": 86.741, "y": 87.122},
    ]
    right = [
        {"ref": "SW10", "name": "SQUARE", "x": 22.0, "y": 52.0},
        {"ref": "SW11", "name": "TRIANGLE", "x": 44.0, "y": 47.0},
        {"ref": "SW12", "name": "R1", "x": 66.0, "y": 47.0},
        {"ref": "SW13", "name": "L1", "x": 88.0, "y": 47.0},
        {"ref": "SW14", "name": "CROSS", "x": 22.0, "y": 73.0},
        {"ref": "SW15", "name": "CIRCLE", "x": 44.0, "y": 68.0},
        {"ref": "SW16", "name": "R2", "x": 66.0, "y": 68.0},
        {"ref": "SW17", "name": "L2", "x": 88.0, "y": 68.0},
    ]
    return left, right


def abs_point(board_x: float, item: dict) -> tuple[float, float]:
    return board_x + item["x"], BOARD_Y + item["y"]


def draw_switch_pdf(pdf: Pdf, board_x: float, item: dict) -> None:
    cx, cy = abs_point(board_x, item)
    pdf.stroke_rgb(0.65, 0.65, 0.65)
    pdf.line_width(0.12)
    pdf.rect(cx - 9.0, cy - 9.0, 18.0, 18.0)
    pdf.stroke_rgb(0.0, 0.0, 0.0)
    pdf.line_width(0.18)
    pdf.rect(cx - 7.0, cy - 7.0, 14.0, 14.0)
    pdf.circle(cx, cy, 1.1)
    pdf.text(cx, cy - 1.4, item["ref"], 2.4, "center")
    pdf.text(cx, cy + 3.0, item["name"], 2.1, "center")


def draw_pdf(path: Path) -> None:
    pdf = Pdf()
    pdf.fill_rgb(0, 0, 0)
    pdf.text(PAGE_W / 2, 15, "Hitbox split 100x100 layout - current left arc - 1:1 A4 landscape", 4.2, "center")
    pdf.text(PAGE_W / 2, 22, "Print with: Actual size / 100%, no Fit to page", 3.0, "center")

    pdf.stroke_rgb(0.1, 0.1, 0.1)
    pdf.line_width(0.25)
    pdf.rect(LEFT_X, BOARD_Y, 100, 100)
    pdf.rect(RIGHT_X, BOARD_Y, 100, 100)
    pdf.line_width(0.1)
    pdf.line(RIGHT_X, BOARD_Y, RIGHT_X, BOARD_Y + 100)
    pdf.text(LEFT_X + 50, BOARD_Y - 5, "LEFT BOARD 100 x 100 mm", 3.0, "center")
    pdf.text(RIGHT_X + 50, BOARD_Y - 5, "RIGHT BOARD 100 x 100 mm", 3.0, "center")

    for bx in (LEFT_X, RIGHT_X):
        for hx, hy in [(7, 7), (93, 7), (7, 93), (93, 93)]:
            pdf.circle(bx + hx, BOARD_Y + hy, 1.7)

    left, right = switches()
    for item in left:
        draw_switch_pdf(pdf, LEFT_X, item)
    for item in right:
        draw_switch_pdf(pdf, RIGHT_X, item)

    pdf.stroke_rgb(0.15, 0.2, 0.65)
    pdf.line_width(0.2)
    pdf.rect(LEFT_X + 5.4, BOARD_Y + 60.0, 11.8, 15.2)
    pdf.text(LEFT_X + 11.3, BOARD_Y + 77.5, "CN1 5Pin", 2.2, "center")
    pdf.rect(LEFT_X + 93.0, BOARD_Y + 72.0, 6.0, 16.0)
    pdf.text(LEFT_X + 96.0, BOARD_Y + 90.5, "J1 FFC", 2.1, "center")
    pdf.rect(RIGHT_X + 1.0, BOARD_Y + 72.0, 6.0, 16.0)
    pdf.text(RIGHT_X + 4.0, BOARD_Y + 90.5, "J1 FFC", 2.1, "center")

    pdf.stroke_rgb(0.1, 0.5, 0.35)
    pdf.rect(RIGHT_X + 8.0, BOARD_Y + 12.0, 38.0, 14.0)
    pdf.text(RIGHT_X + 27.0, BOARD_Y + 20.5, "0.91 OLED front", 2.4, "center")

    pdf.stroke_rgb(0.55, 0.2, 0.2)
    pdf.rect(RIGHT_X + 64.0, BOARD_Y + 6.0, 24.0, 34.0)
    pdf.rect(RIGHT_X + 72.0, BOARD_Y + 2.0, 8.0, 4.0)
    pdf.text(RIGHT_X + 76.0, BOARD_Y + 24.0, "RP2040-Zero", 2.3, "center")
    pdf.text(RIGHT_X + 76.0, BOARD_Y + 28.0, "bottom side", 2.1, "center")
    pdf.text(RIGHT_X + 76.0, BOARD_Y + 0.0, "USB", 2.0, "center")

    pdf.stroke_rgb(0, 0, 0)
    pdf.line_width(0.2)
    y = 176
    pdf.line(LEFT_X, y, LEFT_X + 100, y)
    pdf.line(LEFT_X, y - 2, LEFT_X, y + 2)
    pdf.line(LEFT_X + 100, y - 2, LEFT_X + 100, y + 2)
    pdf.text(LEFT_X + 50, y + 5, "100 mm scale check", 2.6, "center")
    pdf.rect(RIGHT_X, y - 5, 10, 10)
    pdf.text(RIGHT_X + 18, y + 1.5, "10 mm square", 2.6, "left")
    pdf.text(PAGE_W / 2, 196, "MX switch drawing: 18 mm keycap clearance box + 14 x 14 mm plate cutout box. This is a layout/print guide, not Gerber.", 2.5, "center")

    stream = "\n".join(pdf.ops).encode("latin-1")
    objects: list[bytes] = []
    objects.append(b"<< /Type /Catalog /Pages 2 0 R >>")
    objects.append(b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>")
    objects.append(
        f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {mm(PAGE_W):.3f} {mm(PAGE_H):.3f}] "
        f"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>".encode("latin-1")
    )
    objects.append(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{idx} 0 obj\n".encode("latin-1") + obj + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode("latin-1")
    for off in offsets[1:]:
        out += f"{off:010d} 00000 n \n".encode("latin-1")
    out += f"trailer << /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode("latin-1")
    path.write_bytes(out)


def svg_text(x: float, y: float, text: str, size: float = 3.0, anchor: str = "start") -> str:
    return f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size:.3f}" text-anchor="{anchor}" font-family="Arial">{text}</text>'


def draw_switch_svg(board_x: float, item: dict) -> str:
    cx, cy = abs_point(board_x, item)
    return "\n".join(
        [
            f'<rect x="{cx-9:.3f}" y="{cy-9:.3f}" width="18" height="18" fill="none" stroke="#aaa" stroke-width="0.12"/>',
            f'<rect x="{cx-7:.3f}" y="{cy-7:.3f}" width="14" height="14" fill="none" stroke="#000" stroke-width="0.18"/>',
            f'<circle cx="{cx:.3f}" cy="{cy:.3f}" r="1.1" fill="none" stroke="#000" stroke-width="0.18"/>',
            svg_text(cx, cy - 1.4, item["ref"], 2.4, "middle"),
            svg_text(cx, cy + 3.0, item["name"], 2.1, "middle"),
        ]
    )


def draw_svg(path: Path) -> None:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{PAGE_W}mm" height="{PAGE_H}mm" viewBox="0 0 {PAGE_W} {PAGE_H}">',
        '<rect x="0" y="0" width="297" height="210" fill="white"/>',
        svg_text(PAGE_W / 2, 15, "Hitbox split 100x100 layout - 1:1 A4 landscape", 4.2, "middle"),
        svg_text(PAGE_W / 2, 22, "Print with: Actual size / 100%, no Fit to page", 3.0, "middle"),
        f'<rect x="{LEFT_X}" y="{BOARD_Y}" width="100" height="100" fill="none" stroke="#111" stroke-width="0.25"/>',
        f'<rect x="{RIGHT_X}" y="{BOARD_Y}" width="100" height="100" fill="none" stroke="#111" stroke-width="0.25"/>',
        f'<line x1="{RIGHT_X}" y1="{BOARD_Y}" x2="{RIGHT_X}" y2="{BOARD_Y+100}" stroke="#666" stroke-width="0.1"/>',
        svg_text(LEFT_X + 50, BOARD_Y - 5, "LEFT BOARD 100 x 100 mm", 3.0, "middle"),
        svg_text(RIGHT_X + 50, BOARD_Y - 5, "RIGHT BOARD 100 x 100 mm", 3.0, "middle"),
    ]
    for bx in (LEFT_X, RIGHT_X):
        for hx, hy in [(7, 7), (93, 7), (7, 93), (93, 93)]:
            parts.append(f'<circle cx="{bx+hx}" cy="{BOARD_Y+hy}" r="1.7" fill="none" stroke="#000" stroke-width="0.18"/>')
    left, right = switches()
    parts.extend(draw_switch_svg(LEFT_X, item) for item in left)
    parts.extend(draw_switch_svg(RIGHT_X, item) for item in right)
    parts.extend(
        [
            f'<rect x="{LEFT_X+5.4}" y="{BOARD_Y+60.0}" width="11.8" height="15.2" fill="none" stroke="#263caa" stroke-width="0.2"/>',
            svg_text(LEFT_X + 11.3, BOARD_Y + 77.5, "CN1 5Pin", 2.2, "middle"),
            f'<rect x="{LEFT_X+93.0}" y="{BOARD_Y+72.0}" width="6" height="16" fill="none" stroke="#263caa" stroke-width="0.2"/>',
            svg_text(LEFT_X + 96.0, BOARD_Y + 90.5, "J1 FFC", 2.1, "middle"),
            f'<rect x="{RIGHT_X+1.0}" y="{BOARD_Y+72.0}" width="6" height="16" fill="none" stroke="#263caa" stroke-width="0.2"/>',
            svg_text(RIGHT_X + 4.0, BOARD_Y + 90.5, "J1 FFC", 2.1, "middle"),
            f'<rect x="{RIGHT_X+8.0}" y="{BOARD_Y+12.0}" width="38" height="14" fill="none" stroke="#25805a" stroke-width="0.2"/>',
            svg_text(RIGHT_X + 27.0, BOARD_Y + 20.5, "0.91 OLED front", 2.4, "middle"),
            f'<rect x="{RIGHT_X+64.0}" y="{BOARD_Y+6.0}" width="24" height="34" fill="none" stroke="#993333" stroke-width="0.2"/>',
            f'<rect x="{RIGHT_X+72.0}" y="{BOARD_Y+2.0}" width="8" height="4" fill="none" stroke="#993333" stroke-width="0.2"/>',
            svg_text(RIGHT_X + 76.0, BOARD_Y + 24.0, "RP2040-Zero", 2.3, "middle"),
            svg_text(RIGHT_X + 76.0, BOARD_Y + 28.0, "bottom side", 2.1, "middle"),
            svg_text(RIGHT_X + 76.0, BOARD_Y + 0.0, "USB", 2.0, "middle"),
            f'<line x1="{LEFT_X}" y1="176" x2="{LEFT_X+100}" y2="176" stroke="#000" stroke-width="0.2"/>',
            f'<line x1="{LEFT_X}" y1="174" x2="{LEFT_X}" y2="178" stroke="#000" stroke-width="0.2"/>',
            f'<line x1="{LEFT_X+100}" y1="174" x2="{LEFT_X+100}" y2="178" stroke="#000" stroke-width="0.2"/>',
            svg_text(LEFT_X + 50, 181, "100 mm scale check", 2.6, "middle"),
            f'<rect x="{RIGHT_X}" y="171" width="10" height="10" fill="none" stroke="#000" stroke-width="0.2"/>',
            svg_text(RIGHT_X + 18, 177.5, "10 mm square", 2.6),
            svg_text(PAGE_W / 2, 196, "MX switch drawing: 18 mm keycap clearance box + 14 x 14 mm plate cutout box. This is a layout/print guide, not Gerber.", 2.5, "middle"),
            "</svg>",
        ]
    )
    path.write_text("\n".join(parts), encoding="utf-8")


def write_coords(path: Path) -> None:
    left, right = switches()
    lines = [
        "# Hitbox A4 1:1 print layout coordinates",
        "",
        "Coordinate origin is each 100x100 board's top-left corner, in mm.",
        "Left-board switch centers are copied from the current EasyEDA layout with y_mm = -raw_y * 0.0254.",
        "",
        "## Left board",
    ]
    for item in left:
        lines.append(f"- {item['ref']} {item['name']}: ({item['x']:.2f}, {item['y']:.2f})")
    lines.extend(
        [
            "- CN1 5Pin body: x=5.40..17.20, y=60.00..75.20",
            "- J1 FFC: body x=93.00..99.00, y=72.00..88.00",
            "",
            "## Right board",
        ]
    )
    for item in right:
        lines.append(f"- {item['ref']} {item['name']}: ({item['x']:.2f}, {item['y']:.2f})")
    lines.extend(
        [
            "- J1 FFC: body x=1.00..7.00, y=72.00..88.00",
            "- OLED front module: x=8.00..46.00, y=12.00..26.00",
            "- RP2040-Zero bottom body: x=64.00..88.00, y=6.00..40.00; USB at top edge",
            "",
            "Print instruction: use A4 landscape, Actual size / 100%, no Fit to page.",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    stems = [
        "hitbox-layout-a4-1to1",
        "hitbox-layout-a4-1to1-current-left",
    ]
    for stem in stems:
        draw_pdf(OUT / f"{stem}.pdf")
        draw_svg(OUT / f"{stem}.svg")
        write_coords(OUT / f"{stem}-coordinates.md")
        print(OUT / f"{stem}.pdf")
        print(OUT / f"{stem}.svg")
        print(OUT / f"{stem}-coordinates.md")


if __name__ == "__main__":
    main()
