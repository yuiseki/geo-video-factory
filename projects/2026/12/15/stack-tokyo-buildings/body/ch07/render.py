"""Chapter 7: a tower for each ward (区ごとの塔).

    python3 render.py              # candidates/ch07.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words, so a re-synthesised voice still fits):
  map       every building from above, ward by ward; the wards spoken about lit and named; the question
  bars      23 bars, one tower per ward, tall to short, the ISS line (400 km); hidden until the answer
  setagaya  photo: Setagaya from the air (GSI), with a card: its buildings
  bars      again: Adachi, Ota, Nerima, then Chiyoda
  count     a card: the buildings of Setagaya and Chiyoda as two bars, "17 分の 1"
  palace    photo: the Imperial Palace and Marunouchi from the air (GSI)
  bars      again: Chuo
  product   a card: a ward's tower = its buildings x their mean height, Chiyoda against Setagaya
The wards' counts and heights come from trial/records_summary_2025.json ("wards", one row per building).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import CORAL, GREY, H, PALE, SPACE, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(7)
ISS_KM = 400.0
REF_SETAGAYA = "commons:GSI_CKT20092-C68-25.jpg"
REF_PALACE = "commons:GSI_CKT20092-C57-15_20090427.jpg"
CREDIT_GSI = "写真: 国土地理院 (CC BY 4.0)"

NAMES = {13101: "千代田区", 13102: "中央区", 13103: "港区", 13104: "新宿区", 13105: "文京区", 13106: "台東区",
         13107: "墨田区", 13108: "江東区", 13109: "品川区", 13110: "目黒区", 13111: "大田区", 13112: "世田谷区",
         13113: "渋谷区", 13114: "中野区", 13115: "杉並区", 13116: "豊島区", 13117: "北区", 13118: "荒川区",
         13119: "板橋区", 13120: "練馬区", 13121: "足立区", 13122: "葛飾区", 13123: "江戸川区"}
CODE = {v: k for k, v in NAMES.items()}

# ---------------------------------------------------------------- numbers from the records
_raw = json.loads((C.PROJ / "trial" / "records_summary_2025.json").read_text())["wards"]
WARDS = {int(k): v for k, v in _raw.items() if int(k) in NAMES}          # 13999 (no ward) left out
ORDER = sorted(WARDS, key=lambda c: -WARDS[c]["km"])                      # tall to short
KM = {c: WARDS[c]["km"] for c in WARDS}
N = {c: WARDS[c]["n"] for c in WARDS}
MEAN = {c: KM[c] * 1000 / N[c] for c in WARDS}
TOP, LOW = ORDER[0], ORDER[-1]
MOST = max(WARDS, key=lambda c: N[c])
MEAN_RANK = sorted(WARDS, key=lambda c: -MEAN[c])


# ---------------------------------------------------------------- times, found by the words of the narration
def line(words):
    for i, l in enumerate(CH.lines):
        if words in l["text"]:
            return i
    raise KeyError(words)


def at(words, kana=None, frac=0.0):
    i = line(words)
    if kana:
        try:
            return CH.at(i, kana)
        except KeyError:
            pass
    return CH.lines[i]["start"] + frac * CH.lines[i]["dur"]


def backdrop():
    g = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([36, 36, 44]), np.array([17, 17, 22])
    arr = (top + (bot - top) * g) * np.ones((1, W, 1))
    return Image.fromarray(arr.astype(np.uint8)).convert("RGB")


def shrink(img, k=1.5):
    sc = max(W / img.width, H / img.height) * k
    return img if sc >= 1 else img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)


# ---------------------------------------------------------------- scene: the map, ward by ward
class MapScene:
    MW, MH, OX, OY = 1300, 1040, 560, 10

    def __init__(self):
        lon0, lon1, lat0, lat1 = 139.55, 139.93, 35.515, 35.83          # building_views.dots's frame
        kx = math.cos(math.radians(35.68))
        s = min(self.MW / ((lon1 - lon0) * kx), self.MH / (lat1 - lat0))
        proj = lambda lon, lat: (((lon - lon0) * kx * s + (self.MW - (lon1 - lon0) * kx * s) / 2),
                                 ((lat1 - lat) * s + (self.MH - (lat1 - lat0) * s) / 2))
        codes = sorted(NAMES)
        acc = np.zeros((len(codes), self.MH, self.MW), np.float32)
        self.label = {}
        for j, c in enumerate(codes):
            lon, lat = [], []
            with (C.CACHE / f"{c}.csv").open() as f:
                for r in csv.DictReader(f):
                    try:
                        h, x, y = float(r["height_m"]), float(r["lon"]), float(r["lat"])
                    except ValueError:
                        continue
                    if 0 < h < 700:
                        lon.append(x), lat.append(y)
            px, py = proj(np.array(lon), np.array(lat))
            px, py = px.astype(int), py.astype(int)
            ok = (px >= 0) & (px < self.MW) & (py >= 0) & (py < self.MH)
            np.add.at(acc[j], (py[ok], px[ok]), 1.0)
            self.label[c] = (self.OX + float(np.median(px)), self.OY + float(np.median(py)))
        tot = acc.sum(0)
        wid = acc.argmax(0)
        v = np.clip(np.log1p(tot) / math.log1p(np.percentile(tot[tot > 0], 99)), 0, 1)
        glow = np.asarray(Image.fromarray((v * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))) / 255
        self.v = np.clip(v * 0.95 + glow * 0.6, 0, 1).astype(np.float32)
        self.wid = wid
        self.codes = codes
        self.bg = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        import building_views
        self.bg.alpha_composite(building_views.stars(seed=5, n=160).resize((W, H)))
        self.bg = self.bg.convert("RGB")
        self.t_q = at("どの区の塔", "ドノ")
        self.t_chiyoda = at("超高層ビルの集まる、千代田区", "チヨダクヤ")
        self.t_minato = at("超高層ビルの集まる、千代田区", "ミナトク")

    def __call__(self, t):
        lit = []
        if t >= self.t_chiyoda:
            lit.append(CODE["千代田区"])
        if t >= self.t_minato:
            lit.append(CODE["港区"])
        f = np.full(len(self.codes), 0.75 if not lit else 0.3, np.float32)
        for c in lit:
            f[self.codes.index(c)] = 1.0
        # odd and even wards a little apart, so the wards show
        f *= np.array([1.0 if k % 2 == 0 else 0.85 for k in range(len(self.codes))], np.float32)
        val = self.v * f[self.wid]
        rgb = val[..., None] * np.array(CORAL, np.float32)
        im = self.bg.copy().convert("RGBA")
        im.alpha_composite(Image.fromarray(np.dstack([rgb, self.v * 255]).astype(np.uint8)), (self.OX, self.OY))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, 0.3, 0.5)
        text(d, (72, 150), "23区それぞれの建物だけで", 48, anchor="ls", alpha=a, stroke=4)
        text(d, (72, 220), "塔を作ったら", 48, anchor="ls", alpha=a, stroke=4)
        b = ramp(t, self.t_q, 0.4)
        text(d, (72, 340), "どの区の塔が", 64, fill=CORAL, anchor="ls", alpha=b, stroke=5)
        text(d, (72, 420), "いちばん高い？", 64, fill=CORAL, anchor="ls", alpha=b, stroke=5)
        for c, tc in ((CODE["千代田区"], self.t_chiyoda), (CODE["港区"], self.t_minato)):
            e = ramp(t, tc, 0.3)
            if e > 0:
                x, y = self.label[c]
                text(d, (x, y), NAMES[c], 52, anchor="mm", alpha=e, stroke=6)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- scene: the bars
class Bars:
    X0, PITCH, BW, BASE, PXKM = 120, 76, 54, 700, 520 / 1546.0

    def __init__(self, t0, focus, reveal=None, notes=()):
        """focus: [(time, [ward codes])] the bars lit from that time; reveal: when the bars grow (None: shown);
        notes: [(time, kind)] labels."""
        self.t0, self.focus, self.reveal, self.notes = t0, focus, reveal, dict(notes)
        self.pxkm = 440 / KM[TOP]

    def x(self, k):
        return self.X0 + self.PITCH * k

    def lit(self, t, c):
        v = 0.0
        for k, (ts, cs) in enumerate(self.focus):
            te = self.focus[k + 1][0] if k + 1 < len(self.focus) else 1e9
            if c in cs:
                v = max(v, min(ramp(t, ts, 0.25), 1 - ramp(t, te, 0.25)))
        return v

    def note(self, t, kind):
        return ramp(t, self.notes[kind], 0.35) if kind in self.notes else 0.0

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 110), "23区それぞれの建物だけで積んだ塔", 48)
        xe = self.x(len(ORDER)) + 10
        d.line((self.X0 - 30, self.BASE, xe, self.BASE), fill=PALE + (255,), width=3)
        text(d, (self.X0 - 40, self.BASE), "0", 36, fill=PALE, anchor="rm", bold=True)
        yi = self.BASE - ISS_KM * self.pxkm
        C.dashed_h(d, yi, SPACE + (220,), x0=self.X0 - 30, x1=xe, dash=16, gap=12, width=3)
        yl = self.BASE - max(KM[c] for c in ORDER[-6:]) * self.pxkm - 24     # above the short bars on the right
        text(d, (xe, yl), "国際宇宙ステーション (400 km)", 40, fill=(160, 210, 255), anchor="rs", stroke=4)
        C.dotted(d, (xe - 8, yl + 8), (xe - 8, yi - 6), SPACE + (220,), step=10, r=2)
        g = 1.0 if self.reveal is None else ease((t - self.reveal) / 0.9)
        if g <= 0:
            text(d, (960, 430), "？", 200, fill=PALE, anchor="mm", alpha=0.5)
        for k, c in enumerate(ORDER):
            x = self.x(k)
            hp = KM[c] * self.pxkm * g
            v = self.lit(t, c)
            col = tuple(int(GREY[j] + (CORAL[j] - GREY[j]) * v) for j in range(3))
            if g > 0:
                d.rectangle((x, self.BASE - max(2, hp), x + self.BW, self.BASE), fill=col + (255,))
                for j, ch in enumerate(NAMES[c]):
                    text(d, (x + self.BW / 2, self.BASE + 46 + 42 * j), ch, 38, fill=WHITE if v > 0.5 else PALE,
                         anchor="ms", alpha=g * (0.7 + 0.3 * v))
        # labels
        xt = self.x(0)
        a = self.note(t, "top")
        if a > 0:
            text(d, (xt, self.BASE - KM[TOP] * self.pxkm - 20), f"{KM[TOP]:,.0f} km", 52, fill=CORAL, anchor="ls",
                 alpha=a)
        a = self.note(t, "x4")
        if a > 0:
            text(d, (xt + 270, self.BASE - KM[TOP] * self.pxkm - 20), f"ISSの約 {KM[TOP] / ISS_KM:.0f} 倍", 52,
                 anchor="ls", alpha=a, stroke=4)
        a = self.note(t, "next3") * (1 - ramp(t, self.focus[-1][0], 0.3))
        if a > 0:
            km3 = min(KM[c] for c in ORDER[1:4])
            y = self.BASE - max(KM[c] for c in ORDER[1:4]) * self.pxkm - 24
            d.line((self.x(1), y, self.x(3) + self.BW, y), fill=CORAL + (int(255 * a),), width=4)
            text(d, (self.x(4), y + 10), f"どれも {math.floor(km3 / 10) * 10:,.0f} km超え", 52, fill=CORAL,
                 anchor="ls", alpha=a, stroke=4)
        for kind, c in (("low", LOW), ("low2", ORDER[-2])):
            a = self.note(t, kind)
            if a > 0 and self.lit(t, c) > 0.3:
                k = ORDER.index(c)
                text(d, (self.x(k) + self.BW, self.BASE - KM[c] * self.pxkm - 20), f"{KM[c]:,.0f} km", 52,
                     fill=CORAL, anchor="rs", alpha=a, stroke=6)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- photo scenes
class Photo:
    def __init__(self, ref, t0, t1, lines, zoom=(1.0, 1.08), focus=(0.5, 0.5)):
        self.img = shrink(C.photo(ref))
        self.t0, self.t1, self.lines, self.zoom, self.focus = t0, t1, lines, zoom, focus

    def __call__(self, t):
        im = C.photo_frame(self.img, t, self.t0, self.t1, zoom=self.zoom, focus=self.focus).convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        shown = [l for l in self.lines if t >= l[0] - 0.01]
        if shown:
            wmax = max(font(s).getlength(x) for _, x, s, _ in self.lines)
            hgt = 50 + sum(s + 26 for _, _, s, _ in self.lines)
            C.card(d, (60, 60, 140 + wmax, 60 + hgt), alpha=ramp(t, shown[0][0], 0.4))
            y = 86
            for ta, x, s, col in shown:
                y += s + 16
                k = 0.85 + 0.15 * ease((t - ta) / 0.3) if s >= 80 else 1.0
                text(d, (100, y), x, int(s * k), fill=col, anchor="ls", alpha=ramp(t, ta, 0.35))
                y += 10
        return im, (CREDIT_GSI,)


# ---------------------------------------------------------------- scene: counts, two bars
class CountCard:
    X0, L = 560, 900

    def __init__(self, t0):
        self.t0 = t0
        i = line("いちばん低いのは")
        ks = [tt for k, tt in CH.phrases[i] if k.startswith("チヨダクノ")]    # the second one: the count
        self.t_low = CH.lines[i]["start"] + ks[-1]
        self.t_top = at("いちばん低いのは", "セタガヤクノ")
        self.t_ratio = at("いちばん低いのは", "ジュウナナ")

    def row(self, d, t, y, c, a, t_in):
        u = ease((t - t_in) / 0.6)
        text(d, (self.X0 - 30, y + 60), NAMES[c], 56, anchor="rs", alpha=a)
        L = self.L * N[c] / N[MOST] * u
        d.rectangle((self.X0, y, self.X0 + max(2, L), y + 80), fill=CORAL + (int(255 * a),))
        text(d, (self.X0 + L + 24, y + 62), f"{N[c]:,} 棟", 56, anchor="ls", alpha=a * min(1, u * 2))

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (100, 120), "区の建物の数", 52, alpha=ramp(t, self.t0, 0.4))
        self.row(d, t, 300, LOW, ramp(t, self.t0, 0.3), self.t0)
        b = ramp(t, self.t_top - 0.2, 0.3)
        if b > 0:
            self.row(d, t, 480, MOST, b, self.t_top - 0.2)
        c = ramp(t, self.t_ratio, 0.3)
        if c > 0:
            k = 0.8 + 0.2 * ease((t - self.t_ratio) / 0.3)
            r = N[MOST] / N[LOW]
            text(d, (960, 800), f"{NAMES[LOW]}は{NAMES[MOST]}の {r:.0f} 分の 1", int(80 * k), fill=WHITE,
                 anchor="ms", alpha=c)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- scene: the tower = buildings x mean height
class ProductCard:
    def __init__(self, t0):
        self.t0 = t0
        self.t_rows = at("超高層ビルの集まる区の塔", "トオノ")
        self.t_h = at("超高層ビルの集まる区の塔", "ビルノ")
        self.t_n = at("超高層ビルの集まる区の塔", "タテモノノ")

    def __call__(self, t):
        im = backdrop()
        d = ImageDraw.Draw(im, "RGBA")
        a = ramp(t, self.t0, 0.4)
        text(d, (960, 150), "区の塔の高さ = 平均の高さ × 建物の数", 60, anchor="ms", alpha=a)
        hx, nx, kx = 620, 1130, 1650
        b = ramp(t, self.t0 + 0.3, 0.4)
        text(d, (hx, 340), "平均の高さ", 44, fill=PALE, anchor="ms", alpha=b)
        text(d, (nx, 340), "建物の数", 44, fill=PALE, anchor="ms", alpha=b)
        text(d, (kx, 340), "塔の高さ", 44, fill=PALE, anchor="ms", alpha=b)
        hh = ramp(t, self.t_h, 0.3) * (1 - ramp(t, self.t_n, 0.3))
        nn = ramp(t, self.t_n, 0.3)
        for j, c in enumerate((LOW, TOP)):
            y = 480 + 200 * j
            text(d, (120, y), NAMES[c], 64, anchor="ls", alpha=b)
            colh = tuple(int(WHITE[i] + (CORAL[i] - WHITE[i]) * hh) for i in range(3))
            coln = tuple(int(WHITE[i] + (CORAL[i] - WHITE[i]) * nn) for i in range(3))
            dim_h = 1 - 0.5 * nn
            text(d, (hx, y), f"{MEAN[c]:.1f} m", 72, fill=colh, anchor="ms", alpha=b * dim_h)
            text(d, (830, y), "×", 64, fill=PALE, anchor="ms", alpha=b)
            text(d, (nx, y), f"{N[c]:,} 棟", 72, fill=coln, anchor="ms", alpha=b)
            text(d, (1400, y), "=", 64, fill=PALE, anchor="ms", alpha=b)
            text(d, (kx, y), f"{KM[c]:,.0f} km", 72, anchor="ms", alpha=b)
            if c == LOW:
                rank = MEAN_RANK.index(c) + 1
                text(d, (hx, y + 56), f"23区で{'いちばん高い' if rank == 1 else f'{rank}番目'}", 40, fill=PALE,
                     anchor="ms", alpha=b)
        return im, (C.CREDIT_BUILDINGS,)


# ---------------------------------------------------------------- the chapter
class Chapter7:
    FADE = 0.3

    def __init__(self):
        cut = lambda words: at(words) - 0.2
        t_bars = cut("いちばん高いのは")
        t_set = cut("世田谷区には")
        t_bars2 = cut("2位から4位")
        t_count = CountCard(0).t_low - 0.2
        t_palace = cut("皇居")
        t_bars3 = cut("下から2番目")
        t_end = cut("超高層ビルの集まる区の塔")
        self.starts = [0.0, t_bars, t_set, t_bars2, t_count, t_palace, t_bars3, t_end]
        t_ans = at("いちばん高いのは", "セタガヤクノ")
        names = lambda *ns: [CODE[n] for n in ns]
        bars1 = Bars(t_bars, [(t_ans, [TOP])], reveal=t_ans,
                     notes=[("top", at("いちばん高いのは", "セン")), ("x4", at("いちばん高いのは", "ヨンバイノ"))])
        bars2 = Bars(t_bars2, [(t_bars2, []), (at("2位から4位", "アダチク"), names("足立区")),
                               (at("2位から4位", "オオタク"), names("足立区", "大田区")),
                               (at("2位から4位", "ネリマク"), names("足立区", "大田区", "練馬区")),
                               (at("いちばん低いのは", "チヨダクノ"), [LOW])],
                     notes=[("next3", at("2位から4位", "セン")), ("low", at("いちばん低いのは", "ニヒャク"))])
        bars3 = Bars(t_bars3, [(at("下から2番目", "チュウオオクノ"), [ORDER[-2]])],
                     notes=[("low2", at("下から2番目", "サンビャク"))])
        set_lines = [(t_set + 0.3, f"{NAMES[MOST]}の建物", 52, WHITE),
                     (at("世田谷区には", "ニジュウ"), "23区でいちばん多い", 44, PALE),
                     (at("世田谷区には", "ジュウキュウマンゴセン"), f"{N[MOST]:,} 棟", 96, CORAL)]
        pal_lines = [(t_palace + 0.3, f"{NAMES[LOW]}", 52, WHITE),
                     (at("皇居", "コオキョヤ"), "皇居と丸の内 (空から)", 44, PALE)]
        self.scenes = [MapScene(), bars1,
                       Photo(REF_SETAGAYA, t_set, t_bars2, set_lines, zoom=(1.0, 1.1)),
                       bars2, CountCard(t_count),
                       Photo(REF_PALACE, t_palace, t_bars3, pal_lines, zoom=(1.0, 1.08), focus=(0.45, 0.6)),
                       bars3, ProductCard(t_end)]

    def frame(self, t):
        k = max(i for i, s in enumerate(self.starts) if t >= s)
        im, credit = self.scenes[k](t)
        if k > 0 and t - self.starts[k] < self.FADE:
            prev, _ = self.scenes[k - 1](t)
            im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - self.starts[k]) / self.FADE))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, CH)
        C.credit_bar(d, C.credits(*credit))
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    print("order", [(NAMES[c], KM[c]) for c in ORDER[:4]], "...", [(NAMES[c], KM[c], N[c]) for c in ORDER[-2:]],
          "most", NAMES[MOST], N[MOST], "ratio", round(N[MOST] / N[LOW], 2),
          "mean top", [(NAMES[c], round(MEAN[c], 1)) for c in MEAN_RANK[:3]])
    c = Chapter7()
    print("scenes", [round(s, 2) for s in c.starts], "total", round(CH.total, 2))
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch07.mp4"))


if __name__ == "__main__":
    main()
