"""Chapter 9 (結び). Script: ../../script.md, section "9."; rules: ../STYLE.md.

    python3 render.py              # candidates/ch09.mp4
    python3 render.py --stills 2   # out/stills.jpg

Scenes (by the narration's lines):
  0-3  the three mysteries, all answered; on "1つ目" "2つ目" "3つ目" that row is strengthened
  4    Japan (children's squares, the whole road) dimmed, the subscribe + like card; Santa starts flying
  5    Japan, quiet: the result of tonight's 異変 (the hanko stamped once on the word), Santa flies away
  6    one large card: the comment call
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as c  # noqa: E402
from common import W, H, ease, ramp, text  # noqa: E402
from ihen_stamp import stamp  # noqa: E402

ch = c.Chapter(9)
ANS = {1: "小笠原諸島の母島", 2: "197,367 km", 3: "音速の13倍"}
FADE = 0.4

L = ch.lines
T = [ch.at(i) for i in range(7)]
T_HI = [ch.at(1, "ヒトツメ"), ch.at(2, "フタツメ"), ch.at(3, "ミッツメ")]


class Japan:
    def __init__(self):
        m = c.japan()
        im = m.base()
        im.alpha_composite(m.children())
        d = ImageDraw.Draw(im, "RGBA")
        m.road(d, width=3)
        self.im = im
        self.dim = Image.alpha_composite(im, Image.new("RGBA", (W, H), c.DARK + (150,)))


MAP = Japan()
SEAL = stamp("hanko", size=240, angle=-9)
SANTA = c.santa(300)


def mystery_scene(t):
    im = MAP.dim.copy()
    d = ImageDraw.Draw(im, "RGBA")
    hl = None
    for k in (1, 2, 3):
        if ch.at(k) - 0.1 <= t < ch.end(k) + 0.2:
            hl = k
    c.mysteries(d, answers=ANS, highlight=hl, veil=True)
    return im, (c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH)


def subscribe_scene(t):
    im = MAP.dim.copy()
    d = ImageDraw.Draw(im, "RGBA")
    t0, t_like = T[4], ch.at(4, "コオヒョオカ")
    a = ramp(t, t0 + 0.2, 0.35)
    c.card(d, (240, 220, 1680, 540), alpha=a)
    text(d, (960, 330), "面白いと思ったら", 52, fill=c.PALE, anchor="ms", alpha=a)
    text(d, (900, 460), "チャンネル登録", 80, anchor="rs", alpha=a)
    b = ramp(t, t_like, 0.35)
    text(d, (960, 460), "・", 80, fill=c.PALE, anchor="ms", alpha=a * b)
    text(d, (1020, 460), "高評価", int(80 * c.pop(t, t_like, 0.35)), anchor="ls", alpha=a * b)
    return im, (c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH)


def santa_pos(t):
    t0, t1 = T[5] + 1.0, T[6] - 0.3
    u = min(max((t - t0) / (t1 - t0), 0), 1)
    if u <= 0:
        return None
    x = -350 + u * (W + 700)
    y = 700 - 520 * ease(u) + c.bob(t)
    return int(x), int(y)


def japan_scene(t):
    im = MAP.im.copy()
    # a dim veil in the lower part keeps subtitles readable, and in the first moments follows the dimmed map
    u = 1 - ramp(t, T[5], 0.5)
    if u > 0:
        im = Image.blend(im.convert("RGB"), MAP.dim.convert("RGB"), 0.0 + u).convert("RGBA")
    d = ImageDraw.Draw(im, "RGBA")
    c.legend(d)
    # the result, quietly, on the map
    t_ihen = ch.at(5, "イヘンワ")
    t_lap = ch.at(5, "チキュウオ")
    a = ramp(t, T[5] + 0.3, 0.5) * (1 - ramp(t, T[6] - 0.1, 0.4))
    if a > 0:
        c.card(d, (150, 380, 1180, 520), alpha=a * 0.9)
        text(d, (190, 450), "今夜、こちらから起こした異変", 60, alpha=a, anchor="lm")
    b = ramp(t, t_lap, 0.4) * (1 - ramp(t, T[6] - 0.1, 0.4))
    if b > 0:
        c.card(d, (150, 560, 1180, 800), alpha=b * 0.9)
        text(d, (190, 630), "サンタの道 197,367 km", 56, fill=c.PALE, alpha=b, anchor="lm")
        text(d, (190, 730), "＝ 地球 5 周", int(100 * c.pop(t, t_lap, 0.35)), alpha=b, anchor="lm")
    s = ramp(t, t_ihen, 0.12)
    if s > 0:
        sc = 1 + 0.5 * (1 - ease((t - t_ihen) / 0.25)) if t - t_ihen < 0.25 else 1.0
        sz = int(SEAL.width * sc)
        seal = SEAL.resize((sz, round(sz * SEAL.height / SEAL.width)), Image.LANCZOS)
        seal.putalpha(seal.getchannel("A").point(lambda v: int(v * s * (1 - ramp(t, T[6] - 0.1, 0.4)))))
        im.alpha_composite(seal, (1200, 330))
    p = santa_pos(t)
    if p:
        im.alpha_composite(SANTA, (p[0], p[1]))
    return im, (c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH, c.CREDIT_IRASUTOYA)


def comment_scene(t):
    im = MAP.dim.copy()
    d = ImageDraw.Draw(im, "RGBA")
    a = ramp(t, T[6] + 0.1, 0.45)
    c.card(d, (160, 250, 1760, 740), alpha=a)
    text(d, (960, 420), "あなたの街の異変を", 100, anchor="ms", alpha=a)
    b = ramp(t, ch.at(6, "コメントデ"), 0.35)
    text(d, (960, 620), "コメントで教えてください", int(116 * c.pop(t, ch.at(6, "コメントデ"), 0.35)), anchor="ms", alpha=a * b)
    return im, (c.CREDIT_CENSUS, c.CREDIT_ROUTE, c.CREDIT_EARTH)


SCENES = [(0.0, mystery_scene), (T[4] - 0.25, subscribe_scene), (T[5] - 0.25, japan_scene), (T[6] - 0.25, comment_scene)]


def frame(t: float):
    k = max(i for i, (s, _) in enumerate(SCENES) if t >= s)
    im, cr = SCENES[k][1](t)
    s0 = SCENES[k][0]
    if k > 0 and t - s0 < FADE:
        prev, _ = SCENES[k - 1][1](t)
        im = Image.blend(prev.convert("RGB"), im.convert("RGB"), ease((t - s0) / FADE))
    if t < 0.4:
        im = Image.blend(Image.new("RGB", (W, H)), im.convert("RGB"), ease(t / 0.4))
    im = im.convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    c.subtitles(d, t, ch)
    c.credit_bar(d, c.credits(*cr))
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    a = ap.parse_args()
    print("starts", [round(x, 2) for x in T], "total", round(ch.total, 2))
    if a.stills:
        print(c.contact_sheet(frame, ch, HERE / "out" / "stills.jpg", a.stills))
    else:
        print(c.render(frame, ch, HERE / "candidates" / "ch09.mp4"))


if __name__ == "__main__":
    main()
