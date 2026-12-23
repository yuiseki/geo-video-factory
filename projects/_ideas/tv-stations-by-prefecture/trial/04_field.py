"""03 の後で足した補助の計算。見通しの外へ回り込む電波も入れた、電界の目安。

足した理由: 03 で先に決めた指標 (区域の外の親局が見通せる人の割合) では、徳島は 0.4 % だった。
徳島の人が近畿の放送を見ていた事実 (2006-10-26 会議録) を、親局の見通しだけでは説明できない。
そこで回折の損失を入れて数え直す。後から足した計算なので、しきい値は 1 つに決めず 4 つ並べる。
仮定: 実効の出力はどの送信点も 100 kW、周波数 200 MHz (昔の VHF)、受信は地上 10 m。実際の出力ではない。
  電界 (dBuV/m) = 106.9 + 10 log10(100) - 20 log10(距離 km) - 回折の損失
使い方: python3 trial/04_field.py <mesh_reach.parquet>
"""
import importlib.util, math, sys
from pathlib import Path
import numpy as np, pandas as pd, numba as nb
sp = importlib.util.spec_from_file_location('r', Path(__file__).parent / '03_reach.py'); r = importlib.util.module_from_spec(sp); sp.loader.exec_module(r)
nb.set_num_threads(3)
df = pd.read_parquet(sys.argv[1]); g = r.mosaic()
CASE = [('大阪 生駒山', ['徳島', '和歌山']), ('岡山 金甲山', ['徳島']), ('福岡 福岡タワー', ['佐賀']), ('熊本 金峰山', ['佐賀']),
        ('東京 スカイツリー', ['山梨']), ('長野 美ヶ原', ['山梨']), ('静岡 日本平', ['山梨']), ('石川 観音堂', ['福井']), ('鹿児島 紫原ほか', ['宮崎']), ('熊本 金峰山', ['宮崎']),
        ('岡山 金甲山', ['高知']), ('愛媛 行道山', ['高知']), ('徳島 眉山', ['高知', '和歌山'])]
rows = []
for nm, ps in CASE:
    x, y, snap, h, a, _ = r.S[nm]
    if snap:
        c = [(r.height(g, xx, yy), xx, yy) for yy in np.arange(y - snap / 111, y + snap / 111, .0008) for xx in np.arange(x - snap / 91, x + snap / 91, .001)]
        z, x, y = max(c)
    else: z = r.height(g, x, y)
    for p in ps:
        q = df[df.p == p]; w = q['pop'].to_numpy()
        d, m, L = r.reach(g, x, y, z + h, q.lon.to_numpy(), q.lat.to_numpy(), 150.0, 200.0)
        E = 106.9 + 20 - 20 * np.log10(np.maximum(d, 1000) / 1000) - L
        rows.append(dict(送信=nm, 県=p, 見通し=100 * w[m >= 0].sum() / w.sum(), **{f'{t}dB以上': 100 * w[E >= t].sum() / w.sum() for t in (40, 50, 60, 70)}, 距離の中央=float(np.median(d) / 1000)))
t = pd.DataFrame(rows).round(1); print(t.to_string()); t.to_csv(Path(__file__).parent / 'out/field.csv', index=False)
