"""credits.json の素材を tmp/.cache/hakone-ekiden-terrain/img/ に取る。すでにあるものは取らない。

いらすとやの画像の URL は、記事のページの og:image から引く。Commons は Special:FilePath の 1920 px 版。
"""
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
IMG = REPO / "tmp/.cache/hakone-ekiden-terrain/img"


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; material-fetch/1.0)"}), timeout=60) as r:
        return r.read()


def main():
    IMG.mkdir(parents=True, exist_ok=True)
    for c in json.loads((HERE / "credits.json").read_text(encoding="utf-8")):
        if "file" not in c:      # 地図のデータは出典の記録だけ
            continue
        p = IMG / c["file"]
        if p.exists():
            continue
        if "irasutoya" in c["source"]:
            page = get(c["source"]).decode("utf-8", "replace")
            m = re.search(r'https://blogger\.googleusercontent\.com/[^"\']+?/' + re.escape(c["original"]), page)
            u = re.sub(r"/s\d+(-c)?/", "/s800/", m[0]) if "/s" in m[0] else m[0]
        else:
            u = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(c["original"]) + "?width=1920"
        p.write_bytes(get(u))
        print("fetched", c["file"], p.stat().st_size)
        time.sleep(3)


if __name__ == "__main__":
    main()
