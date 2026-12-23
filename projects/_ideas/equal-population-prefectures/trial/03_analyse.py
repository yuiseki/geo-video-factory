"""割った結果を数える: 地方ごとの県の数、広さの比、本物の県との重なり、割れ方。02 の後に実行する。
出力: trial/out/regions.csv、stable.csv、標準出力"""
import re
from pathlib import Path

import geopandas as gpd
import networkx as nx
import numpy as np
import pandas as pd

C, P, K = Path("tmp/.cache/equal-population-prefectures"), Path("projects/_ideas/equal-population-prefectures"), 47
R = {"北海道": "北海道", "東北": "青森県 岩手県 宮城県 秋田県 山形県 福島県", "北関東": "茨城県 栃木県 群馬県", "1都3県": "埼玉県 千葉県 東京都 神奈川県", "中部": "新潟県 富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県",
     "大阪のまわり": "京都府 大阪府 兵庫県 奈良県", "近畿のほか": "三重県 滋賀県 和歌山県", "中国": "鳥取県 島根県 岡山県 広島県 山口県", "四国": "徳島県 香川県 愛媛県 高知県", "九州": "福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県", "沖縄": "沖縄県"}
REG = {p: r for r, s in R.items() for p in s.split()}


def load():
    g = gpd.read_parquet(C / "units.parquet")
    plans = []
    for f in sorted((C / "result").glob("*.txt")):
        y, obj, tol, seed = re.fullmatch(r"(\d+)_(\w+?)_([\w.]+)_(\d+)", f.stem).groups()
        v = np.loadtxt(f, dtype=int)
        y = int(y)
        ix = pd.factorize(g.index.to_series().where(~((g.city == "横浜市") & (y == 1920)), "14100"))[0]
        plans.append(dict(y=y, obj=obj, tol=tol, seed=int(seed), D=v[ix]))
    return g, plans


def joined(g, q, e):
    """飛び地が無いか"""
    G = nx.Graph(); G.add_nodes_from(range(len(g))); G.add_edges_from((a, b) for a, b in zip(e.a, e.b) if q["D"][a] == q["D"][b])
    return nx.number_connected_components(G) == K


def score(g, q):
    """方法ごとの目的の値。小さいほど良い (moment は人あたりの km2)"""
    w = g[f"p{q['y']}"]
    t = pd.DataFrame({"d": q["D"], "w": w, "wx": w * g.x, "wy": w * g.y, "ww": w * (g.x ** 2 + g.y ** 2)}).groupby("d").sum()
    dev = (t.w / (w.sum() / K) - 1).abs().max()
    m = (t.ww - (t.wx ** 2 + t.wy ** 2) / t.w).sum() / w.sum()
    return dev, m


def measure(g, q):
    w, D = g[f"p{q['y']}"], pd.Series(q["D"], g.index)
    T = w.groupby([D, g.pref]).sum().unstack(fill_value=0)
    G = T.T.groupby(REG).sum().T
    s = G.div(G.sum(axis=1), axis=0)
    major, whole, touch = {r: int((s[r] > .5).sum()) for r in R}, {r: int((s[r] > .999).sum()) for r in R}, {r: int((s[r] > .001).sum()) for r in R}
    A = g.km2.groupby(D).sum()
    J = T / (-T).add(T.sum(axis=1), axis=0).add(T.sum(axis=0), axis=1)
    sh = T / T.sum()
    return dict(major=major, whole=whole, touch=touch, area=A, J=J, eff=1 / (sh ** 2).sum(), parts=(sh > .001).sum(), T=T)


def main():
    g, plans = load()
    for q in plans:
        q.update(measure(g, q)); q["dev"], q["m"] = score(g, q)
    e = pd.read_csv(C / "edges.csv")
    n = len(plans); plans = [q for q in plans if joined(g, q, e)]; print("飛び地があるので外した割り方", n - len(plans))
    ok = [q for q in plans if q["obj"].startswith("sweep") or q["dev"] <= float(q["tol"]) + 1e-6]
    print("計算した割り方", len(plans), "ずれの条件を守った物", len(ok))
    rows = []
    for y in (1920, 2025):
        t = g[f"p{y}"].groupby(g.pref.map(REG)).sum() / (g[f"p{y}"].sum() / K)
        for r in R:
            o = {"年": y, "地方": r, "人口÷1県分": round(t[r], 2)}
            for lab, f in {"距離5%": ("moment", "0.05"), "境5%": ("border", "0.05"), "距離2%": ("moment", "0.02"), "境2%": ("border", "0.02"), "距離10%": ("moment", "0.1"), "境10%": ("border", "0.1"), "端から": ("sweep", None)}.items():
                z = [q for q in ok if q["y"] == y and q["obj"].startswith(f[0]) and (f[1] is None or q["tol"] == f[1])]
                v = [q["major"][r] for q in z]
                o[lab] = f"{min(v)}-{max(v)}" if v and min(v) < max(v) else (str(v[0]) if v else "")
            z = [q for q in ok if q["y"] == y and q["tol"] == "0.05"]
            o["中だけの県5%"] = f"{min(q['whole'][r] for q in z)}-{max(q['whole'][r] for q in z)}"
            rows.append(o)
    d = pd.DataFrame(rows); d.to_csv(P / "trial/out/regions.csv", index=False); print(d.to_string())
    real = g.km2.groupby(g.pref).sum()
    print("\n本物の県の広さの比", real.idxmax(), real.max(), real.idxmin(), real.min(), real.max() / real.min(), "北海道を除く", real.drop("北海道").idxmax(), real.drop("北海道").max() / real.min())
    for y in (1920, 2025):
        rp = g[f"p{y}"].groupby(g.pref).sum(); print(y, "本物の県の人口の比", rp.idxmax(), rp.max(), rp.idxmin(), rp.min(), round(rp.max() / rp.min(), 1))
        for ob in ("moment", "border", "sweep"):
            for tol in ("0.05", "0.02", "0.1", None):
                z = [q for q in ok if q["y"] == y and q["obj"].startswith(ob) and (tol is None and ob == "sweep" or q["tol"] == tol)]
                if z:
                    a = np.array([[q["area"].max(), q["area"].min()] for q in z]); r = a[:, 0] / a[:, 1]
                    print(y, ob, tol, f"広さの比 {r.min():.0f}-{r.max():.0f} 最大 {a[:, 0].min():.0f}-{a[:, 0].max():.0f} 最小 {a[:, 1].min():.1f}-{a[:, 1].max():.1f}")
    S = []
    for y in (1920, 2025):
        z = [q for q in ok if q["y"] == y and q["tol"] == "0.05"]
        n = [q for q in ok if q["y"] == y]
        J, E, N = (pd.DataFrame([f(q) for q in z]) for f in (lambda q: q["J"].max(), lambda q: q["eff"], lambda q: q["parts"]))
        for p in J:
            S.append({"年": y, "県": p, "重なり最良": J[p].max(), "重なり中央": J[p].median(), "重なり最小": J[p].min(), "0.9以上の割合": (J[p] >= .9).mean(), "0.8以上の割合": (J[p] >= .8).mean(), "実質の数": E[p].median(), "分かれる数": f"{N[p].min()}-{N[p].max()}", "数の中央": N[p].median(),
                      "人口÷1県分": g[f"p{y}"][g.pref == p].sum() / (g[f"p{y}"].sum() / K)})
        for ob in ("moment", "border"):
            print(y, ob, "0.8 以上の県の数", [int((q["J"].max() >= .8).sum()) for q in z if q["obj"] == ob], "0.9", [int((q["J"].max() >= .9).sum()) for q in z if q["obj"] == ob])
    S = pd.DataFrame(S).round(3); S.to_csv(P / "trial/out/stable.csv", index=False)
    for y in (1920, 2025):
        print(S[S["年"] == y].sort_values("重なり中央", ascending=False).head(14).to_string()); print(S[S["年"] == y].sort_values("実質の数", ascending=False).head(8).to_string())
    for y in (1920, 2025):
        for ob in ("moment", "border"):
            z = [q for q in ok if q["y"] == y and q["obj"] == ob and q["tol"] == "0.05"]
            for q in sorted(z, key=lambda q: q["m"])[:3]:
                print(y, ob, q["seed"], "人の距離の2乗平均の根", round(q["m"] ** .5, 1), "ずれ", round(q["dev"], 4))


if __name__ == "__main__":
    main()
