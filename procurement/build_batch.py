"""build_batch.py — make three RFQ packages, each in its own folder.

For each package:
  * copy the source workbook to a uniquely-named .xlsx
  * put the unique project name + project ID into the workbook
    (title cell A1, subtitle A2, core properties)
  * force A4 on EVERY sheet, fit-to-page, print area, header/footer
  * export the matching .pdf from Excel (A4)
  * zip the folder

Output: C:\\Users\\ShoebTahseen\\Downloads\\RFQ_Batch_3_Packages\\
"""
from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment

DOWNLOADS = Path(r"C:\Users\ShoebTahseen\Downloads")
BATCH = DOWNLOADS / "RFQ_Batch_3_Packages"
PDF_OUT = BATCH / "_pdf"

A4 = 9                      # openpyxl / Excel paperSize code for A4

PACKAGES = [
    {
        "id": "STFL-PRJ-2026-0001",
        "slug": "Storefront_Ullon_Road_828_SQFT",
        "name_en": "Storefront Ullon Road 828 SQFT",
        "name_bn": "উলন রোড স্টোরফ্রন্ট ৮২৮ বর্গফুট",
        "src": ("173_Ullon_STFL_33x12_36x12_Two_Storey_828sqft_Preliminary_BOQ"
                "_Bangla_Version_grihostiOS_v3.xlsx"),
        "sheet": "Summary",
        "title_en": "Storefront Ullon Road 828 SQFT — Preliminary BOQ & Dhaka Budget Estimate",
        "title_bn": "উলন রোড স্টোরফ্রন্ট ৮২৮ বর্গফুট — প্রাথমিক কাজের হিসাব ও ঢাকার আনুমানিক বাজেট",
        "subtitle_tag": "173 Ullon · 828 sq ft two-storey steel-frame retail "
                        "· Dhaka",
        "header_tag": "Preliminary BOQ",
    },
    {
        "id": "STFL-PRJ-2026-0002",
        "slug": "Kit_House_Purbachal_160_SQFT",
        "name_en": "Kit House Purbachal 160 SQFT",
        "name_bn": "কিট হাউস পূর্বাচল ১৬০ বর্গফুট",
        "src": "RFQ_Site_A_Elevated_Modular_Container_Home.xlsx",
        "sheet": "RFQ Summary",
        "title_en": "Kit House Purbachal 160 SQFT — RFQ Summary",
        "title_bn": "কিট হাউস পূর্বাচল ১৬০ বর্গফুট — দরপত্রের সারসংক্ষেপ",
        "subtitle_tag": "Site A · Plot 013, Road 107B, Sector 10, "
                        "Purbachal New Town, Dhaka 1460",
        "header_tag": "RFQ Summary",
    },
    {
        "id": "STFL-PRJ-2026-0003",
        "slug": "Flatpack_Offgrid_Mawna_160_SQFT",
        "name_en": "Flatpack Offgrid Mawna 160 SQFT",
        "name_bn": "ফ্ল্যাটপ্যাক অফগ্রিড মাওনা ১৬০ বর্গফুট",
        "src": "RFQ_Site_B_Elevated_Modular_Container_Home.xlsx",
        "sheet": "RFQ Summary",
        "title_en": "Flatpack Offgrid Mawna 160 SQFT — RFQ Summary",
        "title_bn": "ফ্ল্যাটপ্যাক অফগ্রিড মাওনা ১৬০ বর্গফুট — দরপত্রের সারসংক্ষেপ",
        "subtitle_tag": "Site B · Barotopa Bazar, Mawna Union, Sreepur, "
                        "Gazipur · 100% off-grid",
        "header_tag": "RFQ Summary",
    },
]


def _lines(v) -> list[str]:
    return str(v or "").split("\n")


def inject_identity(ws, pkg):
    """Put the unique project name + ID into the title (A1) and subtitle (A2)."""
    old = _lines(ws["A1"].value)
    ws["A1"].value = f"{pkg['title_en']}\n{pkg['title_bn']}"

    old2 = _lines(ws["A2"].value)
    head = old2[0] if old2 else ""
    tail = old2[1] if len(old2) > 1 else ""
    ws["A2"].value = f"{pkg['id']} · {pkg['subtitle_tag']}\n{tail}"
    return old, old2


def force_a4(ws, pkg):
    """A4 on every sheet, fit to one page wide, print area, header/footer."""
    ps = ws.page_setup
    ps.paperSize = A4
    ps.fitToWidth = 1
    ps.fitToHeight = 0
    if ws.sheet_properties.pageSetUpPr is None:
        from openpyxl.worksheet.properties import PageSetupProperties
        ws.sheet_properties.pageSetUpPr = PageSetupProperties()
    ws.sheet_properties.pageSetUpPr.fitToPage = True

    # centre the block horizontally, keep a sane margin
    ws.print_options.horizontalCentered = True
    m = ws.page_margins
    m.left = m.right = 0.4
    m.top = m.bottom = 0.55
    m.header = m.footer = 0.3

    # header: replace the source header so no workbook leaks another
    # project's identity (every source carries the 173 Ullon header)
    tag = pkg.get("header_tag", "RFQ")
    ws.oddHeader.left.text = (
        f"grihostiOS · গৃহস্থীওএস · {pkg['name_en']} · {tag}"
    )
    ws.oddHeader.left.size = 8
    ws.oddHeader.left.color = "806D81"
    ws.oddHeader.center.text = None
    ws.oddHeader.right.text = pkg["id"]
    ws.oddHeader.right.size = 8
    ws.oddHeader.right.color = "806D81"

    # footer: project ID + name + page x of y (printable, traceable)
    ws.oddFooter.center.text = f"{pkg['id']} · {pkg['name_en']}"
    ws.oddFooter.center.size = 8
    ws.oddFooter.center.color = "806D81"
    ws.oddFooter.right.text = "Page &P of &N"
    ws.oddFooter.right.size = 8
    ws.oddFooter.right.color = "806D81"

    if not ws.print_area:
        ws.print_area = f"A1:{ws.calculate_dimension().split(':')[-1]}"


def build_workbook(pkg) -> Path:
    """Copy the source, inject identity, force A4, save with the new name."""
    src = DOWNLOADS / pkg["src"]
    if not src.exists():
        raise FileNotFoundError(src)

    folder = BATCH / f"{pkg['id']}_{pkg['slug']}"
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{pkg['id']}_{pkg['slug']}.xlsx"

    wb = openpyxl.load_workbook(src)
    inject_identity(wb[pkg["sheet"]], pkg)

    for name in wb.sheetnames:
        force_a4(wb[name], pkg)

    wb.properties.title = f"{pkg['id']} — {pkg['name_en']}"
    wb.properties.subject = pkg["name_en"]
    wb.properties.creator = "SohaelTasneem Foundation / STFL"
    wb.properties.keywords = (f"{pkg['id']}, {pkg['name_en']}, grihostiOS, "
                              f"RFQ, BOQ")
    wb.properties.category = "RFQ"
    wb.properties.description = (
        f"{pkg['id']} — {pkg['name_en']} ({pkg['name_bn']}). "
        f"A4 print-ready." 
    )

    wb.save(out)
    wb.close()
    print(f"  xlsx  {out.name}  ({out.stat().st_size:,} bytes)")
    return out


def export_pdf(pkg) -> Path:
    """Export the workbook to PDF via Excel COM, forcing A4 on every sheet.

    openpyxl sets paperSize=9 (A4), but Excel still falls back to the printer
    default (Letter) unless PageSetup is set again in COM before the export.
    """
    import win32com.client as win32

    folder = BATCH / f"{pkg['id']}_{pkg['slug']}"
    xlsx = folder / f"{pkg['id']}_{pkg['slug']}.xlsx"
    pdf = folder / f"{pkg['id']}_{pkg['slug']}.pdf"

    excel = win32.DispatchEx("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    try:
        wb = excel.Workbooks.Open(str(xlsx), UpdateLinks=0, ReadOnly=False)
        try:
            for ws in wb.Worksheets:
                ps = ws.PageSetup
                ps.PaperSize = 9              # xlPaperA4
                ps.Zoom = False
                ps.FitToPagesWide = 1
                ps.FitToPagesTall = False
                # footer carries the project ID, as in the xlsx
                ps.CenterFooter = f"{pkg['id']} · {pkg['name_en']}"
                ps.RightFooter = "Page &P of &N"
            wb.Save()                          # persist A4 so opening shows it
            wb.ExportAsFixedFormat(0, str(pdf))   # 0 = xlTypePDF
        finally:
            wb.Close(SaveChanges=False)
    finally:
        excel.Quit()
    print(f"  pdf   {pdf.name}  ({pdf.stat().st_size:,} bytes)")
    return pdf


def zip_package(pkg) -> Path:
    """Zip the package folder so it unpacks back to the same folder."""
    folder = BATCH / f"{pkg['id']}_{pkg['slug']}"
    zpath = BATCH / f"{pkg['id']}_{pkg['slug']}.zip"
    if zpath.exists():
        zpath.unlink()
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED,
                         compresslevel=9) as z:
        for f in sorted(folder.iterdir()):
            if f.is_file():
                z.write(f, arcname=f"{folder.name}/{f.name}")
    print(f"  zip   {zpath.name}  ({zpath.stat().st_size:,} bytes)")
    return zpath


def build():
    BATCH.mkdir(parents=True, exist_ok=True)
    PDF_OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for i, pkg in enumerate(PACKAGES, 1):
        print(f"\n[{i}/3] {pkg['id']} — {pkg['name_en']}")
        build_workbook(pkg)
        export_pdf(pkg)
        z = zip_package(pkg)
        made.append(z)
    print("\nDone. Zips:")
    for z in made:
        print("  ", z)
    return made


if __name__ == "__main__":
    build()
