"""e-Stat の大きな Excel を先頭から流し読みし、見出しの行と、指定した地域名を含む行だけを TSV に書く。
使い方: python3 03_xlsx_filter.py <入力 xlsx> <出力 tsv> <見出しの行数> <正規表現>  (openpyxl が要る)"""
import re, sys, openpyxl
src, dst, head, pat = sys.argv[1], sys.argv[2], int(sys.argv[3]), re.compile(sys.argv[4])
ws = openpyxl.load_workbook(src, read_only=True, data_only=True).worksheets[0]
with open(dst, "w") as f:
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        c = ["" if x is None else str(x).replace("\n", " ") for x in r]
        if i < head or any(pat.search(x) for x in c[:12]):
            f.write("\t".join(c) + "\n")
