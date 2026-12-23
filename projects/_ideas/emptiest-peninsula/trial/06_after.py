"""結果を見てから足した確かめ (あと付けの分析なので、事前の仮説とは分けて書く)。
使い方: python3 06_after.py
"""
import pandas as pd
from pathlib import Path
from scipy.stats import spearmanr
O=Path(__file__).resolve().parent/'out';f=pd.read_csv(O/'factors.csv').set_index('name');r=pd.read_csv(O/'rank1920.csv').set_index('name')
f=f.join(r[['dens1920','x']],how='inner');print(len(f))
for a,b in(('dens1920','h_city'),('x','h_city'),('dens','h_city')):
    s=spearmanr(f[a],f[b]);print(a,b,round(s.statistic,2),round(s.pvalue,5))
print('海から 2 km に、土地の割合より多く住む',(f.coast2_pop>f.coast2_land).sum(),'そうでない',f[f.coast2_pop<=f.coast2_land][['coast2_pop','coast2_land']].round(2).to_dict('index'),'中央値',round(f.coast2_pop.median(),2),round(f.coast2_land.median(),2))
hi=f[f.h_city<=1];lo=f[f.h_city>1];print('1 時間以内',list(hi.index),hi.dens.min(),(hi.x<1).sum(),'その他',len(lo),lo.dens.max(),(lo.x<1).sum())
print('5 等分のどれかがいちばん多い所',f[['d1','d2','d3','d4','d5']].idxmax(axis=1).value_counts().to_dict());print(f.loc[f.x<1,'stations'].eq(0).sum(),f.stations.eq(0).sum())
