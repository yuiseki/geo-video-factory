"""住宅団地リストの町丁字名を、国勢調査の小地域に名前でつなぐ。手順は 01_download.py の冒頭。

- 基準は令和 7 年 (2025 年)。団地の年齢は、リストで「(一部)」の付かない町丁字だけの合計。
- 比べる相手は、同じ市区町村 (政令市は区) の、どの団地にも載っていない町丁字の合計。
- 秘匿 (X) の町丁字は除く。割合は年齢「不詳」を除いて計算する。平均年齢は、公表の総年齢を足して割る。
- 2000 から 2020 年は、2025 年の町丁字を、市区町村名と町丁字名でつなぐ。
  市区町村の名前が合併で変わった所は、同じ都道府県の中で町丁字名が 1 つしか無いときだけつなぐ。
- 2000 から 2020 年の表は 75 歳以上が 1 つの階級なので、平均年齢は 75 歳以上を 82 歳と置いた概算。
出力: tmp/.cache/newtown-same-age/{danchi.parquet, towns.parquet}
"""
import collections, io, re, unicodedata, warnings, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/newtown-same-age"
KAN = "一二三四五六七八九"
OLD = ["n"] + [f"a{i:02d}" for i in range(0, 75, 5)] + ["u15", "w", "o65", "o75"]
FIVE = [f"a{i:02d}" for i in range(0, 105, 5)]
NEW = ["n"] + FIVE + ["unk", "u15", "w", "o65", "o75", "o85", "w2", "sumage", "mean"]
TEN = ["hh", "hh_house", "hh_main", "owned", "pub", "priv", "comp", "room", "nonhouse", "h_unk"]


def kan2int(s):
    m = re.fullmatch(r"([一二三四五六七八九]?)(十?)([一二三四五六七八九]?)", s)
    if not m or (m[1] and m[3] and not m[2]):
        return s          # 「一二三丁目」のような地名は数に直さない
    a, t, b = (KAN.index(m[1]) + 1 if m[1] else 0), bool(m[2]), (KAN.index(m[3]) + 1 if m[3] else 0)
    return (a or 1) * 10 + b if t else a + b


def norm(s):
    s = unicodedata.normalize("NFKC", str(s))
    s = re.sub(r"[\s\-]", "", s)
    s = re.sub(r"\((一部|番地|番地以外|大字|[^)]*)\)", "", s)
    s = re.sub(r"([一二三四五六七八九十]{1,3})(丁目|丁|条|番町)", lambda m: f"{kan2int(m[1])}{m[2]}", s)
    s = re.sub("[ケがガヵカが](?=.)", "ヶ", s).replace("ノ", "の").replace("之", "の").replace("ツ", "つ").replace("ッ", "つ")
    s = s.replace("大字", "").replace("字", "").replace("澤", "沢").replace("龍", "竜").replace("塚", "塚").replace("桧", "檜")
    return re.sub(r"^.{1,4}郡(?=.{1,6}[町村])", "", s)


def csv25(name, p):
    raw = (C / "estat" / name / f"{p:02d}.csv").read_bytes().decode("cp932")
    d = pd.read_csv(io.StringIO(raw), header=None, dtype=str, skiprows=5 if name.startswith("age") else 4)
    code = d[2] if name.startswith("age") else d[1]
    assert code.str[:2].dropna().eq(f"{p:02d}").all(), (name, p)
    return d


def load25():
    out = []
    for p in range(1, 48):
        d = csv25("age2025", p)
        d = d[d[1] == "総数"]
        v = d.iloc[:, 13:13 + len(NEW)].copy()
        assert v.shape[1] == len(NEW)
        v.columns = NEW
        x = v.n.eq("X")
        v = v.replace("-", "0").apply(pd.to_numeric, errors="coerce")
        v["key"] = d[2] + d[3].replace("-", "")
        v["level"], v["pref"], v["city5"] = d[4], p, d[2]
        v["city"], v["town"] = d[10], (d[11].replace("-", "") + d[12].replace("-", ""))
        v["x"] = x
        t = csv25("tenure2025", p)
        out.append(v)
        load25.ten.append(t)
    return pd.concat(out, ignore_index=True)


load25.ten = []


def old(year):
    out = []
    for p in range(1, 48):
        z = zipfile.ZipFile(C / "estat" / f"age{year}" / f"{p:02d}.zip")
        d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), encoding="cp932", encoding_errors="replace", dtype=str, skiprows=[1])
        val = [c for c in d.columns if re.match(r"T\d{9}$", c)][:20]
        d = d.rename(columns=dict(zip(val, OLD)))
        d["pref"] = p
        out.append(d[["pref", "KEY_CODE", "HYOSYO", "CITYNAME", "NAME"] + OLD])
    d = pd.concat(out, ignore_index=True)
    d[OLD] = d[OLD].replace("-", "0").apply(pd.to_numeric, errors="coerce")
    old.total = int(d.n[d.KEY_CODE.str.len() == 5].sum())
    d = d[d.KEY_CODE.str.len() > 5]
    d["c"], d["t"] = d.CITYNAME.map(norm), d.NAME.map(norm)
    return d.dropna(subset=["o65"])


def main():
    l = pd.read_excel(C / "mlit/001268948.xlsx", header=1, dtype=str)
    l.columns = ["no", "pref", "code", "city", "name", "group", "open", "by", "how", "ha", "types", "towns"]
    l["open"] = pd.to_numeric(l.open, errors="coerce")
    l["ha"] = pd.to_numeric(l.ha, errors="coerce")
    l["p"] = l.code.str[:2].astype(int)
    print("リスト", len(l), "入居開始の年あり", int(l.open.notna().sum()))

    b = load25()
    muni = b[b.level == "1"]
    print("2025 年の市区町村の行の合計", int(muni[~muni.city5.duplicated()].n.sum()))
    t = b[b.level != "1"].copy()
    t["c"], t["t"] = t.city.map(norm), t.town.map(norm)
    # 住宅の所有の関係 (pub は公営、都市再生機構、公社の借家の合計)
    ten = pd.concat(load25.ten)
    tv = ten.iloc[:, 12:12 + len(TEN)].replace("-", "0").apply(pd.to_numeric, errors="coerce")
    tv.columns = TEN
    tv["key"] = ten[1] + ten[2].replace("-", "")
    tv = tv.drop_duplicates("key").set_index("key")

    idx, idx2 = collections.defaultdict(list), collections.defaultdict(list)
    noward = lambda x: re.sub(r"市[^市]{1,5}区", "市", x)
    for r in t.itertuples():
        idx[(r.pref, r.c + r.t)].append(r.key)
        idx2[(r.pref, noward(r.c + r.t))].append(r.key)
    rows, miss = [], collections.Counter()
    for r in l.itertuples():
        for raw in re.split(r"[,、，]", r.towns):
            raw = raw.strip()
            if raw:
                k = idx.get((r.p, norm(raw)))
                if not k:      # 区の名前が変わった市 (浜松市、2024 年)。市の中で 1 つに決まるときだけ
                    k = idx2.get((r.p, noward(norm(raw))))
                    k = k if k and len(k) == 1 else None
                if not k:
                    miss[r.pref + raw] += 1
                for key in k or []:
                    rows.append((r.no, key, "一部" in raw))
    m = pd.DataFrame(rows, columns=["no", "key", "part"]).sort_values("part").drop_duplicates(["no", "key"])
    print("つながった行", len(m), "つながらない", sum(miss.values()), list(miss)[::25][:14])

    lev = t.drop_duplicates("key").set_index("key").level
    # 町の合計 (3) と丁目 (4) の両方が入ると二重に数えるので、合計の行があれば丁目を落とす
    m["level"] = lev.reindex(m.key).values
    top = set(zip(m.no[m.level == "3"], m.key[m.level == "3"]))
    m = m[[not (lv == "4" and any((n, k[:q]) in top for q in range(9, len(k)))) for n, k, lv in zip(m.no, m.key, m.level)]]

    v25 = t.drop_duplicates("key").set_index("key")
    ok = v25[~v25.x]
    vals = {}
    for y in (2000, 2005, 2010, 2015, 2020):
        d = old(y)
        ex = d.drop_duplicates(["pref", "c", "t"], keep=False).set_index(["pref", "c", "t"])[OLD]
        un = d.drop_duplicates(["pref", "t"], keep=False).set_index(["pref", "t"])[OLD]
        cities = set(zip(d.pref, d.c))
        same = np.array([(p, c) in cities for p, c in zip(ok.pref, ok.c)])
        e = ex.reindex(pd.MultiIndex.from_frame(ok[["pref", "c", "t"]])).values
        u = un.reindex(pd.MultiIndex.from_frame(ok[["pref", "t"]])).values
        vals[y] = pd.DataFrame(np.where(same[:, None], e, u), index=ok.index, columns=OLD)
        print(y, "市区町村の行の人口の合計", old.total, "つながった 2025 年の町丁字の割合", round(float(vals[y].n.notna().mean()), 3))

    rec = []
    for no, g in m[~m.part].groupby("no"):
        keys = [k for k in g.key if k in ok.index]
        if not keys:
            continue
        v = ok.loc[keys]
        d = {"no": no, "n_full": len(keys), "city5": v.city5.mode()[0], "keys": ",".join(keys)}
        for c in NEW[:-1]:
            d[f"{c}_2025"] = v[c].sum()
        for y in vals:
            o = vals[y].loc[keys]
            if o.o65.notna().all():
                for c in OLD:
                    d[f"{c}_{y}"] = o[c].sum()
        q = tv.reindex(keys)
        for c in tv.columns:
            d[c] = q[c].sum()
        rec.append(d)
    r = l.merge(pd.DataFrame(rec), on="no", how="left").merge(m.groupby("no").agg(n_all=("key", "size")), on="no", how="left")
    r.to_parquet(C / "danchi.parquet")

    leaf = v25[v25.level.isin(["2", "4"])].copy()
    listed = set(m.key)
    leaf["danchi"] = [k in listed or any(k[:q] in listed for q in range(9, len(k))) for k in leaf.index]
    for y in vals:
        for c in OLD:
            leaf[f"{c}_{y}"] = vals[y][c].reindex(leaf.index).values
    print("葉の町丁字", len(leaf), "2025 年の人口", int(leaf.n.sum()), "秘匿", int(leaf.x.sum()))
    leaf.reset_index().to_parquet(C / "towns.parquet")
    print("使える団地 (500 人以上)", int((r.n_2025 >= 500).sum()), "うち入居開始の年あり", int(((r.n_2025 >= 500) & r.open.notna()).sum()))
    print("全国の一般世帯", tv[tv.index.str.len() == 5].sum().to_dict())


if __name__ == "__main__":
    main()
