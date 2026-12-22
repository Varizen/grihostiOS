"""Generate Android launcher icons and splash emblem from the brand assets.

Run from the repository root:
    python android/tools/make_icons.py

Outputs:
    android/app/src/main/res/mipmap-*/ic_launcher.png
    android/app/src/main/res/mipmap-*/ic_launcher_round.png
    android/app/src/main/res/drawable-nodpi/ic_launcher_foreground.png
    android/app/src/main/res/drawable-nodpi/splash_emblem.png
"""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "android" / "app" / "src" / "main" / "res"
EMBLEM = ROOT / "assets" / "brand" / "grihosti-emblem-clean.png"

PLUM = (0x3B, 0x1E, 0x3F, 255)
PLUM_DEEP = (0x2C, 0x14, 0x30, 255)
GREEN = (0x15, 0x80, 0x3D, 255)

DENSITIES = {
    "mdpi": 48,
    "hdpi": 72,
    "xhdpi": 96,
    "xxhdpi": 144,
    "xxxhdpi": 192,
}


def load_emblem() -> Image.Image:
    im = Image.open(EMBLEM).convert("RGBA")
    # Trim the transparent margin so the mark fills its box predictably.
    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    return im


def fit(im: Image.Image, box: int) -> Image.Image:
    """Scale im to fit inside a box x box square, preserving aspect ratio."""
    w, h = im.size
    scale = min(box / w, box / h)
    return im.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.LANCZOS)


def rounded_mask(size: int, radius: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=radius, fill=255)
    return mask


def circle_mask(size: int) -> Image.Image:
    mask = Image.new("L", (size, size), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse((0, 0, size - 1, size - 1), fill=255)
    return mask


def make_legacy_icon(emblem: Image.Image, size: int, round_icon: bool) -> Image.Image:
    """Plum tile with the emblem centred, masked to a squircle or circle."""
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    # Subtle vertical gradient from plum to plum-deep.
    grad = Image.new("RGBA", (size, size), PLUM)
    gd = ImageDraw.Draw(grad)
    for y in range(size):
        t = y / max(1, size - 1)
        r = round(PLUM[0] * (1 - t) + PLUM_DEEP[0] * t)
        g = round(PLUM[1] * (1 - t) + PLUM_DEEP[1] * t)
        b = round(PLUM[2] * (1 - t) + PLUM_DEEP[2] * t)
        gd.line((0, y, size, y), fill=(r, g, b, 255))
    canvas.paste(grad, (0, 0))

    mark = fit(emblem, round(size * 0.68))
    mx = (size - mark.width) // 2
    my = (size - mark.height) // 2
    canvas.alpha_composite(mark, (mx, my))

    mask = circle_mask(size) if round_icon else rounded_mask(size, round(size * 0.22))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(canvas, (0, 0), mask)
    return out


def make_adaptive_foreground(emblem: Image.Image) -> Image.Image:
    """108dp adaptive-icon foreground at xxxhdpi (432px).

    The safe zone is the central 66dp (264px); the emblem sits inside it.
    """
    size = 432
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mark = fit(emblem, round(size * 0.56))
    canvas.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return canvas


def make_splash_emblem(emblem: Image.Image) -> Image.Image:
    size = 288
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    mark = fit(emblem, round(size * 0.86))
    canvas.alpha_composite(mark, ((size - mark.width) // 2, (size - mark.height) // 2))
    return canvas


def main() -> None:
    emblem = load_emblem()

    for density, size in DENSITIES.items():
        folder = RES / f"mipmap-{density}"
        folder.mkdir(parents=True, exist_ok=True)
        make_legacy_icon(emblem, size, round_icon=False).save(folder / "ic_launcher.png")
        make_legacy_icon(emblem, size, round_icon=True).save(folder / "ic_launcher_round.png")
        print(f"mipmap-{density}: {size}px")

    nodpi = RES / "drawable-nodpi"
    nodpi.mkdir(parents=True, exist_ok=True)
    make_adaptive_foreground(emblem).save(nodpi / "ic_launcher_foreground.png")
    make_splash_emblem(emblem).save(nodpi / "splash_emblem.png")
    print("drawable-nodpi: foreground + splash emblem")


if __name__ == "__main__":
    main()
