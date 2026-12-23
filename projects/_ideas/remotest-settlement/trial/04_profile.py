"""人のいる次のマス (人数を問わない) までの直線距離で、10 人以上の集落を並べ、地方ごとの上位と暮らしの内訳を出す。
01 のあとに使う。HF_DATA が要る。出力: tmp/.cache/remotest-settlement/profile.csv
寮や宿の従業員の見分け: 1 人世帯の割合、給与住宅の割合、宿泊業の就業者、子どもの数。
内訳は秘匿と合算があるので、割合は目安。"""
import os,sys,numpy as np,pandas as pd,duckdb,glob
sys.path.insert(0,os.path.dirname(__file__));import importlib;m=importlib.import_module('01_settlements')
C='tmp/.cache/remotest-settlement/';H=os.environ['HF_DATA'];z=np.load(C+'mesh.npz')
d=pd.DataFrame({k:z[k] for k in('k','p','lat','lon','main','muni')});X=m.xyz(d)
cols=dict(T001142=dict(hh='034',gh='035',one='036',kids='004',aged='019'),T001197=dict(work='004',agri='016',fish='019',mine='025',cons='028',power='037',inn='058',edu='064',pub='076'),T001198=dict(house='001',own='002',comp='005',det='007'),T001145=dict(sch='037',born='064',y5='070',y1='067',y20='079'))
for t,c in cols.items():
    q=duckdb.sql('select KEY_CODE as k,'+','.join(f'sum(try_cast({t}{v} as int)) as {n}' for n,v in c.items())+f" from '{H}/estat-census-mesh-250m-2020/data/parquet/{t}.parquet' group by 1").df();d=d.merge(q,on='k',how='left')
reg=d.muni.str[:3].map(lambda s:'北海道' if s=='北海道' else '四国' if s in('徳島県','香川県','愛媛県','高知県') else '九州' if s in('福岡県','佐賀県','長崎県','熊本県','大分県','宮崎県','鹿児島') else '本州')
def names(la,lo):
    """点を含む小地域 (国勢調査の町丁と字) の名前。"""
    import shapely
    P=shapely.points(lo,la);r=['']*len(P)
    for f in sorted(glob.glob(H+'/estat-boundary-2020/data/parquet/r2ka*.parquet')):
        q=pd.read_parquet(f,columns=['CITY_NAME','S_NAME','geometry']);T=shapely.STRtree(shapely.from_wkb(q.geometry.values))
        for a,b in T.query(P,'intersects').T:r[a]=f'{q.CITY_NAME[b] or ""}{q.S_NAME[b] or ""}'
    return r
out=[]
for ln in('1000','600'):
    lab=z['lab_'+ln];pop=np.bincount(lab,d.p);a,to=m.nearest_other(X,lab,np.unique(lab));mainl=pd.Series(d.main.values).groupby(lab).any().values
    rl=pd.Series(reg.values).groupby(lab).first().values
    for pm in(10,30,50,100,300,1000):
        for rg in('全体','北海道','本州','四国','九州'):
            i=[l for l in np.argsort(-a.values) if pop[l]>=pm and mainl[l] and rg in('全体',rl[l])][:12 if rg in('全体','本州') else 6]
            for rk,l in enumerate(i,1):
                s=np.where(lab==l)[0];h=s[d.p.values[s].argmax()];t=to[l]
                out.append(dict(link=ln,pmin=pm,region=rg,rank=rk,km=round(a[l]/1000,2),pop=int(pop[l]),mesh=len(s),to_pop=int(pop[lab[t]]),lat=round(d.lat[h],4),lon=round(d.lon[h],4),to_lat=round(d.lat[t],4),to_lon=round(d.lon[t],4),**{c:int(np.nansum(d[c].values[s])) for t_ in cols.values() for c in t_}))
o=pd.DataFrame(out);o.insert(4,'name',names(o.lat,o.lon));o.insert(5,'to',names(o.to_lat,o.to_lon));o.to_csv(C+'profile.csv',index=False)
