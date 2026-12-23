"""厚生労働省「食品衛生申請等システム」の営業許可・届出のオープンデータを、自治体ごとの CSV で取る。
手順: python3 trial/02_permits_download.py <データ置き場>   (直列。1 本ごとに 2 秒待つ。permits/ に置く)
利用条件: 公共データ利用規約 1.0 (PDL1.0)。出典を書く。自治体が公開に同意した店だけが載る。
"""
import sys,re,time,urllib.request,pathlib
out=pathlib.Path(sys.argv[1])/"permits"; out.mkdir(parents=True,exist_ok=True)
B="https://i2fas.mhlw.go.jp/faspub/"
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}),timeout=120).read()
h=get(B+"IO_S010303.do?_errCheck=false&_searched=false&method=a_menu_o01Action&_timezoneOffset=-540").decode("utf8")
(out/"_list.html").write_text(h)
print(re.findall(r"\d{4}年\d{2}月末現在",h)[:1])
codes=sorted(set(re.findall(r'id="[^"]*?(\d{5})"',h))); print(len(codes),codes[:5])
for c in codes:
    p=out/f"{c}.csv"
    if p.exists() and p.stat().st_size>100: continue
    try: p.write_bytes(get(B+f"page/opendatadownload.jsp?param={c}_food_business_all.csv"))
    except Exception as e: print("NG",c,e)
    time.sleep(2)
print("== done ==",len(list(out.glob("*.csv"))),sum(p.stat().st_size for p in out.glob("*.csv"))/1e6,"MB")
