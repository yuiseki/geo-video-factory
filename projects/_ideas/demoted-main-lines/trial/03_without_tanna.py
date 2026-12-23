"""もしも丹那トンネルが無く、東海道本線が御殿場まわりのままなら、東京と大阪の間は何分か。

再現の手順 (リポジトリの根で): 01_routes.py のあとに python3 <このファイル>
入力: tmp/.cache/demoted-main-lines/profiles.json (道筋ごとの距離と標高)
出力: research/without_tanna.csv
考え方: 国府津と沼津の間だけを入れ替え、ほかの区間の時間は変えない。
  距離は公表の 60.2 km と 48.5 km に合わせる。2 km 平均の勾配が 12 (千分率) 以上の所を「坂」とみなす。
  坂の上り、坂の下り、そのほか、の 3 つの速さを、遅い、中くらい、速いの 3 とおり仮に置く (資料の値ではない)。
  熱海まわりは、列車ごとの東京と大阪の間の平均の速さで走るとする (これも仮定)。
  補助の機関車をつなぐ時間、電気の車か蒸気か、途中の駅の停車は入れない。
"""
import json, csv
from pathlib import Path
import numpy as np
P = json.load(open("tmp/.cache/demoted-main-lines/profiles.json"))["国府津-沼津|前"]
s, h = np.array(P["s"]), np.array(P["h"])
u = np.arange(0, s[-1], .05); z = np.interp(u, s, h); g = np.zeros_like(u)
k = 20
g[k:-k] = (z[2 * k:] - z[:-2 * k]) / 2
scale = 60.2 / (len(u) * .05)
up, dn = (g >= 12).sum() * .05 * scale, (g <= -12).sum() * .05 * scale
flat = 60.2 - up - dn
print(f"御殿場まわり: 上り坂 {up:.1f} km、下り坂 {dn:.1f} km、ほか {flat:.1f} km (下り列車の向き)")
rows = []
# 列車, 東京と大阪の間の分, 坂の上り/下り/ほか の速さ (時速 km) 3 とおり
for name, base, v in (("1958 年の電車特急こだま", 410, ((50, 60, 75), (65, 70, 85), (80, 80, 95))), ("1960 年の電車特急こだま", 390, ((50, 60, 75), (65, 70, 85), (80, 80, 95)))):
    a = 48.5 / (556.4 / base)
    for lab, (vu, vd, vf) in zip(("遅い", "中くらい", "速い"), v):
        t = [60 * (x / vu + y / vd + flat / vf) for x, y in ((up, dn), (dn, up))]  # 下り列車、上り列車
        m = sum(t) / 2
        rows.append(dict(列車=name, 実際の分=base, 速さの置き方=lab, 熱海まわりの分=round(a, 1), 御殿場まわりの分=round(m, 1), 増える分=round(m - a), もしもの分=round(base + m - a)))
        print(rows[-1])
print("確かめ算: 特急燕 1930 年 500 分、1934 年 12 月 480 分。差 20 分 (丹那のほかの改良も含む)")
print(f"いまの特急ふじさん 6 号 御殿場 17:23 発、松田 17:50 発 (単線): 25.3 km を 27 分、時速 {25.3/27*60:.0f} km")
# 新幹線なら
print(f"新幹線の時速 270 km で 11.7 km 余分に走る時間 {11.7/270*60:.1f} 分。最急 15 の坂で 455 m を下るのに要る長さ {455/15:.0f} km 以上、御殿場から沼津の線路は 24.7 km")
w = csv.DictWriter(open(Path(__file__).resolve().parents[1] / "research/without_tanna.csv", "w"), rows[0].keys()); w.writeheader(); w.writerows(rows)
