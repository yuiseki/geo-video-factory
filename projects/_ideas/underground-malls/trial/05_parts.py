"""東京都の地下街の中身 (駐車場、地下道、店舗) の割合と、街ごとの通達の前の広さ。

手順:
  python3 trial/05_parts.py <東京都の地下街の一覧の CSV (h-jiko_02.csv、文字コードは cp932)>
"""
import csv, sys, pathlib, collections
H = pathlib.Path(__file__).parent
R = list(csv.reader(open(sys.argv[1], encoding="cp932"))); h = R[0]
D = [r for r in R[1:] if len(r) > 10 and r[0]]
f = lambda x: int(x.replace(",", "") or 0)
T, P, W, S = (sum(f(r[i]) for r in D) for i in (6, 7, 8, 9))
print("行", len(D), "延べ", T, "駐車場", P, round(P / T, 3), "地下道", W, round(W / T, 3), "店舗", S, round(S / T, 3), "駐車場は店舗の", round(P / S, 2), "倍")
print("駐車場のある地下街", sum(f(r[7]) > 0 for r in D))
C = collections.Counter(); 
for r in csv.DictReader(open(H / "malls.csv", encoding="utf8")):
    if r["open_ym"] < "1973-08": C[r["city"]] += int(r["area_m2"])
print("通達より前に開いた地下街の今の広さ", C.most_common(6))
old = 53300 - 18100
print("天神 1平方メートルあたり 既設", round(1600000 / old, 2), "万円 延伸", round(2180000 / 18100, 2), "万円 比", round((2180000 / 18100) / (1600000 / old), 2))
