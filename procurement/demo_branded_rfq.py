"""
DEMO — গৃহস্থী ওএস RFQ, styled to match the reference workbook
(173_Ullon_STFL_..._grihostiOS_v3.xlsx).

Design grammar taken from the reference:

  ground        default white (no Rice Paper fill on the page)
  title band    plum fill #3B1E3F, Inter Bold 15, white, left
  subtitle band #F0EFEE fill, Inter 10, plum, left
  table header  plum fill, Inter Bold 11, white, centred, bottom rule plum
  section band  #F0E3D6 fill, Inter 11, left, bottom rule #DBD7DA
  body rows     no fill, Inter 11 plum, bottom rule #DBD7DA only (no grid)
  summary band  amber #B45309 fill, Inter Bold 11, white, centred
  total row     #F0E3D6 fill, Inter Bold 11
  numbers       Baloo Da 2, #,##0.00, left
  caption       9pt, colour #806D81
  logo          gh-lockup-color on row 3, 1200×400 at natural size

Output: DEMO_RFQ_Summary_Model.xlsx
"""

import math
from pathlib import Path

import openpyxl
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

try:
    from PIL import Image as PILImage
except ImportError:                                   # pragma: no cover
    PILImage = None

OUT_DIR = Path(r"C:\Users\ShoebTahseen\Downloads")
BRAND = Path(
    r"C:\Users\ShoebTahseen\Desktop\xmix\mbc\brandville"
    r"\stfl-projects\grihostios\assets"
)
LOGO = BRAND / "gh-lockup-color@1200.png"

PLUM = "FF3B1E3F"
BAND = "FFF0EFEE"      # subtitle / subtotal rows
SECT = "FFF0E3D6"      # section header rows
AMBER = "FFB45309"
RULE = "FFDBD7DA"      # body bottom rule
PLUM_RULE = "FF3B1E3F"
MUTED = "FF806D81"
WHITE = "FFFFFFFF"

EN = "STFL Inter"
EN_B = "STFL Inter Bold"
BN = "STFL Baloo Da 2"
BN_B = "STFL Baloo Da 2 Bold"

BOTTOM = Border(bottom=Side(style="thin", color=RULE))
BOTTOM_PLUM = Border(bottom=Side(style="thin", color=PLUM_RULE))


def style(cell, *, font=None, fill=None, align=None, border=None):
    if font:
        cell.font = font
    if fill:
        cell.fill = PatternFill("solid", fgColor=fill)
    if align:
        cell.alignment = align
    if border:
        cell.border = border
    return cell


def band(ws, row, first_col, last_col, *, fill, font, text=None,
         align=None, border=None):
    """Merge a full-width band row and style it."""
    ws.merge_cells(start_row=row, start_column=first_col,
                   end_row=row, end_column=last_col)
    c = ws.cell(row=row, column=first_col)
    if text is not None:
        c.value = text
    style(c, font=font, fill=fill, align=align, border=border)
    return c


def block(ws, first_row, last_row, first_col, last_col, *, fill, font,
          text=None, align=None, border=None):
    """Merge a multi-row block (ONE merge) and fill every cell in the range.

    A single spanning merge lets wrapped text flow across the rows. Filling
    every cell keeps the band colour visible on the rows the merge does not
    paint. Never add a second merge over the same cells — overlapping merged
    ranges make Excel reject the whole workbook.
    """
    ws.merge_cells(start_row=first_row, start_column=first_col,
                   end_row=last_row, end_column=last_col)
    c = ws.cell(row=first_row, column=first_col)
    if text is not None:
        c.value = text
    style(c, font=font, fill=fill, align=align, border=border)
    pf = PatternFill("solid", fgColor=fill)
    for rr in range(first_row, last_row + 1):
        for cc in range(first_col, last_col + 1):
            ws.cell(row=rr, column=cc).fill = pf
    if border is not None:
        for cc in range(first_col, last_col + 1):
            ws.cell(row=last_row, column=cc).border = border
    return c


def body(ws, row, values, *, last_col):
    """Write a body row: no fill, bottom rule, centred except long text."""
    for i, v in enumerate(values, start=1):
        c = ws.cell(row=row, column=i)
        c.value = v
        style(
            c,
            font=Font(name=EN, sz=11, color=PLUM),
            align=Alignment(
                horizontal="left" if i >= 3 else "center",
                vertical="center",
                wrap_text=True,
            ),
            border=BOTTOM,
        )


# --------------------------------------------------------------------------- #
def build_summary():
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.sheet_properties.tabColor = PLUM
    ws.sheet_view.showGridLines = False

    widths = {"A": 34, "B": 34, "C": 30, "D": 42}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    # --- title / subtitle ------------------------------------------------ #
    band(ws, 1, 1, 4, fill=PLUM,
         text="RFQ Summary — Elevated Modular Container Home",
         font=Font(name=EN_B, sz=15, color=WHITE),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[1].height = 54

    band(ws, 2, 1, 4, fill=BAND,
         text="Site A · Plot 013, Road 107B, Sector 10 (Hararbari), "
              "Purbachal New Town, Dhaka 1460",
         font=Font(name=EN, sz=10, color=PLUM),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[2].height = 36

    ws.row_dimensions[3].height = 48
    ws.row_dimensions[4].height = 15

    # logo on row 3, 1200×400 lockup displayed at 132×44 px
    if LOGO.exists():
        flat = OUT_DIR / "_logo_rgb.png"
        if PILImage is not None:
            im = PILImage.open(LOGO).convert("RGBA")
            canvas = PILImage.new("RGB", im.size, (255, 255, 255))
            canvas.paste(im, mask=im.split()[3])
            canvas.save(flat)
            src = flat
        else:
            src = LOGO
        img = XLImage(str(src))
        img.width = 132
        img.height = 44
        ws.add_image(img, "A3")

    # --- project input --------------------------------------------------- #
    r = 5
    for i, head in enumerate(("Project input", "Value")):
        style(ws.cell(row=r, column=i + 1, value=head),
              font=Font(name=EN_B, sz=11, color=WHITE),
              fill=PLUM,
              align=Alignment(horizontal="center", vertical="center",
                              wrap_text=True),
              border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15

    rows = [
        ("Package", "1 elevated modular home"),
        ("Module", "40 ft High Cube container"),
        ("Footprint", "12192 × 2438 mm external"),
        ("Shell height", "2896 mm"),
        ("Gross floor area", "Approx. 29.7 m²"),
        ("Elevation", "1000 mm above finished ground level"),
        ("Occupancy", "1–3 persons"),
        ("Storeys", "1 occupied level"),
        ("Structure", "Container shell on 6 RC pedestals + ground beams"),
        ("Servicing", "100% off-grid: PV, battery, borehole, treatment"),
        ("Location", "Plot 013, Road 107B, Sector 10, Purbachal, Dhaka 1460"),
        ("Authority", "RAJUK · BNBC 2020"),
        ("Currency", "Bangladeshi Taka (BDT)"),
    ]
    r = 6
    for a, b in rows:
        for i, v in enumerate((a, b)):
            style(ws.cell(row=r, column=i + 1, value=v),
                  font=Font(name=EN, sz=11, color=PLUM),
                  align=Alignment(horizontal="left", vertical="center",
                                  wrap_text=True),
                  border=BOTTOM)
        ws.row_dimensions[r].height = 28
        r += 1

    autofit_rows(ws, widths, first_row=6, last_row=18, min_h=28)

    r += 1                                    # spacer

    # --- cost summary band (amber) --------------------------------------- #
    heads = ("Cost summary", "Site A (BDT)", "Bidder response", "Notes")
    for i, h in enumerate(heads):
        style(ws.cell(row=r, column=i + 1, value=h),
              font=Font(name=EN_B, sz=11, color=WHITE),
              fill=AMBER,
              align=Alignment(horizontal="center", vertical="center",
                              wrap_text=True),
              border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1

    cost = [
        ("Subtotal before contingency",
         f"=IF('Detailed BOQ'!G{BOQ_SUBTOTAL_ROW}=0,\"\","
         f"'Detailed BOQ'!G{BOQ_SUBTOTAL_ROW})", "", ""),
        ("Contingency", "", "Bidder to enter %", ""),
        ("Taxes / duties", "", "Bidder to enter", ""),
        ("Permits / statutory fees", "", "Bidder to enter",
         "State included / excluded"),
    ]
    for a, b, c_, d in cost:
        for col, v in enumerate((a, b, c_, d), start=1):
            cell = ws.cell(row=r, column=col, value=v)
            style(cell,
                  font=Font(name=EN, sz=11, color=PLUM),
                  fill=BAND,
                  align=Alignment(horizontal="left", vertical="center",
                                  wrap_text=True),
                  border=BOTTOM)
            if col == 2:
                cell.font = Font(name=BN, sz=11, color=PLUM)
                cell.number_format = "#,##0.00"
        ws.row_dimensions[r].height = 28
        r += 1

    # total row: #F0E3D6, bold — blank, bidder completes it
    for i, v in enumerate(("Grand total", "", "Bidder to enter", "")):
        style(ws.cell(row=r, column=i + 1, value=v),
              font=Font(name=EN_B, sz=11, color=PLUM),
              fill=SECT,
              align=Alignment(horizontal="left", vertical="center",
                              wrap_text=True),
              border=BOTTOM)
    ws.row_dimensions[r].height = 28
    r += 1

    # --- caption ---------------------------------------------------------- #
    c = ws.cell(row=r, column=1,
                value="No prices are entered by the employer. Every rate and "
                      "quantity is the bidder's to complete.")
    style(c, font=Font(name=EN, sz=9, color=MUTED),
          align=Alignment(horizontal="left", vertical="center"), border=BOTTOM)
    ws.row_dimensions[r].height = 18
    r += 1

    # --- interpretation band ---------------------------------------------- #
    band(ws, r, 1, 4, fill=PLUM, text="Important interpretation",
         font=Font(name=EN_B, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center", wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1

    start = r
    block(ws, r, r + 3, 1, 4, fill=BAND,
          text="This RFQ is preliminary and is issued to obtain comparable "
               "quotations. The drawings and quantities are indicative, not an "
               "engineered take-off. Final award and construction release "
               "require approved site-specific drawings and engineering to "
               "BNBC 2020. The bidder is responsible for verifying all "
               "quantities and for pricing the complete scope, including the "
               "100% off-grid servicing.",
          font=Font(name=EN, sz=11, color=PLUM),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True),
          border=BOTTOM)
    for rr in range(start, start + 4):
        ws.row_dimensions[rr].height = 26.1
    r = start + 4
    ws.row_dimensions[r].height = 15
    r += 1

    # --- basis band -------------------------------------------------------- #
    band(ws, r, 1, 4, fill=PLUM, text="Basis of measurement / exclusions",
         font=Font(name=EN_B, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center", wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1

    start = r
    block(ws, r, r + 4, 1, 4, fill=BAND,
          text="Dimensions are the container's external size. Gross floor area "
               "is the container footprint, approx. 29.7 m². Excluded from the "
               "bidder's price unless stated: land cost, RAJUK approval fees, "
               "utility deposits (not applicable — the building is off-grid), "
               "air-conditioning, and full fire detection. All quantities are "
               "the bidder's to verify on site before pricing.",
          font=Font(name=EN, sz=11, color=PLUM),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True),
          border=BOTTOM)
    for rr in range(start, start + 5):
        ws.row_dimensions[rr].height = 23.1
    r = start + 5

    ws.print_area = f"A1:D{r}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    ws.freeze_panes = "A5"
    return wb


# BOQ item list. No prices: the bidder enters Qty and Rate. The quantity
# column is left blank where it is the bidder's to measure.
BOQ_ITEMS = [
    # code, section, description, unit, qty (None = bidder to measure)
    ("A01", "Preliminaries", "Site survey, set-out and geotechnical "
     "investigation allowance", "lot", None),
    ("A02", "Preliminaries", "Design, structural calculations and shop "
     "drawings for approval", "lot", None),
    ("A03", "Preliminaries", "Mobilisation, temporary facilities, site "
     "safety and welfare", "lot", None),
    ("B01", "Substructure", "Excavation, disposal, backfill and compaction "
     "for pedestals and beams", "m³", None),
    ("B02", "Substructure", "RCC footings, pedestals 400 x 400 and ground "
     "beams 300 x 400", "m³", None),
    ("B03", "Substructure", "Reinforcement steel, deformed bar", "kg", None),
    ("B04", "Substructure", "Formwork, placing, compaction and curing labour",
     "m²", None),
    ("B05", "Substructure", "Galvanised anchor bolts, base plates and "
     "anchorage hardware", "set", None),
    ("C01", "Container shell", "40 ft High Cube container, new or one-trip "
     "preferred, insulated", "unit", None),
    ("C02", "Container shell", "Corner castings, cut-outs for door and "
     "windows, structural reinforcement", "lot", None),
    ("C03", "Container shell", "Wall insulation, 75 mm PIR, with vapour "
     "control and lining", "m²", None),
    ("C04", "Container shell", "Internal lining and wall finishes", "m²", None),
    ("C05", "Container shell", "Floor build-up: 18 mm ply, insulation and "
     "finished floor", "m²", None),
    ("D01", "Roof", "0.47 mm colour-coated profile roof sheet with overhang",
     "m²", None),
    ("D02", "Roof", "Roof insulation and ceiling with condensation control",
     "m²", None),
    ("D03", "Roof", "Flashing, self-drilling fasteners, gutter and rainwater "
     "discharge", "lot", None),
    ("E01", "Envelope", "Aluminium / glass shopfront, doors and hardware",
     "m²", None),
    ("E02", "Envelope", "Fascia / sign band, ACP on steel sub-frame", "m²",
     None),
    ("E03", "Envelope", "Anti-corrosion primer and protective topcoat",
     "m²", None),
    ("F01", "Finishes", "Internal paint, sealant and steel touch-up", "m²",
     None),
    ("G01", "Electrical", "Distribution board, breakers, RCD, earthing and "
     "testing", "lot", None),
    ("G02", "Electrical", "Wiring, lighting, sockets and small power",
     "m²", None),
    ("G03", "Electrical", "Solar PV array, 11 x 1.0 kWp modules, mounting "
     "and DC cabling", "kWp", None),
    ("G04", "Electrical", "Battery bank, inverter, charge controller and "
     "battery bay", "lot", None),
    ("G05", "Electrical", "Off-grid distribution, changeover and metering",
     "lot", None),
    ("H01", "Water", "Borehole, casing, pump and headworks", "lot", None),
    ("H02", "Water", "Water treatment to potable standard", "lot", None),
    ("H03", "Water", "Water storage tank and booster pump", "lot", None),
    ("H04", "Water", "Internal cold-water pipework and sanitary fittings",
     "lot", None),
    ("J01", "Waste", "Septic tank / soakaway and 110 mm uPVC drainage",
     "lot", None),
    ("K01", "Fire & safety", "Extinguishers, exit and emergency lighting",
     "lot", None),
    ("L01", "Logistics", "Transport, lifting plan, craneage and placement",
     "lot", None),
    ("M01", "Completion", "Testing, commissioning, as-built drawings, O&M "
     "manuals and handover", "lot", None),
    ("N01", "Time", "Construction period from award to handover", "days",
     None),
]

# BOQ layout constants (referenced by the Summary sheet)
BOQ_FIRST_ROW = 5
BOQ_LAST_ROW = BOQ_FIRST_ROW + len(BOQ_ITEMS) - 1
BOQ_SUBTOTAL_ROW = BOQ_LAST_ROW + 1
BOQ_CONTINGENCY_ROW = BOQ_SUBTOTAL_ROW + 1
BOQ_TOTAL_ROW = BOQ_CONTINGENCY_ROW + 1


def build_boq(wb):
    """Detailed BOQ — quantities and rates are left for the bidder to fill."""
    ws = wb.create_sheet("Detailed BOQ")
    ws.sheet_properties.tabColor = PLUM
    ws.sheet_view.showGridLines = False

    widths = {"A": 8, "B": 20, "C": 54, "D": 9, "E": 12, "F": 14,
              "G": 12, "H": 14, "I": 34}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    band(ws, 1, 1, 9, fill=PLUM,
         text="Detailed Bill of Quantities — Elevated Modular Container Home · Site A",
         font=Font(name=EN_B, sz=15, color=WHITE),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[1].height = 54

    band(ws, 2, 1, 9, fill=BAND,
         text="Quantities and rates to be completed by the bidder · "
              "40 ft High Cube · Currency: BDT · BNBC 2020",
         font=Font(name=EN, sz=10, color=PLUM),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[2].height = 37.5
    ws.row_dimensions[3].height = 15

    heads = ("Item", "Section", "Description / Specification", "Unit",
             "Qty\n(bidder)", "Rate (৳)\n(bidder)", "Amount (৳)",
             "Rate basis / source note", "Remarks")
    head_row(ws, 4, heads, 9)
    ws.row_dimensions[4].height = 33.95

    r = BOQ_FIRST_ROW
    for code, section, desc, unit, qty in BOQ_ITEMS:
        ws.cell(row=r, column=1, value=code)
        ws.cell(row=r, column=2, value=section)
        ws.cell(row=r, column=3, value=desc)
        ws.cell(row=r, column=4, value=unit)
        ws.cell(row=r, column=5, value=qty)
        ws.cell(row=r, column=6, value=None)          # bidder rate
        # Amount = Qty x Rate, blank until both are entered
        ws.cell(row=r, column=7,
                value=f"=IF(AND(ISNUMBER(E{r}),ISNUMBER(F{r})),E{r}*F{r},\"\")")
        ws.cell(row=r, column=8, value=None)          # bidder note
        ws.cell(row=r, column=9, value=None)
        for col in range(1, 10):
            c = ws.cell(row=r, column=col)
            style(
                c,
                font=Font(name=EN, sz=10, color=PLUM),
                align=Alignment(
                    horizontal="left" if col in (3, 8, 9) else "center",
                    vertical="center", wrap_text=True),
                border=BOTTOM,
            )
            if col in (5, 6, 7):
                c.font = Font(name=BN, sz=10, color=PLUM)
                c.number_format = "#,##0.00"
            if col == 4:
                c.font = Font(name=EN, sz=9, color=MUTED)
        r += 1

    # --- summary rows ------------------------------------------------------ #
    def total_row(row, label, amount_formula, *, fill, bold=True):
        ws.merge_cells(start_row=row, start_column=1, end_row=row,
                       end_column=6)
        for i in range(1, 10):
            c = ws.cell(row=row, column=i)
            style(c,
                  font=Font(name=EN_B if bold else EN, sz=11, color=PLUM),
                  fill=fill,
                  align=Alignment(horizontal="left" if i == 1 else "center",
                                  vertical="center", wrap_text=True),
                  border=BOTTOM)
        ws.cell(row=row, column=1, value=label)
        if amount_formula is not None:
            ac = ws.cell(row=row, column=7, value=amount_formula)
            ac.font = Font(name=BN_B, sz=11, color=PLUM)
            ac.number_format = "#,##0.00"
        ws.row_dimensions[row].height = 28.5

    sub = (f"=IF(COUNT(G{BOQ_FIRST_ROW}:G{BOQ_LAST_ROW})=0,\"\","
           f"SUM(G{BOQ_FIRST_ROW}:G{BOQ_LAST_ROW}))")
    total_row(BOQ_SUBTOTAL_ROW, "BOQ SUBTOTAL", sub, fill=BAND)
    ws.cell(row=BOQ_SUBTOTAL_ROW, column=8,
            value="VAT / tax and statutory charges not included.").font = \
        Font(name=EN, sz=9, color=MUTED)
    ws.cell(row=BOQ_SUBTOTAL_ROW, column=8).alignment = Alignment(
        horizontal="left", vertical="center", wrap_text=True)

    total_row(BOQ_CONTINGENCY_ROW, "Contingency allowance (state %)",
              f"=IF(G{BOQ_SUBTOTAL_ROW}=\"\",\"\",G{BOQ_SUBTOTAL_ROW}*0)",
              fill=BAND)
    total_row(BOQ_TOTAL_ROW, "TOTAL INCLUDING CONTINGENCY",
              f"=IF(G{BOQ_SUBTOTAL_ROW}=\"\",\"\","
              f"G{BOQ_SUBTOTAL_ROW}+G{BOQ_CONTINGENCY_ROW})", fill=SECT)

    note = ws.cell(row=BOQ_TOTAL_ROW + 2, column=1,
                   value="The employer has not entered quantities or rates. "
                         "Each bidder completes columns E, F and H. "
                         "Amount is calculated only when both Qty and Rate "
                         "are numeric. Quantities marked 'lot' are the "
                         "bidder's to substantiate.")
    style(note, font=Font(name=EN, sz=9, color=MUTED),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True))
    ws.merge_cells(start_row=BOQ_TOTAL_ROW + 2, start_column=1,
                   end_row=BOQ_TOTAL_ROW + 3, end_column=9)
    ws.row_dimensions[BOQ_TOTAL_ROW + 2].height = 20
    ws.row_dimensions[BOQ_TOTAL_ROW + 3].height = 20

    autofit_rows(ws, widths, first_row=5, last_row=BOQ_LAST_ROW, min_h=26)
    ws.print_area = f"A1:I{BOQ_TOTAL_ROW + 3}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.freeze_panes = "A5"
    return ws


BANGLA_MULT = 1.9           # a Bangla glyph averages much wider than a Latin one


def _eff_len(part):
    """Effective character count, weighting Bangla glyphs as wider."""
    return sum(BANGLA_MULT if "\u0980" <= ch <= "\u09ff" else 1.0
               for ch in part)


def _line_count(text, width, sz):
    """Estimate how many wrapped lines `text` needs in a column of `width`.

    9.6 rather than 11 is a safety factor: Excel's column width counts
    characters of the default font, and real proportional text fits fewer
    characters per line than the nominal width suggests.
    """
    if text is None:
        return 1
    cpl = max(6.0, width * 9.6 / float(sz))
    total = 0
    for part in str(text).split("\n"):
        eff = _eff_len(part)
        total += max(1, math.ceil(eff / cpl))
    return max(1, total)


def autofit_rows(ws, widths, *, first_row=1, last_row=None, min_h=22.0,
                 pad=7.0):
    """Set each row's height from its wrapped content.

    openpyxl cannot measure text, so estimate: Excel column width is roughly
    "characters of the default font", so chars-per-line ≈ width × 9.6 / size.
    Bangla glyphs are weighted wider, and a Bangla line also needs more
    vertical space (matra above, descenders below) — so cells containing
    Bangla use a larger line-height factor. Merged cells use the merged span.
    """
    if last_row is None:
        last_row = ws.max_row
    merged = {}
    for rng in ws.merged_cells.ranges:
        if rng.min_row == rng.max_row:
            span = sum(widths.get(openpyxl.utils.get_column_letter(c), 9)
                       for c in range(rng.min_col, rng.max_col + 1))
            merged[(rng.min_row, rng.min_col)] = span
            for c in range(rng.min_col + 1, rng.max_col + 1):
                merged[(rng.min_row, c)] = None      # covered cell

    for r in range(first_row, last_row + 1):
        need = min_h
        for c in range(1, ws.max_column + 1):
            col = openpyxl.utils.get_column_letter(c)
            if col not in widths:
                continue
            key = (r, c)
            if key in merged:
                if merged[key] is None:
                    continue
                w = merged[key]
            else:
                w = widths[col]
            cell = ws.cell(row=r, column=c)
            if cell.value is None:
                continue
            sz = cell.font.sz or 11
            lines = _line_count(cell.value, w, sz)
            has_bn = any("\u0980" <= ch <= "\u09ff" for ch in str(cell.value))
            factor = 1.52 if has_bn else 1.32
            need = max(need, lines * float(sz) * factor + pad)
        ws.row_dimensions[r].height = round(need, 2)


def new_sheet(wb, name, ncols, widths, title, subtitle, *, freeze="A5",
              header_row=4, title_sz=15):
    """Create a sheet with the reference frame: plum title, #F0EFEE subtitle."""
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    band(ws, 1, 1, ncols, fill=PLUM, text=title,
         font=Font(name=EN_B, sz=title_sz, color=WHITE),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[1].height = 54

    band(ws, 2, 1, ncols, fill=BAND, text=subtitle,
         font=Font(name=EN, sz=10, color=PLUM),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[2].height = 30.75

    ws.row_dimensions[3].height = 15
    ws.row_dimensions[header_row].height = 37.5
    if freeze:
        ws.freeze_panes = freeze
    return ws


def head_row(ws, row, heads, ncols):
    """Plum header row, Inter Bold 11 white, centred, plum bottom rule."""
    for i, h in enumerate(heads, start=1):
        style(ws.cell(row=row, column=i, value=h),
              font=Font(name=EN_B, sz=11, color=WHITE),
              fill=PLUM,
              align=Alignment(horizontal="center", vertical="center",
                              wrap_text=True),
              border=BOTTOM_PLUM)


def sect_row(ws, row, ncols, text):
    """#F0E3D6 section band, Inter 11, left, bottom rule #DBD7DA."""
    band(ws, row, 1, ncols, fill=SECT, text=text,
         font=Font(name=EN, sz=11, color=PLUM),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)


def bn_row(ws, row, values, ncols, *, heights=28.5, bold_first=False,
           sizes=None, vtop=False):
    """Bangla-bearing body row: no fill, bottom rule, STFL Baloo Da 2."""
    for i in range(1, ncols + 1):
        v = values[i - 1] if i - 1 < len(values) else None
        sz = sizes.get(i, 11) if sizes else 11
        name = BN_B if (bold_first and i == 1) else BN
        style(ws.cell(row=row, column=i, value=v),
              font=Font(name=name, sz=sz, color=PLUM),
              align=Alignment(horizontal="left", vertical="top" if vtop
                              else "center", wrap_text=True),
              border=BOTTOM)
    ws.row_dimensions[row].height = heights


def note_row(ws, row, ncols, text, height=45.95):
    band(ws, row, 1, ncols, fill=None, text=text,
         font=Font(name=EN, sz=10, color=MUTED),
         align=Alignment(horizontal="left", vertical="top", wrap_text=True))
    ws.row_dimensions[row].height = height


# --------------------------------------------------------------------------- #
def build_terms(wb):
    ws = new_sheet(
        wb, "Terms & Conditions", 3,
        {"A": 10, "B": 27, "C": 92},
        "Terms & Conditions — Turnkey Supply-and-Build\n"
        "শর্তাবলি — টার্নকি সরবরাহ ও নির্মাণ",
        "Site A · Plot 013, Road 107B, Sector 10, Purbachal New Town, Dhaka 1460\n"
        "সাইট এ · প্লট ০১৩, রোড ১০৭বি, সেক্টর ১০, পূর্বাচল, ঢাকা ১৪৬০",
        header_row=4,
    )
    ws["A1"].font = Font(name=BN, sz=11, color=WHITE)
    ws["A2"].font = Font(name=BN, sz=11, color=PLUM)
    head_row(ws, 4, ("Clause\nধারা", "Topic\nবিষয়", "Terms\nশর্ত"), 3)
    ws.print_title_rows = "$4:$4"

    # (clause, topic, terms) — bilingual inline, as in the reference
    rows = [
        ("S", "1 · Contract model\n১ · চুক্তির ধরন"),
        ("1.1", "Turnkey supply-and-build\nটার্নকি সরবরাহ ও নির্মাণ",
         "One contractor is responsible for supply, installation, connection, "
         "testing and handover of the complete elevated container home. "
         "Single point responsibility: the employer deals with one party.\n"
         "এক ঠিকাদারই পূর্ণ এলিভেটেড কন্টেইনার হোমের সরবরাহ, স্থাপন, সংযোগ, "
         "পরীক্ষা ও হস্তান্তরের দায়িত্বে থাকবেন। একক দায়বদ্ধতা।"),
        ("1.2", "Scope of this package\nএই প্যাকেজের পরিধি",
         "One elevated modular container home on Site A, approx. 29.7 m² gross, "
         "founded and raised approx. 1.0 m above ground. Quantities in the BOQ "
         "are preliminary, not an engineered take-off.\n"
         "সাইট এ-তে একটি এলিভেটেড মডুলার কন্টেইনার হোম, প্রায় ২৯.৭ বর্গমিটার। "
         "BOQ-এর পরিমাণ প্রাথমিক, প্রকৌশল-নির্ধারিত নয়।"),
        ("1.3", "Contract basis\nচুক্তির ভিত্তি",
         "Lump-sum turnkey against the approved drawings and the priced BOQ. "
         "The BOQ is the pricing basis, not a construction tender.\n"
         "অনুমোদিত ড্রয়িং ও দরসম্বলিত BOQ অনুযায়ী প্যাকেজ-সুম টার্নকি।"),
        ("1.4", "Consortium or joint venture\nকনসোর্টিয়াম বা যৌথ উদ্যোগ",
         "Any number of companies may bid together as a consortium or joint "
         "venture. One member is named lead and speaks for the group. All "
         "members are jointly and severally liable for the whole scope.\n"
         "যেকোনো সংখ্যক প্রতিষ্ঠান একসঙ্গে দর দিতে পারবে; একজন নেতৃত্ব দেবেন এবং "
         "সকল সদস্য যৌথভাবে দায়বদ্ধ থাকবেন।"),
        ("S", "2 · RFQ process\n২ · দরপত্র প্রক্রিয়া"),
        ("2.1", "Vendor registration\nসরবরাহকারীর নিবন্ধন",
         "Registration is free and verified by mobile OTP. No trade licence or "
         "certificate is mandatory at entry. A company under five years old may "
         "participate with a written justification approved by the employer.\n"
         "নিবন্ধন বিনামূল্যে, মোবাইল ওটিপিতে যাচাই হয়। প্রবেশে ট্রেড লাইসেন্স "
         "বাধ্যতামূলক নয়। পাঁচ বছরের কম পুরোনো প্রতিষ্ঠান লিখিত কারণসহ অংশ নিতে পারবে।"),
        ("2.2", "B-0 · Pre-bid alignment\nB-0 · প্রাক-দরপত্র সমন্বয়",
         "A pre-bid meeting is held before submission. Clarifications are issued "
         "to every bidder equally and in writing.\n"
         "দর জমার আগে প্রাক-দরপত্র সভা হবে; সব স্পষ্টীকরণ সমভাবে ও লিখিতভাবে দেওয়া হবে।"),
        ("2.3", "B-1 · Signed NDA on day 1\nB-1 · প্রথম দিনেই স্বাক্ষরিত এনডিএ",
         "A signed non-disclosure agreement must be submitted on day 1 of the "
         "RFQ. It unlocks the technical submission zone.\n"
         "দরপত্রের প্রথম দিনেই স্বাক্ষরিত গোপনীয়তা চুক্তি (এনডিএ) জমা দিতে হবে।"),
        ("2.4", "B-2 · Technical proposal\nB-2 · কারিগরি প্রস্তাব",
         "Submitted on the employer's template. One shot per round; immutable "
         "once submitted. A further round opens only by employer control.\n"
         "প্রতিষ্ঠানের ছকে জমা দিতে হবে; প্রতি রাউন্ডে একবারই, জমার পর পরিবর্তন করা যাবে না।"),
        ("2.5", "B-3 · Commercial proposal\nB-3 · বাণিজ্যিক প্রস্তাব",
         "Priced separately from the technical envelope. The price is opened "
         "only after technical evaluation is complete — the two-envelope principle.\n"
         "কারিগরি খামার থেকে আলাদাভাবে দর; কারিগরি মূল্যায়ন শেষ হওয়ার পরেই দর খোলা হবে।"),
        ("2.6", "Evaluation\nমূল্যায়ন",
         "Weighted criteria scored by more than one evaluator. Combined score = "
         "technical × 70% + commercial × 30%. Commercial score = lowest price ÷ "
         "this price × 100.\n"
         "একাধিক মূল্যায়নকারী ওজনভিত্তিক নম্বর দেবেন; মোট = কারিগরি × ৭০% + বাণিজ্যিক × ৩০%।"),
        ("2.7", "Normalization and technical lock\nসমন্বয় ও কারিগরি চূড়ান্তকরণ",
         "Two minuted clarification rounds, then a final lock of the technical "
         "understanding. Scope is not changed.\n"
         "দুই দফা কারিগরি-স্পষ্টীকরণ, তারপর কারিগরি বোঝাপড়া চূড়ান্ত করা হবে; পরিধি বদলাবে না।"),
        ("2.8", "Final commercial and award\nচূড়ান্ত দর ও ঠিকাদার নির্বাচন",
         "A best-and-final offer is taken after the technical lock. Award is by "
         "letter, followed by the agreement, the work order and the bank guarantee.\n"
         "কারিগরি চূড়ান্তকরণের পর সর্বশেষ ও চূড়ান্ত দর নেওয়া হবে; এরপর চুক্তি ও কার্যাদেশ।"),
        ("2.9", "Quotation validity\nদরের বৈধতা",
         "Prices remain valid for 90 days from the commercial due date unless the "
         "RFQ states otherwise.\n"
         "দরপত্রে অন্যথায় না থাকলে বাণিজ্যিক জমার শেষ তারিখ থেকে ৯০ দিন দর বৈধ থাকবে।"),
        ("2.10", "Integrity undertakings\nসততা ও স্বচ্ছতার অঙ্গীকার",
         "Anti-bribery undertaking (ISO 37001), conflict-of-interest declaration "
         "and disclosure of litigation are given at registration. Every stage is "
         "written and in an append-only audit log.\n"
         "নিবন্ধনের সময় ঘুষবিরোধী অঙ্গীকার (ISO 37001), স্বার্থের দ্বন্দ্ব ও মামলার ঘোষণা দিতে হবে।"),
        ("S", "3 · Price and payment\n৩ · মূল্য ও পরিশোধ"),
        ("3.1", "Currency and tax\nমুদ্রা ও কর",
         "All prices in BDT. VAT, tax and statutory charges are extra unless the "
         "quotation states they are included.\n"
         "সব দর টাকায়; দরে অন্তর্ভুক্ত না থাকলে ভ্যাট, কর ও statutory চার্জ আলাদা।"),
        ("3.2", "Payment terms\nপরিশোধের শর্ত",
         "Milestone-based. A 10% advance is released against a bank guarantee. "
         "Balance is paid against measured milestones and accepted work.\n"
         "ধাপভিত্তিক; ব্যাংক গ্যারান্টির বিপরীতে ১০% অগ্রিম, বাকিটা মাপা ধাপ ও গৃহীত কাজের বিপরীতে।"),
        ("3.3", "Retention\nআটকে রাখা টাকা",
         "A retention percentage is held from each bill and released after the "
         "defect liability period ends.\n"
         "প্রতিটি বিল থেকে একটি অংশ আটকে রাখা হবে, ত্রুটি-দায়কাল শেষ হলে ছাড়া হবে।"),
        ("3.4", "Bank guarantee\nব্যাংক গ্যারান্টি",
         "Performance, advance, retention and warranty guarantees are accepted. "
         "The instrument is assignable.\n"
         "কর্মসম্পাদন, অগ্রিম, আটকে রাখা ও ওয়ারেন্টি গ্যারান্টি গ্রহণযোগ্য; হস্তান্তরযোগ্য।"),
        ("S", "4 · Warranty and defects\n৪ · ওয়ারেন্টি ও ত্রুটি"),
        ("4.1", "Defect liability period\nত্রুটি-দায়কাল",
         "12 months from handover for the works, and 24 months for the container "
         "shell and structural elements, unless the RFQ states otherwise.\n"
         "হস্তান্তরের পর কাজের জন্য ১২ মাস; কন্টেইনার শেল ও কাঠামোগত উপাদানের জন্য ২৪ মাস।"),
        ("4.2", "Repair at contractor's cost\nঠিকাদারের খরচে মেরামত",
         "Any defect arising from workmanship or material within the period is "
         "made good at the contractor's own cost within 14 days of written notice.\n"
         "নির্দিষ্ট সময়ের মধ্যে কারিগরি বা উপাদানের ত্রুটি লিখিত নোটিশের ১৪ দিনের মধ্যে বিনামূল্যে সারাতে হবে।"),
        ("4.3", "What the warranty does not cover\nওয়ারেন্টিতে যা থাকবে না",
         "Misuse, unauthorised alteration, neglect of maintenance, and damage from "
         "flood, fire or other force majeure are excluded.\n"
         "অপব্যবহার, অননুমোদিত পরিবর্তন, রক্ষণাবেক্ষণের অবহেলা এবং বন্যা/অগ্নি ইত্যাদি বহির্ভূত।"),
        ("4.4", "Manufacturer warranties\nপ্রস্তুতকারকের ওয়ারেন্টি",
         "Manufacturer warranties on panels, roofing, equipment and finishes are "
         "passed through to the employer in writing at handover.\n"
         "প্যানেল, ছাদ, যন্ত্রপাতি ও ফিনিশের প্রস্তুতকারকের ওয়ারেন্টি হস্তান্তরের সময় লিখিতভাবে দেওয়া হবে।"),
        ("S", "5 · Safety and compliance\n৫ · নিরাপত্তা ও সম্মতি"),
        ("5.1", "Structural safety\nকাঠামোর নিরাপত্তা",
         "Reused steel or container structure is not accepted as primary structure "
         "without an engineer's written verification of grade, thickness, corrosion "
         "and connection capacity.\n"
         "পুনর্ব্যবহৃত ইস্পাত প্রকৌশলীর লিখিত যাচাই ছাড়া প্রাথমিক কাঠামো হিসেবে গ্রহণযোগ্য নয়।"),
        ("5.2", "Approvals and insurance\nঅনুমোদন ও বীমা",
         "The contractor holds the building permit, RAJUK and utility approvals "
         "for the works, and carries workmen compensation and third-party "
         "liability insurance.\n"
         "ঠিকাদার প্রয়োজনীয় অনুমোদন ও বীমা বহন করবেন।"),
        ("S", "6 · Time, law and precedence\n৬ · সময়, আইন ও অগ্রাধিকার"),
        ("6.1", "Completion and delay\nসম্পন্নতা ও বিলম্ব",
         "The completion period is stated in the BOQ. Delay damages run at 0.5% "
         "of contract value per week, capped at 10%.\n"
         "সম্পন্ন করার সময় BOQ-তে উল্লেখ থাকবে; বিলম্বে সপ্তাহে ০.৫%, সর্বোচ্চ ১০% ক্ষতিপূরণ।"),
        ("6.2", "Extension of time\nসময় বাড়ানো",
         "Time is extended only for employer-caused delay or force majeure, "
         "claimed in writing within 7 days of the event.\n"
         "কেবল প্রতিষ্ঠানের কারণে বিলম্ব বা অনিবার্য কারণে সময় বাড়বে, ঘটনার ৭ দিনের মধ্যে লিখিত দাবি।"),
        ("6.3", "Governing law and disputes\nপ্রযোজ্য আইন ও বিরোধ",
         "Governed by the laws of Bangladesh. Disputes go to negotiation, then "
         "mediation, then arbitration under the Arbitration Act 2001.\n"
         "বাংলাদেশের আইনে পরিচালিত; বিরোধ আলোচনা, মধ্যস্থতা ও সালিশের মাধ্যমে নিষ্পত্তি হবে।"),
        ("6.4", "Precedence of documents\nনথির অগ্রাধিকার",
         "Signed agreement, then work order, then RFQ, then this BOQ, then "
         "drawings. Where they conflict, the earlier document prevails.\n"
         "স্বাক্ষরিত চুক্তি, কার্যাদেশ, দরপত্র, BOQ, ড্রয়িং — এই ক্রমে অগ্রাধিকার।"),
        ("6.5", "Exclusions\nবাদ থাকা খরচ",
         "VAT and tax, utility deposits and connections, land cost, approval "
         "fees, air-conditioning and full fire detection are outside this BOQ.\n"
         "ভ্যাট ও কর, ইউটিলিটি আমানত ও সংযোগ, জমির দাম, অনুমোদন ফি, শীতাতপ নিয়ন্ত্রণ — এই BOQ-র বাইরে।"),
    ]

    r = 5
    for row in rows:
        if row[0] == "S":
            sect_row(ws, r, 3, row[1])
            ws.row_dimensions[r].height = 30
        else:
            clause, topic, terms = row
            bn_row(ws, r, (clause, topic, terms), 3,
                   heights=46.5, bold_first=True, vtop=True,
                   sizes={1: 10, 2: 11, 3: 11})
        r += 1

    note_row(ws, r, 3,
             "This sheet is a summary for pricing and negotiation. The signed "
             "agreement prevails; where the two differ, the agreement governs.")
    autofit_rows(ws, {"A": 10, "B": 27, "C": 92}, first_row=5, last_row=r)
    ws.print_area = f"A1:C{r}"
    return ws


def build_submittals(wb):
    ws = new_sheet(
        wb, "Submittals", 6,
        {"A": 8, "B": 12, "C": 46, "D": 40, "E": 11, "F": 22},
        "Contractor Submittals — Required Documents\n"
        "ঠিকাদারকে যা জমা দিতে হবে — প্রয়োজনীয় নথি",
        "Every document the contractor must submit, by stage and by reference\n"
        "ঠিকাদারকে যে নথিগুলো জমা দিতে হবে, ধাপ ও নম্বর অনুযায়ী",
    )
    ws["A1"].font = Font(name=BN, sz=11, color=WHITE)
    ws["A2"].font = Font(name=BN, sz=11, color=PLUM)
    head_row(ws, 4, ("Ref.\nনম্বর", "Stage\nধাপ", "Document\nনথি",
                     "নথি (বাংলা)\nDocument (BN)", "Copies\nকপি",
                     "When due\nকখন জমা"), 6)
    ws.print_title_rows = "$4:$4"

    stages = [
        ("A · Registration and qualification\nক · নিবন্ধন ও যোগ্যতা", "B-0",
         "At registration\nনিবন্ধনের সময়", [
             ("A-01", "Company registration / incorporation certificate",
              "প্রতিষ্ঠানের নিবন্ধন সনদ"),
             ("A-02", "Trade licence (current year)",
              "ট্রেড লাইসেন্স (চলতি বছর)"),
             ("A-03", "TIN and BIN / VAT registration",
              "টিআইএন ও বিআইএন / ভ্যাট নিবন্ধন"),
             ("A-04", "Bank solvency certificate", "ব্যাংক সচ্ছলতা সনদ"),
             ("A-05", "Audited financial statements, last 3 years",
              "নিরীক্ষিত আর্থিক বিবরণী, গত ৩ বছর"),
             ("A-06", "Company profile and brochure",
              "প্রতিষ্ঠানের পরিচিতি ও ব্রোশিওর"),
             ("A-07", "Work-order history — comparable projects",
              "পূর্বের কাজের তালিকা — সমমানের প্রকল্প"),
             ("A-08", "Young-company justification (if under 5 years)",
              "নতুন প্রতিষ্ঠানের কারণ (৫ বছরের কম হলে)"),
         ]),
        ("B · Declarations and undertakings\nখ · ঘোষণা ও অঙ্গীকার", "B-1",
         "Day 1 of RFQ\nদরপত্রের প্রথম দিন", [
             ("B-01", "Signed non-disclosure agreement (NDA)",
              "স্বাক্ষরিত গোপনীয়তা চুক্তি (এনডিএ)"),
             ("B-02", "Anti-bribery undertaking (ISO 37001)",
              "ঘুষবিরোধী অঙ্গীকার (ISO 37001)"),
             ("B-03", "Conflict-of-interest declaration",
              "স্বার্থের দ্বন্দ্বের ঘোষণা"),
             ("B-04", "Litigation disclosure statement",
              "মামলা প্রকাশের বিবরণ"),
             ("B-05", "Consortium / JV agreement and lead-member mandate",
              "কনসোর্টিয়াম / যৌথ উদ্যোগ চুক্তি ও প্রধান সদস্যের ক্ষমতা"),
         ]),
        ("C · Technical submission (B-2)\nগ · কারিগরি জমা (B-2)", "B-2",
         "B-2 due date\nB-2 শেষ তারিখ", [
             ("C-01", "Scope understanding statement",
              "কাজের পরিধি বোঝাপড়ার বিবরণ"),
             ("C-02", "Method statement and construction approach",
              "পদ্ধতি বিবরণ ও নির্মাণ পদ্ধতি"),
             ("C-03", "Programme / construction schedule",
              "কাজের সময়সূচি"),
             ("C-04", "Key personnel CVs and organogram",
              "মূল কর্মীদের সিভি ও সংগঠন কাঠামো"),
             ("C-05", "Structural design calculations, signed",
              "স্বাক্ষরিত কাঠামোর নকশা হিসাব"),
             ("C-06", "Architectural and structural drawings",
              "স্থাপত্য ও কাঠামোর ড্রয়িং"),
             ("C-07", "Inspection and Test Plan (ITP)",
              "পরিদর্শন ও পরীক্ষার পরিকল্পনা (ITP)"),
             ("C-08", "Material specification sheets",
              "মালামালের স্পেসিফিকেশন"),
             ("C-09", "Material samples — physical",
              "মালামালের নমুনা — হাতে পেয়ে"),
             ("C-10", "Quality assurance and quality control plan",
              "গুণমান নিশ্চিতকরণ ও নিয়ন্ত্রণ পরিকল্পনা"),
             ("C-11", "Health, safety and environment plan",
              "স্বাস্থ্য, নিরাপত্তা ও পরিবেশ পরিকল্পনা"),
             ("C-12", "Site organisation and temporary works plan",
              "সাইট সংগঠন ও অস্থায়ী কাজের পরিকল্পনা"),
         ]),
        ("D · Commercial submission (B-3)\nঘ · বাণিজ্যিক জমা (B-3)", "B-3",
         "B-3 due date\nB-3 শেষ তারিখ", [
             ("D-01", "Completed and priced BOQ",
              "পূরণ করা ও দর লেখা BOQ"),
             ("D-02", "Price schedule and breakdown",
              "দরের তালিকা ও বিশ্লেষণ"),
             ("D-03", "Quotation validity letter (90 days)",
              "দরের বৈধতা পত্র (৯০ দিন)"),
             ("D-04", "Payment terms and milestone proposal",
              "পরিশোধের শর্ত ও ধাপের প্রস্তাব"),
             ("D-05", "VAT and tax treatment statement",
              "ভ্যাট ও কর সংক্রান্ত বিবরণ"),
         ]),
        ("E · Post-award, before work starts\nঙ · কাজ শুরুর আগে", "Award",
         "Before mobilisation\nকাজ শুরু করার আগে", [
             ("E-01", "Signed agreement and work order acceptance",
              "স্বাক্ষরিত চুক্তিপত্র ও কাজের আদেশ গ্রহণ"),
             ("E-02", "Performance bank guarantee",
              "কর্মসম্পাদন ব্যাংক গ্যারান্টি"),
             ("E-03", "Advance payment bank guarantee",
              "অগ্রিম ব্যাংক গ্যারান্টি"),
             ("E-04", "Workmen compensation and third-party insurance",
              "কর্মী ক্ষতিপূরণ ও তৃতীয় পক্ষের বীমা"),
             ("E-05", "Building permit and Fire Service approval",
              "বিল্ডিং পারমিট ও ফায়ার সার্ভিস অনুমোদন"),
             ("E-06", "Approved shop drawings for fabrication",
              "তৈরির জন্য অনুমোদিত শপ ড্রয়িং"),
             ("E-07", "Steel mill test certificates",
              "স্টিলের মিল টেস্ট সার্টিফিকেট"),
             ("E-08", "Welder qualification records",
              "ওয়েল্ডারের যোগ্যতার নথি"),
             ("E-09", "Site safety plan and induction records",
              "সাইট নিরাপত্তা পরিকল্পনা ও প্রশিক্ষণ নথি"),
         ]),
        ("F · During construction\nচ · নির্মাণকালে", "Works",
         "Weekly\nসাপ্তাহিক", [
             ("F-01", "Daily site diary and progress report",
              "দৈনিক সাইট ডায়েরি ও অগ্রগতি প্রতিবেদন"),
             ("F-02", "Concrete cube test results",
              "কংক্রিট কিউব পরীক্ষার ফলাফল"),
             ("F-03", "Rebar and steel inspection records",
              "রড ও স্টিল পরিদর্শনের নথি"),
             ("F-04", "Welding inspection and NDT reports",
              "ওয়েল্ডিং পরিদর্শন ও NDT প্রতিবেদন"),
             ("F-05", "Galvanising thickness certificates",
              "গ্যালভানাইজিং পুরুত্বের সনদ"),
             ("F-06", "Material delivery challans and invoices",
              "মালামাল ডেলিভারি চালান ও বিল"),
             ("F-07", "Variation requests and approvals",
              "পরিবর্তনের আবেদন ও অনুমোদন"),
             ("F-08", "Non-conformance and corrective action reports",
              "ত্রুটি ও সংশোধনমূলক ব্যবস্থার প্রতিবেদন"),
         ]),
        ("G · Completion and handover\nছ · সমাপ্তি ও হস্তান্তর", "Handover",
         "At handover\nহস্তান্তরের সময়", [
             ("G-01", "Completion certificate request",
              "সমাপ্তি সনদের আবেদন"),
             ("G-02", "As-built drawings, signed",
              "স্বাক্ষরিত চূড়ান্ত (as-built) ড্রয়িং"),
             ("G-03", "Operation and maintenance manuals",
              "পরিচালনা ও রক্ষণাবেক্ষণ নির্দেশিকা"),
             ("G-04", "Warranty certificates and asset register",
              "ওয়ারেন্টি সনদ ও সম্পদ তালিকা"),
         ]),
    ]

    r = 5
    for title, stage, due, items in stages:
        sect_row(ws, r, 6, title)
        ws.row_dimensions[r].height = 37.5
        r += 1
        for ref, doc, doc_bn in items:
            bn_row(ws, r, (ref, stage, doc, doc_bn, "1 copy", due), 6,
                   heights=30, sizes={1: 9, 2: 9, 3: 9.5, 4: 9.5, 5: 9,
                                      6: 9})
            ws.cell(row=r, column=1).font = Font(name=BN_B, sz=9, color=PLUM)
            ws.cell(row=r, column=2).font = Font(name=EN, sz=9, color=MUTED)
            ws.cell(row=r, column=3).font = Font(name=EN, sz=9.5, color=PLUM)
            for col in (1, 2, 5):
                ws.cell(row=r, column=col).alignment = Alignment(
                    horizontal="center", vertical="center", wrap_text=True)
            r += 1

    note_row(ws, r, 6,
             "All documents are submitted through the procurement portal. "
             "Unreadable or unsigned submissions are returned without evaluation.")
    autofit_rows(ws, {"A": 8, "B": 12, "C": 46, "D": 40, "E": 11, "F": 22},
                 first_row=5, last_row=r)
    ws.print_area = f"A1:F{r}"
    return ws


def build_samples(wb):
    ws = new_sheet(
        wb, "Material Samples", 6,
        {"A": 8, "B": 24, "C": 22, "D": 40, "E": 26, "F": 34},
        "Material Samples — Reference Board\nমালামালের নমুনা — নমুনা পত্রক",
        "One physical sample of each material, submitted with the technical proposal\n"
        "প্রতিটি মালামালের একটি নমুনা, কারিগরি প্রস্তাবের সঙ্গে জমা দিতে হবে",
    )
    ws["A1"].font = Font(name=BN, sz=11, color=WHITE)
    ws["A2"].font = Font(name=BN, sz=11, color=PLUM)
    head_row(ws, 4, ("Ref.\nনম্বর", "Material\nমালামাল",
                     "মালামাল (বাংলা)\nMaterial (BN)",
                     "Specification\nস্পেসিফিকেশন", "Standard\nমান",
                     "Sample required\nযে নমুনা লাগবে"), 6)
    ws.row_dimensions[4].height = 33.95
    ws.print_title_rows = "$4:$4"

    items = [
        ("S-01", "Container shell", "কন্টেইনার শেল",
         "40 ft High Cube, new / one-trip preferred",
         "Corten steel, ISO", "Mill certificate + 300 mm offcut"),
        ("S-02", "Insulation", "অন্তরক",
         "PIR / mineral wool board, 50–75 mm",
         "Fire-rated core", "300 × 300 mm sample + fire certificate"),
        ("S-03", "Roof sheet", "ছাদের টিন",
         "0.47 mm colour-coated profile", "Colour-coated steel",
         "300 × 300 mm sample + colour chip"),
        ("S-04", "Wall cladding", "দেয়ালের প্যানেল",
         "50 mm sandwich panel", "EPS / PIR core, steel skin",
         "300 × 300 mm sample + fire certificate"),
        ("S-05", "Shopfront / glazing", "দোকানের সামনের অংশ",
         "Aluminium frame, safety glazing",
         "Tempered / laminated", "Frame profile + 300 × 300 mm glass"),
        ("S-06", "Floor finish", "মেঝের ফিনিশ",
         "Commercial ceramic or vinyl, 24 × 24 in",
         "Porcelain / heavy duty", "1 full tile + 1 cut sample"),
        ("S-07", "Paint", "রং",
         "Anti-corrosion primer + topcoat",
         "Epoxy / polyurethane", "Colour chip + technical data sheet"),
        ("S-08", "Concrete", "কংক্রিট",
         "C25/30 to footings and topping",
         "RCC, 28-day strength", "Mix design + cube test certificate"),
        ("S-09", "Anchor bolt", "অ্যাঙ্কর বোল্ট",
         "3/4 in dia × 12 in, F1554 Gr.36", "Galvanised",
         "1 physical sample + certificate"),
        ("S-10", "Roof fastener", "ছাদের স্ক্রু",
         "Self-drilling, EPDM washer", "Coated steel",
         "10 pieces + data sheet"),
        ("S-11", "Sealant", "সিল্যান্ট",
         "Weatherproof silicone / polyurethane", "Neutral cure",
         "1 cartridge + data sheet"),
        ("S-12", "Stair tread", "সিঁড়ির ধাপ",
         "Checker plate or anti-slip insert", "Galvanised steel",
         "300 × 300 mm sample"),
    ]
    r = 5
    for ref, mat, mat_bn, spec, std, need in items:
        bn_row(ws, r, (ref, mat, mat_bn, spec, std, need), 6,
               heights=30, sizes={1: 9, 2: 9.5, 3: 9.5, 4: 9, 5: 9, 6: 9})
        ws.cell(row=r, column=1).font = Font(name=BN_B, sz=9, color=PLUM)
        ws.cell(row=r, column=2).font = Font(name=EN, sz=9.5, color=PLUM)
        ws.cell(row=r, column=4).font = Font(name=EN, sz=9, color=PLUM)
        ws.cell(row=r, column=5).font = Font(name=EN, sz=9, color=PLUM)
        ws.cell(row=r, column=6).font = Font(name=EN, sz=9, color=PLUM)
        ws.cell(row=r, column=1).alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True)
        r += 1

    note_row(ws, r, 6,
             "One physical sample of each material is submitted with the "
             "technical proposal and retained by the employer. The retained "
             "sample is the acceptance standard for the delivered work.")
    autofit_rows(ws, {"A": 8, "B": 24, "C": 22, "D": 40, "E": 26, "F": 34},
                 first_row=5, last_row=r)
    ws.print_area = f"A1:F{r}"
    return ws


# Drawing sheets embedded as images — one sheet per drawing, matching the
# reference workbook's layout (a single full-bleed A3 image per tab).
DRAWING_SHEETS = [
    ("STFL-M-01_3D_Axonometric", "STFL-M-01", "3D Axonometric"),
    ("STFL-A-01_GA_Plan_Ground", "STFL-A-01", "GA Plan — Ground"),
    ("STFL-A-02_GA_Plan_Roof", "STFL-A-02", "GA Plan — Roof"),
    ("STFL-A-03_Site_Services_OffGrid", "STFL-A-03", "Site Services (Off-Grid)"),
    ("STFL-E-01_Front_Elevation", "STFL-E-01", "Front Elevation"),
    ("STFL-S-01_Section_AA", "STFL-S-01", "Section A-A"),
    ("STFL-S-02_Section_BB", "STFL-S-02", "Section B-B"),
    ("STFL-D-01_Connection_Detail", "STFL-D-01", "Connection Detail"),
]

DRAWING_DIR = Path(r"C:\Users\ShoebTahseen\Downloads\DEMO_drawings")
DRAW_W, DRAW_H = 1303, 912          # display size, as in the reference


def build_drawing_sheets(wb):
    """One tab per drawing, holding the A3 sheet as a single image."""
    made = []
    for fname, code, short in DRAWING_SHEETS:
        src = DRAWING_DIR / f"{fname}.png"
        if not src.exists():
            print("  !! missing drawing:", src)
            continue
        ws = wb.create_sheet(code)
        ws.sheet_view.showGridLines = False
        ws.column_dimensions["A"].width = 13
        img = XLImage(str(src))
        img.width = DRAW_W
        img.height = DRAW_H
        ws.add_image(img, "A1")
        ws.print_area = "A1:A1"
        ws.page_setup.orientation = "landscape"
        made.append(code)
    print("  drawing sheets:", made)
    return made


def build_drawings(wb):
    ws = new_sheet(
        wb, "Drawing Register", 6,
        {"A": 18, "B": 40, "C": 38, "D": 12, "E": 8, "F": 16},
        "Engineering Drawings — Register\nইঞ্জিনিয়ারিং অঙ্কন — তালিকা",
        "Sheets listed below are issued for pricing · all dimensions in mm\n"
        "নিচের তালিকার অঙ্কন দর নির্ধারণের জন্য · সব মাপ মিলিমিটারে",
        header_row=4,
    )
    ws["A1"].font = Font(name=BN, sz=11, color=WHITE)
    ws["A2"].font = Font(name=BN, sz=11, color=PLUM)
    head_row(ws, 4, ("Drawing No.\nঅঙ্কন নম্বর", "Title\nশিরোনাম",
                     "শিরোনাম (বাংলা)\nTitle (BN)", "Scale\nস্কেল",
                     "Size\nআকার", "Status\nঅবস্থা"), 6)
    ws.row_dimensions[4].height = 41.25
    ws.print_title_rows = "$4:$4"

    items = [
        ("STFL-M-01", "3D Axonometric — Shaded Massing",
         "ত্রিমাত্রিক অ্যাক্সোনোমেট্রিক — ভরের চিত্র", "NTS", "A3",
         "Preliminary"),
        ("STFL-A-01", "GA Plan — Ground Level",
         "সাধারণ বিন্যাস পরিকল্পনা — ভূমিতল", "1:50", "A3",
         "Preliminary"),
        ("STFL-A-02", "GA Plan — Roof",
         "সাধারণ বিন্যাস পরিকল্পনা — ছাদ", "1:50", "A3",
         "Preliminary"),
        ("STFL-A-03", "Site Services Plan — 100% Off-Grid",
         "সাইট সার্ভিস পরিকল্পনা — সম্পূর্ণ অফ-গ্রিড", "1:100", "A3",
         "Preliminary"),
        ("STFL-E-01", "Front Elevation — South (Long Side)",
         "সম্মুখ দিকের চিত্র — দক্ষিণ", "1:50", "A3",
         "Preliminary"),
        ("STFL-S-01", "Section A-A — Transverse",
         "কাটা চিত্র A-A — অনুপ্রস্থ", "1:25", "A3",
         "Preliminary"),
        ("STFL-S-02", "Section B-B — Longitudinal",
         "কাটা চিত্র B-B — অনুদৈর্ঘ্য", "1:50", "A3",
         "Preliminary"),
        ("STFL-D-01", "Connection Detail — Container to Pedestal",
         "সংযোগের বিবরণ — কন্টেইনার থেকে পেডেস্টাল", "1:10", "A3",
         "Preliminary"),
    ]
    r = 5
    for no, title, title_bn, scale, size, status in items:
        bn_row(ws, r, (no, title, title_bn, scale, size, status), 6,
               heights=28.5, sizes={1: 9, 2: 11, 3: 11, 4: 9, 5: 9, 6: 9})
        ws.cell(row=r, column=1).font = Font(name=BN_B, sz=9, color=PLUM)
        for col in (4, 5, 6):
            ws.cell(row=r, column=col).font = Font(name=EN, sz=9, color=PLUM)
            ws.cell(row=r, column=col).alignment = Alignment(
                horizontal="center", vertical="center", wrap_text=True)
        r += 1

    note_row(ws, r, 6,
             "All dimensions are in millimetres unless noted. These sheets are "
             "preliminary and are issued for pricing only. They are not for "
             "construction. Construction must follow approved site-specific "
             "drawings and engineering to BNBC 2020.", height=45.95)
    r += 2

    sect_row(ws, r, 6, "Sign-off — qualified engineers\nস্বাক্ষর — যোগ্য ইঞ্জিনিয়ার")
    ws.row_dimensions[r].height = 39.95
    r += 1
    head_row(ws, r, ("Role\nভূমিকা", "ভূমিকা (বাংলা)\nRole (BN)",
                     "Name & BSc/ MSc, PEng\nনাম ও ডিগ্রি", "Signature\nস্বাক্ষর",
                     "Date\nতারিখ", "Seal\nসিল"), 6)
    ws.row_dimensions[r].height = 33.95
    r += 1
    for role, role_bn in (("Prepared by", "প্রস্তুতকারী"),
                          ("Checked by", "যাচাইকারী"),
                          ("Approved by", "অনুমোদনকারী"),
                          ("Employer's rep.", "প্রতিষ্ঠানের প্রতিনিধি"),
                          ("Contractor's rep.", "ঠিকাদারের প্রতিনিধি")):
        bn_row(ws, r, (role, role_bn, None, None, None, None), 6,
               heights=30, sizes={1: 9.5, 2: 11})
        ws.cell(row=r, column=1).font = Font(name=EN_B, sz=9.5, color=PLUM)
        r += 1

    autofit_rows(ws, {"A": 18, "B": 40, "C": 38, "D": 12, "E": 8, "F": 16},
                 first_row=4, last_row=r - 1)
    ws.print_area = f"A1:F{r - 1}"
    return ws


def build_rate_sources(wb):
    ws = new_sheet(
        wb, "Standards & References", 6,
        {"A": 10, "B": 40.66, "C": 26, "D": 25.78, "E": 31.66, "F": 26.11},
        "Design Standards & Verification References\n"
        "নকশার মান ও যাচাইয়ের সূত্র",
        "The employer issues no prices; the bidder prices against these "
        "standards\nপ্রতিষ্ঠান কোনো দর দেয় না; দরদাতা এই মান অনুযায়ী দর দেবেন",
        header_row=3,
    )
    head_row(ws, 3, ("Ref.", "Standard / Source",
                     "Edition / status", "Applies to",
                     "Use in this RFQ", "Limitation"), 6)
    ws.row_dimensions[3].height = 15
    ws.print_title_rows = "$3:$3"

    sources = [
        ("S01", "BNBC 2020 (Bangladesh National Building Code)",
         "2020 edition, in force", "All building works",
         "Governing code for structure, fire and services",
         "Site-specific engineering still required"),
        ("S02", "RAJUK Building Rules",
         "Current", "Setback, height, parking",
         "Purbachal plot development control",
         "Confirm with RAJUK before design freeze"),
        ("S03", "BS 5950 / AISC 360",
         "Current", "Steel connection design",
         "Container support and base plate design",
         "Engineer to confirm the governing code"),
        ("S04", "ASTM A123",
         "Current", "Hot-dip galvanising",
         "Protection of exposed steel",
         "Coating thickness to be recorded on ITP"),
        ("S05", "ISO 37001",
         "Current", "Anti-bribery management",
         "Bidder integrity undertaking",
         "Declaration only; no audit of the bidder"),
        ("S06", "Fire Service and Civil Defence rules",
         "Current", "Fire safety, means of escape",
         "Extinguishers, exit and emergency lighting",
         "Full detection excluded unless priced"),
        ("S07", "Bangladesh Water Act / local rules",
         "Current", "Borehole and soakaway",
         "Off-grid water and waste separation distances",
         "Confirm with the upazila authority"),
        ("S08", "Manufacturer product data sheets",
         "As submitted", "Insulation, roofing, PV, battery",
         "Bidder to submit with the technical proposal",
         "Employer does not warrant any product"),
    ]
    r = 4
    for sid, pub, checked, ref, use, url in sources:
        bn_row(ws, r, (sid, pub, checked, ref, use, url), 6, heights=28.5,
               sizes={1: 9, 2: 11, 3: 11, 4: 11, 5: 11, 6: 11})
        ws.cell(row=r, column=1).font = Font(name=EN_B, sz=9, color=PLUM)
        ws.cell(row=r, column=1).alignment = Alignment(
            horizontal="center", vertical="center", wrap_text=True)
        r += 1

    autofit_rows(ws,
                 {"A": 10, "B": 40.66, "C": 26, "D": 25.78, "E": 31.66,
                  "F": 26.11}, first_row=4, last_row=r - 1)
    ws.print_area = f"A1:F{r - 1}"
    return ws


# The design basis. Grouped, so the sheet reads as a checklist rather than a
# flat list. (topic, assumption, status, action before construction)
ASSUMPTION_GROUPS = [
    ("A · Geometry and setting out", [
        ("Module", "40 ft High Cube container, ISO type 1AAA",
         "Standard product",
         "Confirm the container type and corner-casting condition on delivery"),
        ("External size", "12192 × 2438 × 2896 mm (L × W × H)",
         "Manufacturer standard",
         "Measure the delivered shell; tolerances vary between makers"),
        ("Internal size", "Approx. 12032 × 2352 × 2698 mm",
         "Manufacturer standard",
         "Confirm against the insulation and lining build-up"),
        ("Gross floor area", "Approx. 29.7 m² (320 sq ft) footprint",
         "Calculated",
         "Recalculate after the wall lining and wet-core layout are fixed"),
        ("Storeys", "1 occupied level", "User-provided",
         "Confirm permitted use and whether a further level is intended"),
        ("Orientation", "Long side facing the access road",
         "Assumption",
         "Confirm on site; orientation drives the PV yield and solar gain"),
        ("Wall thickness", "100 mm assumed for drawing and take-off",
         "Assumption",
         "Confirm the actual shell, insulation and lining build-up"),
    ]),
    ("B · Elevation and substructure", [
        ("Elevation", "1000 mm above finished ground level",
         "User-provided",
         "Confirm FGL, flood level and the required step or ramp"),
        ("Support", "6 × RC pedestals 400 × 400 × 900 mm deep",
         "Preliminary design",
         "Engineer to confirm size, depth and reinforcement from the "
         "geotechnical report"),
        ("Ground beam", "300 × 400 mm continuous RC, both long sides",
         "Preliminary design",
         "Engineer to confirm and design for the pedestal reactions"),
        ("Base plate", "16 mm plate, 4 × M20 anchor bolts, 380 mm embedment",
         "Preliminary design",
         "Engineer to design for uplift, shear and the governing code"),
        ("Stair", "Galvanised steel, 6 risers of 167 mm, 280 mm going",
         "Assumption",
         "Confirm riser/going against the access level and the building rules"),
        ("Geotechnical", "No site investigation has been carried out",
         "Gap — critical",
         "Commission a geotechnical investigation before final foundation design"),
    ]),
    ("C · Structure and loads", [
        ("Primary structure", "Container shell acting as the primary frame",
         "Safety requirement",
         "Engineer to confirm the shell can carry the openings, the roof "
         "loads and the PV array"),
        ("Openings", "Door and window cut-outs require local reinforcement",
         "Safety requirement",
         "Engineer to detail the reinforcement around every opening"),
        ("Wind", "BNBC 2020 basic wind speed 65.7 m/s (approx. 195 km/h)",
         "BNBC 2020",
         "Confirm the exposure category and the uplift anchorage"),
        ("Seismic", "BNBC 2020 seismic zone 2, Z = 0.20",
         "BNBC 2020",
         "Confirm the site class and the anchorage design"),
        ("Roof load", "PV array dead load plus wind uplift to be allowed for",
         "Design requirement",
         "Installer to provide the module weights and the wind-uplift figures"),
        ("Reused structure", "Reused or damaged container not accepted without "
         "written verification",
         "Safety requirement",
         "Check the container's condition, corrosion and prior use"),
    ]),
    ("D · Envelope and thermal", [
        ("Roof", "0.47 mm colour-coated profile sheet, 150 mm overhang",
         "Assumption",
         "Confirm wind uplift, slope, insulation, drainage and fasteners"),
        ("Roof insulation", "75 mm PIR with a condensation-control layer",
         "Assumption",
         "Confirm the thickness against the thermal design"),
        ("Wall insulation", "75 mm PIR between the shell and the lining",
         "Assumption",
         "Check fire rating, thermal performance and joint details"),
        ("Shopfront", "Aluminium frame with safety glazing",
         "Assumption",
         "Confirm glass type and thickness, frame, locks and hardware"),
        ("Fascia", "ACP on a steel sub-frame",
         "Assumption",
         "Confirm the fire rating of the ACP"),
        ("Floor finish", "18 mm ply on insulation, vinyl or ceramic finish",
         "Assumption",
         "Confirm the floor build-up and the finished level"),
    ]),
    ("E · Off-grid servicing (100%)", [
        ("Grid connection", "None — the building is not connected to the grid",
         "Excluded by design",
         "Confirm there is no grid supply available at the plot"),
        ("Solar PV", "11 × 1.0 kWp modules, approx. 11 kWp array on the roof",
         "Preliminary sizing",
         "Installer to confirm the array against the actual daily load"),
        ("Battery", "Battery bank and inverter sized to the daily load",
         "Preliminary sizing",
         "Bidder to state the capacity, chemistry, cycle life and warranty"),
        ("Charge control", "MPPT charge controller and DC protection",
         "Assumption",
         "Confirm the string design and the DC protection scheme"),
        ("Distribution", "Off-grid distribution board, changeover and metering",
         "Assumption",
         "Confirm the circuits, protection and earthing"),
        ("Borehole", "Borehole approx. 60 m deep with casing, pump and headworks",
         "Indicative depth",
         "Commission a water survey; confirm yield and water quality"),
        ("Water treatment", "Treatment to potable standard",
         "Assumption",
         "Bidder to state the treatment train and the tested water quality"),
        ("Water storage", "Storage tank plus booster pump",
         "Assumption",
         "Confirm the tank size against the daily demand"),
        ("Wastewater", "Septic tank / soakaway, 110 mm uPVC",
         "Assumption",
         "Confirm the separation distance from the borehole and the local rules"),
        ("Rainwater", "Two roof outlets; rainwater harvesting not included",
         "Partial",
         "Add rainwater harvesting if required; confirm the tank size"),
    ]),
    ("F · Services, safety and compliance", [
        ("Electrical", "Wiring, DB, breakers, RCD, earthing, lighting and "
         "sockets",
         "Included",
         "Confirm the design against the load schedule"),
        ("Fire protection", "Extinguishers and exit / emergency lighting only",
         "Partial allowance",
         "Check the Fire Service requirements; detection may be required"),
        ("Mechanical", "Air-conditioning, exhaust and ventilation not included",
         "Excluded",
         "Add the equipment and the electrical load after the operator brief"),
        ("Plumbing", "Cold water and sanitary fittings for the wet core",
         "Included",
         "Confirm the sanitary layout and the number of fittings"),
        ("Approvals", "RAJUK building permit and Fire Service approval",
         "Excluded (employer)",
         "Confirm who is to obtain the permits and who pays the fees"),
        ("Insurance", "Workmen compensation and third-party liability",
         "Bidder's responsibility",
         "Confirm the cover before mobilisation"),
    ]),
    ("G · Commercial and process", [
        ("Pricing", "No prices are entered by the employer",
         "Critical",
         "Each bidder completes the Qty, Rate and Remarks columns of the BOQ"),
        ("Quantities", "Indicative only — not an engineered take-off",
         "Critical limitation",
         "Bidder to verify every quantity on site before pricing"),
        ("Currency", "Bangladeshi Taka (BDT)", "Fixed",
         "No other currency accepted without written agreement"),
        ("Taxes", "VAT and tax excluded unless the bidder states otherwise",
         "Excluded",
         "Obtain tax-inclusive quotations and reconcile VAT"),
        ("Contingency", "Allowance stated by the bidder as a percentage",
         "Bidder to state",
         "Do not use contingency to avoid resolving design gaps"),
        ("Quotation validity", "90 days from the commercial due date",
         "Contract term",
         "State any shorter validity in the quotation"),
        ("Defect liability", "12 months from handover for the works",
         "Contract term",
         "Confirm the warranty on the shell, PV and battery separately"),
        ("Drawings", "Issued as preliminary, for pricing only",
         "Critical limitation",
         "Not for construction; issue approved drawings before award"),
    ]),
    ("H · Site and external", [
        ("Land", "Plot 013, Road 107B, Sector 10, Purbachal New Town",
         "Allotment",
         "Confirm the allotment dimensions and the boundary by survey"),
        ("Setback", "Per RAJUK Rule 41(1) — the greater of 4.5 m from the road "
         "centre line or 1.5 m from the plot boundary",
         "Regulatory",
         "Confirm the road width and the required setback"),
        ("Access", "Road access for a container delivery vehicle and a crane",
         "Assumption",
         "Confirm the access width, turning and the lift radius"),
        ("Utilities", "No grid, no piped water, no sewer connection",
         "Excluded by design",
         "Confirm the utility status at the plot"),
        ("Land cost", "Excluded", "Excluded",
         "Not part of this package"),
    ]),
]


def build_assumptions(wb):
    ws = new_sheet(
        wb, "Assumptions", 4,
        {"A": 23, "B": 68, "C": 22, "D": 58},
        "Design Basis, Assumptions, Exclusions & Verification Checklist\n"
        "নকশার ভিত্তি, ধরে নেওয়া বিষয়, বাদ থাকা খরচ ও যাচাইয়ের তালিকা",
        "Site A · Purbachal New Town, Dhaka · BNBC 2020\n"
        "সাইট এ · পূর্বাচল নতুন শহর, ঢাকা · BNBC 2020",
        header_row=3,
    )
    head_row(ws, 3, ("Topic", "Current assumption", "Status",
                     "Action before construction"), 4)
    ws.row_dimensions[3].height = 15
    ws.print_title_rows = "$3:$3"

    r = 4
    for group, rows in ASSUMPTION_GROUPS:
        sect_row(ws, r, 4, group)
        ws.row_dimensions[r].height = 30
        r += 1
        for topic, assume, status, action in rows:
            for i, v in enumerate((topic, assume, status, action), start=1):
                style(ws.cell(row=r, column=i, value=v),
                      font=Font(name=EN, sz=10.5, color=PLUM),
                      align=Alignment(horizontal="left", vertical="center",
                                      wrap_text=True),
                      border=BOTTOM)
            ws.cell(row=r, column=1).font = Font(name=EN_B, sz=10.5,
                                                 color=PLUM)
            # colour the status cell: gaps and critical items stand out
            low = status.lower()
            if "critical" in low or "gap" in low or "excluded" in low:
                ws.cell(row=r, column=3).font = Font(name=EN_B, sz=10,
                                                     color=AMBER)
            ws.row_dimensions[r].height = 28.5
            r += 1

    autofit_rows(ws, {"A": 23, "B": 68, "C": 22, "D": 58},
                 first_row=4, last_row=r - 1)
    ws.print_area = f"A1:D{r - 1}"
    return ws


def build():
    wb = build_summary()
    build_boq(wb)
    build_terms(wb)
    build_submittals(wb)
    build_samples(wb)
    build_drawings(wb)
    build_drawing_sheets(wb)
    build_rate_sources(wb)
    build_assumptions(wb)

    wb.properties.title = "DEMO - গৃহস্থী ওএস RFQ (design, drawings, no prices)"
    wb.properties.creator = "SohaelTasneem Foundation / STFL"

    out = OUT_DIR / "DEMO_RFQ_Summary_Model.xlsx"
    wb.save(out)
    print("written:", out)
    return out


if __name__ == "__main__":
    build()
