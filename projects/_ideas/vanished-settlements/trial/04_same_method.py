"""2005 年と 2020 年の 1 km マスを、1995 年の人数で絞らずに比べる。結果を見たあとに足した確かめ (1995 年と 2005 年の間で、人を置く点の決め方が変わっていたため)。
使い方: systemd-run ... python3 04_same_method.py PAST P2020.parquet OUT  (01 と同じ物)"""
import sys,glob,zipfile,io,csv,re,numpy as np,pandas as pd
from scipy import ndimage
PAST,P20,OUT=sys.argv[1:4];H,W=3200,2600
def rc(k):k=np.asarray(k).astype(np.int64);a=k//10**4;b=k//100%100;c=k%100;return (a//100)*80+(b//10)*10+c//10-2400,(a%100)*80+(b%10)*10+c%10-1760
def read(y):
    L=[]
    for f in glob.glob(f'{PAST}/{y}/*.zip'):
        z=zipfile.ZipFile(f);rows=csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]),encoding='cp932'));h=next(rows);v=next(i for i,c in enumerate(h) if re.fullmatch(r'T\d+001',c));q=[(int(r[0]),int(r[v])) for r in rows if r[0].isdigit() and r[v].strip().isdigit()]
        L+=q if y=='2015' else list(dict(q).items())
    d=pd.DataFrame(L,columns=['k','p'])
    s=d.groupby('k').p.sum() if y=='2015' else d.drop_duplicates('k').set_index('k').p
    g=np.zeros((H,W),np.int32);r,c=rc(s.index.values);g[r,c]=s.values;return g
G={y:read(y) for y in('2000','2005','2010','2015')};d=pd.read_parquet(P20);kc=[c for c in d.columns if 'KEY' in c.upper()][0];pc=[c for c in d.columns if re.fullmatch(r'T\d+001',c)][0]
k=d[kc].astype(str);m=k.str.fullmatch(r'\d{10}');r,c=rc(k[m].str[:8].astype(int));g=np.zeros((H,W),np.int32);np.add.at(g,(r,c),pd.to_numeric(d[pc][m],errors='coerce').fillna(0).astype(int).values);G['2020']=g
mx=lambda x:ndimage.maximum_filter(x,3)
for a,b in(('2005','2010'),('2010','2015'),('2015','2020'),('2005','2020')):
    A,B=G[a],G[b];print(a,'→',b,'人のいるマス',(A>0).sum(),'→',(B>0).sum(),'| 1 人以上から 0 人',((A>0)&(B==0)).sum(),' 0 人から 1 人以上',((A==0)&(B>0)).sum(),'| 10 人以上で周りまで 0 人',((A>=10)&(mx(B)==0)).sum(),A[(A>=10)&(mx(B)==0)].sum(),'人 逆向き',((B>=10)&(mx(A)==0)).sum(),'| 10 人以上でそのマスだけ 0',((A>=10)&(B==0)).sum())
A,B=G['2005'],G['2020'];r,c=np.nonzero((A>=10)&(mx(B)==0));pd.DataFrame({'lat':(r+2400.5)/120,'lon':122+(c+.5)/80,'p2005':A[r,c],'p2010':G['2010'][r,c],'p2015':G['2015'][r,c]}).to_csv(OUT+'/gone0520.csv',index=False)
r,c=np.nonzero((A>0)&(B==0)&(G['2015']==0));pd.DataFrame({'lat':(r+2400.5)/120,'lon':122+(c+.5)/80,'p2005':A[r,c]}).to_csv(OUT+'/gone0520_any.csv',index=False);print('2005 年に 1 人以上、2015 年と 2020 年は 0 人',len(r),A[r,c].sum(),'人')
r,c=np.nonzero((A==0)&(G['2010']==0)&(G['2015']>0)&(B>0));print('逆に 2005、2010 年が 0 人、2015、2020 年は 1 人以上',len(r))
