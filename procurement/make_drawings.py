"""make_drawings.py — render the গৃহস্থী ওএস A3 drawing sheets as PNG.

Sheets produced:
  STFL-M-01  3D axonometric — shaded massing
  STFL-A-01  GA plan — ground level (pedestals, stair, openings)
  STFL-A-02  GA plan — roof (PV array, fall, outlets)
  STFL-A-03  Site services plan — 100% off-grid
  STFL-E-01  Front (south) elevation
  STFL-S-01  Transverse section A-A
  STFL-S-02  Longitudinal section B-B + pedestal detail
  STFL-D-01  Connection detail — container to pedestal, service riser

All dimensions are millimetres. Building: 40 ft High Cube container
(12192 x 2438 x 2896) raised 1000 on six RC pedestals, 100% off-grid.
"""
from __future__ import annotations

import math
from pathlib import Path

from draw_engine import (AMBER, BAND, INK, LEAF, MUTED, PAPER, PLUM, RULE,
                         SECT, WHITE, Sheet, C_D, C_H, C_L, DOOR_H, DOOR_W,
                         ELEV, M_IN, PED, PED_DEPTH, ROOF_OVER, SHEET_H,
                         SHEET_W, STAIR_GO, STAIR_RISE, WIN_H, WIN_W)

OUT = Path(r"C:\Users\ShoebTahseen\Downloads\DEMO_drawings")

L_WALL = 100                                   # assumed wall thickness
PED_X = (0, C_L / 2 - PED / 2, C_L - PED)      # 3 pedestals along the length
PED_Y = (0, C_D - PED)                         # 2 rows across the depth
Z0, Z1 = ELEV, ELEV + C_H                      # top of pedestal / top of shell
Z_TOP = Z1 + 150                               # top of roof overhang

# Sheet layout: the drawing occupies the upper band, and the legend / notes
# sit in a band below it. The title block owns the bottom-right corner.
FX1, FY1, FX2, FY2 = 170, 200, 2300, 1150     # drawing band
ANNO_Y = 1185                                 # top of the legend/notes band
LEG_X = 170                                   # legend left edge
NOTE_X = 1180                                 # notes left edge
NOTE_W = 660                                  # notes wrap width


def ped_positions():
    return [(px, py) for py in PED_Y for px in PED_X]


# --------------------------------------------------------------------------- #
# STFL-M-01 — 3D axonometric massing
# --------------------------------------------------------------------------- #
def axonometric_3d():
    sh = Sheet(
        "STFL-M-01",
        "AXONOMETRIC — 3D MASSING VIEW",
        "Raised container home · 40 ft High Cube · 100% off-grid",
        scale="NTS @ A3", units="MILLIMETRES",
    )

    ang = math.radians(30)
    ca, sa = math.cos(ang), math.sin(ang)

    def iso(x, y, z):
        return (x - y) * ca, (x + y) * sa - z

    S = 0.060
    # centre the model in the drawing band
    probe = [iso(x, y, z) for x in (0, C_L) for y in (0, C_D)
             for z in (0, Z_TOP)]
    xs = [p[0] for p in probe]
    ys = [p[1] for p in probe]
    OX = (FX1 + FX2) / 2 - (min(xs) + max(xs)) / 2 * S
    OY = (FY1 + FY2) / 2 - (min(ys) + max(ys)) / 2 * S

    def P(x, y, z):
        sx, sy = iso(x, y, z)
        return OX + sx * S, OY + sy * S

    # --- ground grid ------------------------------------------------------- #
    for i in range(-1, 10):
        gx = i * 1400
        sh.line(*P(gx, -1500, 0), *P(gx, C_D + 1500, 0),
                color=RULE, width=1.0)
    for j in range(-1, 4):
        gy = j * 1200
        sh.line(*P(-1500, gy, 0), *P(C_L + 1500, gy, 0),
                color=RULE, width=1.0)

    # --- shadow ------------------------------------------------------------ #
    sh.poly([P(-260, -260, 0), P(C_L + 260, -260, 0),
             P(C_L + 260, C_D + 420, 0), P(-260, C_D + 420, 0)],
            fill=(233, 229, 226), outline=None, width=0)

    # --- pedestals --------------------------------------------------------- #
    for (px, py) in ped_positions():
        sh.poly([P(px, py, ELEV), P(px + PED, py, ELEV),
                 P(px + PED, py + PED, ELEV), P(px, py + PED, ELEV)],
                fill=PLUM, outline=PLUM, width=1.2)
        sh.poly([P(px, py + PED, ELEV), P(px + PED, py + PED, ELEV),
                 P(px + PED, py + PED, 0), P(px, py + PED, 0)],
                fill=(48, 24, 52), outline=PLUM, width=1.0)
        sh.poly([P(px + PED, py, ELEV), P(px + PED, py + PED, ELEV),
                 P(px + PED, py + PED, 0), P(px + PED, py, 0)],
                fill=(30, 15, 33), outline=PLUM, width=1.0)

    # --- ground beams ------------------------------------------------------ #
    for py in (PED / 2 - 150, C_D - PED / 2 + 150):
        sh.line(*P(0, py, ELEV - 120), *P(C_L, py, ELEV - 120),
                color=PLUM, width=3.2)

    # --- container shell --------------------------------------------------- #
    def face(pts, fill, outline=PLUM, w=1.4):
        sh.poly(pts, fill=fill, outline=outline, width=w)

    face([P(0, C_D, Z0), P(C_L, C_D, Z0), P(C_L, C_D, Z1), P(0, C_D, Z1)],
         (74, 41, 80))
    face([P(C_L, 0, Z0), P(C_L, C_D, Z0), P(C_L, C_D, Z1), P(C_L, 0, Z1)],
         (42, 21, 45))
    face([P(0, 0, Z1), P(C_L, 0, Z1), P(C_L, C_D, Z1), P(0, C_D, Z1)],
         (92, 55, 98))

    # --- roof overhang ----------------------------------------------------- #
    o = ROOF_OVER
    face([P(-o, -o, Z_TOP), P(C_L + o, -o, Z_TOP),
          P(C_L + o, C_D + o, Z_TOP), P(-o, C_D + o, Z_TOP)],
         (59, 30, 63), w=1.8)
    sh.line(*P(-o, C_D + o, Z_TOP), *P(C_L + o, C_D + o, Z_TOP),
            color=AMBER, width=1.8)

    # --- shopfront glazing -------------------------------------------------- #
    gz0, gz1 = Z0 + 300, Z0 + 2100
    for x0 in (600, 2400, 4200, 6000, 7800):
        face([P(x0, C_D + 2, gz0), P(x0 + WIN_W, C_D + 2, gz0),
              P(x0 + WIN_W, C_D + 2, gz1), P(x0, C_D + 2, gz1)],
             (140, 176, 158), outline=LEAF, w=1.4)

    # --- door -------------------------------------------------------------- #
    dx0 = C_L - DOOR_W - 700
    face([P(dx0, C_D + 2, Z0), P(dx0 + DOOR_W, C_D + 2, Z0),
          P(dx0 + DOOR_W, C_D + 2, Z0 + DOOR_H),
          P(dx0, C_D + 2, Z0 + DOOR_H)],
         (28, 14, 31), outline=AMBER, w=1.6)

    # --- stair (outside the left end) --------------------------------------- #
    sx0 = -1650
    for i in range(6):
        sy0 = i * STAIR_GO
        z = ELEV - (5 - i) * STAIR_RISE
        face([P(sx0, sy0, z), P(sx0 + 1050, sy0, z),
              P(sx0 + 1050, sy0 + STAIR_GO, z),
              P(sx0, sy0 + STAIR_GO, z)],
             (110, 66, 116), w=1.0)

    # --- dimensions --------------------------------------------------------- #
    # The length dimension is offset well clear of the model, below it on the
    # sheet, so it never crosses the shell.
    a, b = P(0, -2600, 0), P(C_L, -2600, 0)
    sh.dim_h(a[0], b[0], a[1], f"{C_L} OVERALL LENGTH", ext_from=a[1] - 40)
    c, e = P(C_L + 1500, 0, 0), P(C_L + 1500, C_D, 0)
    sh.dim_v(c[1], e[1], c[0] + 70, f"{C_D}", ext_from=c[0])
    f_, g_ = P(C_L + 1300, 0, Z0), P(C_L + 1300, 0, Z1)
    sh.dim_v(f_[1], g_[1], f_[0] + 70, f"{C_H} SHELL", ext_from=f_[0])
    h_, i_ = P(C_L + 1300, 0, 0), P(C_L + 1300, 0, Z0)
    sh.dim_v(h_[1], i_[1], h_[0] + 70, f"{ELEV} ELEVATION", ext_from=h_[0])

    # --- legend + notes ----------------------------------------------------- #
    sh.legend(LEG_X, ANNO_Y, [
        ("Container shell — Corten steel, insulated", (74, 41, 80)),
        ("Roof — colour-coated profile sheet", (59, 30, 63)),
        ("Shopfront — aluminium frame, safety glazing", (140, 176, 158)),
        ("Pedestal / beam — reinforced concrete", PLUM),
        ("Stair — galvanised steel", (110, 66, 116)),
    ])
    sh.notes(NOTE_X, ANNO_Y, [
        "View is indicative only; not to scale.",
        "Container shell 12192 x 2438 x 2896 mm external.",
        "Raised 1000 mm above finished ground level on six RC pedestals.",
        "Roof overhang 150 mm all round for rainwater shedding.",
        "Confirm final orientation, access and setback on site survey.",
    ], width=NOTE_W)

    return sh


# --------------------------------------------------------------------------- #
# STFL-A-01 — GA plan, ground level
# --------------------------------------------------------------------------- #
def plan_ground():
    sh = Sheet(
        "STFL-A-01",
        "GENERAL ARRANGEMENT PLAN — GROUND LEVEL",
        "Pedestals, stair, openings and service entry · 40 ft High Cube",
        scale="1:50 @ A3", units="MILLIMETRES",
    )

    S = 0.120
    OX = 520.0
    OY = 690.0

    def P(x, y):
        return OX + x * S, OY + y * S

    # --- indicative plot boundary ------------------------------------------ #
    a = P(-2600, -2600)
    b = P(C_L + 2600, C_D + 2600)
    sh.rect(*a, *b, outline=MUTED, width=1.1)
    sh.text(a[0] + 14, a[1] - 26, "PLOT BOUNDARY (INDICATIVE — CONFIRM BY SURVEY)",
            f="enm", size=12, color=MUTED)

    # --- setback offset ---------------------------------------------------- #
    a = P(-1600, -1600)
    b = P(C_L + 1600, C_D + 1600)
    sh.dashed_rect(*a, *b, color=AMBER, width=1.0, dash=16, gap=12)

    # --- container outline -------------------------------------------------- #
    sh.rect(*P(0, 0), *P(C_L, C_D), outline=PLUM, width=2.8, fill=WHITE)
    sh.rect(*P(L_WALL, L_WALL), *P(C_L - L_WALL, C_D - L_WALL),
            outline=PLUM, width=1.0)

    # --- pedestals ---------------------------------------------------------- #
    for (px, py) in ped_positions():
        sh.rect(*P(px, py), *P(px + PED, py + PED),
                outline=PLUM, width=1.8, fill=PLUM)

    # --- ground beams ------------------------------------------------------- #
    for py in (PED / 2 - 150, C_D - PED / 2 + 150):
        sh.dashed(*P(0, py - 100), *P(C_L, py - 100),
                  color=PLUM, width=1.1, dash=14, gap=10)
    # --- stair (left of the container) -------------------------------------- #
    sx0 = -1750
    for i in range(6):
        a = P(sx0, i * STAIR_GO)
        b = P(sx0 + 1050, (i + 1) * STAIR_GO)
        sh.rect(*a, *b, outline=PLUM, width=1.3, fill=(240, 234, 240))
        sh.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, str(i + 1),
                f="en", size=11, color=MUTED, anchor="mm")
    sh.text(P(sx0 + 525, -420)[0], P(sx0 + 525, -420)[1], "STAIR UP",
            f="enm", size=12, color=PLUM, anchor="mm")

    # --- door + windows ----------------------------------------------------- #
    dx0 = C_L - DOOR_W - 700
    a, b = P(dx0, C_D - L_WALL), P(dx0 + DOOR_W, C_D)
    sh.rect(*a, *b, outline=LEAF, width=2.0, fill=(206, 228, 214))
    sh.arc(a[0], a[1], DOOR_W * S, 270, 360, color=LEAF, width=1.2)
    sh.text((a[0] + b[0]) / 2, b[1] + 26, "ENTRY", f="enm", size=13,
            color=LEAF, anchor="ma")

    for x0 in (600, 2400, 4200, 6000, 7800):
        sh.rect(*P(x0, C_D - L_WALL), *P(x0 + WIN_W, C_D),
                outline=LEAF, width=1.5, fill=(214, 234, 224))
    sh.text(P(600 + WIN_W / 2, C_D + 620)[0], P(600 + WIN_W / 2, C_D + 620)[1],
            "ALUMINIUM / GLASS SHOPFRONT", f="enm", size=12, color=LEAF,
            anchor="ma")

    # --- internal zones ------------------------------------------------------ #
    a, b = P(C_L - 2600, L_WALL), P(C_L - L_WALL, 1500)
    sh.rect(*a, *b, outline=PLUM, width=1.4, fill=(250, 248, 250))
    sh.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, "WET\nCORE", f="enm",
            size=13, color=PLUM, anchor="mm")
    a, b = P(C_L - 2600, 1700), P(C_L - L_WALL, C_D - L_WALL)
    sh.rect(*a, *b, outline=AMBER, width=1.4, fill=(252, 244, 232))
    sh.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, "PV / BATTERY\nBAY",
            f="enm", size=12, color=AMBER, anchor="mm")

    # --- grid bubbles -------------------------------------------------------- #
    for i, gx in enumerate((0, C_L / 2, C_L)):
        cx, cy = P(gx, -1100)
        sh.circle(cx, cy, 18, outline=PLUM, width=1.4, fill=WHITE)
        sh.text(cx, cy, "ABC"[i], f="enb", size=14, color=PLUM, anchor="mm")
    for j, gy in enumerate((0, C_D)):
        cx, cy = P(-1050, gy)
        sh.circle(cx, cy, 18, outline=PLUM, width=1.4, fill=WHITE)
        sh.text(cx, cy, str(j + 1), f="enb", size=14, color=PLUM, anchor="mm")

    # --- dimensions ---------------------------------------------------------- #
    a, b = P(0, -1900), P(C_L, -1900)
    sh.dim_h(a[0], b[0], a[1], f"{C_L} OVERALL", ext_from=OY)
    a, b, c = P(0, -1100), P(C_L / 2, -1100), P(C_L, -1100)
    sh.dim_h(a[0], b[0], a[1], f"{int(C_L / 2)}", ext_from=OY)
    sh.dim_h(b[0], c[0], b[1], f"{int(C_L / 2)}", ext_from=OY)
    a, b = P(C_L + 1300, 0), P(C_L + 1300, C_D)
    sh.dim_v(a[1], b[1], a[0], f"{C_D}", ext_from=OX + C_L * S)

    # --- legend + notes ------------------------------------------------------ #
    sh.legend(LEG_X, ANNO_Y, [
        ("Container shell wall (100 mm assumed)", PLUM),
        ("RC pedestal 400 x 400, 900 deep", PLUM),
        ("Shopfront glazing", (214, 234, 224)),
        ("Entry door", (206, 228, 214)),
        ("PV / battery bay", AMBER),
    ])
    sh.notes(NOTE_X, ANNO_Y, [
        "All dimensions in millimetres unless noted.",
        "Container 12192 x 2438 x 2896 mm; wall 100 mm assumed.",
        "Six RC pedestals 400 x 400, 900 mm deep, on ground beams.",
        "Stair outside the footprint; 6 risers of 167 mm.",
        "Setback and plot boundary indicative; confirm by survey.",
        "Off-grid services shown on STFL-A-03.",
    ], width=NOTE_W)

    return sh


# --------------------------------------------------------------------------- #
# STFL-A-02 — GA plan, roof
# --------------------------------------------------------------------------- #
def plan_roof():
    sh = Sheet(
        "STFL-A-02",
        "GENERAL ARRANGEMENT PLAN — ROOF",
        "Roof sheet, overhang, PV array and rainwater outlets",
        scale="1:50 @ A3", units="MILLIMETRES",
    )

    S = 0.112
    OX, OY = 620.0, 700.0
    o = ROOF_OVER

    def P(x, y):
        return OX + x * S, OY + y * S

    # --- roof outline -------------------------------------------------------- #
    sh.rect(*P(-o, -o), *P(C_L + o, C_D + o),
            outline=PLUM, width=2.6, fill=(249, 247, 244))
    sh.dashed_rect(*P(0, 0), *P(C_L, C_D), color=PLUM, width=1.0, dash=16,
                   gap=12)

    # --- PV array: 11 modules 1000 x 1650, one row -------------------------- #
    mod_w, mod_h, gap = 1000, 1650, 60
    x0 = (C_L - (11 * mod_w + 10 * gap)) / 2
    y0 = (C_D - mod_h) / 2
    for c in range(11):
        x = x0 + c * (mod_w + gap)
        a, b = P(x, y0), P(x + mod_w, y0 + mod_h)
        sh.rect(*a, *b, outline=AMBER, width=1.3, fill=(252, 244, 232))
        sh.line(a[0], a[1], b[0], b[1], color=AMBER, width=0.8)
        sh.line(b[0], a[1], a[0], b[1], color=AMBER, width=0.8)
    sh.text(P(C_L / 2, -560)[0], P(C_L / 2, -560)[1],
            "PV ARRAY — 11 x 1.0 kWp MODULES (INDICATIVE)",
            f="enm", size=13, color=AMBER, anchor="ma")

    # --- fall arrows --------------------------------------------------------- #
    for x in (1800, 6000, 10200):
        a, b = P(x, 260), P(x, C_D - 260)
        sh.line(a[0], a[1], b[0], b[1], color=MUTED, width=1.0)
        sh.poly([(b[0], b[1]), (b[0] - 8, b[1] - 20), (b[0] + 8, b[1] - 20)],
                fill=MUTED, outline=MUTED, width=0)

    # --- rainwater outlets --------------------------------------------------- #
    for x in (1200, C_L - 1200):
        a = P(x, -o)
        sh.circle(a[0], a[1], 14, outline=LEAF, width=1.6, fill=WHITE)
        sh.text(a[0], a[1] - 30, "RWO", f="enm", size=12, color=LEAF,
                anchor="ma")

    # --- grid bubbles -------------------------------------------------------- #
    for i, gx in enumerate((0, C_L / 2, C_L)):
        cx, cy = P(gx, -1900)
        sh.circle(cx, cy, 18, outline=PLUM, width=1.4, fill=WHITE)
        sh.text(cx, cy, "ABC"[i], f="enb", size=14, color=PLUM, anchor="mm")
    for j, gy in enumerate((0, C_D)):
        cx, cy = P(-1000, gy)
        sh.circle(cx, cy, 18, outline=PLUM, width=1.4, fill=WHITE)
        sh.text(cx, cy, str(j + 1), f="enb", size=14, color=PLUM, anchor="mm")

    # --- dimensions ---------------------------------------------------------- #
    a, b = P(-o, -o - 700), P(C_L + o, -o - 700)
    sh.dim_h(a[0], b[0], a[1], f"{int(C_L + 2 * o)} OVERALL (incl. overhang)",
             ext_from=a[1] + 700 * S)
    a, b = P(C_L + o + 1300, -o), P(C_L + o + 1300, C_D + o)
    sh.dim_v(a[1], b[1], a[0], f"{int(C_D + 2 * o)}", ext_from=a[0] - 1300 * S)

    # --- legend + notes ------------------------------------------------------ #
    sh.legend(LEG_X, ANNO_Y, [
        ("Roof sheet — 0.47 mm colour-coated profile", (249, 247, 244)),
        ("PV module 1000 x 1650", (252, 244, 232)),
        ("Rainwater outlet (RWO)", WHITE),
    ], heading="ROOF LEGEND")
    sh.notes(NOTE_X, ANNO_Y, [
        "All dimensions in millimetres unless noted.",
        "Roof sheet laid to fall; overhang 150 mm all round.",
        "Two rainwater outlets (RWO) to soakaway / rainwater tank.",
        "PV array indicative: 11 modules, confirm with the installer.",
        "Confirm roof structure for PV dead load and wind uplift.",
    ], width=NOTE_W)

    return sh


# --------------------------------------------------------------------------- #
# STFL-E-01 — front elevation
# --------------------------------------------------------------------------- #
def elevation():
    sh = Sheet(
        "STFL-E-01",
        "FRONT ELEVATION — SOUTH (LONG SIDE)",
        "Container shell, shopfront, stair and roof overhang",
        scale="1:50 @ A3", units="MILLIMETRES",
    )

    S = 0.105
    OX, OY = 470.0, 900.0

    def P(x, z):
        return OX + x * S, OY - z * S

    # --- ground line --------------------------------------------------------- #
    sh.line(OX - 90, OY, P(C_L + 2600, 0)[0], OY, color=PLUM, width=2.2)
    for x in range(-1200, int(C_L) + 2400, 420):
        gx, gy = P(x, 0)
        sh.line(gx, gy, gx - 14, gy + 16, color=MUTED, width=0.8)

    # --- pedestals ----------------------------------------------------------- #
    for px in PED_X:
        sh.rect(*P(px, 0), *P(px + PED, Z0),
                outline=PLUM, width=1.6, fill=(232, 226, 232))

    # --- container body ------------------------------------------------------ #
    sh.rect(*P(0, Z0), *P(C_L, Z1), outline=PLUM, width=2.4, fill=(250, 248, 250))

    # --- fascia band --------------------------------------------------------- #
    sh.rect(*P(0, Z1 - 450), *P(C_L, Z1), outline=PLUM, width=1.4, fill=PLUM)
    a, b = P(0, Z1 - 450), P(C_L, Z1)
    sh.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, "গৃহস্থী ওএস · STFL",
            f="bnb", size=22, color=WHITE, anchor="mm")

    # --- roof overhang ------------------------------------------------------- #
    sh.rect(*P(-ROOF_OVER, Z1), *P(C_L + ROOF_OVER, Z_TOP),
            outline=PLUM, width=1.8, fill=PLUM)

    # --- shopfront glazing --------------------------------------------------- #
    gz0, gz1 = Z0 + 300, Z0 + 2100
    for x0 in (600, 2400, 4200, 6000, 7800):
        a, b = P(x0, gz0), P(x0 + WIN_W, gz1)
        sh.rect(*a, *b, outline=LEAF, width=1.7, fill=(226, 240, 231))
        mx = P(x0 + WIN_W / 2, gz0)[0]
        sh.line(mx, a[1], mx, b[1], color=LEAF, width=1.0)

    # --- door ---------------------------------------------------------------- #
    dx0 = C_L - DOOR_W - 700
    a, b = P(dx0, Z0), P(dx0 + DOOR_W, Z0 + DOOR_H)
    sh.rect(*a, *b, outline=LEAF, width=1.9, fill=(206, 228, 214))
    sh.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, "ENTRY", f="enm", size=13,
            color=LEAF, anchor="mm")

    # --- stair ---------------------------------------------------------------- #
    sx0 = -1750
    for i in range(6):
        a, b = P(sx0, i * STAIR_RISE), P(sx0 + 1050, (i + 1) * STAIR_RISE)
        sh.rect(*a, *b, outline=PLUM, width=1.3, fill=(236, 230, 236))
    sh.line(*P(sx0, 950), *P(sx0 + 1050, Z0 + 950), color=PLUM, width=1.4)

    # --- dimensions ----------------------------------------------------------- #
    a, b = P(0, -900), P(C_L, -900)
    sh.dim_h(a[0], b[0], a[1], f"{C_L} OVERALL", ext_from=OY)
    a, b, c = P(0, -1700), P(C_L / 2, -1700), P(C_L, -1700)
    sh.dim_h(a[0], b[0], a[1], f"{int(C_L / 2)}", ext_from=OY)
    sh.dim_h(b[0], c[0], b[1], f"{int(C_L / 2)}", ext_from=OY)

    dx = P(C_L + 1800, 0)[0]
    edge = P(C_L + ROOF_OVER, 0)[0]
    sh.dim_v(P(0, 0)[1], P(0, Z0)[1], dx, f"{ELEV} ELEVATION",
             ext_from=edge)
    sh.dim_v(P(0, Z0)[1], P(0, Z1)[1], dx, f"{C_H} SHELL", ext_from=edge)
    sh.dim_v(P(0, 0)[1], P(0, Z_TOP)[1], dx + 90, f"{Z_TOP} OVERALL",
             ext_from=edge)

    # --- level markers -------------------------------------------------------- #
    for z, lab in ((0, "FGL ±0"), (Z0, f"+{ELEV} PEDESTAL"),
                   (Z1, f"+{Z1} SHELL"),
                   (Z_TOP, f"+{Z_TOP} ROOF")):
        gx, gy = P(C_L + ROOF_OVER + 90, z)
        sh.line(gx, gy, gx + 44, gy, color=AMBER, width=1.0)
        sh.text(gx + 54, gy, lab, f="enm", size=12, color=AMBER, anchor="lm")

    sh.notes(LEG_X, ANNO_Y, [
        "All dimensions in millimetres unless noted.",
        "Finished ground level (FGL) is the datum for all levels.",
        "Container raised 1000 mm on RC pedestals; stair 6 risers.",
        "Shopfront glazing to the full frontage where shown.",
        "Elevation indicative; confirm with approved drawings.",
    ], width=1000)

    return sh


# --------------------------------------------------------------------------- #
# STFL-S-01 — transverse section
# --------------------------------------------------------------------------- #
def section_transverse():
    sh = Sheet(
        "STFL-S-01",
        "SECTION A-A — TRANSVERSE",
        "Pedestal, ground beam, wall insulation and roof build-up",
        scale="1:25 @ A3", units="MILLIMETRES",
    )

    S = 0.160
    OX, OY = 470.0, 1010.0

    def P(y, z):
        return OX + y * S, OY - z * S

    # --- ground --------------------------------------------------------------- #
    sh.line(OX - 260, OY, P(C_D + 2400, 0)[0], OY, color=PLUM, width=2.2)

    # --- pedestals ------------------------------------------------------------ #
    for py in PED_Y:
        sh.rect(*P(py, -PED_DEPTH), *P(py + PED, 0),
                outline=MUTED, width=1.1, fill=(246, 244, 246))
        sh.rect(*P(py, 0), *P(py + PED, Z0),
                outline=PLUM, width=1.6, fill=(232, 226, 232))

    # --- ground beam ---------------------------------------------------------- #
    sh.rect(*P(0, Z0 - 300), *P(C_D, Z0), outline=PLUM, width=1.6,
            fill=(238, 232, 238))

    # --- walls with insulation hatch ------------------------------------------ #
    for y0 in (0, C_D - L_WALL):
        sh.rect(*P(y0, Z0), *P(y0 + L_WALL, Z1), outline=PLUM, width=1.8,
                fill=PLUM)
        for k in range(13):
            zz = Z0 + 180 + k * 190
            sh.line(*P(y0 + 8, zz), *P(y0 + L_WALL - 8, zz + 90),
                    color=(206, 196, 208), width=0.8)

    # --- roof + floor --------------------------------------------------------- #
    sh.rect(*P(-ROOF_OVER, Z1), *P(C_D + ROOF_OVER, Z_TOP),
            outline=PLUM, width=1.8, fill=PLUM)
    sh.rect(*P(0, Z0), *P(C_D, Z0 + 90), outline=PLUM, width=1.6, fill=PLUM)
    sh.line(*P(L_WALL, Z0 + 90), *P(C_D - L_WALL, Z0 + 90), color=AMBER,
            width=1.6)

    # --- clear height --------------------------------------------------------- #
    sh.text(P(C_D / 2, Z0 + C_H / 2)[0], P(C_D / 2, Z0 + C_H / 2)[1],
            f"CLEAR HEIGHT\n{int(C_H - 160)} mm", f="enm", size=15, color=PLUM,
            anchor="mm")

    # --- dimensions ----------------------------------------------------------- #
    a, b = P(0, -1300), P(C_D, -1300)
    sh.dim_h(a[0], b[0], a[1], f"{C_D} EXTERNAL DEPTH", ext_from=OY)
    dx = P(C_D + 1500, 0)[0]
    sh.dim_v(P(0, 0)[1], P(0, Z0)[1], dx, f"{ELEV}",
             ext_from=P(C_D + ROOF_OVER, 0)[0])
    sh.dim_v(P(0, Z0)[1], P(0, Z1)[1], dx, f"{C_H}",
             ext_from=P(C_D + ROOF_OVER, 0)[0])
    sh.dim_v(P(0, 0)[1], P(0, Z_TOP)[1], dx + 100, f"{Z_TOP}",
             ext_from=P(C_D + ROOF_OVER, 0)[0])

    # --- specification table --------------------------------------------------- #
    sh.text(1560, 300, "SPECIFICATION — INDICATIVE", f="enb", size=16,
            color=PLUM)
    sh.table(1560, 336,
             ["ELEMENT", "SPECIFICATION"],
             [["Structure", "40 ft High Cube container shell"],
              ["Walls", "Corten steel + 75 mm PIR insulation"],
              ["Roof", "0.47 mm colour-coated profile sheet"],
              ["Floor", "18 mm ply + vinyl / ceramic finish"],
              ["Shopfront", "Aluminium frame, safety glazing"],
              ["Fascia", "ACP panel on steel sub-frame"],
              ["Supports", "6 x RC pedestal 400 x 400"],
              ["Ground beam", "RC 300 x 400, both long sides"],
              ["Protection", "Hot-dip galvanise + topcoat"]],
             [190, 440], row_h=32, size=12)

    sh.notes(1560, 780, [
        "All dimensions in millimetres unless noted.",
        "Section through a pedestal line; layout on STFL-S-02.",
        "Insulation thickness to be confirmed by the thermal design.",
        "Section indicative; confirm with approved drawings.",
    ], width=620)

    return sh


# --------------------------------------------------------------------------- #
# STFL-S-02 — longitudinal section + pedestal detail
# --------------------------------------------------------------------------- #
def section_longitudinal():
    sh = Sheet(
        "STFL-S-02",
        "SECTION B-B — LONGITUDINAL",
        "Pedestal layout, ground beam and internal zones",
        scale="1:50 @ A3", units="MILLIMETRES",
    )

    S = 0.095
    OX, OY = 260.0, 640.0

    def P(x, z):
        return OX + x * S, OY - z * S

    # --- ground --------------------------------------------------------------- #
    sh.line(OX - 110, OY, P(C_L + 1400, 0)[0], OY, color=PLUM, width=2.0)

    # --- pedestals ------------------------------------------------------------ #
    for px in PED_X:
        sh.rect(*P(px, -PED_DEPTH), *P(px + PED, 0), outline=MUTED, width=1.0,
                fill=(246, 244, 246))
        sh.rect(*P(px, 0), *P(px + PED, Z0), outline=PLUM, width=1.5,
                fill=(232, 226, 232))

    # --- ground beam ---------------------------------------------------------- #
    sh.rect(*P(0, Z0 - 300), *P(C_L, Z0), outline=PLUM, width=1.5,
            fill=(238, 232, 238))

    # --- shell ---------------------------------------------------------------- #
    sh.rect(*P(0, Z0), *P(C_L, Z1), outline=PLUM, width=2.0, fill=(250, 248, 250))
    sh.rect(*P(0, Z1 - 450), *P(C_L, Z1), outline=PLUM, width=1.3, fill=PLUM)
    sh.rect(*P(-ROOF_OVER, Z1), *P(C_L + ROOF_OVER, Z_TOP),
            outline=PLUM, width=1.8, fill=PLUM)

    # --- internal partitions --------------------------------------------------- #
    for x in (C_L - 2600, C_L - 5200):
        sh.rect(*P(x, Z0 + 90), *P(x + 80, Z1 - 450), outline=PLUM, width=1.1,
                fill=PLUM)
    sh.text(*P(C_L - 1300, Z0 + 1450), "WET CORE", f="enm", size=12,
            color=PLUM, anchor="mm")
    sh.text(*P(C_L - 3900, Z0 + 1450), "KITCHEN /\nSTORE", f="enm", size=12,
            color=PLUM, anchor="mm")
    sh.text(*P(C_L / 2 - 600, Z0 + 1450), "LIVING / SLEEPING", f="enm",
            size=13, color=PLUM, anchor="mm")

    # --- stair ---------------------------------------------------------------- #
    sx0 = -1750
    for i in range(6):
        sh.rect(*P(sx0, i * STAIR_RISE), *P(sx0 + 1050, (i + 1) * STAIR_RISE),
                outline=PLUM, width=1.2, fill=(236, 230, 236))

    # --- grid bubbles ---------------------------------------------------------- #
    for i, gx in enumerate(PED_X):
        cx, cy = P(gx + PED / 2, -1150)
        sh.circle(cx, cy, 17, outline=PLUM, width=1.4, fill=WHITE)
        sh.text(cx, cy, "ABC"[i], f="enb", size=13, color=PLUM, anchor="mm")

    # --- dimensions ------------------------------------------------------------ #
    a, b = P(0, -1850), P(C_L, -1850)
    sh.dim_h(a[0], b[0], a[1], f"{C_L} OVERALL", ext_from=OY)
    dx = P(C_L + 1200, 0)[0]
    sh.dim_v(P(0, 0)[1], P(0, Z0)[1], dx, f"{ELEV}",
             ext_from=P(C_L + ROOF_OVER, 0)[0])
    sh.dim_v(P(0, Z0)[1], P(0, Z1)[1], dx, f"{C_H}",
             ext_from=P(C_L + ROOF_OVER, 0)[0])

    # --- pedestal detail ------------------------------------------------------- #
    DX, DY = 1620, 250
    sh.text(DX, DY, "PEDESTAL DETAIL — 1:20", f="enb", size=16, color=PLUM)
    s2 = 0.140
    ox2, oy2 = DX + 90, DY + 430

    def D(x, z):
        return ox2 + x * s2, oy2 - z * s2

    sh.rect(*D(0, -PED_DEPTH), *D(400, 0), outline=MUTED, width=1.4,
            fill=(246, 244, 246))
    for k in range(8):
        zz = -PED_DEPTH + k * 110
        sh.line(*D(0, zz), *D(400, zz + 60), color=(214, 208, 216), width=0.8)
    sh.rect(*D(0, 0), *D(400, ELEV), outline=PLUM, width=1.8, fill=(232, 226, 232))
    sh.line(*D(-280, 0), *D(700, 0), color=PLUM, width=1.6)
    sh.rect(*D(-50, ELEV), *D(450, ELEV + 40), outline=PLUM, width=1.5, fill=PLUM)
    sh.rect(*D(-50, ELEV + 40), *D(450, ELEV + 340), outline=PLUM, width=1.3,
            fill=(250, 248, 250))
    for bx in (80, 320):
        sh.line(*D(bx, ELEV + 40), *D(bx, ELEV - 380), color=AMBER, width=2.2)

    sh.dim_h(D(0, 0)[0], D(400, 0)[0], D(0, -PED_DEPTH)[1] + 56, "400")
    sh.dim_v(D(0, 0)[1], D(0, ELEV)[1], D(400, 0)[0] + 70, f"{ELEV}")
    sh.dim_v(D(0, 0)[1], D(0, -PED_DEPTH)[1], D(400, 0)[0] + 70,
             f"{PED_DEPTH} BELOW GRADE")
    sh.text(DX, 930,
            "BASE PLATE 16 mm + 4 x M20 ANCHOR BOLTS, 380 mm EMBEDMENT",
            f="enm", size=13, color=AMBER)

    sh.notes(DX, 985, [
        "Pedestals 400 x 400 RC, 900 mm below grade.",
        "Ground beam 300 x 400 continuous, both long sides.",
        "Base plate and anchor bolts by the engineer's design.",
        "All dimensions in millimetres unless noted.",
    ], width=660)

    return sh


# --------------------------------------------------------------------------- #
# STFL-D-01 — connection detail
# --------------------------------------------------------------------------- #
def connection_detail():
    sh = Sheet(
        "STFL-D-01",
        "CONNECTION DETAIL — CONTAINER TO PEDESTAL",
        "Base plate, anchor bolts and the off-grid service riser",
        scale="1:10 @ A3", units="MILLIMETRES",
    )

    # --- detail 1: container corner on base plate ---------------------------- #
    s = 0.250
    ox, oy = 480.0, 760.0

    def P(x, z):
        return ox + x * s, oy - z * s

    sh.rect(*P(0, 0), *P(400, ELEV), outline=PLUM, width=2.2,
            fill=(232, 226, 232))
    for k in range(9):
        zz = 90 + k * 100
        sh.line(*P(0, zz), *P(400, zz + 50), color=(208, 200, 210), width=0.8)

    sh.rect(*P(-70, ELEV), *P(470, ELEV + 32), outline=PLUM, width=1.9,
            fill=PLUM)
    sh.text(P(-90, ELEV + 16)[0], P(-90, ELEV + 16)[1], "BASE PLATE 16 mm",
            f="enm", size=13, color=PLUM, anchor="rm")

    sh.rect(*P(40, ELEV + 32), *P(400, ELEV + 320), outline=PLUM, width=1.9,
            fill=(250, 248, 250))
    sh.text(P(220, ELEV + 176)[0], P(220, ELEV + 176)[1], "CORNER\nCASTING",
            f="enm", size=11, color=PLUM, anchor="mm")

    sh.rect(*P(300, ELEV + 320), *P(400, ELEV + 900), outline=PLUM, width=1.7,
            fill=PLUM)

    for bx in (90, 330):
        sh.line(*P(bx, ELEV + 32), *P(bx, ELEV - 380), color=AMBER, width=2.6)
        sh.rect(*P(bx - 36, ELEV + 32), *P(bx + 36, ELEV + 62),
                outline=AMBER, width=1.2, fill=AMBER)
        sh.rect(*P(bx - 42, ELEV - 410), *P(bx + 42, ELEV - 378),
                outline=AMBER, width=1.2, fill=AMBER)

    sh.dim_h(P(0, 0)[0], P(400, 0)[0], P(0, 0)[1] + 70, "400")
    sh.dim_h(P(90, 0)[0], P(330, 0)[0], P(0, ELEV)[1] + 110, "240 c/c")
    sh.dim_v(P(0, ELEV + 32)[1], P(0, ELEV - 380)[1], P(470, 0)[0] + 70,
             "380 EMBEDMENT")
    sh.dim_v(P(0, ELEV + 32)[1], P(0, ELEV + 900)[1], P(470, 0)[0] + 70, "900")

    sh.text(380, 1010, "DETAIL 1 — CONTAINER CORNER TO PEDESTAL", f="enb",
            size=16, color=PLUM)

    # --- detail 2: service riser ---------------------------------------------- #
    rx, ry = 1300.0, 250.0
    sh.text(rx, ry, "DETAIL 2 — OFF-GRID SERVICE RISER", f="enb", size=16,
            color=PLUM)
    s2 = 0.190
    ox2, oy2 = rx + 90, ry + 420

    def R(x, z):
        return ox2 + x * s2, oy2 - z * s2

    sh.rect(*R(0, -300), *R(400, 0), outline=MUTED, width=1.2,
            fill=(246, 244, 246))
    sh.rect(*R(0, 0), *R(400, ELEV), outline=PLUM, width=1.7,
            fill=(232, 226, 232))

    for cx, col, lab, ly in ((130, AMBER, "DC", ELEV + 620),
                             (220, LEAF, "WATER", ELEV + 460),
                             (310, MUTED, "WASTE", ELEV + 300)):
        sh.rect(*R(cx - 13, -300), *R(cx + 13, ELEV + 60),
                outline=col, width=1.3, fill=col)
        # leader out to the right so the three labels never overlap
        sh.line(*R(cx + 13, ly), *R(520, ly), color=col, width=1.0)
        sh.text(R(540, ly)[0], R(540, ly)[1], lab, f="enm", size=12,
                color=col, anchor="lm")

    sh.dim_h(R(0, 0)[0], R(400, 0)[0], R(0, -300)[1] + 60, "400")
    sh.dim_v(R(0, 0)[1], R(0, ELEV)[1], R(0, -300)[0] - 70, f"{ELEV}")

    sh.legend(rx, 820, [
        ("DC conduit — PV to battery bay", AMBER),
        ("Water supply — 25 mm HDPE", LEAF),
        ("Waste — 110 mm uPVC to soakaway", MUTED),
        ("Reinforced concrete pedestal", PLUM),
    ], heading="SERVICE LEGEND")

    sh.notes(rx, 1060, [
        "All dimensions in millimetres unless noted.",
        "Base plate 16 mm, 4 x M20 anchor bolts, 380 mm embedment.",
        "Anchor bolt embedment to the engineer's design.",
        "Penetrations sealed and sleeved; routes shown indicatively.",
        "Confirm service routes with the MEP design.",
    ], width=800)

    return sh


# --------------------------------------------------------------------------- #
# STFL-A-03 — site services plan (off-grid)
# --------------------------------------------------------------------------- #
def plan_services():
    sh = Sheet(
        "STFL-A-03",
        "SITE SERVICES PLAN — 100% OFF-GRID",
        "Solar PV, battery, borehole, water treatment, storage and soakaway",
        scale="1:100 @ A3", units="MILLIMETRES",
    )

    S = 0.070
    OX, OY = 470.0, 700.0

    def P(x, y):
        return OX + x * S, OY + y * S

    # --- indicative plot ------------------------------------------------------- #
    a, b = P(-3600, -3000), P(19000, 6800)
    sh.rect(*a, *b, outline=MUTED, width=1.1)
    sh.text(a[0] + 14, a[1] - 26, "PLOT BOUNDARY (INDICATIVE — CONFIRM BY SURVEY)",
            f="enm", size=12, color=MUTED)

    # --- container ------------------------------------------------------------- #
    sh.rect(*P(0, 0), *P(C_L, C_D), outline=PLUM, width=2.4, fill=WHITE)
    sh.text(P(C_L / 2, -620)[0], P(C_L / 2, -620)[1], "CONTAINER 12192 x 2438",
            f="enm", size=12, color=PLUM, anchor="ma")

    # --- PV array on the roof --------------------------------------------------- #
    sh.rect(*P(900, 380), *P(C_L - 900, C_D - 380), outline=AMBER, width=1.4,
            fill=(252, 244, 232))
    sh.text(P(C_L / 2, C_D / 2)[0], P(C_L / 2, C_D / 2)[1] - 24,
            "PV ARRAY ON ROOF (11 x 1 kWp)", f="enm", size=12, color=AMBER,
            anchor="mm")

    # --- battery / inverter bay (inside) ---------------------------------------- #
    a, b = P(C_L - 2400, 200), P(C_L - 200, 2200)
    sh.rect(*a, *b, outline=AMBER, width=1.6, fill=(252, 244, 232))
    sh.text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, "BATTERY /\nINVERTER",
            f="enm", size=11, color=AMBER, anchor="mm")

    # --- borehole --------------------------------------------------------------- #
    bx, by = 13200, -1900
    c = P(bx, by)
    sh.circle(c[0], c[1], 30, outline=LEAF, width=2.0, fill=(226, 240, 231))
    sh.text(c[0], c[1], "BH", f="enb", size=14, color=LEAF, anchor="mm")
    sh.text(c[0], c[1] + 44, "BOREHOLE", f="enm", size=12, color=LEAF,
            anchor="ma")

    # --- water treatment -------------------------------------------------------- #
    tx, ty = 13200, 500
    c = P(tx, ty)
    sh.rect(c[0] - 38, c[1] - 28, c[0] + 38, c[1] + 28, outline=LEAF,
            width=1.9, fill=(226, 240, 231))
    sh.text(c[0], c[1], "WT", f="enb", size=13, color=LEAF, anchor="mm")
    sh.text(c[0] + 52, c[1], "WATER TREATMENT", f="enm", size=12, color=LEAF,
            anchor="lm")

    # --- storage + booster ------------------------------------------------------ #
    sx, sy = 13200, 2800
    c = P(sx, sy)
    sh.circle(c[0], c[1], 32, outline=LEAF, width=1.9, fill=(226, 240, 231))
    sh.text(c[0], c[1], "ST", f="enb", size=13, color=LEAF, anchor="mm")
    sh.line(c[0] + 32, c[1], c[0] + 62, c[1], color=LEAF, width=1.0)
    sh.text(c[0] + 72, c[1], "STORAGE + BOOSTER", f="enm", size=12,
            color=LEAF, anchor="lm")

    # --- soakaway --------------------------------------------------------------- #
    wx, wy = 16200, 4600
    c = P(wx, wy)
    sh.circle(c[0], c[1], 36, outline=MUTED, width=1.9, fill=(240, 238, 240))
    sh.text(c[0], c[1], "SW", f="enb", size=13, color=MUTED, anchor="mm")
    sh.text(c[0], c[1] + 50, "SOAKAWAY / SEPTIC TANK", f="enm", size=12,
            color=MUTED, anchor="ma")

    # --- routes ----------------------------------------------------------------- #
    def route(pts, color, width=2.0):
        pp = [P(*p) for p in pts]
        for i in range(len(pp) - 1):
            sh.line(pp[i][0], pp[i][1], pp[i + 1][0], pp[i + 1][1],
                    color=color, width=width)

    route([(C_L - 1200, C_D - 200), (C_L - 1200, 1200)], AMBER, 2.0)
    route([(bx, by), (bx, ty), (sx, ty), (sx, sy)], LEAF, 2.0)
    route([(sx, sy), (C_L + 400, sy), (C_L + 400, 700), (C_L, 700)], LEAF, 1.8)
    route([(C_L, 2500), (wx, 2500), (wx, wy)], MUTED, 2.0)

    sh.notes(LEG_X, ANNO_Y, [
        "All dimensions in millimetres; layout indicative.",
        "100% off-grid: no grid connection, no piped water, no sewer.",
        "PV array on the roof; battery / inverter bay inside the shell.",
        "Borehole 60 m deep (indicative); treatment to potable standard.",
        "Soakaway / septic tank 110 mm uPVC, min. 5 m from the borehole.",
        "Confirm separation distances with the local authority.",
    ], width=1000)

    sh.legend(NOTE_X, ANNO_Y, [
        ("DC — PV to battery bay", AMBER),
        ("Water supply — 25 mm HDPE", LEAF),
        ("Waste — 110 mm uPVC", MUTED),
        ("Container footprint", PLUM),
    ], heading="SERVICE LEGEND")

    return sh


SHEETS = [
    ("STFL-M-01_3D_Axonometric", axonometric_3d),
    ("STFL-A-01_GA_Plan_Ground", plan_ground),
    ("STFL-A-02_GA_Plan_Roof", plan_roof),
    ("STFL-E-01_Front_Elevation", elevation),
    ("STFL-S-01_Section_AA", section_transverse),
    ("STFL-S-02_Section_BB", section_longitudinal),
    ("STFL-D-01_Connection_Detail", connection_detail),
    ("STFL-A-03_Site_Services_OffGrid", plan_services),
]


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    made = []
    for name, fn in SHEETS:
        p = fn().save(OUT / f"{name}.png")
        made.append(p)
        print("wrote:", p)
    return made


if __name__ == "__main__":
    build()
