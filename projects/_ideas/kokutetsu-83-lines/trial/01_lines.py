"""83 線の一覧 (research/lines.csv) を作り、国の合計と突き合わせる。

再現: リポジトリの根で python3 projects/_ideas/kokutetsu-83-lines/trial/01_lines.py
入力: tmp/.cache/kokutetsu-83-lines/src/w_toku.json.txt
  (ウィキペディア日本語版「特定地方交通線」の本文。MediaWiki の API の action=parse、prop=wikitext で 2026-12-23 に取得、CC BY-SA)
  路線ごとの区間、キロ、輸送密度、廃止日は二次資料。次別と転換先別の本数とキロの合計だけを国土交通省の資料
  (資料３ 参考資料 001464075.pdf の 2 ページ) と照合する。
"""
import csv, re
from pathlib import Path

H = Path(__file__).resolve().parents[1]
C = H.parents[2] / "tmp/.cache/kokutetsu-83-lines"
t = (C / "src/w_toku.json.txt").read_text()
t = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", t, flags=re.S).replace("&nbsp;", " ")
t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)
# 鉄道で引き継いだあとに廃止された 7 線 (国の資料の「うち 7 路線 302.9 km」)。廃止日は最後の区間が消えた日
DEAD = {"黒石線": "1998-04-01", "大畑線": "2001-04-01", "能登線": "2005-04-01", "池北線": "2006-04-21",
        "神岡線": "2006-12-01", "三木線": "2008-04-01", "高千穂線": "2008-12-28"}
RAIL = set("久慈線 宮古線 盛線 神岡線 樽見線 黒石線 北条線 三木線 大畑線 矢島線 明知線 甘木線 高森線 丸森線 角館線 信楽線 若桜線 木原線 "
           "阿仁合線 越美南線 二俣線 伊勢線 池北線 会津線 真岡線 足尾線 岩日線 松浦線 高千穂線 "
           "長井線 岡多線 能登線 宮津線 中村線 伊田線 糸田線 田川線 湯前線".split())
out = []
for n in (1, 2, 3):
    body = re.search(rf"=== 第{n}次廃止対象路線 ===(.*?)\n\|\}}", t, re.S)[1]
    body = body[body.index("{|"):]
    cur = None
    for row in body.split("\n|-"):
        names = [re.sub(r".*\|", "", x).strip() for x in re.findall(r"^!(.*)$", row, re.M)]
        names = [x for x in names if x.endswith("線")]
        kms = [float(x) for x in re.findall(r"\|\s*([\d.]+) km", row)]
        if not kms:
            continue
        sec = re.search(r"^\|(?:rowspan=\"\d+\"\|)?([^|\n]+ - [^|\n]+?)(?:<br.*)?$", row, re.M)
        den = re.search(r"([\d,]+)人/日", row)
        day = re.search(r"\|(\d{4})年(\d+)月(\d+)日", row)
        if names:
            cur = dict(name=names[-1], phase=n, section=sec[1].strip() if sec else "", km=0.0,
                       density=int(den[1].replace(",", "")) if den else None,
                       converted="%04d-%02d-%02d" % tuple(map(int, day.groups())) if day else "")
            out.append(cur)
        elif sec:
            cur["section"] += "、" + sec[1].strip()
        cur["km"] = round(cur["km"] + sum(kms), 1)
        pf = re.search(r"\|(北海道|\S+?[県府](?:<br ?/>\S+?[県府])*)\s*$", row, re.M)
        if pf and "pref" not in cur:
            cur["pref"] = re.sub(r"<br ?/>", "・", pf[1])
for r in out:
    a = r["name"]
    r["to"] = "鉄道" if a in RAIL else "バス"
    r["closed_later"] = DEAD.get(a, "")
    r["now"] = "バスに転換" if a not in RAIL else "鉄道の後に廃止" if a in DEAD else "全線で運休中" if a == "木原線" else "列車が走る"
if __name__ == "__main__":
    assert len(out) == 83 and {r["name"] for r in out if r["to"] == "鉄道"} == RAIL
    for n, to, k, km in [(1, "鉄道", 18, 327.2), (1, "バス", 22, 401.9), (2, "鉄道", 11, 670.6), (2, "バス", 20, 1418.6),
                         (3, "鉄道", 9, 312.9), (3, "バス", 3, 26.0)]:
        s = [r for r in out if r["phase"] == n and r["to"] == to]
        print(f"第{n}次 {to}: {len(s)} 線 {sum(r['km'] for r in s):.1f} km (国の資料 {k} 線 {km} km)")
    print("鉄道の後に廃止:", len(DEAD), round(sum(r["km"] for r in out if r["closed_later"]), 1), "km (国の資料 7 路線 302.9 km)")
    with open(H / "research/lines.csv", "w", newline="") as f:
        w = csv.DictWriter(f, "phase name pref section km density converted to closed_later now".split(), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
