"""国会会議録から、100 ha 以上 300 ha 未満で駅から遠いか、鉄道の話がありそうなニュータウンの名前と鉄道が一緒に出る発言を集める。

再現の手順 (リポジトリの根で):
  python3 projects/_ideas/newtowns-without-rail/trial/08_kokkai_wider.py
国立国会図書館の検索 API を 1 件ずつ、3 秒あけて引く。結果は tmp/.cache/newtowns-without-rail/kokkai/ に置く。
画面には、街の名前から 160 字以内に鉄道の言葉がある所だけを出す。
"""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "tmp/.cache/newtowns-without-rail/kokkai"
NAMES = """洛西ニュータウン 花畔団地 石狩ニュータウン 松園ニュータウン 松園団地 住吉台 太陽ケ丘 八幡台ニュータウン 豊郷台 森の里 春光台 茂庭団地 生目台 大塚台 泉ケ丘ニュータウン 鶴ケ丘ニュータウン 五ケ丘 つつじが丘 山陽団地 伊敷団地 あさひが丘 鷹尾山 牛頸 明石台 茨木サニータウン 猪名川パークタウン 蓬莱団地 蓬莱ニュータウン 清和台 桜ケ丘ハイツ 新多聞 緑苑台 西桑名ネオポリス 八丁平 大津ケ丘 辰巳台 忠生 山崎団地 田原台 皇徳寺 美鈴が丘 明野団地 高陽ニュータウン 芦屋浜 向陽台団地 もみじ台 鶴ケ谷団地 菱野団地 太閤山 日の里 星ケ峯 明舞団地 男山団地 千城台 六甲アイランド 西風新都 東条ニュータウン 南幌ニュータウン 大和団地 辰口ハイタウン 美奈宜の杜 大空団地 愛島 泉ビレッジ 東雁来 明石台 豊崎タウン 郡山東部ニュータウン 郷ケ丘 那智が丘 飛島グリーンヒル 土合ケ原 若松西部 北九州学術研究都市 長命ケ丘 パークプレイス大分 岡三沢 鹿児島市小野 泉市成田 富谷町""".split()
RAIL = r"鉄道|地下鉄|モノレール|新交通|軌道|新線|延伸|新駅|私鉄|国鉄|足の"


def get(name, start):
    q = urllib.parse.urlencode({"any": name, "startRecord": start, "maximumRecords": 100, "recordPacking": "json"})
    r = urllib.request.Request("https://kokkai.ndl.go.jp/api/speech?" + q, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(r, timeout=60))


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in NAMES:
        f = OUT / f"{n}.json"
        if not f.exists():
            recs, s = [], 1
            while s and s < 200:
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
