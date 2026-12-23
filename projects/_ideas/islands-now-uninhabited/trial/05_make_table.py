"""無人になった島の一覧 research/islands.csv を作る。島ごとの年・人口・理由・出典は、下の表に手で書いた物が正本。

使い方 (リポジトリの根で):
  uv run --no-project --with 'numpy<2' --with pandas --with pyarrow --with shapely --with scipy \
    python -I projects/_ideas/islands-now-uninhabited/trial/05_make_table.py <bridged_cache> <cache_dir> <出力 CSV>
入力: <bridged_cache>/islands.parquet、<cache_dir>/terrain.parquet (02 の出力)。terrain に無い島があれば 02 をこの CSV つきで回してから、もう一度回す
"""
import io
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shapely
from scipy.spatial import cKDTree

BR, CACHE, OUT = map(Path, sys.argv[1:4])
SRC = {
    "su": "https://komazawa-u.repo.nii.ac.jp/records/2004619",
    "he": "https://din.or.jp/~heyaneko/0mujintou.html",
    "uu": "https://uub.jp/prf/island1.html",
    "ha5": "https://www.city.hagi.lg.jp/hagihaku/hikidashi/shima/html/005.htm",
    "ha6": "https://www.city.hagi.lg.jp/hagihaku/hikidashi/shima/html/006.htm",
    "e977": "https://www.i-manabi.jp/system/regionals/regionals/ecode:1/5/view/977",
    "e4789": "https://www.i-manabi.jp/system/regionals/regionals/ecode:2/33/view/4789",
    "e8430": "https://www.i-manabi.jp/system/regionals/regionals/ecode:2/67/view/8430",
}
W = "https://ja.wikipedia.org/wiki/"
N = "https://nihonshima.net/"
# 名前;県;市町村;poly;区分;無人になった年(から);(まで);いちばん多い人口;その年;理由;確かさ;出典
# 理由: 集団=皆で決めて移った 会社=会社や鉱山の仕事が無くなった 開拓=戦後の入植をやめた 買収=会社や行政が島を買った 噴火 少しずつ=数を減らして最後の人が離れた 不明
T = f"""
八丈小島;東京都;八丈町;53837;count;1969;1969;513;;集団;公的;https://kokkai.ndl.go.jp/txt/119304773X01020170516/18
高島;島根県;益田市;22064;count;1975;1975;125;1960;集団;公的;https://www.mlit.go.jp/common/001293394.pdf
鶴島;岡山県;備前市;34115;count;1990;1990;9;1960;少しずつ;二次;{N}sima3/okayama/turusima.html
釜島;岡山県;倉敷市;32298;count;1974;1980;76;1955;少しずつ;二次;{N}sima3/okayama/kamasima.html
竪場島;岡山県;倉敷市;32317;count;1996;2000;2;1995;少しずつ;二次;{W}水島諸島
曽島;岡山県;備前市;33489;count;1953;1953;;;不明;二次;{W}曽島
黒島;岡山県;瀬戸内市;32941;count;2018;2018;30;1970;少しずつ;二次;{SRC['uu']}
黄島;岡山県;瀬戸内市;33193;count;2016;2020;1;2015;少しずつ;二次;{SRC['uu']}
宇治島;広島県;福山市;32006;count;1963;1967;41;;開拓;二次;{SRC['he']}
加島;広島県;尾道市;30424;count;1997;1997;50;1945;少しずつ;二次;{W}加島_(広島県)
臼島;広島県;大崎上島町;27894;count;1969;1969;46;;不明;二次;{SRC['he']}
佐組島;広島県;大崎上島町;28013;count;1971;1971;25;;不明;二次;{SRC['he']}
船島;広島県;大崎上島町;27944;count;1971;1971;50;;開拓;二次;{SRC['he']}
上黒島;広島県;呉市;26992;count;1976;1976;43;1955;買収;二次;{N}sima3/hirosima/shimokamagari.html
三子島;広島県;呉市;26130;count;1956;1956;;;開拓;二次;{SRC['he']}
横島;広島県;呉市;25971;count;1970;1970;130;;開拓;二次;{SRC['he']}
大黒神島;広島県;江田島市;25536;count;1987;1987;;;少しずつ;二次;{SRC['he']}
大奈佐美島;広島県;江田島市;25307;count;1970;1970;;;買収;二次;{N}sima3/hirosima/nasabijima.html
峠島;広島県;広島市;25831;count;1991;1995;;;開拓;二次;{W}峠島
猪子島;広島県;大竹市;25030;count;2016;2020;1;2015;少しずつ;二次;{SRC['uu']}
立島;山口県;周防大島町;24997;count;1985;1985;71;;少しずつ;論文;{SRC['su']}
大水無瀬島;山口県;周防大島町;25502;count;1962;1962;130;;不明;二次;{SRC['he']}
巌流島;山口県;下関市;18005;count;1973;1973;;;少しずつ;二次;{W}巌流島
羽島;山口県;萩市;20363;count;1971;1971;115;;集団;公的;{SRC['ha5']}
肥島;山口県;萩市;20366;count;1966;1968;38;;少しずつ;公的;{SRC['ha6']}
尾島;山口県;萩市;20151;count;1972;1972;103;1955;集団;公的;{SRC['ha6']}
柏島;香川県;直島町;32569;count;1961;1970;10;;不明;二次;{N}sima3/kagawa/naoshima_fukin.html
寺島;香川県;直島町;32496;count;1955;1965;10;;開拓;二次;{SRC['he']}
家島;香川県;直島町;32558;count;1996;2000;30;;少しずつ;二次;{SRC['he']}
京の上臈島;香川県;直島町;32525;count;1946;1960;7;;開拓;二次;{SRC['he']}
喜兵衛島;香川県;直島町;32498;count;1965;1975;;;不明;二次;{SRC['he']}
牛ヶ首島;香川県;直島町;32488;count;1995;2000;;;少しずつ;二次;{N}sima3/kagawa/ushigakubijima.html
股島;香川県;観音寺市;31977;count;1962;1962;17;;開拓;二次;{N}sima3/kagawa/marugamijima.html
豊島;愛媛県;上島町;30538;count;2006;2010;180;;少しずつ;二次;{SRC['he']}
四阪島 (家ノ島と美濃島);愛媛県;今治市;29922;count;1986;1987;5217;1917;会社;公的;{SRC['e977']}
明神島;愛媛県;今治市;29981;count;1970;1970;44;1960;会社;公的;{SRC['e4789']}
梶島;愛媛県;新居浜市;29779;count;1974;1974;;;会社;二次;{N}sima3/ehime/shisakajima.html
平市島;愛媛県;今治市;29407;count;1965;1965;1;1965;少しずつ;二次;{N}sima3/ehime/hikijima.html
由利島;愛媛県;松山市;26171;count;1965;1965;75;1955;少しずつ;二次;{SRC['he']}
御五神島;愛媛県;宇和島市;25040;count;1968;1968;65;1960;開拓;公的;{SRC['e8430']}
遠戸島;愛媛県;宇和島市;25346;count;1965;1965;;;開拓;二次;{N}sima3/ehime/tojima.html
箆野島;徳島県;美波町;35541;count;1960;1960;;;少しずつ;二次;{W}箆野島
前島;徳島県;阿南市;37117;count;;;;;不明;二次;{W}前島_(徳島県)
野々島;徳島県;阿南市;36392;count;1965;1986;;;少しずつ;二次;{W}野々島_(徳島県)
勝島;福岡県;宗像市;16368;count;1961;1961;;;少しずつ;二次;{N}sima4/fukuoka/katusima.html
藪路木島;長崎県;小値賀町;4737;count;1972;1972;173;1960;少しずつ;論文;{SRC['su']}
宇々島;長崎県;小値賀町;4854;count;1964;1972;;;少しずつ;二次;{N}sima4/nagasaki/odikaohshima.html
折島;長崎県;新上五島町;4794;count;1971;1976;244;1955;集団;論文;{SRC['su']}
荒島;長崎県;新上五島町;4912;count;1959;1959;12;1959;集団;論文;{SRC['su']}
葛島;長崎県;五島市;4126;count;1973;1973;278;;集団;公的;https://goto.nagasaki-tabinet.com/junrei/60473
姫島;長崎県;五島市;3237;count;1965;1965;300;;集団;論文;{SRC['su']}
ツブラ島;長崎県;五島市;4391;count;1955;1960;118;1949;少しずつ;二次;{W}ツブラ島
端島;長崎県;長崎市;10162;count;1974;1974;5300;;会社;公的;https://kokkai.ndl.go.jp/txt/119204773X00320161208/41
妻ヶ島;長崎県;壱岐市;10433;count;2002;2002;;;少しずつ;二次;{N}sima4/nagasaki/tumagasima.html
名烏島;長崎県;壱岐市;9849;count;1977;1977;3;;開拓;二次;{SRC['he']}
頭切島;長崎県;対馬市;;count;1971;1971;4;;開拓;二次;{SRC['he']}
横島;長崎県;平戸市;8727;count;1981;1981;;;少しずつ;二次;{W}横島_(長崎県平戸市)
赤島;長崎県;佐世保市;8511;count;1961;2000;18;1960;不明;二次;{N}sima4/nagasaki/akashima.html
高島;長崎県;西海市;11240;count;1961;2000;7;1960;不明;二次;{N}sima4/nagasaki/takasimaseihi.html
田島;長崎県;西海市;11164;count;1961;2000;15;1960;不明;二次;{N}sima4/nagasaki/takasimaseihi.html
前ノ島;長崎県;西海市;10185;count;2011;2015;11;1995;少しずつ;二次;{N}sima4/nagasaki/takeshima.html
和田島;熊本県;上天草市;16330;count;1967;1967;5;;不明;二次;{SRC['he']}
瀬島;熊本県;上天草市;16171;count;1978;1978;15;;開拓;二次;{SRC['he']}
大築島;熊本県;八代市;16447;count;1961;1961;250;;会社;二次;{W}大築島
楠森島;熊本県;上天草市;15780;count;1970;1970;13;;不明;二次;{SRC['he']}
竹島;熊本県;天草市;15878;count;1966;1974;22;;少しずつ;二次;{W}竹島_(熊本県)
産島;熊本県;天草市;14106;count;1962;1962;3;;不明;二次;{SRC['he']}
戸島;熊本県;天草市;13719;count;1958;1958;12;1955;集団;論文;{SRC['su']}
法ヶ島;熊本県;天草市;13661;count;1955;1957;4;1955;不明;二次;{N}sima4/kumamoto/ushibuka_mujin.html
大島;熊本県;天草市;12319;count;1974;1974;389;1955;集団;論文;{SRC['su']}
彦島;大分県;佐伯市;22494;count;1970;1970;;;不明;二次;{W}彦島_(大分県)
津久見島;大分県;臼杵市;22206;count;2001;2005;3;1995;少しずつ;二次;{N}sima4/ooita/tukumishima.html
知林ヶ島;鹿児島県;指宿市;17164;count;1960;1969;;;買収;二次;{W}知林ヶ島
臥蛇島;鹿児島県;十島村;8329;count;1970;1970;82;;集団;公的;http://tokara.jp/resource/pdf/sonsei.pdf
硫黄鳥島;沖縄県;久米島町;2368;count;1959;1959;;;噴火;公的;https://kokkai.ndl.go.jp/txt/118003895X00520120315/136
具志川島;沖縄県;伊是名村;1775;count;1970;1970;24;;少しずつ;論文;{SRC['su']}
内離島;沖縄県;竹富町;50;count;1982;1982;;;会社;二次;{N}sima4/okinawa/sotopanari.html
外離島;沖縄県;竹富町;49;count;2011;2015;1;2010;少しずつ;二次;{SRC['uu']}
前島;沖縄県;渡嘉敷村;1363;border;1962;1962;;;集団;公的;https://okimu.jp/sp/museum/column/1741315421
比岐島;愛媛県;今治市;29418;border;2016;2020;70;;少しずつ;二次;{SRC['uu']}
大島;宮崎県;日南市;20595;border;2016;2020;;;少しずつ;二次;{SRC['uu']}
黒髪島;山口県;周南市;21589;border;2001;2015;;;少しずつ;二次;{SRC['uu']}
黒島;長崎県;五島市;;y2025;2021;2025;;;少しずつ;公的;https://www.e-stat.go.jp/
馬毛島;鹿児島県;西之表市;17567;y2025;1980;1980;528;1959;開拓;公的;https://www.e-stat.go.jp/
オーハ島;沖縄県;久米島町;917;y2025;2021;2025;;;不明;公的;https://www.e-stat.go.jp/
箕島;長崎県;大村市;;joined;1971;1971;66;1971;買収;公的;https://kokkai.ndl.go.jp/txt/107314149X00219741015/2
羽佐島;香川県;坂出市;32279;joined;;;;;不明;二次;{W}羽佐島
大黒島;北海道;厚岸町;71311;season;;;47;1960;不明;二次;{N}sima/hokkaido/daikokutou.html
ユルリ島;北海道;根室市;71883;season;;;;;不明;二次;{W}ユルリ島
多徳島;三重県;志摩市;45979;staff;1990;1999;;;不明;二次;{W}多徳島
百貫島;愛媛県;上島町;30945;staff;1962;1962;5;;不明;二次;{SRC['he']}
高島;大分県;大分市;22717;staff;1953;1953;;;不明;二次;{W}高島_(大分県)
大島;徳島県;牟岐町;34949;staff;1958;1958;;;不明;二次;{N}sima3/tokusima/oosima.html
ナガンヌ島;沖縄県;渡嘉敷村;1404;staff;2016;2020;2;2015;不明;二次;{SRC['uu']}
中ノ島;和歌山県;那智勝浦町;41788;staff;2016;2020;20;2015;不明;二次;{SRC['uu']}
"""
C = "name pref muni poly status year_from year_to max_pop max_pop_year reason grade source".split()
e = pd.read_csv(io.StringIO(T.strip()), sep=";", names=C)
for c in ("poly", "year_from", "year_to", "max_pop", "max_pop_year"):
    e[c] = e[c].astype("Int64")
al = pd.read_parquet(BR / "islands.parquet", columns=["wkb", "lon", "lat", "area_km2"])


def pts(i):
    return shapely.get_coordinates(shapely.segmentize(shapely.boundary(shapely.from_wkb(al.wkb[i])), 60))


tm, tb = (cKDTree(np.vstack([pts(i) for i in s])) for s in (al.area_km2.nlargest(5).index, al.index[al.area_km2 >= 20]))
n = al.loc[e.poly.dropna().astype(int), ["lon", "lat", "area_km2"]].rename_axis("poly").reset_index()
k = np.cos(np.radians(n.lat.to_numpy())) / 1000
n["big_km"] = [tb.query(pts(i))[0].min() for i in n.poly] * k
n["main_km"] = [tm.query(pts(i))[0].min() for i in n.poly] * k
t = pd.read_parquet(CACHE / "terrain.parquet")[["poly", "top_m"]]
e = e.merge(n, on="poly", how="left").merge(t, on="poly", how="left")
assert not e.poly.dropna().duplicated().any(), "同じ面を 2 度書いた"
e = e.round({"lon": 4, "lat": 4, "area_km2": 3, "big_km": 1, "main_km": 1, "top_m": 0})
e.to_csv(OUT, index=False)
g = e[e.status == "count"]
print(e.status.value_counts().to_string(), "\n面が無い:", g[g.poly.isna()].name.tolist(), "高さが無い:", g[g.top_m.isna()].name.tolist())
print(g.pref.value_counts().to_string(), "\n", g.reason.value_counts().to_string(), "\n", g.grade.value_counts().to_string())
d = (g.year_to // 10 * 10)
print(d.value_counts(dropna=False).sort_index().to_string())
