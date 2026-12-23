"""OpenStreetMap から国道の線を取り出し、幅、車線の数、車線の線の有無の印を付ける。
使い方: python3 03_osm.py kokudo.osm.pbf main.osm.pbf OUT.pkl
  kokudo: osmium tags-filter japan.osm.pbf r/network=JP:national
  main:   osmium tags-filter japan.osm.pbf w/highway=motorway から tertiary (relation の無い 7 路線を番号から足す)
OUT: (id, 番号の組, tags, [(lon,lat)...]) の list"""
import subprocess,re,sys,pickle,collections,urllib.parse
def lines(cmd):
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True);yield from p.stdout
    if p.wait():sys.exit(f'osmium 失敗 {cmd}')
unq=lambda s:re.sub(r'%([0-9a-f]+)%',lambda m:chr(int(m[1],16)),s)
def tags(l):
    m=re.search(r' T(\S*)',l);return {unq(k):unq(v) for k,v in (x.split('=',1) for x in m[1].split(',') if '=' in x)}
rel={}
for l in lines(['osmium','cat','-t','relation','-f','opl','-o','-',sys.argv[1]]):
    t=tags(l);rel[l.split(' ',1)[0][1:]]=(t.get('network'),t.get('ref',''),[x.split('@')[0] for x in re.search(r' M(\S*)',l)[1].split(',') if x])
def ways(r,seen):
    if r in seen or r not in rel:return
    seen.add(r)
    for x in rel[r][2]:
        if x[0]=='w':yield int(x[1:])
        elif x[0]=='r':yield from ways(x[1:],seen)
W=collections.defaultdict(set)
for r,(n,ref,_) in rel.items():
    if n=='JP:national' and ref.isdigit() and 1<=int(ref)<=507:
        for w in ways(r,set()):W[w].add(int(ref))
have={x for s in W.values() for x in s};miss={395,402,416,460,463,476,478}
print('relation の路線',len(have));res={};nodes={}
for f in sys.argv[1:3]:
    for l in lines(['osmium','cat','-t','way','-f','opl','-o','-',f]):
        i=int(l.split(' ',1)[0][1:]);t=tags(l)
        if i not in W:
            q={int(x) for x in t.get('ref','').split(';') if x.isdigit()}&miss
            if not(q and t.get('highway','').startswith('trunk')):continue
            W[i]=q
        if 'highway' in t:res[i]=(t,[x.split('x')[0] for x in re.search(r' N(\S*)',l)[1].split(',')])
need={n for t,ns in res.values() for n in ns}
for f in sys.argv[1:3]:
    for l in lines(['osmium','cat','-t','node','-f','opl','-o','-',f]):
        i=l.split(' ',1)[0]
        if i in need:
            m=re.search(r' x(\S+) y(\S+)',l);nodes[i]=(float(m[1]),float(m[2]))
out=[(i,tuple(sorted(W[i])),t,[nodes[n] for n in ns if n in nodes]) for i,(t,ns) in res.items()]
pickle.dump(out,open(sys.argv[3],'wb'))
print('線',len(out),'路線',len({x for o in out for x in o[1]}))
