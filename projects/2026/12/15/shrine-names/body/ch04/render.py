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
    C.title(d, "都道府県ごとに、いちばん多い系統")
    C.legend(d, KEYS, 72, 200, focus="八幡" if t >= ch.at(1) else None)
    return im


TAGS = [(35, "山口県", "24.4%", (-170, -110)), (17, "石川県", "23.7%", (-60, -170)), (36, "徳島県", "17.0%", (120, 120)), (18, "福井県", "14.6%", (-230, -130))]


def ratio(t):
    im = m_west.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "八幡の割合が高い県")
    for code, name, v, off in TAGS:
        C.tag(d, west.center(code), *off, name, v, C.HACHIMAN_T, C.ramp(t, ch.at(2, name)), 38)
    return im


def deity(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "八幡を、名前で数えるか、祭神で数えるか")
    C.bars(d, [("社名が八幡", 7817, C.HACHIMAN, C.HACHIMAN_T, ch.at(3)), ("八幡神をまつる", 13488, C.HACHIMAN, C.HACHIMAN_T, ch.at(4, "八幡神"))],
           72, 250, 960, 13488, t, bar_h=150, pitch=230, label_w=410, size=50)
    a = C.ramp(t, ch.at(5, "1.7倍"))
    C.text(d, (W / 2, 800), "およそ 1.7 倍", 110, C.WHITE, "black", "mm", a)
    return im


def rank(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "まつられている神様で数えた順位")
    C.bars(d, [("1位 八幡神", 13488, C.HACHIMAN, C.HACHIMAN_T, ch.at(6, "1位が")), ("2位 アマテラス", 11315, C.SHINMEI, C.SHINMEI_T, ch.at(6, "2位が")),
               ("3位 スサノオ", 9211, C.MUTED, C.WHITE, ch.at(6, "3位に"))], 72, 200, 980, 13488, t, bar_h=110, pitch=150, label_w=420, size=48)
    x = 492
    for w in ("八坂", "須賀", "八雲", "津島", "祇園"):
        a = C.ramp(t, ch.at(7, w))
        C.panel(d, (x, 690, x + 190, 790), C.MUTED, a)
        C.text(d, (x + 95, 740), w, 58, kind="serif", anchor="mm", a=a)
        x += 212
    C.text(d, (470, 740), "スサノオの社の名前", 38, C.SOFT, anchor="rm", a=C.ramp(t, ch.at(7)))
    return im


def usa(t):
    im = C.photo("usa", (t - ch.at(8)) / (ch.at(9, "平安時代") - ch.at(8)), focus=(0.5, 0.45))
    C.shade(im, "t", 0.42)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "なぜ、八幡は全国に広がったのか")
    C.caption(d, "宇佐神宮 (大分県宇佐市)", x=48, y=850, anchor="la")
    return im


def route(t):
    im = m_plain.copy()
    C.shade(im, "l", 0.3)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "八幡神の勧請")
    p, q = west.xy(*USA), west.xy(*OTOKO)
    a = C.ramp(t, ch.at(9, "京都の男山"))
    C.arrow(d, p, q, C.ease((t - ch.at(9, "京都の男山")) / 1.5), C.HACHIMAN_T, bend=0.22)
    C.tag(d, p, -190, -120, "宇佐神宮", "大分県", C.HACHIMAN_T, 1, 40)
    C.tag(d, q, 30, -250, "石清水八幡宮", "859 年", C.HACHIMAN_T, a, 40)
    return im


def east(t):
    t2 = ch.at(10, "鎌倉の")
    im = m_plain.copy()
    C.shade(im, "l", 0.3)
    im.paste(C.photo("tsurugaoka", C.clamp((t - t2) / 6), (760, 430), focus=(0.55, 0.5)), (72, 170), Image.new("L", (760, 430), int(255 * C.ramp(t, t2))))
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "武士の守護神として、東国へ")
    p, q, r = west.xy(*USA), west.xy(*OTOKO), west.xy(*KAMA)
    C.arrow(d, p, q, 1, C.HACHIMAN_T, bend=0.22)
    C.arrow(d, q, r, C.ease((t - ch.at(10, "武士")) / 1.8), C.HACHIMAN_T, bend=0.22)
    C.tag(d, r, 60, 170, "鶴岡八幡宮", "神奈川県鎌倉市", C.HACHIMAN_T, C.ramp(t, t2), 40)
    C.sticker(im, "bushi_yoroikabuto", 280, 452, 900, C.ramp(t, ch.at(10, "武士")))
    if t > t2:
        C.caption(d, "鶴岡八幡宮", C.ramp(t, t2), x=92, y=530, anchor="la")
    return im


def close(t):
    im = m_west.copy()
    C.shade(im, "l", 0.3)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "西日本と北陸に残る、八幡の帯")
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
