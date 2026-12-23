"""由比のいちばん狭い所で、1961〜1969 年の海岸線から山の裾までの幅を出す。名寄 (丸い街) の指標も出す。
使い方 (05 のあと、01 と同じ囲みと HF_DATA で): python3 10_old_width.py"""
import importlib.util, math, pickle, sys
from pathlib import Path
import numpy as np, shapely
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); C = H.parents[3]/'tmp/.cache/narrowest-towns'
from gsitiles import px
src = (H/'07_reclaim.py').read_text(); ns = {'__file__': str(H/'07_reclaim.py')}; exec(src[:src.index('out = {}')], ns)
bb, _, ln, _ = ns['OLD']['由比']; x0, y0 = px(bb[0], bb[3], 16); mp = 156543.03*math.cos(math.radians(35.09))/2**16
old = shapely.LineString(ln)
for q in pickle.load(open(C/'sections.pkl', 'rb'))['由比']['spots']:
    if q['zone'] != '人が住む範囲': continue
    a, b = [np.array(px(*q[k], 16))-[x0, y0] for k in ('shore', 'foot')]
    if not (0 <= a[1] <= 1366 and 0 <= a[0] <= 1024): continue
    u = (b-a)/np.hypot(*(b-a)); i = shapely.LineString([b-u*300, b+u*60]).intersection(old)
    if i.is_empty: print('交わらない', q['shore']); continue
    p = np.array(shapely.get_coordinates(i)[0]); print('いま %.0f m、1961〜69 年 %.0f m (読みの誤差 約 10 m)' % (q['w'], float((b-p)@u)*mp), q['shore'])
src = (H/'06_compare.py').read_text(); n6 = {'__file__': str(H/'06_compare.py')}; exec(src[:src.index('rows = []')], n6)
for la, lo in ((44.353, 142.458), (43.824, 144.109)): print(n6['stats'](min(n6['D'][1000], key=lambda t: (t['lat']-la)**2+(t['lon']-lo)**2)))
