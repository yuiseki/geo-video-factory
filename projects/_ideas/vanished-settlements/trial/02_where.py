"""01 の結果 (mesh1km.parquet) から、0 人になったマスがどこに多いかを見る。仮説は 00_rules.md。
使い方: systemd-run ... python3 02_where.py tmp/.cache/vanished-settlements/mesh"""
import sys,numpy as np,pandas as pd
D=sys.argv[1];X=pd.read_parquet(D+'/mesh1km.parquet')
F='田村市 南相馬市 川俣町 楢葉町 富岡町 川内村 大熊町 双葉町 浪江町 葛尾村 飯舘村 広野町'.split()
X=X[X.p1995>=10].copy();X['muni']=X.m_name;X['pref']=X.m_pref
X['gone']=(X.n2020==0)
X['kind']='ほか'
X.loc[X.island_km2<100,'kind']='小さな島'
X.loc[(X.pref=='福島県')&X.city.isin(F) if 'city' in X else (X.pref=='福島県')&X.m_city.isin(F),'kind']='原発事故の避難の市町村'
t=X.pref.isin(['岩手県','宮城県','福島県'])&(X.kind=='ほか')&(X.sea_km<5)&(X.elev<30)&(X.p2010>0)&(X.p2015==0);X.loc[t,'kind']='津波のあとに 0 人になった海ぞい'
g=X[X.gone];print('狭い数え方の合計',len(g),'マス 1995 年の人口',g.p1995.sum());print(g.groupby('kind').p1995.agg(['size','sum','median']).to_string())
Y=X[~X.kind.str.contains('原発')].copy();g=Y[Y.gone];print('\n原発事故の市町村を除く',len(g),'マス、1995 年に',g.p1995.sum(),'人。母数',len(Y),f'割合 {len(g)/len(Y):.3%}')
print('1995 年の人数の分布',pd.cut(g.p1995,[9,19,49,99,199,1e9]).value_counts().sort_index().to_dict())
print('島と津波も除く',(g.kind=='ほか').sum())
print('はじめて 0 人になった年',{y:int(((g['p'+y]==0)&np.logical_and.reduce([g['p'+z]>0 for z in ['2000','2005','2010','2015','2020'] if z<y] or [np.ones(len(g),bool)])).sum()) for y in ['2000','2005','2010','2015','2020']})
print('途中の年にもう一度 1 人以上に戻ったマス',int(sum(((g['p'+a]==0)&(g['p'+b]>0)) for a,b in (('2000','2005'),('2005','2010'),('2010','2015'))).gt(0).sum()))
P=Y.groupby('pref').agg(n=('gone','size'),gone=('gone','sum'));P['rate']=P.gone/P.n*100;print(P.sort_values('gone',ascending=False).head(20).round(2).to_string());print('0 の県',list(P.index[P.gone==0]));P.to_csv(D+'/pref.csv')
S=Y[Y.p1995<50]
def tab(c,b,l=None):
    print('\n',c)
    for nm,q in(('全部',Y),('10〜49 人',S)):
        k=pd.cut(q[c],b,right=False);r=q.groupby(k,observed=True).gone.agg(['size','sum']);r['%']=(r['sum']/r['size']*100).round(2);print(nm);print(r.T.to_string())
tab('elev',[-10,50,100,200,300,400,500,600,800,1000,3000]);tab('snow',[0,1,2,3]);tab('sea_km',[0,1,2,5,10,20,40,60,200]);tab('city_km',[0,5,10,20,30,40,60,80,120,3000]);tab('p1995',[10,20,30,50,100,200,500,1000,1e6])
R={'北海道':['北海道'],'東北と新潟':'青森県 岩手県 宮城県 秋田県 山形県 福島県 新潟県'.split(),'関東':'茨城県 栃木県 群馬県 埼玉県 千葉県 東京都 神奈川県'.split(),'中部':'富山県 石川県 福井県 山梨県 長野県 岐阜県 静岡県 愛知県'.split(),'近畿':'三重県 滋賀県 京都府 大阪府 兵庫県 奈良県 和歌山県'.split(),'中国':'鳥取県 島根県 岡山県 広島県 山口県'.split(),'四国':'徳島県 香川県 愛媛県 高知県'.split(),'九州と沖縄':'福岡県 佐賀県 長崎県 熊本県 大分県 宮崎県 鹿児島県 沖縄県'.split()}
m={p:k for k,v in R.items() for p in v}
for nm,q in(('全部',Y),('10〜49 人',Y[Y.p1995<50])):
    r=q.groupby(q.pref.map(m)).gone.agg(['size','sum']);r['%']=r['sum']/r['size']*100;print(nm);print(r.round(2).to_string())
# まとめて比べる: ロジスティック回帰 (標準化)
Z=Y.dropna(subset=['elev']).copy();V=np.c_[np.log(Z.p1995),Z.elev,Z.snow,np.log1p(Z.sea_km),np.log1p(Z.city_km),(Z.pref=='北海道')*1.];M=(V-V.mean(0))/V.std(0);M=np.c_[np.ones(len(M)),M];y=Z.gone.values*1.;b=np.zeros(M.shape[1])
for _ in range(40):
    p=1/(1+np.exp(-M@b));H=(M*(p*(1-p))[:,None]).T@M+1e-6*np.eye(len(b));b+=np.linalg.solve(H,M.T@(y-p))
se=np.sqrt(np.diag(np.linalg.inv(H)));print('\n1 標準偏差あたりの係数 (z)',{n:(round(a,2),round(a/s,1)) for n,a,s in zip(['切片','人口','標高','豪雪の区分','海まで','街まで','北海道'],b,se)})
Q=Y[Y.gone].sort_values('p1995',ascending=False)[['pref','muni','lat','lon','p1995','p2000','p2005','p2010','p2015','p2020','elev','snow','sea_km','city_km','island_km2','kind']]
Q.round(3).to_csv(D+'/gone.csv',index=False);print(Q.head(45).round(2).to_string());Y[['r','c','lat','lon','pref','p1995','elev','snow','sea_km','city_km','gone','kind']].to_parquet(D+'/y.parquet')
