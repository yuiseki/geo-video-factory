"""Air temperature at Odawara (14 m) and Hakone (855 m) AMeDAS on race days (Jan 2 and Jan 3), 2011-2026.

データ: 気象庁 過去の気象データ検索 1 時間ごとの値 (アメダス) hourly_a1.php
        小田原 block_no=1008 (標高 14 m)、箱根 block_no=0390 (標高 855 m、北緯 35°13.3' 東経 139°02.5'、5 区の最高地点の近く)
注意: 箱根 (0390) は雨量だけの地点で、気温は取れない (2026-12-15 に確かめた)。気温は小田原だけ使い、山の上は気温減率で見積もる。
方法: 1 月 2 日 (往路、5 区はおよそ 11〜14 時) と 1 月 3 日 (復路、6 区は 8 時発) の毎時の気温を取り、
      1/2 は 12 時、1/3 は 8 時の気温と、2 地点の差 (箱根 - 小田原) を年ごとに出す。取得は 1 回ずつ 2 秒空ける。
      HTML は REPO/tmp/.cache/hakone-ekiden-terrain/jma/ に置く。
使い方: systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 -p CPUQuota=100% -- python3 -I jma_temps.py
"""
import re, time, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = next(p for p in HERE.parents if (p / 'AGENTS.md').exists()) / 'tmp/.cache/hakone-ekiden-terrain/jma'
URL = 'https://www.data.jma.go.jp/stats/etrn/view/hourly_a1.php?prec_no=46&block_no={b}&year={y}&month=1&day={d}&view='
ST = {'odawara': '1008', 'hakone': '0390'}


def get(b, y, d):
    p = OUT / f'{b}_{y}_01_{d:02d}.html'
    if not p.exists():
        req = urllib.request.Request(URL.format(b=b, y=y, d=d), headers={'User-Agent': 'Mozilla/5.0 (research script)'})
        p.write_bytes(urllib.request.urlopen(req, timeout=60).read()); time.sleep(2)
    return p.read_text('utf-8', 'replace')


def temps(html):
    out = {}
    for row in re.findall(r'<tr class="mtx"[^>]*>(.*?)</tr>', html, re.S):
        cells = [re.sub(r'<[^>]+>', '', c).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>', row, re.S)]
        if cells and cells[0].isdigit():
            try:
                out[int(cells[0])] = float(cells[2].rstrip(')] '))
            except (ValueError, IndexError):
                pass
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    d2 = []; d3 = []
    for y in range(2011, 2027):
        a2, h2 = temps(get(ST['odawara'], y, 2)), temps(get(ST['hakone'], y, 2))
        a3, h3 = temps(get(ST['odawara'], y, 3)), temps(get(ST['hakone'], y, 3))
        r = [y, a2.get(12), h2.get(12), a3.get(8), h3.get(8)]
        if None not in r[1:3]:
            d2.append(r[2] - r[1])
        if None not in r[3:5]:
            d3.append(r[4] - r[3])
        print(f'{y}: 1/2 12時 小田原 {r[1]} 箱根 {r[2]}  |  1/3 8時 小田原 {r[3]} 箱根 {r[4]}')
    a = [r for r in d2]; 
    if not d2:
        print('箱根の気温は無い (雨量だけの地点)')
    else:
      print(f'1/2 12時の差 (箱根-小田原) 平均 {sum(d2)/len(d2):+.1f} ℃ (n={len(d2)}, 範囲 {min(d2):+.1f}〜{max(d2):+.1f})')
    if d3:
      print(f'1/3 8時の差 (箱根-小田原) 平均 {sum(d3)/len(d3):+.1f} ℃ (n={len(d3)}, 範囲 {min(d3):+.1f}〜{max(d3):+.1f})')
    print(f'気温減率 0.65 ℃/100 m なら 841 m で {0.65*8.41:.1f} ℃ 下がる計算')


if __name__ == '__main__':
    main()
