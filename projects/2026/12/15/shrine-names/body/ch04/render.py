"""西日本と北陸を青く塗る八幡。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import W, Image, ImageDraw  # noqa: E402

ch = C.Chapter(4)
jp = C.japan()
col = C.top_colors()
KEYS = ["稲荷", "八幡", "天神 (天満)", "神明 (伊勢)", "諏訪", "鹿島・香取", "三島・大山祇", "御嶽"]
BLUE = [k for k, c in col.items() if c == C.HACHIMAN]
m_all, m_blue = jp.paint(col), jp.paint(col, BLUE)
west = C.Map(lon0=122.6, lat1=39.2, k=112)
m_west = west.paint(col, BLUE)
m_plain = west.paint()
USA, OTOKO, KAMA = (33.523, 131.377), (34.880, 135.700), (35.326, 139.556)


def overview(t):
    im = C.steps(t, [(0, m_all), (ch.at(1), m_blue)])
    C.shade(im, "l", 0.4)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "都道府県ごとに、いちばん多い系統", size=72)
    C.legend(d, KEYS, 72, 180, pitch=88, focus="八幡" if t >= ch.at(1) else None)
    return im


TAGS = [(35, "山口県", "24.4", (-20, -190)), (17, "石川県", "23.7", (120, -170)), (36, "徳島県", "17.0", (200, 160)), (18, "福井県", "14.6", (-190, -130))]


def ratio(t):
    im = m_west.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "八幡の割合が高い県", size=72)
    for code, name, v, off in TAGS:
        C.tag(d, west.center(code), *off, name, "", C.HACHIMAN_T, C.ramp(t, ch.at(2, name)), 60)
    C.feature(d, [(ch.at(2, name), name, v, C.HACHIMAN_T) for _, name, v, _ in TAGS], t, y=170)
    return im


def deity(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "八幡を、名前で数えるか、祭神で数えるか")
    C.bars(d, [("社名が八幡", 7817, C.HACHIMAN, C.HACHIMAN_T, ch.at(3)), ("八幡神をまつる", 13488, C.HACHIMAN, C.HACHIMAN_T, ch.at(4, "八幡神"))],
           72, 170, 570, 13488, t, bar_h=160, pitch=250, label_w=500, size=64, num=180, ghosts=["社名が八幡", "八幡神をまつる"])
    a = C.ramp(t, ch.at(5, "1.7倍"))
    C.number(d, (W / 2, 850), "1.7", "倍", 200, C.WHITE, a, "ms", pre="およそ")
    return im


def rank(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "まつられている神様で数えた順位")
    C.bars(d, [("1位 八幡神", 13488, C.HACHIMAN, C.HACHIMAN_T, ch.at(6, "1位が")), ("2位 アマテラス", 11315, C.SHINMEI, C.SHINMEI_T, ch.at(6, "2位が")),
               ("3位 スサノオ", 9211, C.MUTED, C.WHITE, ch.at(6, "3位に"))], 72, 160, 540, 13488, t, bar_h=124, pitch=176, label_w=510, size=64, ghosts=["1位", "2位", "3位"])
    x = 640
    for w in ("八坂", "須賀", "八雲", "津島", "祇園"):
        a = C.ramp(t, ch.at(7, w))
        C.panel(d, (x, 740, x + 214, 876), C.MUTED, a)
        C.text(d, (x + 107, 808), w, 88, kind="serif", anchor="mm", a=a)
        x += 236
    C.text(d, (610, 808), "スサノオの社の名前", 56, C.SOFT, anchor="rm", a=C.ramp(t, ch.at(7)))
    return im


def usa(t):
    im = C.photo("usa", (t - ch.at(8)) / (ch.at(9, "平安時代") - ch.at(8)), focus=(0.5, 0.45))
    C.shade(im, "t", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "なぜ、八幡は全国に広がったのか", size=88)
    C.caption(d, "宇佐神宮 (大分県宇佐市)", x=48, y=832, anchor="la")
    return im


def route(t):
    im = m_plain.copy()
    C.shade(im, "l", 0.3)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "八幡神の勧請", size=72)
    p, q = west.xy(*USA), west.xy(*OTOKO)
    a = C.ramp(t, ch.at(9, "京都の男山"))
    C.arrow(d, p, q, C.ease((t - ch.at(9, "京都の男山")) / 1.5), C.HACHIMAN_T, bend=0.22)
    C.tag(d, p, -260, -130, "宇佐神宮", "大分県", C.HACHIMAN_T, 1, 64)
    C.number(d, (72, 340), "859", "年", 200, C.WHITE, C.ramp(t, ch.at(9, "859年")), stroke=7)
    C.tag(d, q, 60, -260, "石清水八幡宮", "京都府", C.HACHIMAN_T, a, 64)
    return im


def east(t):
    t2 = ch.at(10, "鎌倉の")
    im = m_plain.copy()
    C.shade(im, "l", 0.3)
    im.paste(C.photo("tsurugaoka", C.clamp((t - t2) / 6), (760, 430), focus=(0.55, 0.5)), (72, 170), Image.new("L", (760, 430), int(255 * C.ramp(t, t2))))
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "武士の守護神として、東国へ", size=72)
    p, q, r = west.xy(*USA), west.xy(*OTOKO), west.xy(*KAMA)
    C.arrow(d, p, q, 1, C.HACHIMAN_T, bend=0.22)
    C.arrow(d, q, r, C.ease((t - ch.at(10, "武士")) / 1.8), C.HACHIMAN_T, bend=0.22)
    g = 1 - C.ramp(t, t2 - 0.4)
    C.tag(d, p, -260, -130, "宇佐神宮", "大分県", C.HACHIMAN_T, g, 64)
    C.tag(d, q, 60, -260, "石清水八幡宮", "都の守り神", C.HACHIMAN_T, 1, 64)
    C.tag(d, r, 40, 230, "鶴岡八幡宮", "鎌倉市", C.HACHIMAN_T, C.ramp(t, t2), 64)
    C.sticker(im, "bushi_yoroikabuto", 280, 452, 900, C.ramp(t, ch.at(10, "武士")))
    return im


def close(t):
    im = m_west.copy()
    C.shade(im, "l", 0.3)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "西日本と北陸に残る、八幡の帯", size=72)
    p, q, r = west.xy(*USA), west.xy(*OTOKO), west.xy(*KAMA)
    C.arrow(d, p, q, C.ease((t - ch.at(11, "宇佐")) / 1.0), C.WHITE, bend=0.22)
    C.arrow(d, q, r, C.ease((t - ch.at(11, "武士")) / 1.0), C.WHITE, bend=0.22)
    return im


C.run(ch, [
    (0, overview, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(2) - 0.2, ratio, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(3) - 0.2, deity, C.YATA),
    (ch.at(6) - 0.2, rank, C.YATA),
    (ch.at(8) - 0.2, usa, "宇佐神宮 公式サイト  |  写真: z tanuki / Wikimedia Commons (CC BY 3.0)、切り抜き"),
    (ch.at(9, "平安時代") - 0.2, route, f"石清水八幡宮 公式サイト  |  {C.GSI}"),
    (ch.at(10) - 0.2, east, f"石清水八幡宮 公式サイト、観光庁 多言語解説文「由比若宮(元八幡)」  |  {C.GSI}  |  写真: baggio4ever / Wikimedia Commons (CC BY 3.0)、切り抜き  |  イラスト: いらすとや"),
    (ch.at(11) - 0.2, close, f"{C.OSM}  |  {C.GSI}"),
])
