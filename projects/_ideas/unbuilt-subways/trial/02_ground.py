"""地下鉄の駅と、造られなかった線の駅が、どんな地面の上にあるかを比べる。

再現の手順 (リポジトリの根で、01_walk_share.py のあと):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/unbuilt-subways/trial/02_ground.py
産総研 地質調査総合センターの 20 万分の 1 日本シームレス地質図 V2 の API に、駅の点を 1 つずつ、0.6 秒あけて聞く。
答えは tmp/.cache/unbuilt-subways/geology.json にためる。
地表の地質だけを見る。トンネルの深さの地盤、軟らかさ、地下水は分からない。
"""
import json
import re
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/unbuilt-subways"
HERE = Path(__file__).parent
OPS = {"札幌市": "札幌", "仙台市": "仙台", "東京地下鉄": "東京", "東京都": "東京", "横浜市": "横浜", "名古屋市": "名古屋",
       "京都市": "京都", "大阪市高速電気軌道": "大阪", "神戸市": "神戸", "福岡市": "福岡"}
NOT_SUBWAY = "荒川線|日暮里|南港"


def main():
    s = pd.read_csv(CACHE / "stations.csv")
    s = s[s.N02_004.isin(OPS) & ~s.N02_003.str.contains(NOT_SUBWAY)]
    s = s.assign(group=s.N02_004.map(OPS) + " (地下鉄)").groupby(["group", "N02_005"])[["lat", "lon"]].first().reset_index()
    s.columns = ["group", "station", "lat", "lon"]
    p = pd.read_csv(HERE / "plan_stations.csv", comment="#")
    p = p.assign(group=p.city.str.removesuffix("市") + " (計画の駅)").drop_duplicates(["group", "station"])[["group", "station", "lat", "lon"]]
    s = pd.concat([s, p], ignore_index=True)
    f = CACHE / "geology.json"
    got = json.loads(f.read_text()) if f.exists() else {}
    for la, lo in zip(s.lat, s.lon):
        k = f"{la:.5f},{lo:.5f}"
        if k not in got:
            u = f"https://gbank.gsj.jp/seamless/v2/api/1.2/legend.json?point={k}"
            with urllib.request.urlopen(u, timeout=30) as r:
                got[k] = json.load(r)
            f.write_text(json.dumps(got, ensure_ascii=False))
            time.sleep(0.6)

    def kind(a, b):
        g = got[f"{a:.5f},{b:.5f}"] or {}
        t, lith = g.get("formationAge_ja") or "", g.get("lithology_ja") or ""
        if "人工" in lith or "埋立" in lith or "干拓" in lith:
            return "埋立地"
        if "完新世" in t and "更新世" not in t:
            return "低地 (約 1 万年より新しい)"
        if re.search("段丘|台地", lith):
            return "台地"
        return "そのほか (扇状地、火山の堆積物、古い地層など)"

    s["ground"] = [kind(a, b) for a, b in zip(s.lat, s.lon)]
    s["lithology"] = [(got[f"{a:.5f},{b:.5f}"] or {}).get("lithology_ja") for a, b in zip(s.lat, s.lon)]
    s.to_csv(HERE / "out/ground_stations.csv", index=False)
    t = pd.crosstab(s.group, s.ground)
    t["駅の数"] = t.sum(axis=1)
    for c in t.columns[:-1]:
        t[c + " の割合"] = (t[c] / t["駅の数"]).round(3)
    t.to_csv(HERE / "out/ground.csv")
    print(t.to_string())


if __name__ == "__main__":
    main()
