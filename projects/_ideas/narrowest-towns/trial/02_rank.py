"""01 の結果から、人口の段階と種類ごとの順位を出す。使い方は 01 と同じ囲みで python3 02_rank.py"""
import pickle, sys
from pathlib import Path
C = Path(__file__).resolve().parents[4]/'tmp/.cache/narrowest-towns'
B = [('1千〜1万', 1e3, 1e4), ('1万〜10万', 1e4, 1e5), ('10万〜', 1e5, 1e9)]
def show(ts, n=10, kinds=('海ぞい', '全体'), key='ratio'):
    for b, lo, hi in B:
        for k in kinds:
            s = sorted((t for t in ts if lo <= t['pop'] < hi and t['L'] >= 2 and (k == '全体' or t.get('kind') == k)), key=lambda t: -t[key])
            print(f'-- {b} {k} ({len(s)})')
            for t in s[:n]:
                print(f"{t['ratio']:6.1f} pop{t['pop']:>8} L{t['L']:6.1f} W{t['W']:5.0f} W4 {t['W4']:5.0f} {t.get('kind','')} sea{t.get('f_sea',0):.2f} val{t.get('f_val',0):.2f} {t['lat']:.3f},{t['lon']:.3f} "+'、'.join(a for a, _ in t['muni'][:4]))
if __name__ == '__main__':
    for f in sys.argv[1:] or ['towns_d1000', 'cities']:
        print('=====', f); show(pickle.load(open(C/f'{f}.pkl', 'rb')))
