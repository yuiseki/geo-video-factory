"""Chapter 9: did it reach the Moon (月まで届いたか).

    python3 render.py              # candidates/ch09.mp4
    python3 render.py --stills 2   # out/stills.jpg

One scene, the opening's last picture (../../opening/compose.py, space_frame at its end): the Earth and the Moon to
one scale, a dotted line and a "？". The answer lands on it:
  the distance (SPACE dotted line and its length), the tower as an coral line from the Earth and its share of the way,
  then copies of the same line added one by one, with a counter, until they pass the Moon,
  then the copies go and the one tower is left, the Moon still far away.
Numbers come from common.TOWER_KM and common.MOON_KM; times from the words of the narration.
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import common as C  # noqa: E402
from common import CORAL, G, MOON_KM, PALE, R_EARTH, R_MOON, SPACE, TX, W, WHITE, ease, font, ramp, text  # noqa: E402

CH = C.Chapter(9)
TOWER_KM = C.TOWER_KM
N_NEED = math.ceil(MOON_KM / TOWER_KM)          # towers end to end to pass the Moon
SHARE = TOWER_KM / MOON_KM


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


# the opening's last frame (space_frame at u = 1)
S = 1450 / MOON_KM                              # px per km
RE = R_EARTH * S
EX = 250 + (TX - 250) * (RE / 1250) ** 0.5
EY = 560 + (G + 0.87 * 1250 - 560) * (RE / 1250)
MX = EX + MOON_KM * S
RM = R_MOON * S
SEG = TOWER_KM * S                              # one tower, in px
X0 = EX + RE                                    # the tower stands on the Earth's surface


class Chapter9:
    def __init__(self):
        img = C.space_bg()
        C.earth(img, EX, EY, RE, 139.75, 20.0, lift=2.25)
        C.moon(img, MX, EY, RM)
        self.base = C.to_image(img).convert("RGB")
        self.t_dist = at("月までの距離", "オヨソ", 0.35)
        self.t_q_off = at("月までの距離")
        self.t_tower = at("全部積んだ", "トオワ", 0.38)
        self.t_pct = at("全部積んだ", "ワズカ", 0.7)
        self.c0 = at("あと") + 0.2
        self.c1 = at("あと", "アト", 0.7) - 0.15
        self.t_more = at("あと", "アト", 0.7)
        self.t_far = at("はるか")
        self.t_far2 = at("はるか", "マダ", 0.6)

    def frame(self, t):
        im = self.base.copy()
        d = ImageDraw.Draw(im, "RGBA")
        text(d, (MX, EY - 46), "月", 44, anchor="ms", stroke=4)
        text(d, (EX, EY - 46), "地球", 44, anchor="ms", stroke=4)
        # the way to the Moon: the opening's pale dots, turning SPACE once its length is said
        u = ramp(t, self.t_dist, 0.5)
        col = tuple(int(c0 + (c1 - c0) * u) for c0, c1 in zip((200, 210, 230), SPACE))
        far = ramp(t, self.t_far2, 0.5)
        for x in np.arange(X0 + 14, MX - RM - 14, 22):
            r = 3 + 1.5 * far * (x > X0 + SEG + 10)
            d.ellipse((x - r, EY - r, x + r, EY + r), fill=col + (220,))
        q = 1 - ramp(t, self.t_q_off - 0.2, 0.4)
        text(d, ((EX + MX) / 2, EY - 40), "？", 190, alpha=q, anchor="ms", stroke=6)
        text(d, ((EX + MX) / 2, EY + 90), f"月までの距離  {MOON_KM:,.0f} km", 52, fill=SPACE, anchor="ms", alpha=u,
             stroke=4)
        # the tower, then its copies
        g = ease((t - self.t_tower) / 0.8)
        copies = 0.0
        if t >= self.c0:
            copies = (N_NEED - 1) * min(1.0, (t - self.c0) / max(0.5, self.c1 - self.c0))
        fade = 1 - ramp(t, self.t_far, 0.6)
        n = int(copies)
        for k in range(1, n + 1):
            xa, xb = X0 + SEG * k, X0 + SEG * (k + 1)
            shade = 1.0 if k % 2 == 0 else 0.78
            c = tuple(int(v * shade) for v in CORAL)
            d.line((xa + 1, EY, xb - 1, EY), fill=c + (int(255 * fade),), width=8)
        if g > 0:
            d.line((X0, EY, X0 + SEG * g, EY), fill=CORAL + (255,), width=8)
            text(d, (X0 - 6, EY + 70), "東京の塔", 44, fill=CORAL, anchor="ls", alpha=g, stroke=4)
            text(d, (X0 - 6, EY + 122), f"{TOWER_KM:,.0f} km", 40, anchor="ls", alpha=g, bold=True, stroke=4)
        a = ramp(t, self.t_pct, 0.3)
        if a > 0:
            k = 0.8 + 0.2 * ease((t - self.t_pct) / 0.3)
            text(d, (X0 - 6, EY + 200), "月までの道のりの", 44, anchor="ls", alpha=a, stroke=4)
            text(d, (X0 - 10, EY + 330), f"{100 * SHARE:.1f} %", int(120 * k), fill=CORAL, anchor="ls", alpha=a,
                 stroke=6)
        # the counter
        a = ramp(t, self.c0 - 0.2, 0.3) * fade
        if a > 0:
            m = 1 + int(copies)
            text(d, (W / 2, 250), "東京の塔", 48, fill=CORAL, anchor="rs", alpha=a, stroke=4)
            text(d, (W / 2 + 24, 270), f"× {m}", 120, anchor="ls", alpha=a, stroke=6)
            b = ramp(t, self.t_more, 0.3)
            text(d, (W / 2, 360), f"あと {N_NEED - 1} 個分", 64, fill=CORAL, anchor="ms", alpha=a * b, stroke=5)
        a = ramp(t, self.t_far2, 0.5)
        text(d, ((X0 + SEG + MX) / 2 + 80, EY - 120), "まだ、はるか遠く", 56, anchor="ms", alpha=a, stroke=5)
        C.subtitles(d, t, CH)
        C.credit_bar(d, C.credits(C.CREDIT_EARTH))
        return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", type=float)
    args = ap.parse_args()
    c = Chapter9()
    print("tower km", TOWER_KM, "share", round(100 * SHARE, 2), "towers to pass the Moon", N_NEED, "seg px", SEG)
    if args.stills:
        print(C.contact_sheet(c.frame, CH, HERE / "out" / "stills.jpg", step=args.stills))
        return
    print(C.render(c.frame, CH, HERE / "candidates" / "ch09.mp4"))


if __name__ == "__main__":
    main()
