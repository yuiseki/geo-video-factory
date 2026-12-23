"""候補を広く拾う。日本語版ウィキペディアの全文検索 API を 7 秒に 1 回聞き、題と前後の文を残す。
候補を見つけるためだけに使い、年の根拠にはしない。結果は tmp/.cache/last-towns-without-roads/wp.tsv
使い方: python3 -I 02_candidates.py
"""
import html, json, re, time, urllib.parse, urllib.request
from pathlib import Path
C = Path(__file__).resolve().parents[4] / 'tmp/.cache/last-towns-without-roads'
Q = ['"陸の孤島" 集落 道路 開通 船', '"陸の孤島" 村 車道 開通 昭和', '"陸の孤島" 漁村 県道 開通', '"陸の孤島" トンネル 開通 冬季',
     '"道路が開通するまで"', '"車道が開通するまで"', '"自動車で訪れることが"', '"船でしか" 集落 半島 道路 開通', '"海路のみ" 集落 道路 開通',
     '"海上交通のみ"', '"車道が通じ" 集落 徒歩', '"車道がなく" 集落', '"車道がない" 集落 住民', '"自動車道が開通" 集落', '"自動車が通れるようになった"', '"自動車が入れるようになった"',
     '"唯一の交通手段" 集落 船 道路 開通 半島', '"定期船" 廃止 道路整備 集落 湾', '"道路がなかった" 集落 船', '"通年通行が可能" 村 冬季 孤立',
     '"冬季は孤立" 村', '"冬期間" 孤立 村役場 トンネル 開通', '"通じる道路がない" 駅', '"車道が通じていない" 集落', '"車道が通じていない" 駅', '"自動車の通れる道" 集落',
     '"陸の孤島" 半島 昭和50年代 開通', '"陸の孤島" 国道 不通区間 解消', '"陸の孤島" 役場 村 自動車', '"渡船" 廃止 県道 開通 半島 集落 昭和50年代', '"バスが開通" 村 県内で最後']
out = open(C / 'wp.tsv', 'w')
seen = {}
for q in Q:
    p = dict(action='query', list='search', srsearch=q, srlimit=50, srprop='snippet', format='json')
    r = urllib.request.Request('https://ja.wikipedia.org/w/api.php?' + urllib.parse.urlencode(p), headers={'User-Agent': 'geo-research-script/1.0'})
    try:
        d = json.load(urllib.request.urlopen(r, timeout=60))
    except Exception as e:
        print('ERR', q, e); time.sleep(60); continue
    print(d['query']['searchinfo']['totalhits'], q)
    for h in d['query']['search']:
        s = re.sub('<[^>]+>', '', html.unescape(h['snippet'])).replace('\n', ' ')
        if h['title'] not in seen:
            seen[h['title']] = 1
            out.write(h['title'] + '\t' + q + '\t' + s + '\n')
    time.sleep(7)
print(len(seen))
