"""Put the opening together: the maps of inhabited cells (drawn here), the three aerial cuts (the renderer, see
make_shots.py), the labels, subtitles, the credit bar and the narration.

    python3 narration.py && python3 make_shots.py   # then render the three cuts (make_shots.py prints the commands)
    python3 compose.py [--stills 2]                 # --stills: a contact sheet every N seconds instead of the video

Cuts (each starts on its line):
  anomaly  the series' anomaly first: the national first circle from the air, close (make_shots.py hidaka), drawn
           round; the tag of 地理異変探索室 top right; diameter: "直径 44 km の円の中、住人 0人" (43.6 km)
  half     Japan, all land red at first; the uninhabited 1 km cells turn white and the share runs to 52.4 %
  paint    the legend lights on its words (red = a 1 km square with residents), the source; a slow push to Kanto
  grow     into the hills west of Tokyo: a circle grows from one point until it touches the first red square
           (Tokyo's largest circle, 5.16 km; the place is not named)
  guess    the aerial cuts: Aokigahara (r 2.75 km) on 樹海, the Southern Alps (r 12.91 km) on 南アルプス
  neither  the two side by side, greyed, with their radii: neither is the largest
  inside   Gifu's largest circle with Tokuyama lake (the village of Tokuyama, moved out and merged in 1987)
           and, last, the question of the video
Kept back (the video's answers): where the largest circle is and how large.

Data: REPO/tmp/.cache/largest-empty-circle/land_muni.npy (trial/01_land_raster.py), the 2020 census 1 km mesh T001100
(a cell with a row is inhabited), trial/out/rank.json, trial/out/share (52.4 %: rank.json share_uninhabited).
Writes candidates/opening.mp4 (1920x1080, 30 fps, H.264 + MP3 so VS Code can play it).
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
IDEA = HERE.parent
REPO = HERE.parents[5]
CACHE = REPO / "tmp/.cache/largest-empty-circle"
MESH = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet"
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
WHITE, YELLOW, PALE = (255, 255, 255), (255, 238, 84), (205, 214, 232)
SEA, EMPTY, LIVED = np.array([18, 71, 74]), np.array([248, 243, 228]), np.array([176, 52, 38])
RED = (255, 43, 43)
RENDER_CREDIT = 34                                     # the renderer's credit bar (creditBar: true)
RANK = json.loads((IDEA / "trial/out/rank.json").read_text())
DIAMETER = 2 * RANK["japan_land_1km"][0]["r_land_1km"]   # 43.6 km, said as 44
SHARE = RANK["share_uninhabited"]["1km"] * 100          # 52.4
TOKYO = RANK["prefectures_land"]["13"][0]               # the circle grown in the "grow" cut (not named on screen)
ALPS_R = RANK["prefectures_land"]["22"][0]["r_land_1km"]
JUKAI_R = 2.75
# the raster: the 250 m grid of trial/01_land_raster.py, cut to Japan's main islands
LAT0, LAT1, LON0, LON1 = 30.0, 45.6, 128.4, 146.2
JAPAN = (137.3, 37.8, (H - 40) / (LAT1 - LAT0 - 0.6))  # centre lon, lat, px per degree of latitude
KANTO = (139.3, 35.9, 520.0)
CREDIT = ("人口: 総務省「令和2年国勢調査」1 km メッシュ (e-Stat)、陸地: 国勢調査の小地域境界、"
          "空中写真と標高: 国土地理院、VOICEVOX:四国めたん")

_fonts: dict = {}


def font(size, bold=False):
    k = (size, bold)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(FONT_B if bold else FONT, size, index=0)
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
           stroke_width=stroke, stroke_fill=(0, 0, 0, int(220 * alpha)) if stroke else None)


def card(im, x, y, title, sub, alpha, title_col=WHITE, size=52):
    if alpha <= 0.01:
        return
    d = ImageDraw.Draw(im)
    w = max(font(size).getlength(title), font(30, True).getlength(sub) if sub else 0) + 64
    h = size + (58 if sub else 0) + 44
    d.rounded_rectangle((x, y, x + w, y + h), 16, fill=(22, 22, 29, int(215 * alpha)),
                        outline=(150, 166, 200, int(255 * alpha)), width=2)
    text(d, (x + 32, y + 22), title, size, fill=title_col, alpha=alpha)
    if sub:
        text(d, (x + 32, y + 30 + size + 12), sub, 30, fill=PALE, alpha=alpha, bold=True)


def tag(im, alpha=1.0):
    """The series' tag, top right (the same as the thumbnails' corner tag)."""
    d = ImageDraw.Draw(im)
    s, size = "地理異変探索室", 34
    w = font(size).getlength(s)
    x1, y0 = W - 56, 52
    d.rounded_rectangle((x1 - w - 44, y0, x1, y0 + size + 30), 10, fill=(22, 22, 29, int(225 * alpha)),
                        outline=YELLOW + (int(255 * alpha),), width=3)
    text(d, (x1 - w - 22, y0 + 12), s, size, fill=YELLOW, alpha=alpha)


# ---------------------------------------------------------------- the cell map
def cells() -> np.ndarray:
    """0 sea, 1 land with nobody, 2 land in an inhabited 1 km cell, on the 250 m grid of the Japan box."""
    p = HERE / "out" / "cells.npy"
    if p.exists():
        return np.load(p)
    import duckdb
    land = np.load(CACHE / "land_muni.npy", mmap_mode="r")
    i0, i1 = int((46 - LAT1) * 480), int((46 - LAT0) * 480)
    j0, j1 = int((LON0 - 122) * 320), int((LON1 - 122) * 320)
    L = np.asarray(land[i0:i1, j0:j1]) > 0
    c = np.array([int(r[0]) for r in duckdb.connect().execute(f"select KEY_CODE from '{MESH}'").fetchall()])
    sw_lat = c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120
    sw_lon = c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80
    Hm = np.zeros_like(L)
    for di in range(4):
        for dj in range(4):
            ii = np.floor((LAT1 - (sw_lat + (di + 0.5) / 480)) * 480).astype(int)
            jj = np.floor((sw_lon + (dj + 0.5) / 320 - LON0) * 320).astype(int)
            ok = (ii >= 0) & (ii < L.shape[0]) & (jj >= 0) & (jj < L.shape[1])
            Hm[ii[ok], jj[ok]] = True
    out = np.zeros(L.shape, np.uint8)
    out[L] = 1
    out[L & Hm] = 2
    np.save(p, out)
    return out


class CellMap:
    def __init__(self):
        c = cells()
        self.c = c
        self.rand = np.random.default_rng(7).random((c.shape[0] // 4 + 1, c.shape[1] // 4 + 1)).astype(np.float32)

    def view(self, lon, lat, ppd, white=1.0):
        """The map centred on (lon, lat), ppd px per degree of latitude. white: how far the uninhabited cells have
        turned from red to white (each 1 km cell at its own moment, so the white spreads in grains)."""
        k = math.cos(math.radians(lat))
        dlat, dlon = H / 2 / ppd, W / 2 / (ppd * k)
        i0, i1 = (LAT1 - (lat + dlat)) * 480, (LAT1 - (lat - dlat)) * 480
        j0, j1 = (lon - dlon - LON0) * 320, (lon + dlon - LON0) * 320
        ii0, ii1 = max(0, int(math.floor(i0))), min(self.c.shape[0], int(math.ceil(i1)))
        jj0, jj1 = max(0, int(math.floor(j0))), min(self.c.shape[1], int(math.ceil(j1)))
        sub = self.c[ii0:ii1, jj0:jj1]
        if white < 1.0:
            r = np.repeat(np.repeat(self.rand[ii0 // 4:(ii1 + 3) // 4, jj0 // 4:(jj1 + 3) // 4], 4, 0), 4, 1)
            r = r[ii0 % 4:ii0 % 4 + sub.shape[0], jj0 % 4:jj0 % 4 + sub.shape[1]]
            sub = np.where((sub == 1) & (r > white), 2, sub)
        rgb = np.stack([SEA, EMPTY, LIVED]).astype(np.uint8)[sub]
        im = Image.fromarray(rgb)
        # place the sub-raster in the frame
        sx, sy = W / (j1 - j0), H / (i1 - i0)
        w, h = max(1, round(sub.shape[1] * sx)), max(1, round(sub.shape[0] * sy))
        im = im.resize((w, h), Image.BOX if sx < 1 else Image.NEAREST)
        can = Image.new("RGB", (W, H), tuple(SEA))
        can.paste(im, (round((jj0 - j0) * sx), round((ii0 - i0) * sy)))
        return can.convert("RGBA")

    @staticmethod
    def px(view, lon, lat):
        clon, clat, ppd = view
        k = math.cos(math.radians(clat))
        return W / 2 + (lon - clon) * ppd * k, H / 2 - (lat - clat) * ppd


def lerp_view(a, b, u):
    u = ease(u)
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * u))


def nearest_cell(lon, lat):
    """The inhabited 1 km cell the circle touches first (its south-west corner) and the distance to it (km)."""
    import duckdb
    rows = duckdb.connect().execute(f"select KEY_CODE from '{MESH}'").fetchall()
    c = np.array([int(r[0]) for r in rows])
    sw_lat = c // 1000000 / 1.5 + c // 1000 % 10 / 12 + c // 10 % 10 / 120
    sw_lon = c // 10000 % 100 + 100 + c // 100 % 10 / 8 + c % 10 / 80
    k = math.cos(math.radians(lat))
    dx = np.maximum(0, np.maximum(sw_lon - lon, lon - (sw_lon + 1 / 80))) * 111.32 * k
    dy = np.maximum(0, np.maximum(sw_lat - lat, lat - (sw_lat + 1 / 120))) * 110.95
    d = np.hypot(dx, dy)
    i = int(np.argmin(d))
    return float(sw_lon[i]), float(sw_lat[i]), float(d[i])


# ---------------------------------------------------------------- the opening
class Opening:
    def __init__(self, tl, cuts):
        self.tl, self.cuts = tl, cuts
        self.L = {l["key"]: l for l in tl["lines"]}
        self.map = CellMap()
        self.frames = {n: sorted((HERE / "out" / n / "frames").glob("*.jpg")) +
                       sorted((HERE / "out" / n / "frames").glob("*.png")) for n in cuts}
        self.touch = nearest_cell(TOKYO["lon"], TOKYO["lat"])
        print("touch", self.touch, "rank r", TOKYO["r_land_1km"])
        self.grow_view = (TOKYO["lon"] + 0.03, TOKYO["lat"] - 0.012, 2200.0)

    def at(self, key, kana=None):
        l = self.L[key]
        return l["start"] if kana is None else l["start"] + next(t for k, t in l["phrases"] if k.startswith(kana))

    def end(self, key):
        return self.L[key]["start"] + self.L[key]["dur"]

    def cut(self, name, t):
        c = self.cuts[name]
        fs = self.frames[name]
        i = min(len(fs) - 1, max(0, int((t - c["start"]) * FPS)))
        im = Image.open(fs[i]).convert("RGB")
        h = H - RENDER_CREDIT                                  # cut off the renderer's own credit bar
        w = h * W / H
        return im.crop(((W - w) / 2, 0, (W + w) / 2, h)).resize((W, H), Image.LANCZOS).convert("RGBA")

    # -------- the map half (half, paint, grow)
    def map_frame(self, t):
        t_paint, t_grow = self.at("paint"), self.at("grow")
        if t < t_paint:
            v = JAPAN
        elif t < t_grow:
            v = lerp_view(JAPAN, KANTO, (t - t_paint - 1.0) / (t_grow - t_paint - 0.6))
        else:
            v = lerp_view(KANTO, self.grow_view, (t - t_grow + 0.3) / 2.2)
        w0, w1 = self.at("half", "ハンブ") - 0.3, self.at("half", "ダ") + 0.8
        white = ease((t - w0) / (w1 - w0))
        im = self.map.view(v[0], v[1], v[2], white)
        d = ImageDraw.Draw(im)
        # the share of the land with nobody, counting with the white
        a = ramp(t, w0 - 0.2) * (1 - ramp(t, t_grow - 0.6, 0.5))
        if a > 0:
            text(d, (72, 62), "人が住んでいない陸地", 40, fill=YELLOW, alpha=a, stroke=5)
            s = f"{SHARE * white:.1f}"
            text(d, (66, 108), s, 132, alpha=a, stroke=7)
            text(d, (78 + font(132).getlength(s), 178), "%", 64, alpha=a, stroke=5)
        # the legend: from the start, each square lit on its word
        a = 1 - ramp(t, t_grow - 0.6, 0.5)
        if a > 0:
            lit_red = ramp(t, self.at("paint", "ア"), 0.25) * (1 - ramp(t, self.at("paint", "ア") + 1.2, 0.4))
            x, y = 72, 300
            for k, (col, label) in enumerate([(LIVED, "人が住む 1 km 四方のマス"), (EMPTY, "誰も住んでいない陸地")]):
                yy = y + k * 62
                grow = 1 + (0.25 * lit_red if k == 0 else 0)
                sz = 38 * grow
                d.rectangle((x, yy + 19 - sz / 2, x + sz, yy + 19 + sz / 2), fill=tuple(col) + (int(255 * a),),
                            outline=(0, 0, 0, int(255 * a)), width=3)
                text(d, (x + 60, yy), label, 36, alpha=a, stroke=4)
        # the source, on its words
        sa = ramp(t, self.at("paint") + 0.6, 0.35) * (1 - ramp(t, t_grow - 0.6, 0.5))
        card(im, 72, 470, "令和2年 国勢調査", "1 km 四方のマスごとの人口 (総務省)", sa, size=44)
        # grow: one circle from one point until it touches the first inhabited square
        if t >= t_grow:
            g0 = self.at("grow", "デキルダケ")
            g1 = g0 + 2.0
            r = TOKYO["r_land_1km"] * ease((t - g0) / (g1 - g0)) if t > g0 else 0.0
            cx, cy = CellMap.px(v, TOKYO["lon"], TOKYO["lat"])
            ca = ramp(t, g0 - 0.4, 0.3)
            if ca > 0:
                d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=RED + (int(255 * ca),), outline=(0, 0, 0, 255), width=3)
            if r > 0.05:
                rpx = r / 110.95 * v[2]
                for wdt, col in ((20, (0, 0, 0, 200)), (12, RED + (255,))):
                    d.ellipse((cx - rpx, cy - rpx, cx + rpx, cy + rpx), outline=col, width=wdt)
                text(d, (cx, cy - rpx - 30), f"直径 {2 * r:.1f} km", 48, anchor="ms", stroke=6)
            if t > g1:                                        # the square it touched, lit once
                lon, lat, _ = self.touch
                x0, y1 = CellMap.px(v, lon, lat)
                x1, y0 = CellMap.px(v, lon + 1 / 80, lat + 1 / 120)
                k = ramp(t, g1, 0.25)
                pad = 10 * (1 - ease((t - g1) / 0.5))
                d.rectangle((x0 - pad, y0 - pad, x1 + pad, y1 + pad), outline=YELLOW + (int(255 * k),), width=8)
                text(d, (x1 + 24, (y0 + y1) / 2 + 14), "ここに人が住む", 40, fill=YELLOW, alpha=k, stroke=5)
        return im

    # -------- neither: the two guesses side by side, greyed
    def neither_frame(self, t):
        t0 = self.at("neither")
        k = ramp(t, t0 - 0.1, 0.6)
        im = Image.new("RGBA", (W, H), (22, 22, 29, 255))
        for i, (name, label, r) in enumerate([("jukai", "富士の樹海", JUKAI_R), ("alps", "南アルプス", ALPS_R)]):
            f = self.cut(name, self.cuts[name]["start"] + self.cuts[name]["dur"] - 0.6).convert("RGB")
            f = f.crop((W * 0.18, 0, W * 0.82, H)).resize((int(W * 0.64 / 1.3), int(H / 1.3)), Image.LANCZOS)
            g = ImageOps.grayscale(f).convert("RGB")
            f = Image.blend(f, Image.blend(g, Image.new("RGB", g.size, (0, 0, 0)), 0.35), k)
            x = 40 + i * (W // 2 - 20)
            im.paste(f, (x, 170))
            d = ImageDraw.Draw(im)
            text(d, (x + f.width / 2, 150), label, 56, anchor="ms", stroke=6)
            ra = ramp(t, t0 + 0.4 + 0.35 * i, 0.3)
            text(d, (x + f.width / 2, 170 + f.height / 2 + 30), f"直径 {2 * r:.1f} km", 84, anchor="ms",
                 alpha=ra, stroke=7)
        d = ImageDraw.Draw(im)
        na = ramp(t, self.at("neither", "ド"), 0.3)
        text(d, (W / 2, 1000 - 70), "どちらも、直径 44 km に届かない", 52, fill=YELLOW, anchor="ms", alpha=na, stroke=6)
        return im

    # -------- everything over the cuts
    def hud(self, t, im):
        d = ImageDraw.Draw(im)
        # the anomaly: the series' tag, then the circle's diameter and nobody in it
        ga = ramp(t, self.at("anomaly"), 0.4) * (1 - ramp(t, self.at("half") - 0.3, 0.3))
        if ga > 0:
            tag(im, ga)
        da = ramp(t, self.at("diameter", "チョッケ") + 0.1, 0.35) * (1 - ramp(t, self.at("half") - 0.3, 0.3))
        if da > 0:
            text(d, (72, 60), "直径 44 km の円の中、", 72, alpha=da, stroke=7)
            text(d, (72, 150), "住人", 72, alpha=da, stroke=7)
            text(d, (72 + font(72).getlength("住人 "), 150), "0人", 72, fill=YELLOW, alpha=da, stroke=7)
        ja = ramp(t, self.at("guess", "フ") - 0.2, 0.3) * (1 - ramp(t, self.cuts["alps"]["start"] - 0.2, 0.25))
        card(im, 72, 60, "富士の樹海", "青木ヶ原 (山梨県)", ja, title_col=YELLOW)
        aa = ramp(t, self.at("guess", "ミナミ") - 0.2, 0.3) * (1 - ramp(t, self.at("neither") - 0.2, 0.25))
        card(im, 72, 60, "南アルプス", "静岡県・山梨県・長野県", aa, title_col=YELLOW)
        t_in = self.at("inside")
        za = ramp(t, t_in + 0.1, 0.35)
        if za > 0:
            text(d, (72, 60), "この円の中、", 72, alpha=za, stroke=7)
            text(d, (72, 150), "住人", 72, alpha=za, stroke=7)
            text(d, (72 + font(72).getlength("住人 "), 150), "0人", 72, fill=YELLOW, alpha=za, stroke=7)
        la = ramp(t, self.at("inside", "ミズウ") - 0.1, 0.35) * (1 - ramp(t, self.end("inside") + 0.2, 0.3))
        card(im, 72, 640, "徳山湖 (岐阜県揖斐川町)", "旧徳山村の466世帯が移転、1987年に藤橋村へ編入", la, size=46)
        qa = ramp(t, self.end("inside") + 0.25, 0.4)
        if qa > 0:
            dark = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * qa)))
            im.alpha_composite(dark)
            d = ImageDraw.Draw(im)
            text(d, (W / 2, 470), "直径 44 km の", 96, anchor="ms", alpha=qa, stroke=8)
            text(d, (W / 2, 600), "空白は、どこ？", 110, fill=YELLOW, anchor="ms", alpha=qa, stroke=8)
        # subtitles
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                text(d, (W / 2, 1012), l["text"], 44 if len(l["text"]) < 36 else 40, anchor="ms", stroke=5)
        # the credit bar, always at the bottom
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        text(d, (W / 2, H - 9), CREDIT, size, fill=(160, 172, 196), anchor="ms", bold=True)

    def frame(self, i):
        t = i / FPS
        cj, ca, ct = self.cuts["jukai"], self.cuts["alps"], self.cuts["tokuyama"]
        t_half = self.at("half")
        if t < t_half:
            im = self.cut("hidaka", t)
        elif t < cj["start"]:
            im = self.map_frame(t)
            if t < t_half + 0.4:                              # into the map
                im = Image.blend(self.cut("hidaka", t), im, ease((t - t_half) / 0.4))
        elif t < ca["start"]:
            im = self.cut("jukai", t)
            if t < cj["start"] + 0.35:                         # out of the map
                im = Image.blend(self.map_frame(t), im, ease((t - cj["start"]) / 0.35))
        elif t < self.at("neither"):
            im = self.cut("alps", t)
            if t < ca["start"] + 0.3:
                im = Image.blend(self.cut("jukai", t), im, ease((t - ca["start"]) / 0.3))
        elif t < ct["start"]:
            im = self.neither_frame(t)
            if t < self.at("neither") + 0.3:
                im = Image.blend(self.cut("alps", t), im, ease((t - self.at("neither")) / 0.3))
        else:
            im = self.cut("tokuyama", t)
            if t < ct["start"] + 0.4:
                im = Image.blend(self.neither_frame(t), im, ease((t - ct["start"]) / 0.4))
        im = im.convert("RGBA")
        self.hud(t, im)
        return im.convert("RGB")


def audio(tl, out: Path):
    rate = 24000
    track = np.zeros(int(rate * (tl["total"] + 1)), np.float32)
    for l in tl["lines"]:
        with wave.open(str(HERE / l["wav"])) as w:
            rate = w.getframerate()
            a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
        i = int(l["start"] * rate)
        track[i:i + len(a)] += a[: len(track) - i]
    with wave.open(str(out), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(np.clip(track, -32768, 32767).astype(np.int16).tobytes())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    tl = json.loads((HERE / "out" / "voice" / "timing.json").read_text())
    cuts = json.loads((HERE / "out" / "cuts.json").read_text())
    op = Opening(tl, cuts)
    n = int(round(tl["total"] * FPS))
    if args.stills:
        ts = np.arange(0, tl["total"], args.stills)
        sheet = Image.new("RGB", (4 * 480, math.ceil(len(ts) / 4) * 270))
        for k, t in enumerate(ts):
            sheet.paste(op.frame(int(t * FPS)).resize((480, 270), Image.LANCZOS), ((k % 4) * 480, (k // 4) * 270))
        sheet.save(HERE / "out" / "compose-stills.jpg", quality=88)
        print(HERE / "out" / "compose-stills.jpg")
        return
    wav = HERE / "out" / "narration.wav"
    audio(tl, wav)
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(out / "opening.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(op.frame(i).tobytes())
    p.stdin.close()
    p.wait()
    print(out / "opening.mp4", n / FPS)


if __name__ == "__main__":
    main()
