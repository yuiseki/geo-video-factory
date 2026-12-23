"""年ごとの順位、直線距離との比、飛行機を入れた順位を出す。再現手順は 01_make_tables.py の冒頭。"""
import csv
from pathlib import Path
from pyproj import Geod

HERE = Path(__file__).parent
TOKYO = (139.767, 35.681)  # 東京駅
G = Geod(ellps="GRS80")
CAP = {r["capital"]: r for r in csv.DictReader(open(HERE / "capitals.csv"))}
TIMES = list(csv.DictReader(open(HERE / "times.csv")))

# 羽田からの最短の便 (分)。ANA 国内線時刻表 2026-10-25〜2027-01-31 [S15]
AIR = {"札幌": ("新千歳", 90), "福岡": ("福岡", 115), "鳥取": ("鳥取", 80), "山口": ("山口宇部", 100),
       "徳島": ("徳島", 80), "高松": ("高松", 80), "松山": ("松山", 95), "高知": ("高知", 85),
       "佐賀": ("佐賀", 120), "大分": ("大分", 100), "熊本": ("熊本", 110), "長崎": ("長崎", 120),
       "宮崎": ("宮崎", 105), "鹿児島": ("鹿児島", 115), "那覇": ("那覇", 165), "秋田": ("秋田", 65),
       "広島": ("広島", 85), "岡山": ("岡山", 80), "和歌山": ("関西", 80), "松江": ("米子", 85),
       "富山": ("富山", 60), "金沢": ("小松", 60)}
# 空港から県庁までの車の分。projects/_ideas/airport-distance の計算 (読むだけ)
ROAD = {"新千歳": 49, "福岡": 7, "鳥取": 11, "山口宇部": 38, "徳島": 21, "高松": 23, "松山": 11,
        "高知": 19, "佐賀": 19, "大分": 53, "熊本": 24, "長崎": 35, "宮崎": 11, "鹿児島": 39, "那覇": 8,
        "秋田": 24, "岡山": 29, "関西": 38, "富山": 12, "小松": 31,
        "米子": 40,   # 米子から松江は仮の値
        "広島": 60}   # 広島空港から県庁は約 51 km、仮の値
TO_HANEDA, WAIT, EXIT = 30, 60, 20  # 東京駅→羽田、出発の前、着いてから車に乗るまで


def km(c):
    r = CAP[c]
    return G.inv(*TOKYO, float(r["lon"]), float(r["lat"]))[2] / 1000


def hm(m):
    return f"{int(m) // 60}:{int(m) % 60:02d}"


def main():
    out = []
    by = {}
    for r in TIMES:
        by.setdefault(int(r["year"]), {})[r["capital"]] = int(r["minutes"])
    for y, d in by.items():
        top = sorted(d.items(), key=lambda t: -t[1])[:8]
        out.append(f"{y}: " + "、".join(f"{c} {hm(m)}" for c, m in top))
    a, b = by[1925], by[2026]
    rows = [(c, km(c), a[c], b[c]) for c in CAP]
    far = [r for r in rows if r[1] >= 300]
    out.append("\nいま、直線 300 km 以上で 1 時間あたりに進む直線距離が短い順")
    for c, k, x, y in sorted(far, key=lambda r: r[1] / r[3]):
        out.append(f"{c} {k:.0f} km {hm(y)} {k / y * 60:.0f} km/h  1925年 {hm(x)} {k / x * 60:.0f} km/h  {x / y:.1f} 倍")
    out.append("\n1925 年からの短縮の倍率 (100 km 以上、小さい順 6 と大きい順 6)")
    # 東京に近い県は終電の値では比べられない (最短より 10 分以上長い) ので 100 km 以上だけ
    s = sorted((r for r in rows if r[1] >= 100), key=lambda r: r[2] / r[3])
    out.append("、".join(f"{r[0]} {r[2] / r[3]:.1f}" for r in s[:6]))
    out.append("、".join(f"{r[0]} {r[2] / r[3]:.1f}" for r in s[::-1][:6]))
    out.append("1925 年より遅い県庁 (100 km 以上): " + ("、".join(r[0] for r in s if r[3] >= r[2]) or "なし"))
    out.append("\n直線の距離の差が 5% 以内で、いまの時間の比が大きい組 (300 km 以上、那覇を除く)")
    p = []
    for i, r in enumerate(far):
        for q in far[i + 1:]:
            if "那覇" in (r[0], q[0]) or abs(r[1] - q[1]) / max(r[1], q[1]) > 0.05:
                continue
            u, v = (r, q) if r[3] > q[3] else (q, r)
            p.append((u[3] / v[3], u, v))
    for t, u, v in sorted(p, reverse=True)[:8]:
        out.append(f"{u[0]} {u[1]:.0f} km {hm(u[3])} / {v[0]} {v[1]:.0f} km {hm(v[3])} = {t:.2f} 倍 (1925 年 {u[2] / v[2]:.2f} 倍)")
    for wait in (30, WAIT, 90):
        best = []
        for c, _, _, rail in rows:
            t = (rail, "鉄道")
            if c in AIR:
                ap, fl = AIR[c]
                t = min(t, (TO_HANEDA + wait + fl + EXIT + ROAD[ap], "飛行機"))
            best.append((t[0], c, t[1]))
        best.sort(reverse=True)
        out.append(f"\n飛行機あり、出発前 {wait} 分: " + "、".join(f"{i}.{c} {hm(m)} {h}" for i, (m, c, h) in enumerate(best[:20], 1)))
    txt = "\n".join(out)
    print(txt)
    (HERE / "out" / "rank.txt").write_text(txt + "\n")


if __name__ == "__main__":
    main()
