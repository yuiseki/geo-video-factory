"""Land area and 2020 census population by the sea the rain ends in, a map PNG, and totals by prefecture.

Data:   watershed.py の出力 (REPO/tmp/.cache/watershed-japan/*_z10.npz)、
        国勢調査 2020 の 1 km メッシュ T001100 (人口総数 T001100001。秘匿 '*' は合算先の行に入っているので数値だけ足す)。
Method: 面積は各範囲の陸の画素の面積 (Web メルカトルの画素を緯度で縮めた値) を、lookup.region_of の受け持ちの画素だけ足す。
        人口はメッシュの中心を lookup で引く。都道府県は census の prefecture 列。
Output: trial/out/sea_totals.json、trial/out/seas_map.png
Usage:  systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow --with matplotlib python -I sea_totals.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lookup import load_all, lookup, region_of, SIDE  # noqa: E402
from seas import NAMES  # noqa: E402

CENSUS = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet'
OUT = HERE / 'out'


def mesh_center(code):
    c = np.asarray(code, dtype=np.int64)
    p, u = c // 1000000, c // 10000 % 100
    q, r = c // 1000 % 10, c // 100 % 10
    s, t = c // 10 % 10, c % 10
    lat = p / 1.5 + q / 12 + s / 120 + 1 / 240
    lon = u + 100 + r / 8 + t / 80 + 1 / 160
    return lon, lat


def load_census():
    import duckdb
    con = duckdb.connect()
    rows = con.execute(f"""select KEY_CODE, prefecture, try_cast(T001100001 as bigint) from '{CENSUS}'
                           where try_cast(T001100001 as bigint) is not null""").fetchall()
    code = np.array([int(r[0]) for r in rows])
    pref = np.array([r[1] for r in rows])
    pop = np.array([r[2] for r in rows], dtype=np.int64)
    return code, pref, pop


def main():
    regions = load_all()
    area = {k: 0.0 for k in NAMES}
    colors = {0: (255, 255, 255), 1: (40, 110, 200), 2: (220, 70, 60), 3: (60, 170, 90), 4: (240, 170, 40), 5: (140, 80, 190)}
    for name, reg in regions.items():
        h, w = reg.shape
        rr = np.arange(h)
        km2 = reg.pixel_km2(rr)
        # the pixels this region is responsible for
        cols = np.arange(w)
        lon_c, _ = reg.lonlat(np.zeros(w, int), cols)
        _, lat_r = reg.lonlat(rr, np.zeros(h, int))
        for i0 in range(0, h, 512):
            sub = reg.sea[i0:i0 + 512]
            lat_sub = np.repeat(lat_r[i0:i0 + 512, None], w, 1)
            lon_sub = np.repeat(lon_c[None, :], sub.shape[0], 0)
            own = region_of(lon_sub.ravel(), lat_sub.ravel()).reshape(sub.shape) == name
            for k in NAMES:
                area[k] += float(((sub == k) & own).sum(1) @ km2[i0:i0 + 512])
        # preview at 1/8
        small = reg.sea[::8, ::8]
        img = np.zeros(small.shape + (3,), np.uint8)
        for k, col in colors.items():
            img[small == k] = col
        Image.fromarray(img).save(OUT / f'seas_{name}.png')

    code, pref, pop = load_census()
    lon, lat = mesh_center(code)
    sea, outlet, names, _, _ = lookup(regions, lon, lat)
    sea = np.where(sea == 0, 1, sea)  # 小笠原など範囲外は太平洋
    total = int(pop.sum())
    pop_by = {NAMES[k]: int(pop[sea == k].sum()) for k in NAMES}
    side = np.array([SIDE[int(s)] for s in sea])
    res = {
        'total_pop': total,
        'pop_by_sea': pop_by,
        'pop_side_A_japan_sea_east_china': int(pop[side == 'A'].sum()),
        'pop_side_B_pacific_seto_okhotsk': int(pop[side == 'B'].sum()),
        'area_km2_by_sea': {NAMES[k]: round(v) for k, v in area.items()},
        'by_pref': {},
    }
    for p in sorted(set(pref)):
        m = pref == p
        res['by_pref'][p] = {NAMES[k]: int(pop[m & (sea == k)].sum()) for k in NAMES if pop[m & (sea == k)].sum()}
    (OUT / 'sea_totals.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != 'by_pref'}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
