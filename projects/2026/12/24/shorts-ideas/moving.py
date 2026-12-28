"""冒頭の 2 場面 (0 と 1) で、数字と地図の形を一緒に動かす回の部品。

2027-01 の試験 (projects/_release/_shorts/moving-numbers.md) の 6 本で使う。
1 枚の地図の画素ごとに「その場所が変わる時の値」を持っておき、数字がそこを越えたら色を変える。
"""

import csv
import pickle
from kit import *

OUT = HERE / "out/data"
relief("suwa-basin", 137.98, 35.95, 138.22, 36.15)
relief("numata-basin", 138.93, 36.56, 139.15, 36.78)
SUWA = fit(138.050, 36.014, 138.123, 36.078, (60, 330, 930, 1000))
ALL = fit(129.2, 31.0, 145.7, 45.6, (150, 330, 960, 1040))  # 数字の下に置く日本地図
NUMATA = fit(138.990, 36.605, 139.085, 36.690, (0, 0, 1080, 1080))
KANTO = fit(138.75, 34.95, 140.95, 36.95, (30, 190, 950, 1010))
KYOTO = fit(135.665, 34.918, 135.825, 35.075, (30, 130, 950, 1050))
YEARS, LOW, HIGH_WATER = 300, 300, 375


def saved(name, make):
    """重い計算は 1 度だけにして、out/data に置く。"""
    f = OUT / f"moving-{name}.npz"
    if not f.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        tmp = f.with_suffix(f".{id(make)}.npz")
        np.savez_compressed(tmp, **make())
        tmp.replace(f)
    z = np.load(f)
    return {k: z[k] for k in z.files}


def lonlat(cam):
    """画面の画素の経度と緯度 (1 次元ずつ)。"""
    x0, x1 = xy(cam, [(130, 36), (140, 36)])[:, 0]
    px = np.arange(1080) + 0.5
    la = np.linspace(20, 58, 40000)
    yy = xy(cam, np.stack([np.full(40000, 135.0), la], 1))[:, 1]
    return 130 + (px - x0) * 10 / (x1 - x0), np.interp(px, yy[::-1], la[::-1])


def paint(a, where, color, alpha=1.0):
    a[where] = np.round(a[where] * (1 - alpha) + np.array(rgb(color)) * alpha).astype(np.uint8)


def big(a, value, unit, label="", color=MINT, size=210, y=150):
    """左上の大きな数字。幅が変わっても、単位が揺れないように右をそろえる。label は数字の上ではなく下。"""
    w = r.font(size).getlength(value) + size * 0.12
    put(a, 60, y, value, size, color, 1, "l")
    put(a, 60 + w + 22, y + size * 0.16, unit, round(size * 0.52), WHITE, 1, "l")
    if label:
        put(a, 60, y + size * 0.62 + 50, label, 84, WHITE, 1, "l")


# ---- 諏訪湖: 年が進むと、岸から埋まる
@lru_cache(1)
def suwa():
    def make():
        m = np.zeros((1080, 1080), np.uint8)
        g = max((g for n, g in lakes() if n == "諏訪湖"), key=len)
        cv2.fillPoly(m, [np.round(xy(SUWA, g)).astype(np.int32)], 1)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 5)
        v = np.zeros(d.shape, np.float32)
        on = m > 0
        v[on] = np.argsort(np.argsort(d[on], kind="stable"), kind="stable") / on.sum()  # 岸に近い順
        return dict(v=np.where(on, v, -1))

    return saved("suwa", make)["v"]


def suwa_years(j, u):
    """広さが年に比例して減る模式図。300 年で 0。"""
    year = 200 * u if j == 0 else 200 + 100 * seg(u, 0, 0.6)
    a, v = ground("suwa-basin", SUWA).copy(), suwa()
    paint(a, v >= 0, BROWN)
    paint(a, v >= year / YEARS, ICE)
    if j == 0:
        big(a, f"{year:.0f}", "年後")
        ask(a, 850, 430, 300, WHITE, seg(u, 0.3, 0.4), u)
    else:
        big(a, f"{year:.0f}", "年後")
        put(a, 490, 640, "消えるかも", 150, WHITE, seg(u, 0.45, 0.6))
        run(a, np.array([(60, 860), (930, 860)], float), u, WHITE)
    note(a, "岸から埋まるとした模式図")
    return a


# ---- 沼田ダム: 水面が上がると、湖が広がる
@lru_cache(1)
def numata():
    def make():
        from scipy import ndimage

        z = np.load(REPO / "tmp/.cache/if-numata-dam/lake375.npz")
        h, m, ox, oy = z["h"], z["m"], int(z["ox"]), int(z["oy"])
        n0 = 256 * 2**14
        lat, lon = 36.6360, 139.0330
        sx = int((lon + 180) / 360 * n0) - ox
        sy = int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n0) - oy
        yy, xx = np.nonzero(m)
        s = slice(yy.min(), yy.max() + 1), slice(xx.min(), xx.max() + 1)
        h, m, top, left = h[s], m[s], yy.min(), xx.min()
        level = np.full(h.shape, 999, np.float32)
        for lv in range(HIGH_WATER, LOW - 1, -1):  # 高い水面から下げ、つながっている所だけを残す
            lab, _ = ndimage.label(m & (h <= lv))
            # 種の川の点から半径 40 画素で、いちばん低い所がある塊
            w = h[sy - top - 40 : sy - top + 41, sx - left - 40 : sx - left + 41]
            k = np.unravel_index(np.argmin(np.where(np.isnan(w), 9999, w)), w.shape)
            p = lab[k[0] + sy - top - 40, k[1] + sx - left - 40]
            if p == 0:
                break
            level[lab == p] = lv
        lo, la = lonlat(NUMATA)
        ix = ((lo + 180) / 360 * n0).astype(int) - ox - left
        iy = ((1 - np.arcsinh(np.tan(np.radians(la))) / math.pi) / 2 * n0).astype(int) - oy - top
        ok = (iy[:, None] >= 0) & (iy[:, None] < h.shape[0]) & (ix[None] >= 0) & (ix[None] < h.shape[1])
        v = level[np.clip(iy, 0, h.shape[0] - 1)][:, np.clip(ix, 0, h.shape[1] - 1)]
        return dict(v=np.where(ok, v, 999), low=np.array(level.min()))

    return saved("numata", make)


def numata_water(j, u):
    d = numata()
    low = float(d["low"])
    level = low + (HIGH_WATER - low) * (0.96 * u if j == 0 else 0.96 + 0.04 * seg(u, 0, 0.15))
    a = ground("numata-basin", NUMATA).copy()
    paint(a, d["v"] <= level, ICE, 0.88)
    p = xy(NUMATA, (139.03566, 36.64241))
    under = level >= 333
    dot(a, *p, 24, CORAL)
    put(a, p[0] + 45, p[1], "沼田駅", 100, CORAL if under else WHITE, 1, "l")
    if j == 0:
        big(a, f"{level:.0f}", "m", "水面の標高")
    else:
        pulse(a, p, u, CORAL, 46)
        number(a, u, 42, "m下", 150, 230, CORAL, pre="約", x=420)
    return a


# ---- 高速道路の入口: 距離が伸びると、光る町が増える
@lru_cache(1)
def gates():
    def make():
        with (REPO / "tmp/.cache/farthest-from-expressway/rank.pkl").open("rb") as f:
            m = pickle.load(f)[1].rename(columns={"A": "km"})  # 1 km の升ごとの、高速自動車国道の入口までの道のり
        q = np.round(xy(ALL, m[["lon", "lat"]].to_numpy())).astype(int)
        v = np.full((1080, 1080), 1e6, np.float32)
        d = m["km"].to_numpy(np.float32)
        d = np.where(np.isfinite(d), d, 1e5)
        for i in np.argsort(-d):  # 近い升を上に
            x, y = q[i]
            if 0 <= x < 1079 and 0 <= y < 1079:
                v[y : y + 2, x : x + 2] = d[i]
        o = np.argsort(d)
        return dict(v=v, d=d[o], share=np.cumsum(m["pop"].to_numpy()[o]) / m["pop"].sum())

    return saved("gates", make)


def gates_km(j, u):
    d = gates()
    km = 5.5 * u if j == 0 else 5.5 + 0.6 * seg(u, 0, 0.3)
    a = land(ALL)
    paint(a, d["v"] < 1e6, mix(GREY, BG, 0.45))
    paint(a, d["v"] <= km, MINT)
    if j == 0:
        big(a, f"{km:.1f}", "km以内", "高速の入口から")
        ask(a, 210, 560, 300, WHITE, seg(u, 0.3, 0.4), u)
    else:
        big(a, "約6", "km以内")
        share = 100 * float(np.interp(km, d["d"], d["share"]))
        put(a, 60, 320, f"人口の{share:.0f}%", 120, WHITE, 1, "l")
        run(a, np.array([(60, 410), (560, 410)], float), u, WHITE)
    return a


# ---- 東京タワー: 高さが下がると、見通せる所が減る
HEIGHTS = (300, 173)


@lru_cache(1)
def reach():
    def make():
        import duckdb

        q = duckdb.sql(f"""select lon, lat, pop, m_tt300 hi, m_tt173 lo from '{REPO}/tmp/.cache/tokyo-tower-reach/mesh_reach.parquet'
            where lon between 138 and 141.2 and lat between 34.5 and 37.4 and pop > 0""").df()
        hi, lo = q["hi"].to_numpy(), q["lo"].to_numpy()
        # 見通せなくなる高さ。両端は計算の値、途中は余裕 (m) を直線でつないだ目安
        h = np.where(lo >= 0, 0, np.where(hi < 0, 999, 173 + 127 * -lo / np.maximum(hi - lo, 1e-6)))
        p = np.round(xy(KANTO, q[["lon", "lat"]].to_numpy())).astype(int)
        v = np.full((1080, 1080), np.nan, np.float32)
        for (x, y), k in zip(p, h):
            if 1 <= x < 1079 and 1 <= y < 1079:
                v[y - 1 : y + 2, x - 1 : x + 2] = k
        return dict(v=v, h=h.astype("f4"), pop=q["pop"].to_numpy("f4"))

    return saved("reach", make)


def tower_height(j, u, tower):
    d = reach()
    h = 300 - 127 * (0.92 * u if j == 0 else 0.92 + 0.08 * seg(u, 0, 0.2))
    a = land(KANTO)
    with np.errstate(invalid="ignore"):
        paint(a, (d["v"] < 999) & (d["v"] > h), CORAL)
        paint(a, d["v"] <= h, MINT)
    t = xy(KANTO, (139.74543, 35.65858))
    tower(a, t[0], t[1] + 15, 170 * h / 300)
    box(a, 0, 0, 1080, 235, BG)
    if j == 0:
        put(a, 60, 115, f"{h:.0f}", 210, MINT, 1, "l")
        put(a, 470, 145, "m", 110, WHITE, 1, "l")
        put(a, 940, 145, "高さ", 100, WHITE, 1, "r")
        put(a, 60, 1005, "見通せなくなる所", 84, CORAL, seg(u, 0.25, 0.35), "l")
    else:
        number(a, u, 380, "万人減る", y=115, size=200, color=CORAL, unit_size=110)
        put(a, 60, 1005, "途中の形は目安", 56, WHITE, 1, "l")
        for i in range(3):  # 塔から出る電波
            g = (u * 3 + i / 3) % 1
            ring(a, t[0], t[1] - 80, 30 + 190 * g, mix(WHITE, MINT, g), 7)
    return a


# ---- 合併: 市町村の数が減ると、まとまった所が光る
@lru_cache(1)
def mergers():
    def make():
        import geopandas as gpd

        rows = list(csv.DictReader((IDEAS / "broken-mergers-map/trial/out/what_if.csv").open()))
        now = {q["old_code"]: q["now_code"] for q in rows}
        unit = {q["old_code"]: q["unit"] for q in rows}
        inside, left = {}, {}
        for q in rows:
            inside.setdefault(q["unit"], []).append(q["now_code"])
            left[q["now_code"]] = left.get(q["now_code"], 0) + 1  # まだ組に入っていない、2000 年の市町村の数
        count = len(left)
        when = {}
        for k in sorted((k for k, c in inside.items() if len(set(c)) > 1 or left[c[0]] != len(c)), key=lambda k: (hash_(k), k)):
            count += 1  # 組が 1 つできて、中身が空になったいまの市町村が消える
            for c in inside[k]:
                left[c] -= 1
                count -= left[c] == 0
            when[k] = max(1, 1718 - count, *when.values())
        total = 1718 - count
        g = gpd.read_parquet(REPO / "tmp/.cache/broken-mergers-map/muni2000.parquet")
        g = g.to_crs(4326) if g.crs else g
        nows = {c: i + 1 for i, c in enumerate(sorted(set(now.values())))}
        units = {c: i + 1 for i, c in enumerate(sorted(set(unit.values())))}
        cur, new, v = (np.zeros((1080, 1080), np.int32) for _ in range(3))
        for c, shape in zip(g["old_code"], g.geometry):
            if c not in now:
                continue
            for q in getattr(shape, "geoms", [shape]):
                pts = [np.round(xy(ALL, np.asarray(q.exterior.coords)[:, :2])).astype(np.int32)]
                cv2.fillPoly(cur, pts, nows[now[c]])
                cv2.fillPoly(new, pts, units[unit[c]])
                cv2.fillPoly(v, pts, when.get(unit[c], 9999))
        rim = lambda z: (z != np.roll(z, 1, 0)) | (z != np.roll(z, 1, 1))  # noqa: E731
        return dict(v=v, now=rim(cur), what=rim(new), total=np.array(total))

    return saved("mergers", make)


def hash_(s):
    import hashlib

    return hashlib.sha256(s.encode()).hexdigest()


def merger_count(j, u):
    d = mergers()
    gone = int(d["total"]) * (0.85 * u if j == 0 else 0.85 + 0.15 * seg(u, 0, 0.3))
    a = blank()
    v = d["v"]
    lit = (v > 0) & (v <= gone)
    paint(a, v > 0, LAND)
    paint(a, lit, MINT)
    paint(a, d["now"] & (v > 0) & ~lit, EDGE)
    paint(a, d["what"] & lit, BG)
    big(a, f"{1718 - gone:,.0f}", "市町村", "" if j == 0 else "いまより336減る", size=180)
    if j == 0:
        ask(a, 210, 560, 300, WHITE, seg(u, 0.3, 0.4), u)
    else:
        run(a, np.array([(60, 420), (640, 420)], float), u, WHITE)
    return a


# ---- 京都: 年が進むと、建物が増える
@lru_cache(1)
def shuffled():
    """建物の画面の位置と年を、ばらばらの順にした物。点が重なっても、見える色の割合が棟の割合からずれにくい。"""
    z = np.load(OUT / "city-growth-timelapse-kyoto.npz")
    o = np.random.default_rng(0).permutation(len(z["year"]))
    q = np.round(xy(KYOTO, np.stack([z["lon"], z["lat"]], 1)[o].astype(float))).astype(int)
    on = (q.min(1) >= 1) & (q.max(1) < 1079)
    return q[on], z["year"][o][on]


def buildings(a, year, new):
    q, y = shuffled()
    k = y <= year
    c = np.where((y[k] <= 1945)[:, None], np.array(rgb(CORAL)), np.array(rgb(new))).astype(np.uint8)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            a[q[k, 1] + dy, q[k, 0] + dx] = c


def kyoto_year(j, u):
    a = blank()
    if j == 0:
        year = int(1900 + 45 * seg(u, 0, 0.5) + 80 * seg(u, 0.5, 1))
        buildings(a, year, mix(MINT, BG, 0.45))
        big(a, f"{year}", "年", "建った建物")
        put(a, 940, 1000, "何棟？", 150, WHITE, seg(u, 0.55, 0.65), "r")
    else:
        buildings(a, 2025, mix(MINT, BG, 0.45 + 0.3 * seg(u, 0, 0.3)))
        put(a, 60, 120, "100棟のうち", 110, WHITE, 1, "l")
        big(a, f"約{10 * max(seg(u, 0, 0.4), 0.1):.0f}", "棟", color=CORAL, size=240, y=310)
        run(a, np.array([(60, 1000), (930, 1000)], float), u, CORAL)
    return a
