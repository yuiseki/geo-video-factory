"""埼玉の中山道、木曽谷と神坂峠の古代の道、熊野古道の伊勢路の分かれ道。3 本のショートの線を取り出す。

リポジトリの直下で、メモリの上限を掛けて流す。
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/old-nakasen/trial/01_paths.py
入力: 江戸主要街道データセット edo-road-v4.gpkg と江戸宿場データセット post.geojson (CODH、CC BY 4.0、doi:10.20676/00000452 と 00000477)
データにある線: 中山道 (浦和〜桶川)、熊野街道 (花の窟〜新宮 = 浜街道)。
データに無い線: 古代の東山道 (神坂峠)、古代の吉蘇路、本宮道。資料に名前のある場所を結んだ模式の線で、道の位置は目安。
出力: projects/2026/12/24/shorts-ideas/out/data/on-paths.json (公開リポジトリには入れない)
"""

import json
from pathlib import Path

import geopandas as gpd
import numpy as np

ROOT = Path(__file__).resolve().parents[4]
CODH = ROOT / "tmp/.cache/tokaido-post-town-stations/codh"
OUT = ROOT / "projects/2026/12/24/shorts-ideas/out/data/on-paths.json"

HANA, HAYATAMA = (136.0934, 33.8798), (135.9835, 33.7325)  # 花の窟神社、熊野速玉大社
# 古代の道の通り道。中津川から先は、資料の地名 (神坂峠、阿知、飯田、天竜川ぞいの段丘) と、木曽谷の地名 (鳥居峠を通る説)
MISAKA = [(137.448, 35.479), (137.545, 35.492), (137.6318, 35.4725), (137.700, 35.455), (137.747, 35.444), (137.822, 35.515), (137.895, 35.615), (137.940, 35.720), (137.955, 35.835), (137.985, 35.936), (137.955, 36.080), (137.972, 36.214)]  # fmt: skip
KISO = [(137.448, 35.479), (137.555, 35.530), (137.596, 35.578), (137.612, 35.605), (137.650, 35.680), (137.690, 35.780), (137.693, 35.845), (137.780, 35.930), (137.7965, 35.952), (137.815, 35.968), (137.900, 36.050), (137.955, 36.110)]  # fmt: skip
# 本宮道の通り道。東紀州地域振興公社の地図に名前のある場所。位置は OpenStreetMap (ODbL) と、地図と標高から読んだ目安
HONGU = [
    ("花の窟", 136.0934, 33.8798), ("産田神社", 136.0796, 33.8808), ("金山", 136.0522, 33.8734), ("神木", 136.0259, 33.8671), ("横垣峠", 136.0085, 33.8645),
    ("阪本", 135.9952, 33.8605), ("尾呂志", 135.9820, 33.8540), ("風伝峠", 135.9656, 33.8602), ("矢ノ川", 135.9455, 33.8640), ("大谷", 135.9200, 33.8697),
    ("惣房", 135.8993, 33.8341), ("楊枝川", 135.8893, 33.8299), ("楊枝", 135.8650, 33.8160), ("志古", 135.8578, 33.8145), ("万才峠", 135.8296, 33.8052),
    ("請川", 135.7900, 33.8215), ("大斎原", 135.7740, 33.8342), ("熊野本宮大社", 135.7738, 33.8400),
]  # fmt: skip


def flat(p):
    p = np.asarray(p, float)
    return p * [111.32 * np.cos(np.radians(p[:, 1].mean())), 110.95]


def km(p):
    return float(np.hypot(*np.diff(flat(p), axis=0).T).sum())


def part(p, a, b):
    i, j = (int(np.argmin(np.hypot(*(p - q).T))) for q in (a, b))
    return p[i : j + 1] if i <= j else p[j : i + 1][::-1]


if __name__ == "__main__":
    r = gpd.read_file(CODH / "gpkg/geopackage/edo-road-v4.gpkg")
    way = lambda k: np.array([c[:2] for c in r[r.numbering == k].geometry.iloc[0].coords])  # noqa: E731
    posts = {f["properties"]["id"]: f["geometry"]["coordinates"] for f in json.load(open(CODH / "post.geojson"))["features"]}
    town = {n: posts[k] for n, k in dict(浦和="R002-004", 大宮="R002-005", 上尾="R002-006", 桶川="R002-007").items()}
    road = way("R002")
    omiya = part(road, town["浦和"], town["桶川"])
    f = flat(omiya)
    d = (f[-1] - f[0]) / np.hypot(*(f[-1] - f[0]))
    off = (f - f[0]) @ np.array([d[1], -d[0]])
    print(f"中山道 浦和〜桶川 {km(omiya):.1f} km、直線 {km(omiya[[0, -1]]):.1f} km、直線からのずれ {off.min():.2f}〜{off.max():.2f} km")
    hama = part(way("R516"), HANA, HAYATAMA)
    print(f"浜街道 花の窟〜新宮 {km(hama):.1f} km (熊野街道の線)")
    h = np.array([q[1:] for q in HONGU])
    print(f"本宮道 模式の線 {km(h):.1f} km (実際の道はもっと曲がる)")
    line = way("R516")
    north = part(line, HANA, (136.24, 34.03))
    got = dict(omiya=omiya.tolist(), towns=town, hama=hama.tolist(), iseji=north.tolist(), hongu=h.tolist(),
               hongu_names={q[0]: q[1:] for q in HONGU}, misaka=MISAKA, kiso=KISO)  # fmt: skip
    long = part(road, (139.679, 35.825), (139.52, 36.05))
    got["omiya_long"] = long.tolist()
    OUT.write_text(json.dumps(got, ensure_ascii=False))
