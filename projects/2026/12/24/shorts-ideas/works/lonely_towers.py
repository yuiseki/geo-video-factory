"""まわりから飛び抜けて高い群馬県庁の 1 本。根拠は projects/_ideas/lonely-towers/research/findings.md と trial/out/plateau_gunma_kencho.json。"""

from kit import *

C_PLT = "建物の高さ：国土交通省 PLATEAU（前橋市）を集計"

WORKS = {
    "gunma-kencho": dict(
        title="群馬県庁は、まわりの建物の何倍高い？",
        sub="群馬県前橋市 ｜ 建物のデータで計算",
        head="まわりの何倍？",
        lines=[
            ("群馬県の県庁は、まわりの建物の、何倍の高さが、あるでしょうか？", "群馬県庁は|まわりの何倍？", "絵は模式図"),
            ("まわり1キロの、100棟のうち5番目に高い建物と比べて、13倍です。", "100棟で5番目の|建物の13倍", f"{C_PLT} ／ 絵は模式図"),
            ("群馬県庁の高さは、建物のデータで、164メートルもあります。", "データでは164m|公表では154m", f"{C_PLT} ／ 棒は同じ縮尺"),
            ("県庁のまわりの建物は、92パーセントが、10メートルより低いのです。", "まわりの92％は|10mより低い", C_PLT),
            ("3キロまで広げて、同じように比べると、差は、18倍になります。", "3キロまで広げると|18倍", C_PLT),
            ("あなたの県の県庁は、まわりの建物の、何倍の高さでしょうか？", "あなたの県の県庁は|何倍高い？", "絵は模式図"),
        ],
        basis=["2 つの物差しで順位が入れ替わる (物差し B)", "13.3 倍 (164.3 m ÷ 周り 1 km の高さの 95 パーセンタイル 12.4 m)", "PLATEAU LOD2 で 164.3 m、公表 153.8 m (既知の値との突き合わせ)、周り 12.4 m", "10 m 未満の建物 91.9% (5,846 棟)", "3 km で 18.3 倍 (95 パーセンタイル 9.0 m、62,118 棟)", "問い"],
        note="建物データの 164.3 m は、公表の高さ (153.8 m) より大きい。公表の高さで割ると 12.4 倍と 17.1 倍。まわりと同じ物差しにするため、データの値どうしで比べた。1.4 km 先のタワーマンションは建物データより新しく、入っていないとみられる",
        description="""前橋市の建物データで、群馬県庁の高さと、まわりの建物の高さを比べました。県庁は164.3メートル。まわり1キロの5846棟は、95パーセントが12.4メートル以下で、県庁はその13.3倍です。まわり3キロの6万2118棟では、95パーセントが9メートル以下で、18.3倍になります。

比べた相手は、まわりの建物を低い順に並べて、95パーセントの所にある高さです。県庁の高さは建物データの値で、屋上の設備などを含むとみられ、公表されている153.8メートルより大きくなっています。まわりと同じデータの値どうしで比べたもので、公表の高さで割ると、12.4倍と17.1倍です。データより新しい建物は入っていません。

出典・素材
建物の高さ　国土交通省 PLATEAU 前橋市の3D都市モデル（CC BY 4.0）を加工 https://www.mlit.go.jp/plateau/""",
    ),
}


def office(a, x, y, h, color="#c9d3e6", u=0.0, w=None):
    """県庁の塔。y は足もと。"""
    w = w or h * 0.2
    box(a, x - w / 2, y - h, x + w / 2, y, color)
    box(a, x - w * 0.36, y - h * 1.035, x + w * 0.36, y - h + 1, mix(color, BG, 0.25))
    n = 33
    for i in range(n):
        yy = y - h * (i + 0.75) / (n + 1)
        c = MINT if int(u * 60) % n == i else mix(color, BG, 0.45)
        line(a, [(x - w * 0.4, yy), (x + w * 0.4, yy)], c, max(3, round(h / 110)), halo=False)


def gunma_kencho(j, u):
    a = blank()
    if j == 0:
        mountain(a, 220, 850, 620, 210, "#33483f")
        mountain(a, 760, 850, 760, 260, "#33483f")
        box(a, 0, 848, 1080, 1080, "#2c3a36")
        for i in range(12):
            house(a, 50 + 84 * i, 850, 0.44)
        office(a, 330, 850, 760, u=u)
        ask(a, 700, 380, 430, WHITE, 1, u)
        put(a, 490, 955, "群馬県庁", 130, WHITE)
        return a
    if j == 1:
        # 高いほうの建物 (12.4 m) を 13 個積む
        box(a, 0, 948, 1080, 1080, "#2c3a36")
        h = 64
        office(a, 220, 950, h * 13.3, u=u)
        n = 13 * seg(u, 0.05, 0.5)
        for i in range(13):
            if i < n:
                y = 950 - h * i
                box(a, 420, y - h + 5, 560, y, MINT if int(u * 26) % 13 != i else WHITE)
                for k in range(3):
                    box(a, 440 + 40 * k, y - h + 20, 460 + 40 * k, y - 18, BG)
        put(a, 770, 400, f"{int(n)}", 330, MINT)
        put(a, 770, 650, "倍", 180, WHITE)
        put(a, 220, 1010, "群馬県庁", 92, WHITE)
        put(a, 940, 1010, "まわりの建物", 70, MINT, 1, "r")
        return a
    if j == 2:
        k = 780 / 164.3
        q = seg(u, 0.02, 0.45)
        box(a, 0, 948, 1080, 1080, "#2c3a36")
        office(a, 230, 950, max(780 * q, 12), u=u, w=165)
        for i in range(5):
            box(a, 440 + 104 * i, 950 - 12.4 * k, 520 + 104 * i, 950, MINT if int(u * 15) % 5 != i else WHITE)
        put(a, 945, 330, f"{164 * max(q, 0.02):.0f}m", 215, WHITE, 1, "r")
        put(a, 690, 800, "12m", 190, MINT, seg(u, 0.35, 0.47))
        put(a, 690, 480, "建物データの値", 72, WHITE)
        put(a, 690, 600, "公表は153.8m", 72, GREY, seg(u, 0.4, 0.5))
        put(a, 230, 1010, "群馬県庁", 92, WHITE)
        put(a, 700, 1010, "5番目の建物", 80, WHITE)
        return a
    if j == 3:
        put(a, 60, 120, "92％", 180, MINT, 1, "l")
        put(a, 940, 130, "10mより低い", 68, WHITE, 1, "r")
        n = 92 * seg(u, 0.03, 0.5)
        for i in range(100):
            x, y = 100 + 86 * (i % 10), 325 + 76 * (i // 10)
            if i < 92:
                on = i < n
                c = WHITE if (u > 0.5 and int(u * 60) % 92 == i) else HIGH if on else LAND
                house(a, x, y, 0.42, c, MINT if on else LAND)
            else:
                building(a, x, y, 44, 66, GREY)
        return a
    if j == 4:
        c = (490, 640)
        q = seg(u, 0.05, 0.45)
        rng = np.random.default_rng(5)
        p = rng.uniform(-1, 1, (900, 2))
        d = np.hypot(p[:, 0], p[:, 1])
        for (x, y), dd in zip(p[d < 1], d[d < 1]):
            on = dd < 0.333 + 0.667 * q
            box(a, c[0] + 385 * x - 6, c[1] + 385 * y - 6, c[0] + 385 * x + 6, c[1] + 385 * y + 6, MINT if on else LAND)
        ring(a, *c, 128, WHITE, 6)
        ring(a, *c, 128 + 257 * q, WHITE, 9)
        dot(a, *c, 62 + 5 * math.sin(u * 22), BG)
        office(a, c[0], c[1] + 45, 100, u=u, w=34)
        put(a, 60, 120, "3キロで", 92, WHITE, 1, "l")
        put(a, 940, 120, "18倍", 200, MINT, seg(u, 0.38, 0.5), "r")
        put(a, 490, 830, "1km", 72, WHITE)
        put(a, 490, 985, "3km", 72, WHITE, seg(u, 0.4, 0.5))
        note(a, x=22, y=1020)
        return a
    box(a, 0, 848, 1080, 1080, "#2c3a36")
    for i in range(12):
        house(a, 50 + 84 * i, 850, 0.44)
    office(a, 490, 850, 260 + 400 * (0.5 - 0.5 * math.cos(u * 8)), "#c9d3e6", u, 120)
    ask(a, 800, 420, 330, MINT, 1, u)
    ask(a, 180, 420, 330, MINT, 1, u + 0.2)
    put(a, 490, 955, "あなたの県庁", 120, WHITE)
    return a
