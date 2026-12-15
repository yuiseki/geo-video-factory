"""Check the drainage rasters against published basin areas (国土交通省 河川整備基本方針「流域及び河川の概要」).

Data:   watershed.py の出力、国勢調査 2020 の 1 km メッシュ (流域内人口の参考)。
        公表値は /sata_hdd_24tb/hf_data/__published/mlit-river-basin-overviews の本文から拾った「流域面積」。
Method: 各範囲で、河口の近く (半径 6 km) で、集めた面積がいちばん大きい海岸の画素を選び、そこから 2.5 km 以内の
        海岸の画素に出る陸をすべて 1 つの流域とみなす (河口は数画素の幅がある)。面積は画素の面積の和で、
        経度 135.5 度の継ぎ目をまたぐ流域 (淀川) は main_w と main_e の受け持ち分を足す。
Result: 山あいの水系は公表値の ±5% 前後に入る。関東平野、濃尾平野、仙台平野、新潟平野、筑紫平野の大河は、
        地形だけで流すと隣の河口 (旧江戸川、旧北上川、名古屋港、信濃川、早津江川) へ流れ、公表の河口では小さく出る。
        海の行き先は変わらない (どれも同じ海)。
Output: trial/out/basins.json と標準出力
Usage:  systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with matplotlib python -I basins.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lookup import load_all, lookup, region_of  # noqa: E402
from sea_totals import load_census, mesh_center  # noqa: E402

# name: (mouth lon, lat, published km2, 出典の水系名)
MOUTHS = {
    '利根川': (140.84, 35.745, 16840), '石狩川': (141.36, 43.24, 14330), '信濃川': (139.06, 37.93, 11900),
    '北上川': (141.47, 38.58, 10150), '木曽川': (136.71, 35.03, 9100), '十勝川': (143.68, 42.69, 9010),
    '淀川': (135.42, 34.68, 8240), '阿賀野川': (139.13, 37.97, 7710), '最上川': (139.83, 38.92, 7040),
    '天塩川': (141.66, 44.88, 5590), '阿武隈川': (140.93, 38.10, 5400), '天竜川': (137.81, 34.65, 5090),
    '雄物川': (140.04, 39.71, 4710), '米代川': (140.03, 40.21, 4100), '富士川': (138.63, 35.11, 3990),
    '九頭竜川': (136.13, 36.22, 2930), '筑後川': (130.34, 33.15, 2860), '神通川': (137.22, 36.76, 2720),
    '釧路川': (144.37, 42.98, 2510), '新宮川': (136.00, 33.72, 2251), '吉井川': (134.03, 34.60, 2110),
}


def hav(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, (lon1, lat1, lon2, lat2))
    a = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 6371.0 * 2 * np.arcsin(np.sqrt(a))


def main():
    regions = load_all()
    # area drained by each coast pixel, counting only pixels the region is responsible for
    drained = {}
    for name, reg in regions.items():
        h, w = reg.shape
        acc = np.zeros(len(reg.coast_sea) + 1)
        lon_c, _ = reg.lonlat(np.zeros(w, int), np.arange(w))
        for i0 in range(0, h, 512):
            sub = reg.outlet[i0:i0 + 512]
            rr = np.arange(i0, i0 + sub.shape[0])
            _, lat_r = reg.lonlat(rr, np.zeros_like(rr))
            own = region_of(np.repeat(lon_c[None, :], len(rr), 0).ravel(), np.repeat(lat_r[:, None], w, 1).ravel()
                            ).reshape(sub.shape) == name
            wgt = np.repeat(reg.pixel_km2(rr)[:, None], w, 1)
            acc += np.bincount(sub[own], weights=wgt[own], minlength=len(acc))
        acc[0] = 0
        drained[name] = acc
    code, pref, pop = load_census()
    lon, lat = mesh_center(code)
    _, outlet, names, _, _ = lookup(regions, lon, lat)
    out = {}
    for river, (mlon, mlat, pub) in MOUTHS.items():
        area, p, used = 0.0, 0, None
        for name, reg in regions.items():  # a mouth near 135.5E exists in both main_w and main_e
            d = hav(reg.coast_lon, reg.coast_lat, mlon, mlat)
            near = np.nonzero(d < 6)[0]
            if not len(near):
                continue
            best = near[np.argmax(drained[name][near + 1])]
            group = np.nonzero(hav(reg.coast_lon, reg.coast_lat, reg.coast_lon[best], reg.coast_lat[best]) < 2.5)[0] + 1
            area += float(drained[name][group].sum())
            p += int(pop[(names == name) & np.isin(outlet, group)].sum())
            if used is None or region_of(np.array([mlon]), np.array([mlat]))[0] == name:
                used = [round(float(reg.coast_lon[best]), 4), round(float(reg.coast_lat[best]), 4)]
        out[river] = {'area_km2': round(area), 'published_km2': pub, 'ratio': round(area / pub, 3), 'pop2020': p,
                      'mouth_used': used}
        print(river, out[river])
    (HERE / 'out/basins.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
