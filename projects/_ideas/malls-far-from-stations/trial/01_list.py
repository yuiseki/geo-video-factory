"""大店立地法の届出の一覧 (経済産業省) から、店舗面積の大きい店の表を作る。

再現の手順 (C = tmp/.cache/malls-far-from-stations):
1. 経済産業省「大規模小売店舗立地法の届出状況について」の Excel を、C/meti/ に置く。いまは同省の
   サイトから消えているので、Internet Archive の保存版から 1 件ずつ間を空けて取った。
   ritti_todogai_5_<年度>fy.xlsx (第5条第1項、新設)、ritti_todogai_suppl5_<年度>fy.xlsx (附則第5条、前からある店)
2. python3 -I 01_list.py C   (メモリと CPU に上限を掛けて流す)
出力: out/list.csv (2 万 m2 以上の店)、out/counts.csv (年度ごとの新設の届出の数)
"""
import glob,re,sys,unicodedata
from pathlib import Path
import pandas as pd
C=Path(sys.argv[1]);O=Path(__file__).resolve().parent/'out'
def nz(s): return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',str(s))).strip() if s is not None and s==s else ''
def fy(f):
    m=re.search(r'_(R?)(\d+)fy',f);return int(m[2])+(2018 if m[1] else 1988)
def n(x):
    if isinstance(x,(int,float)): return float(x) if x==x else None
    t=re.sub(r'[,㎡ ]|m2','',nz(x))
    try: return float(t)
    except ValueError:
        if re.search(r'\d',t): BAD.append(t)
        return None
rows=[];BAD=[]
for f in sorted(glob.glob(str(C/'meti/*.xlsx'))):
    if open(f,'rb').read(2)!=b'PK': print('Excel でない',f); continue
    kind='K' if 'suppl5' in f else 'N'
    d=pd.read_excel(f,header=None,dtype=object)
    for r in d.itertuples(index=False):
        r=list(r)+[None]*3
        a=n(r[11]); b=n(r[12]) if kind=='K' else None
        if not nz(r[3]) or a is None: continue
        w=nz(r[12] if kind=='N' else r[13])
        rows.append((kind,fy(f),nz(r[1]),nz(r[2]),nz(r[3]),nz(r[4]),nz(r[6]),nz(r[7]),pd.to_datetime(r[9],errors='coerce'),pd.to_datetime(r[10],errors='coerce'),max(a,b or 0) if kind=='K' and b else a,w))
D=pd.DataFrame(rows,columns='kind fy gov name addr owner core1 core2 filed opens area withdrawn'.split())
D['withdrawn']=D.withdrawn.str.contains('[×xX✕]')
print(D.groupby(['kind','fy']).agg(n=('area','size'),w=('withdrawn','sum'),b1=('area',lambda x:(x>10000).sum()),b3=('area',lambda x:(x>=30000).sum())).to_string())
N=D[(D.kind=='N')&~D.withdrawn]
N.groupby('fy').agg(all=('area','size'),over10k=('area',lambda x:(x>10000).sum()),over20k=('area',lambda x:(x>=20000).sum()),over30k=('area',lambda x:(x>=30000).sum()),median=('area','median')).to_csv(O/'counts.csv')
B=D[(D.area>=20000)&~D.withdrawn].copy()
B.to_csv(O/'list_raw.csv',index=False)
print('面積を読めない行',len(BAD),BAD[:30]);print(len(B),B.area.describe())
