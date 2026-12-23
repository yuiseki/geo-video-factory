"""国土交通省の「踏切道安全通行カルテ」(2026 年 3 月末の版) を、全国 9 つの地方の窓口からそろえる。

再現の手順 (リポジトリの根で、番号の順に、上限を掛けて実行する):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    uv run --no-project --with pymupdf,matplotlib,shapely,pyproj,pyarrow python <番号順のスクリプト>
  01_fetch.py    一覧の PDF と、1 か所ごとのカルテの PDF を取る (1 件ずつ、間を 0.7 秒空ける)
  02_parse.py    カルテを読み、一覧と突き合わせて crossings.csv を作る
  03_sample.py   無作為に選んだ 10 件を、原本の画像と見比べるために書き出す
  04_osm.py      OpenStreetMap の踏切と駅の位置を抜き、crossings.csv に位置を付ける
  05_compare.py  なぜ集まるかの比べ方 (条件はスクリプトの冒頭に先に書いた)
  06_maps.py     PNG を描く
出力: tmp/.cache/never-open-crossings/lists と karte
"""
import re
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[4]
CACHE = ROOT / "tmp/.cache/never-open-crossings"
LISTS, KARTE = CACHE / "lists", CACHE / "karte"

FILES = {
    "ktr.pdf": "https://www.ktr.mlit.go.jp/ktr_content/content/000951761.pdf",
    "ktr_blue.zip": "https://www.ktr.mlit.go.jp/ktr_content/content/000951779.zip",
    "ktr_n.pdf": "https://www.ktr.mlit.go.jp/ktr_content/content/000951760.pdf",
    "cbr.pdf": "https://www.cbr.mlit.go.jp/road/humikiri/pdf/karute_list.pdf",
    "cbr_blue.zip": "https://www.cbr.mlit.go.jp/road/humikiri/pdf/karute_blue_r0803.zip",
    "kkr.pdf": "https://www-2.kkr.mlit.go.jp/road/other/humikiritaisaku/or2riv000000muc3-att/karuteitiran.pdf",
    "cgr.pdf": "https://www.cgr.mlit.go.jp/chiki/doyroj/fumikiri/pdf/87karute_R8.3.pdf",
    "qsr.pdf": "https://www.qsr.mlit.go.jp/n-michi/file/89_karutefumikiriichiranhyou2026.pdf",
    "hkd2.html": "https://www.hkd.mlit.go.jp/ky/kn/tihou_seibi/slo5pa000000bf24.html",
    "thr.html": "http://www.thr.mlit.go.jp/road/fumikirianzen_new/kannaikarutefumikiri.htm",
    "hrr.html": "https://www.hrr.mlit.go.jp/road/fumikiri/fumikiri_list%202.html",
    "skr.html": "https://www.skr.mlit.go.jp/road/fumikiritaisaku/kartefumikiri_ichiran.html",
}


def get(url, path):
    if path.exists() and path.stat().st_size:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=300) as r:
            path.write_bytes(r.read())
    except Exception as e:  # 取れない物は名前を出して続ける
        print("NG", url, e, flush=True)
    time.sleep(0.7)


for name, url in FILES.items():
    get(url, LISTS / name)

for name in ("ktr", "cbr"):
    out = KARTE / name
    if not out.exists():
        out.mkdir(parents=True)
        with zipfile.ZipFile(LISTS / f"{name}_blue.zip") as z:
            for i, m in enumerate(x for x in z.infolist() if x.filename.endswith(".pdf")):
                (out / f"{i:04d}.pdf").write_bytes(z.read(m))

for name in ("kkr", "cgr", "qsr"):
    doc = pymupdf.open(LISTS / f"{name}.pdf")
    urls = list(dict.fromkeys(ln["uri"] for p in doc for ln in p.get_links() if ln.get("uri")))
    for i, u in enumerate(urls):
        get(u, KARTE / name / f"{i:04d}.pdf")
    print(name, len(urls), flush=True)

for name, page in (("hkd", "hkd2"), ("thr", "thr"), ("hrr", "hrr"), ("skr", "skr")):
    raw = (LISTS / f"{page}.html").read_bytes()
    links = re.findall(rb'href="([^"]*pdf/[^"]+\.pdf)"', raw)
    urls = list(dict.fromkeys(urllib.parse.urljoin(FILES[f"{page}.html"], x.decode()) for x in links))
    for i, u in enumerate(urls):
        get(urllib.parse.quote(u, safe=":/%()"), KARTE / name / f"{i:04d}.pdf")
    print(name, len(urls), flush=True)
print("== done ==")
