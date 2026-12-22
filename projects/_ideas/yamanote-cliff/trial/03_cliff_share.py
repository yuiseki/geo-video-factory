"""How much of each line runs at the foot of a cliff, under several definitions, and against shifted copies.

データ: 02_profile.py の yamanote_sections.npz (20 m ごと、左右 300 m の地面の高さ)
方法: 線路の真下の地面の高さを基準にして、左右の地面との差で分ける。
  - 定義 A (おもに使う): 片側の 100〜300 m の地面の中央値が 10 m 以上高く、反対側の中央値は 3 m 高い所まで届かない。
  - 定義 B: 片側の 30〜200 m のいちばん高い所が 10 m 以上高く、反対側のいちばん高い所は 5 m 高い所まで届かない。
  - 定義 C: 定義 A の 10 m を 7 m に下げる。
  - 定義 D: 定義 B を 100 m 以内に狭める (線路のすぐ脇に崖が立つ所だけ)。
  - 定義 E (いちばんゆるい): 100〜300 m の中央値が左右で 10 m 以上違い、線路の高さが低い側に近い (半分より下)。
  残りの地形は、100〜300 m の中央値で分ける。両側が 3 m 以上高い = 谷の底、両側が 3 m 以上低い = 尾根、
  それ以外は、基準の高さが 10 m 未満 = 低地、10 m 以上 = 台地と坂の途中。
  線路の作り方は、20〜60 m の中央値で分ける。両側が 2 m 以上高い = 切り通し、両側が 2 m 以上低い = 盛り土、
  片側だけ高く反対側は低いか同じ = 片側の壁、OSM の橋 = 高架と橋。
  山手線を 8 つの向きに 500、1000、2000 m ずらした写しでも、同じ割合を数える (線が崖を選んだのか、偶然でもそうなるのか)。
注意: 高架橋の所は、線路でなく下の地面が基準。いまの地形なので、明治の後に削った所と盛った所を含む。
出力: 標準出力と REPO/tmp/.cache/route-terrain/yamanote_cliff_share.json
使い方: systemd-run --user --scope -q -p MemoryMax=6G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with shapely --with scipy python -I 03_cliff_share.py
"""
import importlib
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
prof = importlib.import_module("02_profile")
CACHE, STEP = prof.CACHE, prof.STEP
LEGS = {
    "yamanote": ("大崎 渋谷 新宿 池袋 田端 上野 東京 品川 大崎".split(), prof.LOOP),
    "keihin": ("赤羽 田端 上野 東京 品川 大森".split(), prof.KEIHIN),
    "chuo": ("御茶ノ水 飯田橋 四ツ谷 新宿".split(), prof.CHUO),
}


def side(off, rel, lo, hi, fn):
    left, right = (off <= -lo) & (off >= -hi), (off >= lo) & (off <= hi)
    return fn(rel[:, left], axis=1), fn(rel[:, right], axis=1)


def one_sided(pair, high, low):
    a, b = pair
    return (np.maximum(a, b) >= high) & (np.minimum(a, b) < low)


def cliff_masks(off, rel):
    far, wide, near = side(off, rel, 100, 300, np.nanmedian), side(off, rel, 30, 200, np.nanmax), side(off, rel, 30, 100, np.nanmax)
    return {"A": one_sided(far, 10, 3), "B": one_sided(wide, 10, 5), "C": one_sided(far, 7, 3), "D": one_sided(near, 10, 5),
            "E": (np.abs(far[0] - far[1]) >= 10) & (np.maximum(*far) > 0) & (np.maximum(*far) >= -np.minimum(*far))}, far


def runs(mask):
    edge = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0]))
    return [(int(a), int(b)) for a, b in zip(edge[::2], edge[1::2])]


def main():
    data, out = np.load(CACHE / "yamanote_sections.npz"), {}
    for key, (cuts, names) in LEGS.items():
        if f"{key}_z" not in data:
            continue
        get = lambda k: data[f"{key}_{k}"]  # noqa: E731
        off, bed, marks, flag = get("off"), get("bed"), get("marks"), get("flag")
        rel = get("z") - bed[:, None]
        masks, (l, r) = cliff_masks(off, rel)
        n = len(bed)
        setting = np.where(masks["A"], "崖の下", np.where((l >= 3) & (r >= 3), "谷の底", np.where((l <= -3) & (r <= -3), "尾根",
                           np.where(bed < 10, "低地", "台地と坂"))))
        nl, nr = side(off, rel, 20, 60, np.nanmedian)
        works = np.where(flag[:, 0], "トンネル", np.where(flag[:, 1], "高架と橋", np.where((nl >= 2) & (nr >= 2), "切り通し",
                         np.where((nl <= -2) & (nr <= -2), "盛り土", np.where(np.maximum(nl, nr) >= 2, "片側の壁", "平ら")))))
        print(f"\n== {key} {n * STEP / 1000:.1f} km: " + "、".join(f"定義 {k} {m.sum() * STEP / 1000:.2f} km ({m.mean():.1%})" for k, m in masks.items()))
        pos, legs, at = 0, [], []
        for c in cuts:
            pos = names.index(c, pos + 1 if at else 0); at.append(pos)
        for a, b, i, j in zip(cuts, cuts[1:], at, at[1:]):
            s = slice(int(marks[i] / STEP), int(marks[j] / STEP))
            m = s.stop - s.start
            share = lambda arr: {str(k): round(float(v / m), 2) for k, v in sorted(zip(*np.unique(arr[s], return_counts=True)), key=lambda t: -t[1])}  # noqa: E731
            leg = {"leg": f"{a}〜{b}", "km": m * STEP / 1000, "min": float(np.nanmin(bed[s])), "max": float(np.nanmax(bed[s])),
                   "cliff": {k: round(float(v[s].mean()), 3) for k, v in masks.items()}, "setting": share(setting), "works": share(works)}
            legs.append(leg)
            print(f"{leg['leg']} {leg['km']:.1f} km 地面 {leg['min']:.0f}〜{leg['max']:.0f} m 崖 {leg['cliff']}\n   地形 {leg['setting']}\n   作り {leg['works']}")
        km = marks / 1000
        long = [(a * STEP / 1000, b * STEP / 1000) for a, b in runs(masks["A"]) if (b - a) * STEP >= 200]
        print("定義 A の 200 m 以上の 1 続き:", [f"{a:.1f}〜{b:.1f} km ({names[int(np.searchsorted(km, a, 'right')) - 1]} の先、差 {np.nanmedian(np.maximum(l, r)[int(a * 50):int(b * 50)]):.0f} m)" for a, b in long])
        out[key] = {"km": n * STEP / 1000, "cliff_km": {k: float(v.sum() * STEP / 1000) for k, v in masks.items()}, "legs": legs, "runs_A_km": long}

    lon, lat, marks = data["yamanote_lon"], data["yamanote_lat"], data["yamanote_marks"]
    i, j = (int(marks[prof.LOOP.index(s)] / STEP) for s in ("田端", "上野"))
    shifted = []
    for d in (500, 1000, 2000):
        for deg in range(0, 360, 45):
            dx, dy = d * np.sin(np.radians(deg)) / 90400, d * np.cos(np.radians(deg)) / 110940
            pts = [(0, x + dx, y + dy) for x, y in zip(lon, lat)]
            off, z, bed, _, _ = prof.sections(pts)
            m, _ = cliff_masks(off, z - bed[:, None])
            shifted.append({"m": d, "deg": deg, **{k: float(v.mean()) for k, v in m.items()}, "tabata_ueno_A": float(m["A"][i:j].mean())})
    real = {k: v / out["yamanote"]["km"] for k, v in out["yamanote"]["cliff_km"].items()}
    for k in "ABCDE":
        v = np.array([s[k] for s in shifted])
        print(f"ずらした 24 本の定義 {k}: 中央値 {np.median(v):.1%}、範囲 {v.min():.1%}〜{v.max():.1%}、実際の線 {real[k]:.1%}、実際以上の写し {int((v >= real[k]).sum())} 本")
    print("田端〜上野の定義 A、ずらした写し:", sorted((round(s["tabata_ueno_A"], 2), s["m"], s["deg"]) for s in shifted)[-5:])
    out["shifted"] = shifted
    (CACHE / "yamanote_cliff_share.json").write_text(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
