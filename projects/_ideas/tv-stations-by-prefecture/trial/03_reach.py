"""民放の親局から、となりの県のどこまで見通せるか。山だけで区域を分けたらどうなるか (仮の計算)。

使い方 (リポジトリの一番上で、systemd-run の上限を掛けて):
  python3 projects/_ideas/tv-stations-by-prefecture/trial/03_reach.py <T001102.parquet> <municipalities.parquet> <出力の parquet>
データ: 地理院タイル 標高タイル dem_png z10 (tmp/.cache/gsi/dem_png/10、1 画素 約 125 m)、
        令和2年国勢調査 250 m メッシュ人口、行政界 (手元の抽出)。
計算の前に決めたこと:
  送信点は、放送対象地域ごとに民放の親局が使う山か塔を 1 つ。名前は総務省の資料、位置は OpenStreetMap の山頂と塔か地理院の地名検索。
  山頂は半径 snap (km) の中の標高の最高点へ寄せる。アンテナは地上 50 m と置く (高さが分かる塔はその高さ)。
  受信は地上 10 m。電波の曲がりは地球の半径を 4/3 倍にして入れる。相手は 150 km まで。
  見通し = 送信点と受信点の間に地形が 1 つも出ない。ビル、木、送信の向きと出力、混信、周波数の違いは入れない。
  主な指標は「区域の外の民放の親局が 1 つ以上見通せる人の割合」。
  中継局は入れない。岡山と香川は金甲山だけ、鳥取と島根は枕木山と毛無山の 2 つ。
  割り当て = 回折の損失 (Bullington、600 MHz) と距離の損失を足して、いちばん強く届く送信点。全部の送信点の出力が同じと置いた仮の値。
"""
import math, sys
from pathlib import Path
import duckdb, numba as nb, numpy as np
from PIL import Image
REPO = Path(__file__).resolve().parents[4]
Z = 10; X0, X1, Y0, Y1 = 870, 936, 370, 444
RE = 6371000 * 4 / 3
# 名前: (経度, 緯度, 寄せる半径 km, アンテナの地上高 m, 対象の県, 位置の出典)
S = {
 '北海道 手稲山': (141.1932, 43.0766, .5, 50, '北海道', 'OSM'),
 '青森 馬ノ神山': (140.5771, 40.8290, .5, 50, '青森', 'OSM'),
 '岩手 新山': (141.2270, 39.5148, 3, 50, '岩手', 'OSM'),
 '宮城 大年寺山': (140.8781, 38.2402, 0, 100, '宮城', 'OSM'),
 '秋田 大森山': (140.0739, 39.6658, .3, 80, '秋田', 'OSM'),
 '山形 西蔵王': (140.3690, 38.2100, 0, 50, '山形', '概略'),
 '福島 笹森山': (140.3878, 37.6579, .5, 50, '福島', 'OSM'),
 '新潟 弥彦山': (138.8090, 37.7047, .5, 50, '新潟', 'OSM'),
 '富山 呉羽山': (137.1877, 36.7106, .5, 50, '富山', '地理院'),
 '石川 観音堂': (136.6007, 36.5903, 0, 150, '石川', '地理院'),
 '福井 足羽山': (136.2002, 36.0514, .3, 50, '福井', 'OSM'),
 '山梨 坊ヶ峯': (138.6135, 35.5985, 0, 50, '山梨', 'OSM'),
 '長野 美ヶ原': (138.1074, 36.2258, .5, 50, '長野', 'OSM'),
 '静岡 日本平': (138.4655, 34.9743, 0, 50, '静岡', 'OSM'),
 '東京 スカイツリー': (139.8107, 35.7101, 0, 600, '関東', '既知'),
 '愛知 瀬戸': (137.0743, 35.1953, 0, 245, '中京', 'OSM'),
 '大阪 生駒山': (135.6774, 34.6763, 0, 50, '近畿', 'OSM'),
 '鳥取 毛無山': (134.0844, 35.4314, .5, 50, '鳥取島根', 'OSM'),
 '島根 枕木山': (133.1222, 35.5400, .5, 50, '鳥取島根', 'OSM'),
 '岡山 金甲山': (133.9639, 34.5590, .3, 50, '岡山香川', 'OSM'),
 '広島 絵下山': (132.5397, 34.3191, .3, 50, '広島', 'OSM'),
 '山口 大平山': (131.6311, 34.0733, .3, 50, '山口', 'OSM'),
 '徳島 眉山': (134.5164, 34.0609, .3, 50, '徳島', 'OSM'),
 '愛媛 行道山': (132.7600, 33.7628, .3, 50, '愛媛', '地理院'),
 '高知 烏帽子山': (133.5165, 33.5258, .3, 50, '高知', 'OSM'),
 '福岡 福岡タワー': (130.3515, 33.5934, 0, 150, '福岡', 'OSM'),
 '佐賀 八幡岳': (130.0273, 33.2824, .3, 50, '佐賀', 'OSM'),
 '長崎 稲佐山': (129.8493, 32.7534, .3, 50, '長崎', 'OSM'),
 '熊本 金峰山': (130.6389, 32.8139, .3, 50, '熊本', 'OSM'),
 '大分 十文字原': (131.4433, 33.3380, 1, 50, '大分', '地理院'),
 '宮崎 鰐塚山': (131.2695, 31.7688, .5, 50, '宮崎', 'OSM'),
 '鹿児島 紫原ほか': (130.5485, 31.5964, 0, 50, '鹿児島', 'OSM'),
}
A = {p: p for p in '北海道 青森 岩手 宮城 秋田 山形 福島 新潟 富山 石川 福井 山梨 長野 静岡 広島 山口 徳島 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島'.split()}
A |= {p: '関東' for p in '東京 神奈川 埼玉 千葉 茨城 栃木 群馬'.split()} | {p: '中京' for p in '愛知 岐阜 三重'.split()}
A |= {p: '近畿' for p in '大阪 京都 兵庫 滋賀 奈良 和歌山'.split()} | {p: '鳥取島根' for p in ('鳥取', '島根')} | {p: '岡山香川' for p in ('岡山', '香川')}
NCH = dict(関東=5, 中京=4, 近畿=4, 鳥取島根=3, 岡山香川=5, 北海道=5, 福岡=5, 徳島=1, 佐賀=1, 山梨=2, 福井=2, 宮崎=2, 青森=3, 秋田=3, 富山=3, 山口=3, 高知=3, 大分=3)


def mosaic():
    g = np.zeros(((Y1 - Y0) * 256, (X1 - X0) * 256), np.int16)
    for p in (REPO / 'tmp/.cache/gsi/dem_png' / str(Z)).glob('*/*.png'):
        x, y = int(p.parent.name), int(p.stem)
        if X0 <= x < X1 and Y0 <= y < Y1 and p.stat().st_size:
            a = np.asarray(Image.open(p).convert('RGB')).astype(np.int32); v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
            h = np.where(v == 2 ** 23, 0, np.where(v > 2 ** 23, v - 2 ** 24, v)) * .01
            g[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = np.round(h)
    return g


@nb.njit
def px(lo, la):
    n = 2 ** Z * 256
    return (lo + 180) / 360 * n - X0 * 256, (1 - math.log(math.tan(math.radians(la)) + 1 / math.cos(math.radians(la))) / math.pi) / 2 * n - Y0 * 256


@nb.njit
def height(g, lo, la):
    x, y = px(lo, la); c, r = int(x), int(y)
    return float(g[r, c]) if 0 <= r < g.shape[0] and 0 <= c < g.shape[1] else 0.0


@nb.njit
def knife(v):
    return 0.0 if v <= -0.78 else 6.9 + 20 * math.log10(math.sqrt((v - .1) ** 2 + 1) + v - .1)


@nb.njit(parallel=True)
def reach(g, lon0, lat0, htx, lons, lats, step=150.0, f=600.0):
    N = lons.size; dist = np.zeros(N, np.float32); mar = np.zeros(N, np.float32); loss = np.zeros(N, np.float32)
    lam = 299.792 / f; k = math.pi / 180; kx = math.cos(lat0 * k)
    for i in nb.prange(N):
        s = math.sin((lats[i] - lat0) * k / 2) ** 2 + kx * math.cos(lats[i] * k) * math.sin((lons[i] - lon0) * k / 2) ** 2
        D = 2 * math.asin(math.sqrt(s)) * 6371000; dist[i] = D
        hr = height(g, lons[i], lats[i]) + 10
        if D < 1500: mar[i] = 99; continue
        st = -1e9; sr = -1e9; vm = -1e9; q = 1; d = 600.0
        while d < D - 300:
            t = d / D     # 150 km までなら、経度と緯度の直線でも大円とのずれは小さい
            h = height(g, lon0 + (lons[i] - lon0) * t, lat0 + (lats[i] - lat0) * t) + d * (D - d) / (2 * RE)
            a = (h - htx) / d; b = (h - hr) / (D - d)
            if a > st: st = a
            if b > sr: sr = b
            v = (h - (htx * (D - d) + hr * d) / D) * math.sqrt(2 * D / (lam * d * (D - d)))
            if v > vm: vm = v
            d += step
        sl = (hr - htx) / D; mar[i] = (sl - st) * D
        if st < sl: L = knife(vm)
        else:
            db = (hr - htx + sr * D) / (st + sr)
            L = knife((htx + st * db - (htx * (D - db) + hr * db) / D) * math.sqrt(2 * D / (lam * db * (D - db))))
        loss[i] = L + (1 - math.exp(-L / 6)) * (10 + .02 * D / 1000)
    return dist, mar, loss


def main():
    mesh, muni, outp = sys.argv[1:4]; nb.set_num_threads(3)
    con = duckdb.connect(); con.execute("set memory_limit='2GB'; set threads=2; load spatial")
    con.execute(f"""create table m as with t as (select KEY_CODE k, sum(try_cast(T001102001 as bigint)) pop from '{mesh}' where length(KEY_CODE)=10 and try_cast(T001102001 as bigint)>0 group by 1),
     u as (select k,pop,cast(k[1:2] as int) a1,cast(k[3:4] as int) a2,cast(k[5:5] as int) b1,cast(k[6:6] as int) b2,cast(k[7:7] as int) c1,cast(k[8:8] as int) c2,cast(k[9:9] as int)-1 q,cast(k[10:10] as int)-1 r from t)
     select k,pop,a1/1.5+b1/12+c1/120+(q//2)/240+(r//2)/480+1/960 lat,a2+100+b2/8+c2/80+(q%2)/160+(r%2)/320+1/640 lon from u""")
    con.execute(f"create table mu as select pref, city, ward, geometry, bbox from '{muni}'")
    df = con.execute("""select k, any_value(pop)::bigint pop, any_value(lon) lon, any_value(lat) lat, any_value(pref) pref, any_value(city) city from (select m.*, mu.pref, mu.city from m join mu on lon between mu.bbox.xmin and mu.bbox.xmax and lat between mu.bbox.ymin and mu.bbox.ymax
       and st_contains(mu.geometry, st_point(lon,lat))) group by k""").df()
    print('メッシュ', len(df), '人口', df['pop'].sum(), 'もとの人口', con.execute('select sum(pop) from m').fetchone()[0], flush=True)
    df['p'] = [s if s == '北海道' else s[:-1] for s in df.pref]; df['area'] = df.p.map(lambda p: A.get(p, p))
    g = mosaic(); lo = df.lon.to_numpy(float); la = df.lat.to_numpy(float); ar = df.area.to_numpy(); n = len(df)
    best = np.full(n, 1e9, np.float32); who = np.full(n, -1, np.int16); out = np.zeros(n, bool); own = np.zeros(n, bool); outch = {}
    names = list(S); areas = [S[a][4] for a in names]; seen = {}
    for j, nm in enumerate(names):
        x, y, snap, h, a, _ = S[nm]; bz = height(g, x, y)
        if snap:
            for yy in np.arange(y - snap / 111, y + snap / 111, .0008):
                for xx in np.arange(x - snap / 91, x + snap / 91, .001):
                    if height(g, xx, yy) > bz: bz = height(g, xx, yy); x, y = xx, yy
        I = np.flatnonzero(((lo - x) * math.cos(math.radians(y)) * 111.2) ** 2 + ((la - y) * 111.2) ** 2 < 150 ** 2)
        d, m, L = reach(g, x, y, bz + h, lo[I], la[I]); los = m >= 0
        sc = L + 20 * np.log10(np.maximum(d, 1000) / 1000); up = sc < best[I]; best[I[up]] = sc[up]; who[I[up]] = j
        o = (ar[I] != a); out[I] |= los & o; own[I] |= los & ~o
        seen[a] = seen.get(a, np.zeros(n, bool)); seen[a][I] |= los
        t = df.iloc[I][los].groupby('p')['pop'].sum().sort_values(ascending=False).head(6)
        print(nm, f'{x:.4f},{y:.4f}', '地面', int(bz), '見通せる人口', int(df['pop'].to_numpy()[I][los].sum()), {k: int(v) for k, v in t.items()}, flush=True)
    ch = np.zeros(n)
    for a, v in seen.items(): ch += np.where(v & (ar != a), NCH.get(a, 4), 0)
    df['out'] = out; df['own'] = own; df['ch_out'] = ch; df['who'] = who; df['score'] = best
    df['who_area'] = [areas[i] if i >= 0 else '' for i in who]; df['who_name'] = [names[i] if i >= 0 else '' for i in who]
    df.to_parquet(outp)
    w = df['pop']; r = df.assign(o=w * out, c=w * ch, s=w * (df.who_area != df.area), w=w * own).groupby('p')[['pop', 'o', 'c', 's', 'w']].sum()
    r['区域外が見通せる%'] = 100 * r.o / r['pop']; r['区域外の局の数の平均'] = r.c / r['pop']; r['割り当てがよそ%'] = 100 * r.s / r['pop']; r['自分の親局%'] = 100 * r.w / r['pop']
    r = r.drop(columns=['o', 'c', 's', 'w']).drop('沖縄')  # 沖縄は親局を入れていない
    r = r.sort_values('区域外が見通せる%', ascending=False).round(2)
    r.to_csv(Path(__file__).parent / 'out/reach.csv'); print(r.to_string())


if __name__ == '__main__':
    main()
