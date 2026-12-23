"""作り直しの 2 本。12 月 22 日の深夜に、1 日の 11 本目以降で配信が止まった上越線と関ケ原を、新しい題、画、配色で作る。"""

from functools import lru_cache
import math
import numpy as np
from PIL import Image
import railways as r
import shinkansen as s
from design import BG, CORAL, ICE, MINT, WHITE
from railways import (
    C_FLAT, C_RELIEF, DASH, GREY, HIGH, HIGH_KM, JAPAN, LAND, LOW, OSM, S_GSI, S_OSM, S_PREF, SEKI, ask, between, blank, box, cut,
    dot, drift, fit, joetsu, line, mix, move, poly, rail, rgb, ring, seg, shot, tag, train, xy,
)  # fmt: skip
from shinkansen import cross, put, run, station

r.SPEC["again-seki"] = (135.4, 34.55, 137.3, 35.85, 2300, 11, 1300)
r.TINTED["again-seki"] = 1
JSCE = "土木学会関東支部「JR上越線清水トンネル関連施設群」"
IEEJ = "加藤一郎「国鉄東海道新幹線計画について」（電気学会雑誌 81巻879号、1961年）"

META = {
    "snow-tunnel": dict(
        sub="群馬〜新潟 ｜ 上越線",
        head="線路はなぜ1周する？",
        credits=[C_RELIEF, f"模式図 ／ {OSM}・地理院タイルから計算", C_RELIEF, "模式図 ／ 理由：土木学会関東支部新潟会", "長さ：土木学会関東支部", C_RELIEF],
        description=f"""川端康成の小説『雪国』の冒頭の「長いトンネル」は、上越線の清水トンネル（9.7km、1931年開業）とされています。その群馬県側の手前で、線路は山の中をぐるりと1周します。

トンネルを短くするために高い所に掘ることにして、そこまで決まりの勾配（1kmで20m）で登るために輪を描きました。輪はトンネルの新潟県側にも1つあります。1周の長さと高さの差は、OpenStreetMap の線と標高から測った目安です。「3倍近く」は、湯檜曽の輪の入口と出口をまっすぐ結んだ場合の計算値（1kmで58m）です。いま輪を回るのは、東京へ向かう列車だけです。

出典・素材
トンネル　{JSCE}、土木学会関東支部新潟会「にいがた土木構造物めぐり 第7回」
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工""",
    ),
    "turn-north": dict(
        sub="東海道新幹線 ｜ 名古屋〜京都",
        head="なぜ北へ曲がる？",
        credits=[C_RELIEF, "標高：地理院タイルを加工 ／ 長さ：電気学会雑誌（1961年）", "長さ：土木学会関東支部 ほか", "模式図 ／ 理由：電気学会雑誌（1961年）", C_RELIEF, C_FLAT],
        description=f"""名古屋から京都へ向かう東海道新幹線は、北の関ケ原を回ります。線路は約134km、まっすぐ結ぶと約104kmです。

国鉄は、12km余りのトンネルを含む鈴鹿山脈の案も検討しましたが、工期の関係でやめたと、担当者が1961年の講演で述べています。5年は、1958年の答申が目標とした工期です。地質が理由だったという当時の答弁もあります。9.7kmは、1931年に開業した上越線の清水トンネルです。そのころ工事中だった北陸トンネル（1962年開業、約13.9km）は、数えていません。「まっすぐの線」は、2つの駅を結んだ計算上の線で、国鉄の案の位置とは違います。

出典・素材
鈴鹿の案をやめた理由　{IEEJ}
工期　神奈川県立図書館・神奈川県立公文書館 共同展示の資料
清水トンネル　{JSCE}
線路の形　{S_OSM}
標高　{S_GSI}（標高タイル）を加工
県の形　{S_PREF}""",
    ),
}


# ---- 上越線の輪

@lru_cache(1)
def shimizu():
    """古い線で、いちばん長いトンネルの点の並び。"""
    t = joetsu()[:, 2].astype(int)
    e = np.flatnonzero(np.diff(np.r_[0, t, 0]))
    a, b = max(zip(e[::2], e[1::2]), key=lambda x: x[1] - x[0])
    p = joetsu()[a:b]
    assert 9.3 < p[-1, 0] - p[0, 0] < 10.1, (p[0, 0], p[-1, 0])
    return p


def snow_tunnel(j, u):
    line0 = joetsu()
    whole = fit(138.9, 36.785, 139.0, 36.885, (90, 150, 900, 990))
    if j == 0:
        cam = move(whole, fit(138.972, 36.795, 139.004, 36.83, (90, 130, 900, 990)), 0.75 * r.ease((u - 0.42) / 0.5))
        a = shot("minakami", cam)
        p, t = xy(cam, line0[:, 3:5]), xy(cam, shimizu()[:, 3:5])
        line(a, p, ICE, 11)
        line(a, t, WHITE, 24)
        line(a, t, BG, 12, halo=False)
        lap = (line0[:, 0] > LOW - 0.3) & (line0[:, 0] < HIGH_KM + 0.3)
        line(a, p[lap], MINT, 18)
        k = np.searchsorted(line0[:, 0], LOW - 0.8 + 4.6 * seg(u, 0.02, 1.0))
        dot(a, *p[k], 21, WHITE)
        q = 1 - seg(u, 0.34, 0.42)
        if q > 0:
            put(a, 60, 110, "長いトンネル", 88, WHITE, q, "l")
        ask(a, 210, 230, 250, MINT, seg(u, 0.42, 0.52), u)
        return a
    if j == 1:
        a = blank()
        q = seg(u, 0.0, 0.3)
        x0, y0, w, k = 70, 860, 600, 9.4
        poly(a, [(x0, y0), (x0 + w, y0), (x0 + w, y0 - 58 * k * max(q, 0.05))], CORAL)
        g = seg(u, 0.42, 0.58)
        if g > 0:
            poly(a, [(x0, y0), (x0 + w, y0), (x0 + w, y0 - 20 * k * g)], MINT)
        put(a, 60, 110, "まっすぐ登ると", 84, CORAL, 1, "l")
        put(a, x0 + w + 20, y0 - 58 * k + 70, "約3倍", 104, CORAL, seg(u, 0.6, 0.72), "l")
        put(a, x0 + w + 20, y0 - 20 * k + 30, "決まり", 84, MINT, g, "l")
        f = seg(u, 0.05, 0.4) * 0.34 - 0.2 * seg(u, 0.44, 0.6) + 0.55 * seg(u, 0.66, 1)
        deg = math.degrees(math.atan((58 if u < 0.62 else 20) * k / w))
        x = x0 + 40 + f * (w - 40)
        if u < 0.58:
            train(a, x, y0 - (x - x0) * 58 * k / w * max(q, 0.05), deg * max(q, 0.05), 0.55, WHITE)
        else:
            train(a, x, y0 - (x - x0) * 20 * k / w, deg, 0.55, WHITE)
        line(a, [(50, y0), (940, y0)], GREY, 6, halo=False)
        put(a, 60, 960, "高さを強調した模式図", 46, GREY, 1, "l")
        return a
    if j == 2:
        lap = line0[(line0[:, 0] >= LOW) & (line0[:, 0] <= HIGH_KM)]
        near = line0[(line0[:, 0] > 2.4) & (line0[:, 0] < 8.4)]
        cam = drift(fit(lap[:, 3].min(), lap[:, 4].min(), lap[:, 3].max(), lap[:, 4].max(), (230, 300, 800, 960)), u, 0.05)
        a = shot("loop", cam)
        line(a, xy(cam, near[:, 3:5]), mix(ICE, BG, 0.4), 13)
        p = xy(cam, lap[:, 3:5])
        q = seg(u, 0.02, 0.55)
        line(a, p, MINT, 21, max(q, 0.02))
        dot(a, *cut(p, 0, max(q, 0.02))[-1], 23, WHITE)
        put(a, 60, 110, f"1周 {2.6 * q:.1f}km", 100, MINT, 1, "l")
        g = seg(u, 0.55, 0.68)
        if g > 0:
            ring(a, *p[0], 60 + 8 * math.sin(u * 30), WHITE, 9)
            put(a, 60, 235, "40m以上も上", 100, WHITE, g, "l")
        return a
    if j == 3:
        a = blank()
        x = np.linspace(0, 1080, 220)
        top = lambda v: 850 - 560 * np.exp(-(((v - 520) / 235) ** 2)) + 9 * np.sin(v / 19)  # noqa: E731
        poly(a, np.vstack([np.stack([x, top(x)], 1), [(1080, 1080), (0, 1080)]]), LAND)
        low, high = 760, 560
        def bore(y, q, c):
            inside = x[top(x) < y]
            x0, x1 = inside[0], inside[-1]
            if q > 0:
                line(a, [(x0, y), (x0 + (x1 - x0) * q, y)], c, 40, halo=False)
                line(a, [(x0, y), (x0 + (x1 - x0) * q, y)], BG, 24, halo=False)
            return x0, x1
        lo = bore(low, seg(u, 0.0, 0.25), CORAL)
        hi = bore(high, seg(u, 0.4, 0.62), MINT)
        put(a, 520, low + 78, "低い所は長い", 84, CORAL, seg(u, 0.1, 0.2))
        put(a, 520, 170, "高い所は短い", 100, MINT, seg(u, 0.48, 0.58))
        f = (u * 1.4) % 1
        if u < 0.4:
            dot(a, lo[0] + (lo[1] - lo[0]) * f, low, 17, WHITE)
        else:
            dot(a, hi[0] + (hi[1] - hi[0]) * min(1, max(0, (u - 0.5) / 0.45)), high, 17, WHITE)
        put(a, 60, 1015, "模式図", 46, GREY, 1, "l")
        return a
    if j == 4:
        a = blank()
        q = seg(u, 0.0, 0.42)
        put(a, 490, 270, f"{9.7 * q:.1f}km", 230, WHITE, 1)
        box(a, 60, 520, 940, 760, LAND)
        box(a, 60, 580, 60 + 880 * max(q, 0.02), 760, BG)
        f = seg(u, 0.05, 1.0)
        train(a, 240 + 520 * f, 752, 0, 1.0, ICE)
        put(a, 490, 900, "開業時は日本一", 110, MINT, seg(u, 0.5, 0.64))
        return a
    cam = drift(fit(138.955, 36.785, 139.006, 36.84, (60, 60, 940, 1010)), u, 0.05)
    a = shot("minakami", cam)
    n = joetsu(True)
    p, t = xy(cam, line0[:, 3:5]), xy(cam, n[:, 3:5])
    line(a, p, mix(ICE, BG, 0.45), 11)
    m = n[:, 0] < 3.6
    q = max(0.03, seg(u, 0, 0.45))
    line(a, t[m], WHITE, 17, q)
    dot(a, *cut(t[m], 0, q)[-1], 23, WHITE)
    ask(a, 300, 420, 330, WHITE, seg(u, 0.4, 0.52), u)
    put(a, 60, 110, "新潟行き", 104, WHITE, 1, "l")
    return a


# ---- 名古屋から京都へ
def turn_north(j, u):
    st = s.lonlat("東海道", "名古屋", "京都")
    track = between("東海道", "名古屋", "京都")
    wide = fit(135.72, 34.72, 136.93, 35.5, (80, 130, 900, 930))
    if j in (0, 1, 4):
        cam = drift(wide, u, 0.04)
        a = shot("again-seki", cam)
        p, e = xy(cam, track), xy(cam, st)
        x, y = xy(cam, SEKI)
        straight = lambda f, c=WHITE, w=10: line(a, e, c, w, f, DASH)  # noqa: E731
        if j == 0:
            straight(1, mix(WHITE, BG, 0.25))
            line(a, p, ICE, 17)
            run(a, p, 0.05 + 0.95 * u, w=17)
            ask(a, 300, 270, 300, WHITE, 1, u)
        elif j == 1:
            line(a, p, mix(ICE, BG, 0.5), 11)
            q = seg(u, 0, 0.3)
            straight(max(0.03, 0.353 * q if u < 0.45 else 1))
            f = seg(u, 0.4, 0.72)
            if f > 0:
                line(a, cut(e, 0.353, 0.353 + 0.151 * f), CORAL, 34)
            dot(a, *cut(e, 0, max(0.03, 0.353 * q + 0.151 * f))[-1], 23, WHITE)
            put(a, 480, 850, "鈴鹿山脈", 110, HIGH, seg(u, 0.12, 0.24))
            put(a, 480, 975, "12km超のトンネル", 92, CORAL, seg(u, 0.5, 0.62))
        else:
            straight(1, mix(WHITE, BG, 0.3))
            q = max(0.05, seg(u, 0, 0.45))
            line(a, p, ICE, 17, q)
            dot(a, *cut(p, 0, q)[-1], 23, WHITE)
            ring(a, x, y, 55 + 6 * math.sin(u * 24), MINT, 10)
            put(a, x, y - 120, "関ケ原", 110, MINT, 1)
            put(a, 480, 960, "＋約30km", 150, ICE, seg(u, 0.52, 0.66))
            if u > 0.5:
                run(a, p, seg(u, 0.5, 1.05))
        station(a, e[0], "名古屋", 0, 75, 68)
        station(a, e[1], "京都", 0, 75, 68)
        return a
    if j == 2:
        a = blank()
        k = 860 / 13
        for y, km, c, w, t0 in ((330, 12, CORAL, "鈴鹿に要る長さ", -0.1), (740, 9.7, WHITE, "そのころの日本一", 0.25)):
            q = max(seg(u, t0, t0 + 0.25), 0.02)
            put(a, 60, y - 150, w, 84, c, 1, "l")
            box(a, 60, y - 85, 60 + km * k * q, y + 75, c)
            box(a, 60, y - 60, 60 + km * k * q - 10, y + 75, BG)
            put(a, 90, y + 8, "12km超" if km == 12 else "9.7km", 120, c, seg(u, t0 + 0.12, t0 + 0.24), "l")
            f = (u * 0.9 + 0.3 * t0) % 1
            dot(a, 60 + (km * k - 30) * f * q, y + 60, 12, c, 0)
        return a
    if j == 3:
        a = blank()
        q = seg(u, 0.0, 0.5)
        put(a, 480, 190, "目標は5年", 150, WHITE, 1)
        for i in range(5):
            x = 75 + 172 * i
            box(a, x, 330, x + 156, 450, LAND)
            f = min(1, max(0, 5 * q - i))
            box(a, x, 330, x + 156 * f, 450, ICE)
        # 山の下のトンネルは、5 年では反対側に届かない
        v = np.linspace(60, 940, 200)
        top = 900 - 330 * np.exp(-(((v - 500) / 210) ** 2)) + 7 * np.sin(v / 17)
        poly(a, np.vstack([np.stack([v, top], 1), [(940, 980), (60, 980)]]), LAND)
        line(a, [(150, 900), (850, 900)], mix(CORAL, BG, 0.5), 8, 1, (18, 16), False)
        line(a, [(150, 900), (150 + 460 * max(q, 0.03), 900)], CORAL, 34, halo=False)
        cross(a, 500, 760, 130, WHITE, seg(u, 0.6, 0.72), 26)
        if u > 0.6:
            dot(a, 150 + 460 + 8 * math.sin(u * 60), 900, 20, WHITE)
        put(a, 60, 1030, "模式図", 46, GREY, 1, "l")
        return a
    cam = drift(JAPAN, u, 0.05)
    a = shot("japan", cam)
    names = list(r.ENDS)
    now = names[int(u * 9) % len(names)]
    for n in names:
        line(a, xy(cam, between(n, *r.ENDS[n])), ICE if n == now else mix(ICE, BG, 0.55), 18 if n == now else 10)
    ask(a, 300, 330, 400, WHITE, 1, u)
    return a


def scene(name, j, u):
    s.lowland(("again-seki",))
    return Image.fromarray({"snow-tunnel": snow_tunnel, "turn-north": turn_north}[name](j, u))
