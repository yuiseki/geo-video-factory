"""冒頭を組み立てる: anim.py の 4 カット、札、字幕、出典の帯、語りを合わせる。

    python3 narration.py && ./render_all.sh   # 語りとフレーム
    python compose.py [--stills 2]            # --stills: N 秒ごとの一覧画像 (動画の代わり)

カット: plate (異変、面、黄の頭、26 万棟を数える、黒い板が上がり 5,125 棟のうち 44 棟が残る、実寸) → slope (坂、タワーたち)
       → what (面の正体は？)。答えの空港と航空法は出さない。
色: 赤は見えない面、黄は面に頭が触れたビル (凡例は右上の同じ場所)。
書き出し: candidates/opening.mp4 (1920x1080、30 fps、H.264 と MP3。VS Code で再生できる形)。
出典の帯に VOICEVOX は書かない (規約は概要欄か動画内のどちらかでよい。概要欄に書く)。
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
WHITE, YELLOW, PALE = (255, 255, 255), (255, 238, 84), (205, 214, 232)
RED = (230, 36, 36)
CREDIT = "建物: 国土交通省 PLATEAU 建築物モデル (福岡市 2024 年度、LOD1・LOD2) を PLATEAU++ で表示、空中写真: 国土地理院 (地理院タイル)"
SPLIT = {"slope": "フクオカデ"}   # 字幕を分ける文と、後半が始まる句
ZS = {"plate": 1, "slope": 16, "what": 3}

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


def badge(im, s, cx, cy, alpha, size=64, scale=1.0, bg=RED):
    if alpha <= 0.01:
        return
    size = int(size * scale)
    d = ImageDraw.Draw(im)
    w = font(size).getlength(s)
    pad = size * 0.28
    d.rounded_rectangle((cx - w / 2 - pad, cy - size * 0.62 - pad / 2, cx + w / 2 + pad, cy + size * 0.62 + pad / 2),
                        radius=int(size * 0.25), fill=bg + (int(255 * alpha),), outline=(0, 0, 0, int(255 * alpha)),
                        width=5)
    text(d, (cx, cy + size * 0.05), s, size, anchor="mm", alpha=alpha)


def pop(t, t0):
    return 1 + 0.25 * math.exp(-max(0.0, t - t0) * 6) if t >= t0 else 1


class Opening:
    def __init__(self, tl, cuts):
        self.tl, self.cuts = tl, cuts
        self.L = {l["key"]: l for l in tl["lines"]}
        self.frames = {n: sorted((HERE / "out" / n / "frames").glob("*.png")) for n in cuts}
        self.state = json.loads((HERE / "out" / "plate" / "state.json").read_text())

    def at(self, key, kana=None):
        l = self.L[key]
        return l["start"] if kana is None else l["start"] + next(t for k, t in l["phrases"] if k.startswith(kana))

    def cut_of(self, t):
        for n, c in self.cuts.items():
            if c["start"] <= t < c["end"]:
                return n
        return list(self.cuts)[-1]

    def cut(self, name, t):
        c = self.cuts[name]
        fs = self.frames[name]
        i = min(len(fs) - 1, max(0, int(round((t - c["start"]) * FPS))))
        return Image.open(fs[i]).convert("RGB")

    def picture(self, t):
        n = self.cut_of(t)
        im = self.cut(n, t)
        t0 = self.cuts[n]["start"]
        names = list(self.cuts)
        k = names.index(n)
        if k > 0 and t < t0 + 0.4:                 # 前のカットから 0.4 秒で溶ける
            prev = names[k - 1]
            im = Image.blend(self.cut(prev, self.cuts[prev]["end"] - 1 / FPS), im, ease((t - t0) / 0.4))
        return im

    def hud(self, t, im):
        d = ImageDraw.Draw(im)
        n = self.cut_of(t)
        # anomaly: シリーズの最初のせりふ
        t_an = self.at("anomaly", "イヘン")
        an = ramp(t, t_an - 0.1, 0.3) * (1 - ramp(t, self.at("measure") - 0.3, 0.3))
        badge(im, "異変", 170, 760, an, size=80, scale=pop(t, t_an))
        fa = ramp(t, self.at("face", "ミエ") - 0.1, 0.35) * (1 - ramp(t, self.at("measure") - 0.3, 0.3))
        text(d, (72, 60), "ビルの頭が、", 80, alpha=fa, stroke=8)
        text(d, (72, 160), "見えない面にそろう", 96, fill=YELLOW, alpha=fa, stroke=8)
        # 凡例: 面が出てから最後まで、右上の同じ場所
        la = ramp(t, self.at("face", "ミエ") - 0.2, 0.5)
        if la > 0:
            x, y = W - 560, 44
            d.rounded_rectangle((x, y, W - 44, y + 140), 14, fill=(22, 22, 29, int(200 * la)))
            d.line((x + 24, y + 40, x + 104, y + 40), fill=RED + (int(255 * la),), width=10)
            text(d, (x + 124, y + 40), "見えない面", 36, anchor="lm", alpha=la, stroke=4)
            d.rectangle((x + 46, y + 80, x + 82, y + 116), fill=YELLOW + (int(255 * la),))
            text(d, (x + 124, y + 98), "面に頭が触れたビル", 36, anchor="lm", alpha=la, stroke=4)
        # 高さの誇張: 凡例の下、凡例と一緒に出す
        text(d, (W - 44, 262), "高さは実寸" if ZS[n] == 1 else f"高さは {ZS[n]} 倍に強調", 30, fill=PALE, anchor="ra", bold=True,
             stroke=4, alpha=la)
        # measure: 26 万棟を数える
        t_m = self.at("measure")
        ma = ramp(t, t_m + 0.1, 0.3) * (1 - ramp(t, self.at("flat") - 0.4, 0.3))
        if ma > 0:
            u = ease((t - t_m - 0.2) / 3.2)
            text(d, (72, 70), "調べた建物", 52, fill=PALE, alpha=ma, stroke=6)
            text(d, (72, 140), f"{int(262357 * u):,} 棟", 120, fill=WHITE, alpha=ma, stroke=9)
            text(d, (76, 300), "福岡市の 6 区、1 棟ずつの高さ", 40, fill=PALE, alpha=ma, bold=True, stroke=5)
        # plate: 黒い板より上に出ているビルの数、割合、板の高さ (anim.py の plate が out/plate/state.json に書く)
        st = self.state[min(len(self.state) - 1, int(round(t * FPS)))] if n == "plate" else None
        if st and st["plate"]:
            pa = ramp(t, self.at("flat") - 0.1, 0.35) * (1 - ramp(t, self.at("slope") - 0.4, 0.3))
            # 凡例に黒い板を足す (上の 2 行は動かさない)
            x, y = W - 560, 44
            d.rounded_rectangle((x, y + 140, W - 44, y + 200), 14, fill=(22, 22, 29, int(200 * pa)))
            d.rectangle((x + 40, y + 154, x + 88, y + 186), fill=(8, 8, 10, int(255 * pa)), outline=RED + (int(255 * pa),), width=3)
            text(d, (x + 124, y + 170), "面の形の板", 36, anchor="lm", alpha=pa, stroke=4)
            pct = 100 * st["n"] / st["total"]
            text(d, (72, 60), "黒い板より上に出ている 20 m 以上のビル", 44, fill=PALE, alpha=pa, stroke=6)
            s1 = f"{st['n']:,} 棟"
            text(d, (72, 116), s1, 112, alpha=pa, stroke=9)
            text(d, (72 + font(112).getlength(s1) + 28, 170), f"({pct:.2f}%)" if pct < 1 else f"({pct:.1f}%)", 60, alpha=pa, stroke=6)
            if st["h"] > 2.5:
                text(d, (72, 262), "板の高さ (平らな所)", 40, fill=PALE, alpha=pa, stroke=5)
                text(d, (72, 310), f"海抜 {st['h']:.1f} m", 96, alpha=pa, stroke=8)
            t44 = self.at("over", "ヨンジュウ")
            c2 = ramp(t, t44 - 0.1, 0.25) * (1 - ramp(t, self.at("slope") - 0.4, 0.3))
            badge(im, "はみ出すのは 44 棟", 470, 540, c2, size=76, scale=pop(t, t44))
        # slope: 坂と、いちばん高いタワーたち
        if n == "slope":
            sl = ramp(t, self.at("slope", "サカ") - 0.1, 0.35) * (1 - ramp(t, self.at("what") - 0.4, 0.3))
            text(d, (72, 60), "面は、ある所から坂になる", 76, alpha=sl, stroke=8)
            tt = self.at("slope", "フク")
            ta = ramp(t, tt - 0.1, 0.35) * (1 - ramp(t, self.at("what") - 0.4, 0.3))
            text(d, (72, 170), "福岡でいちばん高いタワーたちも", 60, fill=YELLOW, alpha=ta, stroke=7)
        # what: 問いを大きく出して止める
        wa = ramp(t, self.at("what") + 0.1, 0.4)
        if wa > 0:
            text(d, (W / 2, 480), "この見えない面の", 96, anchor="ms", alpha=wa, stroke=9)
            text(d, (W / 2, 630), "正体は？", 140, fill=YELLOW, anchor="ms", alpha=wa, stroke=10)
        # 字幕: 長い文は句点で分け、後半はその句の時刻から出す
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                s = l["text"]
                if l["key"] in SPLIT:
                    head, tail = s.split("。", 1)
                    s = tail if t >= self.at(l["key"], SPLIT[l["key"]]) - 0.1 else head + "。"
                size = 44
                if font(size).getlength(s) > W - 160:
                    size = int(size * (W - 160) / font(size).getlength(s))
                text(d, (W / 2, 1012), s, size, anchor="ms", stroke=5)
        # 出典の帯: いつも最下部
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        text(d, (W / 2, H - 9), CREDIT, 15, fill=(160, 172, 196), anchor="ms", bold=True)

    def frame(self, i):
        t = i / FPS
        im = self.picture(t).convert("RGBA")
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
