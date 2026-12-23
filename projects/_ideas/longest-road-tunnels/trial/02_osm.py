"""OpenStreetMap の道から、名前のあるトンネルをつないで、両端の位置と長さを出す (手順は 01_tunnels.py の冒頭)。

入力: tmp/.cache/longest-road-tunnels/tun.osm.pbf
  日本の抽出 (2026-08-31、ODbL) から次で作る
  osmium tags-filter <highway の付く道だけの pbf> w/tunnel=yes -o tun.osm.pbf
出力: tmp/.cache/longest-road-tunnels/osm_tunnels.csv (名前ごとの線、端の緯度経度、長さ)
"""
import csv
import math
import subprocess
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/longest-road-tunnels'


def dec(s):
    out, i = '', 0
    while i < len(s):
        if s[i] == '%':
            j = s.index('%', i + 1)
            out += chr(int(s[i + 1:j], 16))
            i = j + 1
        else:
            out += s[i]
            i += 1
    return out


def opl(path):
    nodes, ways = {}, []
    p = subprocess.Popen(['osmium', 'cat', '-f', 'opl', str(path)], stdout=subprocess.PIPE, text=True)
    for line in p.stdout:
        f = line.rstrip('\n').split(' ')
        if f[0][0] == 'n':
            x = next((a[1:] for a in f if a[0] == 'x'), '')
            y = next((a[1:] for a in f if a[0] == 'y'), '')
            if x:
                nodes[int(f[0][1:])] = (float(x), float(y))
        elif f[0][0] == 'w':
            t = next((a[1:] for a in f if a[0] == 'T'), '')
            tags = {dec(k): dec(v) for k, v in (kv.split('=', 1) for kv in t.split(',') if '=' in kv)}
            n = next((a[1:] for a in f[1:] if a[0] == 'N'), '')
            ways.append((int(f[0][1:]), tags, [int(k[1:].split('x')[0]) for k in n.split(',') if k]))
    assert p.wait() == 0
    return nodes, ways


def dist(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return math.hypot((a[0] - b[0]) * k * 111320, (a[1] - b[1]) * 110950)


if __name__ == '__main__':
    nodes, ways = opl(C / 'tun.osm.pbf')
    by = defaultdict(list)
    for w, t, n in ways:
        nm = t.get('tunnel:name') or t.get('name') or ''
        by[(nm, t.get('ref', ''))].append((w, t, [k for k in n if k in nodes]))
    rows = []
    for (nm, ref), ws in by.items():
        # つながる線を 1 本にまとめる
        ws = [w for w in ws if len(w[2]) > 1]
        used = set()
        ends = defaultdict(list)
        for i, w in enumerate(ws):
            ends[w[2][0]].append(i)
            ends[w[2][-1]].append(i)
        for i in range(len(ws)):
            if i in used:
                continue
            comp, st = [], [i]
            used.add(i)
            while st:
                j = st.pop()
                comp.append(j)
                for e in (ws[j][2][0], ws[j][2][-1]):
                    for k in ends[e]:
                        if k not in used:
                            used.add(k)
                            st.append(k)
            L = sum(sum(dist(nodes[a], nodes[b]) for a, b in zip(ws[j][2], ws[j][2][1:])) for j in comp)
            deg = defaultdict(int)
            for j in comp:
                deg[ws[j][2][0]] += 1
                deg[ws[j][2][-1]] += 1
            e = [nodes[k] for k, v in deg.items() if v == 1][:2]
            if len(e) < 2:
                continue
            t = ws[comp[0]][1]
            rows.append([nm, ref, t.get('highway'), round(L), *e[0], *e[1], t.get('foot', ''), t.get('bicycle', ''), t.get('access', ''), ws[comp[0]][0]])
    rows.sort(key=lambda r: -r[3])
    with open(C / 'osm_tunnels.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow('name ref highway length x1 y1 x2 y2 foot bicycle access way'.split())
        w.writerows(rows)
    print(len(rows))
    for r in rows[:70]:
        print(*r, sep='|')
