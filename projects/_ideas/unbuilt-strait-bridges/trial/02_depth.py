"""GEBCO 2026 (15 秒角、約 460 m 間隔) で、海峡の断面と、線の上のいちばん深い所を出す。
使い方: python3 02_depth.py GEBCO.tif SEIKAN.json OUT.json
  SEIKAN.json: 青函トンネルの線の点の列 (南から北へ)。OSM の way から 00_seikan.sh で作る
  GEBCO.tif: gdal_translate -projwin 128 42 142 30 で CEDA の gebco_2026 から切り抜いた物
断面は LINES の点を直線で結び、200 m おきに双一次で読む。間の島は標高 0 以上として出る。"""
import sys,json
import numpy as np,rasterio
from scipy.ndimage import map_coordinates
T,G,OUT=sys.argv[1:];r=rasterio.open(T);z=r.read(1).astype(float);A=~r.transform
LINES={ # 計画の線に近い仮の線。端は岸。出どころは findings.md
 '東京湾口':[(139.745,35.258),(139.862,35.222)],
 '伊勢湾口':[(137.0154,34.5797),(136.990,34.552),(136.968,34.545),(136.915,34.530),(136.858,34.517),(136.835,34.495)],
 '紀淡海峡':[(135.0665,34.2755),(135.044,34.284),(135.012,34.284),(134.998,34.276),(134.9585,34.2778)],
 '豊予海峡':[(132.013,33.3434),(131.9029,33.2675)],
 '早崎瀬戸':[(130.1677,32.5905),(130.1697,32.5508)],
 '長島海峡':[(130.0977,32.2287),(130.1068,32.215)],
 '関門 (彦島と小倉)':[(130.892,33.935),(130.872,33.905)],
 '明石海峡':[(135.034,34.635),(135.0165,34.602)],
 '津軽海峡 (岬から岬へ直線)':[(140.3391,41.2602),(140.1989,41.3976)],
 '津軽海峡 (青函トンネルの道すじ)':[tuple(p) for p in json.load(open(G))],
 '東京湾アクアライン':[(139.793,35.522),(139.875,35.463),(139.919,35.427)],
}
def km(a,b):return np.hypot((a[0]-b[0])*111.32*np.cos(np.radians((a[1]+b[1])/2)),(a[1]-b[1])*110.95)
R={}
for n,L in LINES.items():
    s=0;X=[]
    for a,b in zip(L,L[1:]):
        d=km(a,b);k=max(2,int(d/.2)+1);t=np.linspace(0,1,k)
        X+=[(s+d*u,a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u) for u in t];s+=d
    X=np.array(X);c,ro=A*(X[:,1],X[:,2]);v=map_coordinates(z,[ro-.5,c-.5],order=1)
    o=dict(km=round(s,1),max_depth=round(-v.min()),at_km=round(X[v.argmin(),0],1),profile=[[round(p,2),round(q,1)] for p,q in zip(X[:,0],v)])
    R[n]=o;print(n,{k:v for k,v in o.items() if k!='profile'})
json.dump(R,open(OUT,'w'),ensure_ascii=False)
