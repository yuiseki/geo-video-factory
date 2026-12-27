"""12月29日〜1月1日の4本 (まっすぐな道、輪の鉄道、上越線の輪、神社) の v6 サムネイル。

v6 の決まり (絵を先に決め、画面いっぱいに 1 つだけ置く) は scripts/v6_dec28.py にある。
使い方: python3 scripts/v6_yearend.py [straight|loops|joetsu|shrine ...]   (空中写真のタイルは最初の 1 回だけ取る)
"""

import io
import math
import sys
import time
import urllib.error
import urllib.request

import numpy as np
import thumbnail_v51 as v51
import v5_dec31 as shrine_v5
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from thumbnail_v5 import stamp
from v5_dec26_29 import load
from v6_dec28 import sea, words
from v6_jan03 import tint

CACHE = v51.ROOT / "tmp/.cache/v6-yearend"
SLUGS = {
    "straight": "2026-12/2026-12-29-straightest-road",
    "loops": "2026-12/2026-12-30-loop-railways",
    "joetsu": "2026-12/2026-12-31-joetsu-loop",
    "shrine": "2027-01/2027-01-01-shrine-names",
}
RED, DARK, WHITE = (255, 40, 24), (16, 20, 26), (255, 255, 255)
SEAL = {"size": 125, "color": (243, 63, 47)}


def done(im):
    return im.convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)


def vivid(im, light=1.15, colour=1.35):
    return ImageEnhance.Color(ImageEnhance.Brightness(im).enhance(light)).enhance(colour)


# ---- 道の上から、地平線まで見通す絵 ----------------------------------------
class Mosaic:
    """道に沿った空中写真。タイルは取った物を tmp/.cache に残す。"""

    def __init__(self, z, pts):
        self.z, n = z, 2**z
        tiles = sorted({(int(x), int(y)) for x, y in (self.world(p, n) for p in pts)})
        self.x0, self.y0 = (min(t[i] for t in tiles) for i in (0, 1))
        w, h = (max(t[i] for t in tiles) - o + 1 for i, o in ((0, self.x0), (1, self.y0)))
        im = Image.new("RGB", (w * 256, h * 256))
        for x, y in tiles:
            im.paste(self.tile(x, y), ((x - self.x0) * 256, (y - self.y0) * 256))
        self.a = np.asarray(im)

    @staticmethod
    def world(p, n):
        lat, lon = p
        return (lon + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n

    def tile(self, x, y):
        f = CACHE / f"photo/{self.z}/{x}/{y}.jpg"
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{self.z}/{x}/{y}.jpg"
            f.write_bytes(urllib.request.urlopen(url, timeout=20).read())
            time.sleep(0.05)
        return Image.open(io.BytesIO(f.read_bytes())).convert("RGB")

    def at(self, lat, lon):
        x, y = self.world((lat, lon), 2**self.z)
        x, y = (x - self.x0) * 256, (y - self.y0) * 256
        ok = (x >= 0) & (y >= 0) & (x < self.a.shape[1] - 1) & (y < self.a.shape[0] - 1)
        px = self.a[np.clip(y, 0, self.a.shape[0] - 1).astype(int), np.clip(x, 0, self.a.shape[1] - 1).astype(int)]
        return px, ok & (px.max(-1) > 0)


def along(a, b, height, horizon, focal, centre, line, side=0.0):
    """a から b への直線の上空 height m から、b の方を見た絵 (1920x1080)。地面は平らとみなす。line は線の幅 (m)。"""
    mlat = 111_000.0
    mlon = mlat * math.cos(math.radians((a[0] + b[0]) / 2))
    d = np.array([(b[1] - a[1]) * mlon, (b[0] - a[0]) * mlat])
    length = float(np.hypot(*d))
    f, r = d / length, np.array([d[1], -d[0]]) / length  # 前、右 (東、北)

    def ll(fwd, right):
        e, n = f[0] * fwd + r[0] * right, f[1] * fwd + r[1] * right
        return a[0] + n / mlat, a[1] + e / mlon

    near = [ll(u, v) for u in range(0, 5000, 200) for v in range(-900, 901, 200)]
    mid = [ll(u, v) for u in range(0, 17000, 600) for v in range(-21000, 21001, 600) if abs(v) < 1200 + 1.2 * u]
    maps = [Mosaic(14, mid), Mosaic(16, near)]  # 13 以下は衛星画像で出典が違うので使わず、遠くは霞ませる
    s = 2  # 2 倍で描いて縮める
    x, y = np.meshgrid(np.arange(1920 * s) / s, np.arange(1080 * s) / s)
    down = np.maximum((y - horizon) / focal, 1e-5)
    fwd = height / down
    right = (x - centre) / focal * fwd - side
    lat, lon = ll(fwd, right)
    out = np.zeros((*x.shape, 3), "f4") + 90
    for m in maps:
        px, ok = m.at(lat, lon)
        out[ok] = px[ok]
    out = np.asarray(vivid(Image.fromarray(out.astype("uint8")), 1.25, 1.5), "f4")
    haze = np.clip((fwd - 5000) / 11000, 0, 1)[..., None]
    out = out * (1 - haze) + np.array([176, 214, 240], "f4") * haze
    for w, col in ((line * 1.7, WHITE), (line, RED)):
        on = (np.abs(right) < np.maximum(w / 2, 2.2 * fwd / focal)) & (fwd < length)
        out[on] = col
    sky = y < horizon
    t = np.clip(y / horizon, 0, 1)[..., None]
    out = np.where(sky[..., None], np.array([34, 104, 196], "f4") * (1 - t) + np.array([190, 224, 246], "f4") * t, out)
    return Image.fromarray(out.clip(0, 255).astype("uint8")).resize((1920, 1080), Image.Resampling.LANCZOS)


def straight():
    (C,) = load("straightest-road", "common")
    p = C.DATA()["chords"]
    im = done(along(p["r12"]["a"], p["r12"]["b"], 150, 300, 1150, 1330, 26))
    a = words(im, ("29km", "white", 225), ("直線？", v51.YELLOW, 225), width=760, y=110)
    stamp(a, centre=(1190, 90), **SEAL)

    cam = C.fit(141.55, 42.55, 143.75, 43.85, (1010, 20, 1900, 1070))
    g = C.shot("hokkaido", cam)
    (F,) = load("farthest-from-station", "common")
    mask = Image.new("L", g.size)
    for ring in F.polys("land")[0]:
        x, y = C.xy(cam, ring[:, 1], ring[:, 0])
        if x.max() > 0 and y.max() > 0 and x.min() < 1920 and y.min() < 1080 and np.ptp(x) + np.ptp(y) > 3:
            ImageDraw.Draw(mask).polygon(list(zip(x.tolist(), y.tolist())), fill=255)
    im = Image.composite(tint(g, (24, 74, 52), (196, 226, 150)), sea(g.size), mask)
    for n, col in (("r12", RED), ("tok30", (255, 255, 0))):
        q = [C.pt(cam, v) for v in C.chord_pts(n)]
        C.Pen().line(q, 62).put(im, DARK)
        C.Pen().line(q, 40).put(im, col)
    b = words(done(im), ("日本一は", "white", 165), ("どっち？", v51.YELLOW, 185), width=640, y=60)
    stamp(b, centre=(1190, 635), **SEAL)

    im = done(along(p["tok30"]["b"], p["tok30"]["a"], 700, 230, 1100, 1480, 60))
    c = words(im, ("北海道は", "white", 185), ("なぜ直線？", v51.YELLOW, 172), width=860, y=300)
    stamp(c, centre=(1190, 90), **SEAL)
    return (("1-horizon", a), ("2-which", b), ("3-hokkaido", c))


# ---- 輪の鉄道 --------------------------------------------------------------
def rail(C, im, pts, w, col):
    C.Pen().line(pts, w + 18).put(im, DARK)
    C.Pen().line(pts, w).put(im, col)


def loops():
    from v51_jan03 import C

    def ground(cam):
        g = C.shot("tokyo", cam, edge=False)
        water = g.convert("L").filter(ImageFilter.MedianFilter(5)).point(lambda v: 255 if v < 30 else 0)
        return Image.composite(sea(g.size), tint(g, (22, 34, 40), (92, 112, 112)), water)

    cam = C.fit(139.625, 35.655, 139.803, 35.766, (560, 60, 1900, 1050))
    im = ground(cam)
    rail(C, im, C.on(cam, C.DATA()["oedo_path"]), 46, (255, 60, 170))
    a = words(done(im), ("大江戸線は", "white", 150), ("1周する？", v51.YELLOW, 165), width=780, y=40)
    stamp(a, centre=(100, 625), **SEAL)

    cam = C.fit_ring("山手線", (1090, 30, 1800, 1050))
    im = ground(cam)
    q = C.on(cam, C.ring_pts("山手線"))
    C.Pen().poly(q).put(im, (150, 235, 60), 0.8)
    rail(C, im, q, 44, WHITE)
    b = words(done(im), ("山手線は", "white", 165), ("日本一？", v51.YELLOW, 185), width=690, y=60)
    stamp(b, centre=(100, 625), **SEAL)

    im = sea((1920, 1080))
    for n, x, y, h, col in (("山手線", 1560, 540, 960, (150, 235, 60)), ("大阪環状線", 1040, 800, 440, (255, 90, 50)), ("名城線", 250, 830, 390, (190, 120, 255)), ("札幌市電", 620, 860, 300, (80, 210, 255))):
        r = np.asarray(C.ring_pts(n), "f8")
        ppk = h / (np.ptp(r[:, 1]) * 110.95)
        for w, k in ((44, DARK), (26, col)):
            C.glyph(im, n, x, y, ppk, k, w, fill=0)
    c = words(done(im), ("1周できる", "white", 165), ("鉄道は？", v51.YELLOW, 185), width=850, y=30)
    return (("1-oedo", a), ("2-yamanote", b), ("3-rings", c))


# ---- 上越線の輪 ------------------------------------------------------------
def joetsu():
    C, S = load("joetsu-loop", "common", "scenes")

    def scene(name, col=RED, w=46, new=False, **view):
        cam = S.loop_cam(name, **view)
        g = cam.image()
        im = tint(g, (12, 46, 34), (214, 236, 178))
        if new:
            r = S.NEW
            at = S.LOOPS[name]["cross"]
            near = r[np.hypot((r[:, 3] - at[0]) * 0.8, r[:, 4] - at[1]) < 0.2]
            C.rail(im, cam, near, DARK, 48, tunnel=False, halo=0)
            C.rail(im, cam, near, WHITE, 30, tunnel=False, halo=0)
        at = S.LOOPS[name]["span"]
        old = S.OLD[(S.OLD[:, 0] > at[0] - 9) & (S.OLD[:, 0] < at[1] + 9)]
        C.rail(im, cam, old, DARK, w + 20, tunnel=False, halo=0)
        C.rail(im, cam, old, col, w, tunnel=False, halo=0)
        return done(im)

    a = words(scene("yubiso", az=180, tilt=48, s=0.74, cy=600, cx=1450, exag=2), ("なぜ線路が", "white", 160), ("1周する？", v51.YELLOW, 175), width=780, y=50)
    stamp(a, centre=(100, 625), **SEAL)
    b = words(scene("matsukawa", new=True, az=200, tilt=45, s=0.72, cy=600, cx=1430, exag=2), ("東京行き", "white", 165), ("だけ1周？", v51.YELLOW, 170), width=760, y=50)
    stamp(b, centre=(100, 625), **SEAL)
    c = words(scene("yubiso", az=0, tilt=0, s=0.78, cy=560, cx=1470, exag=1), ("山の中で", "white", 165), ("ぐるり？", v51.YELLOW, 190), width=690, y=50)
    stamp(c, centre=(100, 625), **SEAL)
    return (("1-loop", a), ("2-tokyo-bound", b), ("3-above", c))


# ---- 神社 ------------------------------------------------------------------
def shrine():
    left = shrine_v5.photo("inari_torii.jpg", (0.12, 0.0, 0.95, 1.0), (760, 720))
    right = shrine_v5.photo("iwashimizu.jpg", (0.17, 0.02, 0.93, 0.98), (760, 720))
    im, m = Image.new("RGB", (1280, 720)), Image.new("L", (1280, 720))
    im.paste(right, (520, 0))
    ImageDraw.Draw(m).polygon([(0, 0), (720, 0), (560, 720), (0, 720)], fill=255)
    lay = Image.new("RGB", im.size)
    lay.paste(left, (0, 0))
    im = vivid(Image.composite(lay, im, m), 1.08, 1.2)
    ImageDraw.Draw(im).line([(720, -5), (560, 725)], fill="white", width=14)
    a = words(im, ("日本一多い神社", "white", 150), width=1200, x=40, y=30)
    words(a, ("どっち？", v51.YELLOW, 230), width=900, x=215, y=470)

    c = shrine_v5.body_common()
    japan = c.Map(lon0=113.6, lat1=45.9, k=71, inset=(1690, 640, 2.4))
    chart = japan.paint({code: c.FILL[k] for code, k in shrine_v5.top_lineage().items()}).convert("RGB")
    land = Image.fromarray((japan.land[..., 0] * 255).astype("uint8")).resize(chart.size)
    chart = done(Image.composite(vivid(chart, 1.2, 1.35), sea(chart.size), land))
    b = words(chart, ("あなたの県", "white", 150), ("何の神様？", v51.YELLOW, 150), width=780, y=50)
    stamp(b, centre=(1190, 635), **SEAL)

    im = vivid(shrine_v5.photo("inari_torii.jpg", (0.0, 0.0, 1.0, 1.0), (1280, 720)), 1.05, 1.25)
    d = words(im, ("なぜ稲荷は", "white", 165), ("多い？", v51.YELLOW, 220), width=760, y=270)
    stamp(d, centre=(1190, 90), **SEAL)
    return (("1-which", a), ("2-map", b), ("3-inari", d))


def render(root, which):
    for key in which:
        out = root / SLUGS[key] / "thumbnails/v6"
        out.mkdir(parents=True, exist_ok=True)
        sheet = Image.new("RGB", (1152, 216))
        for i, (name, im) in enumerate(globals()[key]()):
            im.save(out / f"{name}.jpg", quality=94, subsampling=0)
            sheet.paste(im.resize((384, 216), Image.Resampling.LANCZOS), (384 * i, 0))
        sheet.save(out / "preview.png")
        print(key, flush=True)


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release", sys.argv[1:] or tuple(SLUGS))
