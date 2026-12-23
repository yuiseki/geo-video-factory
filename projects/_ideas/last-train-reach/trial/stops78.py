"""1978年10月改正の夜行の停車時刻を、保存した記事から表にする。

再現手順 (リポジトリの根で実行する)
  1. 「時刻表置き場」(tabletrain.blog.fc2.com) の blog-entry-番号.html を、下の番号だけ
     1 本ずつ間を空けて取り、tmp/.cache/last-train-reach/web/tt番号.html に置く。
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 projects/_ideas/last-train-reach/trial/stops78.py
  3. 続けて assign.py、reach.py の順に同じ囲み方で実行する。
出力は tmp/.cache/last-train-reach/stops78_raw.csv (転記元の表なので公開リポジトリには置かない)。
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grid import grids
C = 'tmp/.cache/last-train-reach'
rows=[]
def mins(s):
    m=re.fullmatch(r'(\d{1,2})(\d\d)',s)
    return int(m[1])*60+int(m[2]) if m and int(m[2])<60 else None
for n in '2269 2247 2233 2230 2218 2209 2086 2072 2064 2039 2020 2013 2010 1990 1939 1936 1922 1909 1885'.split():
    G=next(grids(f'{C}/web/tt{n}.html'))
    names=[c[0] for c in G[2]]
    op=next((r for r in G if r[0][0]=='運転日'),None)
    start=next(i for i,r in enumerate(G) if r[0][0] in('上野','東京') and '発' in r[1][0])
    for j in range(2,len(G[0])):
        nm=names[j]
        if not nm: continue
        dep=None;prev=None;day=0;st='';done=False
        for r in G[start:]:
            if r[0][0]: st=r[0][0]
            if '青函' in st or '航路' in st or done: break
            v=mins(r[j][0]) if r[j][1] else None
            if v is None: continue
            if dep is None:
                if st not in('上野','東京'): break
                dep=v
                if v<180: day=1; dep=v+1440
                prev=v; continue
            if v<prev-0: day+=1
            prev=v
            rows.append([n,nm,'季節・臨時' if op and op[j][0] else '定期',dep,st,'着' if '着' in r[1][0] else '発',v+day*1440])
w=csv.writer(open(C+'/stops78_raw.csv','w'),lineterminator='\n');w.writerow('entry train kind dep station ad t'.split());w.writerows(rows)
print(len(rows))
