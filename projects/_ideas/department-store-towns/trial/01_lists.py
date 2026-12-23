"""日本百貨店協会の会員の店の一覧を、年ごとに「いまの市町村」へ直して数える。
手順 (キャッシュの場所を C とする。ダウンロードは 5 秒以上あけて 1 件ずつ):
 1. いまの一覧: https://www.depart.or.jp/member/files/list_jp.pdf (2026年9月1日現在) を C/web/list_jp.pdf に置く。
 2. 昔の一覧: Internet Archive にある http://www.depart.or.jp/shoplist/area7/jpn_lst.html の保存版 (1997〜2003年) を
    C/web/lists/<保存の時刻>.html に、list_jp.pdf の保存版 (2019〜2026年) を C/web/lists/<保存の時刻>.pdf に置く。
 3. python3 01_lists.py C MUNI   (MUNI は 00 で作った市区町村の表。arcade-shopping-streets の muni.parquet)
昔の一覧は、住所の頭の数文字だけが注記にある。はみ出した誤りは FIX で直す (根拠は research/findings.md)。
本社だけの行 (HQ) と、同じ店の 2 つ目の行は数えない。
出力: out/stores.csv (時点、店、いまの市町村)、out/counts.csv (時点ごとの店と街の数)"""
import re,subprocess,sys,glob
from pathlib import Path
import pandas as pd
C=Path(sys.argv[1]);O=Path(__file__).parent/'out'
M=pd.read_parquet(sys.argv[2],columns=['pref','city','name','population'])
PREF=M.drop_duplicates('city').set_index('city').pref.to_dict();PREF.update({'東京23区':'東京都','府中市':'東京都'})
W23={x for x in M[M.pref=='東京都'].name if x.endswith('区')}
HQ={'02_31','03_111','04_27','03_64'}
FIX={'03_105':'小松市','03_107':'芦屋市','04_16':'瑞穂市','04_22':'松阪市','05_53':'名張市','02_28':'会津若松市','02_07':'五所川原市'}
NOW={'浦和市':'さいたま市','大宮市':'さいたま市','大曲市':'大仙市','徳山市':'周南市','清水市':'静岡市','松坂市':'松阪市','和歌市':'和歌山市'}
TOKYO={'武蔵':'武蔵野市','立川':'立川市','町田':'町田市','多摩':'多摩市','府中':'府中市','八王':'八王子市'}
def city(c):
    if c.startswith('東京都'): return TOKYO.get(c[3:5],'東京23区')
    m=re.match(r'(四日市市|廿日市市|.+?市)',c);x=m[1] if m else ''
    return NOW.get(x,x)
full={}
for f in glob.glob(str(C/'web/shop97/area7_jpn_all_*.html')):   # 店ごとのページ (1997年6月) に番地までの住所がある
    t=open(f,'rb').read().decode('cp932','replace');t=re.sub(r'(?s)<!--.*?-->|<[^>]+>','\n',t)
    m=re.search(r'\n\s*((?:北海道|東京都|京都府|大阪府|[^\s〒]{2,3}県)?[^\s〒（）]{1,8}?[市区郡][^\s]{2,40})',t)
    if m: full[re.search(r'all_(\d+_\d+)',f)[1]]=re.sub(r'電話.*','',m[1])
def html(f):
    b=open(f,'rb').read();s=max((b.decode(e,'replace') for e in('euc_jp','cp932')),key=lambda x:x.count('百貨店'));c='';o=[]
    for m in re.finditer(r'<!--\s*(.*?)\s*-->|<A\s+HREF="?jpn_all/(\d+_\d+)\.html"?[^>]*>(.*?)</A>',s,flags=re.I|re.S):
        if m[2]:
            k=m[2]
            if k in HQ: continue
            r=(k,re.sub(r'<[^>]+>|\s','',m[3]),FIX.get(k) or city(c),full.get(k,c))
            if any(y[1:3]==r[1:3] for y in o): continue   # 近鉄百貨店生駒店が 2 行ある版がある
            o.append(r)
        elif '■' in m[1]: c=re.sub('[■～〜~\\s]','',m[1])[:40]
    return o
def pdf(f):
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout;o=[]
    for l in t.splitlines():
        m=re.match(r'\s{0,3}(\d+)\s+(?:\d+\s+)?(\S.*?)\s*〒\s*([\d-]+)\s+(.+?)\s{2,}',l+'   ')
        if not m or '会社住所' in l: continue
        a=re.sub(r'^(北海道|東京都|京都府|大阪府|.{2,3}県)','',re.sub(r'\s','',m[4]))
        w=re.match(r'(.+?区)',a)
        if w and w[1] in W23: x='東京23区'
        else:
            q=re.match(r'(四日市市|廿日市市|.+?市)',a);q=q[1] if q and (a.startswith('郡山市') or '郡' not in a[:6]) else re.sub(r'^.+?郡','',re.match(r'(.+?[町村])',a)[1]);x=NOW.get(q,q)
        o.append(('',' '.join(re.split(r'\s{2,}',m[2].strip())),x,a))
    return o,(re.findall(r'全国\s*(\d+)社\s*(\d+)店舗\s*（([^）]+)）',t) or [('','','')])[0]
rows=[];cnt=[]
def add(d,L,src,note):
    for k,n,c,a in L:
        if c not in PREF: print('市町村が合わない',d,k,n,c)
        rows.append((d,k,n,c,PREF.get(c,''),a))
    cs={x[2] for x in L};cnt.append((d,len(L),len(cs),len({PREF.get(c) for c in cs}),src,note))
if (C/'web/shop97/area7_jpn_lst.html').exists(): add('1997-06-30',html(C/'web/shop97/area7_jpn_lst.html'),'archive','途中までの一覧')
for f in sorted(glob.glob(str(C/'web/lists/*.html'))):
    t=Path(f).stem;add(f'{t[:4]}-{t[4:6]}-{t[6:8]}',html(f),'archive','')
for f in sorted(glob.glob(str(C/'web/lists/*.pdf')))+[str(C/'web/list_jp.pdf')]:
    L,n=pdf(f);t=Path(f).stem;d=f'{t[:4]}-{t[4:6]}-{t[6:8]}' if t[0]=='2' else '2026-09-01'
    add(d,L,'archive' if t[0]=='2' else 'depart.or.jp',f'協会の表の合計 {n[0]}社 {n[1]}店 {n[2]}')
S=pd.DataFrame(rows,columns=['date','id','store','machi','pref','addr']);S.to_csv(O/'stores.csv',index=False)
K=pd.DataFrame(cnt,columns=['date','stores','machi','prefs','source','note']);K.to_csv(O/'counts.csv',index=False);print(K.to_string(index=False))
