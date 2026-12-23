"""牡鹿と知床の 2010 年の人口を、2010 年国勢調査の 500 m メッシュ (e-Stat 統計地理情報 T000609) で数え、2020 年と比べる。
使い方: python3 05_check2010.py CACHE   (CACHE/m2010/5741.zip などを置いておく)
500 m マスの中心が半島の中 (岸から 150 m まで) に入る物を数えるので、250 m の計算より粗い。
"""
import sys,pickle,zipfile,io
import numpy as np,pandas as pd,shapely
C=sys.argv[1];K=pickle.load(open(C+'/keep.pkl','rb'));T=[]
for c in(5741,6544,6545,6644,6645):
    z=zipfile.ZipFile(f'{C}/m2010/{c}.zip');T.append(pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),encoding='cp932',skiprows=[1],dtype=str,usecols=[0,1]))
t=pd.concat(T);t.columns=['k','p'];t.p=pd.to_numeric(t.p,errors='coerce').fillna(0);i=lambda a,b:t.k.str[a:b].astype(int);q=i(8,9)-1
t['lat']=(i(0,2)+i(4,5)/8+i(6,7)/80+(q//2)/160+1/320)/1.5;t['lon']=i(2,4)+100+i(5,6)/8+i(7,8)/80+(q%2)/160+1/320
R=6371.0088
for n in('牡鹿','知床'):
    k=K[n];lo,la=k['tip'];c=np.cos(np.radians(la));pr=lambda x,y:shapely.points((np.asarray(x)-lo)*np.pi/180*R*c,(np.asarray(y)-la)*np.pi/180*R)
    P=k['P'];a=t.p[shapely.dwithin(P,pr(t.lon,t.lat),.15)].sum()
    print(n,'2010 年 (500 m)',a,'2020 年 (250 m)',k['M']['pop'].sum())
