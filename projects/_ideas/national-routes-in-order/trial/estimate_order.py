"""使い方: osmium tags-filter -o kokudo.osm.pbf japan-260831.osm.pbf r/network=JP:national
        python3 estimate_order.py kokudo.osm.pbf
番号順に全部走る距離の粗い見積もり。国道 n の線の両端 = 政令の海上区間などを無視した、線の点のうち最も離れた 2 点。
つなぎは直線距離 (道のりではない)。各国道の向きは自由とし、動的計画法で最短の向きを選ぶ。"""
import subprocess,re,math,collections,sys
P=sys.argv[1];N={};W={};R=collections.defaultdict(set)
p=subprocess.Popen(['osmium','cat','-f','opl','-o','-',P],stdout=subprocess.PIPE,text=True)
rel={}
for l in p.stdout:
    if l[0]=='n':
        m=re.search(r' x([-\d.]+) y([-\d.]+)',l)
        if m:N[l[1:l.index(' ')]]=(float(m[2]),float(m[1]))
    elif l[0]=='w':
        m=re.search(r' N(\S*)',l);W[l[1:l.index(' ')]]=[x[1:].split('x')[0] for x in m[1].split(',') if x]
    elif l[0]=='r':
        t=dict(x.split('=',1) for x in re.search(r' T(\S*)',l)[1].split(',') if '=' in x);m=re.search(r' M(\S*)',l)[1]
        ms=[x.split('@')[0] for x in m.split(',') if x];rel[l[1:l.index(' ')]]=(t.get('network'),t.get('ref'),ms)
def ways(r,seen):
    if r in seen or r not in rel:return
    seen.add(r)
    for x in rel[r][2]:
        if x[0]=='w':yield x[1:]
        elif x[0]=='r':yield from ways(x[1:],seen)
for r,(n,ref,ms) in rel.items():
    if n=='JP:national' and ref and ref.isdigit() and 1<=int(ref)<=507:R[int(ref)]|=set(ways(r,set()))
def d(a,b):
    p,q=math.radians(a[0]),math.radians(b[0]);h=math.sin((q-p)/2)**2+math.cos(p)*math.cos(q)*math.sin(math.radians(b[1]-a[1])/2)**2
    return 12742*math.asin(h**.5)
E={}
for n,ws in R.items():
    pts=list({N[x] for w in ws if w in W for x in (W[w][0],W[w][-1]) if x in N})
    if not pts:continue
    a=pts[0]
    for _ in range(4):b=max(pts,key=lambda q:d(a,q));a,b=b,a
    E[n]=(a,b)
want=set(range(1,508))-set(range(59,101))-{109,110,111,214,215,216}
print('線が取れた国道',len(set(E)&want),'足りない',sorted(want-set(E)),'余分',sorted(set(E)-want))
o=sorted(set(E)&want);c=[0,0];S=[]
for x,y in zip(o,o[1:]):
    # c[k]: x を終えて端 k にいる
    c=[min(c[k]+d(E[x][k],E[y][1-j]) for k in(0,1)) for j in(0,1)]
    S.append((min(d(p,q) for p in E[x] for q in E[y]),x,y))
print('番号順のつなぎ (直線、最短の向き)',round(min(c)),'km')
left=set(o[1:]);cur=E[1][1];T=0
while left:
    n,k=min(((n,k) for n in left for k in(0,1)),key=lambda z:d(cur,E[z[0]][z[1]]));T+=d(cur,E[n][k]);cur=E[n][1-k];left.remove(n)
print('近い国道から順に走る場合のつなぎ (貪欲法、直線)',round(T),'km')
print('番号が隣で最も遠い',[(round(a),x,y) for a,x,y in sorted(S,reverse=True)[:12]])
