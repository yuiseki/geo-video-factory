"""手元の OSM から道を抜き、平らな配列にする。キャッシュのフォルダ (tmp/.cache/vanished-racecourses) の中で実行する。

再現の手順 (実データを読む処理は、すべて systemd-run の MemoryMax=5G で囲む)
1. osmium tags-filter <japan-260831.osm.pbf> w/highway -o osm/hw.osm.pbf
2. python3 01_ways.py            osmium (pyosmium) が入った python3 で。osm/c.f64 と osm/m.i64 ができる
3. python3 02_arcs.py <キャッシュ>        日本中の丸い弧を探す (約 7 分)
4. python3 03_match_known.py <キャッシュ>  既知の跡の走路の形と、いまの道の一致率
5. python3 04a_poi.py              駅、役所、川、海岸線を poi.json にする (冒頭に osmium の命令)
6. python3 04_location.py <キャッシュ>     立地を対照の点と比べる
7. python3 05_arc_pairs.py <キャッシュ>    弧の対で跡を拾えるか
8. python3 06_confirm_and_maps.py <キャッシュ> <企画のフォルダ>   目で確かめた一覧と図
既知の跡の位置 (sites.json) は個人サイト「競馬場跡地マイマップ」の地図の点と線から作った。走路の線は公開しない。
"""
import osmium,array
EX={'steps','proposed','construction','platform','raceway','bus_stop','corridor','elevator','rest_area','services','motorway','motorway_link','trunk_link'}
KL=['residential','unclassified','service','tertiary','secondary','primary','trunk','living_street','pedestrian','footway','path','track','cycleway','road']
fc=open('osm/c.f64','wb');fm=open('osm/m.i64','wb')
class H(osmium.SimpleHandler):
    n=0;off=0
    def way(s,w):
        h=w.tags.get('highway')
        if not h or h in EX: return
        try:
            a=array.array('d')
            for n in w.nodes: a.append(n.lon);a.append(n.lat)
        except osmium.InvalidLocationError: return
        a.tofile(fc)
        array.array('q',[w.id,KL.index(h) if h in KL else 13,s.off,len(a)//2,w.nodes[0].ref,w.nodes[-1].ref,(w.tags.get('junction')=='roundabout')+2*(('bridge' in w.tags) or ('tunnel' in w.tags))]).tofile(fm)
        s.off+=len(a)//2;s.n+=1
h=H();h.apply_file('osm/hw.osm.pbf',locations=True,idx='sparse_file_array,osm/idx.tmp');print(h.n,h.off)
