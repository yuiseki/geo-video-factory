"""Chapter 3: 都心ほど地面を覆っていない (only 30 % of the 23 wards' land is under a roof; Chiyoda covers less than
suburban Musashino). No map in this chapter, and no corner tag (STYLE.md).

Scenes
  A  0.0-22.3   diagram: the 23 wards' land as 100 cells (buildings 30, land of lots without a building 29,
                roads 22, the rest 19), from the survey's land-use table (宅地 37,062.4 ha, 道路等 13,941.9 ha of
                62,876.2 ha) and the gross coverage 30.4 %
  B  22.3-48.3  the top-down aerial stills of Chiyoda and Musashino side by side, same scale (zoom 15.2);
                numbers hidden during the question, then 27.9 % and 31.6 %
  C  48.3-55.0  bar chart from 0: Chiyoda, 23-ward average, Musashino, Nakano and Toshima
  D  55.0-64.4  the Chiyoda still full frame, pushing in: the palace, the wide roads, the park, Marunouchi
  E  64.4-end   irasutoya street of houses and the card 「およそ3割」

  python render.py            -> candidates/ch03.mp4
  python render.py --stills 2 -> out/stills.jpg
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

ch = C.Chapter(3)
W, H = C.W, C.H

# Categories of the 23 wards' land that have no colour in common.py. Muted on purpose so that coral (buildings)
# stays the one that stands out. Not cyan and not yellow (those mean the flat Tokyo's edge and named towns).
LOT_OPEN = (128, 104, 84)     # land of lots without a building: gardens, car parks
OTHER = (78, 138, 104)        # parks, rivers, railways and the rest

# ---------------------------------------------------------------- timing (accent phrases of the voice)
T_GRID_IN = 0.6
T_COV = ch.at(1, "サンジュッテン")
T_ROAD = ch.at(2, "ドオロヤ")
T_PARK = ch.at(2, "コオエンヤ")
T_LOT = ch.at(2, "ニワヤ")
T_B = ch.at(3, "トシント")                          # scene B (the full grid stays into the question)
T_CHIYODA = ch.at(4, "ニジュウ")
T_AVG = ch.at(4, "ニジュウサンクノ")
T_MUSA = ch.at(5, "サンジュウ")
T_C = (ch.end(5) + ch.at(6)) / 2                    # scene C
T_NT = ch.at(6, "ナカノクトト")
T_D = (ch.end(6) + ch.at(7)) / 2                    # scene D
T_PAL = ch.at(7, "コオキョヤ")
T_ROADW = ch.at(7, "ヒロイ")
T_PARKW = ch.at(7, "コオエンガ")
T_BLDG = ch.at(7, "ビルワ")
T_E = (ch.end(7) + ch.at(8)) / 2                    # scene E
T_HOUSE = ch.at(8, "コダテノ")
T_3W = ch.at(8, "オヨソ")

CR_SURVEY = "建ぺい率: " + C.CREDIT_SURVEY
CR_AERIAL = "空中写真: 国土地理院 (地理院タイル 全国最新写真 シームレス) を加工"
CR_IRASUTO = "イラスト: いらすとや"

# ---------------------------------------------------------------- scene A: 100 cells
# 30.4 % buildings; 宅地 58.9 % (37,062.4 / 62,876.2) -> 29 cells of lots without a building;
# 道路等 22.2 % (13,941.9 / 62,876.2) -> 22 cells; the rest 18.9 % -> 19 cells (parks, rivers, railways ... grouped)
CATS = [  # (label, cells, colour, time it fills)
    ("建物", 30, C.CORAL, T_COV),
    ("道路", 22, C.GREY, T_ROAD),
    ("そのほか (公園、川、線路など)", 19, OTHER, T_PARK),
    ("建物の無い宅地 (庭、駐車場など)", 29, LOT_OPEN, T_LOT),
]
GX, GY, CELL, GAP = 150, 120, 78, 6               # grid 10 x 10, 834 px square
ORDER = []                                          # cell -> category, filled row by row
for k, (_, n, _, _) in enumerate(CATS):
    ORDER += [k] * n

BG = C.dark_bg().convert("RGB")   # draw on RGB so that ImageDraw("RGBA") blends (on RGBA it replaces)


def scene_a(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a_in = C.ramp(t, T_GRID_IN, 0.6)
    C.text(d, (GX + 5 * (CELL + GAP) - GAP / 2, GY - 30), "23区の土地を 100マスにすると", 44, alpha=a_in, anchor="ms")
    for i, k in enumerate(ORDER):
        r, c = divmod(i, 10)
        x, y = GX + c * (CELL + GAP), GY + r * (CELL + GAP)
        d.rectangle((x, y, x + CELL, y + CELL), outline=(90, 100, 124, int(255 * a_in)), width=2)
        tk = CATS[k][3]
        nk = sum(n for _, n, _, _ in CATS[:k])
        u = C.ramp(t, tk + (i - nk) * 0.012, 0.25)     # fill in a quick sweep
        if u > 0:
            col = CATS[k][2]
            d.rectangle((x, y, x + CELL, y + CELL), fill=tuple(col) + (int(255 * u),))
    # legend (each row appears as its colour fills)
    lx, ly = 1080, 250
    for k, (label, n, col, tk) in enumerate(CATS):
        a = C.ramp(t, tk, 0.4)
        yy = ly + k * 120
        d.rectangle((lx, yy, lx + 56, yy + 56), fill=tuple(col) + (int(255 * a),))
        C.text(d, (lx + 80, yy + 46), f"{n}マス", 46, fill=col if k == 0 else C.WHITE, alpha=a, anchor="ls")
        C.text(d, (lx + 240, yy + 46), label, 40 if len(label) < 12 else 34, alpha=a, anchor="ls", bold=True)
    # the big number for the buildings
    a = C.ramp(t, T_COV, 0.5)
    if a > 0:
        C.card(d, (lx - 20, 760, 1800, 900), a)
        C.text(d, (lx + 10, 860), "建物が覆う地面", 44, alpha=a, anchor="ls")
        C.text(d, (1770, 868), "30.4 %", 96, fill=C.CORAL, alpha=a, anchor="rs")
    return im, C.credits(CR_SURVEY)


# ---------------------------------------------------------------- scene B: Chiyoda and Musashino side by side
PW, PH, PY = 900, 760, 130
PANELS = [  # (name, label, sub, crop origin in the 1920x1080 still, value, time revealed)
    ("chiyoda", "千代田区", "都心のオフィス街", (560, 270), "27.9 %", T_CHIYODA),
    ("musashino", "武蔵野市", "多摩の郊外", (510, 130), "31.6 %", T_MUSA),
]
PANEL_IMG = {}
for name, *_rest in PANELS:
    PANEL_IMG[name] = C.still(name).convert("RGB")


def scene_b(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a0 = C.ramp(t, T_B, 0.5)
    for j, (name, label, sub, (ox, oy), val, tv) in enumerate(PANELS):
        x0 = 40 + j * (PW + 40)
        crop = PANEL_IMG[name].crop((ox, oy, ox + PW, oy + PH))
        if a0 < 1:
            crop = Image.blend(Image.new("RGB", crop.size, (0, 0, 0)), crop, a0)
        im.paste(crop, (x0, PY))
    for j, (name, label, sub, (ox, oy), val, tv) in enumerate(PANELS):
        x0 = 40 + j * (PW + 40)
        d.rectangle((x0, PY, x0 + PW, PY + PH), outline=(200, 210, 230, int(200 * a0)), width=3)
        C.text(d, (x0 + 6, PY - 26), label, 64, alpha=a0, anchor="ls")
        C.text(d, (x0 + PW - 6, PY - 30), sub, 40, fill=C.PALE, alpha=a0, anchor="rs", bold=True)
        # the answer card at the panel's foot: "?" while the question is asked, then the number
        bx0, by0, bx1, by1 = x0 + 50, PY + PH - 170, x0 + PW - 50, PY + PH - 24
        C.card(d, (bx0, by0, bx1, by1), a0)
        C.text(d, (bx0 + 28, by1 - 44), "建物が覆う地面", 40, alpha=a0, anchor="ls")
        u = C.ramp(t, tv, 0.3)
        if u < 1:
            C.text(d, (bx1 - 28, by1 - 30), "？", 100, fill=C.PALE, alpha=a0 * (1 - u), anchor="rs")
        if u > 0:
            C.text(d, (bx1 - 28, by1 - 30), val, 100, fill=C.CORAL, alpha=u, anchor="rs")
    # Chiyoda is below the 23-ward average
    a = C.ramp(t, T_AVG, 0.4) * (1 - C.ramp(t, T_MUSA - 0.4, 0.4))
    if a > 0:
        x0 = 40
        C.card(d, (x0 + 120, PY + PH - 250, x0 + PW - 120, PY + PH - 185), a)
        C.text(d, (x0 + PW / 2, PY + PH - 202), "23区の平均 30.4 % より低い", 40, alpha=a, anchor="ms")
    return im, C.credits(CR_AERIAL, CR_SURVEY)


# ---------------------------------------------------------------- scene C: the bar chart
ROWS = [("千代田区", 27.9), ("23区の平均", 30.4), ("武蔵野市", 31.6), ("中野区と豊島区", 39.9)]
CX, CY, CWID = 140, 300, 1640
LABEL_W = 400
VMAX = 45.0


def scene_c(t):
    im = BG.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_C, 0.4)
    C.text(d, (CX, 150), "建物が覆う地面の割合 (グロス建ぺい率)", 52, alpha=a)
    grow = C.ramp(t, T_C + 0.2, 1.0)
    hi = C.ramp(t, T_NT, 0.4)
    rows = []
    for k, (label, v) in enumerate(ROWS):
        if k == 3:
            col = tuple(int(g + (c - g) * hi) for g, c in zip(C.GREY, C.CORAL))
        else:
            col = C.GREY
        rows.append((label, v, col))
    # axis from 0 with ticks every 10 %
    x_axis0 = CX + LABEL_W
    span = CWID - LABEL_W - 200
    y_top, y_bot = CY - 10, CY + len(ROWS) * 110 + 10
    for p in range(0, 50, 10):
        xx = x_axis0 + span * p / VMAX
        d.line((xx, y_top, xx, y_bot), fill=(90, 100, 124, int(160 * a)), width=2 if p else 4)
        C.text(d, (xx, y_bot + 46), f"{p} %", 34, fill=C.PALE, alpha=a, anchor="ms")
    C.hbars(d, CX, CY, CWID, rows, VMAX, row_h=110, size=44, alpha=a, grow=grow, label_w=LABEL_W)
    return im, C.credits(CR_SURVEY + "、武蔵野市は令和4年 多摩・島しょ地域")


# ---------------------------------------------------------------- scene D: the Chiyoda still, full frame
CHIYODA = C.still("chiyoda")
D_FOCUS = (0.45, 0.75)
D_ZOOM = (1.0, 1.12)
LABELS_D = [  # (text, x, y in the still, time)
    ("皇居", 760, 790, T_PAL),
    ("広い道路", 860, 470, T_ROADW),
    ("北の丸公園", 420, 470, T_PARKW),
    ("丸の内のビル", 1250, 790, T_BLDG),
]


def scene_d(t):
    t1 = ch.end(7) + 0.4
    im = C.push(CHIYODA, t, T_D, t1, zoom=D_ZOOM, focus=D_FOCUS).convert("RGB")
    u = C.ease((t - T_D) / max(0.1, t1 - T_D))
    z = D_ZOOM[0] + (D_ZOOM[1] - D_ZOOM[0]) * u
    ox, oy = (W - W / z) * D_FOCUS[0], (H - H / z) * D_FOCUS[1]
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, H - 160, W, H), fill=(0, 0, 0, 110))     # keep the subtitles readable on the photo
    for s, x, y, tl in LABELS_D:
        a = C.ramp(t, tl, 0.35)
        if a <= 0:
            continue
        px, py = (x - ox) * z, (y - oy) * z
        col = C.CORAL if s == "丸の内のビル" else C.WHITE
        C.text(d, (px, py), s, 56, fill=col, alpha=a, anchor="mm", stroke=7)
    return im, C.credits(CR_AERIAL)


# ---------------------------------------------------------------- scene E: a street of houses, about 30 %
HOUSE = C.irasutoya("tatemono_jutakugai.png", 600)


def scene_e(t):
    im = BG.copy()
    a = C.ramp(t, T_E, 0.5)
    h = HOUSE.copy()
    if a < 1:
        h.putalpha(h.split()[3].point(lambda p: int(p * a)))
    im.paste(h, (110, 250 + C.bob(t, amp=5)), h)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (110 + HOUSE.width / 2, 190), "戸建ての家が並ぶ街", 52, alpha=C.ramp(t, T_HOUSE, 0.4), anchor="ms")
    b = C.ramp(t, T_3W, 0.4)
    if b > 0:
        C.card(d, (960, 300, 1820, 760), b)
        C.text(d, (1390, 400), "屋根の下の地面", 52, alpha=b, anchor="ms")
        C.text(d, (1390, 620), "およそ3割", 150, fill=C.CORAL, alpha=b, anchor="ms")
        C.text(d, (1390, 710), "戸建ての多い街の中央値 29.9 %", 40, fill=C.PALE, alpha=b, anchor="ms", bold=True)
    return im, C.credits(CR_IRASUTO + " (https://www.irasutoya.com/)", C.CREDIT_PLATEAU)


# ---------------------------------------------------------------- frame
def frame(t):
    if t < T_B:
        im, cr = scene_a(t)
    elif t < T_C:
        im, cr = scene_b(t)
    elif t < T_D:
        im, cr = scene_c(t)
    elif t < T_E:
        im, cr = scene_d(t)
    else:
        im, cr = scene_e(t)
    d = ImageDraw.Draw(im, "RGBA")
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch03.mp4"))
