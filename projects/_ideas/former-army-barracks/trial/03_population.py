"""兵営が来た街と来なかった街の、1903 年から 1918 年の現住人口の増え方を並べる。条件は research/findings.md に先に書いた。

再現の手順
1. ウィキペディア日本語版「国勢調査以前の日本の人口統計」の wikitext を tmp/.cache/meiji-big-cities/wp_pre.txt に置く (CC BY-SA。値を読むだけ)。
2. リポジトリの根で
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/former-army-barracks/trial/03_population.py
値は二次資料。因果は言えない。
"""
import re
from pathlib import Path
import pandas as pd
src = Path("tmp/.cache/meiji-big-cities/wp_pre.txt").read_text().split("\n")[894:2089]
PRE = {1893: 4, 1898: 9, 1903: 10, 1908: 11, 1913: 13, 1918: 15, 1920: 16}


def clean(s):
    s = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    return re.sub(r"'''*|align=\"?\w+\"?\|?|style=(\"[^\"]*\"|[^|]*)\|", "", s).strip()


rows = []
for r in "\n".join(src).split("\n|-")[1:]:
    c = [clean(x) for x in r.strip().lstrip("|").split("||")]
    if len(c) < 20:
        continue
    d = {"name": c[0], "pref": c[2]}
    for y, i in PRE.items():
        v = c[3 + i].replace(",", "")
        d[y] = int(v) if v.isdigit() else None
    rows.append(d)
d = pd.DataFrame(rows)
short = d.name.str.replace(r"^.*?郡(?!山町|山市)", "", regex=True).str.replace(r"[市区町村].*$", "", regex=True)
d["short"] = short
CAME = "甲府 若松 岐阜 久居 篠山 和歌山 都城 奈良 岡山 松江 佐賀 高田 宇都宮 浜松 水戸 徳島 大分".split()
BEFORE = ("東京 仙台 山形 名古屋 津 大阪 広島 松山 山口 熊本 鹿児島 青森 弘前 秋田 金沢 鯖江 富山 姫路 鳥取 福知山 丸亀 善通寺 高知 "
          "小倉 福岡 新発田 村松 松本 高崎 豊橋 静岡 大津 敦賀 京都 福山 浜田 大村 久留米 佐倉").split()
NAVY = "横須賀 呉 佐世保 舞鶴 新舞鶴".split()
CAP = ("甲府 岐阜 和歌山 奈良 岡山 松江 佐賀 宇都宮 水戸 徳島 大分 盛岡 福島 前橋 浦和 千葉 横浜 新潟 福井 長野 神戸 高松 長崎 宮崎 那覇 津").split()
HOKKAIDO = "札幌 小樽 岩内 函館 江差 旭川 室蘭 釧路".split()
u = d[d[1903].between(15000, 99999) & d[1918].notna() & ~d.short.isin(HOKKAIDO) & ~d.name.str.endswith("村")].copy()
u["g"] = u.short.map(lambda s: "来た" if s in CAME else "前から" if s in BEFORE else "軍港" if s in NAVY else "来ない")
# 若松は福岡県にもある
u.loc[(u.short == "若松") & (u.pref != "福島県"), "g"] = "来ない"
u["up"] = u[1918] / u[1903] - 1
u["up13"] = u[1913] / u[1903] - 1
u["before"] = u[1903] / u[1893] - 1
print(u.groupby("g")[["before", "up13", "up"]].agg(["count", "median"]).round(3).to_string())
k = u[u.short.isin(CAP)]
print("県庁の街だけ\n", k.groupby("g")[["before", "up13", "up"]].agg(["count", "median"]).round(3).to_string())
print(u[u.g == "来た"][["name", "pref", 1893, 1903, 1908, 1913, 1918, "before", "up"]].sort_values("up").round(3).to_string())
print(k[k.g == "来ない"][["name", "pref", 1893, 1903, 1918, "before", "up"]].round(3).to_string())
print("来た街で条件に入らない物:", [c for c in CAME if c not in set(u[u.g == "来た"].short)])
print(u[u.g == "来ない"].name.tolist())
