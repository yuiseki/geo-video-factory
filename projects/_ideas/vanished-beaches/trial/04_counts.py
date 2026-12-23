"""全国の海水浴場の数と、海水浴に行った人の数。数え方の違う物は線をつながない。リポジトリの根で実行する。"""
from pathlib import Path
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from matplotlib import font_manager as fm
R=Path(__file__).resolve().parents[4]; H=Path(__file__).resolve().parents[1]
ft=R/'tmp/.cache/fonts/ShipporiAntiqueB1-Regular.ttf'; fm.fontManager.addfont(ft); plt.rcParams['font.family']=fm.FontProperties(fname=ft).get_name()
S=[('府県の回答 (内務省 1922)',{1921:228},'#666666'),('観光施設便覧の名簿',{1956:273,1959:367,1961:399,1966:572},'#8a5a00'),('国の海水浴台帳',{1984:1269},'#6b3fa0'),('環境庁の調査 5 万人以上の所だけ',{1973:314,1974:400,1975:460,1984:400,1985:446,1996:361},'#7fb3d5'),('環境省の調査 対象を広げたあと',{1997:810,1998:839,1999:854,2001:849,2004:761,2010:855,2013:832,2019:819,2022:756,2023:777,2024:759,2025:744,2026:731},'#1f6fb2'),('日本観光振興協会 (開設の数)',{1993:1379,2016:1111,2020:1082,2024:969,2025:966},'#d7263d')]
LAB={'府県の回答 (内務省 1922)':(1919,290,'left'),'観光施設便覧の名簿':(1948,650,'left'),'国の海水浴台帳':(1983,1310,'right'),'環境庁の調査 5 万人以上の所だけ':(1967,240,'left'),'環境省の調査 対象を広げたあと':(1999,650,'left'),'日本観光振興協会 (開設の数)':(1997,1420,'left')}
f=plt.figure(figsize=(16,9),dpi=110,facecolor='#f7f4ec'); a=f.add_axes([.06,.13,.90,.70],facecolor='#f7f4ec')
for n,d,c in S:
    a.plot(list(d),list(d.values()),'-o',color=c,lw=3,ms=8); x,y,h=LAB[n]; a.text(x,y,n,color=c,fontsize=16,ha=h)
for n,k in((S[1],(1956,1966)),(S[3],(1996,)),(S[4],(1997,2010,2026)),(S[5],(1993,2025)),(S[0],(1921,)),(S[2],(1984,))):
    for y in k: a.annotate(f'{n[1][y]:,}',(y,n[1][y]),xytext=(0,-24) if n[1][y] in(731,966,228,1269,273) else (28,-4) if y in(1966,1996) else (-26,-4) if y==1997 else (-10,12),textcoords='offset points',ha='center',fontsize=14,color=n[2])
a.axvspan(1958,1966,color='#f3b8a8',alpha=.45,lw=0); a.text(1962,980,'東京湾と大阪湾で\n海水浴場が\n次々に終わった頃',ha='center',fontsize=14,color='#a03020')
a.set_xlim(1917,2030); a.set_ylim(0,1550); a.grid(axis='y',color='#ddd6c6'); [a.spines[s].set_visible(False) for s in('top','right','left')]; a.tick_params(labelsize=14)
f.text(.06,.92,'日本の海水浴場の数',fontsize=30); f.text(.06,.865,'数え方が違うので、線と線はつながない。環境省の数は湖と川を含む',fontsize=16)
f.text(.06,.03,'出典: 内務省衛生局 1922、観光施設便覧 (国立国会図書館)、国土数値情報 海水浴台帳 (国土交通省)、環境省 令和 8 年度水浴場水質調査、環境庁 1997 年 3 月 28 日発表、日本観光振興協会 (共同通信、朝日新聞、読売新聞の報道)',fontsize=10.5)
f.savefig(H/'trial/out/counts.png')
