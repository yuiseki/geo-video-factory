"""out/measured.csv と parks.csv から、残った割合、長さ、仮説 H1 から H9 の検定を out/02_result.txt に書く。
先に 01_measure.py を流す。実行: python3 projects/_ideas/vanished-theme-parks/trial/02_analyse.py"""
from pathlib import Path
import numpy as np, pandas as pd
H=Path(__file__).resolve().parent; M=pd.read_csv(H/'out/measured.csv'); P=pd.read_csv(H/'parks.csv'); out=open(H/'out/02_result.txt','w')
def pr(*a): print(*a); print(*a,file=out)
KEEP=['同じ','名前か会社が変わった']; rng=np.random.default_rng(20261224)
def rate(d,t):
    v=d.status.value_counts(); k=sum(v.get(x,0) for x in KEEP); n=len(d)-v.get('休業中 (保留)',0); q=v.get('一部だけ残った',0)
    pr(f"{t}: {len(d)} か所。残った {k}/{n} = {k/n:.1%}。一部を足すと {(k+q)/n:.1%}。内訳 {dict(v)}")
pr('== 残った割合'); rate(M,'A'); rate(P[P.list=='B'],'B'); rate(P,'A と B')
n=len(M); v=M.status.value_counts(); k=sum(v.get(x,0) for x in KEEP); pr(f'  A で伊勢を閉じたと数えると {k/n:.1%}、残ったと数えると {(k+1)/n:.1%}')
M['oy']=M.opened.astype(str).str[:4].astype(int); per=lambda y:'1983-88' if y<=1988 else '1989-91' if y<=1991 else '1992-94' if y<=1994 else '1995-99'
pr('== 開いた年'); [rate(d,k) for k,d in M.groupby(M.oy.map(per))]; pr('開いた数',dict(M.oy.value_counts().sort_index()))
pr('1988 から 1997 に開いた数',int(M.oy.between(1988,1997).sum()))
pr('== 主体'); [rate(d,k) for k,d in M.groupby('maker')]
pr('== テーマ (この分け方は結果を見た後に作った。検定の代わりに数だけ書く)'); [rate(d,k) for k,d in M.groupby('theme')]
nz=M[M.name.str.contains('ニュージーランド村')]; rate(nz,'ニュージーランド村'); e=M[M.name.str.contains('時代村|江戸村|忍者|忍術|夢街道')]; rate(e,'江戸と忍者')
pr('== 根拠'); pr(dict(M.evidence.value_counts()),'二次だけ',int((M.evidence=='二次').sum()),'B の二次だけ',int((P[P.list=='B'].evidence=='二次').sum()))
pr('== 長さ')
def dt(s,end=False):
    s=str(s); p=[int(x) for x in s.split('-')]; p+= [7,1][len(p)-1:] if len(p)<3 else []; return pd.Timestamp(*p[:3])
M['yrs']=[(dt(c if isinstance(c,str) else '2026-12-24')-dt(o)).days/365.25 for o,c in zip(M.opened,M.closed)]
c=M[M.status=='閉じた'].sort_values('yrs'); pr(c[['name','opened','closed','yrs']].round(1).to_string(index=False)); pr('閉じた所の長さの中央値',round(c.yrs.median(),1),'20 年より前に閉じた',int((c.yrs<10).sum()),'(10 年未満)',int((c.yrs<5).sum()),'(5 年未満)')
cy=c.closed.astype(str).str[:4].astype(int); pr('閉じた年',dict(cy.value_counts().sort_index())); pr('1998-2009 に閉じた',int(cy.between(1998,2009).sum()),'/',len(cy))
o=M[M.status.isin(KEEP)].sort_values('yrs',ascending=False); pr(o[['name','opened','yrs']].round(1).head(8).to_string(index=False))
A=M[M.status.isin(KEEP)]; B=M[M.status=='閉じた']; pr(f'== 検定 残った {len(A)} か所、閉じた {len(B)} か所 (一部と保留は入れない)')
def med(col,t,log=False):
    a=A[col].dropna().values.astype(float); b=B[col].dropna().values.astype(float); x=np.r_[a,b]; d=np.median(a)-np.median(b)
    f=np.log if log else (lambda z:z); D=np.median(f(a))-np.median(f(b)); s=[np.median(y[:len(a)])-np.median(y[len(a):]) for y in (rng.permutation(f(x)) for _ in range(10000))]
    p=(np.sum(np.abs(s)>=abs(D)-1e-12)+1)/10001; pr(f"{t}: 残った {np.median(a):,.1f} ({len(a)})、閉じた {np.median(b):,.1f} ({len(b)})、比 {np.median(a)/np.median(b):.2f}、p={p:.3f} {'差は見えない' if p>=.05 else '弱い' if p>=.005 else '強い'}"); return p
med('pop20_50','H1 50 km の人口 2020',1); med('pop95_50','H1 50 km の人口 1995',1); med('pop20_100','H2 100 km の人口 2020',1); med('pop95_100','H2 100 km の人口 1995',1); med('pop20_10','参考 10 km の人口 2020',1)
med('bigst_km','H3 大きな駅まで km'); med('st_km','参考 いちばん近い駅まで km'); med('ic25_km','H4 高速の入口まで km (2025)'); med('ic99_km','H4 同 (1999)'); med('near100','H5 100 km 以内の似た施設'); med('hotel10','H8 10 km 以内の宿'); med('area_ha','H9 広さ ha'); med('cost_oku','参考 建設費 億円'); 
def share(mask,t):
    D=M[M.status.isin(KEEP+['閉じた'])]; k=D.status.isin(KEEP).values.astype(float); m=mask(D).values; d=k[m].mean()-k[~m].mean()
    s=[(lambda y:y[m].mean()-y[~m].mean())(rng.permutation(k)) for _ in range(10000)]; p=(np.sum(np.abs(s)>=abs(d)-1e-12)+1)/10001
    pr(f"{t}: {int(k[m].sum())}/{m.sum()}={k[m].mean():.0%} と {int(k[~m].sum())}/{(~m).sum()}={k[~m].mean():.0%}、p={p:.3f}")
share(lambda D:D.oy>=1992,'H6 1992 年以後 と 前'); D3=M.maker; share(lambda D:D.maker=='第三セクター','H7 第三セクター と そのほか'); share(lambda D:D.maker=='公営','参考 公営 と そのほか'); share(lambda D:D.theme=='昔の日本','あとから 昔の日本 と そのほか')
T=M[M.status.isin(KEEP+['閉じた'])]; t=T[T.pop20_50<1e6]; pr(f"50 km の人口 100 万人未満: 残った {t.status.isin(KEEP).sum()}/{len(t)}", list(t[t.status.isin(KEEP)].name)); t=T[T.pop20_50>=3e6]; pr(f"300 万人以上: 残った {t.status.isin(KEEP).sum()}/{len(t)} 閉じた",list(t[t.status=='閉じた'].name))
pr('== 跡地',dict(c.site_now.value_counts()))
pr('広さの合計 ha',M.area_ha.sum(),'わかる数',M.area_ha.notna().sum(),'閉じた所',c.area_ha.sum(),c.area_ha.notna().sum())
