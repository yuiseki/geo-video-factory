"""中部の高い所の田が、標高何 m まであるか。

再現: 01_towns.py の冒頭の RUN で動かす。国土数値情報「土地利用細分メッシュ」2021 年版 (L03-b-21、100 m マス、CC BY 4.0) の
1 次メッシュ 5338、5437、5438 の zip を引数に渡す。標高は G04-d (250 m マスの平均)。
土地利用は人工衛星の画像などからの判読なので、1 マスだけの最高値は使わず、人数ではなく面積の割合で読む。
"""
import struct
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[4]
g = pd.read_parquet(REPO / 'tmp/.cache/highest-towns/slope.parquet', columns=['k', 'e'])
r = []
for z in sys.argv[1:]:
    with zipfile.ZipFile(z) as f:
        b = f.read([n for n in f.namelist() if n.endswith('.dbf')][0])
    nr, hl, rl = struct.unpack('<xxxxIHH', b[:12])
    p, off, fl = 32, 1, {}
    while b[p] != 0x0D:
        fl[b[p:p + 11].split(b'\0')[0].decode()] = (off, b[p + 16])
        off += b[p + 16]
        p += 32
    print(z[-12:], nr, fl)
    a = np.frombuffer(b, 'S1', nr * rl, hl).reshape(nr, rl)
    c = [np.char.strip(np.ascontiguousarray(a[:, s:s + n]).view(f'S{n}').ravel().astype(str)) for s, n in list(fl.values())[:2]]
    d = pd.DataFrame(dict(m=c[0], u=c[1]))
    r.append(d[d.u.isin(['0100', '100', '0200', '200'])])
d = pd.concat(r)
q, c = d.m.str[8].astype(int), d.m.str[9].astype(int)
R, C = (q * 0.4).astype(int), (c * 0.4).astype(int)   # 100 m の 10 分割を 250 m の 4 分割へ
d['k'] = d.m.str[:8] + (R // 2 * 2 + C // 2 + 1).astype(str) + (R % 2 * 2 + C % 2 + 1).astype(str)
d = d.merge(g, on='k')
d['use'] = np.where(d.u.str.endswith('100'), '田', '畑など')
for u, x in d.groupby('use'):
    print(u, 'マス', len(x), '上から 1 %、0.1 %', x.e.quantile([.99, .999]).round().tolist())
    print((x.groupby((x.e // 100 * 100).astype(int)).size()).loc[600:].to_string())
