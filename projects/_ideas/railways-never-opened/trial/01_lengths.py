"""開業しなかった線の長さを足す。入力 lines.csv (出典は research/findings.md)
使い方: python3 projects/_ideas/railways-never-opened/trial/01_lengths.py
"""
import csv,collections,pathlib
rows=list(csv.DictReader(open(pathlib.Path(__file__).parent/'lines.csv',encoding='utf-8')))
t=collections.defaultdict(lambda:[0,0,0])
for r in rows:
    a=t[r['group']];a[0]+=1;a[1]+=float(r['base_km']);a[2]+=float(r['worked_km'])
for k,v in t.items(): print(k,v[0],'線','土台',round(v[1],1),'km 工事区間',round(v[2],1),'km')
m=[r for r in rows if r['group']=='本線']
print('本線のうち二次資料だけ 土台',round(sum(float(r['base_km']) for r in m if r['grade']=='二次'),1),'km')
hk=[r for r in m if r['name'] in('美幸線','名羽線','興浜線','白糠線','芦別線')]
print('北海道 土台',round(sum(float(r['base_km']) for r in hk),1),'km')
