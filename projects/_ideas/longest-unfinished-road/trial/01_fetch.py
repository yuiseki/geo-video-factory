"""国土交通省の道路 IR サイトから、再評価の一覧と評価結果の PDF、令和 8 年度の箇所表を 1 件ずつ落とす。
再現の手順 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -I projects/_ideas/longest-unfinished-road/trial/01_fetch.py
出力: tmp/.cache/longest-unfinished-road/{sai,yosan}/ と sai/index.csv。並列にせず、1 件ごとに 0.4 秒休む。途中で止めても続きから落とす。
"""
import csv, html, re, time, urllib.request
from pathlib import Path
C = Path(__file__).resolve().parents[4] / "tmp/.cache/longest-unfinished-road"
B = "https://www.mlit.go.jp/road/ir/"
def get(u, f):
    f.parent.mkdir(parents=True, exist_ok=True)
    if f.exists() and f.stat().st_size: return f.read_bytes()
    try:
        d = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (research)"}), timeout=60).read()
    except Exception as e:
        print("NG", u, e, flush=True); return b""
    f.write_bytes(d); time.sleep(0.4); return d
txt = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", s))).strip()
for n in range(1, 48):
    h = get(f"{B}ir-yosan/r8yhai/yh_{n:02d}.html", C / f"yosan/{n:02d}.html").decode("utf8", "ignore")
    for p in re.findall(r'href="([^"]*\.pdf)"', h):
        get(urllib.request.urljoin(f"{B}ir-yosan/r8yhai/", p) if hasattr(urllib.request, "urljoin") else f"{B}ir-yosan/r8yhai/{p}", C / f"yosan/{n:02d}_{Path(p).name}")
print("yosan done", flush=True)
out = []
for y in ("r7", "r6", "r5", "r4", "r3", "r2", "r1", "30"):
    h = get(f"{B}ir-hyouka/{y}sai.html", C / f"sai/{y}.html").decode("utf8", "ignore")
    for r in re.findall(r"<tr.*?</tr>", h, re.S):
        a = [x for x in re.findall(r'href="([^"]*\.pdf)"', r) if not x.endswith("b.pdf")]
        if a: out.append([y, a[0], re.sub(r" 評価結果.*", "", txt(r))])
with open(C / "sai/index.csv", "w", newline="") as f: csv.writer(f).writerows(out)
print(len(out), flush=True)
for y, p, t in out:
    if y in ("r1", "30") and "整備局" not in t and "開発局" not in t and "事務局" not in t: continue
    get(p if p.startswith("http") else f"{B}ir-hyouka/{p}", C / "sai" / y / Path(p).name)
print("done", flush=True)
