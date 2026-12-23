"""名古屋から草津までの線路の長さを、関ケ原回り (東海道線) と、柘植回り (関西線と草津線) で比べる。

再現の手順: リポジトリの根で systemd-run (01 と同じ上限) python3 <このファイル>
国土数値情報 鉄道 (N02-25、CC BY 4.0) の線の端点をつなぎ、いちばん短い道のりを求める。
"""
import geopandas as gpd
import networkx as nx

D = "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/"
TM = "+proj=tmerc +lat_0=35 +lon_0=137.5 +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m"
ln = gpd.read_file(D + "N02-25_RailroadSection.geojson"); st = gpd.read_file(D + "N02-25_Station.geojson")


def dist(lines, stops):
    G = nx.Graph()
    q = ln[ln.N02_003.isin(lines) & (ln.N02_002 != "1")]
    L = q.to_crs(TM).length
    for geo, l in zip(q.geometry, L):
        a, b = geo.coords[0], geo.coords[-1]
        a, b = (tuple(round(v, 5) for v in p[:2]) for p in (a, b))
        if a != b and (not G.has_edge(a, b) or G[a][b]["w"] > l):
            G.add_edge(a, b, w=l)
    # 切れ目 60 m 以内をつなぐ
    N = list(G); S = gpd.GeoSeries(gpd.points_from_xy([n[0] for n in N], [n[1] for n in N]), crs=4326).to_crs(TM)
    i, j = S.sindex.query(S.buffer(60))
    for a, b in zip(i, j):
        if a < b and not G.has_edge(N[a], N[b]):
            G.add_edge(N[a], N[b], w=S[a].distance(S[b]))
    out = []
    for a, b in zip(stops, stops[1:]):
        def nd(n):
            c = st[(st.N02_005 == n) & st.N02_003.isin(lines) & (st.N02_002 != "1")].to_crs(TM).geometry.iloc[0].centroid
            return N[S.distance(c).idxmin()]
        out.append(nx.shortest_path_length(G, nd(a), nd(b), weight="w") / 1000)
    return [round(x, 1) for x in out], round(sum(out), 1)


print("東海道線 名古屋〜草津〜京都", dist(["東海道線"], ["名古屋", "草津", "京都"]))
print("関西線と草津線 名古屋〜桑名〜亀山〜柘植〜草津", dist(["関西線", "草津線"], ["名古屋", "桑名", "亀山", "柘植", "草津"]))
print("東海道線 国府津〜沼津", dist(["東海道線"], ["国府津", "沼津"]), "御殿場線", dist(["御殿場線"], ["国府津", "沼津"]))
