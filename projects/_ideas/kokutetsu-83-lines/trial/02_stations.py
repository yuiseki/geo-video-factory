"""83 線の駅の並びと位置を集める。
再現: リポジトリの根で python3 projects/_ideas/kokutetsu-83-lines/trial/02_stations.py
ウィキペディア日本語版 (CC BY-SA) の路線の記事の駅一覧から駅名を順に取り、駅の記事の座標を付ける。
結果は tmp/.cache/kokutetsu-83-lines/stations.json。1 件ずつ、間を空けて取る。取ったものは wiki/ に残し、2 回目は通信しない。
"""
import csv, json, re, subprocess, time, urllib.parse
from pathlib import Path

H = Path(__file__).resolve().parents[1]
C = H.parents[2] / "tmp/.cache/kokutetsu-83-lines"
(C / "wiki").mkdir(exist_ok=True)


def api(key, host="ja.wikipedia.org", **q):
    f = C / "wiki" / (key.replace("/", "_") + ".json")
    if not f.exists():
        u = f"https://{host}/w/api.php?" + urllib.parse.urlencode(dict(q, format="json", formatversion=2))
        for wait in (120, 300, 0):
            b = subprocess.run(["curl", "-sL", "--compressed", "-A", "geo-research/1.0", u], capture_output=True, check=True).stdout
            time.sleep(8)
            if b.startswith(b"{"):
                break
            time.sleep(wait)  # 断られたら長く待つ
        else:
            raise SystemExit("API に断られた: " + key)
        f.write_bytes(b)
    return json.loads(f.read_text())


raw = json.loads((C / "src/w_toku.json").read_text())["parse"]["wikitext"]["*"]
link = {}
for m in re.finditer(r"^!(?:rowspan=\"\d+\"\|)?\[\[([^\]]+)\]\]", raw, re.M):
    a, _, b = m[1].partition("|")
    link[b or a] = a.split("#")[0]
rows = list(csv.DictReader(open(H / "research/lines.csv")))
res, text = {}, {}
pages = sorted({link[r["name"]] for r in rows})
for i in range(0, len(pages), 25):  # 25 本ずつまとめて 1 回で取る
    d = api(f"lines_{i:03d}", action="query", titles="|".join(pages[i:i + 25]), prop="revisions", rvprop="content", rvslots="main", redirects=1)["query"]
    for p in d["pages"]:
        text[p["title"]] = p["revisions"][0]["slots"]["main"]["content"]
    for k in ("normalized", "redirects"):
        for x in d.get(k, []):
            if x["to"] in text:
                text[x["from"]] = text[x["to"]]
for r in rows:
    n = r["name"]
    t = text[link[n]]
    s = re.search(r"\n==+ *[^=\n]*(?:駅|停車場|接続路線)[^=\n]*(?:一覧|覧)?[^=\n]* *==+\n(.*)", t, re.S)
    b = s[1] if s else t
    seq = []
    for m in re.finditer(r"\[\[([^\]|#]+?(?:駅|信号場|仮乗降場)(?: ?\([^)]*\))?)(?:\|[^\]]*)?\]\]", b):
        if m[1] not in seq and "鉄道駅" not in m[1]:
            seq.append(m[1])
    res[n] = seq
titles = sorted({x for v in res.values() for x in v})
co = {}
batches = [(f"coord_{i:04d}", titles[i:i + 40], 50) for i in range(0, len(titles), 40)]
batches.append(None)  # ここまでで座標が付かなかった駅を、もう一度まとめて聞く
k = 0
while k < len(batches):
    if batches[k] is None:
        miss = [x for x in titles if x not in co]
        batches = batches[:k] + [(f"again_{i:04d}", miss[i:i + 40], "max") for i in range(0, len(miss), 40)]
        if k >= len(batches):
            break
    key, names, limit = batches[k]
    k += 1
    d = api(key, action="query", titles="|".join(names), prop="coordinates", redirects=1, colimit=limit)["query"]
    back = {}
    for w in ("normalized", "redirects"):
        for x in d.get(w, []):
            back.setdefault(x["to"], []).append(x["from"])
    for p in d["pages"]:
        if "coordinates" in p:
            c = (p["coordinates"][0]["lon"], p["coordinates"][0]["lat"])
            for t in [p["title"]] + back.get(p["title"], []):
                co[t] = c
                for u in back.get(t, []):
                    co[u] = c
miss = [x for x in titles if x not in co]  # 記事に座標が無い駅は、ウィキデータ (CC0) の座標を使う
for i in range(0, len(miss), 50):
    d = api(f"wd_{i:04d}", "www.wikidata.org", action="wbgetentities", sites="jawiki", titles="|".join(miss[i:i + 50]), props="claims|sitelinks", sitefilter="jawiki")
    for e in (d["entities"].values() if isinstance(d["entities"], dict) else d["entities"]):
        try:
            v = e["claims"]["P625"][0]["mainsnak"]["datavalue"]["value"]
            co[e["sitelinks"]["jawiki"]["title"]] = (v["longitude"], v["latitude"])
        except KeyError:
            pass
json.dump({n: [(x, co.get(x)) for x in v] for n, v in res.items()}, open(C / "stations.json", "w"), ensure_ascii=False, indent=0)
for r in rows:
    v = res[r["name"]]
    print(r["name"], r["section"], len(v), "座標", sum(x in co for x in v), v[:2], v[-2:])
