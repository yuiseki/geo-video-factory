"""ホワイトクリスマスの確率を、定義ごと・地点ごとに数える。

データ: parse_jma.py が書いた REPO/tmp/.cache/white-christmas-odds/xmas_days.csv (12 月 23〜26 日の日別値)
定義:
  A  24 日か 25 日に雪が降った: 24・25 日の降雪合計が 1 cm 以上、または 24・25 日の天気概況 (昼 06-18 時、夜 18-翌 06 時) に「雪」か「みぞれ」
  A_fall  A のうち降雪合計 1 cm 以上だけ
  B  25 日に積雪がある: 25 日の最深積雪が 1 cm 以上 (日別値に 9 時の積雪は無いので、その日の最大で代える)
  C  イブの夜に雪: 24 日の夜 (18 時〜25 日 6 時) の天気概況に「雪」か「みぞれ」
  UK イギリス気象庁ふう: 25 日の 0〜24 時に雪片が 1 つでも。概況の 24 日夜 (0〜6 時を含む) か 25 日昼に「雪」「みぞれ」、
     または 25 日の降雪 1 cm 以上 (概況に出ない短い雪は拾えない)
年の数え方: その年の 24・25 日の概況が両方とも空でない年だけを分母にする。
出力: REPO/tmp/.cache/white-christmas-odds/station_year.csv と、標準出力の要約、trial/out/summary.json
使い方: python3 -I analyze.py
"""
import csv, json, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, '../../../../tmp/.cache/white-christmas-odds')
st = {s['block']: s for s in json.load(open(os.path.join(CACHE, 'stations.json')))}
D = collections.defaultdict(dict)
for r in csv.DictReader(open(os.path.join(CACHE, 'xmas_days.csv'))):
    D[(r['block'], int(r['year']))][int(r['day'])] = r
def f(v):
    try: return float(v)
    except: return None
def snowy(s): return ('雪' in s) or ('みぞれ' in s)
def okwx(s): return s not in ('', '///', '×') and not s.startswith('/')
SY = []
for (b, y), dd in D.items():
    d24, d25 = dd.get(24), dd.get(25)
    if not d24 or not d25: continue
    wx = [d24['wx_day'], d24['wx_night'], d25['wx_day'], d25['wx_night']]
    has_wx = all(okwx(w) for w in wx)
    sf24, sf25 = f(d24['snowfall']), f(d25['snowfall']); dp25 = f(d25['depth'])
    fall = (sf24 or 0) >= 1 or (sf25 or 0) >= 1
    A = fall or any(snowy(w) for w in wx)
    SY.append(dict(block=b, name=st[b]['name'], year=y, has_wx=int(has_wx), has_fall=int(sf24 is not None or sf25 is not None),
        has_depth=int(dp25 is not None), A=int(A), A_fall=int(fall), A_wx=int(any(snowy(w) for w in wx)),
        B=int((dp25 or 0) >= 1), C=int(snowy(d24['wx_night'])),
        UK=int(snowy(d24['wx_night']) or snowy(d25['wx_day']) or (sf25 or 0) >= 1),
        depth25=dp25, tmax25=f(d25['tmax'])))
SY.sort(key=lambda r: (r['block'], r['year']))
with open(os.path.join(CACHE, 'station_year.csv'), 'w', newline='') as fo:
    w = csv.DictWriter(fo, fieldnames=list(SY[0].keys())); w.writeheader(); w.writerows(SY)
print(len(SY), 'station-years')
