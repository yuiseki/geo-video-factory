"""街の区域か 500 m 以内にある駅のうち、事業の開始より後に開業した最初の駅の年を集める。

  python3 projects/_ideas/newtowns-without-rail/trial/03_opened.py
開業の年は Wikipedia (CC BY-SA) の駅の記事の「開業年月日」から読む。手がかりと確かめ用で、
動画で言う駅は research/findings.md に書いた会社か自治体の資料で確かめる。15 秒あけて 1 件ずつ取る。
"""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
HERE = Path(__file__).resolve().parent
C = Path(__file__).resolve().parents[4] / "tmp/.cache/newtowns-without-rail/eki"
S = """1 あいの里教育大駅|15 戸頭駅|16 つくば駅|17 八潮駅|18 浦和美園駅|19 北坂戸駅|20 東川口駅|21 稲毛海岸駅|22 検見川浜駅|23 海浜幕張駅|23 幕張豊砂駅
24 おゆみ野駅|24 ちはら台駅|26 小室駅|26 印旛日本医大駅|27 成田湯川駅|29 新浦安駅|32 高島平駅|33 八王子みなみ野駅|34 京王永山駅|35 たまプラーザ駅|36 センター南駅
42 桃花台東駅|45 高の原駅|46 泉ケ丘駅|47 南千里駅|48 彩都西駅|49 和泉中央駅|51 荒本駅|52 名谷駅|53 学園都市駅|53 西神中央駅|54 フラワータウン駅
57 林間田園都市駅|62 伏石駅|44 四十九駅|28 上総村上駅|43 星川駅 (三重県)|58 津ノ井駅|61 西高屋駅|40 小幡緑地駅"""
C.mkdir(parents=True, exist_ok=True)
T = pd.read_csv(HERE.parent / "research/towns.csv").set_index("id")
out = []
for e in S.replace("\n", "|").split("|"):
    i, n = e.split(" ", 1); f = C / (n + ".txt")
    if not f.exists():
        q = urllib.parse.urlencode(dict(action="query", prop="revisions", rvprop="content", rvslots="main", titles=n, redirects=1, format="json"))
        r = urllib.request.Request("https://ja.wikipedia.org/w/api.php?" + q, headers={"User-Agent": "geo-research/1.0"})
        p = list(json.load(urllib.request.urlopen(r, timeout=60))["query"]["pages"].values())[0]
        f.write_text(p["revisions"][0]["slots"]["main"]["*"] if "revisions" in p else ""); time.sleep(15)
    m = re.findall(r"開業年月日\s*=[^\n]*?(\d{4})", f.read_text())
    y = min(map(int, m)) if m else None
    s = int(T.start[int(i)])
    out.append(dict(id=int(i), town=T.name_[int(i)] if "name_" in T else T["name"][int(i)], start=s, station=n, opened=y, wait=(y - s) if y else None))
R = pd.DataFrame(out).sort_values("wait", ascending=False); R.to_csv(HERE.parent / "research/opened.csv", index=False); print(R.to_string())
