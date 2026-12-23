"""ケーブルカー 21 線と、答えに使う場所の断面を、国土地理院の 5 m の標高 (無い所は 10 m) で測る。

  $RUN $PY projects/_ideas/steepest-railways/trial/02_places.py      (RUN と PY は 01_measure.py の冒頭と同じ)

線は N02-25 を OSM の線路の上へ 10 m ごとに移した物。トンネルと橋の所は標高を捨てて、印を付ける。
勾配は 100 m (併用軌道と短い坂も同じ) の両端の高さの差。地面の標高なので、公式の数字の裏付けにだけ使い、順位は公式で決める。
結果は tmp/.cache/steepest-railways/places.json。
"""
import importlib.util, json, math, pathlib, time, urllib.request
import numpy as np, shapely
sp = importlib.util.spec_from_file_location("m", pathlib.Path(__file__).with_name("01_measure.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
from PIL import Image
CA = {}
def t5(kind, z, x, y):
    k = (kind, z, x, y)
    if k not in CA:
        p = m.OUT / f"{kind}/{z}/{x}/{y}.png"; q = p.with_suffix(".404"); CA[k] = None
        if not p.exists() and not q.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            try: urllib.request.urlretrieve(f"https://cyberjapandata.gsi.go.jp/xyz/{kind}/{z}/{x}/{y}.png", p)
            except urllib.error.HTTPError: q.touch()
            time.sleep(.2)
        if p.exists():
            t = np.array(Image.open(p).convert("RGB")).astype(np.int64); v = t[..., 0] * 65536 + t[..., 1] * 256 + t[..., 2]
            CA[k] = np.where(v == 2 ** 23, np.nan, np.where(v > 2 ** 23, v - 2 ** 24, v) * .01)
    return CA[k]
def h5(P):
    out = m.elev(P, 14)
    for kind in ("dem5b_png", "dem5a_png"):
        n = 2 ** 15
        for k, (lo, la) in enumerate(P):
            fx = (lo + 180) / 360 * n * 256; fy = (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n * 256; a = t5(kind, 15, int(fx) // 256, int(fy) // 256)
            if a is not None:
                v = a[int(fy) % 256, int(fx) % 256]
                if not np.isnan(v): out[k] = v
    return out
def dist(P): return np.r_[0, np.cumsum(m.G.inv(P[:-1, 0], P[:-1, 1], P[1:, 0], P[1:, 1])[2])]
def grade(d, h, ok, w=100):
    b = (0, 0)
    for i in range(len(d)):
        j = int(np.searchsorted(d, d[i] + w))
        if j < len(d) and ok[i] and ok[j]:
            g = abs(h[j] - h[i]) / (d[j] - d[i]) * 1000
            if g > b[0]: b = (g, i)
    return round(float(b[0])), b[1]
m.STEP = 10
if __name__ == "__main__":
    L, T, tree = m.osm(); F = json.load(open(m.N02))["features"]
    # OSM の抽出に鋼索 (funicular) は無いので、ケーブルカーは N02 の線のまま使う
    res = []
    for k, l in m.lines(("13",)):
        P = m.sample(l); P = np.vstack([P, np.array(l.coords)[-1][:2]]); d, h = dist(P), h5(P); g, i = grade(d, h, ~np.isnan(h))
        res.append(dict(kind="cable", name=" ".join(k), km=round(d[-1] / 1000, 2), dh=round(float(h[-1] - h[0]), 0), mean=round(abs(float(h[-1] - h[0])) / d[-1] * 1000), max100=g, d=d.round(1).tolist(), h=h.round(2).tolist(), P=P.round(6).tolist()))
        print("ケーブル", *[res[-1][x] for x in ("name", "km", "dh", "mean", "max100")])
    B = [("箱根登山 箱根湯本〜強羅", "鉄道線", "小田急箱根", (139.095, 35.225, 139.110, 35.262), None), ("都電 王子駅前〜飛鳥山", "荒川線", "東京都", (139.7345, 35.7485, 139.7395, 35.7545), None),
         ("飯田線 沢渡〜赤木", "飯田線", "東海旅客鉄道", (137.925, 35.775, 137.985, 35.80), None), ("京津線 大谷〜上栄町", "京津線", "京阪電気鉄道", (135.850, 34.985, 135.868, 35.006), None),
         ("宇都宮ライトレール", "宇都宮芳賀ライトレール線", "宇都宮ライトレール", (139.96, 36.53, 140.03, 36.58), None), ("井川線 アプトいちしろ〜長島ダム", "井川線", "大井川鐵道", (138.1440, 35.160, 138.1575, 35.172), None),
         ("桜島線 西九条〜安治川口", "桜島線", "西日本旅客鉄道", (135.445, 34.665, 135.470, 34.690), None), ("神戸電鉄 湊川〜鵯越", "有馬線", "神戸電鉄", (135.125, 34.675, 135.165, 34.72), None)]
    for nm, line, op, (x0, y0, x1, y1), _ in B:
        ls = [l for k, l in m.lines() if k == (op, line)]
        if nm.startswith("箱根"): x0, y0, x1, y1 = 139.02, 35.225, 139.112, 35.262
        if not ls: print("線が無い", nm); continue
        for l in ls:
            P = m.sample(l); Q, st = m.snap(P, L, T, tree); s = (P[:, 0] > x0) & (P[:, 0] < x1) & (P[:, 1] > y0) & (P[:, 1] < y1)
            if s.sum() < 15: continue
            Q, st = Q[s], st[s]; d, h = dist(P[s]), h5(Q); 
            # 路面電車で OSM の線路が見つからない点は、道の上なので地面として読む
            ok = ((st == 0) | ((st == 3) & (("都電" in nm) or ("宇都宮" in nm)))) & ~np.isnan(h); g, i = grade(d, h, ok); g2, i2 = grade(d, h, ok, 200)
            res.append(dict(kind="wheel", name=nm, km=round(d[-1] / 1000, 2), max100=g, max200=g2, d=d.round(1).tolist(), h=h.round(2).tolist(), st=st.tolist(), P=Q.round(6).tolist(), at=i))
            print(nm, res[-1]["km"], "km 100 m の最大", g, "200 m の最大", g2, "地面の割合", round(float(ok.mean()), 2), "高さ", np.nanmin(h), np.nanmax(h), Q[i].round(5).tolist())
    json.dump(res, open(m.OUT / "places.json", "w"), ensure_ascii=False)
