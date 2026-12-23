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
CITIES = [("札幌", "稲荷", 43.06, 141.35, (-230, 0)), ("東京", "稲荷", 35.68, 139.76, (180, 190)), ("京都", "稲荷", 35.01, 135.77, (-90, 210)),
          ("仙台", "八幡", 38.27, 140.87, (230, 0)), ("広島", "八幡", 34.39, 132.46, (-110, -170)), ("新潟", "諏訪", 37.90, 139.04, (-220, -130)),
          ("名古屋", "神明 (伊勢)", 35.18, 136.91, (60, 210)), ("福岡", "天神 (天満)", 33.59, 130.40, (-180, 80))]


def few(t):
    im = m_kin.copy()
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "三重県と和歌山県の神社", size=72)
    a, b = C.ramp(t, ch.at(1)), C.ramp(t, ch.at(1, "熊野"))
    C.tag(d, kinki.xy(*ISE), 250, 60, "伊勢神宮", "三重県", C.WHITE, a, 60)
    C.tag(d, kinki.xy(*KUM), 280, 60, "熊野三山", "和歌山県", C.WHITE, b, 60)
    for y, name, n, note, w in ((150, "三重県", "851", "少ないほうから 9 番目", "全国で少ない"), (530, "和歌山県", "442", "沖縄県を除けば全国最少", "沖縄")):
        C.text(d, (72, y), name, 72, kind="serif", a=C.ramp(t, ch.at(2, name)), stroke=6)
        C.number(d, (72, y + 240), n, "社", 180, a=C.ramp(t, ch.at(2, n)), stroke=7)
        C.text(d, (72, y + 280), note, 60, C.SOFT, a=C.ramp(t, ch.at(2, w)), stroke=5)
    return im


COLS = [("明治の初め", 18.0, "", "18", "万余り", 5, "18万"), ("1906 年", 19.0, "約", "19", "万", 7, "1906年"), ("1916 年", 11.0, "", "11", "万台", 7, "1916年")]


def merger(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "明治の神社合祀: 全国の神社の数", size=72)
    d.line((72, 810, 1330, 810), fill=C.rgba(C.LINE, 1), width=3)
    for k, (name, v, pre, num, unit, ln, w) in enumerate(COLS):
        t0, x = ch.at(ln, w), 110 + k * 420
        a, h = C.ramp(t, t0), 460 * v / 19 * C.ease((t - t0) / 1.0)
        C.hidden(d, (x, 470, x + 340, 810), 1 - 2 * a)      # 数を言うまでは、同じ高さの伏せた棒と年代だけを見せる
        C.text(d, (x + 170, 824), name, 64, C.SOFT, "serif", "ma", 1 - 2 * a)
        d.rectangle((x, 810 - h, x + 340, 810), fill=C.rgba(C.WHITE if k < 2 else C.MUTED, a))
        C.number(d, (x + 170, 810 - h - 20), num, unit, 160, C.WHITE, a, "ms", pre=pre)
        C.text(d, (x + 170, 824), name, 64, C.SOFT, "serif", "ma", a)
    a = C.ramp(t, ch.at(6))
    C.panel(d, (1370, 230, 1868, 700), C.LINE, a)
    C.text(d, (1619, 262), "南方熊楠の", 60, C.SOFT, "serif", "ma", a)
    C.text(d, (1619, 342), "意見書より", 60, C.SOFT, "serif", "ma", a)
    b = C.ramp(t, ch.at(6, "一町村に"))
    C.text(d, (1619, 510), "「一町村に一社を", 58, kind="serif", anchor="mm", a=b)
    C.text(d, (1619, 610), "標準とせり」", 58, kind="serif", anchor="mm", a=b)
    return im


def reduce(t):
    """合祀の前と後を、1 県ずつ見せる。最後に、いまの数を 2 県並べる。"""
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    if t >= ch.at(10) - 0.1:
        C.title(d, "いまの神社の数 (宗教年鑑)", size=72)
        for x, name, n in ((480, "三重県", "851"), (1440, "和歌山県", "442")):
            a = C.ramp(t, ch.at(10, n) - 0.3)
            C.text(d, (x, 260), name, 110, kind="serif", anchor="ma", a=a)
            C.number(d, (x, 690), n, "社", 280, a=a, anchor="ms")
        return im
    k = t >= ch.at(9, "和歌山県")
    name, before, after = (("三重県", 6489, 942), ("和歌山県", 3700, 600))[k]
    t0, tb, ta = ch.at(9, name), ch.at(9, "3700" if k else "5547"), ch.at(9, "600社" if k else "942")
    C.title(d, f"南方熊楠の意見書が記した、{name}の神社", size=72)
    a, cut = C.ramp(t, t0), C.lerp(before, after, C.ease((t - ta) / 1.4))
    for i in range(before // 10):                    # 1 マスが 10 社
        r, c = i % 18, i // 18
        x, y = 72 + c * 28, 160 + r * 36
        d.rectangle((x, y, x + 21, y + 29), fill=C.rgba(C.WHITE if i * 10 < cut else (62, 62, 74), a))
    C.text(d, (72, 826), "1 マスが 10 社", 56, C.SOFT)
    C.text(d, (1190, 160), "合祀の前" if k else "減らした数", 64, C.SOFT, a=C.ramp(t, tb))
    C.number(d, (1190, 400), "3,700" if k else "5,547", "社", 180, C.MUTED, C.ramp(t, tb))
    C.text(d, (1190, 480), "残った数", 64, C.SOFT, a=C.ramp(t, ta))
    C.number(d, (1190, 760), str(after), "社", 240, C.WHITE, C.ramp(t, ta))
    if not k:
        C.text(d, (1190, 806), "元の 7 分の 1", 80, C.WHITE, "serif", a=C.ramp(t, ch.at(9, "元の")))
    return im


def region(t):
    im = m_kin.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "合祀がとくに徹底された 2 つの県", size=72)
    C.tag(d, kinki.center(24), 0, 0, "三重県", "", C.WHITE, C.ramp(t, ch.at(8, "三重県")), 84)
    C.tag(d, kinki.center(30), 0, 60, "和歌山県", "", C.WHITE, C.ramp(t, ch.at(8, "和歌山県")), 84)
    return im


def minakata(t):
    t0 = ch.at(9)
    im = C.photo("minakata", (t - t0) / 6, focus=(0.55, 0.3))
    C.shade(im, "b", 0.55, 0.92)
    d = ImageDraw.Draw(im, "RGBA")
    C.caption(d, "南方熊楠と小畔四郎 (1920 年)", x=48, anchor="la")
    C.text(d, (72, 850), "合祀に反対した博物学者、南方熊楠", 92, kind="serif", anchor="ls", a=C.ramp(t, t0 + 0.4), stroke=6)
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
            C.tag(d, jp.xy(la, lo), *off, name, "？", C.MUTED, C.ramp(t, ch.at(11)), 56)
        else:
            n += 1
            C.tag(d, jp.xy(la, lo), *off, name, short, C.TEXT[key], 1 if not hold or name in ("札幌", "東京") else 0.35, 56)
    if n:
        C.counter(d, n, len(CITIES))
    if hold:
        C.text(d, (72, 230), "大きな社に絞ると", 64, C.SOFT, a=C.ramp(t, ch.at(13)), stroke=5)
        C.text(d, (72, 330), "北海道は八幡", 84, C.HACHIMAN_T, "serif", a=C.ramp(t, ch.at(13, "札幌")), stroke=6)
        C.text(d, (72, 450), "東京都は稲荷", 84, C.INARI_T, "serif", a=C.ramp(t, ch.at(13, "東京")), stroke=6)
    return im


def hatsumode(t):
    t0 = ch.at(14)
    im = C.photo("inari_street1", (t - t0) / (ch.at(15) - t0), focus=(0.5, 0.45))
    C.shade(im, "l", 0.66, 0.95)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 170), "初詣で、神社の名前を", 88, kind="serif", stroke=6)
    C.text(d, (72, 290), "少しだけ気にしてみる", 88, kind="serif", stroke=6)
    for k, (s, w) in enumerate((("小さな祠か", "祠なのか"), ("境内のある社か", "境内の"), ("どの川のほとりか", "どの川"))):
        C.text(d, (72, 480 + 124 * k), s, 80, C.SOFT, "serif", a=C.ramp(t, ch.at(14, w)), stroke=6)
    C.caption(d, "感応稲荷神社 (東京都台東区西浅草)")
    C.sticker(im, "hatsumoude_couple", 460, 1610, 890)
    return im


def end(t):
    im = m_all.copy()
    C.shade(im, "l", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.text(d, (72, 180), C.SERIES, 92, kind="serif", stroke=6)
    C.text(d, (72, 320), "地図とデータに潜む異変を探す", 60, C.SOFT, "serif", stroke=5)
    C.text(d, (72, 470), "チャンネル登録と高評価", 76, kind="serif", a=C.ramp(t, ch.at(15, "チャンネル登録")), stroke=5)
    C.text(d, (72, 610), "コメントで教えてください", 60, C.SOFT, a=C.ramp(t, ch.at(16)), stroke=5)
    C.text(d, (72, 690), "地元の神社は、何系が多い？", 62, kind="serif", a=C.ramp(t, ch.at(16)), stroke=5)
    C.text(d, (72, 800), "次に調べてほしい異変", 72, kind="serif", a=C.ramp(t, ch.at(16, "次に")), stroke=5)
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
