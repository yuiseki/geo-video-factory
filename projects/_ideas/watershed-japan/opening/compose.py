"""Put the opening together: the three aerial cuts (the renderer, see make_shots.py), the labels, the subtitles,
the credit bar and the narration.

    python3 narration.py && python make_shots.py   # then render the three cuts (make_shots.py prints the commands)
    python compose.py [--stills 2]                  # --stills: a contact sheet every N seconds instead of the video

Cuts (each starts on its line):
  anomaly  the series' first beat: the divide across the edge of an airport, an arrow to each sea (not named)
  line     the question of the video; the divide draws itself from Soya to Sata; its legend (kept until the end, in one place) and the source
  biwa     the flight down to the north of Lake Biwa; the red arrow runs to Tsuruga bay; "たった5km"
  where    the question, held open (where that rain goes is kept back)
  sign     Ishiu, Tamba: the signposted "lowest" divide (Hyogo's figure, 95.45 m)
  not      the picture greys: the lowest point of the line is not here (where it is, Chitose, is kept back)
  count    Japan again, the two sides named, their people as "?", and the question: how many to how many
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
W, H, FPS = 1920, 1080, 30
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
WHITE, YELLOW, PALE = (255, 255, 255), (255, 238, 84), (205, 214, 232)
DIVIDE = (255, 240, 25)
RED = (220, 30, 30)
RENDER_CREDIT = 34                                     # the renderer's credit bar (creditBar: true)
CREDIT = ("空中写真と標高: 国土地理院、衛星画像: NASA Blue Marble (NASA GIBS)、分水界: 国土地理院の標高タイル (約 125 m) から計算、VOICEVOX:四国めたん")

# where things sit on the screen (px of the 1920x1080 frame, read off the rendered frames)
AIR_JAPAN = (880, 215)        # beside the north-west arrow (the airport view)
AIR_PACIFIC = (1270, 745)     # beside the south-east arrow (the airport view)
SEA_JAPAN = (560, 470)        # the Sea of Japan in the Japan view
SEA_PACIFIC = (1430, 760)     # the Pacific in the Japan view
BADGE_5KM = (1250, 270)       # beside the red arrow to Tsuruga bay (the Biwa view)
LAKE = (720, 930)             # Lake Biwa in the Biwa view
BAY_SEA = (330, 370)          # the Sea of Japan in the Biwa view
ISHIU_AT = (1010, 470)        # the pass at Ishiu (the end of the Ishiu push)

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


def badge(im, s, cx, cy, alpha, size=64, scale=1.0):
    if alpha <= 0.01:
        return
    size = int(size * scale)
    d = ImageDraw.Draw(im)
    w = font(size).getlength(s)
    pad = size * 0.28
    d.rounded_rectangle((cx - w / 2 - pad, cy - size * 0.62 - pad / 2, cx + w / 2 + pad, cy + size * 0.62 + pad / 2),
                        radius=int(size * 0.25), fill=RED + (int(255 * alpha),), outline=(0, 0, 0, int(255 * alpha)),
                        width=5)
    text(d, (cx, cy + size * 0.05), s, size, anchor="mm", alpha=alpha)


class Opening:
    def __init__(self, tl, cuts):
        self.tl, self.cuts = tl, cuts
        self.L = {l["key"]: l for l in tl["lines"]}
        self.frames = {n: sorted((HERE / "out" / n / "frames").glob("*.jpg")) +
                       sorted((HERE / "out" / n / "frames").glob("*.png")) for n in cuts}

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
        return im.crop(((W - w) / 2, 0, (W + w) / 2, h)).resize((W, H), Image.LANCZOS)

    def picture(self, t):
        tf, ti, te = self.cuts["flight"]["start"], self.cuts["ishiu"]["start"], self.cuts["japan_end"]["start"]
        if t < tf:
            return self.cut("airport", t)
        if t < ti:
            im = self.cut("flight", t)
            if t < tf + 0.4:
                im = Image.blend(self.cut("airport", t), im, ease((t - tf) / 0.4))
            return im
        if t < te:
            im = self.cut("ishiu", t)
            if t < ti + 0.4:
                im = Image.blend(self.cut("flight", t), im, ease((t - ti) / 0.4))
            g = ramp(t, self.at("not", "イチ") - 0.2, 0.8)       # greys on "the lowest is not here"
            if g > 0:
                grey = Image.blend(ImageOps.grayscale(im).convert("RGB"), Image.new("RGB", im.size, (0, 0, 0)), 0.3)
                im = Image.blend(im, grey, 0.85 * g)
            return im
        im = self.cut("japan_end", t)
        if t < te + 0.4:
            im = Image.blend(self.picture(te - 0.01), im, ease((t - te) / 0.4))
        return im

    def hud(self, t, im):
        d = ImageDraw.Draw(im)
        # anomaly: the series' first beat (the airport is not named)
        an = ramp(t, self.at("anomaly", "イヘン") - 0.1, 0.3) * (1 - ramp(t, self.at("line") - 0.3, 0.3))
        if an > 0:
            pop = 1 + 0.25 * math.exp(-max(0.0, t - self.at("anomaly", "イヘン")) * 6)
            badge(im, "異変", 150, 610, an, size=72, scale=pop)   # lower left: the arrows run up the middle
        sp = ramp(t, self.at("anomaly", "ココニ") - 0.1, 0.35) * (1 - ramp(t, self.at("line") - 0.3, 0.3))
        text(d, (72, 690), "ここに降った雨は、", 64, alpha=sp, stroke=7)
        text(d, (72, 770), "2つの海に分かれる", 80, fill=YELLOW, alpha=sp, stroke=8)
        ar = ramp(t, self.at("anomaly", "フタツ"), 0.3) * (1 - ramp(t, self.at("line") - 0.3, 0.3))
        text(d, AIR_JAPAN, "日本海へ", 60, anchor="mm", alpha=ar, stroke=6)
        text(d, AIR_PACIFIC, "太平洋へ", 60, anchor="mm", alpha=ar, stroke=6)
        # line: the question of the video, and the two seas
        qa = ramp(t, self.at("line") + 0.1, 0.4) * (1 - ramp(t, self.at("line", "アメノ") - 0.1, 0.3))
        text(d, (72, 60), "あなたの家の雨は、", 80, alpha=qa, stroke=8)
        text(d, (72, 160), "どっちの海へ？", 96, fill=YELLOW, alpha=qa, stroke=8)
        sa = ramp(t, self.at("line") + 0.3, 0.3) * (1 - ramp(t, self.at("biwa") - 0.4, 0.3))
        sb = sa
        text(d, SEA_PACIFIC, "太平洋", 64, fill=PALE, anchor="mm", alpha=sa, stroke=6)
        text(d, SEA_JAPAN, "日本海", 64, fill=PALE, anchor="mm", alpha=sb, stroke=6)
        # the legend of the yellow line: from its first stroke to the end, always top right
        la = ramp(t, 0.6, 0.3)                       # the line is on screen from the first cut
        if la > 0:
            x, y = W - 640, 48
            d.rounded_rectangle((x, y, W - 48, y + 76), 14, fill=(22, 22, 29, int(200 * la)))
            d.line((x + 24, y + 38, x + 104, y + 38), fill=(0, 0, 0, int(255 * la)), width=16)
            d.line((x + 24, y + 38, x + 104, y + 38), fill=DIVIDE + (int(255 * la),), width=9)
            text(d, (x + 124, y + 38), "雨の行き先が分かれる線", 36, anchor="lm", alpha=la, stroke=4)
        ca = ramp(t, self.at("line", "アメノ") - 0.1, 0.3) * (1 - ramp(t, self.at("biwa") - 0.4, 0.3))
        card(im, 72, 640, "国土地理院の標高から計算", "降った雨が、どの海岸に出るかを全国でたどった", ca, size=44)
        # biwa: 5 km, on its words
        b0 = self.at("biwa", "タッタ")
        ba = ramp(t, b0, 0.2) * (1 - ramp(t, self.at("sign") - 0.3, 0.3))
        pop = 1 + 0.25 * math.exp(-max(0.0, t - b0) * 6) if t >= b0 else 1
        badge(im, "たった5km", BADGE_5KM[0], BADGE_5KM[1], ba, size=72, scale=pop)
        ga = ramp(t, self.at("biwa", "ビワ") - 0.1, 0.3) * (1 - ramp(t, self.at("sign") - 0.3, 0.3))
        text(d, LAKE, "琵琶湖", 60, fill=PALE, anchor="mm", alpha=ga, stroke=6)
        text(d, BAY_SEA, "日本海", 60, fill=PALE, anchor="mm", alpha=ga, stroke=6)
        na = ramp(t, self.at("biwa", "ビワ") - 0.1, 0.3) * (1 - ramp(t, self.at("where") - 0.3, 0.3))
        card(im, 72, 60, "琵琶湖の北の山", "滋賀県長浜市と福井県敦賀市の境", na, title_col=YELLOW)
        wa = ramp(t, self.at("where") + 0.1, 0.35) * (1 - ramp(t, self.at("sign") - 0.3, 0.3))
        text(d, (72, 60), "この山に降った雨は、", 76, alpha=wa, stroke=8)
        text(d, (72, 156), "どこの海へ？", 96, fill=YELLOW, alpha=wa, stroke=8)
        # sign: Hyogo's words, quoted as Hyogo writes them
        ia = ramp(t, self.at("sign") + 0.2, 0.35) * (1 - ramp(t, self.at("not") - 0.2, 0.3))
        card(im, 72, 60, "兵庫県丹波市 石生 (いそう)", "中央分水界の峠、加古川と由良川の分かれ目", ia, title_col=YELLOW)
        qa2 = ramp(t, self.at("sign", "ニッポ") - 0.1, 0.35) * (1 - ramp(t, self.at("count") - 0.3, 0.3))
        card(im, 72, 640, "「日本一低い谷中分水界」", "標高 95.45 m (兵庫県の案内)", qa2, size=56)
        nt = ramp(t, self.at("not", "ココ") - 0.1, 0.35) * (1 - ramp(t, self.at("count") - 0.3, 0.3))
        text(d, (72, 60), "線の上で", 76, alpha=nt, stroke=8)
        text(d, (72, 156), "いちばん低い所は、ここではない", 84, fill=YELLOW, alpha=nt, stroke=8)
        # count: the two sides and the question
        c0 = self.at("count")
        gone = 1 - ramp(t, self.end("count") + 0.1, 0.3)
        ja = ramp(t, self.at("count", "ニホンカイ") - 0.1, 0.3) * gone
        pa = ramp(t, self.at("count", "タイヘ") - 0.1, 0.3) * gone
        text(d, SEA_JAPAN, "日本海側", 64, anchor="mm", alpha=ja, stroke=6)
        text(d, (SEA_JAPAN[0], SEA_JAPAN[1] + 86), "？ 人", 72, fill=YELLOW, anchor="mm", alpha=ja, stroke=7)
        text(d, SEA_PACIFIC, "太平洋側", 64, anchor="mm", alpha=pa, stroke=6)
        text(d, (SEA_PACIFIC[0], SEA_PACIFIC[1] + 86), "？ 人", 72, fill=YELLOW, anchor="mm", alpha=pa, stroke=7)
        fa = ramp(t, self.end("count") + 0.2, 0.4)
        if fa > 0:
            im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(150 * fa))))
            d = ImageDraw.Draw(im)
            text(d, (W / 2, 470), "日本海側と太平洋側", 96, anchor="ms", alpha=fa, stroke=8)
            text(d, (W / 2, 610), "住む人は、何対何？", 116, fill=YELLOW, anchor="ms", alpha=fa, stroke=8)
        _ = c0
        # subtitles
        for l in self.tl["lines"]:
            if l["start"] - 0.05 <= t <= l["start"] + l["dur"] + 0.25:
                s = l["text"]
                size = 44 if len(s) < 36 else 40
                if font(size).getlength(s) > W - 120:
                    size = int(size * (W - 120) / font(size).getlength(s))
                text(d, (W / 2, 1012), s, size, anchor="ms", stroke=5)
        # the credit bar, always at the bottom
        d.rectangle((0, H - 30, W, H), fill=(16, 16, 20, 255))
        f = font(15, True)
        size = 15 if f.getlength(CREDIT) < W - 40 else int(15 * (W - 40) / f.getlength(CREDIT))
        text(d, (W / 2, H - 9), CREDIT, size, fill=(160, 172, 196), anchor="ms", bold=True)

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
