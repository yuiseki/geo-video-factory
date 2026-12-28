"""京都の建物の建った年。根拠は projects/_ideas/city-growth-timelapse/research/findings.md。
点は PLATEAU の京都市の建物 (建築年のある 415,456 棟)。out/data/city-growth-timelapse-kyoto.npz に取り出してある。"""

from kit import *
from moving import kyoto_year

PLA = "国土交通省 PLATEAU 京都市（2025年）を加工"
LAW = "衆議院の答弁書（1950年）"
S_PLA = "建物の位置と建った年　国土交通省 Project PLATEAU「京都市 3D都市モデル」（2025年）を加工 https://www.mlit.go.jp/plateau/"

WORKS = {
    "kyoto-empty-years": dict(
        probe="D",
        title="大きな空襲の無かった京都に、なぜ建物の少ない15年がある？",
        sub="京都市 ｜ 建物が建った年",
        head="なぜ建物が少ない？",
        lines=[
            ("大きな空襲の無かった京都に、なぜ、建物の少ない15年がある？", "空襲の少ない京都に|なぜ空白がある？", PLA),
            ("戦争で、材料も建築も、制限されたからだと、考えられます。", "材料と建築の制限が|理由と考えられる", LAW),
            ("残る建物は、1年に1200トウあまりから、226トウに減ります。", "1年に1248棟から|1年に226棟へ", PLA),
            ("戦争のあとの7年間は、もっと少なく、1年に139トウでした。", "戦争のあとは|1年に139棟", PLA),
            ("建築を制限する決まりは、1950年にも、残っていたのです。", "建築の制限は|1950年にも残る", LAW),
            ("建った年で色を塗ると、あなたの街には、どんなすき間がある？", "あなたの街にも|すき間はある？", PLA),
        ],
        basis=[
            "結果 2 (戦時の空白、1938〜52 年)",
            "結果 2 (資材の統制と建築の制限。推測として言う)",
            "結果 2 (1930〜37 年 年平均 1,248 棟、1938〜45 年 226 棟)。npz で読み直し一致",
            "結果 2 (1946〜52 年 年 139 棟)。npz で読み直し一致",
            "結果 2 (1950 年 2 月の時点でも臨時建築制限規則、衆議院 答弁書)",
            "問いかけ",
        ],
        note="",
        description=f"""京都市に残っている建物を、建った年で数えました。建った年の分かる41万5456棟のうち、1930年から1937年の建物は年に平均1248棟ありますが、1938年から1945年は226棟、1946年から1952年は139棟です。1953年から1960年は857棟に戻ります。

数えたのは、残っている建物だけです。壊された建物は入っていません。およそ5棟に1棟は建った年が分からず、古い建物の年は5年きざみの推定が多いようです。京都にも空襲はありましたが、ほかの大都市のような広い焼け野原にはなりませんでした。戦争中の統制が空白の理由だというのは、時期が重なることからの推測です。

出典・素材
{S_PLA}
建築の制限　衆議院の答弁書（1950年、臨時建築制限規則）""",
    ),
    "kyoto-prewar-share": dict(
        probe="D",
        title="古い街の京都市で、1945年までに建った建物は100棟のうち何棟？",
        sub="京都市 ｜ 建物が建った年",
        head="100棟のうち何棟？",
        lines=[
            ("京都市で、1945年までに建った建物は、100トウのうち何トウ？", "1945年までの建物|100棟のうち何棟？", PLA),
            ("答えは、およそ10トウ。年の分かる、41万トウで数えました。", "およそ10棟|41万棟で数えた", PLA),
            ("古い建物が集まるのは、碁盤の目の街と、伏見のあたりです。", "多いのは|碁盤の目と伏見", PLA),
            ("四条烏丸は28%、大徳寺の南は35%です。", "四条烏丸は28%|大徳寺の南は35%", PLA),
            ("反対に、およそ半分の建物は、平成になってから建ちました。", "およそ半分は|平成に入ってから", PLA),
            ("あなたの街の建物の半分は、何年より後に、建ったでしょうか？", "あなたの街の半分は|何年より後？", PLA),
        ],
        basis=[
            "結果 2 (1945 年以前 43,206 棟、10.4%)",
            "結果 2 (415,456 棟)。npz で読み直し一致",
            "結果 2 (年代ごとの地図: 上京・中京・下京の碁盤の目と伏見の街道沿いに固まる)",
            "three_cities_stats.json (四条烏丸 0.278、紫野 大徳寺の南 0.35。周り 400 m)",
            "結果 2 (中央値 1989 年)。npz で 1989 年以後は 50.8%、仮の値の疑いのある 2024 年を除くと 48%",
            "問いかけ",
        ],
        note="",
        description=f"""京都市に残っている建物のうち、建った年の分かる41万5456棟を数えると、1945年までに建った物は4万3206棟、10.4%でした。まん中の年は1989年です。四条烏丸と大徳寺の南の割合は、まわり400メートルの建物で数えました。

およそ5棟に1棟は建った年が分かりません。古い建物の年は5年きざみの推定が多く、建て替えや改修の年が入っている建物もあるので、割合は目安です。

出典・素材
{S_PLA}""",
    ),
}


@lru_cache(1)
def built():
    z = np.load(HERE / "out/data/city-growth-timelapse-kyoto.npz")
    return np.stack([z["lon"], z["lat"]], 1).astype(float), z["year"]


KYOTO = fit(135.665, 34.918, 135.825, 35.075, (30, 30, 950, 1050))
NORTH = fit(135.715, 34.975, 135.795, 35.055, (30, 30, 950, 1050))


def dots(a, cam, y0, y1, color, s=1):
    """y0 年から y1 年に建った建物を、点で打つ。"""
    p, y = built()
    i, k = np.searchsorted(y, y0), np.searchsorted(y, y1, "right")
    q = np.round(xy(cam, p[i:k])).astype(int)
    q = q[(q[:, 0] >= s) & (q[:, 0] < 1080 - s) & (q[:, 1] >= s) & (q[:, 1] < 1080 - s)]
    c = rgb(color)
    for dx in range(-s, s + 1):
        for dy in range(-s, s + 1):
            a[q[:, 1] + dy, q[:, 0] + dx] = c


@lru_cache(4)
def per_year():
    _, y = built()
    return np.bincount(y, minlength=2031)


def kyoto_empty_years(j, u):
    if j == 0:
        cam = drift(KYOTO, u, 0.06)
        a = blank()
        now = 1900 + int(60 * seg(u, 0, 0.9))
        dots(a, cam, 1800, min(now, 1937), GREY)
        dots(a, cam, 1953, now, GREY)
        dots(a, cam, 1938, min(now, 1952), CORAL)
        put(a, 60, 130, f"{now}年", 200, CORAL if 1938 <= now <= 1952 else WHITE, 1, "l")
        put(a, 60, 960, "京都市の建物", 104, WHITE, 1, "l")
        return a
    a = blank()
    if j == 1:
        line(a, [(30, 950), (950, 950)], GREY, 10, halo=False)
        for i in range(6):  # 積んだ木材が減る
            for k in range(6 - i):
                q = 1 - seg(u, 0.05 + 0.05 * (5 - i), 0.12 + 0.05 * (5 - i)) if i else 1
                if q > 0:
                    x, y = 150 + 66 * k + 33 * i, 910 - 58 * i
                    dot(a, x, y, 31 * q, BROWN, 3)
                    ring(a, x, y, 15 * q, HIGH, 4)
        for d in (0, 1):  # 骨組みだけの家
            line(a, [(620 + 250 * d, 945), (620 + 250 * d, 680)], HIGH, 16, halo=False)
        line(a, [(590, 690), (745, 560), (900, 690)], HIGH, 16, halo=False)
        line(a, [(620, 800), (870, 800)], HIGH, 12, halo=False)
        cross(a, 745, 760, 150 + 8 * math.sin(u * 20), CORAL, seg(u, 0.35, 0.5), 30)
        put(a, 490, 130, "材料が無い", 170, WHITE)
        put(a, 490, 330, "建てられない", 140, CORAL, seg(u, 0.35, 0.5))
    elif j in (2, 3):
        rows = [("30年から", 1248, "1248", GREY), ("38年から", 226, "226", CORAL)]
        if j == 3:
            rows.append(("46年から", 139, "139", CORAL))
        put(a, 60, 110, "1年に建った数", 112, WHITE, 1, "l")
        if j == 2:
            vbars(a, u, rows, base=830, top=400, width=270, size=150, word=92, end=0.5)
        else:
            vbars(a, 1, rows[:2] + [("46年から", 139 * max(seg(u, 0.05, 0.4), 0.01), "", CORAL)], base=830, top=400, width=210, size=112, word=62)
            put(a, 790, 660, "139", 170, CORAL, seg(u, 0.3, 0.42))
        x = 715 if j == 2 else 790
        if u > 0.5 or j == 3:
            d = 22 * abs(math.sin(u * 14))
            y = 470 if j == 2 else 480
            poly(a, [(x - 60, y - 60 + d), (x + 60, y - 60 + d), (x, y + d)], WHITE)
        note(a, "残っている建物だけを数えた")
    elif j == 4:
        put(a, 490, 120, "1950年", 220, WHITE)
        box(a, 190, 280, 790, 1010, HIGH)
        put(a, 490, 400, "建築の制限", 104, WHITE)
        for i in range(6):
            line(a, [(270, 520 + 75 * i), (270 + (440 - 70 * (i % 3)) * max(seg(u, 0.04 * i, 0.04 * i + 0.15), 0.01), 520 + 75 * i)], GREY, 18, halo=False)
        put(a, 490, 830, "まだ有効", 150, CORAL, seg(u, 0.4, 0.55))
        k = int(u * 12) % 6
        if u > 0.4:
            line(a, [(270, 520 + 75 * k), (270 + 440 - 70 * (k % 3), 520 + 75 * k)], WATER, 18, halo=False)
    else:
        n = 26
        for i in range(n):  # 建った年の帯に、すき間がある
            h = 380 + 90 * math.sin(i * 1.3) + 16 * math.sin(u * 20 + i)
            gap = 9 <= i <= 12
            x = 45 + 34.5 * i
            if gap:
                h = 40
            box(a, x, 960 - h, x + 27, 960, CORAL if gap else GREY)
        line(a, [(30, 964), (950, 964)], WHITE, 8, halo=False)
        put(a, 490, 120, "あなたの街は？", 130, WHITE)
        ask(a, 415, 730, 270, WHITE, 1, u)
        note(a, x=930, anchor="r")
    return a


def kyoto_prewar_share(j, u):
    if j in (0, 1):  # 数字と地図の形が一緒に動く冒頭 (moving.py)
        return kyoto_year(j, u)
    a = blank()
    if j == 0:
        cam = drift(KYOTO, u, 0.06)
        dots(a, cam, 1800, 2030, LAND)
        dots(a, cam, 1800, 1800 + int(230 * seg(u, 0, 0.6)), GREY)
        put(a, 60, 130, "京都市の建物", 124, WHITE, 1, "l")
        put(a, 60, 900, "何棟？", 230, MINT, seg(u, 0.3, 0.45), "l")
        return a
    if j == 1:
        n = 10 * seg(u, 0.05, 0.4)
        for i in range(100):
            x, y = 95 + 88 * (i % 10), 1040 - 72 * (i // 10)
            on = i < n
            house(a, x, y, 0.5 + (0.05 * math.sin(u * 20 + i) if on else 0), CORAL if on else LAND, mix(CORAL, BG, 0.3) if on else EDGE)
        put(a, 490, 170, "およそ10棟", 170, CORAL)
        return a
    if j == 2:
        cam = drift(KYOTO, u, 0.06)
        dots(a, cam, 1800, 2030, LAND)
        dots(a, cam, 1800, 1800 + int(145 * seg(u, 0.02, 0.45)), CORAL)
        k, f = xy(cam, (135.757, 35.012)), xy(cam, (135.762, 34.932))
        ring(a, k[0], k[1] - 10, 245 + 6 * math.sin(u * 20), WHITE, 9)
        ring(a, f[0], f[1] - 10, 90 + 6 * math.sin(u * 20), WHITE, 9)
        put(a, 60, 130, "碁盤の目の街", 116, WHITE, seg(u, 0.1, 0.25), "l")
        put(a, f[0] - 120, f[1] - 10, "伏見", 130, WHITE, seg(u, 0.35, 0.5), "r")
        return a
    if j == 3:
        put(a, 490, 110, "1945年までの割合", 104, WHITE)
        for i, (n, v) in enumerate((("四条烏丸", 28), ("大徳寺の南", 35))):
            x = 255 + 470 * i
            q = seg(u, 0.05 + 0.2 * i, 0.28 + 0.2 * i)
            pie(a, x, 480, 205, v / 100, CORAL, LAND, max(q, 0.01))
            put(a, x, 790, f"{v * max(q, 0.02):.0f}%", 190, CORAL)
            put(a, x, 945, n, 84, WHITE)
            t = -math.pi / 2 + 2 * math.pi * v / 100 * ((u * 2) % 1)
            if u > 0.48:
                line(a, [(x, 480), (x + 205 * math.cos(t), 480 + 205 * math.sin(t))], WHITE, 8, halo=False)
        return a
    if j == 4:
        q = seg(u, 0.05, 0.45)
        for i in range(100):
            x, y = 95 + 88 * (i % 10), 1040 - 72 * (i // 10)
            on = i >= 100 - 50 * q
            house(a, x, y, 0.5 + (0.05 * math.sin(u * 20 + i) if on else 0), MINT if on else CORAL if i < 10 else LAND, mix(MINT, BG, 0.4) if on else mix(CORAL, BG, 0.3) if i < 10 else EDGE)
        put(a, 490, 170, "平成から後が半分", 112, MINT)
        return a
    for i in range(6):
        x = 120 + 150 * i
        h = 170 + 50 * ((i * 7) % 4)
        on = i < 3 if int(u * 6) % 2 else i >= 3
        building(a, x, 940, 124, h, MINT if on else LAND, BG if on else None)
    line(a, [(30, 944), (950, 944)], GREY, 10, halo=False)
    put(a, 60, 150, "何年より後？", 150, WHITE, 1, "l")
    y = 1960 + int(u * 40) * 7 % 65
    put(a, 490, 440, f"{y}年？", 200, GREY)
    return a
