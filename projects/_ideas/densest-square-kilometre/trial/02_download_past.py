"""e-Stat 統計GIS から、過去の国勢調査のメッシュ人口を取る。

再現の手順: CACHE に置き場、PAST1KM に 2000〜2015 年の 1 km メッシュの zip の置き場 (無ければ CACHE/estat) を入れて実行する。
  1 km:  1995 T000751 (全国の第1次地域区画)
  500 m: 1995 T000752、2000 T000386、2005 T000387、2010 T000609、2015 T000847
  250 m: 2005 T000652、2010 T000649、2015 T000876 (2005 と 2010 は政令市と県庁所在市だけ)
500 m と 250 m は、大きな街を含む第1次地域区画 (2015 年は都道府県) だけ取る。1 秒に 1 件、並列にしない。
利用条件: e-Stat の利用規約。出典を書けば、複製、公開、加工、商用に使える。
"""
import os, time, urllib.request, urllib.error, pathlib
OUT = pathlib.Path(os.environ["CACHE"]) / "estat"
PAST = pathlib.Path(os.environ.get("PAST1KM", OUT))
URL = "https://www.e-stat.go.jp/gis/statmap-search/data?statsId={}&code={}&downloadType=2"
BIG = "5339 5340 5239 5235 5135 5236 5237 5030 5031 5132 6441 5740 4930 4931 3927 4129 4230 4831 5133 5238 5338 5439 5033".split()
PREF15 = "13 27 14 11 12 23 26 28 40 01 04 34".split()
def get(sid, code):
    p = OUT / sid / f"{code}.zip"; m = p.with_suffix(".missing")
    if p.exists() or m.exists(): return
    p.parent.mkdir(parents=True, exist_ok=True); time.sleep(1)
    r = urllib.request.Request(URL.format(sid, code), headers={"User-Agent": "geo-research-client/0.1"})
    try: b = urllib.request.urlopen(r, timeout=120).read()
    except urllib.error.HTTPError as e:
        if e.code != 404: raise
        b = b""
    p.write_bytes(b) if b[:2] == b"PK" else m.write_text("no zip")
if __name__ == "__main__":
    for c in sorted(q.stem for q in (PAST / "2000").glob("*.zip")): get("T000751", c)
    for s in ("T000752", "T000386", "T000387", "T000609", "T000652", "T000649"):
        for c in BIG: get(s, c)
    for s in ("T000847", "T000876"):
        for c in PREF15: get(s, c)
    print("== done ==")
