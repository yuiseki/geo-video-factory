"""国会会議録検索システムの API で、峠と国道とトンネルの発言を取り、理由の語のまわりを書き出す。
使い方: 10_kokkai.py "語 語" [語のまわりを見る語...]   結果は tmp/.cache/bypassed-passes/kokkai/ に残す"""
import json, re, sys, time, urllib.parse, urllib.request
from pathlib import Path
C = Path(__file__).resolve().parents[4] / 'tmp/.cache/bypassed-passes/kokkai'
q, keys = sys.argv[1], sys.argv[2:]
f = C / (q.replace(' ', '_') + '.json')
if not f.exists():
    rec, s = [], 1
    while s and s < 300:
        u = 'https://kokkai.ndl.go.jp/api/speech?' + urllib.parse.urlencode(dict(any=q, maximumRecords=100, startRecord=s, recordPacking='json'))
        d = json.load(urllib.request.urlopen(u, timeout=60))
        rec += d.get('speechRecord', [])
        s = d.get('nextRecordPosition')
        time.sleep(1)
    json.dump(rec, open(f, 'w'), ensure_ascii=False)
rec = json.load(open(f))
print('発言', len(rec))
for r in rec:
    t = r['speech'].replace('\r\n', '')
    for s in re.split('(?<=。)', t):
        if all(k in s for k in keys):
            i = t.index(s)
            print(r['date'], r['nameOfHouse'], r['nameOfMeeting'], r['speaker'], r['speakerPosition'] or '', r['speechURL'], '\n   ', t[max(0, i - 60):i + len(s) + 60][:420])
