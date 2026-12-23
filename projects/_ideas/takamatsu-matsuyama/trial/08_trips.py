"""四国 4 県の人が、泊まりや日帰りの遠出でどの県へ向かうか。全国幹線旅客純流動調査 2015 年 (居住地から旅行先、人/日)。
再現: e-Stat の statInfId=000040193109 (平日) を wd.xls、000040193110 (休日) を junryudo.bin として
tmp/.cache/takamatsu-matsuyama/estat/ に置き、リポジトリの根で python3 08_trips.py (pandas と xlrd が要る)"""
import pandas as pd
for f, n in (("wd.xls", "平日"), ("junryudo.bin", "休日")):
    d = pd.read_excel("tmp/.cache/takamatsu-matsuyama/estat/" + f, sheet_name="代_全機関_全目的", header=None)
    H = d.iloc[8].astype(str).tolist(); print("##", n, d.iloc[1, 0], d.iloc[4, 1])
    for p in ("徳島", "香川", "愛媛", "高知"):
        r = d[d[1].astype(str).str.strip() == p].iloc[0]
        v = sorted([(int(r[j]), H[j]) for j in range(2, len(H)) if isinstance(r[j], (int, float)) and r[j] == r[j]], reverse=True)[:9]; print(p, v)
