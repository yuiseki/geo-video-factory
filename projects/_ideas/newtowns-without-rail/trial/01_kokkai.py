"""国会会議録から、対象のニュータウンの名前と鉄道が一緒に出る発言を集める。

再現の手順 (リポジトリの根で):
  python3 projects/_ideas/newtowns-without-rail/trial/01_kokkai.py
国立国会図書館の検索 API を 1 件ずつ、3 秒あけて引く。結果は tmp/.cache/newtowns-without-rail/kokkai/ に置く。
画面には、街の名前から 160 字以内に鉄道の言葉がある所だけを出す。
"""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "tmp/.cache/newtowns-without-rail/kokkai"
NAMES = """竜ケ崎ニュータウン 竜ヶ崎ニュータウン 高蔵寺ニュータウン 桃花台 志段味 長岡ニュータウン 播磨科学公園都市 吉備高原都市
いわきニュータウン 泉パークタウン 秋田新都市 御所野 八戸ニュータウン 八戸新都市 盛岡南 宮崎学園都市 賀茂学園都市 大山田団地
上野新都市 岡山ネオポリス 山陽団地 湘南ライフタウン 国分寺台 成田ニュータウン 千葉ニュータウン 常総ニュータウン 港北ニュータウン
筑波研究学園都市 国際文化公園都市 北摂ニュータウン 三田国際公園都市 泉北ニュータウン 和泉中央丘陵 水と緑の健康都市 林間田園都市
千葉市原ニュータウン 千葉・市原ニュータウン 海浜ニュータウン 向陽台 西神ニュータウン 須磨ニュータウン 情報公園都市 つのいニュータウン 関西文化学術研究都市
多摩ニュータウン 北広島団地""".split()
RAIL = r"鉄道|地下鉄|モノレール|新交通|軌道|新線|延伸|新駅|私鉄|国鉄|足の"


def get(name, start):
    q = urllib.parse.urlencode({"any": name, "startRecord": start, "maximumRecords": 100, "recordPacking": "json"})
    r = urllib.request.Request("https://kokkai.ndl.go.jp/api/speech?" + q, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(r, timeout=90))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in NAMES:
        f = OUT / f"{n}.json"
        if not f.exists():
            recs, s = [], 1
            while s and s < 400:
                j = get(n, s)
                recs += j.get("speechRecord", [])
                s = j.get("nextRecordPosition")
                time.sleep(3)
            f.write_text(json.dumps(recs, ensure_ascii=False))
        recs = json.loads(f.read_text())
        print(f"## {n} {len(recs)}", flush=True)
        for r in sorted(recs, key=lambda r: r["date"]):
            t = r["speech"]
            for m in re.finditer(re.escape(n), t):
                w = t[max(0, m.start() - 160): m.end() + 160]
                if re.search(RAIL, w):
                    print(f"- {r['date']} {r['nameOfHouse']}{r['nameOfMeeting']} {r['speaker']} {r['speechURL']}\n    " + re.sub(r"\s+", "", w), flush=True)
                    break
