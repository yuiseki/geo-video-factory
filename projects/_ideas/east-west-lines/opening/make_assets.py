"""冒頭の素材: 1 km メッシュの人口を光らせた透明な PNG (緯度経度の格子、北が上)。

データ: REPO/tmp/.cache/east-west-lines/mesh_muni.parquet (trial/01_mesh_assign.py、2020 年国勢調査 1 km メッシュ)
出力: opening/assets/pop_glow.png (BBOX の範囲、0.01 度の格子)
使い方:
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project -q --with 'duckdb>=1.5.5' --with numpy --with pillow python -I opening/make_assets.py
"""
from pathlib import Path

import duckdb
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
BBOX = (127.5, 30.0, 146.5, 46.0)   # west, south, east, north (沖縄は入れない。本編の地図で別に扱う)
RES = 0.01


def main() -> None:
    w, s, e, n = BBOX
    W, H = round((e - w) / RES), round((n - s) / RES)
    lon, lat, pop = duckdb.connect().execute(
        f"select lon, lat, pop from '{REPO / 'tmp/.cache/east-west-lines/mesh_muni.parquet'}'").fetchnumpy().values()
    x = ((lon - w) / RES).astype(int)
    y = ((n - lat) / RES).astype(int)
    ok = (x >= 0) & (x < W) & (y >= 0) & (y < H)
    acc = np.zeros((H, W))
    np.add.at(acc, (y[ok], x[ok]), pop[ok])
    v = np.log1p(acc) / np.log1p(40000)
    core = Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8))
    c = np.asarray(core, np.float32) / 255
    g1 = np.asarray(core.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255
    g2 = np.asarray(core.filter(ImageFilter.GaussianBlur(5)), np.float32) / 255
    light = np.clip(c * 0.9 + g1 * 1.3 + g2 * 0.9, 0, 1.6)
    warm = np.array([255, 190, 100], np.float32)
    white = np.array([255, 248, 230], np.float32)
    L = light[..., None]
    rgb = np.clip(warm + np.clip(L - 0.7, 0, 1) * (white - warm), 0, 255)
    a = np.clip(light, 0, 1) * 255
    img = np.dstack([rgb, a]).astype(np.uint8)
    out = HERE / "assets" / "pop_glow.png"
    out.parent.mkdir(exist_ok=True)
    Image.fromarray(img).save(out)
    print(out, W, H, "bbox", list(BBOX))


if __name__ == "__main__":
    main()
