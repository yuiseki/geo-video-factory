"""国会会議録で「ドライブイン」が出る発言を集め、年ごとに数える。
手順: python3 trial/01_kokkai.py <データ置き場>   (1 回ごとに 1.5 秒待つ。結果は kokkai/drivein.json)
国立国会図書館 国会会議録検索システム 検索用 API https://kokkai.ndl.go.jp/api.html
"""
import sys,json,time,urllib.request,urllib.parse,collections,pathlib
base=pathlib.Path(sys.argv[1])/"kokkai"; base.mkdir(parents=True,exist_ok=True)
def get(word):
    out=[];start=1
    while start:
        q=urllib.parse.urlencode(dict(any=word,recordPacking="json",maximumRecords=100,startRecord=start))
        d=json.load(urllib.request.urlopen("https://kokkai.ndl.go.jp/api/speech?"+q,timeout=60))
        out+=d.get("speechRecord",[]); start=d.get("nextRecordPosition"); time.sleep(1.5)
    return out
p=base/"drivein.json"
if not p.exists():
    r={x["speechID"]:x for w in("ドライブイン","ドライブ・イン") for x in get(w)}
    p.write_text(json.dumps(list(r.values()),ensure_ascii=False))
R=[x for x in json.loads(p.read_text()) if x["speaker"]!="会議録情報"]
c=collections.Counter(x["date"][:4] for x in R)
print(len(R)); print({k:c[k] for k in sorted(c)})
