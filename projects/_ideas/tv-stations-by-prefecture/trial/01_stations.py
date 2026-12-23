"""民放の地上波テレビ局の一覧 (stations.csv) と、47 都道府県の数え上げ (out/prefs.csv) を作る。

再現の手順 (リポジトリの一番上で):
  1. python3 -I projects/_ideas/tv-stations-by-prefecture/trial/01_stations.py <開局日の一覧の html>
  html は「地上デジタルテレビ放送局一覧」系の個人の年表 (二次資料)。局名と区域と開局日だけを読む。
数え方 (計算の前に決めた):
  対象の局 = その都道府県を放送対象地域に含む民放の地上波テレビ局。NHK、放送大学、BS、CS は数えない。
  本社の局 = 本社がその都道府県にある局 (民放連の会員名簿 2026-07-01 で確かめた)。
  広域の局は、区域に入るすべての都府県で 1 と数える。独立局も 1 と数える。
  区域の外から電波やケーブルで見える局は数えない。
照合: 総務省 令和2年版情報通信白書 図表5-1-8-6 (2019 年度) の 47 都道府県のチャンネル数。
"""
import csv, html, re, sys
from pathlib import Path
from collections import Counter
HERE = Path(__file__).parent
KANTO = '東京 神奈川 埼玉 千葉 茨城 栃木 群馬'.split(); CHUKYO = '愛知 岐阜 三重'.split()
KINKI = '大阪 京都 兵庫 滋賀 奈良 和歌山'.split()
AREA = {'関東広域圏': KANTO, '中京広域圏': CHUKYO, '近畿広域圏': KINKI, '岡山・香川': ['岡山', '香川'], '鳥取・島根': ['鳥取', '島根']}
PREFS = ('北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 '
         '滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄').split()
# 広域と 2 県の局の本社。ほかは区域と本社の県が同じ
HQ = {'NTV': '東京', 'TBS': '東京', 'EX': '東京', 'CX': '東京', 'TX': '東京', 'CBC': '愛知', 'THK': '愛知', 'NBN': '愛知', 'CTV': '愛知',
      'ABC': '大阪', 'KTV': '大阪', 'ytv': '大阪', 'MBS': '大阪', 'RSK': '岡山', 'OHK': '岡山', 'TSC': '岡山', 'RNC': '香川', 'KSB': '香川',
      'NKT': '鳥取', 'BSS': '鳥取', 'TSK': '島根'}
WHITE = {6: '東京 神奈川 埼玉 千葉 栃木 群馬', 5: '北海道 茨城 愛知 岐阜 三重 大阪 京都 兵庫 滋賀 奈良 和歌山 岡山 香川 福岡',
         4: '岩手 宮城 山形 福島 新潟 長野 静岡 石川 広島 愛媛 長崎 熊本 鹿児島', 3: '青森 秋田 富山 鳥取 島根 山口 高知 大分 沖縄',
         2: '山梨 福井 宮崎', 1: '徳島 佐賀'}


def main():
    s = open(sys.argv[1], 'rb').read().decode('cp932', 'replace')
    out, seen = [], set()
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', s, re.S):
        c = [re.sub(r'\s', '', html.unescape(re.sub('<[^>]+>', '', x))) for x in re.findall(r'<td[^>]*>(.*?)</td>', r, re.S)]
        if '予備免許失効' in ''.join(c):
            break       # ここまでがテレビの親局の表。後ろは失効した局とデジタル、ラジオの表
        if len(c) < 13:
            continue
        m = re.match(r'(\d{4})\.(\d+)/(\d+)$', c[4])
        if not m or not c[2].endswith('日') or int(m[1]) > 1999:
            continue
        ab = c[7].strip('()'); area = c[11]
        if ab == 'TVA': area = '愛知'       # テレビ愛知は愛知県だけの局。元の表は中京広域圏と書く
        if ab in seen or len(c[12]) == 0: continue
        if ab == '' : continue
        seen.add(ab)
        prefs = AREA.get(area, [area])
        assert all(p in PREFS for p in prefs), (ab, area)
        name = c[9].replace('(株)', '')
        out.append(dict(ryaku=ab, name=name, hq=HQ.get(ab, prefs[0]), area=area, kaikyoku=f'{m[1]}-{int(m[2]):02}-{int(m[3]):02}', kaikyoku_source='二次資料'))
    out.sort(key=lambda d: d['kaikyoku'])
    with open(HERE / 'stations.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, out[0]); w.writeheader(); w.writerows(out)
    print('局', len(out))
    tgt = Counter(p for d in out for p in AREA.get(d['area'], [d['area']])); hq = Counter(d['hq'] for d in out)
    first = {p: min(d['kaikyoku'] for d in out if p in AREA.get(d['area'], [d['area']])) for p in PREFS}
    fhq = {p: min([d['kaikyoku'] for d in out if d['hq'] == p] or ['']) for p in PREFS}
    white = {p: k for k, v in WHITE.items() for p in v.split()}; assert len(white) == 47
    (HERE / 'out').mkdir(exist_ok=True)
    with open(HERE / 'out/prefs.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['pref', 'taisho', 'honsha', 'hakusho2019', 'first_taisho', 'first_honsha'])
        for p in PREFS: w.writerow([p, tgt[p], hq[p], white[p], first[p], fhq[p]])
    print('白書と違う県', [(p, tgt[p], white[p]) for p in PREFS if tgt[p] != white[p]])
    print('対象の局の数の分布', sorted(Counter(tgt[p] for p in PREFS).items()))
    for k in range(0, 7): print('本社', k, [p for p in PREFS if hq[p] == k])
    print('平成に開いた局 (1989-01-08 以後)', sum(d['kaikyoku'] >= '1989-01-08' for d in out), [d['name'] + d['kaikyoku'] for d in out if d['kaikyoku'] >= '1995'])
    print('本社の局の最初が遅い県', sorted(((v, k) for k, v in fhq.items() if v), reverse=True)[:12])
    print('年末の局数', {y: sum(d['kaikyoku'][:4] <= str(y) for d in out) for y in (1953, 1958, 1959, 1960, 1967, 1969, 1970, 1979, 1985, 1988, 1999)})
    print('年ごと', sorted(Counter(d['kaikyoku'][:4] for d in out).items()))


if __name__ == '__main__':
    main()
