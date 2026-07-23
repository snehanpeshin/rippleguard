from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import landscape, letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "supplier" / "drawings" / "RippleNode_One_Supplier_Drawing_Packet.pdf"

W, H = landscape(letter)
INK = colors.HexColor("#17202C")
MUTED = colors.HexColor("#5F6B79")
TEAL = colors.HexColor("#126B64")
TEAL_DARK = colors.HexColor("#0D514C")
SOFT = colors.HexColor("#EDF4F2")
PAPER = colors.HexColor("#F7F9FB")
WARN = colors.HexColor("#FFF8E8")
GOLD = colors.HexColor("#9B7A3B")
LINE = colors.HexColor("#D8E0E7")


def title(c: canvas.Canvas, name: str, subtitle: str) -> None:
    c.setFillColor(INK)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(0.45 * inch, H - 0.45 * inch, name)
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 9)
    c.drawString(0.45 * inch, H - 0.68 * inch, subtitle)
    c.setStrokeColor(LINE)
    c.line(0.45 * inch, H - 0.82 * inch, W - 0.45 * inch, H - 0.82 * inch)


def footer(c: canvas.Canvas) -> None:
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 7)
    c.drawString(
        0.45 * inch,
        0.28 * inch,
        "Concept drawing for supplier quotation only. Supplier must provide final CAD, tolerances, Gerbers, DFM review, and manufacturing drawings.",
    )


def label(c: canvas.Canvas, x: float, y: float, text: str) -> None:
    c.setFillColor(TEAL_DARK)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(x, y, text)


def small(c: canvas.Canvas, x: float, y: float, text: str, color=MUTED) -> None:
    c.setFillColor(color)
    c.setFont("Helvetica", 8)
    c.drawString(x, y, text)


def box(c: canvas.Canvas, x: float, y: float, w: float, h: float, fill=PAPER, stroke=INK, radius=8) -> None:
    c.setFillColor(fill)
    c.setStrokeColor(stroke)
    c.setLineWidth(1.2)
    c.roundRect(x, y, w, h, radius, stroke=1, fill=1)


def dimension(c: canvas.Canvas, x1: float, y1: float, x2: float, y2: float, text: str) -> None:
    c.setStrokeColor(TEAL)
    c.setLineWidth(1)
    c.line(x1, y1, x2, y2)
    if abs(y2 - y1) < 2:
        c.line(x1, y1 - 8, x1, y1 + 8)
        c.line(x2, y2 - 8, x2, y2 + 8)
        small(c, (x1 + x2) / 2 - 24, y1 - 16, text, INK)
    else:
        c.line(x1 - 8, y1, x1 + 8, y1)
        c.line(x2 - 8, y2, x2 + 8, y2)
        c.saveState()
        c.translate(x1 - 28, (y1 + y2) / 2)
        c.rotate(90)
        small(c, -28, 0, text, INK)
        c.restoreState()


def bullets(c: canvas.Canvas, x: float, y: float, items: list[str], leading: float = 14) -> None:
    c.setFillColor(MUTED)
    c.setFont("Helvetica", 8)
    for i, item in enumerate(items):
        c.drawString(x, y - i * leading, f"{i + 1}. {item}")


def page_mechanical(c: canvas.Canvas) -> None:
    title(c, "RippleNode One - Mechanical Concept Drawing", "Pilot enclosure target dimensions and supplier notes.")
    label(c, 0.55 * inch, 6.8 * inch, "A. Top View - Enclosure Outer Shell")
    x, y, w, h = 0.7 * inch, 2.25 * inch, 5.6 * inch, 3.75 * inch
    box(c, x, y, w, h, fill=PAPER, radius=28)
    box(c, x + 3.75 * inch, y + 2.45 * inch, 1.15 * inch, 0.78 * inch, fill=WARN, stroke=GOLD, radius=10)
    small(c, x + 3.93 * inch, y + 2.88 * inch, "Antenna keepout", INK)
    small(c, x + 3.93 * inch, y + 2.68 * inch, "plastic only")
    c.setFillColor(SOFT); c.setStrokeColor(TEAL); c.circle(x + 1.05 * inch, y + 0.95 * inch, 0.26 * inch, stroke=1, fill=1)
    small(c, x + 0.66 * inch, y + 0.42 * inch, "recessed button")
    c.setFillColor(WARN); c.setStrokeColor(GOLD); c.circle(x + 2.08 * inch, y + 0.95 * inch, 0.15 * inch, stroke=1, fill=1)
    small(c, x + 1.78 * inch, y + 0.42 * inch, "status LED")
    box(c, x + 4.05 * inch, y + 0.55 * inch, 0.85 * inch, 0.28 * inch, fill=colors.white, radius=5)
    small(c, x + 3.95 * inch, y + 0.18 * inch, "USB-C opening")
    dimension(c, x, y - 0.35 * inch, x + w, y - 0.35 * inch, "56 mm target")
    dimension(c, x - 0.35 * inch, y, x - 0.35 * inch, y + h, "46 mm target")

    label(c, 7.1 * inch, 6.8 * inch, "B. Side View")
    sx, sy = 7.05 * inch, 4.55 * inch
    box(c, sx, sy, 3.7 * inch, 0.72 * inch, fill=PAPER, radius=20)
    box(c, sx + 0.55 * inch, sy + 0.72 * inch, 2.0 * inch, 0.27 * inch, fill=colors.white, radius=4)
    small(c, sx + 0.8 * inch, sy + 1.08 * inch, "internal PCB centerline")
    box(c, sx + 2.75 * inch, sy + 0.23 * inch, 0.52 * inch, 0.23 * inch, fill=colors.white, radius=4)
    small(c, sx + 2.58 * inch, sy - 0.25 * inch, "USB-C port opening")
    dimension(c, sx + 4.0 * inch, sy, sx + 4.0 * inch, sy + 0.72 * inch, "22 mm")

    label(c, 7.1 * inch, 3.65 * inch, "C. Rear / Bottom Feature Zone")
    box(c, 7.05 * inch, 1.58 * inch, 3.7 * inch, 1.6 * inch, fill=PAPER, radius=24)
    box(c, 7.85 * inch, 2.35 * inch, 2.1 * inch, 0.48 * inch, fill=SOFT, stroke=TEAL, radius=10)
    small(c, 8.45 * inch, 2.62 * inch, "adhesive pad zone")
    small(c, 8.35 * inch, 2.43 * inch, "or optional keyhole mount")
    box(c, 8.3 * inch, 1.85 * inch, 1.15 * inch, 0.28 * inch, fill=colors.white, radius=5)
    small(c, 8.32 * inch, 1.55 * inch, "regulatory label area")

    label(c, 0.55 * inch, 1.55 * inch, "D. Mechanical Notes")
    box(c, 0.7 * inch, 0.65 * inch, 5.6 * inch, 0.72 * inch, fill=SOFT, stroke=TEAL, radius=10)
    bullets(c, 0.9 * inch, 1.18 * inch, [
        "Dimensions are pilot targets, not final tooling dimensions.",
        "Use matte ABS or PC/ABS plastic; no metal near antenna.",
        "LED may use small light pipe or translucent insert.",
        "Button should be recessed to avoid accidental reset.",
    ], leading=11)
    footer(c)


def page_pcb(c: canvas.Canvas) -> None:
    title(c, "RippleNode One - PCB Placement Concept", "Board architecture and antenna placement guidance.")
    label(c, 0.55 * inch, 6.8 * inch, "A. Top Placement - 50 mm x 35 mm PCB Target")
    x, y, w, h = 0.7 * inch, 1.65 * inch, 6.2 * inch, 4.35 * inch
    box(c, x, y, w, h, fill=SOFT, stroke=TEAL_DARK, radius=10)
    box(c, x + 3.0 * inch, y + 2.72 * inch, 1.9 * inch, 0.95 * inch, fill=colors.white, radius=6)
    small(c, x + 3.38 * inch, y + 3.25 * inch, "ESP32 module", INK)
    small(c, x + 3.28 * inch, y + 3.02 * inch, "antenna side faces keepout")
    box(c, x + 4.95 * inch, y + 3.0 * inch, 1.25 * inch, 0.85 * inch, fill=WARN, stroke=GOLD, radius=8)
    small(c, x + 5.2 * inch, y + 3.5 * inch, "Antenna", INK)
    small(c, x + 5.18 * inch, y + 3.28 * inch, "keepout", INK)
    small(c, x + 5.02 * inch, y + 3.07 * inch, "No copper / screws / metal")
    box(c, x + 0.35 * inch, y + 0.68 * inch, 0.98 * inch, 0.45 * inch, fill=colors.white, radius=5)
    small(c, x + 0.58 * inch, y + 0.92 * inch, "USB-C")
    box(c, x + 1.75 * inch, y + 0.68 * inch, 0.95 * inch, 0.55 * inch, fill=colors.white, radius=5)
    small(c, x + 1.96 * inch, y + 1.0 * inch, "3.3V")
    small(c, x + 1.9 * inch, y + 0.82 * inch, "regulator")
    box(c, x + 3.2 * inch, y + 0.74 * inch, 0.78 * inch, 0.44 * inch, fill=colors.white, stroke=TEAL, radius=5)
    small(c, x + 3.45 * inch, y + 0.96 * inch, "LED")
    c.setFillColor(colors.white); c.setStrokeColor(INK); c.circle(x + 4.55 * inch, y + 0.96 * inch, 0.28 * inch, stroke=1, fill=1)
    small(c, x + 4.36 * inch, y + 0.5 * inch, "button")
    box(c, x + 0.6 * inch, y + 3.15 * inch, 1.25 * inch, 0.7 * inch, fill=colors.white, radius=6)
    small(c, x + 0.85 * inch, y + 3.55 * inch, "ESD / input")
    small(c, x + 1.0 * inch, y + 3.35 * inch, "protection")
    box(c, x + 0.6 * inch, y + 2.05 * inch, 1.55 * inch, 0.55 * inch, fill=colors.white, radius=6)
    small(c, x + 0.78 * inch, y + 2.35 * inch, "programming/test pads")
    dimension(c, x, y - 0.35 * inch, x + w, y - 0.35 * inch, "50 mm target")
    dimension(c, x - 0.35 * inch, y, x - 0.35 * inch, y + h, "35 mm target")

    label(c, 7.3 * inch, 6.8 * inch, "B. Required Test Pads")
    box(c, 7.3 * inch, 5.05 * inch, 3.05 * inch, 1.25 * inch, fill=SOFT, stroke=TEAL, radius=10)
    small(c, 7.52 * inch, 6.03 * inch, "3.3V   GND   EN/reset")
    small(c, 7.52 * inch, 5.72 * inch, "IO0/boot   TX   RX")
    small(c, 7.52 * inch, 5.38 * inch, "Pogo-pin access preferred.")
    label(c, 7.3 * inch, 4.65 * inch, "C. Supplier PCB Notes")
    box(c, 7.3 * inch, 2.55 * inch, 3.05 * inch, 1.72 * inch, fill=WARN, stroke=GOLD, radius=10)
    bullets(c, 7.52 * inch, 3.98 * inch, [
        "Use pre-certified ESP32 module.",
        "Match vendor RF reference layout.",
        "Keep antenna edge clear.",
        "Add USB ESD protection.",
        "Size regulator for Wi-Fi peaks.",
        "Provide BOM alternates.",
    ], leading=14)
    label(c, 0.55 * inch, 0.9 * inch, "D. Block Diagram")
    blocks = ["USB-C 5V", "Protection", "3.3V", "ESP32 module", "LED", "Button"]
    bx = 0.7 * inch
    for i, text in enumerate(blocks):
        box(c, bx + i * 1.68 * inch, 0.42 * inch, 1.15 * inch, 0.38 * inch, fill=colors.white, radius=5)
        small(c, bx + i * 1.68 * inch + 0.22 * inch, 0.64 * inch, text)
        if i < len(blocks) - 1:
            c.setStrokeColor(MUTED)
            c.line(bx + i * 1.68 * inch + 1.15 * inch, 0.61 * inch, bx + (i + 1) * 1.68 * inch, 0.61 * inch)
    footer(c)


def page_assembly(c: canvas.Canvas) -> None:
    title(c, "RippleNode One - Assembly and Packaging Concept", "Assembly sequence, pilot package contents, and requested supplier outputs.")
    label(c, 0.55 * inch, 6.8 * inch, "A. Exploded Assembly Concept")
    x = 0.85 * inch
    box(c, x + 0.85 * inch, 5.75 * inch, 4.9 * inch, 0.65 * inch, fill=PAPER, radius=22)
    small(c, x + 2.75 * inch, 6.08 * inch, "top plastic shell")
    c.setStrokeColor(TEAL); c.line(x + 3.3 * inch, 5.72 * inch, x + 3.3 * inch, 5.2 * inch)
    box(c, x + 1.35 * inch, 3.35 * inch, 4.0 * inch, 1.65 * inch, fill=SOFT, stroke=TEAL, radius=10)
    box(c, x + 2.28 * inch, 4.15 * inch, 1.55 * inch, 0.58 * inch, fill=colors.white, radius=5)
    small(c, x + 2.7 * inch, 4.48 * inch, "ESP32 module")
    box(c, x + 4.0 * inch, 4.25 * inch, 0.9 * inch, 0.46 * inch, fill=WARN, stroke=GOLD, radius=5)
    small(c, x + 4.18 * inch, 4.5 * inch, "antenna")
    box(c, x + 1.6 * inch, 3.62 * inch, 0.78 * inch, 0.34 * inch, fill=colors.white, radius=5)
    small(c, x + 1.82 * inch, 3.8 * inch, "USB-C")
    c.setFillColor(WARN); c.setStrokeColor(GOLD); c.circle(x + 3.05 * inch, 3.78 * inch, 0.14 * inch, stroke=1, fill=1)
    small(c, x + 2.9 * inch, 3.35 * inch, "LED")
    c.setFillColor(SOFT); c.setStrokeColor(TEAL); c.circle(x + 4.05 * inch, 3.78 * inch, 0.21 * inch, stroke=1, fill=1)
    small(c, x + 3.88 * inch, 3.35 * inch, "button")
    c.line(x + 3.3 * inch, 3.3 * inch, x + 3.3 * inch, 2.77 * inch)
    box(c, x + 0.85 * inch, 2.05 * inch, 4.9 * inch, 0.65 * inch, fill=PAPER, radius=22)
    box(c, x + 2.15 * inch, 2.22 * inch, 2.1 * inch, 0.26 * inch, fill=SOFT, stroke=TEAL, radius=6)
    small(c, x + 2.67 * inch, 2.37 * inch, "label / adhesive zone")

    label(c, 7.2 * inch, 6.8 * inch, "B. Pilot Assembly Sequence")
    box(c, 7.2 * inch, 4.2 * inch, 3.2 * inch, 2.2 * inch, fill=SOFT, stroke=TEAL, radius=10)
    bullets(c, 7.42 * inch, 6.08 * inch, [
        "Program ESP32 firmware.",
        "Power-test PCB from USB-C.",
        "Confirm Wi-Fi test SSID.",
        "Confirm valid sample output.",
        "Test LED and button.",
        "Insert PCB into enclosure.",
        "Apply label / serial number.",
        "Final RF sample check.",
    ], leading=14)
    label(c, 7.2 * inch, 3.72 * inch, "C. Pilot Package Contents")
    box(c, 7.2 * inch, 1.75 * inch, 3.2 * inch, 1.55 * inch, fill=colors.white, radius=10)
    for i, t in enumerate(["RippleNode One device", "USB-C cable", "Quick start card", "QR code to RippleGuard app", "Placement guide"]):
        small(c, 7.42 * inch, 3.05 * inch - i * 0.22 * inch, f"- {t}")
    c.setFillColor(INK); c.setFont("Helvetica-Bold", 11)
    c.drawString(7.42 * inch, 1.98 * inch, "No camera. No microphone. Local-first.")
    label(c, 0.55 * inch, 1.35 * inch, "D. Supplier Deliverables Requested")
    box(c, 0.7 * inch, 0.62 * inch, 9.7 * inch, 0.5 * inch, fill=WARN, stroke=GOLD, radius=8)
    small(c, 0.9 * inch, 0.93 * inch, "Final CAD, PCB Gerbers, assembly drawing, BOM, programming/test jig proposal, production test checklist, and quotation.")
    small(c, 0.9 * inch, 0.74 * inch, "Supplier should flag compliance, RF antenna, thermal, tooling, and lead-time risks before pilot order.")
    footer(c)


def build() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=landscape(letter))
    page_mechanical(c)
    c.showPage()
    page_pcb(c)
    c.showPage()
    page_assembly(c)
    c.save()
    print(OUT)


if __name__ == "__main__":
    build()
