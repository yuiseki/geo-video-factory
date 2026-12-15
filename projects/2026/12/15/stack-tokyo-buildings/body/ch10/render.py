"""Chapter 10: the close, and the bridge to the second part (roads-to-the-moon).

    python3 render.py              # candidates/ch10.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (each starts on its line of the narration, found by its words):
  result     chapter 9's Earth and Moon, dimmed, under one card: what the tower went past (the space station, the
             Earth's diameter) and where it stopped (short of the GPS satellites), then 17,137 km
  ask        the same backdrop: subscribe and like, then the comment call (the series' "your town's anomaly")
  next       the Earth and the Moon again, with the tower: a "後編" tag; on "日本の道路" a 2.6-second glimpse of the second
             part's opening (the Suita junction drawn in orange, pulling back to Japan's network), then back to the
             Earth and the Moon placed exactly as the second part's first frame (Earth at x 250, Moon at x 1700, y 640,
             one scale, black sky, no words), held for HOLD seconds. The second part starts from that picture.
The glimpse reads the second part's map frames (projects/_ideas/roads-to-the-moon/opening/out/map/frames, made by its
make_opening_shot.py and the renderer; not in git). Its colours are the second part's: orange is the expressway.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import AMBER, FPS, G, H, MOON_KM, PALE, R_EARTH, R_MOON, SPACE, TX, W, WHITE, ease, ramp, text  # noqa: E402

CH = C.Chapter(10)
TOWER_KM = C.TOWER_KM
HOLD = 2.0                                   # extra seconds on the last picture, after the voice track ends
FRAMES = C.REPO / "projects" / "_ideas" / "roads-to-the-moon" / "opening" / "out" / "map" / "frames"
# map frames (30 fps from the second part's map_start), every 3rd: the junction drawn in orange, then a cut past the
# pull-back (its aerial tiles are still loading there) to Japan's network
GLIMPSE = list(range(40, 170, 3)) + list(range(240, 331, 3))
CREDIT_ROADS = ("空中写真・標高: 国土地理院、衛星画像: NASA Blue Marble (NASA GIBS)、"
                "道路: © OpenStreetMap contributors (2026-08-31)")

# chapter 9's Earth and Moon (ch09/render.py)
S = 1450 / MOON_KM
RE9 = R_EARTH * S
EX9 = 250 + (TX - 250) * (RE9 / 1250) ** 0.5
EY9 = 560 + (G + 0.87 * 1250 - 560) * (RE9 / 1250)
# the second part's first frame (roads-to-the-moon/opening/compose.py, Space.frame before the map)
EX2, EY2, MX2 = 250.0, 640.0, 1700.0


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


def space(ex, ey, stars=True):
    img = C.space_bg() if stars else np.zeros((H, W, 3), np.float32)
    C.earth(img, ex, ey, R_EARTH * S, 139.75, 20.0, lift=2.25)
    C.moon(img, ex + MOON_KM * S, ey, R_MOON * S)
    return C.to_image(img).convert("RGB")


class Ending:
    def __init__(self):
        self.base9 = space(EX9, EY9)
        d9 = ImageDraw.Draw(self.base9, "RGBA")             # chapter 9's tower, left as it ended
        d9.line((EX9 + RE9, EY9, EX9 + RE9 + TOWER_KM * S, EY9), fill=AMBER + (255,), width=8)
        self.dim9 = Image.eval(self.base9, lambda v: int(v * 0.35))
        self.base2 = space(EX2, EY2)
        self.black2 = space(EX2, EY2, stars=False)
        self.frames = sorted(FRAMES.glob("*.jpg"))
        if len(self.frames) <= max(GLIMPSE):
            raise SystemExit(f"the second part's map frames are missing: {FRAMES}")
        # result
        self.t_iss = at("異変は", "ウチュウ")
        self.t_dia = at("異変は", "チキュウノ")
        self.t_gps = at("異変は", "ジイピイエス")
        self.t_km = at("異変は", "イチ", 0.7)
        # ask
        self.t_ask = at("この動画が") - 0.3
        self.t_sub = at("この動画が", "チャンネル")
        self.t_like = at("この動画が", "コオヒョオカ")
        self.t_com = at("あなたの街の")
        self.t_com2 = at("あなたの街の", "コメント")
        # next
        self.t_next = at("次回は") - 0.3
        self.t_build = at("建物では")
        self.t_road = at("建物では", "ニホンノ")
        self.g0 = self.t_road - 0.1
        self.g1 = self.g0 + len(GLIMPSE) / FPS
        self.total = CH.total + HOLD
        self.t_home = self.g1 + 0.2                     # the Earth and the Moon again, bare, from here to the end

    def glimpse(self, t):
        k = min(max(int((t - self.g0) * FPS), 0), len(GLIMPSE) - 1)
        return Image.open(self.frames[GLIMPSE[k]]).convert("RGB")

    def result(self, t, d):
        a = ramp(t, 0.2, 0.5)
        C.card(d, (460, 150, 1460, 830), alpha=a)
        text(d, (960, 240), "東京の建物を全部縦に積むと", 52, anchor="ms", alpha=a)
        rows = [(self.t_iss, "国際宇宙ステーション", "越えた", WHITE),
                (self.t_dia, "地球の直径", "越えた", WHITE),
                (self.t_gps, "GPS衛星", "手前で止まった", SPACE)]
        for k, (t0, name, verdict, col) in enumerate(rows):
            b = ramp(t, t0, 0.35)
            y = 360 + 105 * k
            text(d, (560, y), name, 52, anchor="ls", alpha=a * b)
            text(d, (1360, y), verdict, 52, fill=col, anchor="rs", alpha=a * b)
        c = ramp(t, self.t_km, 0.35)
        k = 0.85 + 0.15 * ease((t - self.t_km) / 0.3)
        text(d, (960, 760), f"{TOWER_KM:,.0f} km", int(120 * k), fill=AMBER, anchor="ms", alpha=a * c, stroke=4)

    def ask(self, t, d):
        a = ramp(t, self.t_ask + 0.3, 0.35)
        C.card(d, (360, 220, 1560, 480), alpha=a)
        text(d, (960, 330), "面白いと思ったら", 48, fill=PALE, anchor="ms", alpha=a)
        text(d, (900, 430), "チャンネル登録", 68, anchor="rs", alpha=a)
        b = ramp(t, self.t_like, 0.35)
        text(d, (960, 430), "・", 68, fill=PALE, anchor="ms", alpha=a * b)
        text(d, (1020, 430), "高評価", 68, anchor="ls", alpha=a * b)
        c = ramp(t, self.t_com, 0.35)
        C.card(d, (360, 540, 1560, 820), alpha=c)
        text(d, (960, 650), "あなたの街の異変、調べてほしい地理のアイデアを", 46, anchor="ms", alpha=c)
        e = ramp(t, self.t_com2, 0.35)
        k = 0.85 + 0.15 * ease((t - self.t_com2) / 0.3)
        text(d, (960, 760), "コメント欄へ", int(68 * k), fill=AMBER, anchor="ms", alpha=c * e)

    def tower(self, d, t, alpha):
        x0 = EX2 + R_EARTH * S
        seg = TOWER_KM * S
        mx = EX2 + MOON_KM * S
        rm = R_MOON * S
        for x in np.arange(x0 + seg + 14, mx - rm - 14, 22):
            d.ellipse((x - 3, EY2 - 3, x + 3, EY2 + 3), fill=(200, 210, 230, int(220 * alpha)))
        pulse = 1 + 0.6 * max(0.0, 1 - abs(t - self.t_build - 0.6) / 0.6)
        d.line((x0, EY2, x0 + seg, EY2), fill=AMBER + (int(255 * alpha),), width=int(8 * pulse))
        text(d, (x0 - 6, EY2 + 70), "東京の塔", 44, fill=AMBER, anchor="ls", alpha=alpha, stroke=4)
        text(d, (EX2, EY2 - 46), "地球", 44, anchor="ms", alpha=alpha, stroke=4)
        text(d, (mx, EY2 - 46), "月", 44, anchor="ms", alpha=alpha, stroke=4)

    def nxt(self, t):
        if self.g0 <= t < self.t_home:
            im = self.glimpse(t)
            if t < self.g0 + 0.3:
                im = Image.blend(self.space_next(t), im, ease((t - self.g0) / 0.3))
            d = ImageDraw.Draw(im, "RGBA")
            self.tag(d, t)
            return im, CREDIT_ROADS
        im = self.space_next(t)
        if t >= self.t_home and t < self.t_home + 0.4:
            im = Image.blend(self.glimpse(t), im, ease((t - self.t_home) / 0.4))
        return im, C.CREDIT_EARTH

    def space_next(self, t):
        if t < self.t_home:
            im = self.base2.copy()
            d = ImageDraw.Draw(im, "RGBA")
            self.tower(d, t, ramp(t, self.t_next + 0.2, 0.4))
            self.tag(d, t)
            return im
        # the second part's first frame: the stars go, the words go
        u = ramp(t, self.t_home + 0.4, 1.0)
        return Image.blend(self.base2, self.black2, u)

    def tag(self, d, t):
        a = ramp(t, self.t_next + 0.3, 0.35)
        C.card(d, (60, 60, 330, 250), alpha=a)
        text(d, (100, 125), "次回", 40, fill=PALE, anchor="ls", alpha=a)
        text(d, (100, 215), "後編", 76, anchor="ls", alpha=a)

    def frame(self, t):
        if t < self.t_next:
            im = self.dim9.copy()
            d = ImageDraw.Draw(im, "RGBA")
            # cross-fade the card scenes into each other
            fa = 1 - ramp(t, self.t_ask, 0.4)
            if fa > 0:
                lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
                self.result(t, ImageDraw.Draw(lay, "RGBA"))
                lay.putalpha(Image.eval(lay.getchannel("A"), lambda v: int(v * fa)))
                im.paste(lay, (0, 0), lay)
            if t >= self.t_ask:
                self.ask(t, d)
            # the chapter 9 picture shows through at the very start, then dims
            if t < 0.6:
                im = Image.blend(self.base9, im, ease(t / 0.6))
            credit = C.CREDIT_EARTH
        else:
            im, credit = self.nxt(t)
            if t < self.t_next + 0.4:
                prev = self.dim9.copy()
                d = ImageDraw.Draw(prev, "RGBA")
                self.ask(t, d)
                im = Image.blend(prev, im, ease((t - self.t_next) / 0.4))
        im = im.convert("RGB")
        d = ImageDraw.Draw(im, "RGBA")
        C.subtitles(d, t, CH)
        C.credit_bar(d, C.credits(credit))
        return im


def render(e: Ending, out: Path):
    """common.render, with the voice padded by HOLD seconds of quiet for the last picture."""
    out.parent.mkdir(parents=True, exist_ok=True)
    n = int(round(e.total * FPS))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r",
           str(FPS), "-i", "-", "-i", str(CH.voice), "-af", f"apad=pad_dur={HOLD}", "-c:v", "libx264", "-preset",
           "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000",
           "-t", f"{n / FPS:.3f}", str(out)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(e.frame(i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    p.wait()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    ap.add_argument("--at", type=float, nargs="*")
    args = ap.parse_args()
    e = Ending()
    print("next", round(e.t_next, 2), "glimpse", round(e.g0, 2), round(e.g1, 2), "home", round(e.t_home, 2),
          "total", round(e.total, 2))
    if args.at:
        for t in args.at:
            e.frame(t).save(HERE / "out" / f"at_{t:05.2f}.jpg", quality=90)
        return
    if args.stills:
        CH.total = e.total
        print(C.contact_sheet(e.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(render(e, HERE / "candidates" / "ch10.mp4"))


if __name__ == "__main__":
    main()
