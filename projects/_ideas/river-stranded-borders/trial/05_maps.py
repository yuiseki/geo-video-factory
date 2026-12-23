"""代表の場所の確認用の地図 (左: 昔の空中写真、右: いまの空中写真に昔の川の跡と境界を重ねる) を作る。

再現の手順 (03 の後):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I 05_maps.py <キャッシュ> <out のフォルダ> <sites.json>
  sites.json は [{"slug","title","lat","lon","z","w","h","old"}]。old は ort_USA10 (1945〜1950 年)、ort_old10 (1961〜1969 年) など。
出典: 国土地理院の地理院タイル (空中写真、地形分類)、国勢調査 2020 の境界、OpenStreetMap の川。
赤紫の線は市区町村の境界、水色は昔の川の跡 (地形分類の旧河道、旧水部)、青の線はいまの川の中心線。
"""
import gzip
import io
import json
import math
import pathlib
import sys
import time
import urllib.error
import urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from PIL import Image
import shapely

C, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
for f in font_manager.findSystemFonts():
    if "NotoSansCJK-Regular" in f or "NotoSansCJKjp-Regular" in f:
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
        break


def px(lon, lat, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - np.arcsinh(np.tan(np.radians(lat))) / math.pi) / 2 * n


def get(layer, z, x, y, ext):
    f = C / "tiles" / layer / f"{z}_{x}_{y}.{ext}"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}", timeout=40).read()
        except urllib.error.HTTPError:
            b = b""
        f.write_bytes(b)
        time.sleep(.1)
    return f.read_bytes()


def mosaic(layer, ext, z, x0, y0, w, h):
    im = Image.new("RGB", (w, h), (22, 22, 29))
    for tx in range(int(x0 // 256), int((x0 + w) // 256) + 1):
        for ty in range(int(y0 // 256), int((y0 + h) // 256) + 1):
            b = get(layer, z, tx, ty, ext)
            if b:
                t = Image.open(io.BytesIO(b)).convert("RGBA")
                im.paste(t, (int(tx * 256 - x0), int(ty * 256 - y0)), t)
    return im


pieces = [json.loads(l) for l in open(C / "classified.jsonl", encoding="utf8")]
for p in pieces:
    p["g"] = shapely.from_wkt(p["wkt"])
riv = []
for l in open(C / "osm/rivers.geojsonseq", encoding="utf8"):
    d = json.loads(l.lstrip("\x1e"))
    if d["properties"].get("name"):
        riv.append((d["properties"]["name"], shapely.LineString(d["geometry"]["coordinates"])))
rt = shapely.STRtree([g for _, g in riv])

for s in json.load(open(sys.argv[3])):
    z, w, h = s["z"], s.get("w", 900), s.get("h", 900)
    cx, cy = px(s["lon"], s["lat"], z)
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    n = 256 * 2 ** z
    lon = lambda x: x / n * 360 - 180
    lat = lambda y: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n))))
    box = shapely.box(lon(x0), lat(y0 + h), lon(x0 + w), lat(y0))
    old = s.get("old")
    fig, ax = plt.subplots(1, 2 if old else 1, figsize=((2 if old else 1) * w / 100, h / 100 + .9), dpi=100, squeeze=False)
    fig.patch.set_facecolor("#16161D")
    ims = ([(old, "png", s.get("oldname", "1945〜1950 年ごろの空中写真"))] if old else []) + [("seamlessphoto", "jpg", "いまの空中写真と、昔の川の跡")]
    for a, (layer, ext, name) in zip(ax[0], ims):
        a.imshow(mosaic(layer, ext, z, x0, y0, w, h), extent=(0, w, h, 0))
        a.set_title(name, color="white", fontsize=15)
        a.axis("off")
        now = layer == "seamlessphoto"
        P = lambda c: np.column_stack(px(c[:, 0], c[:, 1], z)) - [x0, y0]
        if now:
            t0, t1 = px(np.array([box.bounds[0], box.bounds[2]]), np.array([box.bounds[3], box.bounds[1]]), 14)
            for tx in range(int(t0[0] // 256), int(t0[1] // 256) + 1):
                for ty in range(int(t1[0] // 256), int(t1[1] // 256) + 1):
                    b = get("experimental_landformclassification1", 14, tx, ty, "geojson")
                    for ft in json.loads(b)["features"] if b else []:
                        if str(ft["properties"].get("code")) in ("3040201", "3040202", "5010301"):
                            g = shapely.from_geojson(json.dumps(ft["geometry"]))
                            for q in shapely.get_parts(g):
                                if shapely.get_type_id(q) == 3:
                                    a.fill(*P(shapely.get_coordinates(q.exterior)).T, fc="#39d5ff", ec="none", alpha=.45)
            for i in rt.query(box, predicate="intersects"):
                if riv[i][0] == s.get("river"):
                    a.plot(*P(shapely.get_coordinates(riv[i][1])).T, color="#1e64ff", lw=2.5)
        for p in pieces:
            if p["g"].intersects(box):
                for q in shapely.get_parts(p["g"]):
                    if shapely.get_type_id(q) == 3:
                        c = P(shapely.get_coordinates(q.exterior))
                        if now:
                            a.fill(*c.T, fc="#ff2fa0", alpha=.18)
                        a.plot(*c.T, color="#ff2fa0", lw=2.2)
        a.set_xlim(0, w)
        a.set_ylim(h, 0)
    m = 1000 / (40075016.7 * math.cos(math.radians(s["lat"])) / n)
    a.plot([20, 20 + m], [h - 25, h - 25], color="white", lw=5)
    a.text(20, h - 36, "1 km", color="white", fontsize=14)
    fig.suptitle(s["title"], color="white", fontsize=19)
    fig.text(.01, .008, "出典: 国土地理院 (地理院タイル 空中写真、地形分類)、国勢調査 2020 の境界 (e-Stat)、© OpenStreetMap contributors。重ね合わせは独自に作成",
             color="#cccccc", fontsize=9)
    fig.subplots_adjust(0.005, .035, .995, .90, .01)
    fig.savefig(OUT / f"{s['slug']}.png", facecolor=fig.get_facecolor())
    plt.close(fig)
    print(s["slug"], flush=True)
