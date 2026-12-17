"""Chapter 4: 全員が集まる場所で測る (the geometric median, 長野県飯田市), drawn frame by frame, timed to the narration.

    python3 render.py               # (uv: --with duckdb numpy pillow shapely) candidates/ch04.mp4 (1920x1080, 30 fps, H.264 crf 18 + MP3 192k)
    python3 render.py --stills 2.5  # out/stills.jpg, a contact sheet of every 2.5 s

Scenes (seconds come from ../out/ch04/lines.json):
  gather    card: いらすとや walkers come from both sides to a yellow '?' pin (line 1)
  search    map: faint lines from 400 people (cells drawn in proportion to population) to a test point that moves
            Tokyo -> Osaka -> Iida while the mean distance per person is computed from all 1 km cells; zoom in,
            the pin drops on 長野県飯田市 and slot 4 of the panel lights (lines 2, 3)
  iida      photo: 人形とけい塔ハミングパル, 飯田市 (line 4, first half)
  chart     horizontal bars from 0: mean straight-line distance per person; 飯田 yellow, 東京駅 white, others grey
  tokyo     photo: 東京駅 丸の内駅舎 (line 5, first half), then back to the chart with the "+27 km" tag
  diet      photo: 国会議事堂, moving in on the building (line 8)
  council   map: the 1999 candidate regions, the municipalities the council listed ("おおよその範囲"), next to the Iida pin (line 9)
  measure   card: the council's measure, 全国からのアクセス容易性, with the walkers again (line 10)
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent.parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
PARQUET = REPO / "tmp" / ".cache" / "estat-census-mesh-2020" / "T001100.parquet"
VOICE = HERE.parent / "out" / "ch04" / "voice.wav"
LINES = HERE.parent / "out" / "ch04" / "lines.json"
NUMBERS = PROJECT / "research" / "script_numbers.json"
WALKERS = REPO / "tmp" / ".cache" / "irasutoya" / "walking_group2.png"

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY = (150, 156, 172)
CANDIDATE = (120, 225, 150)          # the candidate regions of 1999 (a colour used for nothing else)
LIGHT = (255, 230, 206)              # people moving (the colour of the lights)
DARK = (22, 22, 29)
R_KM = 6371.0

IIDA = (35.5349, 137.7794)
TOKYO_STATION = (35.6812, 139.7671)
OSAKA = (34.7025, 135.4959)
EARLIER = [("端の円", (32.0412, 138.5193)), ("陸の重心", (37.3449, 137.5292)), ("人口の重心", (35.5677, 137.0557))]
PANEL_NAMES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
K = 4

CREDIT_POP = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"
CREDIT_ILLUST = "イラスト: いらすとや"
CREDIT_IIDA = "写真: inunami「人形とけい塔ハミングパル 飯田市」/ Wikimedia Commons (CC BY 2.0)、切り抜き"
CREDIT_TOKYO = "写真: Sarloj / Wikimedia Commons (CC0)、切り抜き"
CREDIT_DIET = "写真: Daderot / Wikimedia Commons (CC0)、切り抜き"
CREDIT_COUNCIL = "候補地: 国会等移転審議会 答申 (1999年) の資料の市町村、境界: e-Stat 令和2年国勢調査 小地域境界データを加工して作成"

# the lights, rebuilt here with the south (Okinawa and the Sakishima islands) included
BASE_LON, BASE_LAT_MAX, BASE_LON_SPAN, BASE_LAT_SPAN = 121.5, 46.8, 36.0, 22.8
BASE_K = 200.0
COS0 = math.cos(math.radians(36.0))
ADMIN = Path("/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet")
# The council's material (国会等移転審議会 答申 資料, 第1編 2章 地域の設定, r_2_2_1.html) names the municipalities of 1999:
#   栃木・福島地域: 概ね栃木県大田原市、黒磯市、那須町、西那須野町、塩原町、福島県白河市、須賀川市、表郷村、東村、中島村、
#                   棚倉町、石川町、玉川村、平田村、浅川町にわたる地域
#   岐阜・愛知地域: 概ね岐阜県多治見市、瑞浪市、恵那市、土岐市、可児市、御嵩町、笠原町、愛知県豊田市、藤岡町、小原村、
#                   足助町、旭町にわたる地域
# Mapped to today's municipalities (黒磯・西那須野・塩原 -> 那須塩原市, 表郷・東 -> 白河市, 笠原 -> 多治見市,
# 藤岡・小原・足助・旭 -> 豊田市). Today's 大田原市, 白河市, 須賀川市, 恵那市, 可児市 and 豊田市 also hold towns merged
# after 1999 that the list does not name, so the shape is a little larger than the list: "おおよその範囲".
CANDIDATE_TOWNS = [("09", n) for n in ("大田原市", "那須塩原市", "那須町")] + \
    [("07", n) for n in ("白河市", "須賀川市", "中島村", "棚倉町", "石川町", "玉川村", "平田村", "浅川町")] + \
    [("21", n) for n in ("多治見市", "瑞浪市", "恵那市", "土岐市", "可児市", "御嵩町")] + [("23", "豊田市")]

_fonts: dict = {}


def font(size, bold=False):
    k = (int(size), bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, int(size), index=0)
    return _fonts[k]


def ease(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def ramp(t, a, d=0.35):
    return ease((t - a) / d)


def text(d, xy, s, size, fill=WHITE, anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    d.text(xy, s, font=font(size, bold), fill=tuple(fill[:3]) + (int(255 * alpha),), anchor=anchor,
           stroke_width=stroke, stroke_fill=DARK + (int(230 * alpha),) if stroke else None)


def half_up(x):
    return int(Decimal(str(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))


# ---------------------------------------------------------------- data
def mesh():
    import duckdb
    rows = duckdb.sql(f"SELECT prefecture, KEY_CODE, CAST(T001100001 AS BIGINT) FROM read_parquet('{PARQUET}')").fetchall()
    pref = np.array([int(r[0]) for r in rows])
    code = np.array([int(r[1]) for r in rows])
    pop = np.array([r[2] for r in rows], dtype=np.float64)
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    assert round(pop.sum()) == 126_146_099, pop.sum()
    return pref, lat, lon, pop


class MeanDistance:
    """Mean great-circle distance per person from a point, over every 1 km cell."""

    def __init__(self, lat, lon, pop):
        self.la, self.lo = np.radians(lat), np.radians(lon)
        self.w = pop / pop.sum()

    def __call__(self, lat, lon):
        la, lo = math.radians(lat), math.radians(lon)
        h = np.sin((self.la - la) / 2) ** 2 + math.cos(la) * np.cos(self.la) * np.sin((self.lo - lo) / 2) ** 2
        return float((2 * R_KM * np.arcsin(np.sqrt(h)) * self.w).sum())


def cell_px(lat, lon):
    return ((lon - BASE_LON) * COS0 * BASE_K).astype(int), ((BASE_LAT_MAX - lat) * BASE_K).astype(int)


def base_lights(lat, lon, pop) -> Image.Image:
    cache = HERE / "out" / "lights_base_south.png"
    if cache.exists():
        return Image.open(cache).convert("RGB")
    bw, bh = int(BASE_LON_SPAN * COS0 * BASE_K), int(BASE_LAT_SPAN * BASE_K)
    x, y = cell_px(lat, lon)
    ok = (x >= 0) & (x < bw) & (y >= 0) & (y < bh)
    acc = np.zeros((bh, bw), np.float32)
    np.add.at(acc, (y[ok], x[ok]), pop[ok])
    v = np.log1p(acc) / np.log1p(acc.max())
    core = Image.fromarray((np.clip(v * 1.25, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    glow = core.filter(ImageFilter.GaussianBlur(10))
    halo = core.filter(ImageFilter.GaussianBlur(40))
    c, g, h = (np.asarray(im, np.float32) / 255 for im in (core, glow, halo))
    rgb = (c[..., None] * np.array([1.0, 0.95, 0.82], np.float32)
           + g[..., None] * np.array([1.6, 1.0, 0.35], np.float32) * 0.9
           + h[..., None] * np.array([0.9, 0.35, 0.08], np.float32) * 1.2)
    img = np.clip(np.array([22 / 255, 22 / 255, 29 / 255], np.float32) + rgb, 0, 1)
    out = Image.fromarray((img * 255).astype(np.uint8))
    cache.parent.mkdir(parents=True, exist_ok=True)
    out.save(cache)
    return out


def candidate_polygons():
    """The present-day municipalities that cover the council's own lists (in base pixels, one list of rings each)."""
    import duckdb
    import shapely
    prefs = ", ".join(f"'{p}'" for p in sorted({p for p, _ in CANDIDATE_TOWNS}))
    rows = duckdb.sql(f"SELECT pref_code, name, geometry::BLOB FROM read_parquet('{ADMIN}') "
                      f"WHERE pref_code IN ({prefs})").fetchall()
    got = {(p, n): bytes(g) for p, n, g in rows}
    missing = [k for k in CANDIDATE_TOWNS if k not in got]
    assert not missing, missing
    out = []
    for region in (("09", "07"), ("21", "23")):          # 栃木・福島, 岐阜・愛知: one outline each, not per town
        u = shapely.unary_union([shapely.from_wkb(got[k]) for k in CANDIDATE_TOWNS if k[0] in region]).buffer(0)
        for poly in getattr(u, "geoms", [u]):
            if poly.area < 1e-4:                         # slivers left between towns
                continue
            rings = [poly.exterior] + list(poly.interiors)
            out.append([[((lo - BASE_LON) * COS0 * BASE_K, (BASE_LAT_MAX - la) * BASE_K) for lo, la in r.coords]
                        for r in rings])
    return out


def candidate_mask(size) -> tuple[Image.Image, Image.Image]:
    """The fill (soft at the edge) and a thin outline of the candidate municipalities."""
    fill = Image.new("L", size, 0)
    line = Image.new("L", size, 0)
    df, dl = ImageDraw.Draw(fill), ImageDraw.Draw(line)
    polys = candidate_polygons()
    for rings in polys:
        df.polygon(rings[0], fill=255)
        for hole in rings[1:]:
            df.polygon(hole, fill=0)
    for rings in polys:
        dl.line(rings[0] + [rings[0][0]], fill=255, width=3)
    return fill.filter(ImageFilter.GaussianBlur(1.5)), line


# ---------------------------------------------------------------- camera
def crop_resize(im: Image.Image, box, size=(W, H), resample=Image.BILINEAR, fill=(0, 0, 0)):
    x0, y0, x1, y1 = box
    sx, sy = size[0] / (x1 - x0), size[1] / (y1 - y0)
    ix0, iy0, ix1, iy1 = max(x0, 0), max(y0, 0), min(x1, im.width), min(y1, im.height)
    out = Image.new("RGB", size, fill)
    if ix1 <= ix0 or iy1 <= iy0:
        return out
    dx0, dy0 = round((ix0 - x0) * sx), round((iy0 - y0) * sy)
    dx1, dy1 = round((ix1 - x0) * sx), round((iy1 - y0) * sy)
    if dx1 > dx0 and dy1 > dy0:
        part = im.resize((dx1 - dx0, dy1 - dy0), resample, box=(ix0, iy0, ix1, iy1),
                         reducing_gap=2.0 if (ix1 - ix0) > 2 * (dx1 - dx0) else None)
        out.paste(part, (dx0, dy0))
    return out


class Camera:
    def __init__(self, lat, lon, z):
        self.lat, self.lon, self.z = lat, lon, z

    def xy(self, lat, lon):
        return W / 2 + (lon - self.lon) * COS0 * self.z, H / 2 + (self.lat - lat) * self.z

    def render(self, bases) -> Image.Image:
        """bases: [(image, factor)] full size first, then reduced copies; the smallest one that is sharp enough."""
        s = BASE_K / self.z
        im, f = bases[0]
        for b, k in bases:
            if s / k >= 1.5:
                im, f = b, k
        cx = (self.lon - BASE_LON) * COS0 * BASE_K / f
        cy = (BASE_LAT_MAX - self.lat) * BASE_K / f
        s /= f
        return crop_resize(im, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s), fill=(22, 22, 29))


def fly(a: Camera, b: Camera, u: float) -> Camera:
    u = ease(u)
    z = math.exp(math.log(a.z) * (1 - u) + math.log(b.z) * u)
    w = (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z) if b.z != a.z else u
    return Camera(a.lat + (b.lat - a.lat) * w, a.lon + (b.lon - a.lon) * w, z)


WIDE = Camera(34.63, 136.0, 46.0)        # Okinawa to Wakkanai, above the subtitles
NEAR = Camera(35.0, 137.6, 105.0)        # Iida with the earlier pins and Tokyo
COUNCIL = Camera(36.5, 138.6, 170.0)     # Fukushima to Aichi


# ---------------------------------------------------------------- marks
def pin(d, px, py, r=22, fill=YELLOW, mark="", alpha=1.0, mark_fill=(22, 22, 29)):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), DARK + (a,)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)
    if mark:
        d.text((cx, cy + r * 0.05), mark, font=font(int(r * 1.45)), fill=tuple(mark_fill) + (a,), anchor="mm")


def tokyo_pin(d, x, y, alpha, label=True, r=18):
    pin(d, x, y, r=r, fill=WHITE, alpha=alpha)
    a = int(255 * alpha)
    k, cy = r * 1.15, y - r * 2.1
    for s in (-1, 1):
        d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=DARK + (a,), width=13)
    for s in (-1, 1):
        d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=RED + (a,), width=7)
    if label:
        text(d, (x + r + 10, y - r * 2.1), "東京駅", 30, alpha=alpha, stroke=5, anchor="lm")


def earlier_pins(d, cam, alpha, names_alpha):
    for name, (la, lo) in EARLIER:
        x, y = cam.xy(la, lo)
        if -50 < x < W + 50 and -50 < y < H + 50:
            pin(d, x, y, r=12, alpha=alpha * 0.9)
            left = name == "人口の重心"           # Iida's pin and name are just to its right
            text(d, (x - 18 if left else x + 18, y - 25), name, 26, fill=YELLOW, alpha=alpha * names_alpha, stroke=5,
                 anchor="rm" if left else "lm", bold=True)


def wrap(s, size, maxw):
    """Break at 、 and 。 so each line fits."""
    f = font(size)
    parts, cur = [], ""
    for ch in s:
        cur += ch
        if ch in "、。":
            parts.append(cur)
            cur = ""
    if cur:
        parts.append(cur)
    lines, line = [], ""
    for p in parts:
        if line and f.getlength(line + p) > maxw:
            lines.append(line)
            line = p
        else:
            line += p
    lines.append(line)
    return lines


# ---------------------------------------------------------------- photos
class Photo:
    def __init__(self, ref, focus=(0.5, 0.5), zoom=(1.0, 1.1)):
        sys.path.insert(0, str(REPO / "packages" / "pipeline"))
        from photos import photo_store
        self.im = Image.open(photo_store.path(ref)).convert("RGB")
        self.focus, self.zoom = focus, zoom

    def frame(self, u):
        u = min(max(u, 0.0), 1.0)
        iw, ih = self.im.size
        s = max(W / iw, H / ih) * (self.zoom[0] * (1 - u) + self.zoom[1] * u)
        cx = iw * (0.5 * (1 - u) + self.focus[0] * u)
        cy = ih * (0.5 * (1 - u) + self.focus[1] * u)
        hw, hh = W / 2 / s, H / 2 / s
        cx, cy = min(max(cx, hw), iw - hw), min(max(cy, hh), ih - hh)
        return crop_resize(self.im, (cx - hw, cy - hh, cx + hw, cy + hh), resample=Image.BICUBIC)


# ---------------------------------------------------------------- the chapter
class Chapter:
    def __init__(self):
        self.tl = json.loads(LINES.read_text())
        self.L = self.tl["lines"]
        with open(VOICE, "rb") as f:
            import wave
            with wave.open(f) as w:
                self.total = w.getnframes() / w.getframerate()
        pref, lat, lon, pop = mesh()
        self.md = MeanDistance(lat, lon, pop)
        nums = json.loads(NUMBERS.read_text())["1人あたりの平均距離 km"]
        # the distances on screen are the file's; the formula here must give the same for Iida and Tokyo
        assert abs(self.md(*IIDA) - nums["飯田 (幾何中央値)"]) < 0.15, self.md(*IIDA)
        assert abs(self.md(*TOKYO_STATION) - nums["東京駅"]) < 0.15, self.md(*TOKYO_STATION)
        names = {"飯田 (幾何中央値)": "飯田市", "静岡 (中央点)": "静岡市", "関 (人口重心)": "関市",
                 "辰野 (ゼロポイント)": "辰野町", "名古屋駅": "名古屋駅", "佐久 (半分の円)": "佐久市", "東京駅": "東京駅",
                 "大阪駅": "大阪駅", "西脇 (日本のへそ)": "西脇市"}
        self.bars = sorted(((names[k], v) for k, v in nums.items()), key=lambda r: r[1])
        assert len(self.bars) == 9 and self.bars[0][0] == "飯田市"
        self.diff = nums["東京駅"] - nums["飯田 (幾何中央値)"]

        base = base_lights(lat, lon, pop)
        mask, outline = candidate_mask(base.size)
        shaded = Image.composite(Image.blend(base, Image.new("RGB", base.size, CANDIDATE), 0.55), base, mask)
        shaded = Image.composite(Image.new("RGB", base.size, CANDIDATE), shaded, outline.point(lambda v: v * 0.8))
        self.bases = [(base, 1), (base.reduce(2), 2), (base.reduce(4), 4)]
        self.council_plain = COUNCIL.render([(base, 1)])
        self.council_shaded = COUNCIL.render([(shaded, 1)])
        del shaded, mask, outline

        # 400 people, drawn in proportion to where people live
        rng = np.random.default_rng(4)
        idx = rng.choice(len(pop), 400, replace=False, p=pop / pop.sum())
        self.people = list(zip(lat[idx], lon[idx], rng.uniform(0, 0.9, 400)))

        self.walkers = Image.open(WALKERS).convert("RGBA")
        self.photos = {
            "iida": Photo("commons:人形とけい塔ハミングパル_飯田市_2018-12-13.jpg", (0.72, 0.42), (1.0, 1.12)),
            "tokyo": Photo("commons:Marunouchi_Square_side_of_Tokyo_Station,_across_the_street_from_Daimyo-Koji_Ave.jpg",
                           (0.5, 0.55), (1.0, 1.12)),
            "diet": Photo("commons:National_Diet_Building_-_Tokyo,_Japan_-_DSC06736.JPG", (0.375, 0.31), (1.0, 2.6)),
        }

        L, at = self.L, self.at
        end = lambda i: L[i]["start"] + L[i]["dur"]
        # the search: lines grow, the test point leaves Tokyo, passes Osaka, settles on Iida; then the zoom and the drop
        self.t_lines = L[1]["start"] + 0.1
        self.t_move = [L[1]["start"] + 1.6, L[1]["start"] + 3.4, end(1) - 0.2]
        self.t_zoom = L[2]["start"]
        self.t_drop = at(2, "ナガノ")
        self.t_iida_bar = at(3, "ヘエキン") - 0.6
        self.t_tokyo_bar = at(4, "イイダ") - 0.7
        self.t_tag = at(4, "ニジュウ") - 0.2
        self.t_nishiwaki = L[5]["start"] + 0.2
        self.t_shizuoka, self.t_seki, self.t_nagoya = at(6, "シズオカ"), at(6, "セキシモ"), at(6, "ナゴヤ")
        self.t_close = at(6, "ホトンド")
        self.t_rest = at(6, "ニホンノマンナカ")
        self.t_tochigi, self.t_gifu = at(8, "トチギ"), at(8, "ギフ")
        self.t_second = at(9, "ゼンインガ")

        self.scenes = [  # (start, name, credit)
            (0.0, "gather", CREDIT_ILLUST),
            (L[1]["start"] - 0.25, "search", CREDIT_POP),
            (end(2) + 0.2, "iida", CREDIT_IIDA),
            (self.t_iida_bar - 0.3, "chart", CREDIT_POP),
            (L[4]["start"] - 0.15, "tokyo", CREDIT_TOKYO),
            (self.t_tokyo_bar - 0.3, "chart", CREDIT_POP),
            (L[7]["start"] - 0.25, "diet", CREDIT_DIET),
            (L[8]["start"] - 0.25, "council", CREDIT_POP + "  /  " + CREDIT_COUNCIL),
            (L[9]["start"] - 0.25, "measure", CREDIT_ILLUST + "  /  評価項目: 国会等移転審議会 答申 (1999年)"),
        ]
        self.ends = [s[0] for s in self.scenes[1:]] + [self.total + 1]

    def at(self, i, kana):
        """The time of a word inside a line, by its share of the kana (VOICEVOX gives no word times here)."""
        clean = lambda s: s.replace("'", "").replace("/", "").replace("_", "")
        k, w = clean(self.L[i]["kana"]), clean(kana)
        j = k.find(w)
        assert j >= 0, (i, kana)
        return self.L[i]["start"] + self.L[i]["dur"] * j / len(k)

    # ------------------------------------------------------------ frame
    def frame(self, t) -> Image.Image:
        k = max(i for i, s in enumerate(self.scenes) if s[0] <= t)
        img, photo = self.scene(k, t)
        fade = 0.4
        if k > 0 and t < self.scenes[k][0] + fade:
            prev, pphoto = self.scene(k - 1, t)
            u = ease((t - self.scenes[k][0]) / fade)
            img = Image.blend(prev, img, u)
            photo = pphoto * (1 - u) + photo * u
        img = img.convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        self.panel(d, t, 1 - 0.45 * photo)
        for l in self.L:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                rows = wrap(l["text"], 46, W - 160)
                for j, row in enumerate(reversed(rows)):
                    text(d, (W / 2, 1006 - j * 60), row, 46, anchor="ms", stroke=6)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        credit = self.scenes[k][2]
        f = font(15, True)
        size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
        text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    def scene(self, k, t):
        name = self.scenes[k][1]
        t0, t1 = self.scenes[k][0], self.ends[k]
        if name in self.photos:
            u = (t - t0) / (t1 - t0 + 0.4)
            img = self.photos[name].frame(u).convert("RGBA")
            d = ImageDraw.Draw(img)
            label = {"iida": "長野県飯田市", "tokyo": "東京駅", "diet": "国会議事堂"}[name]
            text(d, (80, 120), label, 64, alpha=ramp(t, t0 + 0.3, 0.4), stroke=7)
            return img.convert("RGB"), 1.0
        return getattr(self, "draw_" + name)(t, t0, t1), 0.0

    # ------------------------------------------------------------ the walkers
    def walkers_to_pin(self, img, t, t0, pin_xy, mark="?", spread=1.0, size=300, y=560):
        d = ImageDraw.Draw(img)
        px, py = pin_xy
        groups = [(-1, 0.0), (1, 0.25), (-1, 0.5), (1, 0.75)]
        for j, (side, delay) in enumerate(groups):
            u = ease((t - t0 - delay) / 4.2)
            start = W / 2 + side * (W / 2 + size)
            stop = W / 2 + side * (size * (0.75 + 0.95 * (j // 2)) * spread)
            x = start + (stop - start) * u
            bob = -abs(math.sin((t - t0) * 7 + j)) * 10 * (1 - u * 0.8)
            g = self.walkers.resize((size, size), Image.LANCZOS)
            if side < 0:
                g = g.transpose(Image.FLIP_LEFT_RIGHT)       # the picture walks left; these come from the left
            yy = y + (j // 2) * 70 - (j % 2) * 30
            img.alpha_composite(g, (int(x - size / 2), int(yy - size / 2 + bob)))
        pop = 1 + 0.2 * math.sin(math.pi * min(max((t - t0 - 0.6) / 0.35, 0), 1))
        pin(d, px, py, r=46 * pop, mark=mark, alpha=ramp(t, t0 + 0.3, 0.3))

    def card_background(self):
        bg = Image.new("RGB", (W, H), (22, 22, 29))
        d = ImageDraw.Draw(bg)
        for y in range(0, H, 4):
            v = y / H
            d.rectangle((0, y, W, y + 4), fill=(int(12 + 10 * v), int(16 + 12 * v), int(30 + 16 * v)))
        return bg.convert("RGBA")

    def draw_gather(self, t, t0, t1):
        img = self.card_background()
        self.walkers_to_pin(img, t, t0, (W / 2, 640))
        return img.convert("RGB")

    def draw_measure(self, t, t0, t1):
        img = self.card_background()
        d = ImageDraw.Draw(img)
        text(d, (W / 2, 150), "国会等移転審議会の評価項目 (1999年)", 40, fill=(210, 216, 230), anchor="ms",
             alpha=ramp(t, t0 + 0.3), bold=True, stroke=4)
        text(d, (W / 2, 280), "全国からのアクセス容易性", 104, anchor="ms", alpha=ramp(t, t0 + 0.7, 0.5), stroke=8)
        self.walkers_to_pin(img, t, self.t_second - 1.0, (W / 2, 780), mark="", spread=1.1, size=260, y=720)
        return img.convert("RGB")

    # ------------------------------------------------------------ the search
    def test_point(self, t):
        a, b, c = self.t_move
        if t <= a:
            return TOKYO_STATION
        if t <= b:
            u = ease((t - a) / (b - a))
            return tuple(p + (q - p) * u for p, q in zip(TOKYO_STATION, OSAKA))
        u = ease((t - b) / (c - b))
        return tuple(p + (q - p) * u for p, q in zip(OSAKA, IIDA))

    def draw_search(self, t, t0, t1):
        cam = fly(WIDE, NEAR, (t - self.t_zoom) / 1.6) if t > self.t_zoom else WIDE
        img = cam.render(self.bases).convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        zoomed = ease((t - self.t_zoom) / 1.6)
        tp = self.test_point(t)
        tx, ty = cam.xy(*tp)
        dim = 1 - 0.45 * ramp(t, self.t_drop + 0.6, 1.0)
        for la, lo, delay in self.people:
            g = ease((t - self.t_lines - delay) / 0.8)
            if g <= 0:
                continue
            x, y = cam.xy(la, lo)
            d.line([(x, y), (x + (tx - x) * g, y + (ty - y) * g)], fill=LIGHT + (int(72 * dim),), width=1)
        earlier_pins(d, cam, ramp(t, t0, 0.4), zoomed)
        x, y = cam.xy(*TOKYO_STATION)
        tokyo_pin(d, x, y, ramp(t, t0, 0.4), label=True)
        if t < self.t_drop:
            pin(d, tx, ty, r=22, mark="?", alpha=ramp(t, self.t_lines + 0.5, 0.3))
            a = ramp(t, self.t_move[0] - 0.4, 0.3)
            if a > 0:
                km = half_up(self.md(*tp))
                text(d, (tx, ty + 14), f"1人あたり {km} km", 34, alpha=a, stroke=6, anchor="mt")
        else:
            u = min((t - self.t_drop) / 0.45, 1)
            fall = (1 - ease(u)) * 160 - 12 * math.sin(math.pi * min(max((t - self.t_drop - 0.45) / 0.2, 0), 1))
            x, y = cam.xy(*IIDA)
            pin(d, x, y - fall, r=24)
            text(d, (x + 36, y - 92), "長野県飯田市", 54, fill=YELLOW, alpha=ramp(t, self.t_drop + 0.2, 0.3), stroke=7)
            text(d, (x + 38, y - 30), "集まる場所", 30, fill=YELLOW, alpha=ramp(t, self.t_drop + 0.5, 0.3), stroke=5,
                 bold=True)
            text(d, (x + 38, y + 14), "1人あたり 318 km", 30, alpha=ramp(t, self.t_drop + 0.5, 0.3), stroke=5,
                 bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    # ------------------------------------------------------------ the chart
    def draw_chart(self, t, t0, t1):
        img = Image.new("RGB", (W, H), (22, 22, 29)).convert("RGBA")
        d = ImageDraw.Draw(img)
        x0, scale = 380, 1100 / 400          # 0 km at x0; 400 km is 1100 px
        top, pitch, bh = 196, 66, 46
        text(d, (80, 70), "1人あたりの平均の移動距離", 50, stroke=0)
        text(d, (80, 132), "道のりではなく、まっすぐ測った距離", 30, fill=(200, 206, 220), bold=True)
        axis_y = top + 9 * pitch - 6
        for km in (0, 100, 200, 300, 400):
            x = x0 + km * scale
            d.line([(x, top - 20), (x, axis_y)], fill=(82, 82, 89, 255), width=2 if km else 4)
            text(d, (x, axis_y + 32), f"{km} km" if km else "0", 26, fill=(170, 178, 196), anchor="ms", bold=True)
        appear = {"飯田市": self.t_iida_bar, "東京駅": self.t_tokyo_bar, "西脇市": self.t_nishiwaki,
                  "静岡市": self.t_shizuoka, "関市": self.t_seki, "名古屋駅": self.t_nagoya}
        for i, (name, km) in enumerate(self.bars):
            y = top + i * pitch
            t_a = appear.get(name, self.t_rest + 0.12 * i)
            a = ramp(t, t_a - 0.1, 0.25)
            colour = YELLOW if name == "飯田市" else WHITE if name == "東京駅" else GREY
            text(d, (x0 - 24, y + bh / 2), name, 40, fill=colour if a > 0 else (90, 96, 114), anchor="rm")
            g = ease((t - t_a) / 0.6)
            if g > 0:
                d.rectangle((x0, y, x0 + km * scale * g, y + bh), fill=colour + (255,))
                text(d, (x0 + km * scale + 18, y + bh / 2), f"{half_up(km)} km", 36, fill=colour,
                     alpha=ramp(t, t_a + 0.4, 0.3), anchor="lm")
        # the gap from Iida, shown at Tokyo's bar
        a = ramp(t, self.t_tag, 0.3)
        if a > 0:
            xi = x0 + self.bars[0][1] * scale
            ti = [n for n, _ in self.bars].index("東京駅")
            yt = top + ti * pitch
            for yy in range(int(top), int(yt + bh), 16):
                d.line([(xi, yy), (xi, yy + 8)], fill=YELLOW + (int(200 * a),), width=3)
            xt = x0 + dict(self.bars)["東京駅"] * scale + 18 + font(36).getlength("345 km") + 24
            tag = f"+{half_up(self.diff)} km"
            tw = font(38).getlength(tag)
            d.rounded_rectangle((xt, yt - 4, xt + tw + 32, yt + bh + 4), radius=12, outline=WHITE + (int(255 * a),),
                                width=4, fill=(41, 41, 48, int(255 * a)))
            text(d, (xt + 16 + tw / 2, yt + bh / 2), tag, 38, anchor="mm", alpha=a)
        # the five near the top differ by less than 5 km
        a = ramp(t, self.t_close, 0.3)
        if a > 0:
            n5 = self.bars[4][1] - self.bars[0][1]
            assert n5 < 5
            xb = x0 + self.bars[4][1] * scale + 190
            y0b, y1b = top - 4, top + 4 * pitch + bh + 4
            c = WHITE + (int(255 * a),)
            d.line([(xb - 16, y0b), (xb, y0b), (xb, y1b), (xb - 16, y1b)], fill=c, width=4)
            text(d, (xb + 20, y1b - 78), "差は", 34, alpha=a, anchor="lm")     # below the panel
            text(d, (xb + 20, y1b - 30), "5 km 未満", 40, alpha=a, anchor="lm")
        return img.convert("RGB")

    # ------------------------------------------------------------ the council
    def draw_council(self, t, t0, t1):
        u = max(ramp(t, self.t_tochigi - 0.2, 0.6), ramp(t, self.t_gifu - 0.2, 0.6))
        img = Image.blend(self.council_plain, self.council_shaded, u).convert("RGBA")
        d = ImageDraw.Draw(img)
        cam = COUNCIL
        # legend first
        a = ramp(t, t0 + 0.2, 0.4)
        d.rounded_rectangle((60, 60, 760, 170), radius=14, fill=(22, 22, 29, int(200 * a)))
        d.rectangle((84, 88, 134, 138), fill=CANDIDATE + (int(255 * a),))
        text(d, (156, 92), "首都機能の移転先の候補地 (1999年)", 34, alpha=a, anchor="la")
        text(d, (156, 134), "おおよその範囲", 26, fill=(200, 206, 220), alpha=a, anchor="la", bold=True)
        for la, lo, s, tt, anchor in ((37.0, 140.75, "栃木・福島地域", self.t_tochigi, "lm"),
                                      (35.25, 136.95, "岐阜・愛知地域", self.t_gifu, "rm")):
            x, y = cam.xy(la, lo)
            text(d, (x, y), s, 50, fill=CANDIDATE, alpha=ramp(t, tt, 0.3), anchor=anchor, stroke=7)
        earlier_pins(d, cam, 1.0, 1.0)
        x, y = cam.xy(*TOKYO_STATION)
        tokyo_pin(d, x, y, 1.0)
        x, y = cam.xy(*IIDA)
        pin(d, x, y, r=24)
        text(d, (x + 34, y - 54), "飯田市", 44, fill=YELLOW, stroke=6, anchor="lm")
        text(d, (x + 36, y - 10), "集まる場所", 28, fill=YELLOW, stroke=5, anchor="lm", bold=True)
        return img.convert("RGB")

    # ------------------------------------------------------------ panel
    def panel(self, d, t, alpha):
        """Top right, the same place in every scene (sizes and colours as ch09's panel, STYLE.md)."""
        x0, y0, x1, row = 1594, 34, 1886, 41
        y1 = y0 + 70 + row * 7 + 6
        t_on = self.t_drop + 0.2
        u = ease((t - t_on) / 0.4)                     # slot K lights over 0.4 s
        lit = K - 1 + (1 if t >= t_on else 0)
        A = lambda v: int(v * alpha)
        d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(22, 22, 29, A(175)))
        text(d, (x0 + 20, y0 + 52), "測り方", 36, alpha=alpha, anchor="ls")
        text(d, (x1 - 20, y0 + 54), f"{lit}/7", 44, fill=YELLOW, alpha=alpha, anchor="rs")
        for k, name in enumerate(PANEL_NAMES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            on = 1.0 if k < K - 1 else u if k == K - 1 else 0.0
            r = 12 * (1 + 0.3 * math.sin(math.pi * u) if k == K - 1 else 1)
            mix = lambda a, b: tuple(int(p + (q - p) * on) for p, q in zip(a, b))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, A(120)), outline=YELLOW + (A(255),), width=3)
            if on > 0:
                d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=YELLOW + (A(255 * on),),
                          outline=(22, 22, 29, A(255 * on)), width=2)
            text(d, (cx, cy + 1), str(k + 1), 17, fill=mix(YELLOW, (22, 22, 29)), alpha=alpha, anchor="mm", bold=True)
            text(d, (cx + 26, cy), name, 28, fill=mix((150, 158, 176), WHITE), alpha=alpha, anchor="lm", bold=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    ch = Chapter()
    if args.stills:
        ts = np.arange(0, ch.total, args.stills)
        cols = 5
        sheet = Image.new("RGB", (cols * 384, math.ceil(len(ts) / cols) * 216))
        for k, t in enumerate(ts):
            fr = ch.frame(t).resize((384, 216), Image.LANCZOS)
            ImageDraw.Draw(fr).text((6, 4), f"{t:.1f}", font=font(18), fill=(255, 80, 80))
            sheet.paste(fr, ((k % cols) * 384, (k // cols) * 216))
        (HERE / "out").mkdir(exist_ok=True)
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    n = int(round(ch.total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-t", f"{ch.total:.3f}", str(out / "ch04.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(ch.frame(i / FPS).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch04.mp4", n / FPS)


if __name__ == "__main__":
    main()
