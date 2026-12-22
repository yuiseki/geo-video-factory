"""1881-1885: the hilly way from Shinagawa and the flat way from Ueno, measured. Also which side the wall is on.

データ: 01_extract_rail.py の線と駅、02_profile.py の関数と yamanote_sections.npz、国土地理院 標高タイル DEM5A
方法:
  1. 品川〜新宿〜池袋〜赤羽 (1885 年の品川線の道筋。いまの山手線の電車の線と赤羽線で代える) と、
     上野〜王子〜赤羽 (1883 年の道筋。いまの京浜東北線で代える) を比べる。
  2. もとの地形の代わりに、線路の左右 100〜300 m の地面の中央値の平均を使う。200 m の移動平均でならし、登りの合計を出す。
     線路の真下の地面でも同じように出す。もとの地形との差が 3 m 以上の所を、切った所と盛った所として数える。
  3. 赤羽〜上野で、線路の左右のどちらが高いかを数える (上りの向きで、右が西の台地)。
注意: 池袋〜赤羽は、いまは高架の所がある。いまの線路は 1920 年代の複々線化と高架化のあとの位置で、1885 年の線と数十 m ずれる所がある。
      左右の地面も、明治の後に造成されている。登りの合計は、ならす幅で変わるので、比だけを使う。
出力: 標準出力と REPO/tmp/.cache/route-terrain/yamanote_first_plan.json
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely --with scipy python -I 04_first_plan.py
"""
import importlib
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
prof = importlib.import_module("02_profile")
CACHE, STEP = prof.CACHE, prof.STEP
data, out = np.load(CACHE / "yamanote_sections.npz"), {}


def smooth(v, metres):
    v = np.interp(np.arange(len(v)), np.flatnonzero(~np.isnan(v)), v[~np.isnan(v)])
    k = max(int(metres / STEP), 1)
    return np.convolve(np.pad(v, k // 2, mode="edge"), np.ones(k) / k, "valid")[:len(v)]


def sides(off, z):
    return np.nanmedian(z[:, (off <= -100)], axis=1), np.nanmedian(z[:, off >= 100], axis=1)


def report(name, off, z, bed):
    l, r = sides(off, z)
    land = (l + r) / 2
    row = {"km": len(bed) * STEP / 1000}
    for w in (100, 200, 400):
        row[f"climb_land_{w}"] = float(np.maximum(np.diff(smooth(land, w)), 0).sum())
        row[f"climb_bed_{w}"] = float(np.maximum(np.diff(smooth(bed, w)), 0).sum())
    d = bed - land
    row |= {"land_min": float(np.nanmin(smooth(land, 200))), "land_max": float(np.nanmax(smooth(land, 200))),
            "cut": float((d <= -3).mean()), "fill": float((d >= 3).mean()), "deepest": float(np.nanmin(d)), "highest": float(np.nanmax(d))}
    out[name] = row
    print(name, {k: round(v, 2) for k, v in row.items()})
    return smooth(land, 200)


def humps(land, prominence=5.0):
    from scipy.signal import find_peaks
    up, down = find_peaks(land, prominence=prominence)[0], find_peaks(-land, prominence=prominence)[0]
    return [(round(i * STEP / 1000, 1), round(float(land[i]))) for i in up], [(round(i * STEP / 1000, 1), round(float(land[i]))) for i in down]


yz, yb, yo, ym = (data[f"yamanote_{k}"] for k in ("z", "bed", "off", "marks"))
at = lambda n, last=False: int(ym[(len(prof.LOOP) - 1 - prof.LOOP[::-1].index(n)) if last else prof.LOOP.index(n)] / STEP)  # noqa: E731
ways = prof.bridge_gaps(prof.load_ways(CACHE / "yamanote_lines.parquet", "name in ('赤羽線', '東北本線（埼京線）')"))
pts, km, marks = prof.build(ways, "池袋 板橋 十条 赤羽".split(), prof.stations())
off, z, bed, _, _ = prof.sections(pts)
print(f"池袋〜赤羽 {km / 1000:.2f} km")
s = at("品川")
# Shinagawa -> Osaki is at the end of the loop, Osaki -> Ikebukuro at its start
west_z = np.vstack([yz[s:], yz[:at("池袋")], z]); west_b = np.r_[yb[s:], yb[:at("池袋")], bed]
land = report("品川〜新宿〜赤羽", off, west_z, west_b)
print("  山と谷 (品川からの km、m):", *humps(land))
kz, kb, kmk = data["keihin_z"], data["keihin_bed"], data["keihin_marks"]
u = int(kmk[prof.KEIHIN.index("上野")] / STEP)
report("上野〜王子〜赤羽", off, kz[:u][::-1], kb[:u][::-1])
report("池袋〜田端", off, yz[at("池袋"):at("田端")], yb[at("池袋"):at("田端")])
land = report("大崎〜田端", off, yz[:at("田端")], yb[:at("田端")])
print("  山と谷 (大崎からの km、m):", *humps(land))
report("田端〜品川", off, yz[at("田端"):s], yb[at("田端"):s])

l, r = sides(off, kz[:u])
print(f"赤羽〜上野 {u * STEP / 1000:.1f} km: 西が東より 3 m 以上高い {(r - l >= 3).mean():.1%}、10 m 以上高い {(r - l >= 10).mean():.1%}、差の中央値 {np.nanmedian(r - l):.1f} m、西が低い {(r < l).mean():.1%}")
out["akabane_ueno"] = {"west3": float((r - l >= 3).mean()), "west10": float((r - l >= 10).mean()), "median": float(np.nanmedian(r - l))}
for a, b in zip("赤羽 東十条 王子 上中里 田端 西日暮里 日暮里 鶯谷".split(), "東十条 王子 上中里 田端 西日暮里 日暮里 鶯谷 上野".split()):
    q = slice(*(int(kmk[prof.KEIHIN.index(n)] / STEP) for n in (a, b)))
    print(f"  {a}〜{b}: 西 {np.nanmedian(r[q]):.1f} m、線路 {np.nanmedian(kb[q]):.1f} m、東 {np.nanmedian(l[q]):.1f} m、西の 30〜300 m の最高 {np.nanmedian(np.nanmax(kz[q][:, off >= 30], axis=1)):.1f} m")
g = np.abs(np.diff(smooth(yb, 200))[::1]) / STEP * 1000
print(f"山手線の 200 m でならした坂の最大 {g.max():.0f}‰ (大崎から {g.argmax() * STEP / 1000:.1f} km。橋と高架は下の地面なので、線路の坂ではない)")
(CACHE / "yamanote_first_plan.json").write_text(json.dumps(out, ensure_ascii=False))
