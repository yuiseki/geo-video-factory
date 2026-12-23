"""組織令などの表の行のうち、市の名と複数の県の管轄が並ぶものを抜き出す。再現の手順は 01_fetch_laws.py の冒頭。
出力: trial/out/office_rows.tsv (法令、行の文字)"""
import json, re, xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
L = ROOT / "tmp/.cache/takamatsu-matsuyama/laws"
OUT = Path(__file__).resolve().parent / "out"; OUT.mkdir(exist_ok=True)
titles = json.loads((L / "titles.json").read_text())
def rows(root):
    """rowspan で省かれた欄を補いながら、表を 1 行ずつ返す"""
    for t in root.iter("Table"):
        carry = {}
        for r in t.iter("TableRow"):
            cells, col = [], 0
            cols = list(r.iter("TableColumn"))
            while cols or col in carry:
                if col in carry:
                    txt, n = carry[col]; cells.append(txt)
                    if n > 1: carry[col] = (txt, n - 1)
                    else: del carry[col]
                else:
                    c = cols.pop(0); txt = "".join(c.itertext()).replace("\n", "").strip()
                    txt = re.sub(r"\s+", "", txt); cells.append(txt)
                    n = int(c.get("rowspan", 1))
                    if n > 1: carry[col] = (txt, n - 1)
                col += 1
            yield cells
with open(OUT / "office_rows.tsv", "w") as f:
    for i, t in titles.items():
        p = L / f"{i}.xml"
        if not p.exists(): continue
        for c in rows(ET.parse(p).getroot()):
            s = "\t".join(c)
            if re.search(r"市|区", s) and len(s) < 700:
                f.write(f"{t}\t{s}\n")
