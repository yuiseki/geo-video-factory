"""国の出先機関の「名称、位置、管轄区域」を定める組織令と組織規則を、e-Gov 法令 API から取る。

手順 (リポジトリの根で):
  python3 -I projects/_ideas/takamatsu-matsuyama/trial/01_fetch_laws.py
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I projects/_ideas/takamatsu-matsuyama/trial/02_office_rows.py
出力: tmp/.cache/takamatsu-matsuyama/laws/<法令 ID>.xml と titles.json
"""
import json, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "tmp/.cache/takamatsu-matsuyama/laws"
OUT.mkdir(parents=True, exist_ok=True)
API = "https://laws.e-gov.go.jp/api/2/"
WORDS = ["組織令", "組織規則", "組織規程", "下級裁判所の設立", "検察庁の位置", "地方支分部局", "管区", "地方事務局", "地方事務所",
         "管轄区域"]

def get(url):
    time.sleep(1)
    with urllib.request.urlopen(url, timeout=90) as r:
        return r.read()

titles = {}
for w in WORDS:
    d = json.loads(get(API + "laws?limit=200&law_title=" + urllib.parse.quote(w)))
    for l in d["laws"]:
        if (l.get("current_revision_info") or l["revision_info"]).get("repeal_status", "None") != "None":
            continue
        titles[l["law_info"]["law_id"]] = l["revision_info"]["law_title"]
(OUT / "titles.json").write_text(json.dumps(titles, ensure_ascii=False, indent=1))
print(len(titles))
for i, t in titles.items():
    p = OUT / f"{i}.xml"
    if p.exists():
        continue
    try:
        p.write_bytes(get(API + f"law_data/{i}?law_full_text_format=xml&response_format=xml"))
    except Exception as e:
        print("失敗", i, t, e)
