"""目で確かめた跡の一覧 (research/confirmed_sites.csv) と、確認用の図を作る。

使い方: python3 06_confirm_and_maps.py <キャッシュのフォルダ> <企画のフォルダ>
判定: 一致率の高い順に 120 か所を、国土地理院の昔の写真、今の写真、淡色地図で並べて目で見た結果をここに書いた。
      「走路」= 昔の写真に走路そのものが見える、「区画」= 昔の写真ではもう畑や家だが丸い縁が見える。
図の写真と地図は国土地理院の地理院タイル、海岸線は OpenStreetMap。個人サイトの走路の線は図に入れない。
"""
import sys, json, csv, re, os, collections
D, W = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
C = {}
def add(kind, seen, names):
    for n in names.split('、'): C[n] = (kind, seen)
add('住宅地などの道', '走路', '松江競馬場、五日市競馬場、伊勢崎競馬場、青森競馬場（佃）、古河競馬場（北町）、岡崎競馬場（羽根町）、目黒競馬場、養老競馬場、鹿屋競馬場、北方競馬場、福間競馬場')
add('住宅地などの道', '区画', '倉敷競馬場、三津浜競馬場、荒川沖競馬場、酒田競馬場、松本競馬場（たつみ原）、鈴川競馬場、花岳競馬場(小田原競馬場)、藤江競馬場、日高競馬場、小林競馬場')
add('公園や運動場', '走路', '横濱競馬場、宇都宮競馬場、郡山競馬場、春木競馬場、旧・盛岡競馬場、別府競馬場、野付牛競馬場、原町競馬場（戦後）、岡山競馬場（三蟠）')
add('公園や運動場', '区画', '伊那競馬場')
add('学校、病院、団地、施設の敷地', '走路', '高崎競馬場、紀三井寺競馬場、戸塚競馬場（汲沢町）、桟橋競馬場、京都長岡競馬場、柏競馬場、金沢競馬場（新神田）、取手競馬場、八橋競馬場')
add('田畑、河川敷、空き地の縁', '走路', '奈良競馬場（秋篠）、淡路競馬場、仏生山競馬場、三条競馬場、後三年競馬場、益田競馬場')
add('田畑、河川敷、空き地の縁', '区画', '鳴門競馬場')
add('消えた (昔の写真に走路が見えるが、今の道に形が無い)', '走路', '関屋競馬場、佐賀競馬場（神野）、福井競馬場（文京）、岡山競馬場（原尾島）、大阪競馬場（八尾）、仙台競馬場')
M = {r['name']: r for r in json.load(open(f'{D}/match.json'))}
miss = [n for n in C if n not in M]; assert not miss, miss
rows = sorted([(k, s, n, M[n]) for n, (k, s) in C.items()], key=lambda r: (r[0].startswith('消えた'), r[0], -r[3]['hit']))
with open(f'{W}/research/confirmed_sites.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['場所', '県など', '緯度', '経度', '残り方', '昔の写真', '今の道との一致率', 'ずらした対照の平均'])
    for k, s, n, m in rows: w.writerow([n, m['pref'], f"{m['lat']:.3f}", f"{m['lon']:.3f}", k, s, m['hit'], m['ctrl']])
keep = [r for r in rows if not r[0].startswith('消えた')]
print('形が残る', len(keep), collections.Counter(r[0] for r in keep), collections.Counter(r[1] for r in keep))
import numpy as np
a = np.array([[r[3]['hit'], r[3]['ctrl']] for r in keep]); print('一致率の中央値', np.median(a, 0))
# 終わりの年と理由 (個人サイトの一覧を数えたもの。手がかり)
F = json.load(open(f'{D}/docs/fc2.json')); E = []; why = collections.Counter()
for x in F:
    y = [int(v) for v in re.findall(r'(1[89]\d\d|20\d\d)', x['f'].get('開催年', ''))]
    if y: E.append(max(y))
    t = ' '.join(x['f'].get(k, '') for k in ('廃止理由', '移転理由', '移設理由'))
    if t.strip():
        why['理由の記載あり'] += 1
        for k, p in dict(法律1939='軍馬資源|1場に制限|3場に制限', 規則1927='2場に制限|２場に制限|地方競馬規則', 売上='売上不振|経営不振', 宅地化='宅地|市街', 川='河川|分水|洪水|氾濫', 軍と工場='軍需|飛行機|接収|製鉄|陸軍|海軍').items(): why[k] += bool(re.search(p, t))
print('終わりの年', len(E), '1927〜32', sum(1927 <= y <= 1932 for y in E), '1937〜39', sum(1937 <= y <= 1939 for y in E), '1938〜39', sum(1938 <= y <= 1939 for y in E), '1948〜64', sum(1948 <= y <= 1964 for y in E), '2000 以後', sum(y >= 2000 for y in E)); print(why)
L = [int(m[1].replace(',', '')) for x in F if (m := re.search(r'1周\s*([\d,]+)', x['f'].get('コース', '')))]; L = [v for v in L if v > 300]
print('1 周', len(L), collections.Counter(L).most_common(5))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fp = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; fm.fontManager.addfont(fp); plt.rcParams['font.family'] = fm.FontProperties(fname=fp).get_name()
O = f'{W}/trial/out'; os.makedirs(O, exist_ok=True)
P = np.array(json.load(open(f'{D}/poi.json'))['L'])[::6]
col = dict(zip(['住宅地などの道', '公園や運動場', '学校、病院、団地、施設の敷地', '田畑、河川敷、空き地の縁'], ['#e4572e', '#2e9e5b', '#2f6db5', '#b8860b']))
fig, ax = plt.subplots(figsize=(12, 12)); ax.scatter(P[:, 0], P[:, 1], s=.15, c='#999')
for k, c in col.items():
    q = [r[3] for r in keep if r[0] == k]; ax.scatter([m['lon'] for m in q], [m['lat'] for m in q], s=110, c=c, ec='white', label=f'{k} {len(q)}')
ax.set_xlim(128.5, 146); ax.set_ylim(30.8, 45.8); ax.set_aspect(1.24); ax.axis('off'); ax.legend(loc='upper left', fontsize=15, frameon=False)
ax.set_title(f'消えた競馬場の形が、いまも残る {len(keep)} か所', fontsize=26); fig.text(.5, .06, '海岸線 © OpenStreetMap contributors / 国土地理院の空中写真と地図を目で見て判定', ha='center', fontsize=12); fig.savefig(f'{O}/map_confirmed.png', dpi=90, bbox_inches='tight'); plt.close()
fig, ax = plt.subplots(figsize=(13, 6)); b = collections.Counter(E); ys = range(1905, 2023); ax.bar(ys, [b[y] for y in ys], color=['#e4572e' if y in (1938, 1939) else '#7a8aa0' for y in ys]); ax.set_title('消えた競馬場は、いつ終わったか (最後の開催年)', fontsize=22); ax.tick_params(labelsize=14)
ax.text(1941, 27, '1939 年 軍馬資源保護法', fontsize=16, color='#e4572e'); [ax.spines[s].set_visible(False) for s in ('top', 'right')]
fig.text(.5, -.03, f'個人の一覧「競馬場跡地マイマップ」の {len(E)} 件を数えた。確認用', ha='center', fontsize=12); fig.savefig(f'{O}/end_years.png', dpi=90, bbox_inches='tight'); plt.close()
os.chdir(D); sys.path.insert(0, D); import sheet; from PIL import Image, ImageDraw, ImageFont
f1 = ImageFont.truetype(fp, 26); f2 = ImageFont.truetype(fp, 18)
G = [('福間競馬場', '福岡県福津市 西福間', 'ort_old10', '1961〜69'), ('五日市競馬場', '広島市佐伯区 五日市中央', 'ort_old10', '1961〜69'), ('酒田競馬場', '山形県酒田市 光ケ丘', 'ort_old10', '1961〜69'), ('岡山競馬場（三蟠）', '岡山市 江並', 'ort_old10', '1961〜69'), ('松江競馬場', '島根県松江市 浜乃木', 'ort_old10', '1961〜69'), ('関屋競馬場', '新潟市 信濃町と文京町 (形が残らない例)', 'ort_USA10', '1945〜50')]
B = 520; im = Image.new('RGB', (B * 4, (B + 44) * 3 + 30), 'white'); d = ImageDraw.Draw(im)
for i, (n, t, l, y) in enumerate(G):
    s = M[n]; x0, y0 = (i % 2) * 2 * B, (i // 2) * (B + 44); d.text((x0 + 8, y0 + 4), f'{t}', font=f1, fill='black')
    for j, (a, c) in enumerate([(l, y + ' 年ごろ'), ('pale', 'いま')]):
        p = sheet.patch(a, s['lat'], s['lon'], 17, 1150).resize((B, B), Image.LANCZOS); im.paste(p, (x0 + j * B, y0 + 44)); d.text((x0 + j * B + 8, y0 + 50), c, font=f1, fill='#d00', stroke_width=3, stroke_fill='white')
d.text((8, im.height - 27), '出典: 国土地理院 地理院タイル (年代別の空中写真、淡色地図)', font=f2, fill='black'); im.save(f'{O}/then_and_now.png')
