"""draw_engine.py — PIL drawing engine for গৃহস্থী ওএস A3 drawing sheets.

Everything is authored in a 2480 x 1753 "sheet unit" space (A3 landscape at
150 dpi) and rendered at SS x supersample, then downsampled with LANCZOS so
the lines come out anti-aliased.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTS = Path.home() / "AppData/Local/Microsoft/Windows/Fonts"

# --- brand palette (গৃহস্থী ওএস tokens) ------------------------------------- #
PLUM = (59, 30, 63)
AMBER = (180, 83, 9)
LEAF = (0, 117, 58)
PAPER = (250, 250, 247)
BAND = (240, 239, 238)
SECT = (240, 227, 214)
MUTED = (128, 109, 129)
RULE = (219, 215, 218)
WHITE = (255, 255, 255)
INK = (42, 33, 28)

_FONT_FILES = {
    "en": "STFL-Inter-Regular.ttf",
    "enm": "STFL-Inter-Medium.ttf",
    "enb": "STFL-Inter-Bold.ttf",
    "bn": "STFL-BalooDa2-Regular.ttf",
    "bnb": "STFL-BalooDa2-Bold.ttf",
}

_font_cache: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def font(key: str, size: int) -> ImageFont.FreeTypeFont:
    """Load a brand font at `size` sheet-units (already supersampled)."""
    k = (key, size)
    if k not in _font_cache:
        _font_cache[k] = ImageFont.truetype(
            str(FONTS / _FONT_FILES[key]), size)
    return _font_cache[k]


SHEET_W, SHEET_H = 2480, 1753
SS = 2                                   # supersample factor

# --- sheet furniture geometry (sheet units) -------------------------------- #
M_OUT = 40                               # outer frame
M_IN = 56                                # inner frame
TB_W, TB_H = 900, 252                    # title block
TB_HEAD = 78                             # plum header band height

# --- the building (millimetres) -------------------------------------------- #
# 40 ft High Cube container, raised on RC pedestals.
C_L, C_D, C_H = 12192, 2438, 2896        # container external L x D x H
ELEV = 1000                              # top of pedestal above FGL
PED = 400                                # pedestal square
PED_DEPTH = 900                          # below grade
N_PED = 6                                # 6 pedestals, 3 per long side
BEAM_W, BEAM_D = 300, 400                # ground beam
ROOF_OVER = 150                          # roof overhang
STAIR_RISE = 167                         # 6 risers to 1000
STAIR_GO = 280
DOOR_W, DOOR_H = 900, 2000
WIN_W, WIN_H = 1200, 1000


class Sheet:
    """One A3 drawing sheet with the গৃহস্থী ওএস title block."""

    def __init__(self, drawing_no: str, title: str, subtitle: str, *,
                 scale: str = "1:50 @ A3", units: str = "MILLIMETRES",
                 project: str = "STFL-PRJ-2026-0001 · STFL-CC-0005 · FND-007",
                 north: bool = True, show_tb: bool = True):
        self.drawing_no = drawing_no
        self.title = title
        self.subtitle = subtitle
        self.scale_txt = scale
        self.units = units
        self.project = project

        self.W, self.H = SHEET_W * SS, SHEET_H * SS
        self.im = Image.new("RGB", (self.W, self.H), PAPER)
        self.d = ImageDraw.Draw(self.im)

        self.show_tb = show_tb
        self.frame()
        if north:
            self.north(150, 150)
        self.header()

    # --- coordinate helpers ------------------------------------------------ #
    @staticmethod
    def _s(v):
        return int(round(v * SS))

    # --- primitives -------------------------------------------------------- #
    def line(self, x1, y1, x2, y2, *, color=PLUM, width=1.6):
        self.d.line([self._s(x1), self._s(y1), self._s(x2), self._s(y2)],
                    fill=color, width=max(1, self._s(width)))

    def dashed(self, x1, y1, x2, y2, *, color=PLUM, width=1.6,
               dash=14, gap=10):
        import math
        dx, dy = x2 - x1, y2 - y1
        length = math.hypot(dx, dy)
        if length == 0:
            return
        ux, uy = dx / length, dy / length
        pos = 0.0
        while pos < length:
            end = min(pos + dash, length)
            self.line(x1 + ux * pos, y1 + uy * pos,
                      x1 + ux * end, y1 + uy * end, color=color, width=width)
            pos += dash + gap

    def rect(self, x1, y1, x2, y2, *, outline=PLUM, width=1.6, fill=None):
        x1, x2 = min(x1, x2), max(x1, x2)
        y1, y2 = min(y1, y2), max(y1, y2)
        box = [self._s(x1), self._s(y1), self._s(x2), self._s(y2)]
        if fill is not None:
            self.d.rectangle(box, fill=fill)
        if outline is not None and width:
            self.d.rectangle(box, outline=outline,
                             width=max(1, self._s(width)))

    def dashed_rect(self, x1, y1, x2, y2, *, color=PLUM, width=1.2,
                    dash=16, gap=12):
        """A dashed rectangle — four dashed sides, not a diagonal."""
        x1, x2 = min(x1, x2), max(x1, x2)
        y1, y2 = min(y1, y2), max(y1, y2)
        self.dashed(x1, y1, x2, y1, color=color, width=width, dash=dash,
                    gap=gap)
        self.dashed(x2, y1, x2, y2, color=color, width=width, dash=dash,
                    gap=gap)
        self.dashed(x2, y2, x1, y2, color=color, width=width, dash=dash,
                    gap=gap)
        self.dashed(x1, y2, x1, y1, color=color, width=width, dash=dash,
                    gap=gap)

    def poly(self, pts, *, outline=PLUM, width=1.6, fill=None, closed=True):
        pp = [(self._s(x), self._s(y)) for x, y in pts]
        if fill is not None:
            self.d.polygon(pp, fill=fill)
        if outline is not None and width:
            seq = pp + [pp[0]] if closed else pp
            self.d.line(seq, fill=outline, width=max(1, self._s(width)))

    def circle(self, cx, cy, r, *, outline=PLUM, width=1.6, fill=None):
        box = [self._s(cx - r), self._s(cy - r),
               self._s(cx + r), self._s(cy + r)]
        if fill is not None:
            self.d.ellipse(box, fill=fill)
        if outline is not None and width:
            self.d.ellipse(box, outline=outline, width=max(1, self._s(width)))

    def arc(self, cx, cy, r, a0, a1, *, color=PLUM, width=1.6):
        box = [self._s(cx - r), self._s(cy - r),
               self._s(cx + r), self._s(cy + r)]
        self.d.arc(box, a0, a1, fill=color, width=max(1, self._s(width)))

    def text(self, x, y, s, *, f="en", size=16, color=PLUM, anchor="la"):
        self.d.text((self._s(x), self._s(y)), str(s), fill=color,
                    font=font(f, self._s(size)), anchor=anchor)

    def twidth(self, s, *, f="en", size=16):
        return self.d.textlength(str(s), font=font(f, self._s(size))) / SS

    # --- sheet furniture --------------------------------------------------- #
    def frame(self):
        self.rect(M_OUT, M_OUT, SHEET_W - M_OUT, SHEET_H - M_OUT,
                  outline=PLUM, width=1.2)
        self.rect(M_IN, M_IN, SHEET_W - M_IN, SHEET_H - M_IN,
                  outline=PLUM, width=3.0)

    def north(self, cx, cy):
        self.poly([(cx, cy - 46), (cx - 17, cy + 14), (cx, cy + 2),
                   (cx + 17, cy + 14)], fill=PLUM, outline=PLUM, width=1)
        self.text(cx, cy + 26, "N", f="enb", size=18, color=PLUM,
                  anchor="ma")

    def header(self):
        rx = SHEET_W - M_IN - 24
        self.text(rx, 92, self.drawing_no, f="enb", size=32, color=PLUM,
                  anchor="ra")
        self.text(rx, 138, self.subtitle, f="en", size=15, color=MUTED,
                  anchor="ra")

    def titleblock(self):
        x2 = SHEET_W - M_IN
        y2 = SHEET_H - M_IN
        x1, y1 = x2 - TB_W, y2 - TB_H

        self.d.rectangle([self._s(x1), self._s(y1),
                          self._s(x2), self._s(y2)], fill=WHITE)
        # plum header band
        self.d.rectangle([self._s(x1), self._s(y1),
                          self._s(x2), self._s(y1 + TB_HEAD)], fill=PLUM)
        self.text(x1 + 26, y1 + 14, "গৃহস্থী ওএস", f="bnb", size=30,
                  color=WHITE)
        self.text(x1 + 26, y1 + 52, "ELEVATED MODULAR CONTAINER HOME",
                  f="en", size=14, color=(210, 200, 210))

        rows = [("TITLE", self.title), ("DRAWING No.", self.drawing_no),
                ("SCALE", self.scale_txt), ("UNITS", self.units),
                ("PROJECT", self.project)]
        rh = (TB_H - TB_HEAD) / len(rows)
        for i, (k, v) in enumerate(rows):
            ry = y1 + TB_HEAD + i * rh
            if i:
                self.line(x1, ry, x2, ry, color=RULE, width=1.0)
            self.text(x1 + 26, ry + rh / 2, k, f="en", size=13,
                      color=MUTED, anchor="lm")
            self.text(x1 + 200, ry + rh / 2, v, f="enm", size=15,
                      color=PLUM, anchor="lm")
        self.rect(x1, y1, x2, y2, outline=PLUM, width=2.4)

    # --- annotation -------------------------------------------------------- #
    def dim_h(self, x1, x2, y, label, *, ext_from=None, color=AMBER,
              size=14, tick=9):
        """Horizontal dimension line with 45-degree ticks and a label."""
        self.line(x1, y, x2, y, color=color, width=1.2)
        for x in (x1, x2):
            self.line(x - tick, y + tick, x + tick, y - tick,
                      color=color, width=1.2)
            if ext_from is not None:
                self.dashed(x, y, x, ext_from, color=color, width=1.0,
                            dash=8, gap=6)
        self.text((x1 + x2) / 2, y - 8, label, f="enm", size=size,
                  color=color, anchor="md")

    def dim_v(self, y1, y2, x, label, *, ext_from=None, color=AMBER,
              size=14, tick=9):
        self.line(x, y1, x, y2, color=color, width=1.2)
        for y in (y1, y2):
            self.line(x - tick, y + tick, x + tick, y - tick,
                      color=color, width=1.2)
            if ext_from is not None:
                self.dashed(x, y, ext_from, y, color=color, width=1.0,
                            dash=8, gap=6)
        self.text(x + 10, (y1 + y2) / 2, label, f="enm", size=size,
                  color=color, anchor="lm")

    def notes(self, x, y, items, *, heading="NOTES", size=13,
              line_h=26, width=760, color=MUTED):
        self.text(x, y, heading, f="enb", size=16, color=PLUM)
        yy = y + 34
        for i, item in enumerate(items, start=1):
            prefix = f"{i}. "
            self.text(x, yy, prefix, f="en", size=size, color=color)
            px = x + self.twidth(prefix, f="en", size=size)
            yy = self._wrapped(px, yy, item, width - (px - x), size,
                               color) + line_h
        return yy

    def _wrapped(self, x, y, text, max_w, size, color):
        words = str(text).split()
        line = ""
        yy = y
        for w in words:
            trial = f"{line} {w}".strip()
            if self.twidth(trial, f="en", size=size) <= max_w or not line:
                line = trial
            else:
                self.text(x, yy, line, f="en", size=size, color=color)
                yy += size * 1.55
                line = w
        if line:
            self.text(x, yy, line, f="en", size=size, color=color)
        return yy

    def legend(self, x, y, items, *, heading="MATERIALS LEGEND", swatch=22):
        self.text(x, y, heading, f="enb", size=16, color=PLUM)
        yy = y + 34
        for label, fill in items:
            self.d.rectangle([self._s(x), self._s(yy),
                              self._s(x + swatch), self._s(yy + swatch)],
                             fill=fill, outline=PLUM, width=1)
            self.text(x + swatch + 16, yy + swatch / 2, label, f="en",
                      size=14, color=INK, anchor="lm")
            yy += swatch + 16
        return yy

    def table(self, x, y, headers, rows, widths, *, row_h=30, head_h=34,
              size=13):
        """Plum-headed table with alternating #F0EFEE banding."""
        total = sum(widths)
        self.d.rectangle([self._s(x), self._s(y),
                          self._s(x + total), self._s(y + head_h)], fill=PLUM)
        cx = x
        for h, w in zip(headers, widths):
            self.text(cx + 12, y + head_h / 2, h, f="enb", size=size,
                      color=WHITE, anchor="lm")
            cx += w
        yy = y + head_h
        for i, row in enumerate(rows):
            if i % 2 == 0:
                self.d.rectangle([self._s(x), self._s(yy),
                                  self._s(x + total), self._s(yy + row_h)],
                                 fill=BAND)
            cx = x
            for v, w in zip(row, widths):
                self.text(cx + 12, yy + row_h / 2, v, f="en", size=size,
                          color=INK, anchor="lm")
                cx += w
            yy += row_h
        self.rect(x, y, x + total, yy, outline=RULE, width=1.0)
        return yy

    # --- output ------------------------------------------------------------ #
    def save(self, path: Path, *, crop_to_content: bool = False):
        if self.show_tb:
            self.titleblock()          # drawn last so it always sits on top
        out = self.im.resize((SHEET_W, SHEET_H), Image.LANCZOS)
        out.save(path)
        return path
