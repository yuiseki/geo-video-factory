"""Chapter 5: 郊外の割合で並べると (layout 3/4, Tama's urbanisation area 23.1 % -> 32 km; layout 4/4, Machida
17.2 % -> 37 km, 4,004 km2, larger than Saitama prefecture; Hachioji is reached by none of the four layouts).

The map runs on from chapter 4 (the same drawing code, the same state at the cut: 28 km circle, labels, tag 2/4).
Cards sit over the dimmed map between the map beats, so the map never leaves the screen.

Scenes
  A  0.0-20.3   card over the map: 100 cells per layout, buildings in coral (今の23区 30.4 %, then 多摩 23.1 %)
  B  20.3-27.1  map: the floor grows from 28 to 32 km at 「半径」, 立川 and 春日部 light up
  C  27.1-33.1  card over the map: the third square, 町田市 17.2 %
  D  33.1-41.5  map: 32 -> 37 km (stop and hold), 千葉市役所 turns yellow, 相模原 and 入間 light up
  E  41.5-48.9  card: the 37 km disc and Saitama prefecture at the same scale (4,004 km2 > 3,798 km2)
  F  48.9-end   map: 八王子市役所 still grey, あと 2 km; the four circles of the four layouts

  python render.py            -> candidates/ch05.mp4
  python render.py --stills 2 -> out/stills.jpg
  python render.py --prep     -> data/saitama.json (needs duckdb: uv run --with duckdb ...)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

W, H = C.W, C.H
ADMIN = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet")


def prep():
    """Saitama prefecture's outline (dissolved already in the prefectures table), in km round its centroid."""
    import duckdb
    from shapely import wkb
    from shapely.affinity import affine_transform
    c = duckdb.connect()
    c.execute("SET memory_limit='2GB'")
    g = wkb.loads(bytes(c.execute(f"select geometry from '{ADMIN}' where pref='埼玉県'").fetchone()[0]))
    lon0, lat0 = g.centroid.x, g.centroid.y
    kx, ky = 111.320 * math.cos(math.radians(lat0)), 110.574
    gk = affine_transform(g, [kx, 0, 0, ky, -lon0 * kx, -lat0 * ky]).simplify(0.15)
    polys = list(gk.geoms) if gk.geom_type == "MultiPolygon" else [gk]
    rings = [[[round(v, 3) for v in p] for p in poly.exterior.coords] for poly in polys if poly.area > 0.5]
    (HERE / "data").mkdir(exist_ok=True)
    (HERE / "data" / "saitama.json").write_text(json.dumps(
        {"source": "jp-admin-2026-09 prefectures.parquet (令和2年国勢調査 小地域境界 e-Stat、アドレス・ベース・レジストリ、CC BY 4.0)",
         "units": "km east/north of the centroid", "centroid": [lon0, lat0], "area_km2": gk.area, "rings": rings}))


if __name__ == "__main__" and "--prep" in sys.argv:
    prep()
    sys.exit(0)

ch = C.Chapter(5)

# ---------------------------------------------------------------- timing
T_A_IN = ch.at(0, "イマノ")
T_SUBURB = ch.at(1, "コオガイクライノ")
T_TAG3 = ch.at(2, "サントオリメワ")
T_TAMA = ch.at(2, "タマノ")
T_231 = ch.at(2, "ニジュウ")
T_A_OUT = ch.end(2) + 0.1
T_32 = ch.at(3, "ハンケエ")
T_TACHI = ch.at(3, "タチカワヤ")
T_KASU = ch.at(3, "カスカベマデ")
T_TAG4 = ch.at(4, "ヨント")
T_C_IN = ch.at(4, "サラニ")
T_MACHI = ch.at(4, "マチダシノ")
T_172 = ch.at(4, "ジュウ")
T_C_OUT = ch.end(4) + 0.15
T_37 = ch.at(5, "ハンケエ")
T_CHIBA = ch.at(5, "チバシヤクショオ")
T_SAGA = ch.at(5, "サガミハラヤ")
T_IRUMA = ch.at(5, "イルマニマデ")
T_E_IN = ch.at(6)
T_4004 = ch.at(6, "ヨンセン")
T_SAI = ch.at(6, "サイタマケンノ")
T_E_OUT = ch.end(6) + 0.2
T_HACHI = ch.at(7, "ハチオオジシヤクショニワ")
T_FOUR = ch.at(8, "ヨントオリノ")
T_HACHI2 = ch.at(8, "ハチオオジニワ")

CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_PLATEAU, "建ぺい率: " + C.CREDIT_SURVEY)
CR_CELLS = C.credits("建ぺい率: " + C.CREDIT_SURVEY, C.CREDIT_GSI)
CR_SAITAMA = C.credits(C.CREDIT_PLATEAU, "埼玉県の境界: 国勢調査の小地域 (総務省統計局) とアドレス・ベース・レジストリ (デジタル庁) をもとに作成",
                       "埼玉県の面積: 埼玉県", C.CREDIT_GSI)


def out_ease(u):
    u = min(max(u, 0.0), 1.0)
    return 1 - (1 - u) ** 3


def bump(t, t0, d=0.45):
    u = (t - t0) / d
    return math.sin(math.pi * u) if 0 < u < 1 else 0.0


def fade(img, a):
    if a >= 0.999:
        return img
    im = img.copy()
    im.putalpha(im.split()[3].point(lambda p: int(p * a)))
    return im


# ================================================================ the map (the same block in ch04 and ch05)
SHIFT = 30        # the map sits 30 px higher so that the 37 km circle clears the subtitles; the credit bar covers the gap
R_ANGLE = math.radians(-60)       # the radius line points down-right, over Tokyo Bay and Boso (no town labels there)


class Map:
    def __init__(self):
        self.k = C.KantoMap()
        base = self.k.base()
        self.k.draw_wards(base, 1.0)
        img = Image.new("RGBA", (W, H), (16, 16, 20, 255))
        img.alpha_composite(base, (0, 0), (0, SHIFT))
        self.base = img.convert("RGB")
        self.cx, self.cy = self.k.cx, self.k.cy - SHIFT

    def xy(self, place):
        p = C.PLACES[place]
        x, y = self.k.xy(p["lon"], p["lat"])
        return x, y - SHIFT

    def px(self, r_km):
        return self.k.km(r_km)

    def zoom(self, im, z):
        if z <= 1.0001:
            return im
        cw, chh = W / z, H / z
        x0 = min(max(self.cx - cw / 2, 0), W - cw)
        y0 = min(max(self.cy - chh / 2, 0), H - chh)
        return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + chh))).resize((W, H), Image.BILINEAR)

    def disc(self, d, r_km, a=1.0):
        r = self.px(r_km)
        d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), fill=C.CORAL + (int(255 * 0.30 * a),))

    def ring(self, d, r_km, width=7, a=1.0):
        r = self.px(r_km)
        A = int(255 * a)
        for w_, c in ((width + 5, (0, 0, 0, A // 3)), (width, C.CYAN + (A,))):
            d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), outline=c, width=w_)

    def radius(self, d, r_km, label, a=1.0, label_a=None):
        """The radius line from the palace, and the label 平屋の東京 半径 N km at its end."""
        if a <= 0.01:
            return
        r = self.px(r_km)
        ex, ey = self.cx + r * math.cos(R_ANGLE), self.cy - r * math.sin(R_ANGLE)
        d.line((self.cx, self.cy, ex, ey), fill=(0, 0, 0, int(90 * a)), width=9)
        d.line((self.cx, self.cy, ex, ey), fill=C.CYAN + (int(255 * a),), width=5)
        la = a if label_a is None else label_a
        C.text(d, (ex + 22, ey + 6), label, 50, fill=C.CYAN, alpha=la, anchor="lm", stroke=7)

    def rings_spill(self, d, t, t0, a=1.0):
        """The opening's spilling rings: from the wards' edge outwards, never stopping (no answer)."""
        if t < t0 or a <= 0.01:
            return
        speed, gap, r0 = 6.0, 9.0, 13.0
        s = (t - t0) * speed
        for j in range(12):
            km = r0 + s - j * gap
            if km < r0 or km > 95:
                continue
            r = km * self.k.px_km
            al = int(245 * a * min(1, (km - r0) / 3) * max(0, 1 - (km - r0) / 70))
            for w_, c in ((12, (0, 0, 0, al // 3)), (7, C.CYAN + (al,))):
                d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), outline=c, width=w_)

    def label(self, d, place, s, colour, a, side="above", size=42, scale=1.0, lift=0.0, dot=True):
        if a <= 0.01:
            return
        x, y = self.xy(place)
        if dot:
            r = 11 * scale
            d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0, int(200 * a)))
            d.ellipse((x - r, y - r, x + r, y + r), fill=tuple(colour[:3]) + (int(255 * a),))
        sz = int(round(size * scale))
        if side == "above":
            C.text(d, (x, y - 26 - lift), s, sz, fill=colour, anchor="ms", alpha=a, stroke=6)
        elif side == "below":
            C.text(d, (x, y + 30 + sz * 0.8 - lift), s, sz, fill=colour, anchor="ms", alpha=a, stroke=6)
        elif side == "left":
            C.text(d, (x - 24, y - lift), s, sz, fill=colour, anchor="rm", alpha=a, stroke=6)
        else:
            C.text(d, (x + 24, y - lift), s, sz, fill=colour, anchor="lm", alpha=a, stroke=6)


def mix(c0, c1, u):
    return tuple(int(a + (b - a) * u) for a, b in zip(c0[:3], c1[:3]))


def draw_labels(m, d, t, timeline):
    """timeline: {place: [(t, text, colour, side, alpha, pop)]}. Each change crossfades in 0.35 s; the first one
    rises into place like the opening's 「？」. pop: the label swells once (only what the narration points at)."""
    for place, states in timeline.items():
        i = -1
        for k, st in enumerate(states):
            if t >= st[0]:
                i = k
        if i < 0:
            continue
        ts, s, col, side, al, pop = states[i]
        u = C.ramp(t, ts, 0.35)
        sc = 1 + 0.18 * bump(t, ts, 0.5) if pop else 1.0
        size = 46 if s.endswith("？") else 42
        if i == 0:
            m.label(d, place, s, col, al * u, side, size, sc, lift=14 * (1 - u))
            continue
        ps, pcol, pside, pal = states[i - 1][1:5]
        if u < 1:
            psize = 46 if ps.endswith("？") else 42
            m.label(d, place, ps, pcol, pal * (1 - u), pside, psize, 1.0, dot=False)
        # the dot changes colour in place; the text crossfades
        if u >= 1:
            m.label(d, place, s, col, al, side, size, sc)
        else:
            x, y = m.xy(place)
            cc = mix(pcol, col, u)
            aa = pal + (al - pal) * u
            d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(0, 0, 0, int(200 * aa)))
            d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=cc + (int(255 * aa),))
            m.label(d, place, s, col, al * u, side, size, sc, dot=False)


# ---------------------------------------------------------------- the map's state in chapter 5
MAP = Map()
R2, R3, R4 = (C.LAYOUTS[k][2] for k in (1, 2, 3))      # 28.3, 32.4, 37.3 km (PLATEAU floor)
R1 = C.LAYOUTS[0][2]
DIM = 0.55
LABELS = {   # the first state is chapter 4's last
    "さいたま市役所": [(-9, "さいたま市役所 内側", C.YELLOW, "above", 1.0, False), (T_32, "さいたま市役所 内側", C.YELLOW, "above", DIM, False)],
    "八王子市役所": [(-9, "八王子市役所 まだ", C.GREY, "left", 1.0, False),
                  (T_HACHI, "八王子市役所 まだ", C.GREY, "left", 1.0, True),
                  (T_HACHI2, "八王子市役所 まだ", C.GREY, "left", 1.0, True)],
    "横浜市役所 (関内)": [(-9, "横浜の関内", C.YELLOW, "below", 1.0, False), (T_32, "横浜の関内", C.YELLOW, "below", DIM, False)],
    "千葉市役所": [(-9, "千葉市役所 まだ", C.GREY, "below", 1.0, False), (T_CHIBA, "千葉市役所", C.YELLOW, "below", 1.0, True)],
    "所沢市役所": [(-9, "所沢", C.YELLOW, "above", 1.0, False), (T_32, "所沢", C.YELLOW, "above", DIM, False)],
    "柏市役所": [(-9, "柏", C.YELLOW, "above", 1.0, False), (T_32, "柏", C.YELLOW, "above", DIM, False)],
    "幕張 (千葉市美浜区)": [(-9, "千葉の幕張", C.YELLOW, "above", 1.0, False), (T_32, "千葉の幕張", C.YELLOW, "above", DIM, False)],
    "立川市役所": [(T_TACHI, "立川", C.YELLOW, "right", 1.0, True), (T_37, "立川", C.YELLOW, "right", DIM, False)],
    "春日部市役所": [(T_KASU, "春日部", C.YELLOW, "above", 1.0, True), (T_37, "春日部", C.YELLOW, "above", DIM, False)],
    "相模原市中央区": [(T_SAGA, "相模原", C.YELLOW, "left", 1.0, True)],
    "入間市役所": [(T_IRUMA, "入間", C.YELLOW, "left", 1.0, True)],
}


def r_now(t):
    if t < T_32:
        return R2
    if t < T_37:
        return R2 + (R3 - R2) * out_ease((t - T_32) / 1.2)
    return R3 + (R4 - R3) * out_ease((t - T_37) / 1.4)


def map_frame(t):
    im = MAP.base.copy()
    d = ImageDraw.Draw(im, "RGBA")
    r = r_now(t)
    MAP.disc(d, r)
    # the earlier edges stay, thin
    if t >= T_32:
        MAP.ring(d, R2, 3, 0.6 * C.ramp(t, T_32, 0.4))
    if t >= T_37:
        MAP.ring(d, R3, 3, 0.6 * C.ramp(t, T_37, 0.4))
    if t >= T_FOUR:
        MAP.ring(d, R1, 3, 0.6 * C.ramp(t, T_FOUR, 0.5))
    MAP.ring(d, r, 7)
    # the radius label: the number changes only once the circle has stopped
    if t < T_32:
        MAP.radius(d, r, "平屋の東京 半径28 km")
    elif t < T_37:
        u = C.ramp(t, T_32 + 1.3, 0.4)
        MAP.radius(d, r, "平屋の東京 半径28 km", 1.0, 1 - C.ramp(t, T_32, 0.2))
        MAP.radius(d, r, "平屋の東京 半径32 km", 1.0, u)
    else:
        u = C.ramp(t, T_37 + 1.6, 0.5)
        MAP.radius(d, r, "平屋の東京 半径32 km", 1.0, 1 - C.ramp(t, T_37, 0.2))
        MAP.radius(d, r, "平屋の東京 半径37 km", 1.0, u)
    draw_labels(MAP, d, t, LABELS)
    a = C.ramp(t, T_HACHI + 0.6, 0.4)
    if a > 0:
        x, y = MAP.xy("八王子市役所")
        C.text(d, (x - 24, y + 56), "あと 2 km", 42, fill=C.GREY, alpha=a, anchor="rm", stroke=6)
    return im


def veil(im, a):
    lay = Image.new("RGB", (W, H), (22, 22, 29))
    return Image.blend(im, lay, 0.88 * a)


# ---------------------------------------------------------------- cards: 100 cells per layout
SQ = [  # (label, cells, value, t label, t fill)
    ("今の23区", 30, "30.4 %", T_A_IN, T_A_IN + 0.3),
    ("多摩の市街化区域", 23, "23.1 %", T_TAMA, T_231),
    ("町田市", 17, "17.2 %", T_MACHI, T_172),
]
CELL, GAP = 30, 5
SQW = 10 * CELL + 9 * GAP


def cells(d, t, a, n_show):
    C.text(d, (W / 2, 250), "建物が覆う地面 (土地を100マスにすると)", 46, alpha=a, anchor="ms")
    for j, (label, n, val, tl, tf) in enumerate(SQ):
        if j >= n_show:
            break
        cx = 400 + j * 560
        x0, y0 = cx - SQW / 2, 320
        appear = a if j == 0 else a * (C.ramp(t, T_SUBURB, 0.4) if j == 1 else C.ramp(t, T_C_IN, 0.4))
        if appear <= 0:
            continue
        fill = C.ramp(t, tf, 0.6)
        for i in range(100):
            r, c = divmod(i, 10)
            x, y = x0 + c * (CELL + GAP), y0 + r * (CELL + GAP)
            on = i < n and C.ramp(t, tf + i * 0.015, 0.25) > 0
            u = C.ramp(t, tf + i * 0.015, 0.25) if i < n else 0
            col = tuple(int(g + (am - g) * u) for g, am in zip((56, 56, 64), C.CORAL))
            d.rectangle((x, y, x + CELL, y + CELL), fill=col + (int(255 * appear),))
        lab = C.ramp(t, tl, 0.4)
        if j == 1 and t < T_TAMA:
            C.text(d, (cx, y0 + SQW + 70), "郊外", 50, fill=C.PALE, alpha=appear, anchor="ms")
            C.text(d, (cx, y0 + SQW + 160), "？", 80, fill=C.PALE, alpha=appear, anchor="ms")
        elif j == 2 and t < T_MACHI:
            C.text(d, (cx, y0 + SQW + 160), "？", 80, fill=C.PALE, alpha=appear, anchor="ms")
        else:
            C.text(d, (cx, y0 + SQW + 70), label, 50, alpha=appear * (lab if j else 1), anchor="ms")
            C.text(d, (cx, y0 + SQW + 160), val, 84, fill=C.CORAL, alpha=appear * fill, anchor="ms")


def card_cells(t, base, a, n_show):
    im = veil(base, a)
    d = ImageDraw.Draw(im, "RGBA")
    cells(d, t, a, n_show)
    return im


# ---------------------------------------------------------------- card: the 37 km disc and Saitama, same scale
SAI = json.loads((HERE / "data" / "saitama.json").read_text())
S = 5.2                       # px per km in the card
DISC_C = (560, 520)
SAI_C = (1330, 520)


def card_saitama(t, base, a):
    im = veil(base, a)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay, "RGBA")
    C.text(d, (W / 2, 220), "同じ縮尺で比べると", 46, alpha=a, anchor="ms")
    u = C.ramp(t, T_4004, 0.5)
    if u > 0:
        r = R4 * S
        x, y = DISC_C
        d.ellipse((x - r, y - r, x + r, y + r), fill=C.CORAL + (int(90 * u),), outline=C.CYAN + (int(255 * u),), width=6)
        C.text(d, (x, y + r + 70), "平屋の東京 (並べ方 4/4)", 44, alpha=u, anchor="ms")
        C.text(d, (x, y + r + 160), "4,004 km²", 88, fill=C.CYAN, alpha=u, anchor="ms")
    v = C.ramp(t, T_SAI, 0.5)
    if v > 0:
        for ring in SAI["rings"]:
            pts = [(SAI_C[0] + px * S, SAI_C[1] - py * S) for px, py in ring]
            d.polygon(pts, fill=C.WHITE + (int(70 * v),), outline=C.WHITE + (int(255 * v),), width=4)
        C.text(d, (SAI_C[0], DISC_C[1] + R4 * S + 70), "埼玉県", 44, alpha=v, anchor="ms")
        C.text(d, (SAI_C[0], DISC_C[1] + R4 * S + 160), "3,798 km²", 88, alpha=v, anchor="ms")
        C.text(d, (945, DISC_C[1] + R4 * S + 150), ">", 96, alpha=C.ramp(t, T_SAI + 0.6, 0.4), anchor="ms")
    im = im.convert("RGBA")
    im.alpha_composite(lay)
    return im.convert("RGB")


# ---------------------------------------------------------------- frame
def frame(t):
    base = map_frame(t)
    if t < T_A_OUT + 0.4:
        a = C.ramp(t, T_A_IN - 0.3, 0.5) * (1 - C.ramp(t, T_A_OUT, 0.4))
        im, cr = (card_cells(t, base, a, 2), CR_CELLS) if a > 0 else (base, CR_MAP)
    elif T_C_IN - 0.1 <= t < T_C_OUT + 0.4:
        a = C.ramp(t, T_C_IN, 0.4) * (1 - C.ramp(t, T_C_OUT, 0.4))
        im, cr = card_cells(t, base, a, 3), CR_CELLS
    elif T_E_IN - 0.1 <= t < T_E_OUT + 0.4:
        a = C.ramp(t, T_E_IN, 0.4) * (1 - C.ramp(t, T_E_OUT, 0.4))
        im, cr = card_saitama(t, base, a), CR_SAITAMA
    else:
        im, cr = base, CR_MAP
    d = ImageDraw.Draw(im, "RGBA")
    n = 4 if t >= T_TAG4 else 3 if t >= T_TAG3 else 2
    C.layout_tag(d, n)
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


if __name__ == "__main__":
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
    elif "--at" in sys.argv:
        for s in sys.argv[sys.argv.index("--at") + 1:]:
            frame(float(s)).convert("RGB").save(HERE / "out" / f"at_{s}.jpg", quality=88)
    else:
        print(C.render(frame, ch, HERE / "candidates" / "ch05.mp4"))
