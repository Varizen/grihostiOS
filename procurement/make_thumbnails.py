"""Render a small cover thumbnail for each RFQ package.

Output: assets/rfq/<ID>.webp  (served from the site root, so the gate page
can show it next to the download button).

The cover page differs per package:
  * Purbachal / Mawna — page 1 IS the RFQ Summary.
  * Storefront Ullon Road — page 1 is the Terms & Conditions table, so we use
    page 20, which carries the "Preliminary BOQ & Dhaka Budget Estimate"
    banner and the project input table.

Run: python make_thumbnails.py
"""
from pathlib import Path

import pymupdf
from PIL import Image

BATCH = Path(r"C:\Users\ShoebTahseen\Downloads\RFQ_Batch_3_Packages")
REPO = Path(r"C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\projects\grihostiOS-github")
OUT = REPO / "assets" / "rfq"
OUT.mkdir(parents=True, exist_ok=True)

# (project id, display name, 1-based PDF page to use as the cover)
PACKAGES = [
    ("STFL-PRJ-2026-0001", "Storefront Ullon Road 828 SQFT", 20),
    ("STFL-PRJ-2026-0002", "Kit House Purbachal 160 SQFT", 1),
    ("STFL-PRJ-2026-0003", "Flatpack Offgrid Mawna 160 SQFT", 1),
]

TARGET_W = 420          # final thumbnail width in px
SCALE = 2               # render at 2x, downsample for crisp text
WEBP_QUALITY = 82

for pid, name, page_no in PACKAGES:
    pdfs = list(BATCH.glob(f"{pid}_*/*.pdf"))
    if not pdfs:
        print(f"  MISSING pdf for {pid}")
        continue
    pdf = pdfs[0]

    doc = pymupdf.open(pdf)
    page = doc[page_no - 1]
    zoom = TARGET_W * SCALE / page.rect.width
    pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    doc.close()

    # downsample to the final size — the 2x render keeps the text sharp
    final = img.resize(
        (TARGET_W, round(img.height * TARGET_W / img.width)),
        Image.LANCZOS,
    )
    out = OUT / f"{pid}.webp"
    final.save(out, "WEBP", quality=WEBP_QUALITY, method=6)
    print(f"{pid}: page {page_no} -> {final.width}x{final.height} px  "
          f"{out.stat().st_size:,} bytes")

# drop the old PNGs if they are still around
for old in OUT.glob("*.png"):
    old.unlink()
    print("removed", old.name)

print("\nWritten to", OUT)
