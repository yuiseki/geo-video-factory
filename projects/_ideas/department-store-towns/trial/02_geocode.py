"""店の住所を、町・丁目の代表点の緯度経度にする。
手順: python3 02_geocode.py ABR 時点...   (ABR はアドレス・ベース・レジストリの mt_town_all.parquet と mt_town_pos_all.parquet がある場所)
昔の一覧の住所は頭の数文字だけのことがある。その文字で始まる町の代表点の中央を使い、町の散らばり (km) を spread に書く。
町が合わない時は how=city とし、市の代表点を使う。出力: out/points.csv"""
import re,sys
from pathlib import Path
import duckdb,pandas as pd,numpy as np
A=sys.argv[1];O=Path(__file__).parent/'out'
NOW={'浦和市':'さいたま市浦和区','大宮市':'さいたま市大宮区','大曲市':'大仙市','徳山市':'周南市','清水市':'静岡市清水区','松坂市':'松阪市','和歌市':'和歌山市'}
T=duckdb.sql(f"""select t.city city,t.ward,t.oaza_cho o,t.chome,avg(rep_lon::double) lon,avg(rep_lat::double) lat from '{A}/mt_town_all.parquet' t
 join '{A}/mt_town_pos_all.parquet' p using(lg_code,machiaza_id) where coalesce(t.ablt_date,'')='' and rep_lon<>'' and t.oaza_cho<>'' group by 1,2,3,4""").df().fillna('')
T['c']=np.where((T.city=='')|T.ward.eq(''),T.city+T.ward,T.city)
N=str.maketrans('0123456789ヶケヵ','０１２３４５６７８９ヶヶヵ')
nz=lambda s:s.translate(N).replace('之','の').replace('ノ','の').replace('が','ヶ')
T['k']=T.o.map(nz);by={}
for r in T.itertuples():
    by.setdefault((r.city or r.ward),[]).append(r)
S=pd.read_csv(O/'stores.csv',dtype=str).fillna('');S=S[S.date.isin(sys.argv[2:])]
rows=[]
for r in S.itertuples():
    a=re.sub(r'^(北海道|東京都|京都府|大阪府|[^市区郡]{2,3}県)','',r.addr);a=re.sub(r'\s','',a)
    for k,v in NOW.items():
        if a.startswith(k): a=a.replace(k,v,1)
    if r.machi=='東京23区':
        w=[k for k in by if k and k.endswith('区') and a.startswith(k[:2])];c=w[0] if w else '';rest=a[len(c):] if c else a
        if c and not a.startswith(c): rest=''
        cand=by.get(c,[])
    else:
        rest=a.replace(r.machi,'',1) if r.machi in a else re.sub(r'^.*?[市郡]','',a);cand=by.get(r.machi,[])
        w=sorted({x.ward for x in cand if x.ward},key=len,reverse=True);h=[x for x in w if rest.startswith(x)]
        if h: rest=rest[len(h[0]):];cand=[x for x in cand if x.ward==h[0]]
        elif w and rest:
            h=[x for x in w if x.startswith(rest[:2])]
            if h: cand=[x for x in cand if x.ward==h[0]];rest=''
    q=nz(rest);how='town';hit=[]
    for n in range(min(8,len(q)),0,-1):
        hit=[x for x in cand if x.k.startswith(q[:n]) or (len(x.k)<=n and q.startswith(x.k))] if n>1 or len(q)<=2 else []
        if hit: break
    if hit:
        L=max((len(x.k) for x in hit if q.startswith(x.k)),default=0)
        if L: hit=[x for x in hit if len(x.k)==L and q.startswith(x.k)]
        z=[x for x in hit if x.chome and q[L:].startswith(x.chome[:1])] if L else []
        hit=z or hit
    else: hit=cand;how='city'
    if not hit: print('市が無い',r);rows.append((*r[1:],np.nan,np.nan,'none',np.nan));continue
    lo=np.median([x.lon for x in hit]);la=np.median([x.lat for x in hit])
    sp=max(np.hypot((x.lon-lo)*91,(x.lat-la)*111) for x in hit)
    rows.append((*r[1:],round(lo,5),round(la,5),how,round(sp,2)))
P=pd.DataFrame(rows,columns=[*S.columns,'lon','lat','how','spread']);P.to_csv(O/'points.csv',index=False)
print(P.groupby(['date','how']).spread.describe()[['count','50%','75%','max']]);print(P[(P.how!='town')|(P.spread>1.5)][['date','store','machi','addr','how','spread']].to_string())
