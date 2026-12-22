"""Build the site logo assets from the original primary horizontal logo.

Source: C:\\Users\\ShoebTahseen\\Desktop\\grihostiOS_Primary_Horizontal_Logo_Preview.png
        1600x500 RGBA, transparent background, content bbox (206,40)-(1394,460).

Outputs (assets/brand/):
  grihostiOS-primary-horizontal.png       light mode — artwork untouched
  grihostiOS-primary-horizontal-dark.png  dark mode  — plum wordmark -> white

Why a dark variant: the wordmark is plum (#400040). On the dark theme the
header pill is rgba(18,11,22,.78), so plum-on-plum would be unreadable.
The emblem keeps its full colour in both; only the plum pixels are repainted.

Recolour rule: a pixel is "plum" when the green channel is the strict minimum
and the colour is saturated (max-min > 30). That catches #400040 / #400030
without touching the green (#008010), teal (#005060), orange (#F09000) or
white (#F0F0F0) parts of the artwork.
"""
from pathlib import Path

from PIL import Image

SRC = Path(r"C:\Users\ShoebTahseen\Desktop\grihostiOS_Primary_Horizontal_Logo_Preview.png")
OUT = Path(r"C:\Users\ShoebTahseen\Desktop\xmix\mbc\stfl\projects\grihostiOS-github\assets\brand")
OUT.mkdir(parents=True, exist_ok=True)

PAD = 12          # transparent margin kept around the artwork
WHITE = (255, 255, 255)


def is_plum(r, g, b):
    """True for the plum wordmark pixels, False for green/teal/orange/white."""
    mx, mn = max(r, g, b), min(r, g, b)
    if mx - mn <= 30:          # grey / white / near-neutral
        return False
    return g <= r and g <= b   # green channel is the minimum


def build():
    img = Image.open(SRC).convert("RGBA")
    bbox = img.getbbox()
    print("source:", img.size, "content bbox:", bbox)

    # trim the empty margins, keep a small pad
    x0, y0, x1, y1 = bbox
    x0 = max(0, x0 - PAD)
    y0 = max(0, y0 - PAD)
    x1 = min(img.width, x1 + PAD)
    y1 = min(img.height, y1 + PAD)
    trimmed = img.crop((x0, y0, x1, y1))
    print("trimmed:", trimmed.size)

    light = OUT / "grihostiOS-primary-horizontal.png"
    trimmed.save(light, "PNG", optimize=True)
    print(f"  {light.name:44} {trimmed.size}  {light.stat().st_size:,} B")

    # dark variant: repaint plum pixels white, keep everything else
    dark = trimmed.copy()
    px = dark.load()
    changed = 0
    for y in range(dark.height):
        for x in range(dark.width):
            r, g, b, a = px[x, y]
            if a > 0 and is_plum(r, g, b):
                px[x, y] = (WHITE[0], WHITE[1], WHITE[2], a)
                changed += 1
    dark_path = OUT / "grihostiOS-primary-horizontal-dark.png"
    dark.save(dark_path, "PNG", optimize=True)
    print(f"  {dark_path.name:44} {dark.size}  {dark_path.stat().st_size:,} B"
          f"  ({changed:,} plum px repainted)")

    # sanity: how much of the wordmark is still dark after the repaint?
    left = 0
    for y in range(0, dark.height, 2):
        for x in range(0, dark.width, 2):
            r, g, b, a = px[x, y]
            if a > 200 and max(r, g, b) < 90:
                left += 1
    print(f"  dark pixels remaining (sampled): {left}")


if __name__ == "__main__":
    build()
