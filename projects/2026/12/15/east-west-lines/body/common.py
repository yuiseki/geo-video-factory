"""Shared parts for the body's chapters (body/chNN/render.py import this; chapters do not import each other).

    python3 common.py            # builds the cached layers in out/layers/ and writes out/common_test.png

Map: plate carrée scaled by cos(36.5°), north up. A camera is (lon, lat, ppd): the screen centre and pixels per
degree of latitude. Japan whole is about ppd 60; the Chubu bundle about 160; a city about 600.
Layers are cached rasters at BASE_PPD over BBOX and are resampled per frame (Image.transform), so frames are fast.

Everything a chapter draws on top (lines, pins, cards, subtitles, the k/11 panel, the credit bar) is here, so the
nine chapters look the same. Colours are one per line, as in the opening and the thumbnails.
"""
from __future__ import annotations

import json
import math
import subprocess
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent
REPO = HERE.parents[5]
CACHE = REPO / "tmp/.cache/east-west-lines"
LAYERS = HERE / "out" / "layers"
W, H, FPS = 1920, 1080, 30

BBOX = (122.5, 23.8, 149.0, 45.8)          # west, south, east, north (沖縄から北海道)
BASE_PPD = 220                              # layer pixels per degree of latitude
COSPHI = math.cos(math.radians(36.5))
SPREAD = 0.03                               # 重なる線を見分けるための東西のずらし (度、模式図。出典の帯に明記)

FONT_BLACK = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"

# id: (色, 札の短い名前, 字幕や札で使う長い名前)
LINES = {
    "freq": ((255, 214, 10), "電気", "電気の周波数"),
    "istl": ((255, 69, 58), "地面", "糸魚川静岡構造線"),
    "dialect": ((50, 215, 75), "ことば", "方言"),
    "ntt": ((10, 132, 255), "NTT", "NTT東西"),
    "meti": ((100, 210, 255), "経済産業局", "経済産業局"),
    "jma": ((255, 159, 10), "天気予報", "気象庁"),
    "sangen": ((191, 90, 242), "古代の関所", "三関"),
    "donbei": ((255, 55, 95), "どん兵衛", "どん兵衛"),
    "zoni": ((255, 255, 255), "お雑煮", "お雑煮の餅"),
    "beef": ((255, 176, 200), "牛肉と豚肉", "牛肉と豚肉"),
    "escalator": ((212, 247, 92), "エスカレーター", "エスカレーター"),
}
ORDER = list(LINES)                                   # the order the body names them: k/11
SPREAD_ORDER = ["freq", "istl", "dialect", "ntt", "meti", "jma", "donbei", "zoni", "sangen", "escalator", "beef"]
SPLIT = json.loads((PROJ / "trial/out/split_by_line.json").read_text())

BG = (4, 8, 18)
POP_CREDIT = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"
LINE_CREDIT = "線の位置は重なりを避けて少しずつずらした模式図。県単位の線は県の中の例外を省いた"


# ---------- fonts and easing ----------

@lru_cache(None)
def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_BLACK, size)


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def ramp(t: float, t0: float, t1: float) -> float:
    return ease((t - t0) / (t1 - t0)) if t1 > t0 else float(t >= t1)


def lerp(a, b, u):
    if isinstance(a, (tuple, list)):
        return type(a)(lerp(x, y, u) for x, y in zip(a, b))
    return a + (b - a) * u


# ---------- camera and projection ----------

def cam_lerp(c0, c1, u):
    """Move between cameras (lon, lat, ppd); zoom in log space so the speed feels even."""
    u = ease(u)
    return (lerp(c0[0], c1[0], u), lerp(c0[1], c1[1], u), math.exp(lerp(math.log(c0[2]), math.log(c1[2]), u)))


def to_screen(cam, lon, lat):
    clon, clat, ppd = cam
    return W / 2 + (lon - clon) * ppd * COSPHI, H / 2 - (lat - clat) * ppd


def to_lonlat(cam, x, y):
    clon, clat, ppd = cam
    return clon + (x - W / 2) / (ppd * COSPHI), clat - (y - H / 2) / ppd


def layer_size():
    w, s, e, n = BBOX
    return round((e - w) * BASE_PPD * COSPHI), round((n - s) * BASE_PPD)


def view(layer: Image.Image, cam, fill=0) -> Image.Image:
    """The part of a cached layer the camera sees, as a 1920x1080 image."""
    w, s, e, n = BBOX
    clon, clat, ppd = cam
    k = BASE_PPD / ppd
    x0 = (to_lonlat(cam, 0, 0)[0] - w) * BASE_PPD * COSPHI
    y0 = (n - to_lonlat(cam, 0, 0)[1]) * BASE_PPD
    return layer.transform((W, H), Image.AFFINE, (k, 0, x0, 0, k, y0), resample=Image.BILINEAR, fillcolor=fill)


# ---------- cached layers ----------

def _mesh():
    import duckdb
    return duckdb.connect().execute(
        f"select lon, lat, pop, code5 from '{CACHE / 'mesh_eastcount.parquet'}'").fetchnumpy()


def _grid(lon, lat, val):
    w, s, e, n = BBOX
    LW, LH = layer_size()
    x = ((lon - w) * BASE_PPD * COSPHI).astype(int)
    y = ((n - lat) * BASE_PPD).astype(int)
    ok = (x >= 0) & (x < LW) & (y >= 0) & (y < LH)
    acc = np.zeros((LH, LW), np.float32)
    np.add.at(acc, (y[ok], x[ok]), val[ok])
    return acc


def build_night() -> Image.Image:
    """Dark land, faint prefecture borders and the population lights (the opening's night map)."""
    LW, LH = layer_size()
    img = Image.new("RGB", (LW, LH), BG)
    d = ImageDraw.Draw(img)
    w, s, e, n = BBOX
    px = lambda lo, la: ((lo - w) * BASE_PPD * COSPHI, (n - la) * BASE_PPD)
    gj = json.loads((CACHE / "land.geojson").read_text())
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            d.polygon([px(*c) for c in poly[0]], fill=(16, 22, 38))
    for f in gj["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            d.line([px(*c) for c in poly[0]], fill=(46, 56, 82), width=2)
    m = _mesh()
    # one 1 km cell is about 2.2 px across at BASE_PPD; spread each person over the cell
    acc = _grid(m["lon"], m["lat"], m["pop"].astype(np.float32))
    core = Image.fromarray((np.clip(np.log1p(acc) / np.log1p(40000), 0, 1) ** 2.2 * 255).astype(np.uint8))
    c = np.asarray(core.filter(ImageFilter.GaussianBlur(1.4)), np.float32) / 255
    g1 = np.asarray(core.filter(ImageFilter.GaussianBlur(3)), np.float32) / 255
    g2 = np.asarray(core.filter(ImageFilter.GaussianBlur(10)), np.float32) / 255
    light = np.clip(c * 1.3 + g1 * 1.1 + g2 * 0.7, 0, 1.6)[..., None]
    warm, white = np.array([255, 170, 80], np.float32), np.array([255, 246, 225], np.float32)
    rgb = np.clip(warm + np.clip(light - 0.7, 0, 1) * (white - warm), 0, 255)
    a = np.clip(light, 0, 1) * 0.9
    base = np.asarray(img, np.float32)
    out = base * (1 - a) + rgb * a
    return Image.fromarray(out.astype(np.uint8))


def classify(lid: str) -> np.ndarray:
    """'E', 'W', 'M' or None for every mesh cell, with the line definitions of trial/lines.py."""
    import sys
    sys.path.insert(0, str(PROJ / "trial"))
    import lines as L
    m = _mesh()
    if lid == "beef":
        kakei = json.loads((PROJ / "trial/out/kakei_beef_pork.json").read_text())["by_pref"]
        fn = L.make_beef({k: v["ratio"] for k, v in kakei.items()})
    else:
        fn = dict((x[0], x[2]) for x in L.LINES)[lid]
    return np.array([fn(lo, la, c) for lo, la, c in zip(m["lon"], m["lat"], m["code5"])], dtype=object)


def build_side(lid: str, side: str = "E") -> Image.Image:
    """An L mask (0..255) of the mesh cells on one side of a line, smoothed, for tinting that side."""
    m = _mesh()
    cls = classify(lid)
    acc = _grid(m["lon"], m["lat"], (cls == side).astype(np.float32))
    img = Image.fromarray((np.clip(acc, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    return img.filter(ImageFilter.GaussianBlur(1.5))


def build_count9() -> Image.Image:
    """RGB layer: cells coloured by how many of the 9 lines (not beef or escalator) call them east."""
    import duckdb
    lon, lat, cnt = duckdb.connect().execute(
        f"select lon, lat, east_count9 from '{CACHE / 'mesh_eastcount.parquet'}'").fetchnumpy().values()
    LW, LH = layer_size()
    w, s, e, n = BBOX
    x = ((lon - w) * BASE_PPD * COSPHI).astype(int)
    y = ((n - lat) * BASE_PPD).astype(int)
    rgba = np.zeros((LH, LW, 4), np.uint8)
    east, west, mid = np.array([90, 170, 255]), np.array([255, 120, 90]), np.array([255, 230, 120])
    u = np.asarray(cnt, np.float32) / 9.0
    col = np.where(u[:, None] >= 0.999, east, np.where(u[:, None] <= 0.001, west, mid)).astype(np.uint8)
    ok = (x >= 0) & (x < LW) & (y >= 0) & (y < LH)
    rgba[y[ok], x[ok], :3] = col[ok]
    rgba[y[ok], x[ok], 3] = 255
    img = Image.fromarray(rgba, "RGBA")
    return img.filter(ImageFilter.MaxFilter(3))


@lru_cache(None)
def layer(name: str) -> Image.Image:
    """Cached layers: 'night', 'side_<lid>' (east side), 'west_<lid>', 'mixed_<lid>', 'count9'."""
    LAYERS.mkdir(parents=True, exist_ok=True)
    p = LAYERS / f"{name}.png"
    if not p.exists():
        if name == "night":
            img = build_night()
        elif name == "count9":
            img = build_count9()
        else:
            kind, lid = name.split("_", 1)
            img = build_side(lid, {"side": "E", "west": "W", "mixed": "M"}[kind])
        img.save(p)
    return Image.open(p).copy()


def tint(frame: Image.Image, cam, lid: str, alpha: float, side: str = "side", colour=None) -> Image.Image:
    """Tint one side of a line ('side' = east, 'west', 'mixed') in the line's colour."""
    if alpha <= 0:
        return frame
    mask = view(layer(f"{side}_{lid}"), cam).point(lambda v: int(v * alpha * 0.30))
    col = Image.new("RGB", (W, H), colour or LINES[lid][0])
    return Image.composite(col, frame, mask)


def night(cam) -> Image.Image:
    return view(layer("night"), cam, fill=BG)


# ---------- the lines ----------

@lru_cache(None)
def line_parts(min_len: float = 0.04) -> dict:
    """{lid: [[(lon, lat), ...], ...]} merged, simplified and shifted east-west by SPREAD, longest first."""
    from shapely.geometry import LineString, MultiLineString, shape
    from shapely.ops import linemerge
    gj = json.loads((CACHE / "line_geoms.geojson").read_text())
    out = {}
    for f in gj["features"]:
        lid = f["properties"]["id"]
        g = shape(f["geometry"])
        if g.geom_type == "GeometryCollection":
            g = MultiLineString([p for p in g.geoms if p.geom_type == "LineString"])
        mg = linemerge(g) if g.geom_type == "MultiLineString" else g
        parts = [mg] if isinstance(mg, LineString) else list(mg.geoms)
        dx = (SPREAD_ORDER.index(lid) - (len(SPREAD_ORDER) - 1) / 2) * SPREAD
        keep = [[(x + dx, y) for x, y in p.simplify(0.008).coords] for p in parts if p.length >= min_len]
        out[lid] = sorted(keep, key=lambda c: -LineString(c).length)
    return out


def _partial(pts, u):
    """The first fraction u of a polyline, by length."""
    if u >= 1:
        return pts
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    tot, goal, acc = sum(seg), sum(seg) * u, 0.0
    out = [pts[0]]
    for (a, b), s in zip(zip(pts, pts[1:]), seg):
        if acc + s >= goal:
            r = (goal - acc) / s if s else 0
            out.append((a[0] + (b[0] - a[0]) * r, a[1] + (b[1] - a[1]) * r))
            return out
        out.append(b)
        acc += s
    return out


def draw_line(frame: Image.Image, cam, lid: str, width: float = 5, draw: float = 1.0, alpha: float = 1.0,
              glow: bool = True) -> None:
    """Draw one line on the frame (in place). draw < 1 reveals it from its start (north end first)."""
    if alpha <= 0 or draw <= 0:
        return
    col = LINES[lid][0]
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for pts in line_parts()[lid]:
        pts = sorted([pts, pts[::-1]], key=lambda p: -p[0][1])[0]     # start from the north end
        sp = [to_screen(cam, *p) for p in _partial(pts, draw)]
        if len(sp) > 1:
            if glow:
                d.line(sp, fill=(0, 0, 0, int(150 * alpha)), width=int(width + 5), joint="curve")
            d.line(sp, fill=col + (int(255 * alpha),), width=int(round(width)), joint="curve")
    frame.paste(ov, (0, 0), ov)


def draw_lines(frame, cam, lids, width=4, alpha=1.0):
    for lid in lids:
        draw_line(frame, cam, lid, width=width, alpha=alpha)


# ---------- marks on the map ----------

def text_box(d: ImageDraw.ImageDraw, xy, text, size=34, fill=(255, 255, 255), bg=(5, 7, 14, 200), anchor="mm",
             pad=(16, 8), bold=False, outline=None):
    f = font(size, bold)
    x, y = xy
    l, t, r, b = d.textbbox((x, y), text, font=f, anchor=anchor)
    if bg:
        d.rounded_rectangle((l - pad[0], t - pad[1], r + pad[0], b + pad[1]), radius=10, fill=bg,
                            outline=outline, width=3 if outline else 0)
    d.text((x, y), text, font=f, fill=fill, anchor=anchor)
    return (l - pad[0], t - pad[1], r + pad[0], b + pad[1])


def pin(frame: Image.Image, cam, lon, lat, label=None, colour=(255, 255, 255), alpha=1.0, size=34,
        offset=(0, -46), r=9):
    """A dot at (lon, lat) and an optional label box above it."""
    if alpha <= 0:
        return
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x, y = to_screen(cam, lon, lat)
    d.ellipse((x - r - 3, y - r - 3, x + r + 3, y + r + 3), fill=(0, 0, 0, 200))
    d.ellipse((x - r, y - r, x + r, y + r), fill=colour + (255,))
    if label:
        text_box(d, (x + offset[0], y + offset[1]), label, size=size, fill=colour)
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


# ---------- the panel, subtitles, credit bar ----------

PANEL = (1530, 30, 1890, 30 + 64 + 11 * 34 + 14)


def panel(frame: Image.Image, lit: list[str], flash: dict | None = None, alpha: float = 1.0) -> None:
    """Top right: 「境目の線 k/11」 and the 11 lines. Lit rows have their colour and white names.
    flash {lid: u} with u in 0..1 animates a row being lit (0.4 s; the swatch pops once)."""
    flash = flash or {}
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = PANEL
    d.rounded_rectangle(PANEL, radius=16, fill=(5, 7, 14, 175))
    k = sum(1 for lid in ORDER if lid in lit and flash.get(lid, 1) >= 0.5)
    d.text((x0 + 18, y0 + 46), "境目の線", font=font(32), fill=(255, 255, 255), anchor="ls")
    d.text((x1 - 18, y0 + 48), f"{k}/11", font=font(40), fill=(255, 214, 10), anchor="rs")
    for i, lid in enumerate(ORDER):
        cy = y0 + 64 + i * 34 + 17
        col, short, _ = LINES[lid]
        on = lid in lit
        u = flash.get(lid, 1.0) if on else 0.0
        grey = (110, 118, 136)
        c = lerp(grey, col, u) if on else grey
        s = 1 + 0.35 * math.sin(math.pi * u) if on and lid in flash else 1
        hw, hh = 22 * s, (4 if on else 2) * s
        d.rounded_rectangle((x0 + 40 - hw, cy - hh, x0 + 40 + hw, cy + hh), radius=3,
                            fill=tuple(int(v) for v in c) + (255 if on else 160,))
        name_col = lerp((130, 138, 156), (255, 255, 255), u) if on else (110, 118, 136)
        d.text((x0 + 76, cy), short, font=font(24, bold=True), fill=tuple(int(v) for v in name_col), anchor="lm")
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


def subtitle(frame: Image.Image, text: str) -> None:
    """Bottom centre, 46 px with a 6 px black edge, bottom at y 1006; wraps at 26 characters."""
    if not text:
        return
    d = ImageDraw.Draw(frame)
    f = font(46)
    rows, cur = [], ""
    for ch in text:
        cur += ch
        if len(cur) >= 26 and ch in "、。":
            rows.append(cur)
            cur = ""
    if cur:
        rows.append(cur)
    if len(rows) > 2:                       # keep to two rows: split near the middle at a comma
        mid = len(text) // 2
        cut = min((i for i, ch in enumerate(text) if ch in "、。"), key=lambda i: abs(i - mid))
        rows = [text[:cut + 1], text[cut + 1:]]
    y = 1006
    for row in reversed(rows):
        d.text((W / 2, y), row, font=f, fill=(255, 255, 255), anchor="md", stroke_width=6, stroke_fill=(0, 0, 0))
        y -= 60


def credit(frame: Image.Image, text: str) -> None:
    """The credit bar: always the bottom 30 px, 15 px text."""
    d = ImageDraw.Draw(frame, "RGBA")
    d.rectangle((0, 1050, W, H), fill=(0, 0, 0, 200))
    if text:
        d.text((16, 1065), text, font=font(15, bold=True), fill=(200, 205, 215), anchor="lm")


def line_at(lines: list[dict], t: float) -> str:
    for r in lines:
        if r["start"] <= t < r["start"] + r["dur"]:
            return r["text"]
    return ""


# ---------- the east-share chart ----------

def share(lid: str) -> float:
    return SPLIT[lid]["east_share_pct"]


def east_pop(lid: str) -> int:
    return SPLIT[lid]["east"]


def man(n: int) -> str:
    """1億926万人 / 6166万人"""
    m = int(n / 10000 + 0.5)        # rounded, as the narration says them (64,485,038 -> 6449万人)
    return f"{m // 10000}億{m % 10000}万人" if m >= 10000 else f"{m}万人"


def chart_rowh(n: int) -> float:
    """The height of one bar's row in chart(): the box ends above the subtitles (y 880) even with 11 bars.
    Scenes that mark a bar (boxes, brackets, bands) must use this, not a copy of the number."""
    return min(74, 620 / max(n, 1))


def chart(frame: Image.Image, lids: list[str], grow: dict | None = None, order: list[str] | None = None,
          move: float = 1.0, prev_order: list[str] | None = None, title: str = "東の人口の割合",
          alpha: float = 1.0) -> None:
    """Horizontal bars of the east share, 0-100 %, a dotted line at 50 %. Bars keep their line's colour.
    grow {lid: u} grows a new bar (0..1). order/prev_order with move (0..1) slides bars to a new order."""
    grow = grow or {}
    order = order or lids
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    X0, X1, Y0 = 430, 1300, 150
    rowh = chart_rowh(len(lids))
    d.rounded_rectangle((90, 70, 1490, Y0 + rowh * len(lids) + 90), radius=20, fill=(5, 7, 14, 215))
    d.text((130, 118), title, font=font(40), fill=(255, 255, 255), anchor="ls")
    yb = Y0 + rowh * len(lids) + 10
    for v in (0, 50, 100):
        x = X0 + (X1 - X0) * v / 100
        d.text((x, yb + 34), f"{v}%", font=font(24, bold=True), fill=(170, 178, 196), anchor="mm")
    x50 = X0 + (X1 - X0) * 0.5
    for y in range(int(Y0 - 10), int(yb), 14):
        d.line((x50, y, x50, y + 7), fill=(220, 220, 230, 200), width=2)
    for lid in lids:
        i_new = order.index(lid) if lid in order else lids.index(lid)
        i_old = (prev_order or order).index(lid) if lid in (prev_order or order) else i_new
        i = lerp(i_old, i_new, ease(move))
        cy = Y0 + rowh * i + rowh / 2
        col, short, _ = LINES[lid]
        u = grow.get(lid, 1.0)
        v = share(lid) * ease(u)
        d.text((X0 - 24, cy), short, font=font(30, bold=True), fill=(255, 255, 255), anchor="rm")
        bh = rowh * 0.56
        d.rectangle((X0, cy - bh / 2, X0 + (X1 - X0) * v / 100, cy + bh / 2), fill=col + (255,))
        if u > 0.6:
            d.text((X0 + (X1 - X0) * v / 100 + 14, cy), f"{share(lid):.1f}%", font=font(30), fill=col + (255,),
                   anchor="lm")
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


# ---------- photos and cards ----------

def photo_frame(path: Path, t: float, dur: float, zoom=(1.0, 1.08), focus=(0.5, 0.5)) -> Image.Image:
    """A photo filling the screen with a slow push-in. A tall photo gets a blurred copy of itself behind it."""
    im = Image.open(path).convert("RGB")
    z = lerp(zoom[0], zoom[1], min(max(t / max(dur, 0.01), 0), 1))
    iw, ih = im.size
    if iw / ih >= W / H * 0.9:
        s = max(W / iw, H / ih) * z
        im2 = im.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
        x = (im2.width - W) * focus[0]
        y = (im2.height - H) * focus[1]
        return im2.crop((int(x), int(y), int(x) + W, int(y) + H))
    back = im.resize((W, int(ih * W / iw)), Image.LANCZOS).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(30))
    back = Image.eval(back, lambda v: int(v * 0.5))
    s = H / ih * z
    fg = im.resize((int(iw * s), int(ih * s)), Image.LANCZOS)
    back.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
    return back


def card(frame: Image.Image, rows: list[tuple[str, tuple]], alpha: float = 1.0, y: int = 470, size: int = 64,
         gap: int = 92) -> None:
    """Big centred rows of text on a dark box: [(text, colour), ...]."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    widths = [d.textlength(t, font=font(size)) for t, _ in rows]
    bw = max(widths) + 120
    top = y - gap * len(rows) / 2 - 30
    d.rounded_rectangle((W / 2 - bw / 2, top, W / 2 + bw / 2, top + gap * len(rows) + 60), radius=20,
                        fill=(5, 7, 14, 215))
    for i, (t, c) in enumerate(rows):
        d.text((W / 2, top + 30 + gap * i + gap / 2), t, font=font(size), fill=c, anchor="mm")
    if alpha < 1:
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
    frame.paste(ov, (0, 0), ov)


# ---------- writing the video ----------

def load_lines(chap: int) -> dict:
    return json.loads((HERE / "out" / f"ch{chap:02d}" / "lines.json").read_text())


def write_video(chap: int, make_frame, out: Path | None = None, frames: range | None = None) -> Path:
    """Render make_frame(t) -> RGB Image for every frame of the chapter's voice.wav, mux it, write candidates/chNN.mp4."""
    meta = load_lines(chap)
    total = meta["total"]
    n = int(round(total * FPS))
    out = out or HERE / f"ch{chap:02d}" / "candidates" / f"ch{chap:02d}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    wav = HERE / "out" / f"ch{chap:02d}" / "voice.wav"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", str(wav), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-crf", "18",
           "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000",
           "-ac", "2", "-shortest", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in frames or range(n):
        im = make_frame(i / FPS)
        assert im.size == (W, H) and im.mode == "RGB"
        p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    return out


def stills(chap: int, make_frame, every: float = 2.5, cols: int = 5) -> Path:
    """A contact sheet of frames every `every` seconds (for the chapter's own check)."""
    total = load_lines(chap)["total"]
    ts = [i * every for i in range(int(total // every) + 1)]
    tw, th = 384, 216
    sheet = Image.new("RGB", (tw * cols, th * math.ceil(len(ts) / cols)), (0, 0, 0))
    for i, t in enumerate(ts):
        im = make_frame(t).resize((tw, th))
        ImageDraw.Draw(im).text((6, 4), f"{t:.1f}", font=font(18, True), fill=(255, 255, 0))
        sheet.paste(im, ((i % cols) * tw, (i // cols) * th))
    p = HERE / f"ch{chap:02d}" / "candidates" / "stills.jpg"
    p.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(p, quality=85)
    return p


if __name__ == "__main__":
    for name in ["night", "count9"] + [f"side_{l}" for l in ORDER] + ["west_zoni", "mixed_zoni", "mixed_escalator"]:
        layer(name)
        print("layer", name)
    cam = (137.6, 36.2, 150)
    f = night(cam)
    f = tint(f, cam, "freq", 1.0)
    draw_lines(f, cam, ORDER)
    pin(f, cam, 136.88, 35.17, "名古屋")
    panel(f, ORDER[:5], {"meti": 0.5})
    subtitle(f, "2020年の国勢調査で、電気の線の東は6166万人、西は6449万人。東は48.9%で、西のほうが少し多いのです。")
    credit(f, POP_CREDIT)
    f.save(HERE / "out" / "common_test.png")
    g = night((136.5, 37.0, 48))
    chart(g, ORDER, grow={"escalator": 0.5})
    panel(g, ORDER)
    credit(g, POP_CREDIT)
    g.save(HERE / "out" / "common_test2.png")
