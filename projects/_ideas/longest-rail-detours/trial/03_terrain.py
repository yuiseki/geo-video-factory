"""上位の所で、直線の上の地面の高さ、線路の高さ、直線に近い道を通したときのトンネルの長さを見積もる。

再現の手順: 01_measure.py の後に、systemd-run の囲みで実行する。
標高: 地理院タイル dem_png ズーム 14 (10 m メッシュ、国土地理院コンテンツ利用規約、出典を示せば使える)
やり方:
  線路と直線を 100 m ごとに切り、標高を読む。線路の側は、トンネルの上の山の高さも読むので、線路の高さそのものではない。
  直線のトンネル: 駅の地面の高さから出発して、坂を 25‰ (昔の幹線の上限の目安) 以下に保つ線を、動的計画法で全部の高さから探す。
  地面が線路より 20 m 以上高ければトンネル、15 m 以上低ければ橋と数え、その長さの和を最小にする。
  駅と曲がりと地質は考えない。目安であって設計ではない。坂の上限 12‰ と 33‰ でも計算する。
出力: tmp/.cache/longest-rail-detours/terrain.json
"""
import io, json, math, pickle, time, urllib.request
from pathlib import Path
import networkx as nx, numpy as np
from PIL import Image
from pyproj import Geod
C = Path("tmp/.cache/longest-rail-detours"); G = Geod(ellps="GRS80"); Z = 14
SH = [Path(p) for p in ("tmp/.cache/gsi/dem_png/14", "tmp/.cache/demoted-main-lines/dem_png/14", "tmp/.cache/steepest-railways/dem_png/14", "tmp/.cache/longest-straight-rails/dem_png/14")]
geo = pickle.load(open(C/"lines.pkl", "rb"))
P = [("松浦鉄道", "西九州線", "佐世保", "伊万里"), ("松浦鉄道", "西九州線", "佐世保", "蔵宿"), ("松浦鉄道", "西九州線", "松浦発電所前", "潜竜ヶ滝"),
     ("東日本旅客鉄道", "大船渡線", "陸中門崎", "千厩"), ("九州旅客鉄道", "久大線", "湯平", "野矢"),
     ("北海道旅客鉄道", "石勝線", "トマム", "新得"), ("東日本旅客鉄道", "中央線", "岡谷", "小野"), ("東日本旅客鉄道", "磐越西線", "東長原", "堂島"),
     ("四国旅客鉄道", "土讃線", "坪尻", "阿波池田"), ("東日本旅客鉄道", "釜石線", "上有住", "洞泉"), ("四国旅客鉄道", "予土線", "半家", "真土"),
     ("西日本旅客鉄道", "福知山線", "下滝", "柏原"), ("近畿日本鉄道", "吉野線", "壺阪山", "大和上市"), ("西日本旅客鉄道", "芸備線", "備後八幡", "備後西城"),
     ("北海道旅客鉄道", "石北線", "安国", "瀬戸瀬"), ("西日本旅客鉄道", "紀勢線", "和歌山市", "新宮"), ("九州旅客鉄道", "指宿枕崎線", "喜入", "石垣"),
     ("東日本旅客鉄道", "内房線", "蘇我", "安房鴨川"), ("東日本旅客鉄道", "五能線", "東能代", "川部"), ("西日本旅客鉄道", "木次線", "下久野", "出雲大東")]
_t = {}; n_dl = 0
def tile(x, y):
    global n_dl
    if (x, y) in _t: return _t[x, y]
    b = None
    for d in SH + [C/"dem_png/14"]:
        f = d/str(x)/f"{y}.png"
        if f.exists() and f.stat().st_size: b = f.read_bytes(); break
    if b is None:
        f = C/"dem_png/14"/str(x)/f"{y}.png"; f.parent.mkdir(parents=True, exist_ok=True)
        try: b = urllib.request.urlopen(urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/14/{x}/{y}.png", headers={"User-Agent": "terrain-study"}), timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            b = b""
        if b: f.write_bytes(b)
        n_dl += 1; time.sleep(.1)
    if not b: _t[x, y] = np.full((256, 256), np.nan)
    else:
        a = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(int); v = a[..., 0]*65536 + a[..., 1]*256 + a[..., 2]
        _t[x, y] = np.where(v == 8388608, np.nan, np.where(v < 8388608, v, v-16777216)*.01)
    return _t[x, y]
def elev(lon, lat):
    s = 2**Z; X = (lon+180)/360*s; Y = (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*s
    v = tile(int(X), int(Y))[int(Y % 1*256), int(X % 1*256)]; return 0.0 if np.isnan(v) else float(v)
def sample(pts, step=.1):
    d = np.r_[0, np.cumsum([G.inv(*a, *b)[2]/1000 for a, b in zip(pts, pts[1:])])]; x = np.array(pts); s = np.arange(0, d[-1], step)
    q = [(np.interp(t, d, x[:, 0]), np.interp(t, d, x[:, 1])) for t in s]; return s, q, np.array([elev(*p) for p in q])
def tunnel(z, grade, step=100.0, dh=.5):
    """トンネルと橋の長さ (km) と、線路の高さ"""
    h = np.arange(min(z.min(), 0)-5, z.max()+5, dh); k = max(1, int(grade/1000*step/dh)); INF = 1e9
    cost = np.full(len(h), INF); cost[abs(h-z[0]) <= 2] = 0; back = []
    for g in z[1:]:
        pad = np.pad(cost, k, constant_values=INF); w = np.lib.stride_tricks.sliding_window_view(pad, 2*k+1); j = w.argmin(1); m = w[np.arange(len(h)), j]
        d = g-h; c = np.where(d > 20, 1.0, np.where(d < -15, 1.0, 0.0)) + abs(d)*1e-5
        cost = m + c; back.append(np.clip(np.arange(len(h))+j-k, 0, len(h)-1))
    e = np.where(abs(h-z[-1]) <= 2, cost, INF); i = int(e.argmin())
    if e[i] >= INF: return None
    r = [i]
    for b in back[::-1]: r.append(int(b[r[-1]]))
    r = h[r[::-1]]; d = z-r; runs = []; n = 0
    for v in list(d > 20)+[False]:
        if v: n += 1
        elif n: runs.append(n*step/1000); n = 0
    return dict(tunnel=round(sum(runs), 1), longest=round(max(runs, default=0), 1), n=len(runs), bridge=round(float((d < -15).sum())*step/1000, 1), rail=[round(float(x), 1) for x in r], top=round(float(r.max())))
if __name__ == "__main__":
    out = []
    for co, ln, a, b in P:
        g, st = geo[co, ln]; p = nx.dijkstra_path(g, st[a], st[b], weight="w"); s, q, zr = sample(p)
        A, B = st[a], st[b]; D = G.inv(*A, *B)[2]/1000; n = max(2, int(D*10)); c = [A]+list(G.npts(*A, *B, n-1))+[B]; zc = np.array([elev(*x) for x in c])
        L = float(sum(g[u][v]["w"] for u, v in zip(p, p[1:]))); r = dict(co=co, line=ln, a=a, b=b, L=round(L, 1), D=round(D, 1), za=round(zc[0]), zb=round(zc[-1]), chord_max=round(float(zc.max())), rail_ground_max=round(float(zr.max())), need25=round(abs(zc[0]-zc[-1])/25, 1), need12=round(abs(zc[0]-zc[-1])/12, 1))
        for gr in (12, 25, 33): r[f"t{gr}"] = tunnel(zc, gr)
        r["chord"] = [round(float(x), 1) for x in zc]; r["railground"] = [round(float(x), 1) for x in zr]; out.append(r)
        t = r["t25"]; print(ln, a, b, "L", r["L"], "D", r["D"], "駅", r["za"], r["zb"], "直線の最高", r["chord_max"], "線路ぞい最高", r["rail_ground_max"], "落差/25‰ km", r["need25"], "| 25‰", t and (t["tunnel"], t["longest"], t["n"], t["bridge"]), "12‰", r["t12"] and (r["t12"]["tunnel"], r["t12"]["longest"]), "33‰", r["t33"] and (r["t33"]["tunnel"], r["t33"]["longest"]), flush=True)
    json.dump(out, open(C/"terrain.json", "w"), ensure_ascii=False); print("タイル取得", n_dl)
