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
        gone = 10 * grow(t, ch.at(2, "供出"), 3.0)
        for i in range(12):
            c.bell(190 + i * 140, 880, 92, mix(SILVER, (104, 26, 32), clamp(gone - (11 - i))))
        c.heading("鐘が、金属として集められた", 90, 64, 72)
        c.line([(240, 480), (1680, 480)], SILVER, 6)
        for x, a1, a2, tt in ((380, "1941年8月30日", "金属類回収令が出る", ch.at(1, "1941年")), (960, "9月1日", "実施", ch.at(1, "9月1日")),
                              (1540, "1942年", "これ以降、全国で寺の鐘を供出", ch.at(2, "翌1942年"))):
            a = ramp(t, tt)
            c.circle(x, 480, 18, WHITE, a)
            c.text(x, 405, a1, 52, WHITE, "black", "mm", a, 5)
            c.text(x, 555, a2, 44, WHITE, "bold", "mm", a, 5)
        c.text(960, 690, "「梵鐘が最大の標的であったことは間違いないだろう」", 60, WHITE, "serif", "mm", ramp(t, ch.at(2, "梵鐘が")), 6)

    def survive(c, t):
        c.bg(bg)
        c.heading("鐘のあった寺を100とすると", 90, 56, 62)
        t1, t2, t3 = ch.at(3, "9割"), ch.at(3, "戦前から"), ch.at(4)
        n1 = 90 * grow(t, t1, 1.4)
        late = t > t2 - 0.1
        for i in range(100):
            x, y = 140 + (i % 10) * 80, 240 + (i // 10) * 66
            col = SILVER
            if not late and i < n1:
                col = (104, 26, 32)
            if late:
                col = INDOOR if i < 15 else CARD
            c.bell(x, y, 54, col)
        if not late:
            c.text(1040, 270, "戦時中に鐘を供出した寺", 44, SILVER, alpha=ramp(t, t1))
            c.number(1030, 536, "約9", "割", 220, RED_HI, ramp(t, t1))
        else:
            c.text(1040, 230, "戦前から残っている鐘", 44, SILVER, alpha=ramp(t, t2))
            c.number(1030, 480, "約15", "%", 200, INDOOR, ramp(t, t2))
            c.text(1040, 580, "ほかの宗派でも近いとすれば", 36, SILVER, alpha=ramp(t, t3))
            c.text(1040, 640, "いま鳴る鐘の多くは、", 56, WHITE, "serif", alpha=ramp(t, ch.at(4, "大みそか")))
            c.text(1040, 716, "戦後に造られた鐘", 72, WHITE, "serif", alpha=ramp(t, ch.at(4, "戦後に")))
        c.note("浄土真宗本願寺派の寺の調査。", 90)

    def koku(c, t):
        c.photo("nihonbashi_snow", t, ch.cut(5), ch.cut(6) - ch.cut(5), focus=(0.5, 0.5), zoom=(1.05, 1.12), dark=0.55)
        c.ripple(1420, 560, t, 700, BELL, 4, 3.6, 0.8, 5)
        c.bell(1420, 790, 470, INDOOR)
        c.heading("江戸の石町時の鐘は、", 90, 220, 76)
        c.heading("いまも除夜の鐘", 90, 340, 104, ramp(t, ch.at(5, "除夜の鐘")))
        c.text(94, 510, "日本橋の公園に残り、大みそかに撞かれている", 38, WHITE, alpha=ramp(t, ch.at(5, "日本橋")), stroke=5)

    def answer(c, t):
        c.bg(japan)
        c.shade("l", 1050, 0.95)
        t1, t2, t3 = ch.at(6), ch.at(6, "寺の少なさ"), ch.at(6, "街の音")
        c.text(94, 130, "鐘が聞こえない異変の正体", 48, SILVER, alpha=ramp(t, t1))
        a = ramp(t, t2)
        c.text(90, 260, "寺の少なさ", 80, MUTED, "serif", "la", a, 5)
        c.line([(84, 312), (90 + tw("寺の少なさ", 80, "serif"), 312)], RED_HI, 8, ramp(t, t2 + 0.6))
        c.text(90, 430, "街の音と建物", 130, WHITE, "serif", "la", ramp(t, t3), 6)
        c.text(94, 610, "が、鐘を遠ざけていた", 60, WHITE, "serif", "la", ramp(t, ch.at(6, "鐘を遠ざけ")), 5)
        c.legend(LEGEND_SOUND, 1480, 690, 24)

    def push(c, t):
        t1 = ch.at(8)
        if t < t1 - 0.2:
            c.bg(plain)
            c.dots(pts, 3, len(pts.x), TEMPLE)
        else:
            c.blend(plain, kanto, ramp(t, t1 - 0.2, 1.4))
        c.shade("l", 960, 0.95)
        c.heading("東京にも、", 90, 120, 76)
        c.heading("寺は残っている", 90, 230, 76)
        if t < t1:
            c.text(94, 350, "青い点の 1 つずつが、寺", 38, TEMPLE)
        a = ramp(t, ch.at(8, "410"))
        c.text(94, 440, "江戸のころ、鐘の音が届いていた町", 36, SILVER, alpha=a)
        c.number(88, 606, "410", "町", 140, BELL, a)
        c.text(94, 690, "その音を、騒音とビルが押し戻した", 40, WHITE, alpha=ramp(t, ch.at(8, "静かに")))
        if t > t1:
            c.legend(LEGEND_SOUND, 1480, 60, 24)

    def subscribe(c, t):
        c.photo("zojoji_newyear", t, ch.cut(9), ch.cut(10) - ch.cut(9), zoom=(1.0, 1.05), dark=0.42)
        c.text(960, 250, SERIES, 110, WHITE, "serif", "mm", 1, 6)
        c.text(960, 370, "地図とデータに潜む異変を探すチャンネル", 46, SILVER, "bold", "mm", 1, 5)
        for x, s, w in ((620, "チャンネル登録", "チャンネル登録"), (1300, "高評価", "高評価")):
            a = ramp(t, ch.at(9, w))
            c.rect(x - 270, 540, x + 270, 700, WHITE, a, 24)
            c.text(x, 620, s, 60, PANEL, "black", "mm", a)

    def ask(c, t):
        c.photo("joya_mitsutera", t, ch.cut(10), ch.total - ch.cut(10), focus=(0.45, 0.4), zoom=(1.15, 1.22), dark=0.45)
        c.text(960, 270, "あなたの家で、", 84, WHITE, "serif", "mm", 1, 6)
        c.text(960, 400, "除夜の鐘は聞こえますか？", 116, WHITE, "serif", "mm", 1, 7)
        a = ramp(t, ch.at(10, "調べてほしい"))
        c.rect(360, 570, 1560, 760, PANEL, a * 0.94, 24, WHITE, 3)
        c.text(960, 630, "調べてほしい、あなたの街の異変も", 48, WHITE, "bold", "mm", a)
        c.text(960, 705, "コメント欄で教えてください", 48, WHITE, "bold", "mm", a)

    return [(0, war, SRC), (ch.cut(2), war, KAMAKURA), (ch.cut(3), survive, HONGAN),
            (ch.cut(5), koku, f"{CHUO}  |  {photo_credit('nihonbashi_snow')}"), (ch.cut(6), answer, CREDIT_MAP), (ch.cut(7), push, CREDIT_MAP),
            (ch.cut(9), subscribe, photo_credit("zojoji_newyear")), (ch.cut(10), ask, photo_credit("joya_mitsutera"))]


if __name__ == "__main__":
    run(9, build)
