"""像のまわりの地理院の標高タイル dem_png を、共有の置き場 tmp/.cache/gsi に、ゆっくり集める。
使い方 (リポジトリの一番上で、systemd-run の上限を付けて): python3 -I projects/_ideas/giant-statues/trial/01_fetch_dem.py 11 100
statues.csv の緯度と経度を読む。C (40 m 以上) は引数の半径 km、ほかはその半分。404 (海) は空のファイルで残す。
データ: 国土地理院 標高タイル dem_png (出典を書けば使える)。"""
import csv, math, sys, time
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
from plateau_pp.gsi_footprints import _cached, default_fetch  # noqa: E402
z = int(sys.argv[1]); R = float(sys.argv[2]); n = 2 ** z
def xy(lon, lat): return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
T = set()
for r in csv.DictReader(open(Path(__file__).parent / 'statues.csv')):
    if not r['lat']: continue
    la, lo = float(r['lat']), float(r['lon']); k = R if float(r['total_m']) >= 40 else R / 2
    dy = k / 111; dx = k / (111.3 * math.cos(math.radians(la)))
    a = xy(lo - dx, la + dy); b = xy(lo + dx, la - dy)
    T |= {(x, y) for x in range(int(a[0]), int(b[0]) + 1) for y in range(int(a[1]), int(b[1]) + 1)}
c = 0
def slow(u):
    global c
    c += 1; time.sleep(0.12); return default_fetch(u)
for i, (x, y) in enumerate(sorted(T)):
    _cached(REPO / 'tmp/.cache/gsi', f'dem_png/{z}/{x}/{y}.png', f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{z}/{x}/{y}.png', slow)
print('== done ==', z, 'tiles', len(T), 'fetched', c)
