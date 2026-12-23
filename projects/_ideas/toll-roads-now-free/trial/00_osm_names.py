"""OSM の道路の名前から、名前 -> [緯度, 経度, 種別, 路線番号] の辞書を作る。
手順 (リポジトリの根から。実データを読む所は systemd-run でメモリと CPU に上限を掛ける):
  cd tmp/.cache/toll-roads-now-free
  osmium tags-filter 日本の抽出.osm.pbf w/highway -o roads.osm.pbf
  osmium export roads.osm.pbf -f geojsonseq -x print_record_separator=false -o roads.jsonl   (名前のある線だけ残す)
  python3 ../../../projects/_ideas/toll-roads-now-free/trial/00_osm_names.py
出典: © OpenStreetMap contributors (ODbL)"""
import json,collections,csv,re
idx=collections.defaultdict(list)
K=('name','alt_name','old_name','official_name','loc_name','short_name','tunnel:name','bridge:name','name:ja','description')
for l in open('roads.jsonl'):
    d=json.loads(l);p=d['properties'];c=d['geometry']['coordinates'];m=c[len(c)//2]
    for k in K:
        for v in re.split('[;；/（）()]',p.get(k) or ''):
            v=v.strip()
            if v: idx[v].append((m[1],m[0],p.get('highway'),p.get('ref')))
json.dump(idx,open('wp/osmnames.json','w'),ensure_ascii=False)
print(len(idx))
