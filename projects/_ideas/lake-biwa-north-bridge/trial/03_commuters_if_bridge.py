"""橋ができたら通勤と通学の人はどれだけ増えそうか、県内のいまの通勤から見当をつける (仮説の計算)。
リポジトリの根から: python3 trial/03_commuters_if_bridge.py <キャッシュのフォルダ> <国勢調査の滋賀県.xlsx>
やり方: 滋賀県の 19 市町のすべての組で「人数 = 住む働き手 × 着く側の働き手 × 時間で減る割合」の式を当てはめ (ポアソン回帰)、
        高島市と対岸の市町の時間だけを橋ありの値に変えて、増える倍率をいまの人数に掛ける。
弱い所: 時間は車だけ。各市町は町の点 1 つ (OSM の place) で表す。人口が動くことや、買い物、観光、貨物は入らない。"""
import sys,re,io,contextlib,runpy,collections
import numpy as np,geopandas as gpd
sys.argv=[sys.argv[0],*sys.argv[1:]]
with contextlib.redirect_stdout(io.StringIO()):G=runpy.run_path(__file__.replace('03_commuters_if_bridge','02_time_and_people'))
P=gpd.read_file(G['C']+'misc.gpkg',layer='points');M=['大津市','彦根市','長浜市','近江八幡市','草津市','守山市','栗東市','甲賀市','野洲市','湖南市','高島市','東近江市','米原市','日野町','竜王町','愛荘町','豊郷町','甲良町','多賀町']
pt={}
for m in M:
    q=P[(P.name==m)&P.place.isin(['city','town'])]
    if len(q):pt[m]=(q.geometry.x.iloc[0],q.geometry.y.iloc[0])
print('点が無い市町',[m for m in M if m not in pt]);M=[m for m in M if m in pt]
tn=G['tn'];TOWN=G['TOWN'];TOWN.clear();tn.clear()
for m in M:TOWN[m]=pt[m];tn[m]=G['near'](*pt[m])
def T(ex=None,vb=80):
    r=G['run'](ex,True,1.0,vb);return np.array([[r[a,b][0] if a!=b else 0 for b in M] for a in M])
od=G['G'];F=np.array([[od[a,b][0] if a!=b else 0 for b in M] for a in M],float)
tot={k.split('_')[1]:v[0] for k,v in G['tot'].items() if isinstance(k,str)}
O=np.array([tot[m] for m in M],float)
# 着く側の大きさは、県内のその市町に来る人と、市町の中で働く人の合計
D=O-F.sum(1)+F.sum(0)
t0=T();i,j=np.where(~np.eye(len(M),dtype=bool))
for form,f in(('exp',lambda t:t),('べき',np.log)):
    X=np.c_[np.ones(len(i)),np.log(O[i]),np.log(D[j]),f(t0[i,j])];y=F[i,j];b=np.linalg.lstsq(X,np.log(y+1),rcond=None)[0]
    for _ in range(60):
        mu=np.exp(X@b);b=b+np.linalg.solve(X.T@(X*mu[:,None]),X.T@(y-mu))
    mu=np.exp(X@b);print(f'\n式 {form} 係数',b.round(3),'相関 (人数の対数)',round(np.corrcoef(np.log(mu+1),np.log(y+1))[0,1],3))
    k=M.index('高島市');E=[M.index(m) for m in['長浜市','彦根市','米原市','近江八幡市','東近江市','愛荘町','豊郷町','甲良町','多賀町'] if m in M]
    now=F[k,E].sum()+F[E,k].sum();fit=np.zeros_like(F);fit[i,j]=mu
    print('いまの実数',now,'式の値',round(fit[k,E].sum()+fit[E,k].sum()))
    for n,ex in G['BR'].items():
        t1=T(ex);r=np.exp(b[3]*(f(np.maximum(t1,1))-f(np.maximum(t0,1))))
        print(' ',n,'実数に倍率を掛けた合計',round((F[k,E]*r[k,E]).sum()+(F[E,k]*r[E,k]).sum()),'式だけの合計',round((fit[k,E]*r[k,E]).sum()+(fit[E,k]*r[E,k]).sum()),'彦根市との倍率',round(r[k,M.index('彦根市')],1))
