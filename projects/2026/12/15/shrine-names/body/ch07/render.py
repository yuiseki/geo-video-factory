"""長野より新潟で高い諏訪。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import common as C  # noqa: E402
from common import W, ImageDraw  # noqa: E402

ch = C.Chapter(7)
col = C.top_colors()
chubu = C.Map(lon0=131.7, lat1=39.0, k=178)
THREE = [20, 19, 15]
m_all, m_three, m_nagano, m_niigata = chubu.paint(col), chubu.paint(col, THREE), chubu.paint(col, [20]), chubu.paint(col, [15])


def region(t):
    im = C.steps(t, [(0, m_all), (ch.at(0, "長野県"), m_three), (ch.at(1), m_nagano), (ch.at(2), m_three)])
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "諏訪がいちばん多い県")
    k = 1 - C.ramp(t, ch.at(1))
    for code, name, off in ((20, "長野県", (-250, -20)), (19, "山梨県", (220, 40)), (15, "新潟県", (190, -100))):
        C.tag(d, chubu.center(code), *off, name, "", C.SUWA_T, C.ramp(t, ch.at(0, name)) * (1 if code == 20 or t > ch.at(2) else k), 42)
    C.tag(d, chubu.xy(35.998, 138.119), -260, 190, "諏訪大社", "", C.WHITE, C.ramp(t, ch.at(1)), 42)
    return im


def reversal(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "諏訪が占める割合は、新潟県のほうが高い")
    C.bars(d, [("長野県", 9.4, C.SUWA, C.WHITE, ch.at(3, "長野県")), ("新潟県", 13.1, C.SUWA, C.WHITE, ch.at(3, "お隣の")), ("山梨県", 8.2, C.SUWA, C.WHITE, ch.at(4, "山梨県"))],
           72, 230, 980, 13.1, t, bar_h=140, pitch=205, label_w=230, size=58, unit="%", fmt=lambda v: f"{v:.1f}")
    for k, (n, w) in enumerate(((72, "72社"), (97, "97社"), (13, "山梨県"))):
        C.text(d, (W - 72, 300 + 205 * k), f"{n} 社", 72, C.SOFT, "black", "rm", C.ramp(t, ch.at(4, w)))
    C.text(d, (W - 72, 196), "諏訪の社の数", 34, C.SOFT, anchor="rm", a=C.ramp(t, ch.at(4)))
    return im


def caution(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "新潟県の神社は、地図データにまだ少ない")
    lit = C.ease((t - ch.at(6, "オープン")) / 1.2)
    nam = C.ease((t - ch.at(7, "743")) / 1.0)
    for i in range(4657):                            # 1 マスが 1 社
        r, c = i % 40, i // 40
        x, y = 72 + c * 11.2, 170 + r * 15
        color = C.WHITE if i < 743 * nam else C.MUTED if i < 952 * lit else (62, 62, 74)
        d.rectangle((x, y, x + 8, y + 11), fill=color)
    C.text(d, (1420, 270), "宗教年鑑の神社", 38, C.SOFT)
    C.number(d, (1420, 400), "4,657", "社", 88)
    a = C.ramp(t, ch.at(6, "オープン"))
    C.text(d, (1420, 450), "地図にある神社", 38, C.SOFT, a=a)
    C.number(d, (1420, 580), "20.4", "%", 88, C.MUTED, a=a)
    b = C.ramp(t, ch.at(7, "743"))
    C.text(d, (1420, 630), "名前が付いた神社", 38, C.SOFT, a=b)
    C.number(d, (1420, 760), "743", "社", 88, C.WHITE, a=b)
    return im


def kuni(t):
    im = m_three.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "信濃の国から、越後の国へ")
    C.tag(d, chubu.center(20), -260, 60, "信濃 (長野県)", "", C.SUWA_T, C.ramp(t, ch.at(8, "信濃")), 44)
    C.tag(d, chubu.center(15), 210, -110, "越後 (新潟県)", "97 社", C.SUWA_T, C.ramp(t, ch.at(8, "越後")), 44)
    return im


def counts(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "諏訪の社の数は、数え方で 4 倍違う")
    C.bars(d, [("諏訪大社の公式サイト", 10000, C.SUWA, C.WHITE, ch.at(9)), ("社名で数える", 2616, C.SUWA, C.WHITE, ch.at(9, "社名調査")),
               ("祭神タケミナカタで数える", 3734, C.SUWA, C.WHITE, ch.at(9, "祭神"))], 60, 220, 640, 10000, t, bar_h=140, pitch=210, label_w=690, size=50,
           fmt=lambda v: ("約 " if v > 9000 else "") + f"{v:,.0f}")
    return im


def close(t):
    im = m_three.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "山を越えて連なる、諏訪の帯")
    for code, name, w in ((20, "長野県", "長野"), (15, "新潟県", "新潟"), (19, "山梨県", "山梨")):
        C.tag(d, chubu.center(code), 0, 0, name, "", C.SUWA_T, C.ramp(t, ch.at(10, w)), 42)
    return im


C.run(ch, [
    (0, region, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(3) - 0.2, reversal, C.OSM),
    (ch.at(5) - 0.2, caution, f"{C.NENKAN} p.36  |  {C.OSM}"),
    (ch.at(8) - 0.2, kuni, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(9) - 0.2, counts, f"諏訪大社 公式サイト  |  {C.YATA}"),
    (ch.at(10) - 0.2, close, f"{C.OSM}  |  {C.GSI}"),
])
