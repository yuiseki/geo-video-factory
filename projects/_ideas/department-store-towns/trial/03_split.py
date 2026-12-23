"""1999年11月 (残っている一覧の中で街がいちばん多い時点) に協会の会員の店があった街が、2026年9月にも残っているかを、6つの仮説で分けて見る。
手順: python3 03_split.py C MUNI S12 NET  (C=キャッシュ、MUNI=muni.parquet、S12=駅別乗降客数の parquet、NET=道の網 net.pkl)
道の時間は、道の種類ごとの仮の速さ (高速80、trunk 45、primary 40、secondary 35、tertiary 30 km/h) による目安。
出力: out/towns.csv と標準出力の検定"""
import sys,re,pickle,subprocess
from pathlib import Path
import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,geopandas as gpd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
from scipy.spatial import cKDTree
from scipy.stats import mannwhitneyu,fisher_exact
C=Path(sys.argv[1]);O=Path(__file__).parent/'out';OLD,NEW='1999-11-09','2026-09-01'
M=pd.read_parquet(sys.argv[2],columns=['pref','city','name','population'])
M['machi']=np.where((M.pref=='東京都')&M.name.str.endswith('区'),'東京23区',M.city)
pop=M.groupby(['pref','machi']).population.sum();pop[('静岡県','浜松市')]=790718   # 2024年の区の再編で表に値が無い。2020年国勢調査の市の値
S=pd.read_csv(O/'points.csv');a=S[S.date==OLD];b=S[S.date==NEW]
P=pd.concat([b.assign(o=0),a.assign(o=1)]);good=P[(P.how=='town')&(P.spread<=1)]
T=pd.concat([a,b]).groupby('machi').agg(pref=('pref','first')).reset_index()
T['old']=T.machi.map(a.machi.value_counts()).fillna(0).astype(int);T['new']=T.machi.map(b.machi.value_counts()).fillna(0).astype(int)
T['pop']=[pop[(p,m)] for p,m in zip(T.pref,T.machi)]
z=P.sort_values(['how','spread'],ascending=[False,True]).groupby('machi')[['lon','lat']].median();T=T.join(z,on='machi')
CAP=dict(zip(M.pref.unique(),['札幌市','青森市','盛岡市','仙台市','秋田市','山形市','福島市','水戸市','宇都宮市','前橋市','さいたま市','千葉市','東京23区','横浜市','新潟市','富山市','金沢市','福井市','甲府市','長野市','岐阜市','静岡市','名古屋市','津市','大津市','京都市','大阪市','神戸市','奈良市','和歌山市','鳥取市','松江市','岡山市','広島市','山口市','徳島市','高松市','松山市','高知市','福岡市','佐賀市','長崎市','熊本市','大分市','宮崎市','鹿児島市','那覇市']))
T['capital']=[CAP[p]==m for p,m in zip(T.pref,T.machi)]
s=gpd.read_parquet(sys.argv[3]);c=s.geometry.centroid;K=lambda lo,la:np.c_[np.asarray(lo)*np.cos(np.radians(36))*111.32,np.asarray(la)*111.0]
def dst(lo,la,cx,cy):
    lo,la=np.asarray(lo),np.asarray(la);r=np.empty(len(lo))
    for i,(x,y) in enumerate(zip(lo,la)): r[i]=np.min(np.hypot((cx-x)*np.cos(np.radians(y))*111.32,(cy-y)*111.0))
    return r
P['st']=dst(P.lon,P.lat,c.x.values,c.y.values);ok=P[(P.how=='town')&(P.spread<=1)]
T['st_old']=T.machi.map(ok[ok.date==OLD].groupby('machi').st.min());T['st_new']=T.machi.map(ok[ok.date==NEW].groupby('machi').st.min())
d=pickle.load(open(sys.argv[4],'rb'));pos=np.asarray(d['pos']);E=np.asarray(d['E']);n=len(pos)
G=coo_matrix((E[:,3],(E[:,0].astype(int),E[:,1].astype(int))),shape=(n,n)).tocsr()
_,lab=connected_components(G,directed=False);cnt=np.bincount(lab);big=np.flatnonzero(cnt[lab]>5000);kt=cKDTree(K(pos[big,0],pos[big,1]))   # 小さな切れはしの交点を除く (本州・九州・四国、北海道、沖縄本島が残る)
BIG={'札幌市':(141.351,43.068),'仙台市':(140.882,38.260),'さいたま市':(139.624,35.906),'東京23区':(139.767,35.681),'川崎市':(139.697,35.531),'横浜市':(139.622,35.466),'名古屋市':(136.882,35.171),'京都市':(135.759,34.985),'大阪市':(135.496,34.702),'神戸市':(135.178,34.679),'広島市':(132.475,34.398),'福岡市':(130.421,33.590)}
src=kt.query(K([v[0] for v in BIG.values()],[v[1] for v in BIG.values()]))[1];src=big[src]
D=dijkstra(G,directed=False,indices=src,min_only=True);dd,ii=kt.query(K(T.lon,T.lat));T['hour']=np.where(T.machi.isin(BIG),0,D[big[ii]]);z=(dd>10)|np.isinf(T.hour);print('道がつながらない街 (計算から外す)',list(T.machi[z]));T.loc[z,'hour']=np.nan;print('網までの距離 最大',dd.max().round(2),'km')
t=subprocess.run(['pdftotext','-layout',str(C/'web/kenbetsu_2026.pdf'),'-'],capture_output=True,text=True).stdout
car={}
for p in M.pref.unique():
    k=p[:-1] if p!='北海道' else p
    m=re.search('[ 　]*'.join(k)+r'\s+([01]\.\d{3})',t)
    if m: car[p]=float(m[1])
print('車の値がある県',len(car));T['car']=T.pref.map(car)
T.to_csv(O/'towns.csv',index=False)
X=T[T.old>0].copy();X['kept']=X.new>0;print('昔',len(X),'残',X.kept.sum(),'無',(~X.kept).sum(),'新',(T.old==0).sum())
def show(X,l):
    print('\n==',l,len(X))
    for v in ['pop','hour','st_old','car','old']:
        u,w=X[X.kept][v].dropna(),X[~X.kept][v].dropna();r=mannwhitneyu(u,w);print(v,'中央値 残',round(u.median(),3),'無',round(w.median(),3),'n',len(u),len(w),'AUC',round(r.statistic/len(u)/len(w),2),'p',f'{r.pvalue:.2g}')
    for l,q in [('県庁',X.capital),('昔2店以上',X.old>=2)]: print(l,f'{X[q].kept.sum()}/{q.sum()}',f'それ以外 {X[~q].kept.sum()}/{(~q).sum()}','p',f'{fisher_exact(pd.crosstab(q,X.kept))[1]:.2g}' if q.any() and (~q).any() else '')
show(X,'全部')
for q,l in [(X['pop']<1e5,'10万未満'),(X['pop'].between(1e5,2e5),'10〜20万'),(X['pop'].between(2e5,3e5),'20〜30万'),(X['pop'].between(3e5,5e5),'30〜50万'),(X['pop']>=5e5,'50万以上')]: print(l,X[q].kept.sum(),'/',q.sum())
show(X[X['pop'].between(1e5,3e5)],'10〜30万だけ')
for e in [(0,.5),(.5,1),(1,2),(2,3),(3,99)]:
    q=X.hour.between(*e,inclusive='left')&(X.hour>0);print('百万都市まで',e,'時間',X[q].kept.sum(),'/',q.sum())
import statsmodels.api as sm
Z=X[X['pop']<1e6].assign(lp=lambda x:np.log10(x['pop']),two=lambda x:(x.old>=2)*1.,cap=lambda x:x.capital*1.)
for cols in (['lp'],['lp','hour','cap','two','car'],['lp','hour','st_old','cap','two']):
    z=Z.dropna(subset=cols);A=z[cols];A=(A-A.mean())/A.std();r=sm.Logit(z.kept*1.,sm.add_constant(A)).fit(disp=0);print('\n式',cols,'n',len(z),'擬似R2',round(r.prsquared,3));print(pd.DataFrame({'係数':r.params.round(2),'p':r.pvalues.round(3)}).T.to_string())
print('\n小さいのに残る',X[X.kept].nsmallest(12,'pop')[['machi','pref','pop','hour','old','new']].to_string(index=False))
print('\n大きいのに無くなった',X[~X.kept].nlargest(20,'pop')[['machi','pref','pop','hour','old']].to_string(index=False))
have=set(b.machi);q=pop.reset_index();q=q[~q.machi.isin(have)].nlargest(30,'population');q['1999にあった']=q.machi.isin(set(a.machi));print('\n2026年に会員の店が無い大きな市',q.to_string(index=False))
