"""道路統計年報 2025 (2024-03-31 現在) の表19、20、21、27 から、車道の幅 5.5 m 未満の国道の長さを出す。
使い方: python3 -I 01_tables.py STATS_DIR OUT_DIR
  STATS_DIR: d_genkyou19.xlsx、20、21、d_genkyou27.xlsm (国土交通省 ir-data/tokei-nen/2025/xlsx/)
5.5 m 未満 = 改良済の 5.5 m 未満 + 未改良の 3.5〜5.5 m + 未改良の 3.5 m 未満。
未改良でも 5.5 m 以上の道 (305 km) は入れない。
年報の都道府県の行は政令指定都市を含まない。市の行 (4 桁の番号の先頭 2 桁が都道府県) を足して都道府県の値にする。
路線の世代は番号で分ける (新しい番号が付いた年)。古い番号の路線が後から延びた分は分けられない。"""
import openpyxl,sys,os,csv,re
S,O=sys.argv[1:3]
def cohort(n):
    if n<=40 or 101<=n<=244:return '1953'
    if n<=57 or 245<=n<=271:return '1956-1963'
    if 272<=n<=328:return '1970'
    if n==58 or 329<=n<=332:return '1972'
    if n<=390:return '1975'
    if n<=449:return '1982'
    return '1993'
def cells(r,o):return [(x or 0)/1000 if isinstance(x,(int,float)) else 0 for x in r[o:o+17]]
def nar(v):return v[5]+v[8]+v[9]   # v[0]=実延長 ... v[5]=改良<5.5 v[7]=未改良>=5.5 v[8]=3.5-5.5 v[9]=<3.5 v[10]=交通不能 v[15]=簡易 v[16]=未舗装
K=['km','imp_lt55','unimp_ge55','unimp_35_55','unimp_lt35','impass','unpaved','narrow']
def rec(v):return dict(zip(K,[round(x,3) for x in (v[0],v[5],v[7],v[8],v[9],v[10],v[16],nar(v))]))
out=[]
for t in (19,20,21):
    for r in openpyxl.load_workbook(f'{S}/d_genkyou{t}.xlsx',data_only=True).active.iter_rows(values_only=True):
        n=re.sub(r'\s','',str(r[0] or ''))
        if not isinstance(r[1],(int,float)):continue
        if n=='合計':out.append(dict(table=t,code=0,name=n,**rec(cells(r,1))));continue
        m=re.match(r'(\d\d)(\d\d)?(\D+)$',n)
        if not m:continue
        v=rec(cells(r,1))
        if m[2]:
            x=next(x for x in out if x['table']==t and x['code']==int(m[1]))
            for k in K:x[k]=round(x[k]+v[k],3)
        else:out.append(dict(table=t,code=int(m[1]),name=m[3],**v))
    a=[x for x in out if x['table']==t]
    assert abs(sum(x['narrow'] for x in a if x['code'])-sum(x['narrow'] for x in a if not x['code']))<.1
with open(f'{O}/prefectures.csv','w',newline='') as h:w=csv.DictWriter(h,out[0]);w.writeheader();w.writerows(out)
R=[];P=[]
for r in openpyxl.load_workbook(f'{S}/d_genkyou27.xlsm',data_only=True).active.iter_rows(values_only=True):
    m=re.fullmatch(r'(\d+)号',re.sub(r'\s','',str(r[1] or '')))
    if m and isinstance(r[2],(int,float)):
        cur=int(m[1]);R.append(dict(ref=cur,cohort=cohort(cur),**rec(cells(r,2))))
    elif isinstance(r[2],(int,float)) and re.fullmatch(r'\d{1,4}',str(r[0] or '').strip()):
        c=str(r[0]).strip();c=int(c)//100 if int(c)>47 else int(c);v=rec(cells(r,2))
        x=next((x for x in P if x['ref']==cur and x['pref']==c),None)
        if x:
            for k in K:x[k]=round(x[k]+v[k],3)
        else:P.append(dict(ref=cur,pref=c,**v))
for f,x in (('routes',R),('route_pref',P)):
    with open(f'{O}/{f}.csv','w',newline='') as h:w=csv.DictWriter(h,x[0]);w.writeheader();w.writerows(x)
print('路線',len(R),'狭い合計',round(sum(x['narrow'] for x in R),1),'狭い所がある路線',sum(x['narrow']>0 for x in R),'1 km 以上',sum(x['narrow']>=1 for x in R))
print('路線と県の合計',round(sum(x['narrow'] for x in P),1))
