"""Chapter 2 「床を隙間なく敷くと」 (73.5 s).

    python render.py              # candidates/ch02.mp4
    python render.py --stills 2   # out/stills.jpg (every 2 s)
    python render.py --land       # (once) the land mask of the map, from the municipality boundaries (needs duckdb)

Scenes:
    map    0.0 - 29.4  the Kanto map pushes in on the 23 wards; corner tag 並べ方 1/4 on 「4通り」;
                       the coral floor grows round the palace on 「床を円く敷いていくと」 and stops at 15.2 km on
                       「敷き終わりました」 (land only: the floor is not laid on Tokyo Bay, as in trial/land_circle.py);
                       the cyan edge, 「平屋の東京 半径15 km」; then the white 23 wards are drawn over it.
    card  29.4 - 37.8  23区の土地 (white square, 629 km2) and 23区の床 (coral square, 689 km2): 「23区の 1.1 倍」.
    3D    37.8 - 41.1  the opening's Nishi-Shinjuku (before sinking), dimmed: 「東京は 高い街？」
    card  41.1 - 46.4  「23区の建物 平均 2.6 階建て」
    chart 46.4 - end   floor share by storey band, 0-based; the spoken band in coral; bracket 77 % over <= 10 storeys.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import CORAL, CYAN, GREY, PALE, WHITE, W, H  # noqa: E402

CACHE = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "ch02"
LAND = CACHE / "land_mask.png"
ADMIN = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"

ch = C.Chapter(2)
R_FLAT = C.LAYOUTS[0][2]            # 15.2 km (PLATEAU floor, land only)
Z_MAX = 1.6

# ---------------------------------------------------------------- timing (from the narration)
T_TAG = ch.at(1, "ヨントオリ")                 # 並べ方 1/4
T_ZOOM = (0.6, ch.at(1, "マズ"))             # push in on the 23 wards
T_PALACE = ch.at(2, "コオキョオ")
T_GROW0 = ch.at(2, "ユカオ")                  # 床を円く敷いていくと
T_GROW1 = ch.at(2, "シキオワリマシタ")          # 敷き終わりました
T_SAME = ch.at(3, "ニジュウサンクト")           # 今の23区と
T_CARD1 = ch.lines[4]["start"] - 0.2
T_X11 = ch.at(4, "イッテン")
T_3D = ch.lines[5]["start"] - 0.2
T_DEMO = ch.at(5, "デモ") - 0.1
T_26 = ch.at(5, "ニイテン")
T_CHART = ch.lines[6]["start"] - 0.2
T_B2 = ch.at(7, "ニカイダテノ")
T_B35 = ch.at(7, "サンガイカラ")
T_B10 = ch.lines[8]["start"]
T_77 = ch.at(8, "ヨン")

# floor share by storey band (research/findings.md, 結果 (1); PLATEAU)
BANDS = [("1 階", 1.7), ("2 階", 22.7), ("3〜5 階", 31.4), ("6〜10 階", 21.4),
         ("11〜19 階", 13.8), ("20〜39 階", 6.5), ("40 階以上", 2.4)]

CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_PLATEAU, C.CREDIT_ADMIN)
CR_CARD1 = C.credits(C.CREDIT_PLATEAU, C.CREDIT_SURVEY)
CR_3D = C.credits(C.CREDIT_PP)
CR_26 = C.credits(C.CREDIT_SURVEY)
CR_CHART = C.credits(C.CREDIT_PLATEAU)


# ---------------------------------------------------------------- the land mask (once)
def build_land():
    import duckdb
    import shapely
    KM = C.KantoMap()
    con = duckdb.connect()
    con.execute("load spatial")
    con.execute("set memory_limit='2GB'")
    rows = con.execute(f"""select ST_AsWKB(geometry) from '{ADMIN}'
        where pref in ('東京都', '神奈川県', '埼玉県', '千葉県', '茨城県')
          and ST_Intersects(geometry, ST_MakeEnvelope(139.30, 35.30, 140.25, 36.05))""").fetchall()
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for (g,) in rows:
        geom = shapely.from_wkb(bytes(g))
        for poly in getattr(geom, "geoms", [geom]):
            for k, ring in enumerate([poly.exterior] + list(poly.interiors)):
                a = np.asarray(ring.coords)
                x, y = C.thumbs.to_px(C.VIEW, a[:, 0], a[:, 1])
                d.polygon(list(zip(x.tolist(), y.tolist())), fill=255 if k == 0 else 0)
    CACHE.mkdir(parents=True, exist_ok=True)
    m.save(LAND)
    print("land mask:", LAND, len(rows), "municipalities", "palace px", KM.cx, KM.cy)


# ---------------------------------------------------------------- the map scene
KM = C.KantoMap()
_map_base = KM.base()
KM.draw_wards(_map_base, 1.0)            # wards fill + edge on the photo (before the floor)
_edge = KM._edge.copy()                  # the wards' white edge again, over the floor
_land = Image.open(LAND).convert("L") if LAND.exists() else None
_zcache: dict = {}


def zoom_at(t):
    return 1.0 + (Z_MAX - 1.0) * C.ease((t - T_ZOOM[0]) / (T_ZOOM[1] - T_ZOOM[0]))


def crop_box(z):
    cw, chh = W / z, H / z
    x0 = min(max(KM.cx - cw / 2, 0), W - cw)
    y0 = min(max(KM.cy - chh / 2, 0), H - chh)
    return x0, y0


def zoomed_layers(z):
    key = round(z, 4)
    if key not in _zcache:
        if len(_zcache) > 4 and z < Z_MAX:
            _zcache.clear()
        _zcache[key] = (KM.zoomed(_map_base, z), KM.zoomed(_edge, z), KM.zoomed(_land, z) if _land else None)
    return _zcache[key]


def radius_at(t):
    if t < T_GROW0:
        return 0.0
    u = min(1.0, (t - T_GROW0) / (T_GROW1 - T_GROW0))
    return R_FLAT * (1 - (1 - u) ** 2)            # eases out, stops on 「敷き終わりました」


def map_frame(t):
    z = zoom_at(t)
    base, edge, land = zoomed_layers(z)
    im = base.copy()
    x0, y0 = crop_box(z)
    cx, cy = (KM.cx - x0) * z, (KM.cy - y0) * z
    r_km = radius_at(t)
    r = KM.km(r_km) * z
    if r > 1:
        circ = Image.new("L", (W, H), 0)
        ImageDraw.Draw(circ).ellipse((cx - r, cy - r, cx + r, cy + r), fill=150)
        if land is not None:
            circ = Image.fromarray((np.asarray(circ, np.uint16) * np.asarray(land, np.uint16) // 255).astype(np.uint8))
        lay = Image.new("RGBA", (W, H), CORAL + (0,))
        lay.putalpha(circ)
        im.alpha_composite(lay)
        # the 23 wards over the floor: faint while it grows, bright on 「今の23区と」
        im.alpha_composite(Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 0)), edge,
                                       0.5 + 0.5 * C.ramp(t, T_SAME - 0.2, 0.4)))
    d = ImageDraw.Draw(im, "RGBA")
    # the palace, until the floor covers it
    a_p = C.ramp(t, T_PALACE - 0.2) * (1 - C.ramp(t, T_GROW0 + 0.8, 0.5))
    if a_p > 0.01:
        d.ellipse((cx - 11, cy - 11, cx + 11, cy + 11), fill=(0, 0, 0, int(200 * a_p)))
        d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=WHITE + (int(255 * a_p),))
        C.text(d, (cx, cy - 26), "皇居", 44, anchor="ms", alpha=a_p, stroke=6)
    if r > 1:
        for rr, w_, c in ((r + 4, 5, (0, 0, 0, 90)), (r, 7, CYAN + (255,))):
            d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c, width=w_)
        # the radius and its label once it stops
        a_l = C.ramp(t, T_GROW1, 0.4)
        if a_l > 0.01:
            ang = math.radians(-38)
            ex, ey = cx + r * math.cos(ang), cy + r * math.sin(ang)
            d.line((cx, cy, ex, ey), fill=(0, 0, 0, int(140 * a_l)), width=9)
            d.line((cx, cy, ex, ey), fill=CYAN + (int(255 * a_l),), width=5)
            d.ellipse((cx - 7, cy - 7, cx + 7, cy + 7), fill=CYAN + (int(255 * a_l),))
            lx, ly = ex + 30, ey - 20
            if a_l > 0.02:
                C.card(d, (lx - 18, ly - 64, lx + 520, ly + 20), a_l)
            C.text(d, (lx, ly), "平屋の東京 半径15 km", 52, fill=CYAN, anchor="ls", alpha=a_l)
    return im, CR_MAP


# ---------------------------------------------------------------- the 1.1 card
def card11_frame(t):
    im = C.dark_bg()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_CARD1, 0.4)
    # squares to scale: 1 km2 -> s px^2
    side = lambda km2: math.sqrt(km2) * 16.5
    s_land, s_floor = side(628.8), side(688.7)
    base_y = 720
    xl = 170
    d.rectangle((xl, base_y - s_land, xl + s_land, base_y), outline=WHITE + (int(255 * a),), width=6,
                fill=(255, 255, 255, int(40 * a)))
    C.text(d, (xl + s_land / 2, base_y + 70), "23区の土地", 46, anchor="ms", alpha=a)
    C.text(d, (xl + s_land / 2, base_y + 124), "629 km²", 44, fill=PALE, anchor="ms", alpha=a)
    a2 = C.ramp(t, ch.at(4, "ニジュウサンクノ"), 0.5)
    xf = xl + s_land + 120
    d.rectangle((xf, base_y - s_floor, xf + s_floor, base_y), fill=CORAL + (int(230 * a2),))
    C.text(d, (xf + s_floor / 2, base_y + 70), "23区の床を全部敷くと", 46, fill=CORAL, anchor="ms", alpha=a2)
    C.text(d, (xf + s_floor / 2, base_y + 124), "689 km²", 44, fill=PALE, anchor="ms", alpha=a2)
    a3 = C.ramp(t, T_X11 - 0.15, 0.3)
    if a3 > 0.01:
        sc = 1 + 0.15 * (1 - C.ease((t - T_X11 + 0.15) / 0.35))
        x3 = xf + s_floor + 90
        C.text(d, (x3, 470), "23区の", 64, anchor="ls", alpha=a3)
        C.text(d, (x3, 640), "1.1 倍", int(150 * sc), fill=CORAL, anchor="ls", alpha=a3)
    return im, CR_CARD1


# ---------------------------------------------------------------- "tall city?" and 2.6
_tall = None


def tall_frame(t):
    global _tall
    if _tall is None:
        _tall = C.sink_frame(0)
    im = C.push(_tall, t, T_3D, T_DEMO, zoom=(1.0, 1.06), focus=(0.45, 0.4))
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 110))
    im.alpha_composite(shade)
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_3D + 0.6, 0.4)
    if a > 0.01:
        C.card(d, (560, 360, 1360, 600), a)
    C.text(d, (W / 2, 520), "東京は 高い街？", 110, anchor="ms", alpha=a)
    return im, CR_3D


def avg_frame(t):
    im = C.dark_bg()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_DEMO, 0.3)
    C.text(d, (W / 2, 330), "23区の建物を平均すると", 64, anchor="ms", alpha=a)
    a2 = C.ramp(t, T_26 - 0.1, 0.3)
    if a2 > 0.01:
        sc = 1 + 0.12 * (1 - C.ease((t - T_26 + 0.1) / 0.4))
        C.text(d, (W / 2, 610), "2.6 階建て", int(160 * sc), fill=CORAL, anchor="ms", alpha=a2)
    return im, CR_26


# ---------------------------------------------------------------- the chart
def chart_frame(t):
    im = C.dark_bg()
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_CHART, 0.35)
    C.text(d, (110, 128), "23区の床は、どの高さの建物にある？", 52, anchor="ls", alpha=a)
    C.text(d, (110, 186), "建物の階数ごとの、23区の床の割合", 36, fill=PALE, anchor="ls", alpha=a, bold=True)
    grow = C.ease((t - T_CHART - 0.3) / 1.4)
    if t >= T_B10:
        hot = {0, 1, 2, 3}
    elif t >= T_B35:
        hot = {2}
    elif t >= T_B2:
        hot = {1}
    else:
        hot = set()
    rows = [(lab, v, CORAL if k in hot else GREY) for k, (lab, v) in enumerate(BANDS)]
    x, y, w, row_h, label_w = 110, 236, 1480, 92, 280
    # axis from 0
    d.line((x + label_w, y + 4, x + label_w, y + row_h * len(BANDS)), fill=PALE + (int(200 * a),), width=3)
    C.text(d, (x + label_w, y + row_h * len(BANDS) + 38), "0 %", 30, fill=PALE, anchor="ms", alpha=a, bold=True)
    C.hbars(d, x, y, w, rows, 31.4, row_h=row_h, size=40, alpha=a, grow=grow, label_w=label_w)
    # the bracket over the bands up to 10 storeys
    a7 = C.ramp(t, T_77 - 0.1, 0.35)
    if a7 > 0.01:
        bx = x + label_w + (w - label_w - 200) + 200      # right of the longest bar and its number
        y0, y1 = y + 12, y + row_h * 4 - 14
        col = CORAL + (int(255 * a7),)
        d.line((bx - 24, y0, bx, y0, bx, y1, bx - 24, y1), fill=col, width=7, joint="curve")
        d.line((bx, (y0 + y1) / 2, bx + 22, (y0 + y1) / 2), fill=col, width=7)
        C.text(d, (bx + 40, (y0 + y1) / 2 - 40), "10 階建てまで", 36, fill=CORAL, anchor="ls", alpha=a7, bold=True)
        C.text(d, (bx + 36, (y0 + y1) / 2 + 76), "77 %", 110, fill=CORAL, anchor="ls", alpha=a7)
    return im, CR_CHART


# ---------------------------------------------------------------- the chapter
def frame(t):
    if t < T_CARD1:
        im, cr = map_frame(t)
    elif t < T_3D:
        im, cr = card11_frame(t)
    elif t < T_DEMO:
        im, cr = tall_frame(t)
    elif t < T_CHART:
        im, cr = avg_frame(t)
    else:
        im, cr = chart_frame(t)
    d = ImageDraw.Draw(im, "RGBA")
    C.layout_tag(d, 1, C.ramp(t, T_TAG - 0.1, 0.35))
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


def main():
    if "--land" in sys.argv:
        build_land()
        return
    if _land is None:
        sys.exit(f"no land mask; run: python render.py --land  ({LAND})")
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
        return
    print(C.render(frame, ch, HERE / "candidates" / "ch02.mp4"))


if __name__ == "__main__":
    main()
