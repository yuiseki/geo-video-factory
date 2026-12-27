"""道路とフェリーの網を、交差点だけの網に縮める。
使い方: python3 01_network.py main.osm.pbf kokudo.osm.pbf OUT.pkl
  main: 高速から tertiary までの道と w/route=ferry / kokudo: r/network=JP:national
速さは仮の値 (km/h)。フェリーは乗るたびに 1 時間足す。一方通行は見ない。
車を載せないと書かれた船 (道か relation に motor_vehicle=no など) は使わない。
原本の抽出: osmium tags-filter japan.osm.pbf w/highway=motorway,trunk,primary,secondary,tertiary,motorway_link,trunk_link,primary_link,secondary_link,tertiary_link w/route=ferry -o main.osm.pbf
            osmium tags-filter japan.osm.pbf r/network=JP:national r/route=ferry -o kokudo.osm.pbf"""
import subprocess,re,sys,math,pickle,collections
import numpy as np
KMH=dict(motorway=80,trunk=45,primary=40,secondary=35,tertiary=30,ferry=30)
def lines(cmd):
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True)
    yield from p.stdout
    if p.wait():sys.exit(f'osmium 失敗 {cmd}')
def tags(l):
    m=re.search(r' T(\S*)',l);return dict(x.split('=',1) for x in m[1].split(',') if '=' in x)
rel={};ferryrel={}
for l in lines(['osmium','cat','-t','relation','-f','opl','-o','-',sys.argv[2]]):
    t=tags(l);rel[l.split(' ',1)[0][1:]]=(t.get('network'),t.get('ref',''),[x.split('@')[0] for x in re.search(r' M(\S*)',l)[1].split(',') if x])
    if t.get('route')=='ferry':ferryrel[l.split(' ',1)[0][1:]]=(t,0)
def ways(r,seen):
    if r in seen or r not in rel:return
    seen.add(r)
    for x in rel[r][2]:
        if x[0]=='w':yield int(x[1:])
        elif x[0]=='r':yield from ways(x[1:],seen)
way2ref=collections.defaultdict(set)
for r,(n,ref,_) in rel.items():
    if n=='JP:national' and ref.isdigit() and 1<=int(ref)<=507:
        for w in ways(r,set()):way2ref[w].add(int(ref))
NOCAR=lambda t:'no' in(t.get('motor_vehicle'),t.get('motorcar'),t.get('vehicle')) and 'yes' not in(t.get('motor_vehicle'),t.get('motorcar'))
uni=lambda s:re.sub('%([0-9a-f]+)%',lambda m:chr(int(m[1],16)),s)
nocar=set();fname={}
for r,(t,m) in ferryrel.items():
    for w in ways(r,set()):
        if NOCAR(t):nocar.add(w)
        fname[w]=uni(t.get('name',''))
have=set().union(*way2ref.values())
gap=set(range(1,508))-set(range(59,101))-{109,110,111,214,215,216}-have
dropped=0;W=[];cnt=collections.Counter();xy={}
for l in lines(f'osmium add-locations-to-ways -f opl -o - {sys.argv[1]}'.split()):
    if l[0]!='w':continue
    t=tags(l);h=t.get('highway','').replace('_link','');k=h if h in KMH else 'ferry' if t.get('route')=='ferry' else None
    if not k:continue
    if k=='ferry' and (NOCAR(t) or int(l.split(' ',1)[0][1:]) in nocar):dropped+=1;continue
    pts=re.findall(r'n(\d+)x([-\d.]+)y([-\d.]+)',re.search(r' N(\S*)',l)[1])
    if len(pts)<2:continue
    i=int(l.split(' ',1)[0][1:]);ns=[int(p[0]) for p in pts]
    refs=set(way2ref.get(i,()))
    if gap and h in('trunk','primary','secondary'):
        for x in re.split(r'[;%]|\s',t.get('ref','')):
            if x.isdigit() and int(x) in gap and h=='trunk':refs.add(int(x))
    for p in pts:xy[int(p[0])]=(float(p[1]),float(p[2]))
    fn=(uni(t.get('name','')) or fname.get(i,'') or '名前なし',i) if k=='ferry' else None
    W.append((k,ns,refs,fn));cnt.update(ns);cnt.update((ns[0],ns[-1]))
def d(a,b):
    p,q=math.radians(a[1]),math.radians(b[1]);h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(b[0]-a[0])/2)**2
    return 12742*math.asin(h**.5)
idx={};pos=[];E=[];fer={};routes=collections.defaultdict(set)
def g(n):
    if n not in idx:idx[n]=len(pos);pos.append(xy[n])
    return idx[n]
for k,ns,refs,fn in W:
    a=ns[0];s=0
    for p,q in zip(ns,ns[1:]):
        s+=d(xy[p],xy[q])
        if cnt[q]>1:
            u,v=g(a),g(q);E.append((u,v,s,s/KMH[k]+(1 if k=='ferry' else 0),k=='ferry'))
            if fn:fer[len(E)-1]=fn
            for r in refs:routes[r].add(len(E)-1)
            a=q;s=0
print('車を載せない船として外した',dropped)
print('節点',len(pos),'辺',len(E),'国道',len(routes),'relation に無く ref から足した',sorted(set(routes)&gap),'まだ無い',sorted(gap-set(routes)))
pickle.dump(dict(pos=np.array(pos),E=np.array(E,dtype=float),routes={r:sorted(s) for r,s in routes.items()},ferry=fer),open(sys.argv[3],'wb'))
