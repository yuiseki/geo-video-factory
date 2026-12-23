"""この動画の数え方。全国 8 万の神社のうち、地図に名前が載っている 3 万社を、割合で比べる。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import ImageDraw  # noqa: E402

ch = C.Chapter(1)
jp = C.japan()
COV = {k: float(r["cov_pct"]) for k, r in C.table("coverage_by_pref.csv").items()}
TOP = C.table("pref_top_lineage.csv")
NAMED = C.shrines()["name"] != ""


def grey(v: float) -> tuple:                          # 系統の色と混ざらないように、載り方の濃淡は白の濃さだけで見せる
    v = C.clamp(v)
    return tuple(int(C.lerp(a, b, v)) for a, b in zip((62, 62, 72), (236, 238, 244)))


cov_map = jp.paint({k: grey(v / 160) for k, v in COV.items()})
base, dots = jp.paint(), jp.dots(NAMED, C.WHITE, 1.4, 0)


def intro(t):
    im = C.photo("hikawa", t / ch.at(0, "コンビニ"), focus=(0.5, 0.5))
    C.shade(im, "b", 0.9, 0.95)
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "武蔵一宮 氷川神社 (さいたま市)")
    C.text(d, (72, 560), "全国の神社", 84, kind="serif", stroke=8)
    C.number(d, (72, 860), "80,570", "社", 250, a=C.ramp(t, ch.at(0, "全国")), stroke=8)
    return im


def compare(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "神社は、コンビニより多い")
    C.bars(d, [("神社", 80570, C.WHITE, C.WHITE, -1), ("コンビニ", 56235, C.MUTED, C.SOFT, ch.at(0, "コンビニ") - 0.2)],
           72, 230, 720, 80570, t, bar_h=190, pitch=330, label_w=360, size=76, unit="", num=180)
    return im


def osm(t):
    im = base.copy()
    C.lay(im, dots, C.ramp(t, ch.at(1), 1.0))
    C.shade(im, "l", 0.45)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "地図に名前が載っている神社を数える")
    a = C.ramp(t, ch.at(1, "名前が"))
    C.text(d, (72, 330), "名前が載っている神社", 64, C.SOFT, "serif", a=a, stroke=5)
    C.number(d, (72, 600), "29,277", "社", 200, a=a, stroke=8)
    return im


def bias(t):
    im = cov_map.copy()
    C.shade(im, "l", 0.45)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "地図への載り方には、県ごとの偏りがある")
    for k, (v, s) in enumerate(((1.0, "よく載っている"), (0.45, "半分ほど"), (0.05, "あまり載っていない"))):
        y, a = 230 + k * 96, C.ramp(t, ch.at(2, "県ごと") + 0.25 * k)
        d.rounded_rectangle((72, y, 136, y + 64), 8, fill=C.rgba(grey(v), a), outline=C.rgba(C.LINE, a), width=2)
        C.text(d, (160, y + 32), s, 58, anchor="lm", a=a, stroke=5)
    a = C.ramp(t, ch.at(2, "県どうし"))
    C.text(d, (72, 620), "数ではなく、", 92, kind="serif", a=a, stroke=7)
    C.text(d, (72, 750), "割合で比べる", 112, kind="serif", a=C.ramp(t, ch.at(2, "割合")), stroke=7)
    return im


def method(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "割合がいちばん高い系統が、その県の 1 位")
    t1 = ch.at(3, "県の中")
    for k, (code, name, second) in enumerate(((13, "東京都", 121), (35, "山口県", 17))):
        r, y = TOP[code], 150 + 380 * k
        assert int(r["top2_n"]) == second, r
        den, a = int(r["denom"]), C.ramp(t, ch.at(3) + 0.5 * k)
        C.text(d, (72, y + 158), name, 92, kind="serif", anchor="ls", a=a)
        d.rectangle((72, y + 190, 1848, y + 330), fill=C.rgba(C.LAND, a))
        x, u = 72.0, C.ease((t - t1 - 0.3 * k) / 1.0)
        for key, n in ((r["top1"], int(r["top1_n"])), (r["top2"], second)):
            w = 1776 * n / den * u
            d.rectangle((x, y + 190, x + w, y + 330), fill=C.rgba(C.FILL[key], a))
            if w > 160 and u > 0.95:
                C.text(d, (x + 28, y + 260), C.SHORT.get(key, key), 76, kind="serif", anchor="lm", a=a) if key == r["top1"] else None
            x += w
        C.number(d, (1848, y + 158), r["top1_pct"], "%", 180, C.TEXT[r["top1"]], C.ramp(t, t1 + 0.6 + 0.3 * k), "rs")
    return im


N = C.NENKAN
C.run(ch, [
    (0, intro, f"{N} p.34  |  写真: Nori Norisa / Wikimedia Commons (CC BY 2.0)、切り抜き"),
    (ch.at(0, "コンビニ") - 0.3, compare, f"{N} p.34、日本フランチャイズチェーン協会 コンビニエンスストア統計調査月報 (2026年10月度)"),
    (ch.at(1) - 0.2, osm, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(2) - 0.2, bias, f"{N} p.36  |  {C.OSM}  |  {C.GSI}"),
    (ch.at(3) - 0.2, method, C.OSM),
])
