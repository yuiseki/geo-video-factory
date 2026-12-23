"""1995 年から 2020 年まで、5 年おきの 1 位を追う。

再現の手順: 01 と 02 を流したあと、CACHE と PAST1KM (2000〜2015 年の 1 km メッシュの zip) を入れて python3 07_history.py
1 km の升は全国。ずらす計算は、どの年も 500 m の升を 500 m ずつずらす (年どうしを同じ条件で比べるため)。
250 m ずらしは、250 m メッシュがある 2005 年より後。2005 年と 2010 年の 250 m は政令市と県庁所在市など一部の市だけ。
"""
import os, io, csv, zipfile, glob, importlib.util, numpy as np, pandas as pd
from pathlib import Path
s = importlib.util.spec_from_file_location("a", Path(__file__).with_name("01_rank2020.py")); a = importlib.util.module_from_spec(s); s.loader.exec_module(a)
C = os.environ["CACHE"]; P = os.environ["PAST1KM"]
def read(pat):
    d = {}
    for f in sorted(glob.glob(pat)):
        z = zipfile.ZipFile(f)
        rows = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="cp932")); h = next(rows)
        k = h.index("KEY_CODE"); v = next(i for i, c in enumerate(h) if c.startswith("T0") and c.endswith("001"))
        for r in rows:
            if r[k].isdigit() and r[v].strip().isdigit(): d[r[k]] = d.get(r[k], 0) + int(r[v]) if "2015" in f or "T00084" in f or "T00087" in f else int(r[v])
    return d
def rc(k):  # 250 m 単位の行と列、升の大きさ
    r = int(k[:2]) * 320 + int(k[4]) * 40 + int(k[6]) * 4; c = int(k[2:4]) * 320 + int(k[5]) * 40 + int(k[7]) * 4; n = 4
    for q in k[8:]: n //= 2; q = int(q) - 1; r += (q // 2) * n; c += (q % 2) * n
    return r, c, n
CACHE_D = {}
WATCH = {"勝どき・晴海・月島": (17114, 12727), "西葛西": (17118, 12753), "千束・入谷": (17143, 12730), "武蔵小杉": (17074, 12688), "大森": (17080, 12712)}
def rank(d, step, n):
    x = pd.DataFrame([(*rc(k)[:2], v) for k, v in d.items() if v > 0], columns=["r", "c", "p"]); m = rc(next(iter(d)))[2]
    x = x[x.r > 30 * 480]; lut = {(r, c): p for r, c, p in x.itertuples(index=False)}; st = range(0, 4, m)
    seeds = x[x.p > (800 if m == 1 else 2500 if m == 2 else 15000)]; seen = {}
    for r, c in zip(seeds.r, seeds.c):
        for i in st:
            for j in st:
                q = (r - i, c - j)
                if q in seen or q[0] % step or q[1] % step: continue
                seen[q] = sum(lut.get((q[0] + u, q[1] + v), 0) for u in st for v in st)
    o = sorted(((p / a.cell_area(r), p, r, c) for (r, c), p in seen.items()), reverse=True); out = []
    for e in o:
        if all(abs(e[2] - u[2]) >= 4 or abs(e[3] - u[3]) >= 4 for u in out): out.append(e)
        if len(out) == n: break
    return out, lut
def show(t, out): print(t, "|", " / ".join(f"{i+1}位 {p}人 {round(q)} ({(r+2)/480:.4f},{100+(c+2)/320:.4f})" for i, (q, p, r, c) in enumerate(out)), flush=True)
if __name__ == "__main__":
    K = {"1995": C + "/estat/T000751/*.zip", **{y: f"{P}/{y}/*.zip" for y in ("2000", "2005", "2010", "2015")}}
    for y, f in K.items():
        d = read(f); print(y, "計", sum(d.values()), "升", len(d)); show(y + " 固定1km", rank(d, 4, 6)[0])
        if y == "1995": print("  1995 年の 15000 人超の升", sum(v > 15000 for v in d.values()), " 25000 人超", sum(v > 25000 for v in d.values()))
        else: print("  25000 人超", sum(v > 25000 for v in d.values()))
    for y, t in (("1995", "T000752"), ("2000", "T000386"), ("2005", "T000387"), ("2010", "T000609"), ("2015", "T000847")):
        d = read(f"{C}/estat/{t}/*.zip")
        if d: show(y + " 500mずらし", rank(d, 2, 6)[0])
    z = np.load(C + "/grid2020.npz"); G = z["G"]; r0, c0 = int(z["r0"]), int(z["c0"]); G = G[34 * 480 - r0:36 * 480 - r0, 135 * 320 - 32000 - c0:141 * 320 - 32000 - c0].copy(); r0, c0 = 34 * 480, 35 * 320
    g = G.reshape(G.shape[0] // 2, 2, G.shape[1] // 2, 2).sum((1, 3)); lut = {}
    W = a.windows(G); e = sorted(((W[i, j] / a.cell_area(i + r0), int(W[i, j]), i + r0, j + c0) for i, j in np.argwhere(W > 27000) if (i + r0) % 2 == 0 and (j + c0) % 2 == 0), reverse=True); out = []
    for x in e:
        if all(abs(x[2] - u[2]) >= 4 or abs(x[3] - u[3]) >= 4 for u in out): out.append(x)
        if len(out) == 6: break
    show("2020 500mずらし", out)
    for y, t in (("2005", "T000652"), ("2010", "T000649"), ("2015", "T000876")):
        d = read(f"{C}/estat/{t}/*.zip")
        if not d: continue
        o, lut = rank(d, 1, 6); show(y + " 250mずらし", o); print("   ", {n: sum(lut.get((r + u, c + v), 0) for u in range(4) for v in range(4)) for n, (r, c) in WATCH.items()})
    # 同じ場所の 6 回分を、500 m の升でそろえて追う
    for n, (r, c) in {"勝どき・晴海・月島 (500 m の区切り)": (17114, 12726), "西葛西": (17118, 12752), "千束・入谷": (17142, 12730), "武蔵小杉": (17074, 12688), "大森": (17080, 12712)}.items():
        v = []
        for t in ("T000752", "T000386", "T000387", "T000609", "T000847"):
            if t not in CACHE_D:
                CACHE_D[t] = {}
                for q in ("5339", "13", "14"):
                    for k, p in read(f"{C}/estat/{t}/{q}.zip").items(): CACHE_D[t][rc(k)[:2]] = CACHE_D[t].get(rc(k)[:2], 0) + p
            d = CACHE_D[t]
            v.append(sum(d.get((r + u, c + w), 0) for u in (0, 2) for w in (0, 2)))
        v.append(int(G[r - r0:r - r0 + 4, c - c0:c - c0 + 4].sum())); print(n, dict(zip((1995, 2000, 2005, 2010, 2015, 2020), v)))
