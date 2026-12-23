"""仁宇布の人口の移り変わり。国勢調査 2000、2005、2010、2015 年の 1 km メッシュと、2020 年の 250 m メッシュの合計。
使い方: python3 -I 06_past.py tmp/.cache/largest-empty-circle/past  (largest-empty-circle の 06_download_past.py が落とした物)
範囲は北緯 44.50〜44.61、東経 142.50〜142.70 で固定。この範囲に、ほかの集落は無い。"""
import sys,zipfile,glob,math
for y in(2000,2005,2010,2015):
    S={}
    for f in glob.glob(f'{sys.argv[1]}/{y}/*'):
        n=f.split('/')[-1]
        if y<2015 and not n.startswith('6642') or y==2015 and '01' not in n:continue
        z=zipfile.ZipFile(f);t=z.read(z.namelist()[0]).decode('cp932').splitlines()
        i=[k for k,h in enumerate(t[0].replace('"','').split(',')) if h.endswith('001')][0]
        for l in t[2:]:
            c=l.replace('"','').split(',');k=c[0]
            if not k.startswith('66'):continue
            S[k]=(int(k[:2])/1.5+int(k[4])/12+int(k[6])/120+1/240,int(k[2:4])+100+int(k[5])/8+int(k[7])/80+1/160,c[i])
    if not S:print(y,'なし');continue
    V={k:v for k,v in S.items() if v[2].isdigit() and int(v[2])}
    N={k:v for k,v in V.items() if 44.50<v[0]<44.61 and 142.50<v[1]<142.70}
    g=min(math.hypot((a[0]-b[0])*111.1,(a[1]-b[1])*79.4) for k,a in V.items() if k not in N for b in N.values())
    print(y,'人口',sum(int(v[2]) for v in N.values()),'人のいる 1 km マス',len(N),'次の人のいるマスまで',round(g,1),'km')
