"""PLATEAU の建物 (LOD1 の 3D Tiles) で、候補の周りの建物の高さを測り、物差し B を出す。

データ: PLATEAU カタログ (latest) の <市コード>-bldg-<lod> の tileset (既定 lod2-notexture。LOD1 のタイルは高松シンボルタワーを 61.6 m と低く返し、LOD2 は 152.4 m で公表値 151.3 m に合うため)。タイルは共有キャッシュ REPO/tmp/.cache/plateau-raw/ を通す。
方法: 候補の点から半径 R km の箱に入る葉のタイルを読み、建物ごとの高さ (頂点の上下の幅、cell_heights.feature_heights) と重心を取る。
      候補そのもの = 点から 80 m 以内でいちばん高い建物。
      物差し B = 候補の高さ ÷ 周り (150 m〜1 km、150 m〜3 km) の建物の高さの 95 パーセンタイル。
      ほかに、周りで 2 番目に高い建物までの距離と高さ、半分以上の高さの建物の数を出す。
出力: trial/out/plateau_<名前>.json
使い方: systemd-run ... uv run --no-project --with DracoPy --with numpy --with pillow python -I trial/06_plateau_surroundings.py <名前> <市コード> <lon> <lat> [R_km] [lod]
"""
import json, math, sys
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
sys.path.insert(0, f'{REPO}/packages/pipeline')
from plateau_pp.cell_heights import feature_heights

name, code, lon, lat = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
R = float(sys.argv[5]) if len(sys.argv) > 5 else 3.0
LOD = sys.argv[6] if len(sys.argv) > 6 else 'lod2-notexture'
url = f'https://api.plateauview.mlit.go.jp/datacatalog/3dtiles/{code}-bldg-{LOD}-latest/tileset.json'
dlat = R / 110.95; dlon = R / (111.32 * math.cos(math.radians(lat)))
feats = feature_heights(url, [lon - dlon, lat - dlat, lon + dlon, lat + dlat])
rows = []
for gid, f in feats.items():
    x = (f['lonlat'][0] - lon) * 111320 * math.cos(math.radians(lat)); y = (f['lonlat'][1] - lat) * 110950
    rows.append((math.hypot(x, y), f['height'], gid))
near = [r for r in rows if r[0] <= 80]
target = max(near, key=lambda r: r[1])
H = target[1]
def p95(v):
    v = sorted(v); return v[int(0.95 * (len(v) - 1))] if v else None
ring1 = [h for d, h, _ in rows if 150 < d <= 1000]; ring3 = [h for d, h, _ in rows if 150 < d <= R * 1000]
others = sorted([r for r in rows if r[0] > 150], key=lambda r: -r[1])
half = sorted([r for r in rows if r[0] > 150 and r[1] >= H / 2])
out = {'name': name, 'tileset': url, 'radius_km': R, 'n_buildings': len(rows), 'H_plateau_m': round(H, 1),
       'p95_1km': round(p95(ring1), 1), 'n_1km': len(ring1), 'p95_3km': round(p95(ring3), 1), 'n_3km': len(ring3),
       'ratio_1km': round(H / p95(ring1), 1), 'ratio_3km': round(H / p95(ring3), 1),
       'tallest_others': [{'h': round(h, 1), 'd_km': round(d / 1000, 2)} for d, h, _ in others[:5]],
       'nearest_half_height_km': round(half[0][0] / 1000, 2) if half else None,
       'share_under_10m_1km': round(sum(1 for h in ring1 if h < 10) / max(len(ring1), 1), 3)}
open(f'{REPO}/projects/_ideas/lonely-towers/trial/out/plateau_{name}.json', 'w').write(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False))
