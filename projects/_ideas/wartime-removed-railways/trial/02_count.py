"""数、km、戻った割合、仮説 H1〜H6 を出す。
使い方 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/wartime-removed-railways/trial/02_count.py <500 m メッシュの T001101.parquet>
人口: 令和 2 年国勢調査 500 m メッシュ (e-Stat)。始点と終点を結ぶ直線から 2 km 以内の、いまの人口を足し、面積で割る。
標高: 国土地理院の標高 API で始点と終点を引き、差を見る。答えは tmp/.cache に残す。
"""
import csv, json, math, os, random, statistics as st, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "../../../..")
CACHE = os.path.join(ROOT, "tmp/.cache/wartime-removed-railways"); os.makedirs(CACHE, exist_ok=True)
L = list(csv.DictReader(open(os.path.join(HERE, "../research/lines.csv"))))
for r in L:
    r["km"] = float(r["km"]); r["b"] = r["戻り"] != "戻らない"
    r["pub"] = r["止めた根拠"] in "官内簿論"
    r["pub2"] = r["pub"] and (not r["b"] or r["戻った根拠"] in "官内論会")
def tab(name, S):
    print(f"\n[{name}] {len(S)} 件 {sum(r['km'] for r in S):.1f} km")
    for k in ("国鉄", "私鉄", "ケーブルカー", "単線化"):
        s = [r for r in S if r["種類"] == k]
        if s:
            f = [r for r in s if r["戻り"] == "全線"]; p = [r for r in s if r["戻り"] == "一部"]
            print(f"  {k}: {len(s)} 件 {sum(r['km'] for r in s):.1f} km / 全線 {len(f)} 一部 {len(p)} 戻らない {len(s)-len(f)-len(p)} / 戻った {100*(len(f)+len(p))/len(s):.0f} %")
    t = [r for r in S if r["種類"] != "単線化"]
    if t: print(f"  止まった線 (単線化を除く): {len(t)} 件 {sum(r['km'] for r in t):.1f} km、戻った {sum(r['b'] for r in t)} 件 {100*sum(r['b'] for r in t)/len(t):.0f} %、全線だけなら {sum(r['戻り']=='全線' for r in t)} 件")
tab("全部", L); tab("止めた事を公の文書か論文の表で確かめた物", [r for r in L if r["pub"]])
tab("戻った事まで確かめた物 (Wikipedia を使わない)", [r for r in L if r["pub2"]])
S = [r for r in L if r["種類"] != "単線化"]
gone = lambda r: ("廃止" in r["いま"] and "走る" not in r["いま"])
b = [r for r in S if r["b"]]
print("\n戻った線のうち、いま一部でも走る:", sum(not gone(r) for r in b), "/", len(b))
for k in ("国鉄", "私鉄", "ケーブルカー"):
    s = [r for r in b if r["種類"] == k]; print("  ", k, sum(not gone(r) for r in s), "/", len(s), [r["線"] if k != "ケーブルカー" else r["会社"] for r in s if gone(r)])
print("年ごと:", {y: sum(r["止めた日"][:4] == y for r in L) for y in "1941 1942 1943 1944 1945".split()})
print("1944-01 と 02 の件数:", sum(r["止めた日"][:7] in ("1944-01", "1944-02") for r in L))
print("戻り始めた年:", {y: sum(r["戻り始めた日"][:4] == str(y) for r in S) for y in range(1945, 1968)})
print("根拠:", {k: sum(r["止めた根拠"] == k for r in L) for k in "官内簿論計W"})
# --- 標高
fp = os.path.join(CACHE, "elev.json"); E = json.load(open(fp)) if os.path.exists(fp) else {}
for r in L:
    for a in "12":
        k = f"{r['lat'+a]},{r['lon'+a]}"
        if k not in E:
            u = f"https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon={r['lon'+a]}&lat={r['lat'+a]}&outtype=JSON"
            try: E[k] = json.load(urllib.request.urlopen(u, timeout=30))["elevation"]
            except Exception as e: E[k] = None
            time.sleep(0.4)
json.dump(E, open(fp, "w"))
for r in L:
    x = [E[f"{r['lat'+a]},{r['lon'+a]}"] for a in "12"]
    r["dh"] = abs(x[0]-x[1]) if all(isinstance(v, (int, float)) for v in x) else None
# --- 人口
import duckdb
P = []
for k, v in duckdb.connect().execute("select KEY_CODE, try_cast(T001101001 as double) from read_parquet(?)", [sys.argv[1]]).fetchall():
    if v and k and len(k) == 9:
        la = int(k[:2])/1.5 + int(k[4])/12 + int(k[6])/120; lo = 100+int(k[2:4]) + int(k[5])/8 + int(k[7])/80
        q = int(k[8])-1; la += (q//2)/240 + 1/480; lo += (q%2)/160 + 1/320; P.append((la, lo, v))
print("メッシュの人口の合計:", int(sum(p[2] for p in P)))
grid = {}
for p in P: grid.setdefault((int(p[0]*10), int(p[1]*10)), []).append(p)
def dist(p, r):
    c = math.cos(math.radians(p[0])); X = lambda la, lo: ((lo-p[1])*111.32*c, (la-p[0])*110.95)
    a = X(float(r["lat1"]), float(r["lon1"])); d = X(float(r["lat2"]), float(r["lon2"]))
    vx, vy = d[0]-a[0], d[1]-a[1]; n = vx*vx+vy*vy; t = max(0, min(1, -(a[0]*vx+a[1]*vy)/n)) if n else 0
    return math.hypot(a[0]+t*vx, a[1]+t*vy)
for r in L:
    la = sorted((float(r["lat1"]), float(r["lat2"]))); lo = sorted((float(r["lon1"]), float(r["lon2"]))); s = 0
    for i in range(int(la[0]*10)-1, int(la[1]*10)+2):
        for j in range(int(lo[0]*10)-1, int(lo[1]*10)+2):
            s += sum(p[2] for p in grid.get((i, j), []) if dist(p, r) <= 2)
    a = dist((float(r["lat1"]), float(r["lon1"])), dict(r, lat1=r["lat2"], lon1=r["lon2"]))
    r["pop"] = s/(math.pi*4+4*a)
# --- 検定
random.seed(1)
def perm(x, y, n=20000):
    o = abs(st.median(x)-st.median(y)); z = x+y; h = 0
    for _ in range(n):
        random.shuffle(z); h += abs(st.median(z[:len(x)])-st.median(z[len(x):])) >= o-1e-9
    return (h+1)/(n+1)
def fisher(a, b, c, d):
    C = math.comb; n = a+b+c+d; f = lambda x: C(a+b, x)*C(c+d, a+c-x)/C(n, a+c); p0 = f(a)
    return sum(f(x) for x in range(max(0, a+c-c-d), min(a+b, a+c)+1) if f(x) <= p0*(1+1e-9))
def H(name, key, S):
    s = [(float(r[key]), r["b"]) for r in S if r[key] not in ("", None)]; x = [v for v, b in s if b]; y = [v for v, b in s if not b]
    if len(x) < 3 or len(y) < 3: print(f"  {name}: 件数が足りない ({len(x)}、{len(y)})"); return
    print(f"  {name}: 戻った {len(x)} 件の中央値 {st.median(x):.1f}、戻らない {len(y)} 件の中央値 {st.median(y):.1f}、p={perm(x, y):.3f}")
def F(name, f, S):
    a = [r["b"] for r in S if f(r)]; c = [r["b"] for r in S if not f(r)]
    if a and c: print(f"  {name}: 当たる {sum(a)}/{len(a)} ({100*sum(a)/len(a):.0f} %)、当たらない {sum(c)}/{len(c)} ({100*sum(c)/len(c):.0f} %)、p={fisher(sum(a), len(a)-sum(a), sum(c), len(c)-sum(c)):.3f}")
for nm, T in (("止まった線の全部", S), ("国鉄と私鉄だけ", [r for r in S if r["種類"] != "ケーブルカー"]), ("私鉄だけ", [r for r in S if r["種類"] == "私鉄"]), ("国鉄だけ", [r for r in S if r["種類"] == "国鉄"]), ("国鉄と私鉄、確かめた物だけ", [r for r in S if r["種類"] != "ケーブルカー" and r["pub"]])):
    print(f"\n<{nm}> {len(T)} 件")
    H("H1 いまの人口密度 (人/km2)", "pop", T); H("H1b 当時の旅客密度 (人/日km)", "旅客密度", T)
    F("H2 参拝と観光だけの線", lambda r: r["参拝観光"] == "1", T); F("H3 並行する鉄道がある", lambda r: r["並行"] == "1", T)
    H("H4 始点と終点の標高差 (m)", "dh", T); F("H5 国鉄", lambda r: r["種類"] == "国鉄", T); F("(参考) ケーブルカー", lambda r: r["種類"] == "ケーブルカー", T)
    H("H6 長さ (km)", "km", T)
print("\n<数を見た後に足した比べ方。仮説ではない>")
T = [r for r in S if r["種類"] == "私鉄"]
F("私鉄で 1944-06 より前に止まった", lambda r: r["止めた日"] < "1944-06", T)
F("私鉄でセレベス島向けに出た", lambda r: "セレベス" in r["回収した物の行き先"], T)
F("ケーブルカーの標高差 200 m 以上", lambda r: r["dh"] is not None and r["dh"] >= 200, [r for r in S if r["種類"] == "ケーブルカー"])
