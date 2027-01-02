"""全国の鉄道の線を粗くして取り出す (shin_run.py の seikan-slow-tunnel の最後の場面)。国土数値情報 N02-25 (CC BY 4.0)。リポジトリの直下で流す。

  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- python3 projects/_ideas/shin-stations/trial/shin_run_rail.py

出力は projects/2026/12/24/shorts-ideas/out/data/shin-run-rail.json: 新幹線を除く線の列 [[[経度, 緯度], ...], ...]
"""
import importlib.util
import json
from pathlib import Path

import cv2
import numpy as np

spec = importlib.util.spec_from_file_location("paths", Path(__file__).resolve().parents[2] / "line-shapes/trial/01_paths.py")
P = importlib.util.module_from_spec(spec)
spec.loader.exec_module(P)

out = []
for f in json.loads((P.N02 / "N02-25_RailroadSection.geojson").read_text())["features"]:
    if "新幹線" in f["properties"]["N02_003"]:
        continue
    c = np.float32(f["geometry"]["coordinates"])[:, :2]
    c = cv2.approxPolyDP(c[:, None], 0.004, False)[:, 0]
    if len(c) > 1:
        out.append(np.round(c.astype(float), 4).tolist())
(P.OUT / "shin-run-rail.json").write_text(json.dumps(out))
print(len(out), "本", sum(map(len, out)), "点")
