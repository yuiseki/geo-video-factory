"""家計調査の牛肉と豚肉の支出を、都道府県庁所在市ごとに比べる。

データ: 総務省統計局 家計調査 (二人以上の世帯) 品目別都道府県庁所在市及び政令指定都市ランキング
  2023 年〜2025 年平均、肉類 (https://www.stat.go.jp/data/kakei/5.htm の rank03.xlsx)
  取得先: REPO/tmp/.cache/east-west-lines/dl_kakei/rank03.xlsx (curl で 1 回取得)
方法: 表は品目ごとに (順位, 市, 金額) の並び。牛肉と豚肉の「金額」列を読み、
  県庁所在市 (東京は東京都区部) について 牛肉 / 豚肉 の比を出す。比が 1 を超える市の県を「牛肉の国」とする。
出力: trial/out/kakei_beef_pork.json と標準出力
使い方: uv run --no-project --with openpyxl python -I trial/02_kakei_beef_pork.py
"""
import json, pathlib, openpyxl
REPO = pathlib.Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
X = REPO / 'tmp/.cache/east-west-lines/dl_kakei/rank03.xlsx'
OUT = REPO / 'projects/2026/12/15/east-west-lines/trial/out/kakei_beef_pork.json'
CAP = {'札幌市':'01','青森市':'02','盛岡市':'03','仙台市':'04','秋田市':'05','山形市':'06','福島市':'07','水戸市':'08','宇都宮市':'09','前橋市':'10','さいたま市':'11','千葉市':'12','東京都区部':'13','横浜市':'14','新潟市':'15','富山市':'16','金沢市':'17','福井市':'18','甲府市':'19','長野市':'20','岐阜市':'21','静岡市':'22','名古屋市':'23','津市':'24','大津市':'25','京都市':'26','大阪市':'27','神戸市':'28','奈良市':'29','和歌山市':'30','鳥取市':'31','松江市':'32','岡山市':'33','広島市':'34','山口市':'35','徳島市':'36','高松市':'37','松山市':'38','高知市':'39','福岡市':'40','佐賀市':'41','長崎市':'42','熊本市':'43','大分市':'44','宮崎市':'45','鹿児島市':'46','那覇市':'47'}
ws = openpyxl.load_workbook(X, read_only=True).worksheets[0]
rows = list(ws.iter_rows(values_only=True))
head = rows[2]
def col(item):
    # 品目名が最初に出る列 = 金額の市名列。値はその右
    for i, h in enumerate(head):
        if h == item:
            return i
    raise KeyError(item)
res = {}
for item in ['牛肉', '豚肉']:
    i = col(item)
    # rows[2] の列 i が品目名、データ行では列 i に市名、i+1 に金額
    d = {}
    for r in rows[4:]:
        if r[i] and r[i + 1] is not None:
            d[r[i]] = float(r[i + 1])
    res[item] = d
out = {}
for city, pc in CAP.items():
    b, p = res['牛肉'][city], res['豚肉'][city]
    out[pc] = {'city': city, 'beef_yen': b, 'pork_yen': p, 'ratio': round(b / p, 3)}
nat = (res['牛肉']['全国'], res['豚肉']['全国'])
print('全国', nat, round(nat[0] / nat[1], 3))
for pc in sorted(out):
    o = out[pc]
    print(pc, o['city'], int(o['beef_yen']), int(o['pork_yen']), o['ratio'], '牛' if o['ratio'] > 1 else '豚')
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps({'national': nat, 'by_pref': out}, ensure_ascii=False, indent=1))
