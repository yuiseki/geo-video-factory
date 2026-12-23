"""国土地理院の最適化ベクトルタイル (ズーム 11) から、国道の中心線と幅員区分を取り出す。
使い方: python3 04_gsi_tiles.py osm.pkl TILE_DIR gsi_lines.pkl
国道が通るタイルだけを 1 枚ずつ順番に取り、手元に残す。
幅員区分は道路の縁から縁までの幅で、年報の「車道の幅」より広い所を測る (路肩を含む)。"""
import sys,pickle,math,os,time,gzip,urllib.request,collections
import mapbox_vector_tile as M
Z=11;N=2**Z;src,D,out=sys.argv[1:4];os.makedirs(D,exist_ok=True)
def ll(lon,lat):return (lon+180)/360*N,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*N
S={tuple(int(v) for v in ll(*p)) for o in pickle.load(open(src,'rb')) for p in o[3]}
print('タイル',len(S));L=[];cnt=collections.Counter()
for x,y in sorted(S):
    p=f'{D}/{x}_{y}.pbf'
    if not os.path.exists(p):
        try:b=urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/{Z}/{x}/{y}.pbf',timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code!=404:raise
            b=b''
        open(p,'wb').write(b);time.sleep(.05)
    b=open(p,'rb').read()
    if not b:cnt['404']+=1;continue
    if b[:2]==b'\x1f\x8b':b=gzip.decompress(b)
    d=M.decode(b,default_options=dict(y_coord_down=True)).get('RdCL')
    if not d:continue
    e=d['extent']
    for f in d['features']:
        q=f['properties']
        if q.get('vt_rdctg')!='国道':continue
        g=f['geometry']
        for c in (g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
            # タイルの外の余白は切り落とす (線分の中点で判定)
            cur=[]
            for a,bb in zip(c,c[1:]):
                mx,my=(a[0]+bb[0])/2,(a[1]+bb[1])/2
                if 0<=mx<e and 0<=my<e:
                    if not cur:cur=[a]
                    cur.append(bb)
                elif cur:L.append((q.get('vt_rnkwidth'),q.get('vt_motorway'),[(x+u/e,y+v/e) for u,v in cur],q));cur=[]
            if cur:L.append((q.get('vt_rnkwidth'),q.get('vt_motorway'),[(x+u/e,y+v/e) for u,v in cur],q))
def geo(p):return p[0]/N*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*p[1]/N))))
R=[]
for w,m,c,q in L:
    g=[geo(p) for p in c]
    km=sum(math.hypot((a[0]-b[0])*math.cos(math.radians(a[1])),a[1]-b[1])*111.19 for a,b in zip(g,g[1:]))
    R.append((w,m,g,km,q.get('vt_rdstate') or q.get('vt_state')));cnt[(w,m)]+=km
pickle.dump(R,open(out,'wb'));print({str(k):round(v,1) for k,v in cnt.most_common()})
print('属性の例',L[0][3])
