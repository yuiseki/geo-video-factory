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
    C.title(d, "諏訪がいちばん多い県", size=72)
    k = 1 - C.ramp(t, ch.at(1))
    for code, name, off in ((20, "長野県", (-300, -20)), (19, "山梨県", (300, 50)), (15, "新潟県", (270, -90))):
        C.tag(d, chubu.center(code), *off, name, "", C.SUWA_T, C.ramp(t, ch.at(0, name)) * (1 if code == 20 or t > ch.at(2) else k), 64)
    C.tag(d, chubu.xy(35.998, 138.119), -300, 200, "諏訪大社", "", C.WHITE, C.ramp(t, ch.at(1)), 64)
    return im


def reversal(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "諏訪が占める割合" if t < ch.at(3, "お隣の") else "諏訪が占める割合は、新潟県のほうが高い")
    C.bars(d, [("長野県", 9.4, C.SUWA, C.WHITE, ch.at(3, "長野県")), ("新潟県", 13.1, C.SUWA, C.WHITE, ch.at(3, "お隣の")), ("山梨県", 8.2, C.SUWA, C.WHITE, ch.at(4, "山梨県"))],
           72, 220, 640, 13.1, t, bar_h=160, pitch=240, label_w=290, size=76, num=170, unit="%", fmt=lambda v: f"{v:.1f}", ghosts=["長野県", "新潟県", "山梨県"])
    for k, (n, w) in enumerate(((72, "72社"), (97, "97社"), (13, "山梨県"))):
        C.number(d, (W - 72, 362 + 240 * k), str(n), "社", 170, C.SUWA_T, C.ramp(t, ch.at(4, w)), "rs")
    C.text(d, (W - 72, 176), "諏訪の社の数", 60, C.SOFT, anchor="rm", a=C.ramp(t, ch.at(4)))
    return im


def caution(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "新潟県の神社は、地図データにまだ少ない")
    lit = C.ease((t - ch.at(6, "オープン")) / 1.2)
    nam = C.ease((t - ch.at(7, "743")) / 1.0)
    for i in range(4657):                            # 1 マスが 1 社
        r, c = i % 50, i // 50
        x, y = 72 + c * 11.2, 160 + r * 14.6
        color = C.WHITE if i < 743 * nam else C.MUTED if i < 952 * lit else (62, 62, 74)
        d.rectangle((x, y, x + 8, y + 11), fill=color)
    C.text(d, (1190, 160), "宗教年鑑の神社", 60, C.SOFT)
    C.number(d, (1190, 380), "4,657", "社", 170)
    a = C.ramp(t, ch.at(6, "オープン"))
    C.text(d, (1190, 420), "地図にある割合", 60, C.SOFT, a=a)
    C.number(d, (1190, 640), "20.4", "%", 170, C.MUTED, a=a)
    b = C.ramp(t, ch.at(7, "743"))
    C.text(d, (1190, 680), "地図に名前がある神社", 60, C.SOFT, a=b)
    C.number(d, (1190, 900), "743", "社", 170, C.WHITE, a=b)
    return im


def kuni(t):
    im = m_three.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "信濃の国から、越後の国へ", size=72)
    C.tag(d, chubu.center(20), -340, 60, "信濃 (長野県)", "", C.SUWA_T, C.ramp(t, ch.at(8, "信濃")), 64)
    C.tag(d, chubu.center(15), 390, -40, "越後 (新潟県)", "97社", C.SUWA_T, C.ramp(t, ch.at(8, "越後")), 64, 170)
    return im


def counts(t):
    im = C.plain().copy()
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "諏訪の社の数" if t < ch.at(9, "こちらも") else "諏訪の社の数は、数え方で 4 倍違う")
    C.bars(d, [("諏訪大社の公式サイト", 10000, C.SUWA, C.WHITE, ch.at(9)), ("社名で数える", 2616, C.SUWA, C.WHITE, ch.at(9, "社名調査")),
               ("祭神で数える", 3734, C.SUWA, C.WHITE, ch.at(9, "祭神"))], 60, 180, 400, 10000, t, bar_h=160, pitch=240, label_w=640, size=60, num=170,
           pre=lambda v: "約" if v > 9000 else "", ghosts=["諏訪大社の公式サイト", "社名で数える", "祭神で数える"])
    return im


def close(t):
    im = m_three.copy()
    C.shade(im, "l", 0.36)
    d = ImageDraw.Draw(im, "RGBA")
    C.title(d, "山を越えて連なる、諏訪の帯", size=72)
    for code, name, w in ((20, "長野県", "長野"), (15, "新潟県", "新潟"), (19, "山梨県", "山梨")):
        C.tag(d, chubu.center(code), *((160, 60) if code == 19 else (-140, 0) if code == 20 else (0, 0)), name, "", C.SUWA_T, C.ramp(t, ch.at(10, w)), 64)
    return im


C.run(ch, [
    (0, region, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(3) - 0.2, reversal, C.OSM),
    (ch.at(5) - 0.2, caution, f"{C.NENKAN} p.36  |  {C.OSM}"),
    (ch.at(8) - 0.2, kuni, f"{C.OSM}  |  {C.GSI}"),
    (ch.at(9) - 0.2, counts, f"諏訪大社 公式サイト  |  {C.YATA}"),
    (ch.at(10) - 0.2, close, f"{C.OSM}  |  {C.GSI}"),
])
