"""Chapter 6 「超高層ビルが無かったら」 (61.9 s).

    python render.py              # candidates/ch06.mp4
    python render.py --stills 2   # out/stills.jpg (every 2 s)
    python render.py --kan7       # (once) Kan-nana from the frozen OSM 23-ward PBF (needs osmium)

Scenes:
    3D    0.0 - 13.7  the opening's Nishi-Shinjuku (before sinking), slow push; 「東京の床の多くは 超高層ビルの中？」;
                      on 「20階建て以上」 the tall towers of this frame are tinted and outlined in amber (approximate:
                      what sinks between the opening's frames 0 and 498, inside a hand-drawn region round the towers);
                      card 「23区の 20階建て以上の建物 918 棟」.
    chart 13.7 - 20.2 one 100 % bar of the 23 wards' floor; the 20+ storey slice (8.9 %) amber, the rest grey; 「9 %」.
    3D   20.2 - 23.8  「超高層ビルを全部消しても」: the opening's sinking frames, shown only inside the towers' region.
    map  23.8 - 29.5  28 km circle faint (今の平屋の東京), the 27 km circle and land-only floor over it.
    card 29.5 - 34.0  irasutoya office building: 「オフィスとお店の床だけを 平屋に」 122 km2.
    map  34.0 - 42.0  zoomed: Kan-nana (OSM) in white, the 11.4 km floor and edge: 「平屋のビル街 半径11 km」.
    chart 42.0 - 49.5 irasutoya houses: the homes' floor, マンション / 戸建て / お店のついた住宅, total 440 km2.
    map  49.5 - end   the 22.5 km floor grows over the 11.4 km circle; both edges cyan, told apart by labels and icons.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import AMBER, CYAN, GREY, PALE, WHITE, W, H  # noqa: E402

CACHE = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "ch06"
KAN7 = CACHE / "kan7.geojson"
PBF = "/sata_hdd_24tb/hf_data/__published/osm-tokyo23-src-2026-08/data/tokyo23-260831.osm.pbf"
LAND = C.REPO / "tmp" / ".cache" / "tokyo-flat-or-tall" / "ch02" / "land_mask.png"   # ch02 --land (read only)

ch = C.Chapter(6)

# numbers (script.md 6, findings.md 結果 (1), trial/out/scenarios.json)
R_NOW = 28.28          # 2/4, today's 23 wards' coverage
R_NOTALL = 26.96       # without the 20+ storey floor
R_OFFICE = 11.4        # offices + commerce 122.4 km2
R_HOMES = 22.5         # homes 440.2 km2
SHARE_TALL = 8.9
HOMES = [("マンション", 264.3), ("戸建て", 130.4), ("お店のついた住宅", 45.4)]

CREDIT_OSM = "道路: © OpenStreetMap contributors (ODbL)"
CREDIT_IRASUTO = "イラスト: いらすとや"
CR_3D = C.credits(C.CREDIT_PP)
CR_CHART = C.credits(C.CREDIT_PLATEAU)
CR_MAP = C.credits(C.CREDIT_GSI, C.CREDIT_PLATEAU, C.CREDIT_ADMIN)
CR_MAP7 = C.credits(C.CREDIT_GSI, C.CREDIT_PLATEAU, C.CREDIT_ADMIN, CREDIT_OSM)
CR_MAP7I = C.credits(C.CREDIT_GSI, C.CREDIT_PLATEAU, C.CREDIT_ADMIN, CREDIT_OSM, CREDIT_IRASUTO)
CR_CARD = C.credits(CREDIT_IRASUTO, C.CREDIT_PLATEAU)

# ---------------------------------------------------------------- timing
T_Q = ch.at(0, "チョオコオソオビルノ")
T_20 = ch.at(1, "ニジュッカイダテ")
T_918 = ch.at(1, "キュウヒャクジュウ")
T_CHART = ch.lines[2]["start"] - 0.2
T_9 = ch.at(2, "ワズカ")
T_SINK = ch.lines[3]["start"] - 0.15
T_MAP1 = ch.at(3, "ヒラヤノ") + 1.2
T_27 = ch.at(3, "ナナキロメエトル")
T_1KM = ch.at(3, "イチキロメエトルアマリシカ")
T_OFFCARD = ch.lines[4]["start"] - 0.15
T_MAP2 = ch.lines[5]["start"] - 0.1
T_11 = ch.at(5, "ハンケエジュウ")
T_K7 = ch.at(5, "カンジョオ")
T_HOMECARD = ch.lines[6]["start"] - 0.1
T_MANSION = ch.at(6, "マンショント")
T_KODATE = ch.at(6, "コダテト")
T_MISE = ch.at(6, "オミセノ")
T_SUM = ch.at(6, "アワセルト")
T_MAP3 = ch.at(6, "ヒラヤノ") - 0.1
T_22 = ch.at(6, "ハンケエ")
T_GROW1 = ch.at(6, "ニキロメエトルオ") + 0.3
T_OFFICEGAI = ch.at(7, "オフィスガイデワナク")
T_IE = ch.at(7, "ヒトノ")

SINK_I0, SINK_I1 = 215, 425


def rgb(im):
    """Blend-safe base: semi-transparent drawing only blends on RGB (Pillow 11.3)."""
    return im.convert("RGB")


def layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


# ---------------------------------------------------------------- Kan-nana (once)
def build_kan7():
    CACHE.mkdir(parents=True, exist_ok=True)
    a, b, g = CACHE / "kan7.osm.pbf", CACHE / "kan7b.osm.pbf", CACHE / "kan7.geojsonl"
    subprocess.run(["osmium", "tags-filter", "-O", "-o", a, PBF, "w/highway=primary,trunk,secondary"], check=True)
    subprocess.run(["osmium", "tags-filter", "-O", "-o", b, a, "w/name=環状七号線", "w/ref=318"], check=True)
    subprocess.run(["osmium", "export", "-O", "-f", "geojsonseq", "-o", g, b], check=True)
    lines = []
    for s in g.read_text().splitlines():
        s = s.strip("\x1e \n")
        if not s:
            continue
        f = json.loads(s)
        p = f["properties"]
        if f["geometry"]["type"] == "LineString" and (p.get("ref") == "318" or p.get("name") == "環状七号線"):
            lines.append({"type": "Feature", "geometry": f["geometry"], "properties": {}})
    KAN7.write_text(json.dumps({"type": "FeatureCollection", "features": lines}))
    print("kan7:", len(lines), "ways")


# ---------------------------------------------------------------- the 3D (opening's frames)
# hand-drawn region round the tall towers of frame 0 (approximate; the card does not claim exact outlines)
TOWER_REGIONS = [
    [(215, 500), (330, 420), (420, 385), (560, 360), (660, 330), (860, 230), (1010, 220), (1140, 330), (1180, 430),
     (1170, 560), (1165, 700), (1160, 880), (1020, 885), (1010, 720), (900, 680), (870, 620), (700, 650),
     (560, 640), (540, 700), (420, 705), (330, 700), (250, 695), (215, 600)],
    [(1300, 420), (1440, 410), (1450, 600), (1305, 610)],           # towers south of the station
    [(1598, 365), (1672, 365), (1672, 535), (1598, 535)],           # the Docomo tower
]
_tall = {}


def tall_assets():
    if not _tall:
        f0 = C.sink_frame(0)
        region = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(region)
        for poly in TOWER_REGIONS:
            dr.polygon(poly, fill=255)
        m = region.filter(ImageFilter.GaussianBlur(14)).point(lambda p: 255 if p > 128 else 0)
        edge = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(7))
        tint = Image.new("RGBA", (W, H), AMBER + (0,))
        tint.putalpha(m.point(lambda p: 60 if p else 0))
        out = Image.new("RGBA", (W, H), AMBER + (0,))
        out.putalpha(edge)
        soft = region.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(10))
        _tall.update(f0=f0, tint=tint, edge=out, soft=soft)
    return _tall


def fade(lay, a):
    l = lay.copy()
    l.putalpha(l.split()[3].point(lambda p: int(p * a)))
    return l


def tall_frame(t):
    A = tall_assets()
    im = A["f0"].copy()
    a_h = C.ramp(t, T_20 - 0.1, 0.5)
    if a_h > 0.01:
        im.alpha_composite(fade(A["tint"], a_h))
        im.alpha_composite(fade(A["edge"], a_h))
    im = C.push(im, t, 0.0, T_CHART, zoom=(1.0, 1.07), focus=(0.4, 0.45))
    im = rgb(im)
    d = ImageDraw.Draw(im, "RGBA")
    a_q = C.ramp(t, T_Q - 0.2, 0.4) * (1 - C.ramp(t, T_20 - 0.4, 0.3))
    if a_q > 0.01:
        C.card(d, (150, 70, 1130, 310), a_q)
        C.text(d, (640, 165), "東京の床の多くは", 64, anchor="ms", alpha=a_q)
        C.text(d, (640, 265), "超高層ビルの中？", 84, anchor="ms", alpha=a_q)
    a_c = C.ramp(t, T_20 - 0.1, 0.4)
    if a_c > 0.01:
        C.card(d, (60, 50, 900, 330), a_c)
        C.text(d, (100, 130), "23区の 20階建て以上の建物", 50, anchor="ls", alpha=a_c)
        C.text(d, (1180, 250), "西新宿の超高層ビル街", 44, fill=AMBER, anchor="ls", alpha=a_c, stroke=6)
        a_n = C.ramp(t, T_918 - 0.1, 0.3)
        if a_n > 0.01:
            sc = 1 + 0.12 * (1 - C.ease((t - T_918 + 0.1) / 0.4))
            C.text(d, (100, 290), "918 棟", int(140 * sc), fill=AMBER, anchor="ls", alpha=a_n)
    return im, CR_3D


def sink_frame(t):
    """「超高層ビルを全部消しても」: the opening's sinking frames, only inside the towers' region."""
    A = tall_assets()
    u = C.ease((t - T_SINK - 0.3) / (T_MAP1 - T_SINK - 0.9))
    i = SINK_I0 + (SINK_I1 - SINK_I0) * u
    base = A["f0"].copy()
    base.alpha_composite(A["tint"])
    sunk = C.sink_frame(i)
    sunk.putalpha(A["soft"])
    base.alpha_composite(sunk)
    im = C.push(base, 99, 0, 1, zoom=(1.07, 1.07), focus=(0.4, 0.45))
    im = rgb(im)
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_SINK, 0.3)
    C.card(d, (60, 50, 900, 190), a)
    C.text(d, (100, 145), "20階建て以上を 全部消すと", 56, anchor="ls", alpha=a)
    return im, CR_3D


# ---------------------------------------------------------------- the 100 % bar
def bar_frame(t):
    im = rgb(C.dark_bg())
    d = ImageDraw.Draw(im, "RGBA")
    a = C.ramp(t, T_CHART, 0.35)
    C.text(d, (W / 2, 190), "23区の床 (全部で 100 %)", 64, anchor="ms", alpha=a)
    x0, x1, y0, y1 = 160, 1760, 430, 590
    grow = C.ease((t - T_CHART - 0.2) / 1.0)
    xs = x0 + (x1 - x0) * SHARE_TALL / 100
    d.rectangle((x0, y0, x0 + (x1 - x0) * grow, y1), fill=GREY + (int(255 * a),))
    a_t = C.ramp(t, ch.at(2, "キュウヒャクジュウ") - 0.1, 0.4)
    if a_t > 0.01:
        d.rectangle((x0, y0, xs, y1), fill=AMBER + (int(255 * a_t),))
        d.line((x0, y0 - 20, x0, y0 - 60, x0 + 40, y0 - 60), fill=AMBER + (int(255 * a_t),), width=5)
        C.text(d, (x0 + 56, y0 - 44), "20階建て以上の 918 棟", 48, fill=AMBER, anchor="ls", alpha=a_t)
        C.text(d, (x1, y0 - 44), "20階建てより低い建物", 44, fill=GREY, anchor="rs", alpha=a_t)
    d.line((x0, y1 + 10, x0, y1 + 30), fill=PALE + (int(200 * a),), width=3)
    d.line((x1, y1 + 10, x1, y1 + 30), fill=PALE + (int(200 * a),), width=3)
    C.text(d, (x0, y1 + 70), "0 %", 34, fill=PALE, anchor="ms", alpha=a, bold=True)
    C.text(d, (x1, y1 + 70), "100 %", 34, fill=PALE, anchor="ms", alpha=a, bold=True)
    a9 = C.ramp(t, T_9 - 0.1, 0.3)
    if a9 > 0.01:
        sc = 1 + 0.12 * (1 - C.ease((t - T_9 + 0.1) / 0.4))
        C.text(d, (x0, 830), "わずか", 60, anchor="ls", alpha=a9)
        C.text(d, (x0 + 200, 850), "9 %", int(160 * sc), fill=AMBER, anchor="ls", alpha=a9)
    return im, CR_CHART


# ---------------------------------------------------------------- the map
KM = C.KantoMap()
_map_base = KM.base()
KM.draw_wards(_map_base, 0.6)
_edge = KM._edge.copy()
_land = Image.open(LAND).convert("L") if LAND.exists() else None
_k7 = None
_zc: dict = {}


def kan7_layer():
    global _k7
    if _k7 is None:
        _k7 = layer()
        d = ImageDraw.Draw(_k7)
        for f in json.loads(KAN7.read_text())["features"]:
            a = np.asarray(f["geometry"]["coordinates"])
            x, y = C.thumbs.to_px(C.VIEW, a[:, 0], a[:, 1])
            d.line(list(zip(x.tolist(), y.tolist())), fill=(0, 0, 0, 255), width=9, joint="curve")
        for f in json.loads(KAN7.read_text())["features"]:
            a = np.asarray(f["geometry"]["coordinates"])
            x, y = C.thumbs.to_px(C.VIEW, a[:, 0], a[:, 1])
            d.line(list(zip(x.tolist(), y.tolist())), fill=WHITE + (255,), width=5, joint="curve")
    return _k7


def zoomed(z):
    key = round(z, 3)
    if key not in _zc:
        if len(_zc) > 6:
            _zc.clear()
        _zc[key] = (KM.zoomed(_map_base, z), KM.zoomed(_edge, z), KM.zoomed(_land, z),
                    KM.zoomed(kan7_layer(), z) if KAN7.exists() else None)
    return _zc[key]


def geo(z):
    cw, chh = W / z, H / z
    x0 = min(max(KM.cx - cw / 2, 0), W - cw)
    y0 = min(max(KM.cy - chh / 2, 0), H - chh)
    return (KM.cx - x0) * z, (KM.cy - y0) * z


def floor_disc(im, cx, cy, r, land, alpha=150):
    circ = Image.new("L", (W, H), 0)
    ImageDraw.Draw(circ).ellipse((cx - r, cy - r, cx + r, cy + r), fill=alpha)
    circ = Image.fromarray((np.asarray(circ, np.uint16) * np.asarray(land, np.uint16) // 255).astype(np.uint8))
    lay = Image.new("RGBA", (W, H), AMBER + (0,))
    lay.putalpha(circ)
    im.alpha_composite(lay)


def ring(d, cx, cy, r, a=1.0, width=7):
    for rr, w_, c in ((r + 4, width - 2, (0, 0, 0, int(90 * a))), (r, width, CYAN + (int(255 * a),))):
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c, width=w_)


def label(d, cx, cy, r, deg, s, a, size=50, dx=30, dy=-20, w_card=None, colour=CYAN, sub=None):
    ang = math.radians(deg)
    ex, ey = cx + r * math.cos(ang), cy + r * math.sin(ang)
    d.line((cx, cy, ex, ey), fill=(0, 0, 0, int(140 * a)), width=9)
    d.line((cx, cy, ex, ey), fill=CYAN + (int(255 * a),), width=5)
    lx, ly = ex + dx, ey + dy
    wc = w_card or C.font(size).getlength(s) + 40
    C.card(d, (lx - 20, ly - size - 14, lx + wc, ly + (24 if not sub else 24 + size)), a)
    C.text(d, (lx, ly), s, size, fill=colour, anchor="ls", alpha=a)
    if sub:
        C.text(d, (lx, ly + size + 4), sub, int(size * 0.8), fill=WHITE, anchor="ls", alpha=a)
    return lx, ly


def map27_frame(t):
    z = 1.0
    base, edge, land, _ = zoomed(z)
    im = base.copy()
    cx, cy = geo(z)
    u = C.ease((t - T_MAP1) / max(0.3, T_27 - T_MAP1))
    r_now, r_27 = KM.km(R_NOW) * z, KM.km(R_NOTALL) * z
    r = r_now + (r_27 - r_now) * u
    floor_disc(im, cx, cy, r, land)
    im.alpha_composite(edge)
    im = rgb(im)
    d = ImageDraw.Draw(im, "RGBA")
    ring(d, cx, cy, r_now, 0.45, 5)
    a_now = C.ramp(t, T_MAP1, 0.3)
    C.card(d, (cx + 230, cy - 420, cx + 900, cy - 330), a_now * 0.8)
    C.text(d, (cx + 250, cy - 355), "今の平屋の東京 半径28 km", 44, fill=CYAN, anchor="ls", alpha=a_now * 0.6)
    ring(d, cx, cy, r, 1.0)
    a27 = C.ramp(t, T_27 - 0.1, 0.4)
    if a27 > 0.01:
        label(d, cx, cy, r_27, -150, "超高層を消した平屋の東京", a27, size=46, dx=-640, dy=-60, w_card=620,
              sub="半径27 km")
    a1 = C.ramp(t, T_1KM - 0.1, 0.4)
    if a1 > 0.01:
        C.card(d, (cx - 900, cy + 60, cx - 360, cy + 220), a1)
        C.text(d, (cx - 630, cy + 130), "円が縮んだのは", 44, anchor="ms", alpha=a1)
        C.text(d, (cx - 630, cy + 202), "1 km あまり", 64, fill=CYAN, anchor="ms", alpha=a1)
    return im, CR_MAP


Z_OFF = 1.6
Z_HOME = 1.25


def map_office_frame(t, homes=False):
    if homes:
        z = Z_OFF + (Z_HOME - Z_OFF) * C.ease((t - T_MAP3) / 1.2)
    else:
        z = Z_OFF
    base, edge, land, k7 = zoomed(z)
    im = base.copy()
    cx, cy = geo(z)
    r_off = KM.km(R_OFFICE) * z
    if homes:
        u = C.ease((t - T_22 + 0.3) / (T_GROW1 - T_22 + 0.3))
        r_h = KM.km(R_HOMES) * z * u
        if r_h > 1:
            floor_disc(im, cx, cy, r_h, land)
        floor_disc(im, cx, cy, r_off, land, alpha=int(150 * (1 - C.ramp(t, T_22 - 0.3, 0.6))))
    else:
        u = C.ease((t - T_MAP2 - 0.2) / max(0.3, T_11 - T_MAP2 + 0.4))
        floor_disc(im, cx, cy, r_off * u, land)
    im.alpha_composite(fade(edge, 0.4))
    a_k = C.ramp(t, T_K7 - 0.1, 0.4) if not homes else 1 - C.ramp(t, T_MAP3, 0.5)
    if k7 is not None and a_k > 0.01:
        im.alpha_composite(fade(k7, a_k))
    im = rgb(im)
    d = ImageDraw.Draw(im, "RGBA")
    if not homes:
        ring(d, cx, cy, r_off * u, 1.0 if u > 0.02 else 0)
        a11 = C.ramp(t, T_11 - 0.1, 0.4)
        if a11 > 0.01:
            label(d, cx, cy, r_off, -35, "平屋のビル街 半径11 km", a11, size=50)
        if a_k > 0.01:
            kx, ky = cx - r_off - 40, cy + 120
            C.card(d, (kx - 520, ky - 60, kx + 10, ky + 70), a_k)
            C.text(d, (kx - 20, ky - 4), "環状七号線", 48, anchor="rs", alpha=a_k)
            C.text(d, (kx - 20, ky + 52), "平屋のビル街は 環七の少し外まで", 32, fill=PALE, anchor="rs",
                   alpha=C.ramp(t, ch.at(5, "スコシ") - 0.1, 0.4), bold=True)
        return im, CR_MAP7
    # homes: both edges cyan, told apart by labels and icons
    r_h = KM.km(R_HOMES) * z * u
    ring(d, cx, cy, r_off, 1.0, 6)
    if r_h > r_off * 0.3:
        ring(d, cx, cy, r_h, 1.0)
    a_off = 1 - 0.45 * C.ramp(t, T_OFFICEGAI, 0.4)
    ox, oy = label(d, cx, cy, r_off, -150, "平屋のビル街 半径11 km", a_off, size=40, dx=-500, dy=-30)
    ico_o = ICONS[0]
    im_o = fade(ico_o, a_off)
    a22 = C.ramp(t, T_22 + 0.4, 0.4)
    hx = hy = None
    if a22 > 0.01:
        hx, hy = label(d, cx, cy, KM.km(R_HOMES) * z, -30, "平屋の住宅街 半径22.5 km", a22, size=48, dx=24, dy=-10)
    im = im.convert("RGBA")
    im.alpha_composite(im_o, (int(ox - 20 - ico_o.width - 10), int(oy - 100 + C.bob(t, 0.2, 4))))
    if hx is not None:
        ico_h = ICONS[1]
        pulse = 1.0 + 0.08 * math.sin(math.pi * min(1, max(0, (t - T_IE) / 0.8)))
        ih = ico_h.resize((int(ico_h.width * pulse), int(ico_h.height * pulse)), Image.BILINEAR) if pulse > 1.001 else ico_h
        im.alpha_composite(fade(ih, a22), (int(hx + 40), int(hy + 40 + C.bob(t, 0.6, 4))))
    return rgb(im), CR_MAP7I


# ---------------------------------------------------------------- irasutoya cards
ICON_OFFICE_BIG = C.irasutoya("building_high2.png", 520)
ICON_HOME_BIG = C.irasutoya("tatemono_jutakugai.png", 380)
ICONS = (C.irasutoya("building_high2.png", 150), C.irasutoya("tatemono_jutakugai.png", 160))


def office_card(t):
    im = C.dark_bg()
    a = C.ramp(t, T_OFFCARD, 0.35)
    im.alpha_composite(fade(ICON_OFFICE_BIG, a), (250, 230 + C.bob(t)))
    im = rgb(im)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (880, 380), "逆に", 56, fill=PALE, anchor="ls", alpha=a)
    C.text(d, (880, 490), "オフィスとお店の床だけを", 70, anchor="ls", alpha=C.ramp(t, ch.at(4, "オフィスト") - 0.1, 0.35))
    a2 = C.ramp(t, ch.at(4, "ヒラヤニ") - 0.1, 0.35)
    C.text(d, (880, 590), "平屋に", 70, anchor="ls", alpha=a2)
    C.text(d, (880, 760), "床 122 km²", 110, fill=AMBER, anchor="ls", alpha=a2)
    return im, CR_CARD


def homes_card(t):
    im = C.dark_bg()
    a = C.ramp(t, T_HOMECARD, 0.35)
    im.alpha_composite(fade(ICON_HOME_BIG, a), (110, 330 + C.bob(t)))
    im = rgb(im)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (W / 2, 170), "住まいの床だけなら？", 76, anchor="ms", alpha=a)
    x, y, row_h = 650, 300, 120
    times = (T_MANSION, T_KODATE, T_MISE)
    d.line((x + 330, y + 4, x + 330, y + row_h * 3), fill=PALE + (int(200 * a),), width=3)
    for k, ((lab, v), tk) in enumerate(zip(HOMES, times)):
        ak = C.ramp(t, tk - 0.15, 0.35)
        if ak <= 0.01:
            continue
        C.hbars(d, x, y + k * row_h, 1250, [(lab, v, AMBER)], 264.3, row_h=row_h, size=44, fmt="{:.0f} km²",
                alpha=ak, grow=C.ease((t - tk + 0.15) / 0.6), label_w=330)
    a_s = C.ramp(t, T_SUM - 0.1, 0.35)
    if a_s > 0.01:
        C.text(d, (x + 330, y + row_h * 3 + 150), "合わせて 床 440 km²", 90, fill=AMBER, anchor="ls", alpha=a_s)
    return im, CR_CARD


# ---------------------------------------------------------------- the chapter
def frame(t):
    if t < T_CHART:
        im, cr = tall_frame(t)
    elif t < T_SINK:
        im, cr = bar_frame(t)
    elif t < T_MAP1:
        im, cr = sink_frame(t)
    elif t < T_OFFCARD:
        im, cr = map27_frame(t)
    elif t < T_MAP2:
        im, cr = office_card(t)
    elif t < T_HOMECARD:
        im, cr = map_office_frame(t)
    elif t < T_MAP3:
        im, cr = homes_card(t)
    else:
        im, cr = map_office_frame(t, homes=True)
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    C.subtitles(d, t, ch)
    C.credit_bar(d, cr)
    return im


def main():
    if "--kan7" in sys.argv:
        build_kan7()
        return
    if _land is None:
        sys.exit(f"no land mask: run body/ch02/render.py --land ({LAND})")
    if "--stills" in sys.argv:
        step = float(sys.argv[sys.argv.index("--stills") + 1])
        print(C.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", step=step))
        return
    print(C.render(frame, ch, HERE / "candidates" / "ch06.mp4"))


if __name__ == "__main__":
    main()
