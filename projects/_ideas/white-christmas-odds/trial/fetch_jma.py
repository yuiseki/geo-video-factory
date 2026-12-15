"""気象庁「過去の気象データ検索」から、地点ごとの 12 月の日別値ページを取る。

データ: https://www.data.jma.go.jp/stats/etrn/ の
  select/prefecture.php?prec_no=NN (地点の一覧、viewPoint('s',...) が気象台と特別地域気象観測所)
  view/daily_s1.php?prec_no=NN&block_no=47XXX&year=YYYY&month=12 (日別値、降雪、最深積雪、天気概況 昼/夜)
方法: 1 回ずつ、間隔 (既定 0.6 秒) を空けて取り、REPO/tmp/.cache/white-christmas-odds/raw/ に保存。
      既に保存済みのファイルは取り直さない。
使い方:
  python3 -I fetch_jma.py stations            # 地点一覧を取って stations.json を作る
  python3 -I fetch_jma.py daily <block_no,...|capitals|all> <y0> <y1>
"""
import json, os, re, sys, time, urllib.request

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../../tmp/.cache/white-christmas-odds')
RAW = os.path.join(CACHE, 'raw')
UA = {'User-Agent': 'Mozilla/5.0 (research script)'}
INTERVAL = float(os.environ.get('INTERVAL', '0.6'))
PRECS = [11,12,13,14,15,16,17,18,19,20,21,22,23,24,31,32,33,34,35,36,40,41,42,43,44,45,46,48,49,50,51,52,53,54,55,56,57,60,61,62,63,64,65,66,67,68,69,71,72,73,74,81,82,83,84,85,86,87,88,91]
# 県庁所在地の気象台 (さいたま は熊谷が県の気象台なので熊谷ではなく「さいたま」の観測所は無い。県の代表として熊谷を使う。
# 同様に 滋賀=彦根、三重=津、千葉=千葉、茨城=水戸、栃木=宇都宮、群馬=前橋)
CAPITALS = ['札幌','青森','盛岡','仙台','秋田','山形','福島','水戸','宇都宮','前橋','熊谷','千葉','東京','横浜',
 '新潟','富山','金沢','福井','甲府','長野','岐阜','静岡','名古屋','津','彦根','京都','大阪','神戸','奈良','和歌山',
 '鳥取','松江','岡山','広島','山口','徳島','高松','松山','高知','福岡','佐賀','長崎','熊本','大分','宮崎','鹿児島','那覇']

def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        return open(path, 'rb').read()
    for k in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
            open(path, 'wb').write(b); time.sleep(INTERVAL); return b
        except Exception as e:
            print('retry', url, e, file=sys.stderr); time.sleep(5)
    return b''

def stations():
    os.makedirs(os.path.join(RAW, 'pref'), exist_ok=True)
    out = {}
    for p in PRECS:
        t = get(f'https://www.data.jma.go.jp/stats/etrn/select/prefecture.php?prec_no={p}&block_no=&year=&month=&day=&view=',
                os.path.join(RAW, 'pref', f'{p}.html')).decode('utf-8', 'replace')
        for m in re.finditer(r"viewPoint\('s','(\d+)','([^']*)','([^']*)','(\d+)','([\d.]+)','(\d+)','([\d.]+)','([\d.]+)',(.*?)\)", t):
            b, name, kana, la, lam, lo, lom, h, rest = m.groups()
            if b in out: continue
            out[b] = dict(block=b, prec=p, name=name, lat=int(la)+float(lam)/60, lon=int(lo)+float(lom)/60, height=float(h))
    json.dump(list(out.values()), open(os.path.join(CACHE, 'stations.json'), 'w'), ensure_ascii=False, indent=0)
    print(len(out), 'stations')

def daily(sel, y0, y1):
    st = json.load(open(os.path.join(CACHE, 'stations.json')))
    if sel == 'capitals': st = [s for s in st if s['name'] in CAPITALS]
    elif sel != 'all':
        want = sel.split(','); st = [s for s in st if s['block'] in want or s['name'] in want]
    os.makedirs(os.path.join(RAW, 'daily'), exist_ok=True)
    for y in range(y1, y0 - 1, -1):          # 新しい年から
        for s in st:
            get(f"https://www.data.jma.go.jp/stats/etrn/view/daily_s1.php?prec_no={s['prec']}&block_no={s['block']}&year={y}&month=12&day=&view=",
                os.path.join(RAW, 'daily', f"{s['block']}_{y}12.html"))
        print('done year', y, flush=True)
    print('== done ==', flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'stations': stations()
    else: daily(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
