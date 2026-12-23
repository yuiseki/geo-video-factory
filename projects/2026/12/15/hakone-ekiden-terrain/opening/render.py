"""冒頭。opening/candidates/opening.mp4 を書く。語りは opening/narration.py。

1 行目: 小田原の空から箱根の山へ寄り、69% を重ねる。2 行目: 登る 5 区と下る 6 区を、左右対称の山で並べる。
3 行目: 予想の点線と実際の断面 (異変) に、題の問いを重ねる。4 行目: 伏せた 10 本の棒 (この動画で確かめること)。
"""
import importlib.util
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "body"))
import common as C  # noqa: E402

km, z, _ = C.profile()
BOX = (110, 210, 1810, 850)
prof = C.Relief(km, z, BOX, 960, [(86.7, 102.9, C.UP), (102.9, 107.5, C.DOWN)])
k5, z5 = C.leg5()
# 小田原から芦ノ湖へ登る 5 区と、芦ノ湖から小田原へ下る 6 区。1 色 1 意味なので、ここでは区間の色で塗る
climb = C.Relief(k5, z5, (110, 330, 950, 850), 960, [(0, 20.8, C.UP)])
down = C.Relief(k5, z5, (970, 330, 1810, 850), 960, [(0, 20.8, C.DOWN)], flip=True)
plate = C.Plate("wall", 12)


def hanko():
    p = C.REPO / ".agents/skills/geo-video-thumbnail/assets/ihen_stamp.py"
    spec = importlib.util.spec_from_file_location("ihen_stamp", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.direct_hanko(230, color=(181, 34, 25))


stamp = hanko()


def frame(im, t, ch):
    t2, t3, t4 = ch.at(1), ch.at(2), ch.at(3)
    if t < t2 - 0.1:
        im = plate.frame(t / (t2 + 0.6))
        coral = (255, 112, 92)
        C.runs(im, (90, 190), [("箱根駅伝の往路の登りは", 84, C.WHITE, "serif")], "l", C.ramp(t, 0.1, 0.3), 5, C.DARK)
        C.runs(im, (90, 385), [("69%", 220, coral, "black"), (" が ", 84, C.WHITE, "serif"), ("5区", 160, coral, "serif"), (" だけに集まる", 84, C.WHITE, "serif")],
               "l", C.ramp(t, ch.at(0, "ロクジュウ") - 0.1, 0.3), 5, C.DARK)
        C.caption(im, C.W - 60, 40, "高さは1.6倍に強調", 56, 1, "r")
        return im
    if t < t3 - 0.1:
        a = t - t2 + 0.1
        climb.draw(im, C.ease((a + 0.25) / 0.9))
        down.draw(im, C.ease((t - ch.at(1, "オナジ") + 0.1) / 1.6))
        b = C.ramp(t, ch.at(1, "オナジ") - 0.1)
        C.runs(im, (110, 220), [("5区", 160, C.UP, "black"), (" は登る", 72, C.INK, "black")])
        C.text(im, (110, 262), "特別な区間", 80, C.UP, "black", "la")
        C.runs(im, (1810, 220), [("6区", 160, C.DOWN, "black"), (" は下る", 72, C.INK, "black")], "r", b)
        C.text(im, (1810, 262), "5区ほど特別にならない", 80, C.DOWN, "black", "ra", C.ramp(t, ch.at(1, "ゴ"), 0.35))
        C.text(im, (110, 886), "小田原", 56, C.INK, "black", "lm")
        C.text(im, (960, 886), "芦ノ湖", 56, C.INK, "black", "mm")
        C.text(im, (1810, 886), "小田原", 56, C.INK, "black", "rm", b)
        return im
    if t < t4 - 0.1:
        a = t - t3 + 0.1
        x0, y0, x1, y1 = BOX
        # 点線と断面は、切り替わった最初のコマから両方見せる。5 区の壁だけが 0.7 秒で立ち上がる
        prof.draw(im, C.lerp(92, 107.5, C.ease((a + 0.1) / 0.7)) / 107.5)
        C.dashed(im, (x0, y1 - 6), (x1, y1 - 728 / 960 * (y1 - y0)), C.MUTED, 6)
        C.text(im, (110, 110), "往路の高低差", 72, C.INK, "serif", "lm")
        C.text(im, (1080, 520), "予想", 64, C.MUTED, "bold", "rm")
        C.text(im, (1465, 720), "5区", 110, C.UP, "black", "rm")
        q = C.ramp(t, ch.at(2, "ナ") - 0.1, 0.25)
        C.text(im, (110, 330), "なぜ、", 170, C.INK, "black", "lm", q)
        C.text(im, (110, 520), "あんなに特別？", 100, C.INK, "black", "lm", C.ramp(t, ch.at(2, "アンナ") - 0.1, 0.25))
        C.text(im, (110, 886), "東京・大手町", 56, C.INK, "black", "lm")
        C.text(im, (1810, 886), "芦ノ湖", 56, C.INK, "black", "rm")
        s = C.ramp(t, ch.at(2, "イヘン"), 0.2)
        if s > 0.05:
            q = stamp.resize((int(stamp.width * (1.4 - 0.4 * s)),) * 2, C.Image.BILINEAR)
            C.stamp_picture(im, q, 1300 - q.width / 2, 250 - q.height / 2, s)
        return im
    C.runs(im, (110, 250), [("217", 170, C.INK, "black"), ("km", 96, C.INK, "black"), (" の地形と、", 64, C.INK, "black"),
                            ("21", 170, C.INK, "black"), ("大会", 96, C.INK, "black"), (" の記録", 64, C.INK, "black")])
    for i in range(10):
        g = C.ease((t - t4 + 0.05 - i * 0.07) / 0.5)
        x = 127 + i * 169
        col = C.UP if i == 4 else C.DOWN if i == 5 else C.INK
        C.rect(im, (x, 835 - 400 * g, x + 130, 835), C.RULE)
        C.text(im, (x + 65, 640), "？", 110, C.MUTED, "black", "mm", g)
        C.text(im, (x + 65, 875), f"{i + 1}区", 56, col, "black", "mm")
    return im


T2 = C.Chapter(HERE).at(1)


def credit(t):
    """3D の画の間はその出典、あとは断面と記録の出典。"""
    if t < T2 - 0.1:
        return [C.CR_PHOTO, C.CR_ROAD, C.CR_LANDSAT, C.CR_MODIS]
    return [C.CR_TERRAIN, C.CR_ROAD, C.CR_RECORD]


if __name__ == "__main__":
    C.run(HERE, frame, credit, "opening")
