"""3 つの物差しで順位を付け、人が集まった理由の仮説を全国の島で確かめる。

入力: 01 の <cache_dir>/rank.parquet、bridged-islands の alloc.parquet、estat-census-mesh-250m-2020 の T001197 (産業) と T001142 (人口)、
      水産庁「漁港一覧」の都道府県別 PDF を pdftotext -layout で文字にした <jfa>/*.txt
      https://www.jfa.maff.go.jp/j/gyoko_gyozyo/g_zyoho_bako/gyoko_itiran/sub81.html
      <cache_dir>/cover.parquet (04 を先に流す)、<cache_dir>/c25/{15,22,23,41}.csv (令和7年国勢調査 小地域集計 第1-1表。e-Stat の
      file-download?statInfId=000040528551、000040528663、000040528679、000040528967 の fileKind=1)
方法: 順位の相関 (スピアマン)、並べ替え検定 (2 万回)。広さの影響は、順位を広さの順位で直線に当てはめた残りどうしの相関で除く。
使い方 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    uv run --no-project --with duckdb --with 'numpy<2' --with pandas --with pyarrow \
    python -I projects/_ideas/most-crowded-islands/trial/02_reasons.py <cache_dir> <bridged_cache> <pub> <jfa>
出力: ../research/islands.csv (1 島 1 行)、標準出力に順位と検定
"""
import csv, re, sys
from pathlib import Path
import duckdb, numpy as np, pandas as pd

CACHE, BR, PUB, JFA = map(Path, sys.argv[1:5])
OUT = Path(__file__).resolve().parent.parent / "research"
pd.set_option("display.width", 220, "display.max_rows", 400, "display.max_columns", 40)
Q = PUB / "estat-census-mesh-250m-2020/data/parquet"
d = pd.read_parquet(CACHE / "rank.parquet")
d["pop"] = d.town2020.fillna(d.mesh2020).round()
d["pop25"] = (d["pop"] * d.ratio25).round()
# 01 のときに手元に無かった 4 県の 2025 年は、町名で足す (e-Stat 第1-1表)
S = {}
for f in (CACHE / "c25").glob("*.csv"):
    for r in csv.reader(open(f, encoding="cp932", errors="replace")):
        if len(r) > 10 and len(r[1]) == 5 and r[2] != "-":
            S["".join(r[5:9])] = S.get("".join(r[5:9]), 0) + (int(r[10]) if r[10].isdigit() else 0)
for n, k in {"日間賀島": "南知多町大字日間賀島", "篠島": "南知多町大字篠島", "初島": "熱海市初島", "小川島": "呼子町小川島", "馬渡島": "鎮西町馬渡島", "神集島": "唐津市神集島", "粟島": "粟島浦村", "佐久島": "一色町佐久島"}.items():
    v = sum(b for a, b in S.items() if k in a)
    d.loc[(d["name"] == n) & d.pop25.isna(), "pop25"] = v
    print("2025", n, v)
# 名前が付いていない面を、地図と町丁の名前で補う
for lon, lat, nm in ((134.163, 34.478, "前島(土庄町)"), (129.369, 34.290, "対馬の一部")):
    i = np.hypot(d.lon - lon, d.lat - lat).idxmin()
    d.loc[i, "name"] = nm if np.hypot(d.lon[i] - lon, d.lat[i] - lat) < .02 else d.name[i]
print("名前の無い島", d[d.name.isna()][["muni", "lon", "lat", "pop", "towns"]].to_string())
d["dA"], d["dB"] = d["pop"] / d.area_km2, d["pop"] / d.built_km2
cv = pd.read_parquet(CACHE / "cover.parquet"); d = d.merge(cv, on="poly", how="left")  # 04 の出力
d.loc[~(d.cover >= .8), "dB"] = np.nan  # 建物の 8 割が家並みに入る島だけを物差し B で並べる
d["built_share"] = d.built_km2 / d.area_km2
# 仕事 (就業者に占める割合)
con = duckdb.connect()
al = pd.read_parquet(BR / "alloc.parquet"); al = al[al.poly.isin(d.poly)]
w = con.execute(f"""select a.poly, sum(f*sh) fish, sum(m*sh) mfg, sum(h*sh) hotel, sum(j*sh) jobs from (
  select KEY_CODE k, try_cast(T001197019 as double) f, try_cast(T001197031 as double) m, try_cast(T001197058 as double) h, try_cast(T001197004 as double) j from '{Q}/T001197.parquet') t
  join (select k, poly, p / nullif(sum(p) over (partition by k),0) sh from al) a using (k) group by 1""").df()
d = d.merge(w, on="poly", how="left")
for c in ("fish", "mfg", "hotel"):
    d[c] /= d.jobs
# 漁港
ports = []
for f in sorted(JFA.glob("*.txt")):
    for b in re.split(r"\n(?=\d{7} )", f.read_text())[1:]:
        m = re.match(r"\d{7}\s+(\S+)\s+\S+\s+(1|2|3|4|特3)\s", b)
        if m:
            ports.append((m[1], m[2], re.search(r"\S+", f.read_text())[0], re.sub(r"\s", "", b.split("\n６．")[0])))
print("漁港", len(ports))
norm = lambda s: re.sub(r"[ヶケがガ（）()\s]", "", str(s)).replace("ノ", "の").replace("ヽ", "")
def kind(r):
    """同じ県の漁港のうち、所在地の (島名) か漁港の名前か村の名前が島と同じ物の、いちばん上の種別。"""
    nm, best = norm(re.sub(r"\(.*", "", str(r["name"]))), 0
    for p, k, pref, t in ports:
        if r.muni.startswith(pref) and (nm in norm(t) or nm.rstrip("島") == norm(p).rstrip("島")):
            best = max(best, {"1": 1, "2": 2, "3": 3, "特3": 3, "4": 2}[k])
    return best
d["port"] = d.apply(kind, axis=1)
m = d[(~d.bridged) & (d["pop"] >= 100) & ~d.name.isin(["硫黄島", "対馬の一部"])].copy()
m["rA"] = m.dA.rank(ascending=False); m["rB"] = m.dB.rank(ascending=False); m["rC"] = m.max250.rank(ascending=False)
c = ["name", "muni", "area_km2", "pop", "pop25", "pop2000", "dA", "rA", "built_km2", "built_share", "cover", "dB", "rB", "max250", "rC", "flat_share", "gap_km", "port", "fish", "mfg", "hotel"]
print("主の順位の島", len(m))
print(m.sort_values("dA", ascending=False)[c].head(45).round(3).to_string())
print(m.sort_values("dB", ascending=False)[c].head(30).round(3).to_string())
print(m.sort_values("max250", ascending=False)[c].head(15).round(3).to_string())
print("参考: 橋のある島"); print(d[d.bridged & (d["pop"] >= 100)].sort_values("dA", ascending=False)[c[:5] + ["dA", "built_share", "cover", "dB", "max250"]] .head(12).round(3).to_string()) if False else None
b = d[d.bridged & (d["pop"] >= 100)]
print(b.sort_values("dA", ascending=False)[["name", "muni", "area_km2", "pop", "dA", "dB", "max250"]].head(10).round(3).to_string())
# 全国の升の中の順位
a = np.sort(con.execute(f"select try_cast(T001142001 as double) p from '{Q}/T001142.parquet'").df().p.dropna().values)[::-1]
for n in m.sort_values("max250", ascending=False).head(8).itertuples():
    print("升", n.name, n.max250, n.max250_k, "全国", int((a > n.max250).sum()) + 1, "/", len(a))
o = m.sort_values("dA", ascending=False)[["name", "muni", "lon", "lat", "area_km2", "pop", "pop25", "pop2000", "dA", "rA", "built_km2", "cover", "dB", "rB", "max250", "flat_share", "gap_km", "port", "fish", "mfg", "hotel"]]
o.round({"lon": 4, "lat": 4, "area_km2": 3, "dA": 1, "built_km2": 4, "dB": 0, "max250": 0, "flat_share": 3, "gap_km": 2, "fish": 3, "mfg": 3, "hotel": 3, "pop2000": 0}).to_csv(OUT / "islands.csv", index=False)
# 仮説
rng = np.random.default_rng(1)
def rk(x): return pd.Series(x).rank().values
def cor(x, y): return np.corrcoef(x, y)[0, 1]
def res(x, z): return x - np.polyval(np.polyfit(z, x, 1), z)
def test(t, label, x, y):
    t = t[list(dict.fromkeys([x, y, "area_km2"]))].dropna(); X, Y, Z = (rk(t[k]) for k in (x, y, "area_km2"))
    r = cor(X, Y); p = np.mean([abs(cor(rng.permutation(X), Y)) >= abs(r) for _ in range(20000)])
    s = ""
    if x != "area_km2":
        a, b = res(X, Z), res(Y, Z); q = cor(a, b); s = f"広さを除く {q:+.2f} p={np.mean([abs(cor(rng.permutation(a), b)) >= abs(q) for _ in range(20000)]):.4f}"
    print(f"{label}: n={len(t)} r={r:+.2f} p={p:.4f} {s}")
m["work"] = m.fish + m.mfg; m["keep"] = m["pop"] / m.pop2000
for y, l in (("dA", "島の混み具合"), ("dB", "家並みの混み具合")):
    for x, h in (("flat_share", "H1 平らな土地の割合"), ("gap_km", "H2 陸からの距離"), ("port", "H3 漁港の種別"), ("work", "H5 漁業と製造業"), ("fish", "H5 漁業"), ("mfg", "H5 製造業"), ("hotel", "(後から足した) 宿と飲食"), ("area_km2", "H6 広さ")):
        test(m, f"{l} と {h}", x, y)
for x in ("fish", "flat_share", "gap_km", "dA", "hotel", "area_km2"):
    test(m, f"2000 年から 2020 年の残り方 と {x}", x, "keep")
g = m.groupby(m.port.clip(upper=2)).dA.agg(["count", "median"]); print(g)
print("2000 年より増えた、または減り方が小さい島"); print(m[m.pop2000 >= 100].sort_values("keep", ascending=False)[["name", "muni", "pop2000", "pop", "pop25", "keep"]].head(20).round(2).to_string())
m.to_parquet(CACHE / "main.parquet")
