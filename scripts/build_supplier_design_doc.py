from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "supplier" / "RippleNode_One_Supplier_Design_Spec.docx"


INK = "17202C"
MUTED = "5F6B79"
TEAL = "126B64"
TEAL_DARK = "0D514C"
SOFT = "F4F6F8"
LINE = "D8E0E7"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_text(cell, text: str, bold: bool = False, color: str = INK) -> None:
    cell.text = ""
    para = cell.paragraphs[0]
    para.paragraph_format.space_after = Pt(0)
    run = para.add_run(text)
    run.bold = bold
    run.font.name = "Calibri"
    run.font.size = Pt(9.5)
    run.font.color.rgb = RGBColor.from_string(color)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER


def set_table_borders(table, color: str = LINE) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = borders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            borders.append(element)
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "6")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)


def set_column_widths(table, widths) -> None:
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width)


def add_kv_table(doc: Document, rows: list[tuple[str, str]]) -> None:
    table = doc.add_table(rows=0, cols=2)
    table.autofit = False
    set_table_borders(table)
    set_column_widths(table, [1.7, 4.55])
    for label, value in rows:
        cells = table.add_row().cells
        set_cell_text(cells[0], label, bold=True, color=TEAL_DARK)
        set_cell_shading(cells[0], SOFT)
        set_cell_text(cells[1], value)
    doc.add_paragraph()


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.autofit = False
    set_table_borders(table)
    set_column_widths(table, widths)
    for cell, header in zip(table.rows[0].cells, headers):
        set_cell_shading(cell, SOFT)
        set_cell_text(cell, header, bold=True, color=TEAL_DARK)
    for row in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, row):
            set_cell_text(cell, value)
    doc.add_paragraph()


def add_bullets(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(item)


def add_numbered(doc: Document, items: list[str]) -> None:
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.add_run(f" {item}")


def add_note(doc: Document, title: str, text: str) -> None:
    table = doc.add_table(rows=1, cols=1)
    table.autofit = False
    set_table_borders(table, color="C8D3DC")
    set_column_widths(table, [6.25])
    cell = table.cell(0, 0)
    set_cell_shading(cell, "EDF4F2")
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    r.bold = True
    r.font.color.rgb = RGBColor.from_string(TEAL_DARK)
    r.font.size = Pt(10)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run(text)
    r2.font.size = Pt(9.5)
    r2.font.color.rgb = RGBColor.from_string(INK)
    doc.add_paragraph()


def configure_styles(doc: Document) -> None:
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)
    section.header_distance = Inches(0.35)
    section.footer_distance = Inches(0.35)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor.from_string(INK)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10

    title = styles["Title"]
    title.font.name = "Calibri"
    title.font.size = Pt(24)
    title.font.bold = True
    title.font.color.rgb = RGBColor.from_string(INK)
    title.paragraph_format.space_after = Pt(4)

    for name, size, color, before, after in [
        ("Heading 1", 16, TEAL_DARK, 16, 7),
        ("Heading 2", 13, TEAL, 10, 5),
        ("Heading 3", 11.5, INK, 8, 3),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)

    for name in ("List Bullet", "List Number"):
        style = styles[name]
        style.font.name = "Calibri"
        style.font.size = Pt(10.2)
        style.paragraph_format.space_after = Pt(4)
        style.paragraph_format.left_indent = Inches(0.32)
        style.paragraph_format.first_line_indent = Inches(-0.18)


def add_footer(doc: Document) -> None:
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("RippleNode One supplier design specification | Prototype hardware brief")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string(MUTED)


def build() -> None:
    doc = Document()
    configure_styles(doc)
    add_footer(doc)

    doc.add_paragraph("RippleNode One", style="Title")
    subtitle = doc.add_paragraph()
    subtitle.paragraph_format.space_after = Pt(10)
    r = subtitle.add_run("Supplier Design Specification and Pilot Manufacturing Brief")
    r.font.size = Pt(13)
    r.font.color.rgb = RGBColor.from_string(MUTED)

    add_kv_table(
        doc,
        [
            ("Product", "RippleGuard camera-free room privacy monitor"),
            ("Device", "RippleNode One"),
            ("Revision", "v0.1 prototype supplier draft"),
            ("Date", "July 23, 2026"),
            ("Audience", "Prototype hardware supplier, PCB assembly partner, enclosure supplier, or industrial design partner"),
        ],
    )

    add_note(
        doc,
        "Supplier goal",
        "Design and quote a low-cost pilot-ready ESP32 wireless disturbance node with USB power, one status LED, one setup button, plastic enclosure, and RF-safe antenna placement.",
    )

    doc.add_heading("1. Product Summary", level=1)
    doc.add_paragraph(
        "RippleGuard is a camera-free room privacy monitoring product. RippleNode One is the first hardware device for RippleGuard. It is a small USB-powered ESP32-based wireless disturbance node that sits near an existing Wi-Fi router, doorway, desk, cabinet, or protected area."
    )
    doc.add_paragraph(
        "The device does not use a camera or microphone. It does not identify people, record conversations, or create medical or safety-critical alerts. It reads wireless signal changes and sends room-level signal samples to the RippleGuard app through a local bridge."
    )

    doc.add_heading("2. Supplier Deliverables", level=1)
    add_bullets(
        doc,
        [
            "PCB schematic and layout review",
            "Prototype PCB fabrication and assembly",
            "Plastic enclosure concept suitable for pilot units",
            "BOM with part numbers, alternates, and lead times",
            "Basic firmware flashing support",
            "Assembly and test process proposal",
            "Unit cost estimate at 10, 50, 200, 500, and 1,000 units",
            "Notes on RF layout, manufacturability, and compliance risk",
        ],
    )

    doc.add_heading("3. Product Requirements", level=1)
    doc.add_heading("Functional Requirements", level=2)
    add_bullets(
        doc,
        [
            "Use one pre-certified ESP32 Wi-Fi/BLE module.",
            "Connect to a configured Wi-Fi network.",
            "Sample RSSI or equivalent Wi-Fi signal strength data.",
            "Send local sample packets to a bridge computer or gateway over the local network.",
            "Support a future firmware path for ESP32 CSI or richer signal features if feasible.",
            "Provide one visible status LED and one recessed setup/calibration button.",
            "Use USB-powered operation and a plastic enclosure with antenna keepout.",
        ],
    )
    doc.add_heading("Non-Functional Requirements", level=2)
    add_bullets(
        doc,
        [
            "Low-cost first build with simple assembly.",
            "No battery in v1.",
            "No camera, microphone, display, speaker, or cellular module.",
            "No medical, safety-critical, or emergency claims on labeling or packaging.",
        ],
    )

    doc.add_heading("4. Preferred Hardware Architecture", level=1)
    add_table(
        doc,
        ["Block", "Requirement", "Supplier Notes"],
        [
            ["MCU/radio", "ESP32-WROOM, ESP32-C3, or ESP32-S3 module", "Prefer a pre-certified module with integrated antenna. Recommend best option for cost, availability, RF stability, and CSI feasibility."],
            ["Power input", "USB-C power-only", "No data required for normal use. Add ESD protection near connector."],
            ["Regulator", "5V to 3.3V regulator", "Must handle ESP32 Wi-Fi current peaks with margin."],
            ["LED", "One RGB LED or one single-color LED", "RGB preferred for setup feedback; single-color acceptable for cost reduction."],
            ["Button", "One tactile switch", "Recessed or flush enclosure access. Used for baseline, setup mode, and factory reset."],
            ["Test pads", "3.3V, GND, EN, IO0/BOOT, TX, RX", "Needed for programming, debug, and production test."],
            ["Enclosure", "Matte ABS or PC/ABS plastic", "No metal around antenna. No lens-like opening."],
        ],
        [1.05, 2.0, 3.2],
    )

    doc.add_heading("5. PCB Requirements", level=1)
    add_bullets(
        doc,
        [
            "Size target: 50 mm x 35 mm.",
            "Layer count: 2-layer acceptable if RF module layout rules are followed.",
            "USB-C connector on one short edge.",
            "ESP32 module at opposite edge with antenna facing outward toward plastic enclosure wall.",
            "Button and LED on top face.",
            "Mounting holes optional for pilot enclosure.",
        ],
    )
    add_note(
        doc,
        "Antenna keepout",
        "The supplier must follow the module vendor reference layout exactly. Avoid copper pour, screws, metalized labels, dense wiring, battery, tall metal parts, and USB hardware near the antenna area.",
    )

    doc.add_heading("6. Enclosure Requirements", level=1)
    add_table(
        doc,
        ["Feature", "Target"],
        [
            ["Form", "Rounded rectangle or small puck"],
            ["Dimensions", "Width 52-58 mm; height 42-48 mm; depth 18-24 mm"],
            ["Material", "Matte ABS or PC/ABS plastic"],
            ["Color", "Charcoal, graphite, or soft white"],
            ["External features", "USB-C opening, LED window/light pipe, recessed setup button, optional adhesive pad or keyhole mount"],
            ["Avoid", "Lens-like circles, microphone-hole patterns, speaker grilles, medical styling, alarm styling, metal faceplate"],
        ],
        [1.6, 4.65],
    )

    doc.add_heading("7. LED and Button Behavior", level=1)
    add_table(
        doc,
        ["State", "LED Behavior"],
        [
            ["Booting", "Slow blue pulse"],
            ["Ready / quiet", "Soft green"],
            ["Calibration", "Amber pulse"],
            ["Event noticed", "Brief amber flash"],
            ["Bridge disconnected", "Slow blue blink"],
            ["Error", "Red double blink"],
        ],
        [2.2, 4.05],
    )
    add_bullets(
        doc,
        [
            "Short press: mark current room as quiet baseline.",
            "Long press 5 seconds: setup mode.",
            "Long press 12 seconds: factory reset.",
        ],
    )

    doc.add_heading("8. Firmware and Data Contract", level=1)
    doc.add_paragraph("For the first pilot, firmware can be simple. The device should connect to Wi-Fi and transmit signal samples locally.")
    add_table(
        doc,
        ["Field", "Example", "Purpose"],
        [
            ["timestamp", "1720000000", "Sample time"],
            ["nodeId", "ripplenode-one", "Device identity"],
            ["rssi", "-54", "Wi-Fi signal strength reading"],
            ["noise", "2.4", "Rolling noise estimate"],
            ["delta", "6.8", "Change from baseline"],
            ["motionEnergy", "42", "Room disturbance score"],
            ["confidence", "76", "Signal-quality score"],
        ],
        [1.45, 1.35, 3.45],
    )
    doc.add_paragraph("Future firmware may add amplitudeProxy, phaseProxy, and subcarrierEnergy. The supplier should keep the protocol extensible.")

    doc.add_heading("9. Manufacturing Plan", level=1)
    add_table(
        doc,
        ["Phase", "Quantity", "Goal"],
        [
            ["Bench prototype", "5-10 units", "Verify Wi-Fi connection, RSSI sampling, bridge streaming, and placement workflow."],
            ["Pilot prototype", "25-50 units", "Custom PCB, printed/low-cost enclosure, basic programming jig, and multi-room placement tests."],
            ["Pre-production", "200-500 units", "DFM review, compliance pre-scan, improved enclosure tooling, and production test process."],
        ],
        [1.6, 1.1, 3.55],
    )

    doc.add_heading("10. Quality Control Tests", level=1)
    add_table(
        doc,
        ["Test", "Acceptance Criteria"],
        [
            ["Power", "Device boots reliably from standard USB 5V source."],
            ["Wi-Fi", "Connects to configured test SSID."],
            ["Sample output", "Emits valid sample packet within 10 seconds of connection."],
            ["LED", "Shows boot, ready, calibration, and error states."],
            ["Button", "Detects short press and long press."],
            ["Enclosure", "USB-C fits cleanly; button accessible; LED visible."],
            ["RF layout", "Antenna keepout matches module vendor guidance."],
        ],
        [1.65, 4.6],
    )

    doc.add_heading("11. Compliance and Labeling Notes", level=1)
    add_bullets(
        doc,
        [
            "Use a pre-certified ESP32 module where possible.",
            "Final product testing may still be needed before commercial sale.",
            "Any antenna changes may affect certification path.",
            "Avoid medical, safety, surveillance, or emergency claims.",
            "Label as a privacy-monitoring prototype or room-awareness device.",
        ],
    )
    add_note(
        doc,
        "Suggested pilot label",
        "RippleNode One | Camera-free room privacy monitor node | USB 5V | No camera. No microphone. | Prototype / pilot unit",
    )

    doc.add_heading("12. Supplier Questions for Quote", level=1)
    add_numbered(
        doc,
        [
            "Which ESP32 module do you recommend for cost, availability, RF stability, and future CSI feasibility?",
            "Can you provide schematic, PCB layout, assembly, and enclosure support?",
            "What is the expected unit cost at 10, 50, 200, 500, and 1,000 units?",
            "What is the lead time for prototype PCB assembly?",
            "Can you support pre-flashing firmware?",
            "Can you create a simple programming/test jig?",
            "Can you provide 3D enclosure CAD and prototype prints?",
            "What compliance risks should be addressed before paid pilot sales?",
            "What enclosure material and antenna orientation do you recommend?",
            "Can you provide alternate BOM parts for supply chain flexibility?",
        ],
    )

    doc.add_heading("13. Non-Negotiable Design Boundaries", level=1)
    add_bullets(
        doc,
        [
            "Keep the first device USB-powered.",
            "Keep the device camera-free and microphone-free.",
            "Use a pre-certified ESP32 module unless explicitly approved otherwise.",
            "Preserve antenna keepout rules and keep plastic near the antenna.",
            "Do not add battery, display, speaker, cellular module, or extra sensors in v1 unless approved.",
        ],
    )

    doc.add_heading("14. Supplier Response Checklist", level=1)
    add_bullets(
        doc,
        [
            "Recommended architecture",
            "BOM estimate",
            "PCB quote",
            "Assembly quote",
            "Enclosure quote",
            "Prototype timeline",
            "Pilot timeline",
            "Compliance notes",
            "Risk notes",
            "Required files from MicroCD Labs",
        ],
    )

    doc.add_heading("15. Reference Links", level=1)
    add_bullets(
        doc,
        [
            "Product site: https://ripplenode.one/",
            "App dashboard: https://ripplenode.one/app.html",
            "GitHub repository: https://github.com/snehanpeshin/rippleguard",
            "MicroCD Labs product page: https://www.microcdlabs.com/rippleguard.html",
        ],
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
