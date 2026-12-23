"""全国アーケード商店街一覧・全蓋式編 (2021-04-25 更新、個人サイト) の HTML を zengai.csv にする。引数は、キャッシュのフォルダ (docs/zengai.htm がある所)。灰色の行は撤去済み (removed=1)。一覧そのものはリポジトリに入れない。"""
import os, sys
os.chdir(sys.argv[1])
from lxml import html
import csv,re
t=open('docs/zengai.htm','rb').read().decode('cp932','replace')
d=html.fromstring(t)
rows=[]
for tb in d.iter('table'):
    trs=tb.xpath('./tbody/tr|./tr')
    span={}
    for tr in trs:
        cells=tr.xpath('./td|./th');out=[];c=0;it=iter(cells)
        done=False
        while True:
            if c in span and span[c][1]>0:
                out.append((span[c][0],None));span[c]=(span[c][0],span[c][1]-1);c+=1;continue
            try: x=next(it)
            except StopIteration: break
            v=re.sub(r'\s+',' ',x.text_content()).strip();g='gray' in (x.get('style')or'')
            r=int(x.get('rowspan',1));k=int(x.get('colspan',1))
            for j in range(k):
                out.append((v,g))
                if r>1: span[c]=(v,r-1)
                c+=1
        rows.append(out)
from collections import Counter
print(len(rows),Counter(len(r) for r in rows))
w=csv.writer(open('zengai.csv','w'));w.writerow(['pref','city','name','note','removed'])
P=re.compile('^(北海道|東京都|京都府|大阪府|.{2,3}県)$')
n=Counter();m=Counter();bad=[]
for r in rows:
    if len(r)<4 or not P.match(r[0][0]): bad.append(r);continue
    rem=bool(r[2][1]);w.writerow([r[0][0],r[1][0],r[2][0],r[4][0] if len(r)>4 else '',int(rem)])
    n[r[0][0]]+=1;m[r[0][0]]+=rem
print(sum(n.values()),sum(m.values()));print([(k,n[k],m[k]) for k in n]);print(len(bad),bad[:8])
