"""地域に根を張る系統と、宗像神の意外な 1 位。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import Image, ImageDraw  # noqa: E402

ch = C.Chapter(9)
jp = C.japan()
col = C.top_colors()
W2 = (206, 208, 220)                                  # 2 位の系統は色を持たないので白で示す
m_all, m_ib, m_eh = jp.paint(col), jp.paint(col, [8]), jp.paint(col, [38])
SEC = {17: W2, 18: W2, 28: W2, 4: W2, 33: W2}
m_sec = jp.paint({**col, **SEC}, SEC)
TWO = {24: W2, 34: W2, 40: W2}
m_two = jp.paint(TWO, TWO)
FIRST = [(8, "茨城県", "鹿島・香取 14.0%", C.KATORI, (170, -110), 1, "茨城県"), (38, "愛媛県", "三島・大山祇 10.0%", C.MISHIMA_T, (60, 170), 2, "愛媛県")]
SECOND = [([17, 18], "石川県と福井県", "白山 10% 前後", (-190, -170), "石川県"), ([28], "兵庫県", "大歳 7.4%", (-250, -70), "兵庫県"),
          ([4], "宮城県", "熊野 8.0%", (190, 10), "宮城県"), ([33], "岡山県", "荒神 8.5%", (-70, 210), "岡山県")]


def inset(im, t, key, label, t0, t1, zoom=1.0, focus=(0.5, 0.5)):
    a = min(C.ramp(t, t0), 1 - C.ramp(t, t1, 0.3))
    if a > 0.01:
        im.paste(C.photo(key, C.clamp((t - t0) / 8), (690, 440), focus, zoom, zoom * 1.07), (72, 420), Image.new("L", (690, 440), int(255 * a)))
        C.caption(ImageDraw.Draw(im, "RGBA"), label, a, x=88, y=436, anchor="la")


def first(t):
    im = C.steps(t, [(0, m_all), (ch.at(1, "茨城県"), m_ib), (ch.at(2), m_eh)])
    C.shade(im, "l", 0.36)
    inset(im, t, "oyamazumi", "大山祇神社 (愛媛県今治市)", ch.at(2, "大山祇"), 1e9, 1.7, (0.5, 0.2))
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "特定の地域に根を張る神様")
    for code, name, v, ink, off, ln, w in FIRST:
        C.tag(d, jp.center(code), *off, name, v, ink, C.ramp(t, ch.at(ln, w)), 36)
    if t >= ch.at(1, "茨城県"):
        C.text(d, (72, 180), "県内で 1 位", 60, kind="serif", stroke=5)
        C.counter(d, 2 if t >= ch.at(2) else 1, 2)
    return im


def second(t):
    im = C.steps(t, [(0, m_all), (ch.at(3, "2位"), m_sec)])
    C.shade(im, "l", 0.36)
    inset(im, t, "hakusan", "白山比咩神社 (石川県白山市)", ch.at(4), ch.at(4, "兵庫県"))
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "2 位まで見ると現れる、土地の顔")
    C.text(d, (72, 180), "県内で 2 位", 60, kind="serif", stroke=5, a=C.ramp(t, ch.at(3, "2位")))
    n = 0
    for codes, name, v, off, w in SECOND:
        t0 = ch.at(4, w)
        n += t >= t0
        pts = [jp.center(c) for c in codes]
        C.tag(d, (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)), *off, name, v, C.WHITE, C.ramp(t, t0), 36)
    if n:
        C.counter(d, n, len(SECOND))
    return im


def quiz(t):
    im = jp.paint().copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "宗像の神様をまつる神社が、いちばん多い県は？")
    a = C.ramp(t, ch.at(7))
    C.tag(d, jp.xy(33.831, 130.514), -190, -150, "宗像大社", "福岡県", C.WHITE, a, 44)
    return im


def ranks(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "宗像の神様をまつる神社、全国 3,532 社")
    t1, t2 = ch.at(9, "三重県"), ch.at(8, "福岡県")
    C.bars(d, [("1位 三重県", 296, C.WHITE, C.WHITE, t1), ("6位 福岡県", 141, C.MUTED, C.SOFT, t2)], 72, 240, 900, 296, t, bar_h=160, pitch=280, label_w=360, size=58)
    C.text(d, (432, 414), "県内の神社の 35.7%", 48, C.SOFT, "serif", a=C.ramp(t, ch.at(9, "35.7")))
    C.text(d, (432, 694), "県内の神社の 4.2%", 48, C.SOFT, "serif", a=C.ramp(t, ch.at(8, "4.2")))
    return im


def ranks2(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "八王子信仰の社を除いて数え直した、2,925 社")
    t1 = ch.at(11, "1位は")
    rows = [("1位 広島県", 240, t1), ("2位 山口県", 162, t1 + 0.8), ("3位 愛媛県", 142, t1 + 1.1), ("4位 三重県", 134, t1 + 1.4), ("5位 福岡県", 124, ch.at(11, "福岡県"))]
    C.bars(d, [(n, v, C.WHITE if k in (0, 4) else C.MUTED, C.WHITE if k in (0, 4) else C.SOFT, a) for k, (n, v, a) in enumerate(rows)],
           72, 270, 900, 240, t, bar_h=90, pitch=122, label_w=360, size=52)
    C.text(d, (72, 160), "三重県などに多い八王子信仰の社は、もとは別の神様の社 (矢田浩の分析)", 40, C.SOFT, a=C.ramp(t, ch.at(10, "三重県")))
    return im


def close(t):
    im = m_two.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "総本宮の地元が、いちばんとは限らない")
    C.tag(d, jp.xy(33.831, 130.514), -190, -150, "福岡県  宗像大社", "1 位ではない", C.WHITE, 1, 42)
    C.tag(d, jp.center(24), 250, 150, "三重県", "296 社で 1 位", C.WHITE, 1, 42)
    C.tag(d, jp.center(34), -210, 230, "広島県 (八王子信仰を除く)", "240 社で 1 位", C.WHITE, 1, 42)
    return im


C.run(ch, [
    (0, first, f"{C.OSM}  |  {C.GSI}  |  写真: Junichi Nishimura / Wikimedia Commons (CC BY 2.0)、切り抜き"),
    (ch.at(3) - 0.2, second, f"{C.OSM}  |  {C.GSI}  |  写真: Saigen Jiro / Wikimedia Commons (パブリックドメイン)"),
    (ch.at(5) - 0.2, quiz, f"矢田浩 (2016)『むなかた電子博物館紀要』第 7 号  |  {C.GSI}"),
    (ch.at(8, "福岡県") - 0.2, ranks, "矢田浩 (2016)『むなかた電子博物館紀要』第 7 号"),
    (ch.at(10) - 0.2, ranks2, "矢田浩 (2016)『むなかた電子博物館紀要』第 7 号 表3、p.206"),
    (ch.at(12) - 0.2, close, f"矢田浩 (2016)『むなかた電子博物館紀要』第 7 号  |  {C.GSI}"),
])
