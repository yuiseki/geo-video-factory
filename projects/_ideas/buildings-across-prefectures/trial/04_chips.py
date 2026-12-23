"""候補の場所を、空中写真と淡色地図に境の線と建物の形を重ねて、並べた画にする (確かめる用。個人の家を含むので C の中だけに置き、公開しない)。

使い方: python3 -I 04_chips.py <C> <list.pkl> <出力の頭の名前> [1 枚あたりの列 3] [行 2]
  list.pkl は [{x, y (EPSG:3857), half (画の半分の幅 m), title}] の一覧。建物は C/cand_gsi.pkl と C/cand_osm.pkl から描く。
左が空中写真、右が淡色地図。赤が都府県界、黄がベクトルタイルの建物、水色が OSM の建物。写真のタイルは 1 枚ずつ順に取る。
"""
import io
import math
import pathlib
import pickle
import sys
import time
import urllib.error
import urllib.request

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image
import shapely

R = 20037508.342789244
for f in font_manager.findSystemFonts():
    if "NotoSansCJK-Regular" in f or "NotoSansCJKjp-Regular" in f:
        font_manager.fontManager.addfont(f)
        plt.rcParams["font.family"] = font_manager.FontProperties(fname=f).get_name()
        break


def get(C, layer, z, x, y, ext):
    f = C / "tiles" / layer / f"{z}_{x}_{y}.{ext}"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        try:
            b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.{ext}", timeout=40).read()
        except urllib.error.HTTPError:
            b = b""
        f.write_bytes(b)
        time.sleep(.05)
    return f.read_bytes()


def mosaic(C, layer, ext, z, box):
    """box (EPSG:3857) を覆うタイルをつないだ画と、その範囲。"""
    w = 2 * R / 2 ** z
    x0, x1 = int((box[0] + R) // w), int((box[2] + R) // w)
    y0, y1 = int((R - box[3]) // w), int((R - box[1]) // w)
    im = Image.new("RGB", (256 * (x1 - x0 + 1), 256 * (y1 - y0 + 1)), (40, 40, 48))
    miss = 0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            b = get(C, layer, z, x, y, ext)
            if b:
                t = Image.open(io.BytesIO(b)).convert("RGB")
                im.paste(t, ((x - x0) * 256, (y - y0) * 256))
            else:
                miss += 1
    return im, (-R + x0 * w, -R + (x1 + 1) * w, R - (y1 + 1) * w, R - y0 * w), miss


def photo(C, box, z):
    """その場所にある、いちばん細かい写真を使う。"""
    while True:
        im, e, miss = mosaic(C, "seamlessphoto", "jpg", z, box)
        if not miss or z <= 15:
            return im, e
        z -= 1


def main():
    C = pathlib.Path(sys.argv[1])
    L = pickle.load(open(sys.argv[2], "rb"))
    col, row = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (3, 2)
    lines = pickle.load(open(C / "border.pkl", "rb"))["lines"]
    lt = shapely.STRtree(lines)
    P = {}
    for m in ("gsi", "osm"):
        if (C / f"cand_{m}.pkl").exists():
            g = [r["geom"] for r in pickle.load(open(C / f"cand_{m}.pkl", "rb"))]
            P[m] = (g, shapely.STRtree(g))
    for s in range(0, len(L), col * row):
        fig, ax = plt.subplots(row, col * 2, figsize=(col * 6.4, row * 3.4), dpi=100, squeeze=False)
        for a in ax.flat:
            a.axis("off")
        for k, r in enumerate(L[s:s + col * row]):
            c = math.cosh(r["y"] / 6378137.0)
            h = r["half"] * c
            box = (r["x"] - h, r["y"] - h, r["x"] + h, r["y"] + h)
            b = shapely.box(*box)
            z = 18 if r["half"] <= 160 else 17
            for j, (im, e) in enumerate([photo(C, box, z), mosaic(C, "pale", "png", z, box)[:2]]):
                a = ax[k // col][(k % col) * 2 + j]
                a.imshow(im, extent=e)
                for m, cl in (("osm", "#26d7ff"), ("gsi", "#ffe600")):
                    if m in P:
                        for i in P[m][1].query(b, predicate="intersects"):
                            for q in shapely.get_parts(P[m][0][i]):
                                a.plot(*q.exterior.xy, color=cl, lw=1.3)
                for i in lt.query(b, predicate="intersects"):
                    a.plot(*lines[i].xy, color="#ff1f3d", lw=1.6)
                if j:
                    a.plot([box[0] + 4 * c, box[0] + 24 * c], [box[1] + 4 * c] * 2, color="k", lw=3)
                    a.text(box[0] + 4 * c, box[1] + 7 * c, "20 m", fontsize=8)
                a.set_xlim(box[0], box[2])
                a.set_ylim(box[1], box[3])
                a.set_title(r["title"] if not j else "", fontsize=10, loc="left")
        fig.subplots_adjust(.003, .003, .997, .95, .02, .1)
        fig.savefig(f"{sys.argv[3]}_{s // (col * row):02d}.png")
        plt.close(fig)
        print(s, flush=True)


if __name__ == "__main__":
    main()
