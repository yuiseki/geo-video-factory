"""箇所表と再評価の結果を、1 行 1 事業の CSV にする。
再現の手順 (リポジトリの根から、02_text.py のあと): python3 -I projects/_ideas/longest-unfinished-road/trial/03_parse.py
出力: tmp/.cache/longest-unfinished-road/budget.csv (令和 8 年度の直轄の改築)、cards.csv (再評価の結果、全年度)
"""
import csv, re, subprocess, unicodedata
from pathlib import Path
C = Path(__file__).resolve().parents[4] / "tmp/.cache/longest-unfinished-road"
N = lambda s: unicodedata.normalize("NFKC", s)
rows = []
for f in sorted((C / "yosan").glob("*_11*k.pdf")):
    s = N(subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True).stdout)
    pref = re.search(r"都道府県名:(\S+)", s).group(1)
    for l in s.splitlines():
        m = re.match(r"\s*改築\s+(国道\d+号)?\s*(.*?)\s+([\d,]+)(\s+\S.*)?$", l)
        if m:
            p = re.split(r"\s{2,}|(?<=[市町村区])\s", m[2].strip(), maxsplit=1)
            rows.append([pref, m[1] or "", p[0] if len(p) > 1 else "", p[-1].strip(), int(m[3].replace(",", "")), (m[4] or "").strip()])
        elif re.match(r"\s*改築", l): print("読めない行", f.name, l)
with open(C / "budget.csv", "w", newline="") as o:
    w = csv.writer(o); w.writerow("pref,route,place,name,budget_mil,note".split(",")); w.writerows(rows)
print("箇所表の改築", len(rows), "行", len({(r[1], r[3]) for r in rows}), "事業")
ERA = {"S": 1925, "H": 1988, "R": 2018, "昭和": 1925, "平成": 1988, "令和": 2018}
Y = r"(昭和|平成|令和|[SHR])(\d{1,2}|元)年?"
def ys(s): return [ERA[a] + (1 if b == "元" else int(b)) for a, b in re.findall(Y, s)]
out = []
for f in sorted((C / "txt").glob("*.txt")):
    t = N(f.read_text()); how, title = t.split("\n", 1)[0].split(" ", 1); b = t.split("\n", 1)[1]
    q = re.sub(r"[ \t|]+", "", b)                       # 空白を詰めた本文
    top = q.split("費用対効果")[0].split("事業の効果等")[0]
    m = re.search(r"((?:(?:昭和|平成|令和|[SHR])(?:\d{1,2}|元)年?度?[~、,・]*)+)(?:\([^)]*\))?事業化", top) or re.search(r"((?:(?:昭和|平成|令和|[SHR])(?:\d{1,2}|元)年度?[、,・]*)+)(?:に)?事業化", q)
    start = min(ys(m[1])) if m else ""
    g = lambda p, d=top: (re.search(p, d) or [None, ""])[1]
    kms = re.findall(r"([\d.,]+)km", top)
    ut = g(r"([\d,.]+)億円"); pr = g(r"事業進捗率\D{0,40}?約?([\d.]+)%"); op = g(r"供用済延長\D{0,60}?([\d.]+)km")
    sec = lambda a, z: (re.search(a + r".*?\n(.*?)" + z, q, re.S) or [None, ""])[1].strip()
    prog = sec("事業の進捗状況、?残事業", "事業の進捗が"); why = sec("事業の進捗が順調でない理由", "施設の構造")
    out.append([f.stem, how, title, start, kms[0] if kms else "", ut, pr, op, top.replace("\n", "/")[-420:], prog.replace("\n", ""), why.replace("\n", "")])
with open(C / "cards.csv", "w", newline="") as o:
    w = csv.writer(o); w.writerow("id,how,title,start,km,cost,progress,open_km,top,prog,why".split(",")); w.writerows(out)
print("再評価", len(out), "年度なし", sum(not r[3] for r in out))
