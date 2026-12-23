"""1920 年の人口を半島ごとに足し、2020 年と比べる。
使い方: python3 03b_1920_rank.py CACHE N03_1920.parquet   (01_shapes.py と 03_1920_list.py のあと)
人口は research/pop1920.txt (第 33 表を目で読んだ物)。半島に丸ごと入る村は全部、線で割れる村は面積の割合で足す。
島だけの村は入れない。郡のほとんどが入る所は、郡の合計から外の村を引く。
"""
import sys,re
from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import spearmanr
C,N=sys.argv[1:];H=Path(__file__).resolve().parent
T={};V={}
for l in open(H.parent/'research/pop1920.txt'):
    if l[0]=='#':continue
    a,b=l.split('|');p,g,t=re.match(r'(\S+) (\S+) = (\S+)',a).groups();T[p,g]=None if t=='?' else int(t)
    for w in b.split():
        n,x=w.split('=')
        if x!='?':V[p,g,n]=int(x)
m=pd.read_csv(Path(C)/'muni1920.csv');n=pd.read_parquet(N,columns=['code','pref','name']);G=lambda s:s.str.extract(r'^(.+?郡)')[0].fillna(s)
n['g']=G(n.name);m['g']=G(m.名);R=[];miss=set()
for p,x in m[~m.半島.isin(['渡島','志摩'])].groupby('半島',sort=False):
    s=unc=0
    for (pr,g),y in x.groupby(['県','g']):
        y=y[y.本土割合>=.08]
        if not len(y):continue
        sh={a.replace(g,''):(1. if b>=.92 else b) for a,b in zip(y.名,y.本土割合)}
        al={a.replace(g,'') for a in n[(n.pref==pr)&(n.g==g)].name if '所属未定' not in a};sh={a:b for a,b in sh.items() if '所属未定' not in a}
        if not sh:continue
        if (pr,g) in T and T[pr,g] is not None and len([1 for a in sh if sh[a]==1])>=len(al-set(sh)) and all((pr,g,a) in V or a in('根来村','') for a in al if sh.get(a,0)<1):   # 引き算
            s+=T[pr,g]
            for a in al:
                b=sh.get(a,0)
                if b<1:
                    if (pr,g,a) in V:s-=V[pr,g,a]*(1-b);unc+=V[pr,g,a]*min(b,1-b)
                    elif a:miss.add((p,g,a))
                    else:s-=T[pr,g]*(1-b);unc+=T[pr,g]*min(b,1-b)
        else:
            for a,b in sh.items():
                if (pr,g,a) in V:s+=V[pr,g,a]*b;unc+=V[pr,g,a]*min(b,1-b)
                else:miss.add((p,g,a))
    if p=='高縄':s+=T['愛媛県','今治市']   # 1920 年に市になった。N03 では別の行
    R.append((p,round(s),round(unc)))
r=pd.DataFrame(R,columns=['name','pop1920','unc']).set_index('name');d=pd.read_csv(H/'out/peninsulas.csv').set_index('name')
r=r.join(d[['area','pop','dens']]);r['dens1920']=r.pop1920/r.area;r['x']=r['pop']/r.pop1920
for a,b in(('r_pop1920','pop1920'),('r_pop','pop'),('r_dens1920','dens1920'),('r_dens','dens')):r[a]=r[b].rank().astype(int)
print('読めていない村',miss);print(r.sort_values('x').round(2).to_string())
print('人口の順位の相関',spearmanr(r.pop1920,r['pop']).statistic,'混み具合',spearmanr(r.dens1920,r.dens).statistic,'減った数',(r.x<1).sum(),'合計',r.pop1920.sum(),r['pop'].sum(),r['pop'].sum()/r.pop1920.sum(),'全国',126146099/55963053)
r.round(3).to_csv(H/'out/rank1920.csv')
