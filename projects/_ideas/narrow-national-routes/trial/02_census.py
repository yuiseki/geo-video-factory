"""令和3年度 全国道路・街路交通情勢調査の箇所別基本表から、狭い国道の区間を取り出す。
使い方: python3 -I 02_census.py CENSUS_DIR OUT.csv
  CENSUS_DIR: kasyo01.csv から kasyo47.csv (国土交通省 道路局 census/r3/data/csv/)
狭い区間の決め方: 区間の代表の断面の車線数が 1、または車道の幅が 5.5 m 未満。
長さは 2 通り出す。
  whole: 狭い区間の全長 (代表の断面だけで区間の全部を狭いとみなす、粗い値)
  share: 区間の長さ x (100 - 5.5 m 以上に改良済みの割合) (区間の中の狭い所と、5.5 m 以上だが未改良の所の合計)"""
import csv,sys,glob,os
f=lambda x:float(x) if x.strip() else None
out=[];tot=0;n=0
for p in sorted(glob.glob(os.path.join(sys.argv[1],'kasyo[0-9][0-9].csv'))):
    pref=int(os.path.basename(p)[5:7])
    with open(p,encoding='cp932',errors='replace') as h:
        r=csv.reader(h);next(r)
        for x in r:
            if x[3] not in('3',):continue
            n+=1;L=f(x[23]) or 0;tot+=L
            out.append(dict(pref=pref,kid=x[0],ref=int(x[4]),old=x[16],mgr=x[17],muni=x[18],km=L,desig=x[25],
              t24=x[61],t12=x[58],kairyo=x[110],k55=x[111],road_w=x[112],w=x[114],lanes=x[122],bus=x[133],vmax=x[140],side=x[143],weather=x[148],
              name_a=x[9],name_b=x[14],v_up=x[89],v_dn=x[96]))
with open(sys.argv[2],'w',newline='') as h:
    w=csv.DictWriter(h,out[0]);w.writeheader();w.writerows(out)
print('一般国道の区間',n,'km',round(tot,1))
