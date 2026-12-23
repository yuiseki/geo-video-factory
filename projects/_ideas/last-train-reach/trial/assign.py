"""1978年の停車駅に座標と、いまの市町村を付ける。再現手順は stops78.py の冒頭。
駅の座標は手元の OSM 抽出 (osm_st.csv: name, operator, lon, lat)、境界は lost-rail-cities の muni.parquet。
同じ名前の駅が離れて複数ある場合は near に手で置いた。"""
import os
os.chdir('tmp/.cache/last-train-reach')
import pandas as pd,geopandas as g
s=pd.read_csv('osm_st.csv')
alias={'平':'いわき','北福岡':'二戸','糠ノ目':'高畠','上ノ山':'かみのやま温泉','楯岡':'村山','城崎':'城崎温泉','浅虫':'浅虫温泉','沼宮内':'いわて沼宮内','鼠ケ関':'鼠ヶ関','鷹ノ巣':'鷹ノ巣','碇ケ関':'碇ヶ関'}
near={'新井':(138.26,37.03),'高田':(138.24,37.12),'加茂':(139.05,37.66),'泊':(137.56,36.95),'小杉':(137.09,36.72),'粟津':(136.42,36.36),'福井':(136.22,36.06),'郡山':(140.39,37.4),'楯岡':(140.39,38.48),'福島':(140.46,37.75),'大久保':(140.06,39.87),'白石':(140.63,38.0),'大河原':(140.74,38.05),'本宮':(140.4,37.51),'船岡':(140.77,38.06),'三沢':(141.35,40.67),'豊岡':(134.81,35.54),'鷹ノ巣':(140.37,40.23),'碇ケ関':(140.62,40.48),'東根':(140.39,38.44)}
d=pd.read_csv('stops78_raw.csv');n=d[(d.dep>=1080)&(d.dep<1440)&(d.t>=1440+240)&(d.t<=1440+660)].station.unique()
r=[]
for x in n:
    if x in near: r.append((x,*near[x]));continue
    k=s[s.name.isin([alias.get(x,x),x])]
    if len(k)==0: print('none',x);continue
    if k.lon.max()-k.lon.min()>.1: print('ambig',x,k.values.tolist())
    r.append((x,k.lon.iloc[0],k.lat.iloc[0]))
p=pd.DataFrame(r,columns=['station','lon','lat'])
p=g.GeoDataFrame(p,geometry=g.points_from_xy(p.lon,p.lat),crs=4326)
m=g.read_parquet('../lost-rail-cities/muni.parquet')[['pref','city','geometry']].to_crs(4326)
j=g.sjoin(p,m,how='left').drop(columns=['geometry','index_right'])
print(j[j.city.isna()]);j.to_csv('st78_xy.csv',index=False)
