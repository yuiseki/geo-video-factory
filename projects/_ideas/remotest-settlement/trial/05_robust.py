"""集落のまとめ方 (LINK) を 400 m から 8 km まで変えて、答えが変わるかを見る。01 のあとに使う。HF_DATA が要る。
1 つの集落の種から、LINK m 以内の人のいるマスを次々に取り込む。400 マスを超えたら町の一部として捨てる。
gap は、できた集落から、入らなかった人のいるマス (人数を問わない) までの最短の直線距離。
出力: tmp/.cache/remotest-settlement/robust.csv"""
import sys,os,glob,importlib,numpy as np,pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0,os.path.dirname(__file__));m=importlib.import_module('01_settlements')
C='tmp/.cache/remotest-settlement/';H=os.environ['HF_DATA'];z=np.load(C+'mesh.npz')
s=open(os.path.join(os.path.dirname(__file__),'04_profile.py')).read();exec(s[s.index('def names'):s.index('out=[]')])
d=pd.DataFrame({k:z[k] for k in('p','lat','lon','main')});X=m.xyz(d);T=cKDTree(X);p=d.p.values
base=pd.Series(range(len(X))).groupby(z['lab_8n']).first().values
base=base[d.main.values[base]]
out=[]
for L in(400,600,800,1000,1250,1500,2000,3000,4000,5000,6000,8000):
    done=np.zeros(len(X),bool);r=[]
    # 種を減らす: L 以内のマスが 400 を超える所は、街の中なので飛ばす
    for i in base:
        if done[i]:continue
        S={i};F=[i];big=False
        while F:
            q=set().union(*T.query_ball_point(X[F],L))-S
            S|=q;F=list(q)
            if len(S)>400 or done[F].any():big=True;break
        a=np.fromiter(S,int);done[a]=True
        if big or p[a].sum()<10:continue
        dd,j=T.query(X[a],k=len(a)+1);o=~np.isin(j,a);dd=np.where(o,dd,np.inf);g=np.unravel_index(dd.argmin(),dd.shape)
        c=X[a];ext=np.linalg.norm(c.max(0)-c.min(0));h=a[p[a].argmax()]
        r.append((L,dd[g]/1000,int(p[a].sum()),len(a),ext/1000,d.lat[h],d.lon[h]))
    r=pd.DataFrame(r,columns='link gap pop mesh extent lat lon'.split())
    for pm in(10,30,50,100):
        t=r[r['pop']>=pm].nlargest(5,'gap').copy();t.insert(1,'pmin',pm);t.insert(2,'rank',range(1,len(t)+1));out.append(t)
    print(L,len(r),flush=True)
o=pd.concat(out);o['name']=names(o.lat,o.lon);o.to_csv(C+'robust.csv',index=False)
