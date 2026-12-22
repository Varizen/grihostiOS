"""apply_bangla_typography.py

Update all Bangla text in tobepublished packages:
- All Bangla headings: STFL Hind Siliguri (Bold / Medium as appropriate)
- All Bangla body text: STFL Baloo Da 2 (Regular / Bold as appropriate)
- Calculate and adjust row heights so that multi-line Bangla text does not clip
  and has correct line spacing.
- Re-export PDFs via Excel COM (forcing A4 paperSize=9 on all sheets).
- Rebuild the .zip archives.
"""

from __future__ import annotations

import math
import shutil
import sys
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent / "tobepublished"

BANGLA_MULT = 1.9

# Font families registered in the system for STFL
FONT_HEADING_REG = "STFL Hind Siliguri"
FONT_HEADING_BOLD = "STFL Hind Siliguri Bold"

FONT_BODY_REG = "STFL Baloo Da 2"
FONT_BODY_BOLD = "STFL Baloo Da 2 Bold"


def has_bangla(val: object) -> bool:
    if val is None:
        return False
    return any("\u0980" <= ch <= "\u09ff" for ch in str(val))


def is_heading_cell(cell, sname: str) -> bool:
    """Classify whether a cell functions as a heading/band/header or as body."""
    # Row 1 is always title band, Row 4 is typically table column headers
    if cell.row in (1, 4):
        return True
    
    # Summary subtitle row in top banner
    if cell.row == 2 and cell.column == 1:
        return True

    # Any cell with fill (plum band, section band, header fill, total row)
    if cell.fill and cell.fill.fill_type:
        return True

    # Explicitly large font size
    sz = cell.font.sz if cell.font else 11.0
    if sz >= 12.0:
        return True

    # Explicitly bold font
    if cell.font and cell.font.b:
        return True

    # Existing font name indicates heading/bold/medium
    fn = cell.font.name if cell.font else ""
    if any(w in fn for w in ["Bold", "SemiBold", "Medium"]):
        return True

    return False


def _eff_len(part: str) -> float:
    return sum(BANGLA_MULT if "\u0980" <= ch <= "\u09ff" else 1.0 for ch in part)


def _line_count(text: object, width: float, sz: float) -> int:
    """Estimate wrapped line count using greedy word wrap."""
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
            while cur > cpl:
                lines += 1
                cur -= cpl
        total += lines
    return max(1, total)


def recalculate_row_spacing(ws):
    """Adjust row heights correctly for sheets containing text, respecting merged cells."""
    # Skip image-only sheets (e.g. A3 drawings)
    if ws.max_row <= 2 and ws.max_column <= 2 and getattr(ws, "_images", None):
        return

    # Gather column widths
    widths: dict[str, float] = {}
    for c in range(1, max(ws.max_column + 1, 10)):
        col_letter = get_column_letter(c)
        cd = ws.column_dimensions.get(col_letter)
        w = cd.width if cd and cd.width else 10.0
        widths[col_letter] = w

    # Map merged cells
    merged: dict[tuple[int, int], float | None] = {}
    multi_row: set[tuple[int, int]] = set()

    for rng in ws.merged_cells.ranges:
        if rng.min_row == rng.max_row:
            span = sum(widths.get(get_column_letter(c), 10.0) for c in range(rng.min_col, rng.max_col + 1))
            merged[(rng.min_row, rng.min_col)] = span
            for c in range(rng.min_col + 1, rng.max_col + 1):
                merged[(rng.min_row, c)] = None
        else:
            for rr in range(rng.min_row, rng.max_row + 1):
                for cc in range(rng.min_col, rng.max_col + 1):
                    multi_row.add((rr, cc))

    for r in range(1, ws.max_row + 1):
        # Don't touch title rows if already set
        cur_h = ws.row_dimensions[r].height
        if r == 1 and cur_h and cur_h >= 45.0:
            continue
        if r == 2 and cur_h and cur_h >= 32.0:
            continue
        if r == 3 and (cur_h is not None and cur_h <= 18.0):
            # Spacer row
            continue

        need = 22.0
        has_content = False

        for c in range(1, ws.max_column + 1):
            col_letter = get_column_letter(c)
            key = (r, c)
            if key in multi_row:
                continue
            if key in merged:
                if merged[key] is None:
                    continue
                w = merged[key]
            else:
                w = widths.get(col_letter, 10.0)

            cell = ws.cell(row=r, column=c)
            val = cell.value
            if val is None or str(val).strip() == "":
                continue

            has_content = True
            sz = (cell.font.sz or 11.0) if cell.font else 11.0
            lines = _line_count(val, w, sz)
            has_bn = has_bangla(val)
            factor = 1.55 if has_bn else 1.32
            pad = 8.0 if has_bn else 6.0
            calc_h = lines * float(sz) * factor + pad
            need = max(need, calc_h)

        if has_content:
            if cur_h is None:
                ws.row_dimensions[r].height = round(need, 1)
            else:
                ws.row_dimensions[r].height = round(max(cur_h, need), 1)


def process_workbook(xlsx_path: Path):
    print(f"\nProcessing workbook: {xlsx_path.name}")
    wb = openpyxl.load_workbook(xlsx_path, data_only=False)

    heading_count = 0
    body_count = 0

    for sname in wb.sheetnames:
        ws = wb[sname]
        sheet_has_bn = False

        for row in ws.iter_rows(values_only=False):
            for cell in row:
                val = cell.value
                if not val:
                    continue
                if not has_bangla(val):
                    continue

                sheet_has_bn = True
                orig_font = cell.font or Font()
                is_head = is_heading_cell(cell, sname)

                # Heading -> Siliguri
                # Body -> Baloo Da 2
                if is_head:
                    target_font_name = FONT_HEADING_BOLD if (orig_font.b or "Bold" in (orig_font.name or "")) else FONT_HEADING_REG
                    heading_count += 1
                else:
                    target_font_name = FONT_BODY_BOLD if (orig_font.b or "Bold" in (orig_font.name or "")) else FONT_BODY_REG
                    body_count += 1

                new_font = Font(
                    name=target_font_name,
                    size=orig_font.sz or 11.0,
                    bold=orig_font.b if is_head else False, # STFL Baloo Da 2 has weight in family name or can keep b
                    italic=orig_font.i,
                    color=orig_font.color,
                    vertAlign=orig_font.vertAlign,
                    underline=orig_font.underline,
                    strike=orig_font.strike,
                )
                cell.font = new_font

        # Adjust row spacing on sheets containing Bangla
        if sheet_has_bn:
            recalculate_row_spacing(ws)

    wb.save(xlsx_path)
    wb.close()
    print(f"  -> Updated {heading_count} Bangla headings (STFL Hind Siliguri) and {body_count} Bangla bodies (STFL Baloo Da 2)")


def export_pdf(xlsx: Path, pdf: Path) -> None:
    """Re-export the workbook to PDF through Excel COM."""
    import win32com.client as win32

    excel = win32.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    try:
        wb = excel.Workbooks.Open(str(xlsx), UpdateLinks=0, ReadOnly=False)
        try:
            for ws in wb.Worksheets:
                ps = ws.PageSetup
                ps.PaperSize = 9          # xlPaperA4
                ps.Zoom = False
                ps.FitToPagesWide = 1
                ps.FitToPagesTall = False
            wb.Save()
            wb.ExportAsFixedFormat(0, str(pdf))
        finally:
            wb.Close(SaveChanges=False)
    finally:
        excel.Quit()
    print(f"  -> Exported PDF: {pdf.name} ({pdf.stat().st_size:,} bytes)")


def zip_package(folder: Path, zpath: Path) -> None:
    if zpath.exists():
        zpath.unlink()
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in folder.iterdir():
            if p.is_file():
                zf.write(p, arcname=p.name)
    print(f"  -> Rebuilt ZIP: {zpath.name} ({zpath.stat().st_size:,} bytes)")


def main():
    print("=== Applying Bangla Typography (Siliguri Headings, Baloo Da 2 Body) ===")
    for pkg_dir in sorted(ROOT.glob("STFL-PRJ-*")):
        if not pkg_dir.is_dir():
            continue

        xlsx = next(pkg_dir.glob("*.xlsx"))
        pdf = pkg_dir / f"{pkg_dir.name}.pdf"
        zip_path = ROOT / f"{pkg_dir.name}.zip"

        process_workbook(xlsx)
        export_pdf(xlsx, pdf)
        zip_package(pkg_dir, zip_path)

    print("\n=== ALL PACKAGES COMPLETED SUCCESSFULLY ===")


if __name__ == "__main__":
    main()
