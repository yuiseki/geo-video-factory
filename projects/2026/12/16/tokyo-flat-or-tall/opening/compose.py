"""冒頭を語り (out/voice/timing.json) に合わせて合成する。

    python3 narration.py                 # 先に: 語り、四国めたん (ノーマル)
    python3 make_shot.py                 # 3D の区切りの指定。続けてレンダラーで out/sink/ と out/kanto/ を描く (make_shot.py の頭)
    python3 compose.py [--stills 2]      # --stills: 動画の代わりに N 秒おきの一覧

区切り (それぞれ語りの行で始まる):
  anomaly, flat, floor  西新宿の超高層ビル街 (PLATEAU++)。「全部」から、どの建物も同じ速さで 1 階ずつ沈み、1 階で止まる
  spill                 関東平野を真上から。23 区が白くなり、「あふれ出します」で皇居から外へ輪が広がり続ける
  where, towns          輪は広がり続け、止まらない (答えの縁を見せない)。さいたま、八王子、横浜、千葉に「？」の札
  source                出典の札: PLATEAU (国土交通省) と東京都の土地利用現況調査
取っておくもの (本編の答え): 平屋の東京の半径、縁を通る町、超高層を抜いても縮まないこと、日本人全員の階数。

書き出しは candidates/opening.mp4 (1920x1080、30 fps、H.264 + MP3)。
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "packaging"))
import thumbs  # noqa: E402  (23 区の形、真上の画の投影)

W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
WHITE, PALE, YELLOW, CYAN = (255, 255, 255), (205, 214, 232), (255, 238, 84), (120, 220, 255)
VIEW = {"center": [139.74, 35.70], "zoom": 9.45}            # out/kanto (packaging の A と同じ)
PALACE = (139.7528, 35.6852)
# 語りで名を呼ぶ街 (市役所の位置)。どれも答えの縁と関係なく、候補として並べるだけ
TOWNS = [("さいたま", 139.6455, 35.8617, "サイタマ"), ("八王子", 139.3160, 35.6664, "ハチオオジ"),
         ("横浜", 139.6380, 35.4437, "ヨコハマ"), ("千葉", 140.1233, 35.6074, "チバ")]
CREDIT = ("建物: 国土交通省 PLATEAU 建築物モデル (2025年度、東京23区) を PLATEAU++ で表示、空中写真と標高: 国土地理院 (地理院タイル)、"
          "東京都 土地利用現況調査 (令和3年、区部)、VOICEVOX:四国めたん")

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


class Opening:
    def __init__(self, tl):
        self.tl = tl
        self.sink = sorted((HERE / "out" / "sink" / "frames").glob("*.jpg"))
        self.kanto = Image.open(sorted((HERE / "out" / "kanto" / "frames").glob("*.jpg"))[0]).convert("RGB")
        self.kanto = self.kanto.resize((W, H), Image.LANCZOS)
        m = thumbs.wards_mask(VIEW)
        self.wards = Image.new("RGBA", (W, H), (255, 255, 255, 0))
        self.wards.putalpha(m.point(lambda p: 130 if p else 0))
        edge = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(7))
        self.edge = Image.new("RGBA", (W, H), (255, 255, 255, 0))
        self.edge.putalpha(edge)
        self.cx, self.cy = (float(v) for v in thumbs.to_px(VIEW, *PALACE))
        self.px_km = 512 * 2 ** VIEW["zoom"] / (40075.0 * math.cos(math.radians(PALACE[1])))
        self.t_map = self.at("spill") - 0.4

    def line(self, key):
        return next(x for x in self.tl["lines"] if x["key"] == key)

    def at(self, key, kana=None):
        l = self.line(key)
        if kana is None:
            return l["start"]
        return l["start"] + next(t for k, t in l["phrases"] if kana in k)

    # ---------------------------------------------------------------- 3D (西新宿)
    def sink_frame(self, t):
        i = min(len(self.sink) - 1, max(0, int(round(t * FPS))))
        return Image.open(self.sink[i]).convert("RGB").resize((W, H))

    # ---------------------------------------------------------------- 関東平野
    def map_frame(self, t):
        # 23 区から外へ引いていく (デジタルの寄り 1.18 → 1.0)
        u = ease((t - self.t_map) / (self.at("towns") - self.t_map))
        z = 1.18 - 0.18 * u
        im = self.kanto.convert("RGBA")
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        wa = ramp(t, self.at("spill", "ヒラヤノ"), 0.8)
        if wa > 0:
            w = self.wards.copy()
            w.putalpha(w.split()[3].point(lambda p: int(p * wa)))
            lay.alpha_composite(w)
            e = self.edge.copy()
            e.putalpha(e.split()[3].point(lambda p: int(p * wa)))
            lay.alpha_composite(e)
        # あふれ出す輪: 皇居から外へ、同じ速さで広がり続ける。どの輪も止まらない
        ts = self.at("spill", "アフレ")
        if t > ts:
            d = ImageDraw.Draw(lay)
            speed, gap, r0 = 6.0, 9.0, 13.0                     # km/s、輪の間隔 km、最初の輪 (23 区の縁のあたり)
            s = (t - ts) * speed
            for j in range(12):
                km = r0 + s - j * gap
                if km < r0 or km > 95:
                    continue
                r = km * self.px_km
                a = int(245 * min(1, (km - r0) / 3) * max(0, 1 - (km - r0) / 70))
                for w_, c in ((12, (0, 0, 0, a // 3)), (7, CYAN + (a,))):
                    d.ellipse((self.cx - r, self.cy - r, self.cx + r, self.cy + r), outline=c, width=w_)
        # 街の「？」の札
        d = ImageDraw.Draw(lay)
        for name, lon, lat, kana in TOWNS:
            a = ramp(t, self.at("towns", kana), 0.3)
            if a <= 0:
                continue
            x, y = (float(v) for v in thumbs.to_px(VIEW, lon, lat))
            r = 11
            d.ellipse((x - r - 4, y - r - 4, x + r + 4, y + r + 4), fill=(0, 0, 0, int(200 * a)))
            d.ellipse((x - r, y - r, x + r, y + r), fill=YELLOW + (int(255 * a),))
            lift = 14 * (1 - a)
            text(d, (x, y - 26 - lift), f"{name}？", 46, fill=YELLOW, anchor="ms", alpha=a, stroke=6)
        im.alpha_composite(lay)
        if z > 1.0001:
            cw, ch = W / z, H / z
            x0, y0 = self.cx - cw / 2, self.cy - ch / 2
            x0 = min(max(x0, 0), W - cw)
            y0 = min(max(y0, 0), H - ch)
            im = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)
        return im

    # ---------------------------------------------------------------- 文字
    def hud(self, t, im):
        d = ImageDraw.Draw(im)
        # 出典の札 (語りがその名を呼ぶとき)
        pa = ramp(t, self.at("source", "プラトオ"), 0.4)
        if pa > 0:
            veil = Image.new("RGBA", (W, H), (22, 22, 29, int(120 * pa)))
            im.alpha_composite(veil)
            d = ImageDraw.Draw(im)
            x, y = W / 2 - 420, 300 - 16 * (1 - pa)
            d.rounded_rectangle((x, y, x + 840, y + 150), 14, fill=(22, 22, 29, int(235 * pa)),
                                outline=(120, 140, 180, int(255 * pa)), width=2)
            text(d, (x + 420, y + 64), "PLATEAU", 54, anchor="ms", alpha=pa)
            text(d, (x + 420, y + 118), "国土交通省の3D都市モデル (2025年度、東京23区)", 30, fill=PALE, anchor="ms",
                 alpha=pa, bold=True)
        qa = ramp(t, self.at("source", "トオキョオトノ"), 0.4)
        if qa > 0:
            x, y = W / 2 - 420, 480 - 16 * (1 - qa)
            d.rounded_rectangle((x, y, x + 840, y + 150), 14, fill=(22, 22, 29, int(235 * qa)),
                                outline=(120, 140, 180, int(255 * qa)), width=2)
            text(d, (x + 420, y + 64), "土地利用現況調査", 54, anchor="ms", alpha=qa)
            text(d, (x + 420, y + 118), "東京都 (令和3年、東京都区部)", 30, fill=PALE, anchor="ms", alpha=qa, bold=True)
        # 字幕
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                s = l["text"]
                size = 44 if len(s) < 36 else 40 if len(s) < 42 else 36
                text(d, (W / 2, 1010), s, size, anchor="ms", stroke=5)
        # 出典の帯 (常に最下部)
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        text(d, (W / 2, H - 9), CREDIT, size, fill=(160, 172, 196), anchor="ms", bold=True)

    def frame(self, i):
        t = i / FPS
        if t < self.t_map:
            im = self.sink_frame(t).convert("RGBA")
        elif t < self.t_map + 0.8:
            im = Image.blend(self.sink_frame(t).convert("RGBA"), self.map_frame(t), ease((t - self.t_map) / 0.8))
        else:
            im = self.map_frame(t)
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
    op = Opening(tl)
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
