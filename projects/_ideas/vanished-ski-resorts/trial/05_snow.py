"""雪を測っている気象庁の観測所の、寒候年ごとの最深積雪を取る。

データ: 気象庁「過去の気象データ検索」年ごとの値 (公共データ利用規約 PDL1.0、出典の記載で商用可)
  観測所の一覧: 都道府県のページ prefecture.php の viewPoint。取得は 1 件ずつ 0.7 秒あける。
値の記号: 「]」は資料不足値で使わない。「)」は準正常値で使う。「×」「///」「#」は欠測。
出力: cache/snow.json = [{name, lat, lon, z, years: {年: cm}}]
"""
import json, re, html, time, urllib.request
from pathlib import Path
REPO = Path(__file__).resolve().parents[4]; C = REPO / 'tmp/.cache/vanished-ski-resorts'; D = C / 'jma'; D.mkdir(parents=True, exist_ok=True)
B = 'https://www.data.jma.go.jp/stats/etrn/'


def get(u, p):
    if not p.exists():
        for a in range(4):
            try: b = urllib.request.urlopen(urllib.request.Request(B + u, headers={'User-Agent': 'geo-video-factory/1.0'}), timeout=60).read(); break
            except Exception: time.sleep(5 * (a + 1))
        else: raise RuntimeError(u)
        p.write_bytes(b); time.sleep(.7)
    return p.read_text(errors='ignore')


out = []
for prec in list(range(11, 25)) + list(range(31, 37)) + list(range(40, 58)) + list(range(60, 75)) + list(range(81, 89)):
    t = get(f'select/prefecture.php?prec_no={prec}&block_no=&year=&month=&day=&view=', D / f'pref_{prec}.html')
    seen = {}
    for m in re.findall(r"viewPoint\(([^)]*)\)", t):
        v = [x.strip("'") for x in m.split(',')]
        if len(v) > 12 and v[1] not in seen: seen[v[1]] = v
    for b, v in seen.items():
        # 並び: a/s, block, 名, カナ, 緯度度, 緯度分, 経度度, 経度分, 標高, 降水, 風, 気温, 日照, 積雪, ...
        if v[13] != '1': continue
        k = 's' if v[0] == 's' else 'a'
        q = get(f'view/annually_{k}.php?prec_no={prec}&block_no={b}&year=&month=&day=&view=', D / f'y_{prec}_{b}.html')
        ys = {}
        for r in re.findall(r'<tr[^>]*>(.*?)</tr>', q, re.S):
            c = [html.unescape(re.sub(r'<[^>]+>', '', x)).strip() for x in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)]
            if not c or not re.match(r'^(19|20)\d\d', c[0]): continue
            v0 = c[23] if k == 's' and len(c) > 24 else c[-1]     # 最深積雪 (官署は 24 列目、アメダスは最後の列)
            m = re.match(r'^(\d+)( \))?$', v0)
            if m: ys[c[0][:4]] = int(m[1])
            elif v0 == '--': ys[c[0][:4]] = 0
        out.append(dict(block=b, kind=k, prec=prec, name=v[2], lat=int(v[4]) + float(v[5]) / 60, lon=int(v[6]) + float(v[7]) / 60, z=float(v[8] or 0), years=ys))
(C / 'snow.json').write_text(json.dumps(out, ensure_ascii=False)); print(len(out)); print('== done ==')
