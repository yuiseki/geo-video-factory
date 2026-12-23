"""代表の場所のいまの空中写真 (地理院タイル 全国最新写真) に、街の区域と、いまの駅と線路を重ねる。

  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/newtowns-without-rail/trial/05_airphotos.py
タイルは 1 枚ずつ、間をあけて取り、tmp/.cache に残す。出典の表記: 地理院タイル (国土地理院)。
計画の線は描かない。描くのは N02 (2025 年版) の営業中の線路と駅、02_distance.py が作った街の区域だけ。
"""
import io, math, time, urllib.request
from pathlib import Path
import geopandas as gpd, matplotlib, numpy as np
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image
from shapely.geometry import box
plt.rcParams["font.family"] = "Noto Sans CJK JP"
ROOT = Path(__file__).resolve().parents[4]; OUT = Path(__file__).resolve().parent / "out"
C = ROOT / "tmp/.cache/newtowns-without-rail/tiles"; C.mkdir(parents=True, exist_ok=True)
N = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
town = gpd.read_file(ROOT / "tmp/.cache/newtowns-without-rail/towns.geojson").to_crs(4326)
sta = gpd.read_file(N / "N02-25_Station.geojson").to_crs(4326); rail = gpd.read_file(N / "N02-25_RailroadSection.geojson").to_crs(4326)
P = [("chibant", "千葉ニュータウン中央駅の西", 140.108, 35.802, 16), ("shonan", "湘南ライフタウンの中央けやき通り", 139.4355, 35.3705, 15),
     ("tokadai", "桃花台ニュータウンの東の端", 137.004, 35.303, 15), ("tatsumidai", "ちはら台駅から辰巳台・国分寺台へ", 140.150, 35.510, 14),
     ("saito", "彩都西駅の先", 135.5215, 34.8605, 15), ("kohoku", "センター北駅からセンター南駅", 139.5745, 35.5490, 16),
     ("kozoji", "高蔵寺ニュータウンの中心", 137.000, 35.283, 14), ("shidami", "小幡緑地駅の先", 136.995, 35.231, 14)]
Q = [("z_chiba", "千葉ニュータウン中央駅のすぐ西", 140.1125, 35.8019, 18), ("z_shonan", "湘南ライフタウン 中央けやき通り", 139.4455, 35.3675, 16),
     ("z_tokadai1", "桃花台ニュータウンの真ん中", 136.9850, 35.3000, 17), ("z_tokadai2", "桃花台ニュータウンの東の端", 136.9960, 35.2990, 17),
     ("z_tatsumi", "辰巳台東一丁目のあたり", 140.1510, 35.5190, 17), ("z_kokubunjidai", "国分寺台の真ん中", 140.1200, 35.5010, 16),
     ("z_saito", "彩都西駅の北", 135.5195, 34.8585, 17), ("z_inba", "印旛日本医大駅の先", 140.2050, 35.7865, 17)]
def tile(z, x, y):
    f = C / f"{z}_{x}_{y}.jpg"
    if not f.exists():
        try: f.write_bytes(urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg", timeout=30).read())
        except Exception as e: print("無い", z, x, y, e); return Image.new("RGB", (256, 256))
        time.sleep(.15)
    return Image.open(f).convert("RGB")
def xy(lon, lat, z): n = 2**z; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
def lon(x, z): return x / 2**z * 360 - 180
def lat(y, z): return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / 2**z))))
for PP, name in [(P, "airphotos.png"), (Q, "airphotos_zoom.png")]:
    fig, ax = plt.subplots(2, 4, figsize=(28, 15)); H, n = 2, 5
    for a, (k, t, lo, la, z) in zip(ax.flat, PP):
        cx, cy = xy(lo, la, z); x0, y0 = int(cx - H), int(cy - H)
        im = Image.new("RGB", (256 * n, 256 * n))
        for i in range(n):
            for j in range(n): im.paste(tile(z, x0 + i, y0 + j), (256 * i, 256 * j))
        b = (lon(x0, z), lat(y0 + n, z), lon(x0 + n, z), lat(y0, z)); a.imshow(im, extent=(0, n, n, 0))
        def pl(g, **kw):
            for q in getattr(g, "geoms", [g]):
                q = getattr(q, "exterior", q)
                if q.is_empty: continue
                c = np.array([xy(*p[:2], z) for p in q.coords]); a.plot(c[:, 0] - x0, c[:, 1] - y0, **kw)
        for g in town.geometry[town.intersects(box(*b))]: pl(g, color="#ffe14d", lw=1.5)
        for g in rail.geometry[rail.intersects(box(*b))]: pl(g, color="#ff5050", lw=1.2)
        for r in sta[sta.intersects(box(*b))].itertuples():
            pl(r.geometry, color="white", lw=5); c = r.geometry.centroid; u, v = xy(c.x, c.y, z); a.text(u - x0, v - y0, r.N02_005, color="white", fontsize=13, bbox=dict(fc="black", alpha=.6, lw=0))
        a.set_xlim(0, n); a.set_ylim(n, 0); a.set_title(t, fontsize=18); a.axis("off"); im.save(C / f"{k}.png")
    fig.text(.01, .01, "写真: 地理院タイル (国土地理院)。黄 = 街の区域 (2020 年国勢調査の町丁字)、赤 = 営業中の線路、白 = 駅 (国土数値情報 鉄道データ 2025 年)", fontsize=16)
    fig.tight_layout(rect=(0, .03, 1, 1)); fig.savefig(OUT / name, dpi=75)
for f in (Path(__file__).resolve().parent / "out").glob("*.png"):  # 1 枚 1 MB 以下にする
    if f.stat().st_size > 1_000_000: Image.open(f).convert("RGB").quantize(256).save(f, optimize=True)
