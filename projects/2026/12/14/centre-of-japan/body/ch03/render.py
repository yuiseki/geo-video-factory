"""Chapter 3: 人口の重心で測る. Drawn frame by frame in Python and timed to the fixed narration.

    python render.py              # candidates/ch03.mp4 (1920x1080, 30 fps, H.264 + MP3)
    python render.py --stills 2.5 # out/stills.jpg, a contact sheet every 2.5 s

Scenes (times come from out/ch03/lines.json; within a line, a word's time is its share of the kana):
  seesaw  a drawn seesaw, a crowd (いらすとや) at each end, west on the left and east on the right;
          the fulcrum, yellow, comes up under the plank where the two balance: 人口の重心
  japan   the lights of Japan with the pins of chapters 1 and 2 and Tokyo; the camera moves in on Gifu and the pin
          人口の重心 drops on 関市 (the panel lights slot 3)
  photo   関市中之保 (関市役所 武儀事務所), the same district as the 2020 centroid, full screen, slow push in
  card    統計局の発表 and our recomputation, side by side, the shared digits marked
  track   a close map of Gifu drawn from the 1 km mesh; the twelve published centroids 1965-2020 dropped in order,
          joined, with a 28 km scale bar
  seesaw  the eastern crowd grows and the fulcrum slides east to the new balance
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
PROJ = HERE.parent.parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
VOICE = HERE.parent / "out" / "ch03" / "voice.wav"
LINES = HERE.parent / "out" / "ch03" / "lines.json"
PARQUET = REPO / "tmp" / ".cache" / "estat-census-mesh-2020" / "T001100.parquet"
LIGHTS = PROJ / "opening" / "out" / "lights_base.png"
CROWD = REPO / "tmp" / ".cache" / "irasutoya" / "group_people_no_dog.png"
PHOTO_REF = "commons:Seki_City_Office_Mugi_Branch_20230715.jpg"

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
YELLOW, CYAN, RED, WHITE = (255, 238, 84), (120, 214, 255), (255, 70, 60), (255, 255, 255)
GREY = (150, 156, 170)
DARK = (22, 22, 29)

BASE_LON, BASE_LAT_MAX, BASE_K = 121.5, 46.8, 200.0
COS0 = math.cos(math.radians(36.0))

TOKYO_STATION = (35.6812, 139.7671)
PINS_BEFORE = [("端の円", (32.0412, 138.5193)), ("陸の重心", (37.3449, 137.5292))]
CENTROID = (35.5677, 137.0557)
MEASURES = ["端の円", "陸の重心", "人口の重心", "集まる場所", "半分ずつ", "全員の円", "半分の円"]
K = 3

POP_CREDIT = "人口: 政府統計の総合窓口(e-Stat)、令和2年国勢調査 1kmメッシュ (総務省統計局) を加工して作成"
STAT_CREDIT = "重心の位置: 総務省統計局「統計トピックス No.135」"
CREDITS = {
    "seesaw": "イラスト: いらすとや",
    "japan": POP_CREDIT,
    "photo": "写真: 先従隗始 / Wikimedia Commons (CC0)",
    "card": STAT_CREDIT + "  /  " + POP_CREDIT,
    "track": STAT_CREDIT + "  /  " + POP_CREDIT,
}

# our recomputation (Bureau's formula on the 2020 1 km mesh), as in ../../trial/japan_centres.py and
# ../../research/findings.md: 北緯35度34分03.6秒 東経137度03分20.4秒 (03.553 s and 20.400 s before rounding)
PUBLISHED = ("北緯", "35度34分03.6", "4秒"), ("東経", "137度03分20.4", "4秒")
OURS = ("北緯", "35度34分03.6", "秒"), ("東経", "137度03分20.4", "秒")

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


def crop_resize(im, box, size=(W, H), resample=Image.BILINEAR, fill=(0, 0, 0)):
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

    def render(self, base):
        s = BASE_K / self.z
        cx = (self.lon - BASE_LON) * COS0 * BASE_K
        cy = (BASE_LAT_MAX - self.lat) * BASE_K
        return crop_resize(base, (cx - W / 2 * s, cy - H / 2 * s, cx + W / 2 * s, cy + H / 2 * s), fill=(22, 22, 29))


def fly(a, b, u):
    u = ease(u)
    z = math.exp(math.log(a.z) * (1 - u) + math.log(b.z) * u)
    w = (1 / z - 1 / a.z) / (1 / b.z - 1 / a.z) if b.z != a.z else u
    return Camera(a.lat + (b.lat - a.lat) * w, a.lon + (b.lon - a.lon) * w, z)


JAPAN = Camera(36.4, 137.6, 82.0)
GIFU = Camera(36.0, 137.6, 280.0)
TRACK = Camera(35.622, 136.909, 4400.0)


def pin(d, px, py, r=22, fill=YELLOW, alpha=1.0):
    if alpha <= 0.01:
        return
    a = int(255 * alpha)
    f, o = tuple(fill[:3]) + (a,), DARK + (a,)
    cx, cy = px, py - r * 2.1
    d.polygon([(px, py), (cx - r * 0.78, cy + r * 0.6), (cx + r * 0.78, cy + r * 0.6)], fill=f, outline=o, width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=f, outline=o, width=3)
    d.polygon([(px, py - 4), (cx - r * 0.7, cy + r * 0.55), (cx + r * 0.7, cy + r * 0.55)], fill=f)
    d.ellipse([cx - r * 0.33, cy - r * 0.33, cx + r * 0.33, cy + r * 0.33], fill=DARK + (a,))


def tokyo_pin(d, x, y, alpha):
    pin(d, x, y, r=18, fill=WHITE, alpha=alpha)
    k, cy = 20, y - 38
    for col, wd in ((DARK, 13), (RED, 7)):
        for s in (-1, 1):
            d.line([(x - k, cy - s * k), (x + k, cy + s * k)], fill=col + (int(255 * alpha),), width=wd)
    text(d, (x + 28, y - 52), "東京", 34, alpha=alpha, stroke=5)


def wrap(s, size, maxw):
    """One line if it fits; otherwise split at the comma nearest the middle (the text itself is unchanged)."""
    f = font(size)
    if f.getlength(s) <= maxw:
        return [s]
    cuts = [i + 1 for i, ch in enumerate(s) if ch in "、。" and i + 1 < len(s)]
    best = min(cuts, key=lambda i: abs(f.getlength(s[:i]) - f.getlength(s[i:])))
    return [s[:best], s[best:]]


def dms(deg):
    d = int(deg)
    m = int((deg - d) * 60)
    return d, m, (deg - d - m / 60) * 3600


# ---------------------------------------------------------------- the close lights of Gifu, from the 1 km mesh
def gifu_lights(cam: Camera) -> Image.Image:
    cache = HERE / "out" / "gifu_lights.png"
    if cache.exists():
        return Image.open(cache).convert("RGB")
    import duckdb
    rows = duckdb.sql(f"SELECT KEY_CODE, CAST(T001100001 AS BIGINT) AS p FROM read_parquet('{PARQUET}') "
                      "WHERE T001100001 IS NOT NULL").fetchnumpy()
    code = rows["KEY_CODE"].astype(np.int64)
    pop = rows["p"].astype(np.float64)
    assert round(pop.sum()) == 126_146_099
    lat = code // 1_000_000 / 1.5 + code // 1000 % 10 / 12 + code // 10 % 10 / 120 + 1 / 240
    lon = code // 10_000 % 100 + 100 + code // 100 % 10 / 8 + code % 10 / 80 + 1 / 160
    vmax = np.log1p(pop.max())
    # a grid at mesh resolution (1/80 deg of longitude, 1/120 of latitude) a little larger than the screen
    lon0, lon1 = cam.lon - (W / 2 + 200) / (COS0 * cam.z), cam.lon + (W / 2 + 200) / (COS0 * cam.z)
    lat0, lat1 = cam.lat - (H / 2 + 200) / cam.z, cam.lat + (H / 2 + 200) / cam.z
    nx, ny = int(round((lon1 - lon0) * 80)), int(round((lat1 - lat0) * 120))
    ix = np.floor((lon - lon0) * 80).astype(int)
    iy = np.floor((lat1 - lat) * 120).astype(int)
    ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    acc = np.zeros((ny, nx), np.float32)
    np.add.at(acc, (iy[ok], ix[ok]), pop[ok])
    v = np.log1p(acc) / vmax
    small = Image.fromarray((np.clip(v * 1.15, 0, 1) * 255).astype(np.uint8))
    # to screen pixels
    sx, sy = COS0 * cam.z / 80, cam.z / 120
    big = small.resize((int(nx * sx), int(ny * sy)), Image.BICUBIC)
    ox, oy = (cam.lon - lon0) * COS0 * cam.z - W / 2, (lat1 - cam.lat) * cam.z - H / 2
    core = big.crop((int(ox), int(oy), int(ox) + W, int(oy) + H)).filter(ImageFilter.GaussianBlur(9))
    glow = core.filter(ImageFilter.GaussianBlur(28))
    halo = core.filter(ImageFilter.GaussianBlur(90))
    c, g, h = (np.asarray(im, np.float32) / 255 for im in (core, glow, halo))
    rgb = (c[..., None] ** 1.6 * np.array([1.0, 0.95, 0.82], np.float32) * 0.9
           + g[..., None] ** 1.6 * np.array([1.6, 1.0, 0.35], np.float32) * 0.35
           + h[..., None] ** 1.6 * np.array([0.9, 0.35, 0.08], np.float32) * 0.3)
    img = np.clip(np.array([22 / 255, 22 / 255, 29 / 255], np.float32) + rgb, 0, 1)
    out = Image.fromarray((img * 255).astype(np.uint8))
    cache.parent.mkdir(parents=True, exist_ok=True)
    out.save(cache)
    return out


def track_points():
    """The twelve published centroids: the 2000 row is the one recomputed by the 2005 method (as in
    research/script_numbers.json), so the line runs through one method from 2000 on."""
    rows = list(csv.DictReader(open(PROJ / "research" / "stat_centroid_1965_2020.csv", encoding="utf-8")))
    pts = []
    for r in rows:
        if r["year"] == "2000" and "旧算出方法" in r["note"]:
            continue
        lo = [float(x) for x in r["lon_dms"].split()]
        la = [float(x) for x in r["lat_dms"].split()]
        pts.append((int(r["year"]), la[0] + la[1] / 60 + la[2] / 3600, lo[0] + lo[1] / 60 + lo[2] / 3600))
    assert len(pts) == 12
    return pts


def km_between(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


# ---------------------------------------------------------------- the frame
class Chapter:
    def __init__(self):
        self.tl = json.loads(LINES.read_text())
        self.L = self.tl["lines"]
        self.total = self.tl["total"]
        self.base = Image.open(LIGHTS).convert("RGB")
        self.gifu = gifu_lights(TRACK)
        self.pts = track_points()
        self.km = km_between(self.pts[0][1:], self.pts[-1][1:])
        sys.path.insert(0, str(REPO / "packages" / "pipeline"))
        from photos import photo_store
        self.photo = Image.open(photo_store.path(PHOTO_REF)).convert("RGB")
        crowd = Image.open(CROWD).convert("RGBA")
        a = np.asarray(crowd).copy()
        r, g, b = a[..., 0].astype(int), a[..., 1].astype(int), a[..., 2].astype(int)
        a[(r > 215) & (g > 160) & (b < 110) & (r - b > 140), 3] = 0      # the yellow sparkles: yellow means a centre
        crowd = Image.fromarray(a).crop(Image.fromarray(a).getbbox())
        self.crowd = crowd.resize((330, int(330 * crowd.height / crowd.width)), Image.LANCZOS)

        L, at = self.L, self.at
        self.t_crowd = L[0]["start"] + 0.2
        self.t_count = at(1, "イチ")
        self.t_needle = at(1, "ハリノ")
        self.t_name = at(1, "ジンコオノ")
        self.t_japan = L[2]["start"] - 0.4
        self.t_in0 = L[3]["start"] - 0.2
        self.t_in1 = self.t_in0 + 1.4
        self.t_drop = at(3, "ギフケン")
        self.t_photo = L[3]["start"] + L[3]["dur"] + 0.2
        self.t_card = at(4, "ケエサン") - 1.0
        self.t_ours = at(4, "ケエサン")
        self.t_same = at(4, "オナジテン")
        self.t_track = L[5]["start"] - 0.3
        self.t_trk0 = at(6, "センキュウヒャク")
        self.t_trk1 = at(6, "ニジュウネンマデ") + 0.4
        self.t_east = at(6, "ヒガシエ")
        self.t_scale = at(6, "ニジュウハチ")
        self.t_seesaw2 = L[7]["start"] - 0.25
        self.t_gather = at(7, "アツマル")
        self.t_pull = at(7, "ヒガシエ")
        self.cuts = [(0, "seesaw"), (self.t_japan, "japan"), (self.t_photo, "photo"), (self.t_card, "card"),
                     (self.t_track, "track"), (self.t_seesaw2, "seesaw")]

    def at(self, i, kana):
        l = self.L[i]
        k = l["kana"].replace("'", "").replace("/", "").replace("_", "")
        j = k.find(kana)
        assert j >= 0, (i, kana, k)
        return l["start"] + l["dur"] * j / len(k)

    def scene(self, t):
        name, t0 = "seesaw", 0.0
        for c0, n in self.cuts:
            if t >= c0:
                name, t0 = n, c0
        return name, t0

    def frame(self, t):
        name, t0 = self.scene(t)
        img = getattr(self, "draw_" + name)(t, t0)
        # a short cross-fade from the previous scene
        i = [c for c, _ in self.cuts].index(t0)
        if i > 0 and t - t0 < 0.4:
            prev_t0, prev = self.cuts[i - 1]
            img = Image.blend(getattr(self, "draw_" + prev)(t, prev_t0), img, ease((t - t0) / 0.4))
        img = img.convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        self.panel(d, t, dim=0.55 if name == "photo" else 1.0)
        for l in self.L:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                for k, s in enumerate(reversed(wrap(l["text"], 46, W - 120))):
                    text(d, (W / 2, 1006 - k * 58), s, 46, anchor="ms", stroke=6)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        credit = CREDITS[name]
        f = font(15, True)
        size = 15 if f.getlength(credit) < W - 40 else int(15 * (W - 40) / f.getlength(credit))
        text(d, (W / 2, H - 9), credit, size, fill=(160, 172, 196), anchor="ms", bold=True)
        img.alpha_composite(hud)
        return img.convert("RGB")

    # ------------------------------------------------------------ the panel, top right, never moves
    def panel(self, d, t, dim=1.0):
        """Same size and colours as ch09 panel() (STYLE.md, 右上の札の寸法). Slot 3 lights with the pin."""
        t_on = self.t_drop + 0.2
        g = ease((t - t_on) / 0.4)                   # 0.4 s to move fill and name colour
        lit = 2 + (1 if t >= t_on else 0)
        x0, y0, x1 = 1594, 34, 1886
        row = 41
        y1 = y0 + 70 + row * 7 + 6
        A = lambda v: int(v * dim)
        d.rounded_rectangle((x0, y0, x1, y1), radius=16, fill=(22, 22, 29, A(175)))
        text(d, (x0 + 20, y0 + 52), "測り方", 36, anchor="ls", alpha=dim)
        text(d, (x1 - 20, y0 + 54), f"{lit}/7", 44, fill=YELLOW, anchor="rs", alpha=dim)
        for k, name in enumerate(MEASURES):
            cy = y0 + 70 + row * k + row / 2
            cx = x0 + 34
            on = 1.0 if k < K - 1 else (g if k == K - 1 else 0.0)
            r = 12.0
            if k == K - 1 and t >= t_on:
                r *= 1 + 0.3 * math.sin(math.pi * min(max((t - t_on) / 0.4, 0), 1))
            mix = lambda a, b: tuple(int(a[i] + (b[i] - a[i]) * on) for i in range(3))
            fill = mix((0, 0, 0), YELLOW) + (A(120 + 135 * on),)
            outline = mix(YELLOW, (22, 22, 29)) + (A(255),)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fill, outline=outline, width=2 if on > 0.5 else 3)
            text(d, (cx, cy + 1), str(k + 1), 17, fill=mix(YELLOW, (22, 22, 29)), anchor="mm", bold=True, alpha=dim)
            text(d, (cx + 26, cy), name, 28, fill=mix((150, 158, 176), WHITE), anchor="lm", bold=True, alpha=dim)

    # ------------------------------------------------------------ seesaw
    def draw_seesaw(self, t, t0):
        img = Image.new("RGB", (W, H), (22, 22, 29))
        d = ImageDraw.Draw(img, "RGBA")
        second = t0 > 0
        # a faint ground and the two directions
        gy = 800
        d.rectangle((0, gy, W, H), fill=(31, 31, 38))
        text(d, (90, gy + 20), "← 西", 44, fill=(200, 206, 222), stroke=5)
        text(d, (W - 90, gy + 20), "東 →", 44, fill=(200, 206, 222), anchor="ra", stroke=5)
        xl, xr = 440, 1380
        plank_y = 600
        # weights: one crowd on each end; in the last line the eastern crowd doubles
        grow = ease((t - self.t_gather) / 1.2) if second else 0.0
        wl, wr = 1.0, 1.0 + grow
        slide = ease((t - self.t_pull) / 1.4) if second else 0.0
        fx = 960 + ((xl + xr * 2) / 3 - 960) * slide     # the balance of 1 west and 2 east
        # the plank
        a_pl = ramp(t, self.t_crowd, 0.5) if not second else 1.0
        d.rounded_rectangle((250, plank_y, 1570, plank_y + 26), 8, fill=(170, 120, 72, int(255 * a_pl)),
                            outline=DARK + (int(255 * a_pl),), width=4)
        # the fulcrum: a needle rising under the plank, yellow, where the two balance
        a_f = ramp(t, self.t_needle, 0.6) if not second else 1.0
        if a_f > 0:
            top = plank_y + 26
            hgt = (gy - top) * a_f
            d.polygon([(fx, top + (gy - top) - hgt), (fx - 70, gy), (fx + 70, gy)], fill=YELLOW + (255,),
                      outline=DARK + (255,), width=4)
            if not second:
                text(d, (fx + 80, gy - 60), "人口の重心", 54, fill=YELLOW, anchor="lm", alpha=ramp(t, self.t_name, 0.4),
                     stroke=6)
            else:
                text(d, (fx + 80, gy - 60), "人口の重心", 54, fill=YELLOW, anchor="lm", stroke=6)
                if slide > 0.02:
                    # where it stood, and the shift east
                    d.line([(960, gy + 6), (960, gy + 40)], fill=(200, 206, 222, 200), width=4)
                    d.line([(960, gy + 24), (fx - 30, gy + 24)], fill=YELLOW + (255,), width=6)
                    d.polygon([(fx - 30, gy + 10), (fx - 4, gy + 24), (fx - 30, gy + 38)], fill=YELLOW + (255,))
        # crowds
        for side, x, w in (("west", xl, wl), ("east", xr, wr)):
            a = ramp(t, self.t_crowd + (0 if side == "west" else 0.25), 0.4) if not second else 1.0
            if a <= 0:
                continue
            n_full = int(w)
            frac = w - n_full
            stack = [(1.0, 1.0)] * n_full + ([(frac, 1.0)] if frac > 0.02 else [])
            for k, (s, _) in enumerate(stack):
                c = self.crowd
                cw, ch = c.size
                if s < 1.0:
                    c = c.resize((max(1, int(cw * (0.6 + 0.4 * s))), max(1, int(ch * (0.6 + 0.4 * s)))))
                    c.putalpha(c.getchannel("A").point(lambda v, s=s: int(v * s)))
                ox = int(x - c.width / 2 + (k * 120 - (len(stack) - 1) * 60))
                oy = plank_y + 4 - c.height - k * 0
                cc = c if a >= 0.99 else _fade(c, a)
                img.paste(cc, (ox, oy), cc)
            label = "大阪のまわりの人" if side == "west" else "東京のまわりの人"
            text(d, (x, plank_y - self.crowd.height - 30), label, 40, anchor="ms", alpha=a, stroke=6)
        if not second:
            text(d, (960, 50), "1億2614万人", 84, anchor="ma", alpha=ramp(t, self.t_count, 0.4), stroke=7)
            text(d, (960, 165), "一人一人が同じ重さ", 44, anchor="ma", alpha=ramp(t, self.t_count + 1.5, 0.4),
                 stroke=6)
        return img

    # ------------------------------------------------------------ Japan, then Gifu with the pin
    def cam_japan(self, t):
        if t <= self.t_in0:
            return JAPAN
        return fly(JAPAN, GIFU, (t - self.t_in0) / (self.t_in1 - self.t_in0))

    def draw_japan(self, t, t0):
        cam = self.cam_japan(t)
        img = cam.render(self.base).convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        for name, (la, lo) in PINS_BEFORE:
            x, y = cam.xy(la, lo)
            if -50 < x < W + 50 and -50 < y < H + 50:
                pin(d, x, y, r=14)
                text(d, (x + 22, y - 30), name, 28, fill=YELLOW, anchor="lm", stroke=5)
        tokyo_pin(d, *cam.xy(*TOKYO_STATION), 1.0)
        if t >= self.t_drop:
            u = min((t - self.t_drop) / 0.45, 1)
            fall = (1 - ease(u)) * 160 - 12 * math.sin(math.pi * min(max((t - self.t_drop - 0.45) / 0.2, 0), 1))
            x, y = cam.xy(*CENTROID)
            pin(d, x, y - fall, r=24, alpha=ramp(t, self.t_drop, 0.15))
            a = ramp(t, self.t_drop + 0.3, 0.3)
            text(d, (x - 40, y - 40), "人口の重心", 50, fill=YELLOW, anchor="rm", alpha=a, stroke=7)
            text(d, (x - 40, y + 14), "岐阜県関市", 36, anchor="rm", alpha=a, stroke=6)
        img.alpha_composite(hud)
        return img.convert("RGB")

    # ------------------------------------------------------------ the photo
    def draw_photo(self, t, t0):
        u = ease((t - t0) / (self.t_card - t0 + 0.4))
        s = 1.0 + 0.08 * u
        im = self.photo
        sw, sh = W / s, H / s
        cx, cy = im.width / 2 + 120 * u, im.height / 2 - 40 * u
        cover = max(W / im.width, H / im.height)
        sw, sh = sw / cover, sh / cover
        img = crop_resize(im, (cx - sw / 2, cy - sh / 2, cx + sw / 2, cy + sh / 2), resample=Image.BICUBIC)
        d = ImageDraw.Draw(img, "RGBA")
        a = ramp(t, t0 + 0.3, 0.4)
        text(d, (70, 56), "岐阜県関市中之保", 56, alpha=a, stroke=7)
        text(d, (72, 130), "人口の重心と同じ地区", 38, fill=YELLOW, alpha=a, stroke=6)
        return img

    # ------------------------------------------------------------ the card
    def draw_card(self, t, t0):
        img = Image.new("RGB", (W, H), (22, 22, 29))
        d = ImageDraw.Draw(img, "RGBA")
        text(d, (W / 2, 120), "2020年の人口の重心", 72, anchor="ma", stroke=6)
        cols = ((560, "統計局の発表", PUBLISHED, t0 + 0.2), (1360, "わたしたちの計算", OURS, self.t_ours))
        same = ramp(t, self.t_same, 0.5)
        for cx, title, rows, ta in cols:
            a = ramp(t, ta, 0.4)
            if a <= 0:
                continue
            d.rounded_rectangle((cx - 380, 410, cx + 380, 775), 22, fill=(40, 40, 47, int(255 * a)),
                                outline=(90, 100, 130, int(255 * a)), width=3)
            text(d, (cx, 435), title, 50, anchor="ma", alpha=a, stroke=0)
            for k, (lab, head, tail) in enumerate(rows):
                y = 600 + k * 120
                text(d, (cx - 330, y), lab, 44, anchor="ls", alpha=a, fill=CYAN)
                fh = font(58)
                x = cx - 215
                d.text((x, y), head, font=fh, fill=WHITE + (int(255 * a),), anchor="ls")
                wh = fh.getlength(head)
                if same > 0:
                    d.line([(x, y + 18), (x + wh * same, y + 18)], fill=YELLOW + (int(255 * a),), width=8)
                if tail != "秒":
                    d.text((x + wh, y), tail[0], font=fh, fill=GREY + (int(255 * a),), anchor="ls")
                    wh += fh.getlength(tail[0])
                d.text((x + wh, y), "秒", font=fh, fill=WHITE + (int(255 * a),), anchor="ls")
        a = ramp(t, self.t_same + 0.3, 0.4)
        text(d, (W / 2, 800), "10分の1秒まで同じ", 60, fill=WHITE, anchor="ma", alpha=a, stroke=6)
        return img

    # ------------------------------------------------------------ the track, 1965 to 2020
    def draw_track(self, t, t0):
        img = self.gifu.copy().convert("RGBA")
        hud = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(hud)
        cam = TRACK
        text(d, (70, 70), "岐阜県", 52, alpha=ramp(t, t0 + 0.2, 0.4), stroke=6)
        n = len(self.pts)
        span = self.t_trk1 - self.t_trk0
        times = [self.t_trk0 + span * i / (n - 1) for i in range(n)]
        xy = [cam.xy(la, lo) for _, la, lo in self.pts]
        # the line joins the points already dropped, drawn on as each is said
        for i in range(1, n):
            g = ease((t - times[i - 1]) / max(0.15, times[i] - times[i - 1]))
            if g <= 0:
                continue
            (x0, y0), (x1, y1) = xy[i - 1], xy[i]
            d.line([(x0, y0), (x0 + (x1 - x0) * g, y0 + (y1 - y0) * g)], fill=DARK + (255,), width=12)
            d.line([(x0, y0), (x0 + (x1 - x0) * g, y0 + (y1 - y0) * g)], fill=YELLOW + (255,), width=6)
        for i, ((yr, la, lo), (x, y), ti) in enumerate(zip(self.pts, xy, times)):
            last = i == n - 1
            if last:
                show = 1.0          # 2020 is there from the start: it is where we are
            else:
                show = ramp(t, ti, 0.2)
            if show <= 0:
                continue
            r = 11 if not last else 15
            d.ellipse((x - r, y - r, x + r, y + r), fill=YELLOW + (int(255 * show),), outline=DARK + (int(255 * show),),
                      width=3)
            above = i % 2 == 0
            size = 34 if i in (0, n - 1) else 27
            dy = -26 if above else 30
            anchor = "ms" if above else "ma"
            if last:
                text(d, (x + 26, y + 6), f"{yr}年", 40, fill=YELLOW, anchor="lm", alpha=show, stroke=6)
            else:
                text(d, (x, y + dy), str(yr) + ("年" if i == 0 else ""), size, alpha=show, anchor=anchor, stroke=5,
                     bold=i != 0)
        # the scale bar: 28 km east-west at this latitude
        a = ramp(t, self.t_scale, 0.4)
        if a > 0:
            lat = (self.pts[0][1] + self.pts[-1][1]) / 2
            px = 28.0 / (111.32 * math.cos(math.radians(lat))) * COS0 * cam.z
            x0, y = xy[0][0], 850
            g = ease((t - self.t_scale) / 0.8)
            col = WHITE + (int(255 * a),)
            d.line([(x0, y), (x0 + px * g, y)], fill=DARK + (int(255 * a),), width=14)
            d.line([(x0, y), (x0 + px * g, y)], fill=col, width=8)
            for xx in (x0, x0 + px * g):
                d.line([(xx, y - 18), (xx, y + 18)], fill=col, width=6)
            text(d, (x0 + px / 2, y - 22), "28 km", 46, anchor="ms", alpha=ramp(t, self.t_scale + 0.5, 0.3), stroke=6)
        a = ramp(t, self.t_east, 0.4)
        if a > 0:
            text(d, (xy[-1][0] + 26, xy[-1][1] + 56), "東へ →", 40, fill=WHITE, anchor="lm", alpha=a, stroke=6)
        img.alpha_composite(hud)
        return img.convert("RGB")


def _fade(im, a):
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    ch = Chapter()
    print("1965->2020 km", round(ch.km, 2))
    print({k: round(v, 2) for k, v in vars(ch).items() if k.startswith("t_")})
    n = int(round(ch.total * FPS))
    if args.stills:
        ts = np.arange(0.25, ch.total, args.stills)
        cols = 5
        sheet = Image.new("RGB", (cols * 384, math.ceil(len(ts) / cols) * 216))
        for k, t in enumerate(ts):
            sheet.paste(ch.frame(t).resize((384, 216), Image.LANCZOS), ((k % cols) * 384, (k // cols) * 216))
            ImageDraw.Draw(sheet).text(((k % cols) * 384 + 6, (k // cols) * 216 + 4), f"{t:.1f}", fill=(255, 0, 255))
        (HERE / "out").mkdir(exist_ok=True)
        sheet.save(HERE / "out" / "stills.jpg", quality=88)
        print(HERE / "out" / "stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(VOICE), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-t", f"{ch.total:.3f}",
           str(out / "ch03.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n + 1):
        p.stdin.write(ch.frame(min(i / FPS, ch.total - 1e-3)).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(out / "ch03.mp4", ch.total)


if __name__ == "__main__":
    main()
