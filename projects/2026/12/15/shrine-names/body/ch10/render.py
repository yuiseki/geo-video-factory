"""明治の神社合祀と、8 つの都市の答え合わせ。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import W, ImageDraw  # noqa: E402

ch = C.Chapter(10)
jp = C.japan()
col = C.top_colors()
W2 = (206, 208, 220)
kinki = C.Map(lon0=130.9, lat1=36.1, k=300)
m_kin = kinki.paint({24: W2, 30: W2}, [24, 30])
m_plain, m_all = jp.paint(), jp.paint(col)
ISE, KUM = (34.4551, 136.7258), (33.8406, 135.7736)
CITIES = [("札幌", "稲荷", 43.06, 141.35, (-180, -20)), ("東京", "稲荷", 35.68, 139.76, (200, 90)), ("京都", "稲荷", 35.01, 135.77, (-130, -120)),
          ("仙台", "八幡", 38.27, 140.87, (180, 0)), ("広島", "八幡", 34.39, 132.46, (-150, -150)), ("新潟", "諏訪", 37.90, 139.04, (-190, -70)),
          ("名古屋", "神明 (伊勢)", 35.18, 136.91, (70, 190)), ("福岡", "天神 (天満)", 33.59, 130.40, (-150, 130))]


def few(t):
    im = m_kin.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "三重県と和歌山県の神社")
    a, b = C.ramp(t, ch.at(1)), C.ramp(t, ch.at(1, "熊野"))
    C.tag(d, kinki.xy(*ISE), 230, 60, "伊勢神宮", "三重県", C.WHITE, a, 42)
    C.tag(d, kinki.xy(*KUM), -300, 60, "熊野三山", "和歌山県", C.WHITE, b, 42)
    C.text(d, (72, 170), "三重県", 50, kind="serif", a=C.ramp(t, ch.at(2, "三重県")), stroke=5)
    C.number(d, (72, 372), "851", "社", 120, a=C.ramp(t, ch.at(2, "851")), stroke=6)
    C.text(d, (72, 392), "少ないほうから 9 番目", 36, C.SOFT, a=C.ramp(t, ch.at(2, "全国で少ない")), stroke=5)
    C.text(d, (72, 480), "和歌山県", 50, kind="serif", a=C.ramp(t, ch.at(2, "和歌山県")), stroke=5)
    C.number(d, (72, 682), "442", "社", 120, a=C.ramp(t, ch.at(2, "442")), stroke=6)
    C.text(d, (72, 702), "沖縄県を除けば全国最少", 36, C.SOFT, a=C.ramp(t, ch.at(2, "沖縄")), stroke=5)
    return im


COLS = [("明治の初め", 18.0, "18 万余り", 5, "18万"), ("1906 年", 19.0, "約 19 万", 7, "1906年"), ("1916 年", 11.0, "11 万台", 7, "1916年")]


def merger(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "明治の神社合祀: 全国の神社の数")
    d.line((72, 800, 1330, 800), fill=C.rgba(C.LINE, 1), width=3)
    for k, (name, v, label, ln, w) in enumerate(COLS):
        t0, x = ch.at(ln, w), 130 + k * 420
        a, h = C.ramp(t, t0), 500 * v / 19 * C.ease((t - t0) / 1.0)
        d.rectangle((x, 800 - h, x + 280, 800), fill=C.rgba(C.WHITE if k < 2 else C.MUTED, a))
        C.text(d, (x + 140, 800 - h - 16), label, 64, C.WHITE, "black", "ms", a)
        C.text(d, (x + 140, 816), name, 44, C.SOFT, "serif", "ma", a)
    a = C.ramp(t, ch.at(6))
    C.panel(d, (1370, 260, 1850, 640), C.LINE, a)
    C.text(d, (1610, 300), "南方熊楠の意見書より", 40, C.SOFT, "serif", "ma", a)
    b = C.ramp(t, ch.at(6, "一町村に"))
    C.text(d, (1610, 450), "「一町村に一社を", 52, kind="serif", anchor="mm", a=b)
    C.text(d, (1610, 540), "標準とせり」", 52, kind="serif", anchor="mm", a=b)
    return im


def reduce(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "南方熊楠の意見書が記した、神社の減り方")
    for x0, name, before, after, wb, wa, now, wn in ((72, "三重県", 6489, 942, "三重県", "942", 851, "851"), (1010, "和歌山県", 3700, 600, "和歌山県", "600", 442, "442")):
        t0, gone = ch.at(9, wb), C.ease((t - ch.at(9, wa)) / 1.4)
        a = C.ramp(t, t0)
        if a <= 0.01:
            continue
        C.text(d, (x0, 170), name, 56, kind="serif", a=a)
        cut = C.lerp(before, after, gone)
        for i in range(before // 10):                # 1 マスが 10 社
            r, c = i % 18, i // 18
            x, y = x0 + c * 22.4, 260 + r * 25
            d.rectangle((x, y, x + 17, y + 20), fill=C.rgba(C.WHITE if i * 10 < cut else (62, 62, 74), a))
        C.number(d, (x0, 830), f"{before - 942 if name == '三重県' else before:,}", "社を減らす" if name == "三重県" else "社", 72, C.MUTED, a)
        C.number(d, (x0 + 480, 830), f"→ {after}", "社", 84, C.WHITE, C.ramp(t, ch.at(9, wa)))
        C.text(d, (x0 + 800, 196), f"いま {now} 社", 44, C.WHITE, "black", "rm", C.ramp(t, ch.at(10, wn)))
    C.text(d, (W - 72, 232), "1 マスが 10 社", 28, C.SOFT, anchor="ra")
    return im


def region(t):
    im = m_kin.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "合祀がとくに徹底された 2 つの県")
    C.tag(d, kinki.center(24), 0, 0, "三重県", "", C.WHITE, C.ramp(t, ch.at(8, "三重県")), 50)
    C.tag(d, kinki.center(30), 0, 0, "和歌山県", "", C.WHITE, C.ramp(t, ch.at(8, "和歌山県")), 50)
    return im


def minakata(t):
    t0 = ch.at(9)
    im = C.photo("minakata", (t - t0) / 6, focus=(0.55, 0.3))
    C.shade(im, "b", 0.55, 0.92)
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "南方熊楠と小畔四郎 (大正 9 年、1920 年)")
    C.text(d, (72, 850), "合祀に反対した博物学者、南方熊楠", 76, kind="serif", anchor="ls", a=C.ramp(t, t0 + 0.4), stroke=6)
    return im


def cities(t):
    im = C.steps(t, [(0, m_plain), (ch.at(12, "札幌"), m_all)], 1.0)
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "8 つの都市がある都道府県の 1 位")
    n, hold = 0, t >= ch.at(13)
    for name, key, la, lo, off in CITIES:
        t0, short = ch.at(12, name), C.SHORT.get(key, key)
        if t < t0:
            C.tag(d, jp.xy(la, lo), *off, name, "?系", C.MUTED, C.ramp(t, ch.at(11)), 36)
        else:
            n += 1
            C.tag(d, jp.xy(la, lo), *off, name, short, C.TEXT[key], 1 if not hold or name in ("札幌", "東京") else 0.35, 36)
    if n:
        C.counter(d, n, len(CITIES))
    if hold:
        C.text(d, (72, 230), "大きな社に絞ると", 44, C.SOFT, a=C.ramp(t, ch.at(13)), stroke=5)
        C.text(d, (72, 310), "北海道は八幡", 76, C.HACHIMAN_T, "serif", a=C.ramp(t, ch.at(13, "札幌")), stroke=6)
        C.text(d, (72, 430), "東京都は稲荷のまま", 76, C.INARI_T, "serif", a=C.ramp(t, ch.at(13, "東京")), stroke=6)
    return im


def hatsumode(t):
    t0 = ch.at(14)
    im = C.photo("inari_street1", (t - t0) / (ch.at(15) - t0), focus=(0.5, 0.45))
    C.shade(im, "l", 0.66, 0.95)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 200), "初詣で、神社の名前を", 76, kind="serif", stroke=6)
    C.text(d, (72, 300), "少しだけ気にしてみる", 76, kind="serif", stroke=6)
    for k, (s, w) in enumerate((("小さな祠か", "祠なのか"), ("境内のある社か", "境内の"), ("どの川のほとりか", "どの川"))):
        C.text(d, (72, 480 + 110 * k), s, 62, C.SOFT, "serif", a=C.ramp(t, ch.at(14, w)), stroke=6)
    C.caption(d, "感応稲荷神社 (東京都台東区西浅草)")
    C.sticker(im, "hatsumoude_couple", 460, 1610, 890)
    return im


def end(t):
    im = m_all.copy()
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 180), C.SERIES, 92, kind="serif", stroke=6)
    C.text(d, (72, 320), "地図とデータに潜む異変を探す", 46, C.SOFT, "serif", stroke=5)
    C.text(d, (72, 470), "チャンネル登録と高評価", 58, kind="serif", a=C.ramp(t, ch.at(15, "チャンネル登録")), stroke=5)
    C.text(d, (72, 610), "コメントで教えてください", 44, C.SOFT, a=C.ramp(t, ch.at(16)), stroke=5)
    C.text(d, (72, 680), "地元の神社は、何系が多い？", 58, kind="serif", a=C.ramp(t, ch.at(16)), stroke=5)
    C.text(d, (72, 770), "次に調べてほしい、地理の異変", 58, kind="serif", a=C.ramp(t, ch.at(16, "次に")), stroke=5)
    return im


C.run(ch, [
    (0, few, f"{C.NENKAN} p.36  |  {C.GSI}"),
    (ch.at(4) - 0.2, merger, f"{C.NENKAN} 本文、芳賀直哉「南方熊楠と神社合祀 (上)」(静岡大学)、南方熊楠「神社合祀に関する意見」"),
    (ch.at(8) - 0.2, region, f"南方熊楠「神社合祀に関する意見」  |  {C.GSI}"),
    (ch.at(9) - 0.2, minakata, "写真: 『南方随筆』(1943 年) 口絵、国立国会図書館デジタルコレクション / Wikimedia Commons (パブリックドメイン)、切り抜き"),
    (ch.at(9, "三重県") - 0.2, reduce, f"南方熊楠「神社合祀に関する意見」(青空文庫)  |  {C.NENKAN} p.36"),
    (ch.at(11) - 0.2, cities, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(14) - 0.2, hatsumode, "写真: Higa4 / Wikimedia Commons (CC0)  |  イラスト: いらすとや"),
    (ch.at(15) - 0.2, end, f"{C.OSM}  |  {C.GSI}"),
])
