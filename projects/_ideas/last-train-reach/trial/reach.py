"""数え方、窓の感度、いまの着時刻との比べ、地図。再現手順は stops78.py の冒頭。
いまの着時刻 (NOW) は 2026-12-23 に手で読んだ値。出典の記号は research/findings.md の「いまの便」に対応する。
値が無い市町村は「直通の夜行が無い」ではなく「この調べでは見つからない」。
"""
import csv
import pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
C='tmp/.cache/last-train-reach/'; O='projects/_ideas/last-train-reach/trial/out/'
d=pd.read_csv(C+'stops78_raw.csv'); p=pd.read_csv(C+'st78_xy.csv').drop_duplicates('station')
d=d[d.kind=='定期']
f=lambda t:f'{int(t)//60%24}:{int(t)%60:02d}'
def win(a,b,c,e): return d[(d.dep>=a*60)&(d.dep<b*60)&(d.t>=(24+c)*60)&(d.t<=(24+e)*60)].merge(p,on='station')
# 1. 別の資料 (マイナビ、デイリーポータルZ の一覧) の終着時刻との照合
for tr,st,v in [('八甲田','青森',617),('津軽１号','青森',910),('ゆうづる１号','青森',503),('越前','福井',711),('北陸','金沢',606),('北星','盛岡',617),('天の川','秋田',1024),('新星','仙台',557),('出羽','秋田',None)]:
    q=d[(d.train==tr)&(d.station==st)]
    g=int(q.t.iloc[-1]) if len(q) else None
    print('照合',tr,st,f(g) if g else '-', '一覧',v, '' if v is None or g is None else ('一致' if (g//60%24)*100+g%60==v else '不一致'))
# 2. 感度
print('発の窓 着の窓 駅 市町村 府県')
S=[]
for a,b,c,e in [(18,24,4,9),(18,24,5,9),(18,24,4,8),(18,24,4,10),(19,24,4,9),(20,24,4,9),(21,24,4,9),(18,24,5,8),(20,24,5,8)]:
    y=win(a,b,c,e); n=(y.station.nunique(),y.groupby(['pref','city']).ngroups,y.pref.nunique())
    S.append((f'{a}-{b}時',f'{c}-{e}時',*n)); print(*S[-1])
pd.DataFrame(S,columns=['東京発','着','駅','市町村','府県']).to_csv(O+'sensitivity.csv',index=False)
# 3. いまの直通
RAIL={'姫路市':'5:25','岡山市':'6:27','倉敷市':'6:46'}
LATE={'米子市':'9:05','松江市':'9:33','出雲市':'10:00'}
BUS={r[0]:(r[1],r[2],r[3]) for r in [
 ('鳥取市','5:12','スサノオ号','公式'),('倉吉市','6:05','スサノオ号','公式'),('米子市','7:33','スサノオ号','公式'),('松江市','8:13','スサノオ号','公式'),
 ('多気町','4:52','南紀勝浦線','公式'),('紀北町','5:59','南紀勝浦線','公式'),('尾鷲市','6:41','南紀勝浦線','公式'),('熊野市','7:10','南紀勝浦線','公式'),('新宮市','7:52','南紀勝浦線','公式'),('那智勝浦町','8:22','南紀勝浦線','公式'),
 ('猪苗代町','4:55','夢街道会津号(特定日)','公式'),('会津若松市','5:25','夢街道会津号(特定日)','公式'),
 ('盛岡市','6:00','さくら高速バス','公式'),('弘前市','8:20','さくら高速バス','公式'),('横手市','6:50','さくら高速バス','公式'),('大仙市','7:40','さくら高速バス','公式'),('秋田市','6:40','フローラ号','公式'),
 ('山形市','6:00','さくら高速バス','公式'),('郡山市','5:35','さくら高速バス','公式'),('福島市','6:50','さくら高速バス','公式'),
 ('鶴岡市','5:20','夕陽号','公式'),('庄内町','5:50','夕陽号','公式'),('酒田市','6:20','夕陽号','公式'),
 ('にかほ市','5:40','エクスプレス鳥海号','公式'),('由利本荘市','6:40','エクスプレス鳥海号','公式'),
 ('大館市','7:05','ジュピター号','公式'),('北秋田市','7:35','ジュピター号','公式'),('能代市','8:05','ジュピター号','公式'),
 ('八戸市','6:40','シリウス号(期間運行)','公式'),('三沢市','7:40','シリウス号(期間運行)','公式'),
 ('広島市','5:48','萩エクスプレス','公式'),('岩国市','6:29','萩エクスプレス','公式'),('周南市','7:31','萩エクスプレス','公式'),('防府市','8:11','萩エクスプレス','公式'),
 ('長岡市','5:00','泉観光バス','公式'),('三条市','5:18','泉観光バス','公式'),('新潟市','5:55','泉観光バス','公式'),('新発田市','6:50','泉観光バス','公式'),
 ('青森市','8:42','ドリーム青森/盛岡・東京号','二次'),('富山市','5:40','WILLER','二次'),('高岡市','6:30','WILLER','二次'),('金沢市','7:50','WILLER','二次'),
 ('福井市','6:25','他社便','二次'),('加賀市','7:15','他社便','二次'),('小松市','7:55','他社便','二次')]}
# 着時刻をまだ読んでいない所。仙台、京都、大阪、岐阜は路線も個別に記録していない
ROUTE={'天童市':'KR905 の 2 号車','仙台市':'多数','京都市':'多数','大阪市':'多数','岐阜市':'要確認','松阪市':'大宮・池袋〜伊勢・鳥羽線','福山市':'エトワールセト号','尾道市':'エトワールセト号','三原市':'エトワールセト号','魚津市':'富山地鉄 東京線','黒部市':'富山地鉄 東京線','滑川市':'富山地鉄 東京線'}
SHIN={'上田市':'7:50','長野市':'7:36','上越市':'8:27','糸魚川市':'8:41','黒部市':'8:55','富山市':'8:23','金沢市':'8:43','小松市':'8:55','長岡市':'7:47','三条市':'7:57','新潟市':'8:10','郡山市':'7:23','福島市':'7:37','仙台市':'7:58','大崎市':'8:12','栗原市':'8:26','一関市':'8:35','奥州市':'8:45','北上市':'8:54','盛岡市':'8:44','米沢市':'8:20','南陽市':'8:35','上山市':'8:49','山形市':'8:59','米原市':'8:42','京都市':'8:08','大阪市':'8:22'}
y=win(18,24,4,9).sort_values('t')
g=y.groupby(['pref','city'],sort=False).agg(st78=('station',lambda s:'・'.join(dict.fromkeys(s))),t=('t','min'),train=('train','first'),lon=('lon','first'),lat=('lat','first')).reset_index()
def cl(c):
    if c in RAIL: return '1 夜行列車'
    if c in BUS: return '2 直通の夜行バス (着時刻を確認)'
    if c in ROUTE: return '3 直通の夜行バス (着時刻は未確認)'
    if c in SHIN: return '4 直通の夜行は見つからない。始発の新幹線で9時前'
    return '5 直通の夜行も始発の新幹線も見つからない'
g['now']=g.city.map(cl); g['着1978']=g.t.map(f)
g['夜行列車']=g.city.map({**RAIL,**LATE}); g['夜行バス']=g.city.map(lambda c:BUS.get(c,('',))[0]); g['バスの便']=g.city.map(lambda c:BUS[c][1] if c in BUS else ROUTE.get(c,'')); g['バスの確認']=g.city.map(lambda c:BUS[c][2] if c in BUS else ''); g['始発新幹線']=g.city.map(SHIN)
miss=[c for D in(RAIL,BUS,ROUTE,SHIN,LATE) for c in D if c not in set(g.city)]; assert not miss,miss
g.sort_values(['now','t']).drop(columns=['t','lon','lat']).to_csv(O+'municipalities.csv',index=False)
print(len(g)); print(g.now.value_counts().sort_index())
for k,q in g.groupby('now'): print(k,'|',' '.join(q.city))
m=lambda s:int(s.split(':')[0])*60+int(s.split(':')[1])
b=g[g['夜行バス']!='']; b=b.assign(diff=b['夜行バス'].map(m)-(b.t-1440))
print('バスが1978年より早い',(b['diff']<0).sum(),'遅い',(b['diff']>0).sum())
print(b[['city','着1978','夜行バス','diff']].sort_values('diff').to_string())
# 4. 地図
plt.rcParams['font.family']='Noto Sans CJK JP'
base=gpd.read_parquet('tmp/.cache/lost-rail-cities/muni.parquet')[['pref','geometry']].to_crs(4326)
base=base.dissolve('pref'); base['geometry']=base.buffer(.002).simplify(.004)
fig,ax=plt.subplots(1,2,figsize=(19.2,10.8),facecolor='#f7f6f2')
COL={'1':('#0b3d91','夜行列車'),'2':('#1b9e9e','直通の夜行バス (着時刻まで確認)'),'3':('#8fd0cd','直通の夜行バス (着時刻は未確認)'),'4':('#e0a100','直通の夜行は見つからない。始発の新幹線なら9時前'),'5':('#c8321f','直通の夜行も、9時前に着く始発の新幹線も見つからない')}
for a in ax:
    base.plot(ax=a,color='#e3e0d8',edgecolor='#ffffff',lw=.6); a.set_xlim(130.6,142.2); a.set_ylim(33.2,41.7); a.set_aspect(1.24); a.axis('off')
    a.plot(139.767,35.681,'*',ms=20,color='#222'); a.annotate('東京',(139.767,35.681),xytext=(10,-14),textcoords='offset points',fontsize=15)
ax[0].scatter(g.lon,g.lat,s=60,c='#0b3d91',edgecolor='w',lw=.7,zorder=3)
ax[0].set_title(f'1978年10月: 夜行列車で朝9時までに着けた {len(g)} 市町村',fontsize=21)
for k,(c,l) in COL.items():
    q=g[g.now.str[0]==k]; ax[1].scatter(q.lon,q.lat,s=60,c=c,edgecolor='w',lw=.7,zorder=3,label=f'{l}  {len(q)}')
ax[1].set_title('2026年12月: 同じ市町村へ、いまは何で着けるか',fontsize=21)
ax[1].legend(loc='upper left',fontsize=12.5,frameon=False)
for n,x,yy in [('豊岡',10,6),('大田',-40,6),('新庄',10,4),('福知山',8,-16)]:
    q=g[g.city==n+'市']; ax[1].annotate(n,(q.lon.iloc[0],q.lat.iloc[0]),xytext=(x,yy),textcoords='offset points',fontsize=14)
fig.text(.5,.03,'東京・上野を18〜24時に出る定期の特急と急行。確認日 2026-12-23。赤と黄は「見つからない」であり、無いと確かめたものではない。\n1978年の時刻は個人サイトの転記による。市町村はいまの区画。駅の位置 © OpenStreetMap contributors',ha='center',fontsize=12.5)
plt.subplots_adjust(0.01,.07,.99,.94,.01); plt.savefig(O+'reach_1978_vs_2026.png',dpi=100)
