"""全国の順位、都道府県ごとのいちばん高い道、山との差、気圧と気温を出す (手順は 01_scan.py の冒頭)。

区分:
- car: 自家用車が入れて、舗装と書かれているか、舗装が当たり前の道 (主要な道)
- car?: 自家用車が入れるが、舗装かどうかが OpenStreetMap に書かれていない小さな道
- rough: 自家用車が入れるが、未舗装か、林道や農道 (track) で舗装が書かれていない道
- bus: 自家用車は入れず、バスやタクシーは通れる道
- closed: 工事、山小屋、研究所などの車だけの道、または通行止めと書かれた道
OpenStreetMap の書き込みと公的な資料が合わない道は、FIXES に理由つきで書いて区分を直す。
"""
import csv
import math
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[3] / 'tmp/.cache/highest-drivable-road'
RES = HERE.parent / 'research'

# 国土地理院「都道府県の最高地点」(令和 7 年 4 月 1 日)
PEAK = dict(zip('北海道 青森県 岩手県 宮城県 秋田県 山形県 福島県 茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県 新潟県 富山県 石川県 福井県 山梨県 '
                '長野県 岐阜県 静岡県 愛知県 三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県 鳥取県 島根県 岡山県 広島県 山口県 徳島県 香川県 '
                '愛媛県 高知県 福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split(),
                [2291, 1624, 2038, 1825, 1757, 2236, 2356, 1022, 2578, 2578, 2483, 408, 2017, 1673, 2766, 3015, 2702, 2095, 3776,
                 3190, 3190, 3776, 1416, 1695, 1377, 971, 1056, 1510, 1915, 1382, 1729, 1346, 1344, 1346, 1337, 1955, 1060,
                 1982, 1894, 1229, 1076, 1483, 1739, 1791, 1756, 1936, 526]))
CHUBU = {'新潟県', '富山県', '石川県', '福井県', '山梨県', '長野県', '岐阜県', '静岡県', '愛知県'}
# (道の名前か way の番号, 県 (None は全部), 直した区分, 理由)
FIXES = [
    ('富士スバルライン', None, 'car', '山梨県道路公社の有料道路。夏の規制の期間のほかは自家用車が入れる'),
    ('林道川上牧丘線', '山梨県', 'car', '山梨県の林道の案内で全線舗装'),
    ('林道川上牧丘線', '長野県', 'rough', '長野県側は未舗装。県境の点だけが長野県に入る'),
    ('町道瓶ヶ森線', None, 'car', 'いの町の町道 (UFO ライン)。舗装'),
    (107402600, None, 'bus', '尾瀬の御池から沼山峠の間は、シャトルバスだけ'),
]


def kind(r):
    for key, pref, k, _ in FIXES:
        if key in (r['name'], r['osm_id']) and pref in (None, r['pref']):
            return k
    return {'car_paved': 'car', 'car_unknown': 'car?', 'car_rough': 'rough', 'bus': 'bus'}.get(r['grp'], 'closed')


def load():
    con = duckdb.connect()
    cur = con.execute(f"select * from '{OUT}/refined.parquet' where bridge is null or bridge='no' order by h desc")
    cols = [d[0] for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    for r in rows:
        r['kind'] = kind(r)
    return rows


def groups(rows, dist=3000):
    """近い所 (3 km 以内) の道は 1 つの場所にまとめ、いちばん高い 1 本で代表させる。"""
    out = []
    for r in rows:
        for g in out:
            dx = (g['lon'] - r['lon']) * 111320 * math.cos(math.radians(r['lat']))
            if math.hypot(dx, (g['lat'] - r['lat']) * 110950) < dist:
                break
        else:
            out.append(r)
    return out


def line(i, r):
    return (f"{i:3d} {r['h']:7.1f} {r['kind']:6s} {r['pref']} {r['highway']:12s} {r['surface'] or '-':9s} {r['name'] or '-'} "
            f"ref={r['ref'] or '-'} way={r['osm_id']} {r['lat']:.5f},{r['lon']:.5f} len={r['len_m']:.0f} raw={r['h_raw']:.0f} "
            f"5m={r['dem5a']:.2f} acc={r['access']} {r['tags'][:110] if r['tags'] else ''}")


def main():
    rows = load()
    for title, ks, n in (('全部の車道 (まとめ)', None, 25), ('自家用車、舗装', ('car',), 45), ('自家用車、舗装か不明', ('car?',), 12),
                         ('自家用車、未舗装や林道', ('rough',), 15), ('バスだけ', ('bus',), 8), ('そのほか', ('closed',), 15)):
        print('\n##', title)
        for i, r in enumerate(groups([r for r in rows if ks is None or r['kind'] in ks])[:n], 1):
            print(line(i, r))
    print('\n## 都道府県ごと')
    table = []
    for p, pk in PEAK.items():
        best = {k: next((r for r in rows if r['pref'] == p and r['kind'] == k), None) for k in ('car', 'car?', 'rough', 'bus', 'closed')}
        c = best['car']
        table.append((p, pk, c, best))
    table.sort(key=lambda t: -t[2]['h'])
    for i, (p, pk, c, b) in enumerate(table, 1):
        print(f"{i:2d} {p} 山{pk} 道{c['h']:.0f} 差{pk - c['h']:.0f} 比{c['h'] / pk:.2f} {c['name'] or '-'} ref={c['ref'] or '-'} {c['highway']} "
              f"way={c['osm_id']} {c['lat']:.5f},{c['lon']:.5f} | " + ' '.join(
                  f"{k}:{v['h']:.0f}({v['name'] or v['highway']},{v['osm_id']})" for k, v in b.items() if v and k != 'car' and v['h'] > c['h']))
    with open(RES / 'prefectures.csv', 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['順位', '都道府県', '山の高さ_m', '自家用車が入れる舗装の道の高さ_m', '差_m', '道の名前', '路線番号', '緯度', '経度', 'OSM_way'])
        for i, (p, pk, c, b) in enumerate(table, 1):
            w.writerow([i, p, pk, round(c['h']), round(pk - c['h']), c['name'] or '', c['ref'] or '', f"{c['lat']:.5f}", f"{c['lon']:.5f}", c['osm_id']])
    top = groups([r for r in rows if r['kind'] == 'car'])
    for n in (10, 20, 30):
        print(f'\n自家用車、舗装の上位 {n} か所のうち中部 9 県:', sum(r['pref'] in CHUBU for r in top[:n]))
    print('1,500 m を超える道がある県:', [t[0] for t in table if t[2]['h'] > 1500])
    print('舗装が不明の道 (service は除く) も入れたときの差の大きい順:')
    alt = []
    for p, pk in PEAK.items():
        r = next(r for r in rows if r['pref'] == p and r['kind'] in ('car', 'car?') and (r['kind'] == 'car' or r['highway'] != 'service'))
        alt.append((pk - r['h'], p, r['h']))
    print(' '.join(f'{p}{d:.0f}({h:.0f})' for d, p, h in sorted(alt, reverse=True)))
    print('差の大きい順:', ' '.join(f"{p}{pk - c['h']:.0f}" for p, pk, c, b in sorted(table, key=lambda t: t[2]['h'] - t[1])))
    print('\n## 気圧と気温 (標準大気、海面 1013.25 hPa、気温は 100 m で 0.65 度下がる)')
    for n, h in (('海面', 0), ('松本市', 592), ('高山市', 560), ('富士宮市', 120), ('渋峠', 2172), ('大弛峠', 2360), ('富士宮口五合目', 2380), ('畳平', 2702), ('富士山頂', 3776)):
        print(f"{n} {h} m: {1013.25 * (1 - 0.0065 * h / 288.15) ** 5.2559:.0f} hPa、海面の {(1 - 0.0065 * h / 288.15) ** 5.2559 * 100:.0f} %、気温差 -{h * 0.0065:.1f} 度")


if __name__ == '__main__':
    main()
