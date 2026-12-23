"""国会会議録検索システムの API (kokkai.ndl.go.jp) で発言を集め、語のまわりを書き出す。1 秒に 1 回だけ聞く。

使い方: python3 -I 01_kokkai.py "語 語" [まわりを見る正規表現] [出す件数] [until=YYYY-MM-DD]
結果は tmp/.cache/last-towns-without-roads/kokkai/ に残す (2 回目からは聞き直さない)。
"""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

C = Path(__file__).resolve().parents[4] / 'tmp/.cache/last-towns-without-roads/kokkai'
C.mkdir(parents=True, exist_ok=True)
args = [a for a in sys.argv[1:] if not a.startswith('until=')]
until = next((a[6:] for a in sys.argv[1:] if a.startswith('until=')), None)
q = args[0]
pat = args[1] if len(args) > 1 else q.split()[0]
top = int(args[2]) if len(args) > 2 else 12
f = C / (q.replace(' ', '_') + (f'_{until}' if until else '') + '.json')
if not f.exists():
    rec, s = [], 1
    while s and s < 400:
        p = dict(any=q, maximumRecords=100, startRecord=s, recordPacking='json')
        if until:
            p['until'] = until
        with urllib.request.urlopen('https://kokkai.ndl.go.jp/api/speech?' + urllib.parse.urlencode(p), timeout=60) as r:
            d = json.load(r)
        rec += d.get('speechRecord', [])
        s = d.get('nextRecordPosition')
        time.sleep(1)
    f.write_text(json.dumps(rec, ensure_ascii=False))
rec = json.loads(f.read_text())
rec.sort(key=lambda r: r['date'])
print(f'## {q}: 発言 {len(rec)}')
n = 0
for r in rec:
    t = r['speech'].replace('\r\n', '').replace('\u3000', '')
    m = re.search(pat, t)
    if not m or n >= top:
        continue
    n += 1
    print(r['date'], r['nameOfHouse'], r['nameOfMeeting'], r['speaker'], r['speechURL'])
    print('   ', t[max(0, m.start() - 170):m.end() + 230])
