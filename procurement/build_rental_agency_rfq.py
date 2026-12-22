"""build_rental_agency_rfq.py — STFL-PRJ-2026-0004.

RFQ for the exclusive rental agency appointment over STFL House, Dhaka
(land with house), carrying a mandatory First Right of Refusal (FROR)
condition and the three commercial structures from the Landlord's
three-option proposal (A MUTAH / B NIKAH / C USHUL).

Output:
  C:\\Users\\ShoebTahseen\\Downloads\\RFQ_Batch_3_Packages\\
      STFL-PRJ-2026-0004_GrihostiOS_Residential_Rental_Agentship_1278_SQFT\\
          STFL-PRJ-2026-0004_GrihostiOS_Residential_Rental_Agentship_1278_SQFT.xlsx
          STFL-PRJ-2026-0004_GrihostiOS_Residential_Rental_Agentship_1278_SQFT.pdf
      STFL-PRJ-2026-0004_GrihostiOS_Residential_Rental_Agentship_1278_SQFT.zip

Design grammar is the same as the three published packages, restyled to
brand system v3.2.0 (effective 2026-12-22). The palette is unchanged from
v3.1 — only the type roles moved:

  title band   plum #3B1E3F, STFL Space Grotesk Bold 15, white
  subtitle     #F0EFEE, STFL Space Grotesk 10, plum
  table header plum, STFL Space Grotesk Bold 11, white, centred
  section band #F0E3D6, STFL Space Grotesk Bold 11, plum
  body rows    no fill, bottom rule #DBD7DA
  summary band amber #B45309, white, centred
  total row    #F0E3D6, bold
  caption      9pt, #806D81

Five type roles, no more (brand v3.2):
  Latin headings      STFL Space Grotesk Bold (serif retired at user request)
  Latin body + digits STFL Space Grotesk / Space Grotesk Bold
  Bangla              STFL Hind Siliguri / Hind Siliguri Bold
  Bangla digits       STFL Baloo Da 2 / Baloo Da 2 Bold
  Code, IDs, refs     STFL JetBrains Mono

Inter, Outfit and Plus Jakarta Sans are retired. Bilingual cells are written
as rich text so the Bangla run carries Hind Siliguri while the Latin run
carries Space Grotesk — a single cell font would fall back to Nirmala UI.

Two image sheets mirror the other three packages:
  logo    gh-lockup-color@1200 on row 3 of the summary, 132x44 px
  drawing full-bleed landscape sheet, A1 anchor, one page
"""
from __future__ import annotations

import math
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

DOWNLOADS = Path(r"C:\Users\ShoebTahseen\Downloads")
BATCH = DOWNLOADS / "RFQ_Batch_3_Packages"

REPO = Path(__file__).resolve().parent.parent
BRAND = REPO / "assets" / "brand"
RFQ_ASSETS = REPO / "assets" / "rfq"
LOGO = BRAND / "gh-lockup-color@1200.png"
PLAN = RFQ_ASSETS / "STFL-PRJ-2026-0004-ground-floor-plan.png"

PKG_ID = "STFL-PRJ-2026-0004"
SLUG = "GrihostiOS_Residential_Rental_Agentship_1278_SQFT"
NAME_EN = "GrihostiOS Residential Rental Agentship 1278 SQFT"
NAME_BN = "গৃহস্থী রেসিডেন্সিয়াল রেন্টাল এজেন্টশিপ ১২৭৮ বর্গফুট"
HEADER_TAG = "Rental Agency RFQ"

PLUM = "FF3B1E3F"          # --plum        canvas bands, header fills
PLUM_DEEP = "FF2A1530"     # --plum-deep   deepest band
BAND = "FFF2F2EC"          # --canvas-sunk body band fill
SECT = "FFF6F0F6"          # --plum-soft   section band fill
AMBER = "FFB45309"         # --amber-deep  amber band fill (white text)
AMBER_SOFT = "FFFEF3C7"    # --amber-soft  amber tint fill
RULE = "FFE4E4DD"          # --rule        hairlines
PLUM_RULE = "FF3B1E3F"
MUTED = "FF5A5A55"         # --ink-muted   captions, notes
INK = "FF0A0A0A"           # --ink         body text
WHITE = "FFFFFFFF"

# --- brand v3.2.0 type roles ---------------------------------------------- #
EN = "STFL Space Grotesk"           # Latin body + digits
EN_B = "STFL Space Grotesk Bold"
EN_H = EN_B                         # headings share the body family
EN_HB = EN_B                        # (Boska/Fraunces serif retired here)
BN = "STFL Hind Siliguri"           # Bangla
BN_B = "STFL Hind Siliguri Bold"
BN_N = "STFL Baloo Da 2"            # Bangla digits only
BN_NB = "STFL Baloo Da 2 Bold"
MONO = "STFL JetBrains Mono"        # IDs, refs, hashes

BOTTOM = Border(bottom=Side(style="thin", color=RULE))
BOTTOM_PLUM = Border(bottom=Side(style="thin", color=PLUM_RULE))

A4 = 9


def hfont(sz, color=WHITE):
    """Heading font. Every English heading in this package goes through here
    so the faces and the optical size stay in step. Space Grotesk needs no
    optical scaling, so the size passes through unchanged."""
    return Font(name=EN_HB, sz=sz, color=color)


# --------------------------------------------------------------------------- #
# shared helpers (same grammar as demo_branded_rfq.py)
# --------------------------------------------------------------------------- #
BN_LO, BN_HI = "\u0980", "\u09ff"


def has_bn(text) -> bool:
    return any(BN_LO <= ch <= BN_HI for ch in str(text))


def bn_color_for(base_color: str) -> str:
    """Return a high-contrast color for the Bangla line.
    
    If the English line is light (e.g. WHITE on dark PLUM), Bangla uses AMBER_SOFT
    (cream/soft-amber #FEF3C7) which strongly contrasts with PLUM while being
    distinct from the white English text.
    If English is AMBER, Bangla uses WHITE.
    On light or white backgrounds (where English is INK #0A0A0A or PLUM #3B1E3F),
    Bangla uses MUTED ink (#5A5A55) or PLUM (#3B1E3F) which contrasts strongly with
    the background while visibly distinguishing the secondary Bangla line.
    """
    c = (base_color or "").upper().replace("#", "")
    if len(c) == 6:
        c = "FF" + c
    if c in ("FFFFFFFF", "FFFEF3C7", "FFFAF5F0"):
        return AMBER_SOFT
    elif c in ("FFB45309",):
        return WHITE
    elif c in ("FF3B1E3F",):
        return MUTED
    else:
        return PLUM


def bi(text, *, latin, bangla, sz, color, mono=None):
    """Build a bilingual rich-text value.

    Each English line is immediately followed below by its Bangla translation,
    rendered 1-2 points smaller in a distinct, high-contrast color.
    English and Bangla are never mixed within the same line.
    """
    if text is None:
        return None
    s = str(text)
    if not has_bn(s):
        return s
    runs = []
    base_sz = float(sz or 11)
    bn_sz = max(8.0, base_sz - 1.5)
    bn_color = bn_color_for(color)

    for i, line in enumerate(s.split("\n")):
        chunk = ("\n" if i else "") + line
        if not line:
            runs.append(TextBlock(InlineFont(rFont=latin, sz=base_sz, color=color),
                                  chunk))
            continue
        is_bangla = has_bn(line)
        face = bangla if is_bangla else latin
        line_sz = bn_sz if is_bangla else base_sz
        line_color = bn_color if is_bangla else color
        if mono and not is_bangla and _looks_like_ref(line):
            face = mono
        runs.append(TextBlock(InlineFont(rFont=face, sz=line_sz, color=line_color),
                              chunk))
    return CellRichText(runs)


def _looks_like_ref(line: str) -> bool:
    """True for short all-caps/digit reference tokens such as FROR-01."""
    t = line.strip()
    return 0 < len(t) <= 14 and all(c.isupper() or c.isdigit() or c in "-_/"
                                    for c in t)


# Latin face -> the Bangla face that pairs with it. Bangla has no serif
# role in v3.2, so both heading weights pair with Hind Siliguri Bold.
BN_PAIR = {
    EN: BN,
    EN_B: BN_B,
    EN_H: BN_B,
    EN_HB: BN_B,
    MONO: BN,
}


def rich(text, font):
    """Return rich text for a bilingual value, else the plain string."""
    if text is None or not has_bn(text):
        return text
    return bi(text, latin=font.name, bangla=BN_PAIR.get(font.name, BN),
              sz=font.sz or 11,
              color=(font.color.rgb if font.color and font.color.rgb
                     else PLUM),
              mono=MONO)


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
        c.value = rich(text, font)
    style(c, font=font, fill=fill, align=align, border=border)
    return c


def block(ws, first_row, last_row, first_col, last_col, *, fill, font,
          text=None, align=None, border=None):
    """Merge a multi-row block (ONE merge) and fill every cell in the range."""
    ws.merge_cells(start_row=first_row, start_column=first_col,
                   end_row=last_row, end_column=last_col)
    c = ws.cell(row=first_row, column=first_col)
    if text is not None:
        c.value = rich(text, font)
    style(c, font=font, fill=fill, align=align, border=border)
    pf = PatternFill("solid", fgColor=fill)
    for rr in range(first_row, last_row + 1):
        for cc in range(first_col, last_col + 1):
            ws.cell(row=rr, column=cc).fill = pf
    if border is not None:
        for cc in range(first_col, last_col + 1):
            ws.cell(row=last_row, column=cc).border = border
    return c


BANGLA_MULT = 1.9


def _eff_len(part):
    return sum(BANGLA_MULT if "\u0980" <= ch <= "\u09ff" else 1.0
               for ch in part)


def _line_count(text, width, sz):
    """Estimate wrapped line count using greedy word wrap.

    Dividing the character count by chars-per-line undercounts, because
    Excel breaks at word boundaries: a 45-char string in a 22-char column
    needs 3 lines, not 2. Wrap word by word instead.
    """
    if text is None:
        return 1
    cpl = max(6.0, width * 9.6 / float(sz))
    total = 0
    for part in str(text).split("\n"):
        words = part.split()
        if not words:
            total += 1
            continue
        lines = 1
        cur = 0.0
        for w in words:
            wl = _eff_len(w)
            if cur == 0.0:
                cur = wl
            elif cur + 1.0 + wl <= cpl:
                cur += 1.0 + wl
            else:
                lines += 1
                cur = wl
            # a single word longer than the column still wraps
            while cur > cpl:
                lines += 1
                cur -= cpl
        total += lines
    return max(1, total)


def autofit_rows(ws, widths, *, first_row=1, last_row=None, min_h=22.0,
                 pad=7.0):
    if last_row is None:
        last_row = ws.max_row
    merged = {}
    multi_row = set()
    for rng in ws.merged_cells.ranges:
        if rng.min_row == rng.max_row:
            span = sum(widths.get(get_column_letter(c), 9)
                       for c in range(rng.min_col, rng.max_col + 1))
            merged[(rng.min_row, rng.min_col)] = span
            for c in range(rng.min_col + 1, rng.max_col + 1):
                merged[(rng.min_row, c)] = None
        else:
            # a multi-row block has its heights set explicitly by the caller;
            # measuring it against a single column would over-inflate it
            for rr in range(rng.min_row, rng.max_row + 1):
                for cc in range(rng.min_col, rng.max_col + 1):
                    multi_row.add((rr, cc))

    for r in range(first_row, last_row + 1):
        need = min_h
        for c in range(1, ws.max_column + 1):
            col = get_column_letter(c)
            if col not in widths:
                continue
            key = (r, c)
            if key in multi_row:
                continue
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
    ws = wb.create_sheet(name)
    ws.sheet_properties.tabColor = PLUM
    ws.sheet_view.showGridLines = False
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    band(ws, 1, 1, ncols, fill=PLUM, text=title,
         font=hfont(title_sz),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    band(ws, 2, 1, ncols, fill=BAND, text=subtitle,
         font=Font(name=EN, sz=10, color=PLUM),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[1].height = 54
    ws.row_dimensions[2].height = 36
    ws.row_dimensions[3].height = 15
    ws.row_dimensions[header_row].height = 37.5
    if freeze:
        ws.freeze_panes = freeze
    return ws


def head_row(ws, row, heads, ncols):
    for i, h in enumerate(heads, start=1):
        f = hfont(11)
        style(ws.cell(row=row, column=i, value=rich(h, f)),
              font=f,
              fill=PLUM,
              align=Alignment(horizontal="center", vertical="center",
                              wrap_text=True),
              border=BOTTOM_PLUM)


def fit_band_height(ws, row, text, span, sz=11, min_h=30.0):
    """Set a merged band row's height from its wrapped text."""
    lines = _line_count(text, span, sz)
    factor = 1.52 if has_bn(text) else 1.32
    ws.row_dimensions[row].height = max(min_h, lines * sz * factor + 7.0)


def sect_row(ws, row, ncols, text, widths=None):
    band(ws, row, 1, ncols, fill=SECT, text=text,
         font=hfont(11, PLUM),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    span = sum(widths.get(get_column_letter(c), 9)
               for c in range(1, ncols + 1)) if widths else 60
    fit_band_height(ws, row, text, span)


def note_row(ws, row, ncols, text, height=45.95):
    band(ws, row, 1, ncols, fill=None, text=text,
         font=Font(name=EN, sz=10, color=MUTED),
         align=Alignment(horizontal="left", vertical="top", wrap_text=True))
    ws.row_dimensions[row].height = height


def body_cell(ws, row, col, value, *, bold=False, sz=11, color=PLUM,
              align="left", fill=None, border=BOTTOM, font_name=None):
    c = ws.cell(row=row, column=col)
    f = Font(name=font_name or (EN_B if bold else EN), sz=sz, color=color)
    c.value = rich(value, f)
    style(c,
          font=f,
          fill=fill,
          align=Alignment(horizontal=align, vertical="center",
                          wrap_text=True),
          border=border)
    return c


# --------------------------------------------------------------------------- #
# image helpers — logo lockup and full-bleed drawing sheets
# --------------------------------------------------------------------------- #
def _flatten(src: Path, out: Path) -> Path:
    """Flatten an RGBA PNG onto white.

    Excel's COM importer rejects some RGBA PNGs, and a transparent logo on a
    white page is visually identical to a flattened one. Cache the result so
    repeated builds do not re-encode.
    """
    from PIL import Image as PILImage

    if out.exists() and out.stat().st_mtime >= src.stat().st_mtime:
        return out
    im = PILImage.open(src).convert("RGBA")
    canvas = PILImage.new("RGB", im.size, (255, 255, 255))
    canvas.paste(im, mask=im.split()[3])
    out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out, "PNG", optimize=True)
    return out


def add_logo(ws, anchor="A3", width=132, height=44):
    """Place the গৃহস্থী ওএস lockup, matching the other three packages."""
    if not LOGO.exists():
        print(f"  ! logo missing: {LOGO}")
        return None
    flat = _flatten(LOGO, Path(r"C:\Temp\rfq_media\logo_rgb.png"))
    img = XLImage(str(flat))
    img.width = width
    img.height = height
    ws.add_image(img, anchor)
    return img


def add_plan_sheet(wb, name, title, subtitle, image_path, *, cols=14,
                   rows=30, col_w=13.0, row_h=23.45):
    """A full-bleed landscape sheet carrying one drawing.

    The sheet holds no cell values — the drawing is anchored at A1 and sized
    to the printable area. `print_area` is set explicitly because a sheet
    whose only content is an image has an empty UsedRange, and Excel would
    otherwise print a blank page.
    """
    ws = wb.create_sheet(name)
    ws.sheet_properties.tabColor = PLUM
    ws.sheet_view.showGridLines = False
    for i in range(1, cols + 1):
        ws.column_dimensions[get_column_letter(i)].width = col_w
    for r in range(1, rows + 1):
        ws.row_dimensions[r].height = row_h

    # A1 carries the sheet title so the drawing is never an orphan page and
    # the PDF text layer names the sheet. The subtitle rides along in the same
    # cell: it is invisible at 1pt white, so it never paints over the drawing,
    # but the area schedule still reaches the PDF text layer.
    ws["A1"] = f"{title}\n{subtitle}" if subtitle else title
    ws["A1"].font = hfont(1)
    ws["A1"].alignment = Alignment(horizontal="left", vertical="top")

    if image_path.exists():
        flat = _flatten(image_path,
                        Path(r"C:\Temp\rfq_media") / f"{image_path.stem}.png")
        img = XLImage(str(flat))
        # Size the image to the print area, not to a fixed pixel width: the
        # sheet is scaled to fit the page, so an image smaller than the print
        # area would be shrunk along with it and leave a wide margin.
        # Excel column width 13 chars ~= 96 px; row height is in points.
        area_w = cols * (col_w * 7 + 5)
        area_h = rows * row_h * 96 / 72
        nat_w, nat_h = img.width, img.height
        scale = min(area_w / nat_w, area_h / nat_h)
        img.width = round(nat_w * scale)
        img.height = round(nat_h * scale)
        ws.add_image(img, "A1")
    else:
        print(f"  ! drawing missing: {image_path}")

    ws.print_area = f"A1:{get_column_letter(cols)}{rows}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    return ws


# --------------------------------------------------------------------------- #
# 1 · RFQ Summary
# --------------------------------------------------------------------------- #
def build_summary(wb):
    ws = wb.active
    ws.title = "RFQ Summary"
    ws.sheet_properties.tabColor = PLUM
    ws.sheet_view.showGridLines = False
    widths = {"A": 28, "B": 38, "C": 28, "D": 38}
    for col, w in widths.items():
        ws.column_dimensions[col].width = w

    band(ws, 1, 1, 4, fill=PLUM,
         text=f"{NAME_EN} — Rental Agency Appointment RFQ (Land with House)\n"
              f"{NAME_BN} — ভাড়া এজেন্সি নিয়োগ দরপত্র (জমিসহ বাড়ি)",
         font=hfont(15),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    band(ws, 2, 1, 4, fill=BAND,
         text=f"{PKG_ID} · STFL House, Dhaka · Land with house · "
              "Exclusive rental agency · First Right of Refusal · Currency: BDT\n"
              "একচেটিয়া ভাড়া এজেন্সি · প্রথম প্রত্যাখ্যানের অধিকার · "
              "মুদ্রা: টাকা",
         font=Font(name=EN, sz=10, color=PLUM),
         align=Alignment(horizontal="left", vertical="center", wrap_text=True),
         border=BOTTOM)
    ws.row_dimensions[1].height = 54
    ws.row_dimensions[2].height = 36
    ws.row_dimensions[3].height = 48
    add_logo(ws, "A3")

    # --- project / property information ---------------------------------- #
    head_row(ws, 4, ("Project information\nপ্রকল্পের তথ্য", "Value\nমান",
                     "Property information\nসম্পত্তির তথ্য", "Value\nমান"), 4)

    pairs = [
        ("Package",
         "Exclusive rental agency appointment — land with house\n"
         "জমিসহ বাড়ির একচেটিয়া ভাড়া এজেন্সি নিয়োগ",
         "Property",
         "STFL House, Dhaka — land with house\n"
         "এসটিএফএল হাউস, ঢাকা — জমিসহ বাড়ি"),
        ("Employer",
         "SohaelTasneem Foundation / STFL (GrihostiOS)\n"
         "সোহেল তাসনীম ফাউন্ডেশন / এসটিএফএল (গৃহস্থী ওএস)",
         "Land area",
         "____ katha / ____ sq ft (Landlord to confirm)"),
        ("Appointment",
         "Exclusive rental agency — marketing, tenant sourcing, tenancy "
         "management, rent collection, reporting",
         "House area",
         "1,278 sq ft usable · ____ sq ft gross (Landlord to confirm)"),
        ("Commercial models",
         "Three structures: A MUTAH · B NIKAH · C USHUL — bidder prices all "
         "three",
         "Rooms",
         "____ total · ____ chargeable · ____ rent-free (Landlord to confirm)"),
        ("Mandatory condition",
         "First Right of Refusal (FROR) — see dedicated schedule; no "
         "deviation permitted",
         "Title / ownership",
         "Landlord to provide title deed, mutation and tax receipt"),
        ("Term",
         "Initial term ____ years, renewable (bidder to state)",
         "Utilities",
         "Meter readings and accounts recorded at handover"),
        ("Currency",
         "Bangladeshi Taka (BDT)",
         "Local authority",
         "To be confirmed (city corporation / pourashava)"),
        ("Governing law",
         "Bangladesh",
         "Handover condition",
         "Joint entry condition record required"),
        ("RFQ status",
         "Preliminary — for comparable quotations",
         "Existing benchmark",
         "BDT 48,500 / month (stated by Landlord — not verified)"),
        ("Response deadline",
         "To be inserted by Employer",
         "Historical highest",
         "BDT 12,000 / month, Apr–Sep (stated — verify ledger)"),
    ]
    r = 5
    for a, b, c_, d in pairs:
        body_cell(ws, r, 1, a, bold=True)
        body_cell(ws, r, 2, b)
        body_cell(ws, r, 3, c_, bold=True)
        body_cell(ws, r, 4, d)
        r += 1

    autofit_rows(ws, widths, first_row=4, last_row=r - 1, min_h=26)

    # --- commercial comparison ------------------------------------------- #
    r += 1
    sect_row(ws, r, 4, widths=widths, text="Commercial comparison — bidder to complete\n"
             "বাণিজ্যিক তুলনা — দরদাতা পূরণ করবেন")
    r += 1
    for i, h in enumerate(("Commercial item", "Offer (BDT)",
                           "Bidder response", "Notes"), start=1):
        style(ws.cell(row=r, column=i, value=h),
              font=Font(name=EN_HB, sz=11, color=WHITE),
              fill=AMBER,
              align=Alignment(horizontal="center", vertical="center",
                              wrap_text=True),
              border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1

    cost = [
        ("Agency commission / fee", "", "Bidder to enter %",
         "State basis (gross rent / net rent)"),
        ("Minimum guaranteed rent (MGR)", "", "Bidder to enter",
         "Per month, Option A / B / C"),
        ("Security deposit / advance", "", "Bidder to enter",
         "State months and treatment"),
        ("Rent-free concession offered", "", "Bidder to enter",
         "Rooms / package"),
        ("Tax / holding cost share", "", "Bidder to enter",
         "Landlord % / Agency %"),
        ("Term and notice period", "", "Bidder to enter",
         "Years / calendar days"),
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

    for i, v in enumerate(("Indicative annual net value to Landlord", "",
                           "Bidder to enter", "")):
        style(ws.cell(row=r, column=i + 1, value=v),
              font=Font(name=EN_HB, sz=11, color=PLUM),
              fill=SECT,
              align=Alignment(horizontal="left", vertical="center",
                              wrap_text=True),
              border=BOTTOM)
    ws.row_dimensions[r].height = 28
    r += 1

    c = ws.cell(row=r, column=1,
                value="No figures are entered by the Employer. Every rate, "
                      "percentage and guarantee is the bidder's to complete.")
    style(c, font=Font(name=EN, sz=9, color=MUTED),
          align=Alignment(horizontal="left", vertical="center"), border=BOTTOM)
    ws.row_dimensions[r].height = 18
    r += 1

    # --- bidder declarations --------------------------------------------- #
    sect_row(ws, r, 4, "Bidder declarations\nদরদাতার ঘোষণা", widths=widths)
    r += 1
    decl = [
        ("Offer validity", "_____ days"),
        ("Initial term offered", "_____ years"),
        ("Notice period", "_____ calendar days"),
        ("Agency commission", "_____ % of gross rent"),
        ("Minimum guaranteed rent", "BDT __________ / month"),
        ("Security deposit / advance", "BDT __________ (____ months)"),
        ("FROR acceptance", "Mandatory — accept without deviation"),
        ("Bidder legal name / contact", "________________________________"),
        ("Quotation reference / date", "________________________________"),
    ]
    for a, b in decl:
        body_cell(ws, r, 1, a, bold=True)
        body_cell(ws, r, 2, b)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=4)
        r += 1

    autofit_rows(ws, widths, first_row=r - len(decl), last_row=r - 1,
                 min_h=24)

    # --- interpretation --------------------------------------------------- #
    r += 1
    band(ws, r, 1, 4, fill=PLUM, text="Important interpretation",
         font=Font(name=EN_HB, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center",
                         wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1
    start = r
    block(ws, r, r + 3, 1, 4, fill=BAND,
          text="This RFQ is preliminary and is issued to obtain comparable "
               "quotations for the exclusive rental agency appointment over "
               "STFL House, Dhaka (land with house). The Landlord's stated "
               "figures are management inputs, not independently verified. "
               "Final appointment requires a signed agency agreement, a "
               "confirmed room schedule and Bangladesh legal review.",
          font=Font(name=EN, sz=11, color=PLUM),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True),
          border=BOTTOM)
    for rr in range(start, start + 4):
        ws.row_dimensions[rr].height = 26.1
    r = start + 4

    # --- FROR band -------------------------------------------------------- #
    r += 1
    band(ws, r, 1, 4, fill=PLUM,
         text="First Right of Refusal — mandatory condition",
         font=Font(name=EN_HB, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center",
                         wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1
    start = r
    block(ws, r, r + 3, 1, 4, fill=BAND,
          text="The Agency is granted a first right of refusal over renewal "
               "of the appointment, any bona fide third-party offer to "
               "purchase the land with house, and any additional rooms or "
               "adjacent parcel brought into the rental pool. The right is "
               "contractual only, personal to the Agency, and creates no "
               "tenancy or interest in land. Full mechanics are in the "
               "'First Right of Refusal' schedule. Acceptance is mandatory; "
               "a bid that deviates from the FROR condition is non-responsive.",
          font=Font(name=EN, sz=11, color=PLUM),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True),
          border=BOTTOM)
    for rr in range(start, start + 4):
        ws.row_dimensions[rr].height = 26.1
    r = start + 4

    # --- basis / exclusions ----------------------------------------------- #
    r += 1
    band(ws, r, 1, 4, fill=PLUM,
         text="Basis of measurement / exclusions",
         font=Font(name=EN_HB, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center",
                         wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1
    start = r
    block(ws, r, r + 4, 1, 4, fill=BAND,
          text="Excluded from the bidder's offer unless expressly stated: "
               "land cost, ownership transfer, structural reconstruction, "
               "statutory land tax and holding tax (except where the bidder "
               "expressly offers to bear it under Option A), utility "
               "connection deposits, and any liability arising from "
               "pre-existing structural defects. All areas, room counts and "
               "utility figures are the bidder's to verify on inspection "
               "before pricing.",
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
    return ws


# --------------------------------------------------------------------------- #
# 2 · Terms & Conditions
# --------------------------------------------------------------------------- #
TC_ROWS = [
    ("S", "1 · Appointment and scope\n১ · নিয়োগ ও পরিধি"),
    ("1.1", "Contract model\nচুক্তির ধরন",
     "Exclusive rental agency appointment over STFL House, Dhaka (land with "
     "house). The Agency acts for the Landlord in marketing, tenant sourcing, "
     "tenancy management, rent collection and reporting.\n"
     "এসটিএফএল হাউস, ঢাকা (জমিসহ বাড়ি)-এর জন্য একচেটিয়া ভাড়া এজেন্সি নিয়োগ। "
     "এজেন্সি মালিকের পক্ষে বিপণন, ভাড়াটিয়া সংগ্রহ, ভাড়া ব্যবস্থাপনা ও "
     "প্রতিবেদন দেবে।"),
    ("1.2", "Property\nসম্পত্তি",
     "The property is the land with house known as STFL House, Dhaka. Land "
     "area, house area, room count and title particulars are in the Property "
     "Schedule and must be confirmed by the Landlord before appointment.\n"
     "সম্পত্তি হলো এসটিএফএল হাউস, ঢাকা নামের জমিসহ বাড়ি। জমির পরিমাণ, বাড়ির "
     "পরিমাণ, কক্ষ সংখ্যা ও মালিকানার বিস্তারিত বিবরণ সম্পত্তি সূচিতে; নিয়োগের আগে "
     "মালিককে নিশ্চিত করতে হবে।"),
    ("1.3", "Scope of services\nসেবার পরিধি",
     "Marketing and listing; tenant sourcing and vetting; tenancy agreement "
     "execution support; rent collection and receipting; deposit handling; "
     "maintenance coordination; periodic inspection; monthly reporting; and "
     "handover on exit.\n"
     "বিপণন ও তালিকা; ভাড়াটিয়া সংগ্রহ ও যাচাই; ভাড়া চুক্তি সম্পাদনে সহায়তা; "
     "ভাড়া আদায় ও রসিদ; জমা ব্যবস্থাপনা; রক্ষণাবেক্ষণ সমন্বয়; পর্যায়ক্রমিক "
     "পরিদর্শন; মাসিক প্রতিবেদন; এবং প্রস্থানে হস্তান্তর।"),
    ("1.4", "Exclusivity\nএকচেটিয়া অধিকার",
     "The appointment is exclusive during the term. The Landlord shall not "
     "appoint a second agency for the same property without first complying "
     "with the First Right of Refusal schedule.\n"
     "মেয়াদকালে নিয়োগ একচেটিয়া। প্রথম প্রত্যাখ্যানের অধিকার সূচি অনুসরণ না করে "
     "মালিক একই সম্পত্তির জন্য দ্বিতীয় এজেন্সি নিয়োগ করতে পারবেন না।"),
    ("1.5", "Commercial models\nবাণিজ্যিক মডেল",
     "Three mutually exclusive structures are offered: A MUTAH, B NIKAH and "
     "C USHUL. The bidder must price all three. The Landlord elects one; the "
     "unselected structures have no contractual effect.\n"
     "তিনটি পারস্পরিক-বহির্ভূত কাঠামো: এ মুতাহ, বি নিকাহ ও সি উসুল। দরদাতাকে "
     "তিনটিরই দর দিতে হবে। মালিক একটি নির্বাচন করবেন; অন্যগুলোর চুক্তিগত "
     "প্রভাব থাকবে না।"),
    ("1.6", "First Right of Refusal\nপ্রথম প্রত্যাখ্যানের অধিকার",
     "The First Right of Refusal condition in the dedicated schedule is "
     "mandatory and forms part of this RFQ. A bid that qualifies, limits or "
     "deviates from it is non-responsive.\n"
     "পৃথক সূচিতে বর্ণিত প্রথম প্রত্যাখ্যানের অধিকার শর্ত বাধ্যতামূলক এবং এই "
     "দরপত্রের অংশ। এর শর্ত পরিবর্তন বা সীমিত করা দর অগ্রহণযোগ্য।"),
    ("1.7", "Term and renewal\nমেয়াদ ও নবায়ন",
     "The initial term is stated by the bidder and confirmed in the agency "
     "agreement. Renewal is subject to the First Right of Refusal schedule.\n"
     "প্রাথমিক মেয়াদ দরদাতা উল্লেখ করবেন এবং এজেন্সি চুক্তিতে নিশ্চিত হবে। "
     "নবায়ন প্রথম প্রত্যাখ্যানের অধিকার সূচি অনুযায়ী হবে।"),
    ("1.8", "Agency authority and limits\nএজেন্সির ক্ষমতা ও সীমা",
     "The Agency may act only within the authority granted in writing. The "
     "Agency shall not sell, mortgage, transfer or encumber the land or "
     "house, and shall not vary the title.\n"
     "এজেন্সি কেবল লিখিতভাবে প্রদত্ত ক্ষমতার মধ্যে কাজ করবে। জমি বা বাড়ি বিক্রি, "
     "বন্ধক, হস্তান্তর বা বোঝা সৃষ্টি করবে না এবং মালিকানা পরিবর্তন করবে না।"),
    ("1.9", "Reporting and records\nপ্রতিবেদন ও নথি",
     "The Agency shall keep accurate records of tenants, rent, deposits, "
     "outgoings and maintenance, and provide a monthly statement to the "
     "Landlord.\n"
     "এজেন্সি ভাড়াটিয়া, ভাড়া, জমা, ব্যয় ও রক্ষণাবেক্ষণের নির্ভুল নথি রাখবে এবং "
     "মালিককে মাসিক বিবরণী দেবে।"),
    ("1.10", "Handover and condition record\nহস্তান্তর ও অবস্থা নথি",
     "The parties shall jointly record the condition of the land and house "
     "at entry and at exit, with photographs and a signed inventory.\n"
     "প্রবেশ ও প্রস্থানের সময় উভয় পক্ষ যৌথভাবে জমি ও বাড়ির অবস্থা, ছবি ও "
     "স্বাক্ষরিত তালিকাসহ নথিভুক্ত করবে।"),

    ("S", "2 · RFQ process\n২ · দরপত্র প্রক্রিয়া"),
    ("2.1", "RFQ issue and clarification\nদরপত্র ও ব্যাখ্যা",
     "All questions shall be submitted in writing. Clarifications and addenda "
     "issued by the Employer form part of the RFQ and shall be shared equally "
     "with all invited bidders.\n"
     "সকল প্রশ্ন লিখিতভাবে জমা দিতে হবে। নিয়োগকর্তার জারি করা ব্যাখ্যা ও "
     "সংযোজন দরপত্রের অংশ এবং সকল আমন্ত্রিত দরদাতার সঙ্গে সমানভাবে ভাগ করা হবে।"),
    ("2.2", "Property inspection\nসম্পত্তি পরিদর্শন",
     "A bidder shall inspect the land and house before final pricing, verify "
     "room count, condition, access, utilities and title particulars, and "
     "record the inspection.\n"
     "দর নির্ধারণের আগে দরদাতা জমি ও বাড়ি পরিদর্শন করবেন, কক্ষ সংখ্যা, অবস্থা, "
     "প্রবেশপথ, ইউটিলিটি ও মালিকানা যাচাই করবেন এবং পরিদর্শন নথিভুক্ত করবেন।"),
    ("2.3", "Bid submission\nদর জমা",
     "Submit one technical proposal and one commercial proposal, with the "
     "Priced Offer Schedule completed for all three commercial models. State "
     "offer validity, term, commission, guarantee and payment milestones.\n"
     "একটি কারিগরি ও একটি বাণিজ্যিক প্রস্তাব জমা দিতে হবে, তিনটি বাণিজ্যিক "
     "মডেলের জন্য মূল্য প্রস্তাব সূচি পূরণ করে। দরের বৈধতা, মেয়াদ, কমিশন, "
     "নিশ্চয়তা ও পেমেন্ট ধাপ উল্লেখ করতে হবে।"),
    ("2.4", "Alternative offers\nবিকল্প প্রস্তাব",
     "Any alternative commercial structure, fee basis or service scope shall "
     "be clearly identified and priced separately. The Employer is not bound "
     "to accept any alternative.\n"
     "যেকোনো বিকল্প বাণিজ্যিক কাঠামো, ফি ভিত্তি বা সেবা পরিধি স্পষ্টভাবে চিহ্নিত "
     "করে আলাদাভাবে দর দিতে হবে। নিয়োগকর্তা কোনো বিকল্প গ্রহণে বাধ্য নন।"),
    ("2.5", "Bid validity\nদরের বৈধতা",
     "The bid shall remain valid for the period stated by the bidder, which "
     "shall not be less than 60 calendar days from the submission deadline.\n"
     "দরদাতার উল্লেখিত মেয়াদ পর্যন্ত দর বৈধ থাকবে, যা জমার শেষ তারিখ থেকে কমপক্ষে "
     "৬০ ক্যালেন্ডার দিন হবে।"),

    ("S", "3 · Evaluation and award\n৩ · মূল্যায়ন ও প্রদান"),
    ("3.1", "Evaluation\nমূল্যায়ন",
     "Evaluation may consider commercial offer, acceptance of the First Right "
     "of Refusal, agency capability and references, tenant sourcing plan, "
     "rent collection controls, maintenance approach and reporting quality, "
     "as set out in the Evaluation Criteria schedule.\n"
     "মূল্যায়নে বাণিজ্যিক প্রস্তাব, প্রথম প্রত্যাখ্যানের অধিকার গ্রহণ, এজেন্সির "
     "সক্ষমতা ও রেফারেন্স, ভাড়াটিয়া সংগ্রহ পরিকল্পনা, ভাড়া আদায় নিয়ন্ত্রণ, "
     "রক্ষণাবেক্ষণ পদ্ধতি ও প্রতিবেদনের মান বিবেচিত হবে।"),
    ("3.2", "Award\nপ্রদান",
     "The Employer reserves the right to omit an item, seek clarification or "
     "reject any or all offers in accordance with applicable procurement "
     "rules.\n"
     "প্রযোজ্য ক্রয় বিধি অনুযায়ী নিয়োগকর্তা যেকোনো আইটেম বাদ দেওয়া, ব্যাখ্যা "
     "চাওয়া বা যেকোনো/সকল প্রস্তাব প্রত্যাখ্যান করার অধিকার সংরক্ষণ করেন।"),
    ("3.3", "Variations\nপরিবর্তন",
     "No variation is payable unless instructed and approved in writing "
     "before execution. The bidder shall provide a schedule of rates for "
     "foreseeable variations.\n"
     "লিখিত নির্দেশ ও অনুমোদন ছাড়া কোনো পরিবর্তন প্রদেয় নয়। দরদাতা সম্ভাব্য "
     "পরিবর্তনের জন্য হার তালিকা দেবেন।"),
    ("3.4", "Performance monitoring\nকর্মদক্ষতা পর্যবেক্ষণ",
     "The Employer may review occupancy, collection rate, arrears, tenant "
     "complaints, maintenance response and reporting timeliness at agreed "
     "intervals.\n"
     "নিয়োগকর্তা সম্মত ব্যবধানে দখল, আদায়ের হার, বকেয়া, ভাড়াটিয়ার অভিযোগ, "
     "রক্ষণাবেক্ষণের সাড়া ও প্রতিবেদনের সময়ানুবর্তিতা পর্যালোচনা করতে পারবেন।"),
    ("3.5", "Termination and handover\nসমাপ্তি ও হস্তান্তর",
     "The required notice must be in writing. On termination the Agency shall "
     "clear outstanding sums, return keys and access devices, deliver vacant "
     "possession and hand over all records.\n"
     "নোটিশ লিখিত হতে হবে। সমাপ্তিতে এজেন্সি বকেয়া পরিশোধ করবে, চাবি ও প্রবেশ "
     "সরঞ্জাম ফেরত দেবে, খালি দখল হস্তান্তর করবে এবং সকল নথি বুঝিয়ে দেবে।"),

    ("S", "4 · Commercial and legal\n৪ · বাণিজ্যিক ও আইনি"),
    ("4.1", "Currency and tax\nমুদ্রা ও কর",
     "Pricing currency is Bangladeshi Taka (BDT). Prices are exclusive of VAT "
     "and taxes unless stated; quote VAT, source tax and any other applicable "
     "tax separately.\n"
     "মূল্যের মুদ্রা বাংলাদেশি টাকা (টাকা)। উল্লেখ না থাকলে মূল্য ভ্যাট ও কর "
     "ছাড়া; ভ্যাট, উৎস কর ও অন্যান্য প্রযোজ্য কর আলাদাভাবে উল্লেখ করতে হবে।"),
    ("4.2", "Payment and evidence\nপরিশোধ ও প্রমাণ",
     "Payments must be made through an agreed traceable channel. The "
     "receiving party shall issue a receipt or written acknowledgement. "
     "Late-payment consequences and any cure period must be completed in the "
     "particulars schedule.\n"
     "পরিশোধ সম্মত অনুসরণযোগ্য মাধ্যমে হতে হবে। গ্রহণকারী পক্ষ রসিদ বা লিখিত "
     "স্বীকৃতি দেবে। বিলম্ব-পরিশোধের ফল ও সংশোধনের সময় বিস্তারিত বিবরণী সূচিতে "
     "পূরণ করতে হবে।"),
    ("4.3", "Deposit and deductions\nজমা ও কর্তন",
     "Any deduction from a refundable deposit must be itemised, supported by "
     "evidence and communicated to the Agency. The parties should jointly "
     "record the condition of the premises at entry and exit.\n"
     "ফেরতযোগ্য জমা থেকে যেকোনো কর্তন আইটেমভিত্তিক, প্রমাণসহ ও এজেন্সিকে "
     "জানিয়ে করতে হবে। প্রবেশ ও প্রস্থানে উভয় পক্ষ যৌথভাবে অবস্থা নথিভুক্ত করবে।"),
    ("4.4", "Utilities and services\nইউটিলিটি ও সেবা",
     "Meter readings, utility accounts, shared services, payment "
     "responsibility and any included allowance must be recorded in the "
     "handover schedule. No utility amount should be treated as fixed unless "
     "expressly agreed.\n"
     "মিটার রিডিং, ইউটিলিটি হিসাব, শেয়ার্ড সেবা, পরিশোধের দায় ও অন্তর্ভুক্ত "
     "ভাতা হস্তান্তর সূচিতে লিপিবদ্ধ করতে হবে। স্পষ্ট সম্মতি ছাড়া কোনো "
     "ইউটিলিটি অঙ্ক স্থির হিসেবে গণ্য হবে না।"),
    ("4.5", "Maintenance and damage\nরক্ষণাবেক্ষণ ও ক্ষতি",
     "The Agency must keep the premises reasonably clean and in good "
     "condition, excluding fair wear and tear. The Landlord remains "
     "responsible for pre-existing structural defects not caused by the "
     "Agency.\n"
     "এজেন্সি প্রাঙ্গণ যুক্তিসঙ্গতভাবে পরিষ্কার ও ভালো অবস্থায় রাখবে, স্বাভাবিক "
     "ক্ষয় বাদে। এজেন্সির কারণে নয় এমন পূর্ব-বিদ্যমান কাঠামোগত ত্রুটির দায় "
     "মালিকের থাকবে।"),
    ("4.6", "Permitted use and occupancy\nঅনুমোদিত ব্যবহার ও দখল",
     "The Agency may use the premises only for the agreed purpose and may not "
     "assign, sublet, license or materially change use without the Landlord's "
     "prior written consent.\n"
     "এজেন্সি কেবল সম্মত উদ্দেশ্যে প্রাঙ্গণ ব্যবহার করবে এবং মালিকের পূর্ব লিখিত "
     "সম্মতি ছাড়া হস্তান্তর, উপ-ভাড়া, লাইসেন্স বা ব্যবহার পরিবর্তন করবে না।"),
    ("4.7", "Default and cure\nখেলাপি ও সংশোধন",
     "A material breach may trigger written notice and a reasonable cure "
     "period, where legally required or contractually agreed, followed by "
     "available contractual and legal remedies.\n"
     "গুরুতর লঙ্ঘনে লিখিত নোটিশ ও যুক্তিসঙ্গত সংশোধনের সময় দেওয়া হতে পারে, "
     "যেখানে আইনত বা চুক্তিগতভাবে প্রয়োজন, এরপর চুক্তিগত ও আইনি প্রতিকার।"),
    ("4.8", "Statutory obligations\nবিধিগত দায়",
     "The parties may allocate economic responsibility between themselves, "
     "but cannot contract out of statutory liability imposed by Bangladesh "
     "law. Tax clauses should be checked against the applicable tax rules and "
     "ownership documents.\n"
     "পক্ষগণ নিজেদের মধ্যে অর্থনৈতিক দায় বণ্টন করতে পারেন, তবে বাংলাদেশ আইনের "
     "বিধিগত দায় থেকে মুক্তি পেতে পারেন না। কর ধারা প্রযোজ্য কর বিধি ও মালিকানা "
     "নথির সঙ্গে যাচাই করতে হবে।"),
    ("4.9", "Disputes and governing law\nবিরোধ ও প্রযোজ্য আইন",
     "The parties shall first attempt good-faith settlement. If unresolved, "
     "disputes shall be referred to the competent courts of Bangladesh. "
     "Applicable law: Bangladesh.\n"
     "পক্ষগণ প্রথমে সদিচ্ছায় নিষ্পত্তির চেষ্টা করবে। না হলে বিরোধ বাংলাদেশের "
     "সক্ষম আদালতে পাঠানো হবে। প্রযোজ্য আইন: বাংলাদেশ।"),
    ("4.10", "Entire agreement\nসম্পূর্ণ চুক্তি",
     "This agreement, the selected option, the completed room schedule, the "
     "handover record, the First Right of Refusal schedule and signed "
     "amendments constitute the parties' agreement.\n"
     "এই চুক্তি, নির্বাচিত বিকল্প, পূরণকৃত কক্ষ সূচি, হস্তান্তর নথি, প্রথম "
     "প্রত্যাখ্যানের অধিকার সূচি ও স্বাক্ষরিত সংশোধনীই পক্ষগণের সম্পূর্ণ চুক্তি।"),
    ("4.11", "Provisional information\nপ্রাথমিক তথ্য",
     "The Landlord's stated figures (BDT 48,500 benchmark, BDT 4,234 per "
     "chargeable room, BDT 6,000 utility burden, BDT 14,000 staff cost, "
     "BDT 14,500 retention, BDT 12,000 historical high) are management inputs "
     "and are not independently verified.\n"
     "মালিকের উল্লেখিত অঙ্ক (৪৮,৫০০ টাকা বেঞ্চমার্ক, প্রতি চার্জযোগ্য কক্ষে "
     "৪,২৩৪ টাকা, ৬,০০০ টাকা ইউটিলিটি, ১৪,০০০ টাকা স্টাফ ব্যয়, ১৪,৫০০ টাকা "
     "ধারণ, ১২,০০০ টাকা ঐতিহাসিক সর্বোচ্চ) ব্যবস্থাপনা ইনপুট; স্বতন্ত্রভাবে "
     "যাচাইকৃত নয়।"),

    ("S", "5 · First Right of Refusal\n৫ · প্রথম প্রত্যাখ্যানের অধিকার"),
    ("5.1", "Grant of the right\nঅধিকার প্রদানের শর্ত",
     "The Landlord grants the Agency a first right of refusal on the terms of "
     "the dedicated First Right of Refusal schedule. The right is contractual "
     "only and creates no tenancy, lease or interest in the land.\n"
     "মালিক পৃথক প্রথম প্রত্যাখ্যানের অধিকার সূচির শর্তে এজেন্সিকে এই অধিকার "
     "দেন। অধিকার কেবল চুক্তিগত; এটি ভাড়া, লিজ বা জমিতে স্বত্ব সৃষ্টি করে না।"),
    ("5.2", "Trigger events\nসূচনা ঘটনা",
     "The right arises on renewal of the appointment, on a bona fide "
     "third-party offer to purchase the land with house, on additional rooms "
     "or an adjacent parcel entering the rental pool, and on any proposal to "
     "appoint a second agency.\n"
     "নিয়োগ নবায়ন, জমিসহ বাড়ি ক্রয়ের প্রকৃত তৃতীয়-পক্ষ প্রস্তাব, ভাড়া পুলে "
     "অতিরিক্ত কক্ষ বা সংলগ্ন প্লট যোগ, এবং দ্বিতীয় এজেন্সি নিয়োগের প্রস্তাবে "
     "এই অধিকার সৃষ্টি হয়।"),
    ("5.3", "FROR notice\nএফআরওআর নোটিশ",
     "The Landlord must give written notice stating the trigger event, the "
     "material terms and attaching any third-party offer.\n"
     "মালিককে লিখিত নোটিশ দিতে হবে, যাতে সূচনা ঘটনা, মূল শর্ত ও তৃতীয়-পক্ষের "
     "প্রস্তাব সংযুক্ত থাকবে।"),
    ("5.4", "Exercise window\nঅধিকার প্রয়োগের সময়",
     "The Agency has 15 calendar days from receipt to accept in writing. Time "
     "is of the essence. The window may be extended only by written "
     "agreement.\n"
     "প্রাপ্তির পর ১৫ ক্যালেন্ডার দিনের মধ্যে এজেন্সিকে লিখিতভাবে গ্রহণ করতে "
     "হবে। সময় অত্যাবশ্যক। কেবল লিখিত সম্মতিতে সময় বাড়ানো যাবে।"),
    ("5.5", "Lapse and revival\nবিলুপ্তি ও পুনরুজ্জীবন",
     "If the Agency declines or does not respond in time, the right lapses "
     "for that trigger only. The Landlord may proceed with the third party "
     "only on terms no more favourable than those offered to the Agency. If "
     "better terms are later offered, the right revives.\n"
     "এজেন্সি অস্বীকার করলে বা সময়মতো সাড়া না দিলে কেবল সেই ঘটনার জন্য অধিকার "
     "বিলুপ্ত হবে। মালিক তৃতীয় পক্ষের সঙ্গে কেবল এজেন্সিকে দেওয়া শর্তের চেয়ে "
     "অনুকূল নয় এমন শর্তে এগোতে পারবেন। পরে অনুকূল শর্ত দিলে অধিকার পুনরুজ্জীবিত "
     "হবে।"),
    ("5.6", "No interest in land\nজমিতে স্বত্ব নেই",
     "The right is personal to the Agency. It is not a lease, tenancy, "
     "easement, charge or caveat and must not be registered as an interest in "
     "land.\n"
     "অধিকার এজেন্সির ব্যক্তিগত। এটি ভাড়া, লিজ, ইজমেন্ট, চার্জ বা কেভিয়াট নয় "
     "এবং জমিতে স্বত্ব হিসেবে নিবন্ধন করা যাবে না।"),
    ("5.7", "Non-assignability\nহস্তান্তরযোগ্য নয়",
     "The Agency may not assign, transfer, sub-contract or otherwise deal "
     "with the right without the Landlord's prior written consent.\n"
     "মালিকের পূর্ব লিখিত সম্মতি ছাড়া এজেন্সি এই অধিকার হস্তান্তর, স্থানান্তর, "
     "উপ-চুক্তি বা অন্য কোনোভাবে ব্যবহার করতে পারবে না।"),
    ("5.8", "Remedies\nপ্রতিকার",
     "Breach of the First Right of Refusal schedule entitles the aggrieved "
     "party to injunctive relief and damages. The Agency's sole monetary "
     "remedy is the difference between the terms offered to the third party "
     "and the terms offered to the Agency.\n"
     "প্রথম প্রত্যাখ্যানের অধিকার সূচি লঙ্ঘনে ক্ষতিগ্রস্ত পক্ষ নিষেধাজ্ঞা ও "
     "ক্ষতিপূরণ পাবে। এজেন্সির একমাত্র আর্থিক প্রতিকার হলো তৃতীয় পক্ষকে দেওয়া "
     "শর্ত ও এজেন্সিকে দেওয়া শর্তের পার্থক্য।"),
]


def build_terms(wb):
    ws = new_sheet(
        wb, "Terms & Conditions", 3,
        {"A": 12, "B": 30, "C": 105},
        "Terms & Conditions — Rental Agency Appointment (Land with House)\n"
        "শর্তাবলি — ভাড়া এজেন্সি নিয়োগ (জমিসহ বাড়ি)",
        "STFL House, Dhaka · Exclusive rental agency · First Right of Refusal "
        "mandatory\n"
        "এসটিএফএল হাউস, ঢাকা · একচেটিয়া ভাড়া এজেন্সি · প্রথম প্রত্যাখ্যানের "
        "অধিকার বাধ্যতামূলক",
        header_row=4,
    )
    head_row(ws, 4, ("Clause\nধারা", "Topic\nবিষয়", "Terms\nশর্ত"), 3)
    ws.print_title_rows = "$4:$4"

    r = 5
    for row in TC_ROWS:
        if row[0] == "S":
            sect_row(ws, r, 3, row[1], widths={"A": 12, "B": 30, "C": 105})
            ws.row_dimensions[r].height = 30
            r += 1
            continue
        clause, topic, terms = row
        body_cell(ws, r, 1, clause, bold=True, align="center")
        body_cell(ws, r, 2, topic, bold=True)
        body_cell(ws, r, 3, terms)
        r += 1

    autofit_rows(ws, {"A": 12, "B": 30, "C": 105}, first_row=5, last_row=r - 1, min_h=26)
    ws.print_area = f"A1:C{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 3 · First Right of Refusal
# --------------------------------------------------------------------------- #
FROR_ROWS = [
    ("FROR-01", "Grant",
     "The Landlord grants the Agency a first right of refusal over the matters "
     "listed in FROR-02, on the terms of this schedule. The right is "
     "contractual only and does not create a tenancy, lease or any interest "
     "in the land."),
    ("FROR-02", "Trigger events",
     "The right arises on: (a) expiry or renewal of this agency appointment; "
     "(b) a bona fide third-party offer to purchase the land with house; "
     "(c) the Landlord bringing additional rooms, floors or an adjacent parcel "
     "into the rental pool; (d) the Landlord proposing to appoint a second "
     "agency for the same property."),
    ("FROR-03", "FROR notice",
     "The Landlord must give the Agency written notice stating the trigger "
     "event, the material terms (price or rent, term, payment, conditions) and "
     "attaching any third-party offer. Notice may be by hand, courier or email "
     "to the address in the agency agreement."),
    ("FROR-04", "Exercise window",
     "The Agency has 15 calendar days from receipt of the FROR Notice to "
     "accept in writing ('Exercise Notice'). Time is of the essence. The "
     "window may be extended only by written agreement of both parties."),
    ("FROR-05", "Acceptance",
     "A valid Exercise Notice binds the parties on the terms stated in the "
     "FROR Notice, subject to contract and any required statutory "
     "formalities."),
    ("FROR-06", "Decline or lapse",
     "If the Agency declines, or does not respond within the window, the "
     "right lapses for that trigger only. The Landlord may then proceed with "
     "the third party, but only on terms no more favourable to the third party "
     "than those offered to the Agency."),
    ("FROR-07", "Revival",
     "If the Landlord later offers the third party terms more favourable than "
     "those offered to the Agency, the right revives and a fresh FROR Notice "
     "must be given."),
    ("FROR-08", "No interest in land",
     "The right is personal to the Agency. It is not a lease, tenancy, "
     "easement, charge or caveat, and must not be registered as an interest "
     "in land. It does not restrict the Landlord's title."),
    ("FROR-09", "Non-assignability",
     "The Agency may not assign, transfer, sub-contract or otherwise deal "
     "with the right without the Landlord's prior written consent."),
    ("FROR-10", "Statutory and tax",
     "Nothing in this schedule overrides any statutory right, pre-emption "
     "right, tax liability or registration requirement under Bangladesh law. "
     "The parties must obtain Bangladesh legal review before signing."),
    ("FROR-11", "Remedies",
     "Breach of this schedule entitles the aggrieved party to injunctive "
     "relief and damages. The Agency's sole monetary remedy for breach is the "
     "difference between the terms offered to the third party and the terms "
     "offered to the Agency."),
    ("FROR-12", "Survival",
     "This schedule survives expiry or termination of the agency appointment "
     "for so long as the Landlord retains title to the property."),
]

FROR_TIMELINE = [
    ("T-01", "Day 0",
     "Trigger event occurs (renewal, third-party offer, additional rooms, or "
     "proposed second agency)."),
    ("T-02", "Day 0–3",
     "Landlord issues the FROR Notice with the material terms and any "
     "third-party offer attached."),
    ("T-03", "Day 3",
     "Agency receives the notice; the 15-day exercise window starts."),
    ("T-04", "Day 18",
     "Window closes. Exercise Notice is due in writing."),
    ("T-05", "Day 18",
     "If accepted: binding on the stated terms. If declined or lapsed: "
     "Landlord may proceed on no-better terms."),
    ("T-06", "Later",
     "If better terms are offered to the third party, the right revives and a "
     "fresh FROR Notice must be given."),
]


def build_fror(wb):
    ws = new_sheet(
        wb, "First Right of Refusal", 4,
        {"A": 12, "B": 26, "C": 84, "D": 30},
        "First Right of Refusal (FROR) — Mandatory Condition\n"
        "প্রথম প্রত্যাখ্যানের অধিকার — বাধ্যতামূলক শর্ত",
        "STFL House, Dhaka · land with house · rental agency appointment\n"
        "এসটিএফএল হাউস, ঢাকা · জমিসহ বাড়ি · ভাড়া এজেন্সি নিয়োগ",
        header_row=4,
    )
    head_row(ws, 4, ("Ref.\nনম্বর", "Element\nউপাদান",
                     "Requirement\nশর্ত", "Bidder response\nদরদাতার উত্তর"), 4)
    ws.print_title_rows = "$4:$4"

    r = 5
    for ref, element, req in FROR_ROWS:
        body_cell(ws, r, 1, ref, bold=True, align="center")
        body_cell(ws, r, 2, element, bold=True)
        body_cell(ws, r, 3, req)
        body_cell(ws, r, 4, "Accept / no deviation")
        r += 1

    autofit_rows(ws, {"A": 12, "B": 26, "C": 84, "D": 30},
                 first_row=5, last_row=r - 1, min_h=22)

    # --- worked timeline -------------------------------------------------- #
    r += 1
    sect_row(ws, r, 4, widths={"A": 12, "B": 26, "C": 84, "D": 30}, text="Worked timeline — how the right operates\n"
             "কার্যপ্রণালী — অধিকার কীভাবে কাজ করে")
    r += 1
    for i, h in enumerate(("Step", "When", "What happens", "Responsible"),
                          start=1):
        style(ws.cell(row=r, column=i, value=h),
              font=Font(name=EN_HB, sz=11, color=WHITE),
              fill=PLUM,
              align=Alignment(horizontal="center", vertical="center",
                              wrap_text=True),
              border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1
    for step, when, what in FROR_TIMELINE:
        body_cell(ws, r, 1, step, bold=True, align="center")
        body_cell(ws, r, 2, when)
        body_cell(ws, r, 3, what)
        body_cell(ws, r, 4, "Landlord / Agency")
        r += 1

    autofit_rows(ws, {"A": 12, "B": 26, "C": 84, "D": 30},
                 first_row=r - len(FROR_TIMELINE), last_row=r - 1, min_h=20)

    # --- bidder acknowledgement ------------------------------------------- #
    r += 1
    band(ws, r, 1, 4, fill=PLUM,
         text="Bidder acknowledgement — First Right of Refusal",
         font=Font(name=EN_HB, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center",
                         wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1
    start = r
    block(ws, r, r + 1, 1, 4, fill=BAND,
          text="I/We confirm that we have read and accept the First Right of "
               "Refusal condition in full, without qualification, limitation "
               "or deviation. I/We understand that the right is contractual "
               "only, personal to the Agency, and creates no tenancy or "
               "interest in the land.",
          font=Font(name=EN, sz=11, color=PLUM),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True),
          border=BOTTOM)
    for rr in range(start, start + 2):
        ws.row_dimensions[rr].height = 26.1
    r = start + 2

    r += 1
    for label in ("Bidder legal name", "Authorised signatory",
                  "Signature", "Date"):
        body_cell(ws, r, 1, label, bold=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
        body_cell(ws, r, 3, "____________________________________________")
        ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=4)
        ws.row_dimensions[r].height = 22
        r += 1

    ws.print_area = f"A1:D{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 4 · Commercial Models
# --------------------------------------------------------------------------- #
MODELS = [
    {
        "key": "A",
        "name": "MUTAH",
        "tag": "High advance · Lowest rent · Maximum flexibility",
        "rows": [
            ("Security deposit",
             "BDT __________ (equivalent to ____ months' agreed rent)."),
            ("Net rent payable to Landlord",
             "BDT 4,234 per chargeable room per month, subject to confirmation "
             "of the final room schedule."),
            ("Rent-free concession",
             "One complete room package free, plus two additional rooms free "
             "of rent. Exact rooms and package scope to be listed in the "
             "Property Schedule."),
            ("Tax burden",
             "Agency bears the agreed property land-tax / holding-tax payment "
             "burden during the term and must provide official receipts. This "
             "allocation does not change any statutory liability imposed on "
             "the owner by law."),
            ("Monthly payment date", "__________________ (to be agreed)."),
            ("Termination",
             "60 calendar days' prior written notice by either party."),
            ("Deposit refund",
             "100% of the original deposit within 7 calendar days after "
             "successful expiry / termination and handover, subject only to "
             "documented, agreed deductions for unpaid liabilities or damage "
             "beyond fair wear and tear."),
        ],
        "snapshot": [
            ("Existing monthly benchmark", "BDT 48,500"),
            ("Net landlord rate", "BDT 4,234 / chargeable room"),
            ("Free-room concession", "1 package + 2 rooms"),
            ("Estimated added utility burden", "≈ BDT 6,000 / month"),
            ("Staff / rent / salary cost noted", "BDT 14,000 / month"),
            ("Target landlord retention (stated)", "≈ BDT 14,500 / month"),
            ("Apr–Sep historical highest receipt (stated)",
             "BDT 12,000 / month"),
        ],
    },
    {
        "key": "B",
        "name": "NIKAH",
        "tag": "Six-month advance · Moderate rent · Shared burden",
        "rows": [
            ("Advance / security amount",
             "Six months' rent, BDT __________ (calculated from the agreed "
             "Option B monthly rent)."),
            ("Monthly rent",
             "BDT __________ (to be agreed; intended to sit between Option A "
             "and Option C)."),
            ("Monthly payment deadline", "By the ____ day of each month."),
            ("Property-related tax and holding expenses",
             "Shared — Landlord ____% / Agency ____%. Agency-specific "
             "operating taxes and charges remain the Agency's responsibility."),
            ("Advance treatment",
             "Specify whether the six-month amount is refundable security, "
             "prepaid rent, or a combination: __________________. No ambiguity "
             "is permitted."),
            ("Termination",
             "30 calendar days' prior written notice by either party."),
            ("Refund / adjustment",
             "Within ____ calendar days after handover and final account "
             "reconciliation, subject to documented deductions and the agreed "
             "advance treatment."),
        ],
        "snapshot": [
            ("Advance", "6 months' rent"),
            ("Monthly rent", "BDT __________"),
            ("Tax / holding cost", "Shared: ____% / ____%"),
            ("Payment deadline", "By day ____"),
            ("Deposit / advance return", "As expressly agreed"),
            ("Notice period", "30 calendar days"),
        ],
    },
    {
        "key": "C",
        "name": "USHUL",
        "tag": "Monthly payment · Standard rent · Standard terms",
        "rows": [
            ("Security deposit",
             "BDT __________ (or state 'Nil' if no deposit is required)."),
            ("Monthly rent", "BDT __________ (standard agreed rate)."),
            ("Payment window",
             "Rent must be paid in full between the 1st and 5th calendar day "
             "of each month."),
            ("Ownership taxes",
             "Landlord remains responsible for ownership-related land tax and "
             "statutory property liabilities, except Agency-specific taxes, "
             "utility consumption, operating charges and liabilities caused by "
             "the Agency."),
            ("Deposit refund",
             "Within 15 calendar days after satisfactory handover and final "
             "settlement."),
            ("Termination",
             "30 calendar days' prior written notice by either party."),
        ],
        "snapshot": [
            ("Security deposit", "BDT __________"),
            ("Monthly rent", "BDT __________"),
            ("Payment window", "1st–5th of each month"),
            ("Ownership taxes", "Landlord"),
            ("Agency operating charges", "Agency"),
            ("Notice period", "30 calendar days"),
        ],
    },
]


def build_models(wb):
    ws = new_sheet(
        wb, "Commercial Models", 4,
        {"A": 34, "B": 72, "C": 28, "D": 34},
        "Commercial Models — Three Alternative Rental Structures\n"
        "বাণিজ্যিক মডেল — তিনটি বিকল্প ভাড়া কাঠামো",
        "STFL House, Dhaka · A MUTAH · B NIKAH · C USHUL · bidder prices all "
        "three\n"
        "এসটিএফএল হাউস, ঢাকা · এ মুতাহ · বি নিকাহ · সি উসুল · দরদাতা তিনটিরই "
        "দর দেবেন",
        header_row=4,
    )
    head_row(ws, 4, ("Item\nবিষয়", "Landlord's stated term\nমালিকের শর্ত",
                     "Bidder offer\nদরদাতার প্রস্তাব",
                     "Bidder notes\nদরদাতার মন্তব্য"), 4)
    ws.print_title_rows = "$4:$4"

    r = 5
    for m in MODELS:
        sect_row(ws, r, 4, widths={"A": 34, "B": 72, "C": 28, "D": 34}, text=f"OPTION {m['key']} — {m['name']}\n{m['tag']}")
        ws.row_dimensions[r].height = 30
        r += 1
        for label, value in m["rows"]:
            body_cell(ws, r, 1, label, bold=True)
            body_cell(ws, r, 2, value)
            body_cell(ws, r, 3, "")
            body_cell(ws, r, 4, "")
            r += 1
        # financial snapshot sub-band
        band(ws, r, 1, 4, fill=BAND,
             text="FINANCIAL SNAPSHOT — stated by Landlord, not independently "
                  "verified",
             font=Font(name=EN_HB, sz=10, color=PLUM),
             align=Alignment(horizontal="left", vertical="center",
                             wrap_text=True),
             border=BOTTOM)
        ws.row_dimensions[r].height = 18
        r += 1
        for label, value in m["snapshot"]:
            body_cell(ws, r, 1, label, sz=10)
            body_cell(ws, r, 2, value, sz=10)
            body_cell(ws, r, 3, "", sz=10)
            body_cell(ws, r, 4, "", sz=10)
            r += 1
        r += 1

    # --- reconciliation flag ---------------------------------------------- #
    band(ws, r, 1, 4, fill=AMBER,
         text="Reconciliation flag — read before pricing",
         font=Font(name=EN_HB, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center",
                         wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1
    start = r
    block(ws, r, r + 1, 1, 4, fill=BAND,
          text="BDT 4,234 per chargeable room cannot be converted into a total "
               "monthly rent without the confirmed number of chargeable rooms. "
               "The stated BDT 14,500 retention also cannot be validated until "
               "the treatment of the BDT 6,000 utility burden and BDT 14,000 "
               "expense is clarified. Do not present BDT 14,500 as guaranteed "
               "or audited net income.",
          font=Font(name=EN, sz=11, color=PLUM),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True),
          border=BOTTOM)
    for rr in range(start, start + 2):
        ws.row_dimensions[rr].height = 26.1
    r = start + 2

    # --- bidder election --------------------------------------------------- #
    r += 1
    band(ws, r, 1, 4, fill=PLUM,
         text="Bidder election — tick exactly one option",
         font=Font(name=EN_HB, sz=11, color=WHITE),
         align=Alignment(horizontal="center", vertical="center",
                         wrap_text=True),
         border=BOTTOM_PLUM)
    ws.row_dimensions[r].height = 15
    r += 1
    for label in ("☐  OPTION A — MUTAH", "☐  OPTION B — NIKAH",
                  "☐  OPTION C — USHUL"):
        body_cell(ws, r, 1, label, bold=True)
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=4)
        r += 1

    autofit_rows(ws, {"A": 34, "B": 72, "C": 28, "D": 34},
                 first_row=5, last_row=r - 1, min_h=24)
    ws.print_area = f"A1:D{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 5 · Priced Offer Schedule
# --------------------------------------------------------------------------- #
OFFER_ITEMS = [
    ("A01", "Appointment", "Per property",
     "Mobilisation, property audit, condition survey and inventory", "lot"),
    ("A02", "Appointment", "Per property",
     "Marketing, listing, photography and tenant sourcing", "lot"),
    ("A03", "Appointment", "Per tenancy",
     "Tenant vetting, reference and affordability checks", "tenancy"),
    ("A04", "Appointment", "Per tenancy",
     "Tenancy agreement drafting and execution support", "tenancy"),
    ("B01", "Rent and guarantee", "Per room / month",
     "Option A — MUTAH net rent per chargeable room per month", "room"),
    ("B02", "Rent and guarantee", "Per month",
     "Option B — NIKAH monthly rent", "month"),
    ("B03", "Rent and guarantee", "Per month",
     "Option C — USHUL monthly rent", "month"),
    ("B04", "Rent and guarantee", "Per month",
     "Minimum guaranteed rent (MGR) offered to the Landlord", "month"),
    ("B05", "Rent and guarantee", "Per room",
     "Rent-free concession offered (rooms / package)", "room"),
    ("C01", "Deposits and advances", "Per property",
     "Security deposit / advance — Option A", "lot"),
    ("C02", "Deposits and advances", "Per property",
     "Security deposit / advance — Option B", "lot"),
    ("C03", "Deposits and advances", "Per property",
     "Security deposit / advance — Option C", "lot"),
    ("D01", "Agency fees", "Per month",
     "Agency commission — % of gross rent (enter % in Rate)", "%"),
    ("D02", "Agency fees", "Per tenancy",
     "Letting fee per new tenancy", "tenancy"),
    ("D03", "Agency fees", "Per renewal",
     "Renewal fee", "renewal"),
    ("D04", "Agency fees", "Per month",
     "Management fee — % of collected rent (enter % in Rate)", "%"),
    ("E01", "Outgoings", "Per year",
     "Land tax / holding tax burden offered by the Agency", "year"),
    ("E02", "Outgoings", "Per month",
     "Utility burden offered by the Agency", "month"),
    ("E03", "Outgoings", "Per month",
     "Staff / caretaker cost offered by the Agency", "month"),
    ("E04", "Outgoings", "Per year",
     "Maintenance reserve offered by the Agency", "year"),
    ("F01", "Term and service", "Per appointment",
     "Initial term offered (years)", "years"),
    ("F02", "Term and service", "Per appointment",
     "Notice period offered (calendar days)", "days"),
    ("F03", "Term and service", "Per month",
     "Reporting frequency (state monthly / quarterly)", "report"),
    ("F04", "Term and service", "Per appointment",
     "Handover and exit support", "lot"),
]

OFFER_FIRST_ROW = 5
OFFER_LAST_ROW = OFFER_FIRST_ROW + len(OFFER_ITEMS) - 1
OFFER_SUBTOTAL_ROW = OFFER_LAST_ROW + 1
OFFER_TOTAL_ROW = OFFER_SUBTOTAL_ROW + 1


def build_offer(wb):
    ws = new_sheet(
        wb, "Priced Offer Schedule", 9,
        {"A": 9, "B": 21, "C": 19, "D": 58, "E": 12, "F": 13, "G": 16,
         "H": 17, "I": 34},
        "Priced Offer Schedule — Rental Agency Appointment · STFL House\n"
        "মূল্য প্রস্তাব সূচি — ভাড়া এজেন্সি নিয়োগ · এসটিএফএল হাউস",
        "Land with house · three commercial models · Currency: BDT · bidder "
        "completes Qty and Rate\n"
        "জমিসহ বাড়ি · তিনটি বাণিজ্যিক মডেল · মুদ্রা: টাকা · দরদাতা পরিমাণ ও হার "
        "পূরণ করবেন",
        header_row=4,
    )
    head_row(ws, 4, ("Item\nআইটেম", "Section\nঅংশ", "Pricing basis\nদর ভিত্তি",
                     "Description / minimum requirement\nবিবরণ / ন্যূনতম শর্ত",
                     "Unit\nএকক", "Qty\nপরিমাণ", "Rate (BDT)\nহার",
                     "Amount (BDT)\nটাকা",
                     "Bidder notes / exclusions\nদরদাতার মন্তব্য / বাদ"), 9)
    ws.print_title_rows = "$4:$4"

    r = OFFER_FIRST_ROW
    for code, section, basis, desc, unit in OFFER_ITEMS:
        body_cell(ws, r, 1, code, bold=True, align="center", sz=10)
        body_cell(ws, r, 2, section, sz=10)
        body_cell(ws, r, 3, basis, sz=10)
        body_cell(ws, r, 4, desc, sz=10)
        body_cell(ws, r, 5, unit, sz=9, color=MUTED, align="center")
        body_cell(ws, r, 6, None, sz=10, align="center", font_name=BN_N)
        body_cell(ws, r, 7, None, sz=10, align="center", font_name=BN_N)
        c = body_cell(ws, r, 8,
                      f'=IF(OR(F{r}="",G{r}=""),"",F{r}*G{r})',
                      sz=10, align="center", font_name=BN_N)
        c.number_format = "#,##0.00"
        body_cell(ws, r, 9, None, sz=10)
        r += 1

    # subtotal
    ws.merge_cells(start_row=OFFER_SUBTOTAL_ROW, start_column=1,
                   end_row=OFFER_SUBTOTAL_ROW, end_column=6)
    for i in range(1, 10):
        c = ws.cell(row=OFFER_SUBTOTAL_ROW, column=i)
        style(c, font=Font(name=EN_HB, sz=11, color=PLUM), fill=BAND,
              align=Alignment(horizontal="left" if i == 1 else "center",
                              vertical="center", wrap_text=True),
              border=BOTTOM)
    ws.cell(row=OFFER_SUBTOTAL_ROW, column=1,
            value="OFFER SCHEDULE SUBTOTAL")
    sc = ws.cell(row=OFFER_SUBTOTAL_ROW, column=8,
                 value=f'=IF(COUNT(H{OFFER_FIRST_ROW}:H{OFFER_LAST_ROW})=0,"",'
                       f'SUM(H{OFFER_FIRST_ROW}:H{OFFER_LAST_ROW}))')
    sc.font = Font(name=BN_NB, sz=11, color=PLUM)
    sc.number_format = "#,##0.00"
    ws.cell(row=OFFER_SUBTOTAL_ROW, column=9,
            value="VAT / tax and statutory charges not included.").font = \
        Font(name=EN, sz=9, color=MUTED)
    ws.row_dimensions[OFFER_SUBTOTAL_ROW].height = 28.5

    # total
    ws.merge_cells(start_row=OFFER_TOTAL_ROW, start_column=1,
                   end_row=OFFER_TOTAL_ROW, end_column=6)
    for i in range(1, 10):
        c = ws.cell(row=OFFER_TOTAL_ROW, column=i)
        style(c, font=Font(name=EN_HB, sz=11, color=PLUM), fill=SECT,
              align=Alignment(horizontal="left" if i == 1 else "center",
                              vertical="center", wrap_text=True),
              border=BOTTOM)
    ws.cell(row=OFFER_TOTAL_ROW, column=1,
            value="TOTAL INDICATIVE ANNUAL VALUE TO LANDLORD")
    tc = ws.cell(row=OFFER_TOTAL_ROW, column=8,
                 value=f'=IF(H{OFFER_SUBTOTAL_ROW}="","",'
                       f'H{OFFER_SUBTOTAL_ROW})')
    tc.font = Font(name=BN_NB, sz=11, color=PLUM)
    tc.number_format = "#,##0.00"
    ws.row_dimensions[OFFER_TOTAL_ROW].height = 28.5

    note = ws.cell(row=OFFER_TOTAL_ROW + 2, column=1,
                   value="The Employer has not entered quantities or rates. "
                         "Each bidder completes columns F, G and I. Amount is "
                         "calculated only when both Qty and Rate are numeric. "
                         "Percentage items: enter the percentage in Rate and "
                         "1 in Qty.")
    style(note, font=Font(name=EN, sz=9, color=MUTED),
          align=Alignment(horizontal="left", vertical="top", wrap_text=True))
    ws.merge_cells(start_row=OFFER_TOTAL_ROW + 2, start_column=1,
                   end_row=OFFER_TOTAL_ROW + 3, end_column=9)
    ws.row_dimensions[OFFER_TOTAL_ROW + 2].height = 20
    ws.row_dimensions[OFFER_TOTAL_ROW + 3].height = 20

    autofit_rows(ws, {"A": 9, "B": 21, "C": 19, "D": 58, "E": 12, "F": 13,
                      "G": 16, "H": 17, "I": 34},
                 first_row=5, last_row=OFFER_LAST_ROW, min_h=26)
    ws.print_area = f"A1:I{OFFER_TOTAL_ROW + 3}"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.freeze_panes = "A5"
    return ws


# --------------------------------------------------------------------------- #
# 6 · Property Schedule
# --------------------------------------------------------------------------- #
PROPERTY_ROWS = [
    ("P-01", "Property name", "STFL House, Dhaka — land with house",
     "Confirmed", "Verify on inspection"),
    ("P-02", "Land area", "____ katha / ____ sq ft", "Landlord to confirm",
     "Verify against deed"),
    ("P-03", "Land title", "Title deed, mutation (khatian), tax receipt",
     "Landlord to provide", "Verify originals"),
    ("P-04", "House area", "1,278 sq ft usable · ____ sq ft gross / "
     "____ sq ft net", "Landlord to confirm", "Measure on inspection"),
    ("P-05", "Storeys", "____ storeys", "Landlord to confirm",
     "Verify on inspection"),
    ("P-06", "Rooms", "____ total · ____ chargeable · ____ rent-free",
     "Landlord to confirm", "Count on inspection"),
    ("P-07", "Room package definition",
     "What a 'complete room package' includes (furniture, fittings, "
     "utilities)", "Landlord to define", "Confirm in writing"),
    ("P-08", "Utilities",
     "Meter numbers, accounts, connection capacity, shared services",
     "Landlord to provide", "Record at handover"),
    ("P-09", "Access and parking",
     "Road access, gate, parking, turning space", "Landlord to confirm",
     "Verify on inspection"),
    ("P-10", "Condition at entry",
     "Joint condition record with photographs and inventory",
     "To be recorded", "Sign at handover"),
    ("P-11", "Existing tenancies",
     "Current tenants, leases, rents, arrears", "Landlord to disclose",
     "Verify ledger"),
    ("P-12", "Local authority",
     "City corporation / pourashava, holding number, trade licence",
     "Landlord to confirm", "Verify records"),
    ("P-13", "Tax status",
     "Land tax, holding tax, arrears, receipts", "Landlord to provide",
     "Verify receipts"),
    ("P-14", "Insurance",
     "Fire, structural and liability cover", "Landlord to confirm",
     "Verify policy"),
    ("P-15", "Disputes / encumbrances",
     "Any litigation, mortgage, lien or third-party claim",
     "Landlord to disclose", "Verify title search"),
]


def build_property(wb):
    ws = new_sheet(
        wb, "Property Schedule", 5,
        {"A": 10, "B": 30, "C": 62, "D": 30, "E": 30},
        "Property Schedule — Land with House\n"
        "সম্পত্তি সূচি — জমিসহ বাড়ি",
        "STFL House, Dhaka · particulars to be confirmed by the Landlord and "
        "verified by the bidder\n"
        "এসটিএফএল হাউস, ঢাকা · মালিক নিশ্চিত করবেন ও দরদাতা যাচাই করবেন",
        header_row=4,
    )
    head_row(ws, 4, ("Ref.\nনম্বর", "Particular\nবিবরণ",
                     "Requirement / status\nশর্ত / অবস্থা",
                     "Landlord entry\nমালিকের এন্ট্রি",
                     "Bidder verification\nদরদাতার যাচাই"), 5)
    ws.print_title_rows = "$4:$4"

    r = 5
    for ref, particular, req, landlord, bidder in PROPERTY_ROWS:
        body_cell(ws, r, 1, ref, bold=True, align="center")
        body_cell(ws, r, 2, particular, bold=True)
        body_cell(ws, r, 3, req)
        body_cell(ws, r, 4, landlord)
        body_cell(ws, r, 5, bidder)
        r += 1

    autofit_rows(ws, {"A": 10, "B": 30, "C": 62, "D": 30, "E": 30},
                 first_row=5, last_row=r - 1, min_h=26)
    ws.print_area = f"A1:E{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 7 · Bidder Submittals
# --------------------------------------------------------------------------- #
SUBMITTAL_GROUPS = [
    ("A · Registration and qualification\nক · নিবন্ধন ও যোগ্যতা", [
        ("A-01", "B-0", "Company profile and legal registration",
         "প্রতিষ্ঠানের পরিচিতি ও নিবন্ধন", "1 copy", "At registration"),
        ("A-02", "B-0", "Current trade licence and tax registration",
         "চলতি ট্রেড লাইসেন্স ও কর নিবন্ধন", "1 copy", "At registration"),
        ("A-03", "B-0", "Rental agency / property management references",
         "ভাড়া এজেন্সি / সম্পত্তি ব্যবস্থাপনার অভিজ্ঞতা", "3 references",
         "At registration"),
        ("A-04", "B-0", "Key personnel CVs: agency lead, accountant, "
         "maintenance coordinator",
         "মূল জনবলের জীবনবৃত্তান্ত", "1 set", "At registration"),
        ("A-05", "B-0", "Financial capacity and bank reference",
         "আর্থিক সক্ষমতা ও ব্যাংক রেফারেন্স", "1 copy", "At registration"),
    ]),
    ("B · Technical proposal\nখ · কারিগরি প্রস্তাব", [
        ("B-01", "B-1", "Compliance matrix against every RFQ requirement",
         "প্রতিটি দরপত্র শর্তের বিপরীতে অনুগত্য তালিকা", "1 set",
         "With technical bid"),
        ("B-02", "B-1", "Property inspection report with photographs",
         "সম্পত্তি পরিদর্শন প্রতিবেদন ও ছবি", "1 set", "With technical bid"),
        ("B-03", "B-1", "Tenant sourcing and marketing plan",
         "ভাড়াটিয়া সংগ্রহ ও বিপণন পরিকল্পনা", "1 set", "With technical bid"),
        ("B-04", "B-1", "Tenant vetting and affordability check procedure",
         "ভাড়াটিয়া যাচাই ও সামর্থ্য পরীক্ষার পদ্ধতি", "1 set",
         "With technical bid"),
        ("B-05", "B-1", "Rent collection, receipting and arrears procedure",
         "ভাড়া আদায়, রসিদ ও বকেয়া পদ্ধতি", "1 set", "With technical bid"),
        ("B-06", "B-1", "Maintenance response and escalation procedure",
         "রক্ষণাবেক্ষণ সাড়া ও উত্তরণ পদ্ধতি", "1 set", "With technical bid"),
        ("B-07", "B-1", "Reporting format and frequency",
         "প্রতিবেদনের ধরন ও সময়সূচি", "1 copy", "With technical bid"),
        ("B-08", "B-1", "First Right of Refusal acceptance — signed "
         "acknowledgement",
         "প্রথম প্রত্যাখ্যানের অধিকার গ্রহণ — স্বাক্ষরিত স্বীকৃতি", "1 copy",
         "With technical bid"),
    ]),
    ("C · Commercial proposal\nগ · বাণিজ্যিক প্রস্তাব", [
        ("C-01", "B-2", "Priced Offer Schedule completed for all three models",
         "তিনটি মডেলের জন্য পূরণকৃত মূল্য প্রস্তাব সূচি", "1 set",
         "With commercial bid"),
        ("C-02", "B-2", "Agency commission and fee basis",
         "এজেন্সি কমিশন ও ফি ভিত্তি", "1 set", "With commercial bid"),
        ("C-03", "B-2", "Minimum guaranteed rent and deposit treatment",
         "ন্যূনতম নিশ্চিত ভাড়া ও জমার চিকিৎসা", "1 set",
         "With commercial bid"),
        ("C-04", "B-2", "Tax, utility and outgoings allocation",
         "কর, ইউটিলিটি ও ব্যয় বণ্টন", "1 set", "With commercial bid"),
        ("C-05", "B-2", "Offer validity, term and payment milestones",
         "দরের বৈধতা, মেয়াদ ও পেমেন্ট ধাপ", "1 copy",
         "With commercial bid"),
    ]),
    ("D · Before appointment\nঘ · নিয়োগের আগে", [
        ("D-01", "Award", "Signed agency agreement and FROR schedule",
         "স্বাক্ষরিত এজেন্সি চুক্তি ও এফআরওআর সূচি", "2 sets",
         "Before appointment"),
        ("D-02", "Award", "Title verification and encumbrance search",
         "মালিকানা যাচাই ও বোঝা অনুসন্ধান", "1 copy", "Before appointment"),
        ("D-03", "Award", "Joint condition record and inventory",
         "যৌথ অবস্থা নথি ও তালিকা", "2 sets", "At handover"),
        ("D-04", "Award", "Utility meter readings and account transfer",
         "ইউটিলিটি মিটার রিডিং ও হিসাব হস্তান্তর", "1 set", "At handover"),
    ]),
    ("E · After appointment\nঙ · নিয়োগের পরে", [
        ("E-01", "Monthly", "Monthly rent collection statement",
         "মাসিক ভাড়া আদায় বিবরণী", "1 copy", "By the 7th of each month"),
        ("E-02", "Monthly", "Arrears and occupancy report",
         "বকেয়া ও দখল প্রতিবেদন", "1 copy", "By the 7th of each month"),
        ("E-03", "Quarterly", "Maintenance and condition report",
         "রক্ষণাবেক্ষণ ও অবস্থা প্রতিবেদন", "1 copy", "Each quarter"),
        ("E-04", "Annual", "Annual account reconciliation and tax receipts",
         "বার্ষিক হিসাব মিল ও কর রসিদ", "1 set", "Each year"),
    ]),
]


def build_submittals(wb):
    ws = new_sheet(
        wb, "Bidder Submittals", 6,
        {"A": 10, "B": 17, "C": 52, "D": 44, "E": 14, "F": 25},
        "Bidder Submittals — Rental Agency Appointment\n"
        "দরদাতার জমা দিতে হবে — ভাড়া এজেন্সি নিয়োগ",
        "Mandatory documents by stage · submit the property-specific documents "
        "for STFL House\n"
        "ধাপ অনুযায়ী বাধ্যতামূলক নথি · এসটিএফএল হাউসের জন্য নির্দিষ্ট নথি জমা "
        "দিন",
        header_row=4,
    )
    head_row(ws, 4, ("Ref.\nনম্বর", "Stage\nধাপ", "Document\nনথি",
                     "Document (BN)\nনথি (বাংলা)", "Copies\nকপি",
                     "When due\nকখন জমা"), 6)
    ws.print_title_rows = "$4:$4"

    r = 5
    for group, rows in SUBMITTAL_GROUPS:
        sect_row(ws, r, 6, group, widths={"A": 10, "B": 17, "C": 52, "D": 44, "E": 14, "F": 25})
        ws.row_dimensions[r].height = 30
        r += 1
        for ref, stage, doc, doc_bn, copies, due in rows:
            body_cell(ws, r, 1, ref, bold=True, align="center", sz=10)
            body_cell(ws, r, 2, stage, sz=10, align="center")
            body_cell(ws, r, 3, doc, sz=10)
            body_cell(ws, r, 4, doc_bn, sz=10, font_name=BN)
            body_cell(ws, r, 5, copies, sz=10, align="center")
            body_cell(ws, r, 6, due, sz=10)
            r += 1

    autofit_rows(ws, {"A": 10, "B": 17, "C": 52, "D": 44, "E": 14, "F": 25},
                 first_row=5, last_row=r - 1, min_h=24)
    ws.print_area = f"A1:F{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 8 · Evaluation Criteria
# --------------------------------------------------------------------------- #
EVAL_ROWS = [
    ("E-01", "Commercial offer",
     "Agency commission, minimum guaranteed rent, deposit, rent-free "
     "concession and net value to the Landlord across the three models.",
     35, "Priced Offer Schedule"),
    ("E-02", "First Right of Refusal acceptance",
     "Unqualified acceptance of the FROR schedule. Any deviation is a "
     "pass/fail failure.", 15, "Signed FROR acknowledgement"),
    ("E-03", "Agency capability and references",
     "Track record in rental agency or property management, key personnel, "
     "financial capacity.", 15, "References and CVs"),
    ("E-04", "Tenant sourcing and marketing plan",
     "Reach, channels, listing quality, vetting and affordability checks.",
     10, "Technical proposal"),
    ("E-05", "Rent collection and financial controls",
     "Collection procedure, receipting, arrears escalation, reconciliation "
     "and reporting.", 10, "Technical proposal"),
    ("E-06", "Maintenance and property care",
     "Response times, escalation, preventive maintenance, condition "
     "protection.", 10, "Technical proposal"),
    ("E-07", "Reporting and transparency",
     "Monthly statement format, occupancy and arrears reporting, audit "
     "trail.", 5, "Reporting format"),
]

EVAL_GATES = [
    ("G-01", "First Right of Refusal accepted without deviation",
     "Pass / fail", "Signed FROR acknowledgement"),
    ("G-02", "Valid legal registration and tax registration",
     "Pass / fail", "Trade licence and TIN"),
    ("G-03", "No conflict of interest with the Landlord or the property",
     "Pass / fail", "Declaration"),
    ("G-04", "Offer valid for at least 60 calendar days",
     "Pass / fail", "Bid validity statement"),
]


def build_evaluation(wb):
    ws = new_sheet(
        wb, "Evaluation Criteria", 5,
        {"A": 10, "B": 34, "C": 62, "D": 14, "E": 34},
        "Evaluation Criteria — Rental Agency Appointment\n"
        "মূল্যায়ন মানদণ্ড — ভাড়া এজেন্সি নিয়োগ",
        "Weighted scoring · pass/fail gates apply before scoring\n"
        "ভারযুক্ত স্কোরিং · স্কোরিংয়ের আগে পাস/ফেল গেট প্রযোজ্য",
        header_row=4,
    )
    head_row(ws, 4, ("Ref.\nনম্বর", "Criterion\nমানদণ্ড",
                     "What is assessed\nকী মূল্যায়ন হবে",
                     "Weight\nভার", "Evidence required\nপ্রয়োজনীয় প্রমাণ"), 5)
    ws.print_title_rows = "$4:$4"

    r = 5
    for ref, crit, what, weight, evidence in EVAL_ROWS:
        body_cell(ws, r, 1, ref, bold=True, align="center")
        body_cell(ws, r, 2, crit, bold=True)
        body_cell(ws, r, 3, what)
        body_cell(ws, r, 4, weight, align="center", font_name=BN_N)
        body_cell(ws, r, 5, evidence)
        r += 1

    # total
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
    for i in range(1, 6):
        c = ws.cell(row=r, column=i)
        style(c, font=Font(name=EN_HB, sz=11, color=PLUM), fill=SECT,
              align=Alignment(horizontal="left" if i == 1 else "center",
                              vertical="center", wrap_text=True),
              border=BOTTOM)
    ws.cell(row=r, column=1, value="TOTAL WEIGHT")
    tc = ws.cell(row=r, column=4, value=sum(x[3] for x in EVAL_ROWS))
    tc.font = Font(name=BN_NB, sz=11, color=PLUM)
    ws.row_dimensions[r].height = 28.5
    r += 2

    # gates
    sect_row(ws, r, 5, widths={"A": 10, "B": 34, "C": 62, "D": 14, "E": 34}, text="Pass / fail gates — a bid failing any gate is non-responsive\n"
             "পাস/ফেল গেট — যেকোনো গেটে ব্যর্থ দর অগ্রহণযোগ্য")
    r += 1
    for i, h in enumerate(("Ref.", "Gate", "Result", "Evidence", ""),
                          start=1):
        style(ws.cell(row=r, column=i, value=h),
              font=Font(name=EN_HB, sz=11, color=WHITE),
              fill=PLUM,
              align=Alignment(horizontal="center", vertical="center",
                              wrap_text=True),
              border=BOTTOM_PLUM)
    ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
    ws.row_dimensions[r].height = 15
    r += 1
    for ref, gate, result, evidence in EVAL_GATES:
        body_cell(ws, r, 1, ref, bold=True, align="center")
        body_cell(ws, r, 2, gate)
        body_cell(ws, r, 3, result, align="center")
        body_cell(ws, r, 4, evidence)
        ws.merge_cells(start_row=r, start_column=4, end_row=r, end_column=5)
        r += 1

    autofit_rows(ws, {"A": 10, "B": 34, "C": 62, "D": 14, "E": 34},
                 first_row=5, last_row=r - 1, min_h=24)
    ws.print_area = f"A1:E{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 9 · Drawing Register
# --------------------------------------------------------------------------- #
DRAWING_ROWS = [
    ("STFL-0004-DR-01", "Ground floor plan (existing) — Sukur Mohammad House",
     "নিচতলা পরিকল্পনা (বিদ্যমান) — সুকুর মোহাম্মদ হাউস",
     "1:100", "A3", "Supplied — existing"),
    ("STFL-0004-DR-02", "Site plan and boundary survey",
     "সাইট পরিকল্পনা ও সীমানা জরিপ",
     "As required", "A3", "Bidder to propose"),
    ("STFL-0004-DR-03", "Upper floor plans and roof plan",
     "উপরতলা পরিকল্পনা ও ছাদ পরিকল্পনা",
     "As required", "A3", "Bidder to propose"),
    ("STFL-0004-DR-04", "Elevations and sections",
     "উচ্চতা ও কাটা চিত্র",
     "As required", "A3", "Bidder to propose"),
    ("STFL-0004-DR-05", "Structural condition survey and repair schedule",
     "কাঠামোগত অবস্থা জরিপ ও মেরামত সূচি",
     "As required", "A3", "Engineer signed"),
    ("STFL-0004-DR-06", "Electrical layout, load schedule and earthing",
     "বিদ্যুৎ বিন্যাস, লোড সূচি ও আর্থিং",
     "As required", "A3", "Engineer signed"),
    ("STFL-0004-DR-07", "Water supply, drainage and sanitary layout",
     "পানি সরবরাহ, ড্রেনেজ ও স্যানিটারি বিন্যাস",
     "As required", "A3", "Engineer signed"),
    ("STFL-0004-DR-08", "Room schedule, finishes and furniture layout",
     "কক্ষ সূচি, ফিনিশ ও আসবাব বিন্যাস",
     "As required", "A3", "Bidder to propose"),
]


def build_drawing_register(wb):
    ws = new_sheet(
        wb, "Drawing Register", 6,
        {"A": 19, "B": 48, "C": 42, "D": 15, "E": 12, "F": 22},
        "Engineering Drawings — Register · STFL House, Dhaka\n"
        "ইঞ্জিনিয়ারিং অঙ্কন — তালিকা · এসটিএফএল হাউস, ঢাকা",
        "Existing ground floor plan supplied · bidder to develop site-specific "
        "drawings for the rental agency appointment\n"
        "বিদ্যমান নিচতলা পরিকল্পনা সরবরাহ করা হয়েছে · ভাড়া এজেন্সি নিয়োগের "
        "জন্য দরদাতা সাইট-নির্দিষ্ট অঙ্কন তৈরি করবেন",
        header_row=4,
    )
    head_row(ws, 4, ("Drawing No.\nঅঙ্কন নম্বর", "Title\nশিরোনাম",
                     "শিরোনাম (বাংলা)\nTitle (BN)", "Scale\nস্কেল",
                     "Size\nআকার", "Status\nঅবস্থা"), 6)
    ws.print_title_rows = "$4:$4"

    r = 5
    for no, title, title_bn, scale, size, status in DRAWING_ROWS:
        body_cell(ws, r, 1, no, bold=True, align="center", sz=10,
                  font_name=MONO)
        body_cell(ws, r, 2, title, sz=10)
        body_cell(ws, r, 3, title_bn, sz=10, font_name=BN)
        body_cell(ws, r, 4, scale, sz=10, align="center")
        body_cell(ws, r, 5, size, sz=10, align="center")
        body_cell(ws, r, 6, status, sz=10)
        r += 1

    autofit_rows(ws, {"A": 19, "B": 48, "C": 42, "D": 15, "E": 12, "F": 22},
                 first_row=5, last_row=r - 1, min_h=24)

    r += 1
    note_row(ws, r, 6,
             "All drawings shall be site-specific and signed/sealed by "
             "appropriately qualified engineers before construction. The "
             "existing ground floor plan is supplied for information only and "
             "must be verified on site.\n"
             "সব অঙ্কন সাইট-নির্দিষ্ট হতে হবে এবং নির্মাণের আগে যোগ্য "
             "ইঞ্জিনিয়ার দ্বারা স্বাক্ষরিত/সিলমোহরকৃত হতে হবে। বিদ্যমান "
             "নিচতলা পরিকল্পনা শুধু তথ্যের জন্য; সাইটে যাচাই করতে হবে।",
             height=45.95)
    ws.print_area = f"A1:F{r}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 10 · Reference & Clarifications
# --------------------------------------------------------------------------- #
REF_ROWS = [
    ("R-01", "Property address — STFL House, Dhaka",
     "Confirmed (22 Dec 2026)",
     "Address confirmed. Obtain title deed, mutation (khatian), tax receipt "
     "and boundary survey.", "Employer", ""),
    ("R-02", "Land area and house area", "Not provided",
     "Provide measured land area (katha / sq ft) and gross / net house area.",
     "Employer", ""),
    ("R-03", "Room count and package definition", "Not provided",
     "Confirm total, chargeable and rent-free rooms, and what a complete room "
     "package includes.", "Employer", ""),
    ("R-04", "Title and encumbrances", "To verify",
     "Provide title deed, mutation, tax receipts and any mortgage, lien or "
     "litigation disclosure.", "Employer", ""),
    ("R-05", "Utilities", "To verify",
     "Meter numbers, accounts, connection capacity and shared services.",
     "Employer / Bidder", ""),
    ("R-06", "Existing tenancies", "Not provided",
     "Disclose current tenants, leases, rents and arrears; provide ledger.",
     "Employer", ""),
    ("R-07", "Local authority and holding number", "To verify",
     "City corporation / pourashava, holding number and trade licence.",
     "Employer", ""),
    ("R-08", "Tax treatment", "Provisional",
     "Confirm VAT treatment, source tax and land / holding tax allocation "
     "under each commercial model.", "Employer", ""),
    ("R-09", "First Right of Refusal — legal review", "Required",
     "Obtain Bangladesh legal review of the FROR schedule before signing; "
     "confirm it is not registrable as an interest in land.", "Employer", ""),
    ("R-10", "RFQ response deadline", "To be inserted",
     "Insert issue date, question deadline and final submission deadline.",
     "Employer", ""),
    ("R-11", "Inspection access", "To arrange",
     "Arrange a joint inspection window for bidders before the question "
     "deadline.", "Employer", ""),
    ("R-12", "Existing drawings / surveys", "Supplied (22 Dec 2026)",
     "Ground floor plan (existing) supplied as STFL-0004-DR-01. Provide "
     "survey plan, upper-floor plans, levels and utility information if "
     "available.", "Employer", ""),
]


def build_reference(wb):
    ws = new_sheet(
        wb, "Reference & Clarifications", 6,
        {"A": 12, "B": 32, "C": 23, "D": 62, "E": 23, "F": 30},
        "Reference Register & Bidder Clarifications\n"
        "তথ্যসূত্র তালিকা ও দরদাতার প্রশ্ন",
        "Use this register for property data, authority requirements, "
        "assumptions and written RFQ clarifications\n"
        "সম্পত্তির তথ্য, কর্তৃপক্ষের শর্ত, ধারণা ও লিখিত ব্যাখ্যার জন্য এই তালিকা "
        "ব্যবহার করুন",
        header_row=4,
    )
    head_row(ws, 4, ("Ref.\nনম্বর", "Source / topic\nসূত্র / বিষয়",
                     "Information status\nতথ্যের অবস্থা",
                     "Required clarification / evidence\nযে ব্যাখ্যা / প্রমাণ "
                     "দরকার",
                     "Responsible party\nদায়িত্বপ্রাপ্ত",
                     "Response / URL\nউত্তর / লিংক"), 6)
    ws.print_title_rows = "$4:$4"

    r = 5
    for ref, topic, status, need, party, url in REF_ROWS:
        body_cell(ws, r, 1, ref, bold=True, align="center")
        body_cell(ws, r, 2, topic)
        body_cell(ws, r, 3, status)
        body_cell(ws, r, 4, need)
        body_cell(ws, r, 5, party)
        body_cell(ws, r, 6, url)
        r += 1

    autofit_rows(ws, {"A": 12, "B": 32, "C": 23, "D": 62, "E": 23, "F": 30},
                 first_row=5, last_row=r - 1, min_h=24)
    ws.print_area = f"A1:F{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# 11 · Draft Agency Agreement (খসড়া এজেন্সি চুক্তি)
# --------------------------------------------------------------------------- #
DRAFT_AGREEMENT_ROWS = [
    ("S", "PREAMBLE & RECITALS\nপ্রস্তাবনা ও পটভূমি"),
    ("AGR-01", "Date & Parties\nতারিখ ও পক্ষসমূহ",
     "THIS RESIDENTIAL RENTAL AGENCY AGREEMENT ('Agreement') is made and executed on this _____ day of _______________ 2026 at Dhaka, Bangladesh, by and between:\n\n"
     "(1) SOHAELTASNEEM FOUNDATION / STFL (GrihostiOS), having its operating office at Dhaka, Bangladesh (hereinafter referred to as the 'PRINCIPAL / LANDLORD', which expression shall unless excluded by or repugnant to the context include its successors-in-interest, legal representatives, and permitted assigns) of the FIRST PART;\n"
     "AND\n"
     "(2) __________________________________________________________________ [Agency Legal Name], a company / sole-proprietorship registered in Bangladesh under Trade Licence No. ________________________, having its registered office at __________________________________________________________________ (hereinafter referred to as the 'MANAGING AGENT / AGENCY', which expression shall include its successors and permitted assigns) of the SECOND PART.\n\n"
     "এই আবাসিক ভাড়া এজেন্সি চুক্তি ('চুক্তি') ২০২৬ সালের _______________ তারিখে ঢাকায় নিম্নোক্ত দুই পক্ষের মধ্যে সম্পাদিত হলো:\n"
     "(১) সোহেল তাসনীম ফাউন্ডেশন / এসটিএফএল (গৃহস্থী ওএস), ঢাকা (অতঃপর 'মূল মালিক / প্রিন্সিপাল' নামে অভিহিত) — প্রথম পক্ষ; এবং\n"
     "(২) ____________________________________________________ [এজেন্সির নাম ও ট্রেড লাইসেন্স নম্বর], ঢাকা (অতঃপর 'ব্যবস্থাপনা এজেন্ট / এজেন্সি' নামে অভিহিত) — দ্বিতীয় পক্ষ।"),

    ("AGR-02", "Subject Property & Schedule\nতফসিলভুক্ত সম্পত্তি",
     "WHEREAS the Principal is in lawful, peaceful possession and rights over the land with house situated at East Ullon Road, West Rampura, Dhaka-1217, bearing usable carpet area of approx. 1,278 sq ft across ground floor premises ('Schedule Property'), as fully described in the Property Schedule & Floor Plan (STFL-0004-DR-01);\n"
     "AND WHEREAS the Principal desires to appoint the Managing Agent as its exclusive agent for marketing, tenant induction, rent collection, and day-to-day estate management, and the Managing Agent has agreed to accept such appointment under the specific Commercial Model selected herein below.\n\n"
     "যেহেতু প্রথম পক্ষ পূর্ব উলন রোড, পশ্চিম রামপুরা, ঢাকা-১২১৭-এ অবস্থিত প্রায় ১,২৭৮ বর্গফুট ব্যবহারযোগ্য আয়তনের জমিসহ বাড়ির (তফসিলভুক্ত সম্পত্তি) বৈধ স্বত্বাধিকারী; এবং যেহেতু প্রথম পক্ষ দ্বিতীয় পক্ষকে উক্ত সম্পত্তি ব্যবস্থাপনা, ভাড়া প্রদান ও তদারকির জন্য একচেটিয়া এজেন্ট হিসেবে নিয়োগদানে সম্মত হইয়াছেন।"),

    ("S", "OPERATIVE TERMS\nকার্যকরী শর্তাবলি"),
    ("AGR-03", "Grant of Exclusive Agency\nএকচেটিয়া এজেন্সির স্বীকৃতি",
     "Subject to the Contract Act, 1872 (Act IX of 1872) Sections 182-238, the Principal hereby appoints the Managing Agent as its sole and exclusive letting and managing agent for the Schedule Property during the subsistence of this Agreement. The Principal warrants not to appoint any concurrent agent during the Term.\n"
     "This Agreement creates an Agency Relationship in law and NOT a tenancy, lease, mortgage, easement, or conveyance of title. The lawful and legal possession of the underlying land and superstructure shall at all times remain solely with the Principal.\n\n"
     "চুক্তি আইন, ১৮৭২-এর ১৮২-২৩৮ ধারা অনুযায়ী প্রথম পক্ষ দ্বিতীয় পক্ষকে তফসিলভুক্ত সম্পত্তির একচেটিয়া ভাড়া ও ব্যবস্থাপনা এজেন্ট হিসেবে নিয়োগ প্রদান করিল। এই চুক্তি কেবলমাত্র একটি এজেন্সি চুক্তি এবং কোনোভাবেই ভাড়াটিয়া স্বত্ব (ভাড়াটিয়া অধিকার), ইজারা (লিজ) বা ভূমির মালিকানা হস্তান্তর নহে। মূল জমির বৈধ দখল ও মালিকানা সর্বদা প্রথম পক্ষের থাকিবে।"),

    ("AGR-04", "Scope of Agent's Services\nএজেন্টের দায়িত্ব ও সেবার পরিধি",
     "The Managing Agent covenants and undertakes to diligently perform:\n"
     "(a) Tenant Sourcing & Verification: Source bona fide residential occupants; execute verification as per Dhaka Metropolitan Police (DMP) Citizen Information Management System (CIMS) forms; collect copies of NID, passport photos, and permanent address certificates;\n"
     "(b) Tenancy Agreements: Draft and execute standardized, lawful sub-tenancy agreements with occupants in conformity with the Premises Rent Control Act, 1991 and BNBC safety regulations;\n"
     "(c) Rent Collection & Banking: Timely demand, collect, and credit all rents and charges; issue formal money receipts with duplicate copies preserved for the Principal's audit;\n"
     "(d) Maintenance & Preservation: Keep plumbing, electrical fixtures, water supply pumps, and perimeter security in clean, operable, and tenantable condition (fair wear and tear excepted);\n"
     "(e) Compliance & Reporting: Maintain statutory registers, submit monthly accounting statements by the 7th day of each calendar month, and immediately report structural or legal incidents.\n\n"
     "দ্বিতীয় পক্ষ নিম্নলিখিত দায়িত্বসমূহ নিষ্ঠার সাথে পালন করিবে:\n"
     "(ক) নাগরিক তথ্য ব্যবস্থাপনা ফরম এবং জাতীয় পরিচয়পত্র যাচাই সাপেক্ষে সৎ ও উপযুক্ত ভাড়াটিয়া নির্বাচন;\n"
     "(খ) বাড়ি ভাড়া নিয়ন্ত্রণ আইন, ১৯৯১ ও রাজউক বিধিমালার সাথে সামঞ্জস্যপূর্ণ স্ট্যান্ডার্ড ভাড়া চুক্তি সম্পাদন;\n"
     "(গ) নিয়মিত ও সময়মতো ভাড়া আদায় এবং দ্বৈত কপি রসিদ সংরক্ষণ;\n"
     "(ঘ) পানি, বিদ্যুৎ, স্যানিটেশন ও ভবনের নিরাপত্তা সর্বদা ব্যবহারযোগ্য অবস্থায় তদারকি ও সংরক্ষণ;\n"
     "(ঙ) প্রতি ইংরেজি মাসের ৭ তারিখের মধ্যে মাসিক হিসাব বিবরণী প্রথম পক্ষের বরাবরে দাখিলকরণ।"),

    ("AGR-05", "Principal's Covenants\nমূল মালিকের প্রতিশ্রুতি",
     "The Principal covenants that:\n"
     "(a) Peaceful Title & Demarcation: The Principal holds valid marketable rights and peaceful possession of the Schedule Property free from registered court injunctions;\n"
     "(b) Non-interference: The Principal shall not directly negotiate with or solicit occupants introduced by the Managing Agent during the Term, provided the Agent is not in default;\n"
     "(c) Major Structural Works: Structural repairs arising from latent foundation, RCC beam/column defects, or natural disasters shall be addressed by the Principal within a reasonable timeframe.\n\n"
     "প্রথম পক্ষ প্রতিশ্রুতি দিতেছে যে, সম্পত্তিতে আইনগত বাধা নাই এবং এজেন্ট চুক্তিমতে দায়িত্ব পালনে সচেষ্ট থাকিলে প্রথম পক্ষ বৈধ পরিচালনায় সরাসরি অনধিকার হস্তক্ষেপ করিবে না; এবং মূল কাঠামোগত ত্রুটি দেখা দিলে তা প্রথম পক্ষ বিবেচনা করিবে।"),

    ("S", "THREE EXCLUSIVE COMMERCIAL MODELS\nতিনটি পৃথক বাণিজ্যিক মডেল (যেকোনো একটি প্রযোজ্য)"),
    ("AGR-06", "Model Election Rule\nমডেল নির্বাচনের সুনির্দিষ্ট নীতি",
     "CRITICAL STANDARD: The parties expressly agree that out of the three distinct commercial structures defined below (Model A, Model B, Model C), EXACTLY ONE MODEL shall be formally initialled and elected. The election of one model automatically and irrevocably supersedes and excludes the remaining two models in their entirety.\n\n"
     "বিশেষ বাধ্যবাধকতা: উভয় পক্ষ সুস্পষ্টভাবে সম্মত যে, নিচে বর্ণিত তিনটি পৃথক মডেলের (মডেল এ, মডেল বি, মডেল সি) মধ্য হইতে ঠিক একটি মডেল আনুষ্ঠানিকভাবে স্বাক্ষরপূর্বক চূড়ান্ত করা হইবে। একটি মডেল নির্বাচন করিলে অপর দুটি মডেল সম্পূর্ণরূপে বাতিল ও অপ্রযোজ্য বলিয়া গণ্য হইবে।"),

    ("AGR-07A", "COMMERCIAL MODEL A: 'MUTAH'\nমডেল এ: 'মুতাহ'\n[High Advance · Room-Based Rent · Tax Burden on Agency]",
     "--- OPERATIVE ONLY IF ELECTED & INITIALLED ---\n"
     "1. Security Deposit / Advance: The Agency deposits BDT __________________ (equivalent to agreed months) with the Principal as refundable security, returnable within 7 calendar days post-exit subject only to verified arrears/damage deductions.\n"
     "2. Net Room-Based Rent: BDT 4,234 per chargeable room per month payable by the Agency to the Principal. The room count shall be determined strictly by the joint Property Schedule (nominal usable 1,278 sq ft).\n"
     "3. Concession: One complete room package plus two additional rooms remain rent-free for agreed agency operations.\n"
     "4. Municipal & Land Tax Allocation: The Agency explicitly undertakes to pay the annual holding tax (City Corporation) and Land Development Tax (Khajna) levied on the property during the term and deliver original Treasury Chalan / official payment receipts to the Principal.\n"
     "5. Termination Notice: 60 calendar days' written notice by either party.\n\n"
     "মডেল এ: মুতাহ কাঠামো (বাছাই হইলে প্রযোজ্য):\n"
     "১. জামানত: __________________ টাকা ফেরতযোগ্য অগ্রিম জমা;\n"
     "২. রুমভিত্তিক নিট ভাড়া: প্রতি চার্জেবল রুম বাবদ মাসিক ৪,২৩৪/- টাকা;\n"
     "৩. ছাড়: ১টি সম্পূর্ণ প্যাকেজ এবং অতিরিক্ত ২টি কক্ষ ভাড়ামুক্ত থাকিবে;\n"
     "৪. কর ও খাজনা: সিটি কর্পোরেশন হোল্ডিং ট্যাক্স এবং ভূমি উন্নয়ন কর এজেন্সি নিজ ব্যয়ে পরিশোধ করিয়া মূল রসিদ হস্তান্তর করিবে;\n"
     "৫. নোটিশ: ৬০ দিনের লিখিত নোটিশ।"),

    ("AGR-07B", "COMMERCIAL MODEL B: 'NIKAH'\nমডেল বি: 'নিকাহ'\n[Six-Month Advance · Moderate Rent · Shared Expense]",
     "--- OPERATIVE ONLY IF ELECTED & INITIALLED ---\n"
     "1. Advance / Security: Six (6) months' agreed gross rent amounting to BDT __________________ paid upon contract execution. The schedule specifies: [  ] 100% Refundable Security / [  ] Adjustable against monthly rents in equal instalments / [  ] Combined formula.\n"
     "2. Fixed Monthly Lump-Sum Rent: The Agency pays BDT __________________ per month, due in full on or before the 10th calendar day of each Gregorian month.\n"
     "3. Shared Outgoings & Taxes: Property holding tax, municipal charges, and external property maintenance expenses shall be borne jointly: Landlord _____%, Managing Agent _____%. Agency operational taxes remain the Agent's sole liability.\n"
     "4. Reconciliation & Refund: Final account reconciliation and deposit return completed within 14 calendar days after peaceful handover.\n"
     "5. Termination Notice: 30 calendar days' written notice by either party.\n\n"
     "মডেল বি: নিকাহ কাঠামো (বাছাই হইলে প্রযোজ্য):\n"
     "১. অগ্রিম: ৬ মাসের সমপরিমাণ __________________ টাকা (চুক্তিমতে সমন্বয় বা ফেরতযোগ্য);\n"
     "২. মাসিক এককালীন ভাড়া: প্রতি ইংরেজি মাসের ১০ তারিখের মধ্যে __________________ টাকা পরিশোধ;\n"
     "৩. যৌথ দায়-দায়িত্ব: সিটি কর্পোরেশন ট্যাক্স ও সাধারণ রক্ষণাবেক্ষণ: মালিক _____%, এজেন্সি _____%;\n"
     "৪. নোটিশ: ৩০ দিনের লিখিত নোটিশ।"),

    ("AGR-07C", "COMMERCIAL MODEL C: 'USHUL'\nমডেল সি: 'উসুল'\n[Monthly Routine · Standard Rent · Landlord Retains Taxes]",
     "--- OPERATIVE ONLY IF ELECTED & INITIALLED ---\n"
     "1. Security Deposit: BDT __________________ (or 'Nil' as agreed) paid prior to handover.\n"
     "2. Standard Monthly Rent: The Agency remits BDT __________________ per month to the Principal's designated bank account between the 1st and 5th calendar day of each month.\n"
     "3. Tax Responsibility: The Principal / Landlord remains fully responsible for ownership-related Land Development Tax, City Corporation holding tax, and structural repairs. The Agency pays utility bills (WASA, DESCO/DPDC, Titas Gas) strictly according to meter readings during the tenure.\n"
     "4. Deposit Refund: Return of deposit within 15 calendar days of expiry and vacant physical possession.\n"
     "5. Termination Notice: 30 calendar days' written notice by either party.\n\n"
     "মডেল সি: উসুল কাঠামো (বাছাই হইলে প্রযোজ্য):\n"
     "১. নিরাপত্তা জামানত: __________________ টাকা;\n"
     "২. মাসিক প্রমিত ভাড়া: প্রতি মাসের ১ থেকে ৫ তারিখের মধ্যে নির্ধারিত ব্যাংক হিসাবে প্রদেয়;\n"
     "৩. কর ও বিল: জমির খাজনা ও হোল্ডিং ট্যাক্স মালিকের; অভ্যন্তরীণ বিদ্যুৎ, গ্যাস ও পানি বিল এজেন্সির দায়িত্ব;\n"
     "৪. নোটিশ: ৩০ দিনের লিখিত নোটিশ।"),

    ("S", "LEGAL, STATUTORY & GENERAL PROVISIONS\nসংবিধিবদ্ধ ও সাধারণ আইনগত শর্তাবলি"),
    ("AGR-08", "Mandatory First Right of Refusal\nপ্রথম প্রত্যাখ্যানের অধিকার (বাধ্যতামূলক)",
     "The parties agree that the First Right of Refusal Schedule (FROR-01 through FROR-12) of STFL-PRJ-2026-0004 constitutes an essential, non-severable covenant of this Agreement. In the event of contract renewal, third-party purchase offer, or pool expansion, the Agency retains an absolute 15-day pre-emption right.\n\n"
     "উভয় পক্ষ স্বীকার করেন যে এই চুক্তির সাথে অন্তর্ভুক্ত 'ফার্স্ট রাইট অব রিফিউজাল' তফসিল বাধ্যতামূলক শর্ত হিসেবে গণ্য হইবে। চুক্তি নবায়ন বা বিক্রয় প্রস্তাবে এজেন্সির ১৫ দিনের অগ্রাধিকার অধিকার অক্ষুণ্ণ থাকিবে।"),

    ("AGR-09", "Termination & Default Consequences\nচুক্তি বাতিল ও খেলাপের পরিণতি",
     "Either party may terminate this Agreement without cause by issuing the requisite written notice period specified under the elected Commercial Model.\n"
     "Upon material breach (including continuous non-payment of rent for exceeding 15 days, unauthorized structural alterations, sub-letting for illegal immoral purposes, or breach of DMP CIMS requirements), the non-defaulting party may issue a 7-day Cure Notice. Failure to remedy within 7 days triggers automatic termination with forfeiture of deposit or damages under Section 73 of the Contract Act, 1872.\n\n"
     "ভাড়া বকেয়া রাখা, অননুমোদিত পরিবর্তন বা বেআইনি কাজে ব্যবহার করিলে ৭ দিনের সংশোধনের নোটিশের ব্যর্থতায় চুক্তি তাৎক্ষণিক বাতিল এবং আইনানুগ ক্ষতিপূরণ দাবি করা যাইবে।"),

    ("AGR-10", "Governing Law, Stamp Duty & Jurisdiction\nপ্রযোজ্য আইন, স্ট্যাম্প ডিউটি ও এখতিয়ার",
     "This Agreement shall be governed, construed, and enforced in accordance with the Laws of the People's Republic of Bangladesh, including the Contract Act, 1872, the Transfer of Property Act, 1882, the Stamp Act, 1899, and the Arbitration Act, 2001.\n"
     "Stamp Duty and registration formalities (if applicable under Section 17 of the Registration Act, 1908) shall be borne as mutually agreed: [  ] Managing Agent / [  ] Shared 50:50.\n"
     "Any dispute arising out of or in connection with this Agreement shall first be settled amicably within 14 days, failing which it shall be referred to arbitration in Dhaka under the Arbitration Act, 2001, or submitted to the competent civil courts of Dhaka jurisdiction.\n\n"
     "এই চুক্তি গণপ্রজাতন্ত্রী বাংলাদেশের প্রচলিত আইন (চুক্তি আইন ১৮৭২, স্ট্যাম্প আইন ১৮৯৯ ও সালিশি আইন ২০০১) দ্বারা নিয়ন্ত্রিত হইবে। বিরোধ নিষ্পত্তির ক্ষেত্রে মধ্যস্থতা ব্যর্থ হইলে ঢাকার উপযুক্ত দেওয়ানি আদালতের এখতিয়ার প্রযোজ্য হইবে।"),

    ("S", "FORMAL MODEL SELECTION & EXECUTION\nমডেলের চূড়ান্ত নির্বাচন ও স্বাক্ষর"),
    ("AGR-11", "Binding Election Declaration\nবাছাইকৃত একক মডেলের চূড়ান্ত ঘোষণা",
     "THE PARTIES HEREBY MUTUALLY DECLARE THAT THEY HAVE ELECTED AND ENTERED INTO:\n\n"
     "    [    ]  OPTION A — MUTAH\n"
     "            মডেল এ — মুতাহ\n"
     "    [    ]  OPTION B — NIKAH\n"
     "            মডেল বি — নিকাহ\n"
     "    [    ]  OPTION C — USHUL\n"
     "            মডেল সি — উসুল\n\n"
     "(Mark exactly ONE checkbox above. The remaining two options are void and unexercised).\n\n"
     "উভয় পক্ষ এই মর্মে চূড়ান্ত সম্মতি জ্ঞাপন করিলেন যে তাহারা উপরোক্ত তিনটি বিকল্পের মধ্যে হইতে নির্দিষ্ট একটি মডেল বাছাই করিয়াছেন এবং অন্য দুইটি মডেল এই চুক্তিতে অপ্রযোজ্য।"),

    ("AGR-12", "Attestation & Witnesses\nসাক্ষ্য ও সম্পাদন",
     "IN WITNESS WHEREOF the Principal and the Managing Agent have executed this Agreement by setting their hands, official seals, and signatures on the date, month, and year first written above.\n\n"
     "SIGNED, SEALED AND DELIVERED:\n\n"
     "FOR THE PRINCIPAL / LANDLORD:\n"
     "প্রথম পক্ষ:\n"
     "Signature: _____________________________________\n"
     "Name: SOHAEL TASNEEM\n"
     "Designation: Authorized Trustee / Representative\n"
     "STFL / GrihostiOS\n"
     "এসটিএফএল / গৃহস্থী ওএস\n"
     "NID No.: _____________________________________\n\n"
     "FOR THE MANAGING AGENT:\n"
     "দ্বিতীয় পক্ষ:\n"
     "Signature: _____________________________________\n"
     "Name: _________________________________________\n"
     "Designation: Managing Director / Proprietor\n"
     "Agency: _______________________________________\n"
     "Trade Licence No.: ____________________________\n\n"
     "WITNESSES:\n"
     "সাক্ষীগণ:\n"
     "1. Signature: ________________________________   2. Signature: ________________________________\n"
     "   Name: _____________________________________      Name: _____________________________________\n"
     "   Father's Name: ____________________________      Father's Name: ____________________________\n"
     "   Address: __________________________________      Address: __________________________________\n"
     "   NID: ______________________________________      NID: ______________________________________"),
]


def build_draft_agreement(wb):
    ws = new_sheet(
        wb, "Draft Agreement", 3,
        {"A": 14, "B": 28, "C": 105},
        "Draft Residential Rental Agency Agreement — Bangladeshi Standard\n"
        "খসড়া আবাসিক ভাড়া এজেন্সি চুক্তি — বাংলাদেশি মানদণ্ড",
        "STFL House, Dhaka · Exclusive Agency Appointment · Mandatory Model Selection (A / B / C)\n"
        "এসটিএফএল হাউস, ঢাকা · একচেটিয়া এজেন্সি চুক্তি · তিনটি পৃথক মডেলের যেকোনো একটি প্রযোজ্য",
        header_row=4,
    )
    head_row(ws, 4, ("Clause\nধারা", "Clause Title\nদফার শিরোনাম",
                     "Bangladeshi Standard Contract Terms\nচুক্তির শর্তাবলি (দ্বিভাষিক)"), 3)
    ws.print_title_rows = "$4:$4"

    r = 5
    for row in DRAFT_AGREEMENT_ROWS:
        if row[0] == "S":
            sect_row(ws, r, 3, row[1], widths={"A": 14, "B": 28, "C": 105})
            ws.row_dimensions[r].height = 30
            r += 1
            continue
        clause, topic, terms = row
        body_cell(ws, r, 1, clause, bold=True, align="center")
        body_cell(ws, r, 2, topic, bold=True)
        # Assign terms as plain text with STFL Hind Siliguri (which natively supports Latin + Bengali in Excel)
        c = ws.cell(row=r, column=3)
        c.value = terms
        c.font = Font(name=BN, sz=10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        r += 1

    autofit_rows(ws, {"A": 14, "B": 28, "C": 105}, first_row=5, last_row=r - 1, min_h=26)
    ws.print_area = f"A1:C{r - 1}"
    ws.page_setup.orientation = "portrait"
    ws.page_setup.fitToWidth = 1
    return ws


# --------------------------------------------------------------------------- #
# workbook assembly
# --------------------------------------------------------------------------- #
def force_a4(ws):
    ps = ws.page_setup
    ps.paperSize = A4
    ps.fitToWidth = 1
    # A drawing sheet is one image on one page: keep the fit-to-one-page
    # that add_plan_sheet set, otherwise the image spills onto a second page.
    if ps.fitToHeight != 1:
        ps.fitToHeight = 0
    if ws.sheet_properties.pageSetUpPr is None:
        from openpyxl.worksheet.properties import PageSetupProperties
        ws.sheet_properties.pageSetUpPr = PageSetupProperties()
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    ws.print_options.horizontalCentered = True
    m = ws.page_margins
    m.left = m.right = 0.4
    m.top = m.bottom = 0.55
    m.header = m.footer = 0.3

    ws.oddHeader.left.text = (
        f"{NAME_EN} · {HEADER_TAG}"
    )
    ws.oddHeader.left.size = 8
    ws.oddHeader.left.color = "806D81"
    ws.oddHeader.center.text = None
    ws.oddHeader.right.text = PKG_ID
    ws.oddHeader.right.size = 8
    ws.oddHeader.right.color = "806D81"

    ws.oddFooter.center.text = f"{PKG_ID} · {NAME_EN}"
    ws.oddFooter.center.size = 8
    ws.oddFooter.center.color = "806D81"
    ws.oddFooter.right.text = "Page &P of &N"
    ws.oddFooter.right.size = 8
    ws.oddFooter.right.color = "806D81"

    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0


def build_workbook() -> Path:
    folder = BATCH / f"{PKG_ID}_{SLUG}"
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{PKG_ID}_{SLUG}.xlsx"

    wb = openpyxl.Workbook()
    build_summary(wb)
    build_terms(wb)
    build_fror(wb)
    build_models(wb)
    build_offer(wb)
    build_property(wb)
    build_submittals(wb)
    build_evaluation(wb)
    build_drawing_register(wb)
    build_reference(wb)
    build_draft_agreement(wb)

    # full-bleed landscape sheet carrying the supplied ground floor plan
    add_plan_sheet(
        wb, "STFL-0004-DR-01",
        "STFL-0004-DR-01 — Ground Floor Plan (Existing) · Sukur Mohammad "
        "House, East Ullon Road, West Rampura, Dhaka-1217",
        "Plot 36 ft × 47 ft · 1,692 sq ft · built-up 1,914 sq ft · usable 1,278 "
        "sq ft · scale 1:100",
        PLAN,
    )

    for name in wb.sheetnames:
        force_a4(wb[name])

    wb.properties.title = f"{PKG_ID} — {NAME_EN}"
    wb.properties.subject = NAME_EN
    wb.properties.creator = "SohaelTasneem Foundation / STFL"
    wb.properties.keywords = (
        f"{PKG_ID}, {NAME_EN}, GrihostiOS, RFQ, rental agency, "
        "first right of refusal, land with house"
    )
    wb.properties.category = "RFQ"
    wb.properties.description = (
        f"{PKG_ID} — {NAME_EN}. Exclusive rental agency "
        "appointment over STFL House, Dhaka (land with house), with a "
        "mandatory First Right of Refusal condition. A4 print-ready."
    )

    wb.save(out)
    wb.close()
    print(f"  xlsx  {out.name}  ({out.stat().st_size:,} bytes)")
    return out


def export_pdf() -> Path:
    import win32com.client as win32

    folder = BATCH / f"{PKG_ID}_{SLUG}"
    xlsx = folder / f"{PKG_ID}_{SLUG}.xlsx"
    pdf = folder / f"{PKG_ID}_{SLUG}.pdf"

    excel = win32.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    try:
        wb = excel.Workbooks.Open(str(xlsx), UpdateLinks=0, ReadOnly=False)
        try:
            for ws in wb.Worksheets:
                ps = ws.PageSetup
                ps.PaperSize = 9
                ps.Zoom = False
                ps.FitToPagesWide = 1
                # A drawing sheet is one image on one page; every other
                # sheet flows over as many pages as it needs.
                ps.FitToPagesTall = 1 if ws.Name.startswith("STFL-") else False
                ps.CenterFooter = f"{PKG_ID} · {NAME_EN}"
                ps.RightFooter = "Page &P of &N"
            wb.Save()
            wb.ExportAsFixedFormat(0, str(pdf))
        finally:
            wb.Close(SaveChanges=False)
    finally:
        excel.Quit()
    print(f"  pdf   {pdf.name}  ({pdf.stat().st_size:,} bytes)")
    return pdf


def zip_package() -> Path:
    folder = BATCH / f"{PKG_ID}_{SLUG}"
    zpath = BATCH / f"{PKG_ID}_{SLUG}.zip"
    if zpath.exists():
        zpath.unlink()
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED,
                         compresslevel=9) as z:
        for f in sorted(folder.iterdir()):
            if f.is_file():
                z.write(f, arcname=f"{folder.name}/{f.name}")
    print(f"  zip   {zpath.name}  ({zpath.stat().st_size:,} bytes)")
    return zpath


def main():
    BATCH.mkdir(parents=True, exist_ok=True)
    print(f"[1/3] {PKG_ID} — {NAME_EN}")
    build_workbook()
    export_pdf()
    zip_package()
    print("\nDone.")


if __name__ == "__main__":
    main()
