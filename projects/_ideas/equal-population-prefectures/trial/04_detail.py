"""代表の割り方の中身と、追加の数。03 の後に実行する。
引数: 2025 年国勢調査 人口等基本集計 第1-1表 (e-Stat、census2025_1-1.xlsx)。出力: trial/out/plan_1920.csv、plan_2025.csv"""
import importlib
import sys

import numpy as np
import openpyxl
import pandas as pd

m = importlib.import_module("03_analyse")
K, P = 47, m.P


def pick(plans, y, obj="moment", tol="0.05"):
    """目的の値がいちばん小さい割り方"""
    z = [q for q in plans if q["y"] == y and q["obj"] == obj and q["tol"] == tol]
    return min(z, key=lambda q: q["m"])


def main():
    g, plans = m.load()
    for q in plans:
        q.update(m.measure(g, q)); q["dev"], q["m"] = m.score(g, q)
    for y in (1920, 2025):
        w = g[f"p{y}"]; q = pick(plans, y); D = pd.Series(q["D"], g.index); Q = w.sum() / K
        r = []
        for d in range(K):
            i = D == d; t = w[i].groupby(g.pref[i]).sum().sort_values(ascending=False)
            b = g[i].assign(w=w[i]).nlargest(4, "w")
            r.append(dict(県=d, 人口=int(w[i].sum()), 比=round(w[i].sum() / Q, 3), km2=round(g.km2[i].sum(), 1), 単位の数=int(i.sum()), 大きい街="、".join(b["name"]), 元の県="、".join(f"{p}{v / t.sum():.0%}" for p, v in t.items() if v / t.sum() > .005), 北緯=round((g.y[i] * w[i]).sum() / w[i].sum())))
        r = pd.DataFrame(r).sort_values("北緯", ascending=False).drop(columns="北緯"); r["県"] = range(1, K + 1)
        r.to_csv(P / f"trial/out/plan_{y}.csv", index=False); print(y, "種", q["seed"], "1 県分", round(Q)); print(r.to_string())
        a = r.km2.sort_values(); print("広い順", a.tail(4).tolist()[::-1], "狭い順", a.head(4).tolist())
        t23 = w[g.index.str[:3] == "131"].sum(); s = w[g.pref.isin(["埼玉県", "千葉県", "東京都", "神奈川県"])].sum()
        print("23 区", t23, t23 / Q, "1都3県の 23 区の外", s - t23, (s - t23) / Q)
        for p in ("大阪府", "鳥取県", "島根県"):
            print(p, w[g.pref == p].sum() / Q)
        T = w.sum(); den = (w / g.km2).sort_values(ascending=False); c = w[den.index].cumsum()
        print("人口の半分が住む、密な順の単位", int((c < T / 2).sum()) + 1, "面積", round(g.km2[den.index][c < T / 2].sum()), "割合", round(g.km2[den.index][c < T / 2].sum() / g.km2.sum(), 4))
        z = [x for x in plans if x["y"] == y and (x["tol"] == "0.05")]
        # 23 区の人だけでできた県、1 都 3 県の中だけの県
        reg = pd.concat([w[g.index.str[:3] == "131"].groupby(pd.Series(x["D"], g.index)[g.index.str[:3] == "131"]).sum().div(w.groupby(pd.Series(x["D"], g.index)).sum()).gt(.5).groupby(level=0).any() for x in z], axis=1)
        print("23 区の人が半分を超える県の数", reg.fillna(False).sum().tolist())
        nd = [np.sort(x["area"].to_numpy())[::-1][:3].round().tolist() for x in z]; print("広い 3 県", nd[:3], nd[-3:])
        # 二つ以上の県の単位: まるごと 1 つの県に入る本物の県
        wh = pd.DataFrame([x["parts"] == 1 for x in z]).mean(); print("どの割り方でもまるごと 1 つに入る本物の県", wh[wh == 1].index.tolist())
        pair = {}
        for x in z:
            for d, row in x["T"].iterrows():
                s = row / x["T"].sum(); f = tuple(s.index[s > .999]); pair[f] = pair.get(f, 0) + 1 if len(f) > 1 else 0
        print("まるごと一緒になる組", [(k, v, len(z)) for k, v in sorted(pair.items(), key=lambda t: -t[1])[:8] if v])
    k = pd.read_csv(P / "research/kokudaka-1871.csv")["石高_万石"]
    print("1871 年の案", len(k), "合計", k.sum(), "平均", round(k.mean(), 1), "まん中", k.median(), "最小", k.min(), "最大", k.max(), "30 から 60 万石", int(k.between(30, 60).sum()), "四分位", k.quantile([.25, .75]).tolist())
    b = [3756603, 1810727, 2793780, 1582908, 1814703, 1439476, 1972518, 2101549, 1071664, 3042089, 1114434, 1277314, 1058235, 1422414, 2094741, 953688, 1712423, 1692390, 1375023, 2464680, 1565720, 1740350, 1262799, 992540, 620061, 1149020]
    print("1903 年の案", len(b), sum(b), "比", max(b) / min(b), "平均", np.mean(b), "変動係数", np.std(b) / np.mean(b))
    for y in (1920, 2025):
        v = g[f"p{y}"].groupby(g.pref).sum(); v2 = v.drop(["北海道", "沖縄県"]); print(y, "本物の県の変動係数", v2.std(ddof=0) / v2.mean(), "比", v2.max() / v2.min(), "上位", v.sort_values().tail(3).to_dict())
    ws = openpyxl.load_workbook(sys.argv[1], read_only=True).worksheets[0]
    off = {}
    for r in ws.iter_rows(min_row=14, values_only=True):  # 後ろに「旧：」の同じ番号の行があるので、最初の行だけを使う
        if isinstance(r[7], int):
            off.setdefault(str(r[2]), r[7])
    j = [(c, g["name"][c], int(v), off.get(c)) for c, v in g.p2025.items() if off.get(c) is not None and off[c] != v]
    print("公式の 2025 年の値と違う単位", j[:8], "照らせた数", sum(c in off for c in g.index), "全国", off.get("00000"))


if __name__ == "__main__":
    main()
