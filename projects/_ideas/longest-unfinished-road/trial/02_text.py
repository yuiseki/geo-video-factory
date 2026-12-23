"""再評価の結果の PDF を文字にする。文字の入っていない PDF (画像だけ) は tesseract で読む。
再現の手順 (リポジトリの根から、01_fetch.py のあと):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -I projects/_ideas/longest-unfinished-road/trial/02_text.py
出力: tmp/.cache/longest-unfinished-road/txt/<年度>_<番号>.txt。1 行目に「TEXT」か「OCR」を書く。
"""
import csv, os, subprocess, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
C = Path(__file__).resolve().parents[4] / "tmp/.cache/longest-unfinished-road"
(C / "txt").mkdir(exist_ok=True)
os.environ["OMP_THREAD_LIMIT"] = "1"
def one(a):
    y, p, t = a
    f = C / "sai" / y / Path(p).name; o = C / "txt" / f"{y}_{f.stem.split('_', 2)[-1]}.txt"
    if not f.exists() or o.exists(): return
    s = subprocess.run(["pdftotext", "-layout", str(f), "-"], capture_output=True, text=True).stdout
    how = "TEXT"
    if len(s.strip()) < 800:
        how = "OCR"; s = ""
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["pdftoppm", "-r", "220", "-gray", "-png", "-l", "2", str(f), d + "/p"], capture_output=True)
            for g in sorted(Path(d).glob("*.png")):
                s += subprocess.run(["tesseract", str(g), "-", "-l", "jpn", "--psm", "6"], capture_output=True, text=True).stdout
    o.write_text(how + " " + t + "\n" + s)
with ThreadPoolExecutor(3) as ex: list(ex.map(one, list(csv.reader(open(C / "sai/index.csv")))))
print(len(list((C / "txt").glob("*.txt"))))
