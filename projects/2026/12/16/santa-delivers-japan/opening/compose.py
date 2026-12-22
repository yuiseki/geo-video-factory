"""Put the opening together: the map (rendered, --layer map), everything on top of it, and the narration.

    python3 compose.py [--stills 2]     # --stills: a contact sheet every N seconds instead of the video

Reads out/timeline.json (make_opening_shot.py), out/map/frames/*.jpg and out/voice/*.wav.
Writes candidates/opening.mp4 (1920x1080, 30 fps, H.264 + MP3 so VS Code can play it).

On top of the map:
  - the title's question in big letters on the first line (the first words are the question, 2026-12-22)
  - the 「異変」 seal on the word 異変 in the second line (the series 地理異変探索室), gone by the next line
  - the legend first (yellow: a 1 km square with children; red: Santa's road), kept for the whole opening
  - the children counted up to 14,955,692, then the squares to 127,058
  - Santa's road so far in km, counted as the road is drawn; at the leap the digits run on into ？
  - Santa (いらすとや) bobbing beside the counter while the road is drawn; at the leap he flies off the right edge
  - three questions, one slot each, filled on their lines; none answered (the titles' promises)
  - what was counted, on the last line; subtitles; the credit bar, always at the bottom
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
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
sys.path.insert(0, str(REPO / ".agents" / "skills" / "geo-video-thumbnail" / "assets"))
from ihen_stamp import stamp  # noqa: E402

W, H, FPS = 1920, 1080, 30
CHILDREN, SQUARES = 14_955_692, 127_058
YELLOW, RED = (255, 238, 84), (255, 59, 59)
def _font_file(weight: str) -> str:
    """Noto Sans CJK JP: the Linux package's .ttc (face 0 is JP), or the .otf a Mac user installs in ~/Library/Fonts."""
    import os
    for f in (f"/usr/share/fonts/opentype/noto/NotoSansCJK-{weight}.ttc",
              os.path.expanduser(f"~/Library/Fonts/NotoSansCJKjp-{weight}.otf"),
              f"/Library/Fonts/NotoSansCJKjp-{weight}.otf"):
        if os.path.exists(f):
            return f
    raise FileNotFoundError(f"Noto Sans CJK JP {weight} is not installed")


FONT = _font_file("Black")
FONT_B = _font_file("Bold")
CREDIT = ("子ども: 総務省統計局「令和2年国勢調査」1kmメッシュ (0〜14歳)、道: 127,058マスを LKH で巡回 (地理動画工場)、"
          "空中写真・標高: 国土地理院、衛星画像: NASA Blue Marble (NASA GIBS)、イラスト: いらすとや、VOICEVOX:四国めたん")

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


def pop(t, a, d=0.35):
    """A scale for something that pops in: overshoots a little and settles (only for what should be looked at)."""
    u = min(max((t - a) / d, 0.0), 1.0)
    return 1 + 0.18 * math.sin(math.pi * u) if u < 1 else 1.0


def text(d, xy, s, size, fill=(255, 255, 255), anchor="la", bold=False, alpha=1.0, stroke=0):
    if alpha <= 0.01:
        return
    fill = tuple(fill[:3]) + (int(255 * alpha),)
    d.text(xy, s, font=font(size, bold), fill=fill, anchor=anchor, stroke_width=stroke,
           stroke_fill=(0, 0, 0, int(220 * alpha)) if stroke else None)


class Hud:
    def __init__(self, tl):
        self.tl = tl
        self.L = {l["key"]: l for l in tl["lines"]}
        s = Image.open(HERE / "assets" / "christmas_santa_sori.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT)
        self.santa = s.resize((300, round(300 * s.height / s.width)), Image.LANCZOS)
        self.seal = stamp("hanko", size=240, angle=-9)

    def at(self, k, kana=None):
        l = self.L[k]
        return l["start"] + (0 if kana is None else next(x for a, x in l["phrases"] if a.startswith(kana)))

    def end(self, k):
        return self.L[k]["start"] + self.L[k]["dur"]

    def road_km(self, t):
        tl, km = self.tl, self.tl["km"]
        pieces = [(tl["yon"], 0.0, km["yon"]), (tl["east"], km["yon"], km["east"]), (tl["dai"], km["east"], km["dai"])]
        v = 0.0
        for (a, b), k0, k1 in pieces:
            if t >= a:
                v = k0 + (k1 - k0) * min(1.0, (t - a) / (b - a))
        return v

    def frame(self, t):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        at, end = self.at, self.end
        q0 = at("q1") - 0.5

        # the title's question, on the first line; gone when the anomaly line starts
        tq = at("question")
        a = ramp(t, tq + 0.1, 0.3) * (1 - ramp(t, at("anomaly") - 0.3, 0.4))
        if a > 0:
            text(d, (110, 150), "サンタは一晩で", 88, alpha=a, stroke=6)
            text(d, (110, 262), "日本の子ども全員に", 88, alpha=a, stroke=6)
            text(d, (110, 374), "届けられる？", int(118 * pop(t, tq + 0.1, 0.35)), alpha=a, stroke=7)

        # the seal, on the word 異変
        ts = at("anomaly", "イヘンオ")
        a = ramp(t, ts, 0.2) * (1 - ramp(t, end("everyone"), 0.5))
        if a > 0:
            k = pop(t, ts, 0.3)
            s = self.seal.resize((round(240 * k), round(240 * k)), Image.LANCZOS)
            s.putalpha(Image.fromarray((np.asarray(s.getchannel("A")) * a).astype(np.uint8)))
            im.alpha_composite(s, (1480 - s.width // 2, 330 - s.height // 2))

        # Santa, on his name in the first line, until the children light up
        t1 = at("question")
        a = ramp(t, t1, 0.3) * (1 - ramp(t, at("children") + 0.3, 0.5))
        if a > 0:
            k = pop(t, t1, 0.35)
            sp = self.santa.resize((round(420 * k), round(420 * k * self.santa.height / self.santa.width)), Image.LANCZOS)
            sp.putalpha(Image.fromarray((np.asarray(sp.getchannel("A")) * a).astype(np.uint8)))
            drift = 400 * (t - t1) / (at("children") + 0.8 - t1)
            im.alpha_composite(sp, (int(1280 + drift - sp.width / 2), int(560 + 10 * math.sin(t * 2.6) - sp.height / 2)))

        # the legend: yellow from the children's line, red from the road's
        ly = 64
        a = ramp(t, at("children"), 0.5)
        if a > 0:
            d.rounded_rectangle((W - 470, ly, W - 446, ly + 24), 4, fill=YELLOW + (int(255 * a),))
            text(d, (W - 432, ly - 6), "子どものいる1kmマス", 30, alpha=a, bold=True, stroke=3)
        a = ramp(t, at("one", "イッポンノ"), 0.5)
        if a > 0:
            d.line((W - 472, ly + 66, W - 444, ly + 66), fill=RED + (int(255 * a),), width=8)
            text(d, (W - 432, ly + 48), "サンタの道", 30, alpha=a, bold=True, stroke=3)

        # the children, then the squares
        c0 = at("children", "セン") - 0.1
        a = ramp(t, c0 - 0.3) * (1 - ramp(t, at("one") + 1.0, 0.5))
        if a > 0:
            v = CHILDREN * ease((t - c0) / 1.6)
            text(d, (72, 62), "日本の子ども (0〜14歳)", 32, fill=YELLOW, alpha=a, bold=True, stroke=3)
            xr = 66 + font(104).getlength(f"{CHILDREN:,}")
            text(d, (xr, 100), f"{v:,.0f}", 104, anchor="ra", alpha=a, stroke=5)
            text(d, (xr + 12, 160), "人", 48, alpha=a, stroke=4)
        s0 = at("cells", "ジュウ")
        a = ramp(t, at("cells") + 0.2) * (1 - ramp(t, at("one") + 1.0, 0.5))
        if a > 0:
            v = SQUARES * ease((t - s0) / 1.4)
            text(d, (72, 250), "子どものいる1kmマス", 32, fill=YELLOW, alpha=a, bold=True, stroke=3)
            xr = 66 + font(84).getlength(f"{SQUARES:,}")
            text(d, (xr, 288), f"{v:,.0f}", 84, anchor="ra", alpha=a, stroke=5)
            text(d, (xr + 12, 336), "マス", 42, alpha=a, stroke=4)

        # Santa's road so far; at the leap the digits run on into ？
        r0 = self.tl["yon"][0]
        l0, l1 = self.tl["leap"]
        a = ramp(t, r0 - 0.4) * (1 - ramp(t, q0, 0.5))
        if a > 0:
            text(d, (72, 62), "サンタの道", 32, fill=RED, alpha=a, bold=True, stroke=3)
            if t < l0:
                s = f"{self.road_km(t):,.0f}"
            else:
                base = self.road_km(t)
                spin = ease((t - l0) / 1.2)
                s = f"{base + 900 * spin * (0.6 + 0.4 * math.sin(t * 37)):,.0f}" if t < l0 + 1.2 else "？？？？"
            xr = 66 + font(104).getlength("？？？？")
            text(d, (xr, 100), s, 104, anchor="ra", alpha=a, stroke=5)
            text(d, (xr + 12, 160), "km", 48, alpha=a, stroke=4)
        # Santa beside the counter; at the leap he flies off to the right
        a = ramp(t, r0 - 0.2, 0.4)
        if a > 0 and t < l1 + 1.5:
            bob = 8 * math.sin(t * 2.6)
            x = 610 + (W + 200 - 610) * ease((t - l0 - 0.2) / 1.6) ** 1.6
            y = 120 + bob - 160 * ease((t - l0 - 0.2) / 1.6)
            sp = self.santa.copy()
            sp.putalpha(Image.fromarray((np.asarray(sp.getchannel("A")) * a).astype(np.uint8)))
            im.alpha_composite(sp, (int(x), int(y)))
        # a ？ where the road leaves the frame
        a = ramp(t, l0 + 1.4, 0.3) * (1 - ramp(t, q0, 0.4))
        if a > 0:
            k = pop(t, l0 + 1.4)
            text(d, (W - 90, 470), "？", int(150 * k), fill=RED, anchor="mm", alpha=a, stroke=6)

        # the three questions
        if t >= q0:
            veil = ramp(t, q0, 0.6)
            d.rectangle((0, 0, W, H), fill=(22, 22, 29, int(170 * veil)))
            rows = [("q1", "この遠回りの行き先は？", "？"), ("q2", "道の長さは全部で？", "？ km"),
                    ("q3", "日本の夜12時間で間に合う？", "？")]
            text(d, (W / 2, 170), "3つの謎", 44, fill=(220, 228, 240), anchor="ms", alpha=veil, bold=True, stroke=3)
            for i, (k, q, ans) in enumerate(rows):
                tq = at(k)
                ra = ramp(t, tq - 0.1, 0.35)
                if ra <= 0:
                    continue
                y = 230 + i * 160 + 20 * (1 - ra)
                d.rounded_rectangle((300, y, W - 300, y + 128), 18, fill=(22, 22, 29, int(235 * ra)),
                                    outline=RED + (int(255 * ra),), width=3)
                d.ellipse((330, y + 30, 398, y + 98), fill=RED + (int(255 * ra),))
                text(d, (364, y + 66), str(i + 1), 46, anchor="mm", alpha=ra)
                text(d, (430, y + 66), q, 58, anchor="lm", alpha=ra, stroke=0)
                d.rounded_rectangle((W - 560, y + 22, W - 330, y + 106), 12, fill=(22, 22, 29, int(255 * ra)),
                                    outline=(150, 160, 190, int(255 * ra)), width=2)
                text(d, (W - 445, y + 66), ans, 52, fill=(200, 205, 220), anchor="mm", alpha=ra)
            # what was counted
            pa = ramp(t, at("promise", "コクセエ"), 0.4)
            if pa > 0:
                y = 740 + 14 * (1 - pa)
                d.rounded_rectangle((W / 2 - 520, y, W / 2 + 520, y + 110), 14, fill=(22, 22, 29, int(235 * pa)),
                                    outline=YELLOW + (int(255 * pa),), width=2)
                text(d, (W / 2, y + 48), "令和2年国勢調査 1kmメッシュ (0〜14歳)", 38, anchor="ms", alpha=pa)
                text(d, (W / 2, y + 92), "子どものいる 127,058 マスを、1本の道で実際に巡回", 26, fill=(200, 210, 228),
                     anchor="ms", alpha=pa, bold=True)

        # subtitles
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                rows = [l["text"]]
                if font(46).getlength(l["text"]) > W - 160:
                    cuts = [i + 1 for i, ch in enumerate(l["text"][:-1]) if ch in "、。"]
                    k = min(cuts, key=lambda i: abs(i - len(l["text"]) / 2))
                    rows = [l["text"][:k], l["text"][k:]]
                for j, row in enumerate(rows):
                    text(d, (W / 2, 1000 - 56 * (len(rows) - 1 - j)), row, 46, anchor="ms", stroke=5)
        # the credit bar, always at the bottom
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        text(d, (W / 2, H - 9), CREDIT, size, fill=(160, 172, 196), anchor="ms", bold=True)
        # in from black
        if t < 0.9:
            d2 = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * (1 - ease(t / 0.9)))))
            im = Image.alpha_composite(im, d2)
        return im


def audio(tl, out: Path):
    rate, total = 24000, tl["total"]
    track = np.zeros(int(rate * (total + 1)), np.float32)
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
    tl = json.loads((HERE / "out" / "timeline.json").read_text())
    frames = sorted((HERE / "out" / "map" / "frames").glob("*.jpg"))
    hud = Hud(tl)
    n = int(round(tl["total"] * FPS))

    def frame(i):
        t = i / FPS
        base = Image.open(frames[min(i, len(frames) - 1)]).convert("RGBA")
        base.alpha_composite(hud.frame(t))
        return base.convert("RGB")

    if args.stills:
        ts = np.arange(0, tl["total"], args.stills)
        sheet = Image.new("RGB", (4 * 480, math.ceil(len(ts) / 4) * 270))
        for k, t in enumerate(ts):
            sheet.paste(frame(int(t * FPS)).resize((480, 270), Image.LANCZOS), ((k % 4) * 480, (k // 4) * 270))
        sheet.save(HERE / "out" / "compose-stills.jpg", quality=88)
        print(HERE / "out" / "compose-stills.jpg")
        return
    out = HERE / "candidates"
    out.mkdir(exist_ok=True)
    wav = HERE / "out" / "narration.wav"
    audio(tl, wav)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "18",
           "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-shortest", str(out / "opening.mp4")]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i).tobytes())
    p.stdin.close()
    p.wait()
    print(out / "opening.mp4", n / FPS)


if __name__ == "__main__":
    main()
