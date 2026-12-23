"""江戸の「聞こえる範囲」。"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

CHUO = "石町時の鐘: 東京都中央区「銅鐘 石町時の鐘」"


def towns(cx, cy, step=30):
    """410 の町を、鐘に近い順に並べた升目 (町の数だけが正しく、並びは模式)。"""
    pts = [(cx + i * step, cy + j * step) for i in range(-20, 21) for j in range(-13, 14)]
    pts = [p for p in pts if math.hypot(p[0] - cx, p[1] - cy) > 74]
    return sorted(pts, key=lambda p: math.hypot((p[0] - cx) / 1.35, p[1] - cy))[:410]


def build(ch):
    bg = paper_bg()
    CX, CY = 1370, 440
    TOWNS = towns(CX, CY)

    def edo(c, t):
        c.photo("nihonbashi_snow", t, 0, ch.cut(1), focus=(0.5, 0.62), zoom=(1.0, 1.06), dark=0.72)
        c.shade("t", 620, 0.88)
        c.text(90, 60, "江戸の東京では、", 84, WHITE, "serif", "la", ramp(t, 0.3), 5)
        c.text(90, 190, "鐘の音が届く範囲が", 120, WHITE, "serif", "la", ramp(t, ch.at(0, "鐘の音")), 6)
        c.text(90, 350, "街の区切りだった", 120, INDOOR, "serif", "la", ramp(t, ch.at(0, "街の区切り")), 6)

    def fee(c, t):
        c.bg(bg)
        t0, t1, t2 = ch.at(1, "石町時の鐘"), ch.at(1, "音が届く"), ch.at(1, "集められ")
        n = int(410 * grow(t, t1, 2.4))
        for i, (x, y) in enumerate(TOWNS):
            c.rect(x - 11, y - 11, x + 11, y + 11, BELL if i < n else CARD, 1)
        c.bell(CX, CY + 62, 118, INDOOR)
        c.heading("石町時の鐘", 90, 50, 120, ramp(t, t0))
        c.text(94, 220, "こくちょう ときのかね", 60, SILVER, alpha=ramp(t, t0))
        if t > t1:
            c.text(94, 350, "鐘の音が届いた町", 72, WHITE, alpha=ramp(t, t1))
            c.number(86, 660, str(n), "町", 260, BELL)
        c.text(94, 740, "この町から、鐘の維持費を集めた", 56, WHITE, alpha=ramp(t, t2))
        c.note("四角1つが、町1つ。並びは模式", CX, 850, anchor="mm")

    return [(0, edo, photo_credit("nihonbashi_snow")), (ch.cut(1), fee, CHUO)]


if __name__ == "__main__":
    run(1, build)
