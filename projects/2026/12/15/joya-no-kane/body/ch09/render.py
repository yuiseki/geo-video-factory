"""鐘の歴史と、答え。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

SRC = "金属類回収令: 東京都中央区 平和祈念バーチャルミュージアム"
KAMAKURA = "大三輪龍哉「浄光明寺所蔵の戦時下金属類回収（金属供出）関係史料について」（鎌倉市の公開資料）"
HONGAN = "浄土真宗本願寺派 2020年の調査:『宗報』2021年3月号「「宗門寺院と戦争・平和問題」調査報告（その5）」"
CHUO = "石町時の鐘: 東京都中央区「銅鐘 石町時の鐘」"


def build(ch):
    bg = paper_bg()
    vk = MapView(35.70, 139.62, 92, cx=1230, cy=470)
    kanto = sound_map(vk)
    plain = base_map(vk)
    pts = temple_points(vk, order="north")
    vj = japan_view(1230)
    japan = sound_map(vj, "low")

    def war(c, t):
        c.bg(bg)
        if t < ch.cut(1):
            # 写真の鐘は年代が付いて回るので、年代を持たない図で問う
            c.text(960, 130, "全国で鳴る鐘は、", 110, WHITE, "serif", "mm", 1, 6)
            c.text(960, 280, "いつ造られた？", 150, WHITE, "serif", "mm", 1, 6)
            for i in range(5):
                x = 240 + i * 360
                c.ripple(x, 640, t + i * 0.5, 230, BELL, 2, 3.0, 0.6, 4)
                c.bell(x, 880, 440, INDOOR)
                c.text(x, 700, "？", 130, PANEL, "black", "mm")
            return
        gone = 10 * grow(t, ch.at(2, "供出"), 3.0)
        for i in range(12):
            c.bell(130 + i * 151, 890, 110, mix(SILVER, (104, 26, 32), clamp(gone - (11 - i))))
        c.heading("鐘が、金属として集められた", 80, 36, 88)
        c.line([(80, 370), (1840, 370)], SILVER, 6)
        for x, a1, a2, tt, col in ((360, "1941年8月30日", "金属類回収令が出る", ch.at(1, "1941年"), WHITE), (1000, "9月1日", "実施", ch.at(1, "9月1日"), WHITE),
                                   (1570, "1942年以降", "全国の寺が鐘を供出", ch.at(2, "翌1942年"), RED_HI)):
            a = ramp(t, tt)
            if t < tt:
                c.circle(x, 370, 22, LINE)
                c.text(x, 280, "1941年" if "1942" not in a1 and "9月" not in a1 else "9月" if "9月" in a1 else "1942年", 80, MUTED, "black", "mm", 1, 5)
                c.text(x, 455, "？", 64, MUTED, "bold", "mm", 1, 5)
            c.circle(x, 370, 22, col, a)
            c.text(x, 280, a1, 80, col, "black", "mm", a, 5)
            c.text(x, 455, a2, 64, WHITE, "bold", "mm", a, 5)
        a = ramp(t, ch.at(2, "「梵鐘が"))
        c.text(960, 580, "「梵鐘が最大の標的であったことは", 92, WHITE, "serif", "mm", a, 6)
        c.text(960, 700, "間違いないだろう」", 92, WHITE, "serif", "mm", a, 6)

    def survive(c, t):
        c.bg(bg)
        c.heading("鐘のあった寺を100とすると", 80, 36, 80)
        t1, t2, t3 = ch.at(3, "9割"), ch.at(3, "戦前から"), ch.at(4)
        n1 = 90 * grow(t, t1, 1.4)
        late = t > t2 - 0.1
        for i in range(100):
            x, y = 120 + (i % 10) * 76, 220 + (i // 10) * 66
            col = SILVER
            if not late and i < n1:
                col = (104, 26, 32)
            if late:
                col = INDOOR if i < 15 else CARD
            c.bell(x, y, 56, col)
        if not late:
            c.text(910, 230, "戦時中に鐘を供出した寺", 76, SILVER, "bold", "lm")
            c.quiz(t, t1, 900, 600, "9", "割", 360, RED_HI, pre="約")
        elif t < t3 - 0.1:
            c.text(910, 230, "戦前から残っている鐘", 76, SILVER, "bold", "lm", ramp(t, t2))
            c.quiz(t, ch.at(3, "15パーセント"), 900, 600, "15", "%", 360, INDOOR, pre="約")
        else:
            c.text(910, 230, "ほかの宗派でも近いとすれば", 68, SILVER, "bold", "lm", ramp(t, t3))
            a, b = ramp(t, ch.at(4, "大みそか")), ramp(t, ch.at(4, "戦後に"))
            c.text(906, 370, "いま鳴る鐘の多くは、", 92, WHITE, "serif", "lm", a)
            c.text(906, 540, "戦後に造られた鐘", 112, INDOOR, "serif", "lm", b)
        c.note("浄土真宗本願寺派の寺の調査", 90, 880)

    def koku(c, t):
        c.photo("nihonbashi_snow", t, ch.cut(5), ch.cut(7) - ch.cut(5), focus=(0.5, 0.5), zoom=(1.05, 1.14), dark=0.5)
        c.ripple(1500, 560, t, 700, BELL, 4, 3.6, 0.8, 5)
        c.bell(1500, 800, 560, INDOOR)
        t6 = ch.cut(6)
        c.shade("l", 1250, 0.8)
        c.heading("江戸の石町時の鐘", 90, 50, 100)
        if t < t6:
            c.text(94, 250, "日本橋の公園に残り、", 76, WHITE, alpha=ramp(t, ch.at(5, "いまも日本橋")), stroke=5)
            c.text(90, 390, "いまも", 130, WHITE, "serif", "la", ramp(t, ch.at(5, "除夜の鐘")), 6)
            c.text(90, 560, "除夜の鐘", 200, INDOOR, "serif", "la", ramp(t, ch.at(5, "除夜の鐘")), 6)
            return
        c.number(84, 440, "1711", "年", 250, WHITE, ramp(t, ch.at(6, "1711")), unit_size=100)
        c.text(94, 480, "造り直された年", 72, SILVER, alpha=ramp(t, ch.at(6, "造り直された")), stroke=5)
        a = ramp(t, ch.at(6, "高さ"))
        c.text(94, 640, "高さ", 72, SILVER, alpha=a, stroke=5)
        c.number(250, 860, "1.7", "m", 220, WHITE, a, pre="約")

    def answer(c, t):
        c.bg(japan)
        c.shade("l", 1200, 0.95)
        t1, t2, t3 = ch.at(7), ch.at(7, "寺の少なさ"), ch.at(7, "街の音")
        c.text(94, 50, "鐘が届きにくい異変の正体", 72, SILVER, alpha=ramp(t, t1))
        a = ramp(t, t2)
        c.text(90, 170, "寺の少なさ", 104, MUTED, "serif", "la", a, 5)
        c.line([(84, 238), (90 + tw("寺の少なさ", 104, "serif"), 238)], RED_HI, 10, ramp(t, t2 + 0.6))
        c.text(84, 330, "街の音と建物", 160, WHITE, "serif", "la", ramp(t, t3), 6)
        c.text(94, 540, "が、鐘を遠ざけていた", 80, WHITE, "serif", "la", ramp(t, ch.at(7, "鐘を遠ざけ")), 5)
        c.legend(LEGEND_SOUND, 90, 675)

    def push(c, t):
        t1 = ch.at(9)
        if t < t1 - 0.2:
            c.bg(plain)
            c.dots(pts, 3, len(pts.x), TEMPLE)
        else:
            c.blend(plain, kanto, ramp(t, t1 - 0.2, 1.4))
        c.shade("l", 1130, 0.95)
        c.heading("東京にも、", 90, 40, 96)
        c.heading("寺は残っている", 90, 170, 96)
        if t < t1:
            c.text(94, 340, "青い点1つが、寺1つ", 68, TEMPLE)
        a = ramp(t, ch.at(9, "江戸のころ"))
        c.text(94, 340, "江戸のころ、鐘の音が届いた町", 64, SILVER, alpha=a * (t >= t1))
        c.number(84, 660, "410", "町", 260, BELL, a)
        b = ramp(t, ch.at(9, "静かに"))
        c.text(94, 720, "その音を、騒音とビルが", 76, WHITE, alpha=b)
        c.text(94, 815, "押し戻した", 76, WHITE, alpha=b)
        if t > t1:
            c.legend(LEGEND_SOUND, 1230, 30)

    def subscribe(c, t):
        c.photo("zojoji_newyear", t, ch.cut(10), ch.cut(11) - ch.cut(10), zoom=(1.0, 1.05), dark=0.42)
        c.text(960, 220, SERIES, 170, WHITE, "serif", "mm", 1, 6)
        c.text(960, 390, "地図とデータに潜む異変を探すチャンネル", 80, SILVER, "bold", "mm", 1, 5)
        for x, s in ((560, "チャンネル登録"), (1360, "高評価")):
            a = ramp(t, ch.at(10, s))
            c.rect(x - 350, 530, x + 350, 750, WHITE, a, 24)
            c.text(x, 640, s, 88, PANEL, "black", "mm", a)

    def ask(c, t):
        c.photo("joya_mitsutera", t, ch.cut(11), ch.total - ch.cut(11), focus=(0.45, 0.4), zoom=(1.15, 1.22), dark=0.45)
        c.text(960, 180, "あなたの家で、", 110, WHITE, "serif", "mm", 1, 6)
        c.text(960, 360, "除夜の鐘は聞こえますか？", 144, WHITE, "serif", "mm", 1, 7)
        a = ramp(t, ch.at(11, "調べてほしい"))
        c.rect(230, 530, 1690, 820, PANEL, a * 0.94, 24, WHITE, 3)
        c.text(960, 620, "調べてほしい、あなたの街の異変も", 80, WHITE, "bold", "mm", a)
        c.text(960, 735, "コメント欄で教えてください", 80, WHITE, "bold", "mm", a)

    return [(0, war, "鐘の図は模式"), (ch.cut(1), war, SRC), (ch.cut(2), war, KAMAKURA), (ch.cut(3), survive, HONGAN),
            (ch.cut(5), koku, f"{CHUO}  |  {photo_credit('nihonbashi_snow')}"), (ch.cut(7), answer, CREDIT_MAP), (ch.cut(8), push, CREDIT_MAP),
            (ch.cut(10), subscribe, photo_credit("zojoji_newyear")), (ch.cut(11), ask, photo_credit("joya_mitsutera"))]


if __name__ == "__main__":
    run(9, build)
