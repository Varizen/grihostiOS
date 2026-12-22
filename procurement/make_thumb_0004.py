"""Render the cover thumbnail for STFL-PRJ-2026-0004 (page 1 = RFQ Summary)."""
import sys
from pathlib import Path

import pymupdf
from PIL import Image

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BATCH = Path(r"C:\Users\ShoebTahseen\Downloads\RFQ_Batch_3_Packages")
REPO = Path(r"C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\projects\grihostiOS-github")
OUT = REPO / "assets" / "rfq"
OUT.mkdir(parents=True, exist_ok=True)

PID = "STFL-PRJ-2026-0004"
TARGET_W = 420
SCALE = 2
WEBP_QUALITY = 82

pdf = next((BATCH / f"{PID}_GrihostiOS_Residential_Rental_Agentship_1278_SQFT").glob("*.pdf"))
doc = pymupdf.open(pdf)
page = doc[0]
zoom = TARGET_W * SCALE / page.rect.width
pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
doc.close()

final = img.resize(
    (TARGET_W, round(img.height * TARGET_W / img.width)),
    Image.LANCZOS,
)
# -2 suffix: /assets/* is served immutable for a year, so a rebuilt cover has
# to land on a new filename or the edge keeps returning the old title band.
out = OUT / f"{PID}-2.webp"
final.save(out, "WEBP", quality=WEBP_QUALITY, method=6)
print(f"{PID}: page 1 -> {final.width}x{final.height} px  "
      f"{out.stat().st_size:,} bytes")
