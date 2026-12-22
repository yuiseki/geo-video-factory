"""写真、浮世絵、いらすとやを取り、描画機へ送りやすい大きさにして tmp/.cache/shrine-names/ に置く。

一覧と出典は assets.json (写真は CC0、パブリックドメイン、CC BY だけ)。原本は共有の写真置き場 (tmp/.cache/photos/) に残る。
作者とライセンスは Wikimedia Commons の API の値を assets.json の値と突き合わせ、違えば止める。

使い方: python3 fetch_assets.py
"""
from __future__ import annotations

import html
import io
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
from photos import photo_store  # noqa: E402

CACHE = REPO / "tmp" / ".cache" / "shrine-names"
UA = {"User-Agent": "Mozilla/5.0 (compatible; geo-video-factory)"}
MAX_W = 2600
Image.MAX_IMAGE_PIXELS = None


def get(url: str) -> bytes:
    for wait in (20, 60, 120, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or not wait:
                raise
            time.sleep(wait)
    raise AssertionError


def commons_info(title: str) -> dict:
    q = {"action": "query", "format": "json", "titles": "File:" + title, "prop": "imageinfo", "iiprop": "url|extmetadata"}
    page = next(iter(json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(q)))["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    m = ii["extmetadata"]
    artist = html.unescape(re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", ""))).strip()
    return {"source": "wikimedia_commons", "title": "File:" + title, "original_url": ii["url"], "landing_url": ii["descriptionurl"],
            "creator": artist, "license": m["LicenseShortName"]["value"], "license_url": m.get("LicenseUrl", {}).get("value", "")}


def main() -> None:
    doc = json.loads((HERE / "assets.json").read_text(encoding="utf-8"))
    (CACHE / "photos").mkdir(parents=True, exist_ok=True)
    (CACHE / "irasutoya").mkdir(exist_ok=True)
    for row in doc["photos"]:
        out = CACHE / "photos" / f"{row['key']}.jpg"
        if out.exists():
            continue
        ref = "commons:" + row["title"].replace(" ", "_")
        src = photo_store.path(ref)
        if src is None:
            info = commons_info(row["title"])
            assert re.match(r"CC0|Public domain|CC BY \d", info["license"]), (row["title"], info["license"])
            assert info["license"] == row["license"], (row["title"], info["license"])
            time.sleep(3)
            photo_store.put(info, get(info["original_url"]))
            src = photo_store.path(ref)
            print(row["key"], "|", info["creator"], "|", info["license"], flush=True)
            time.sleep(5)
        im = Image.open(src).convert("RGB")
        im.thumbnail((MAX_W, MAX_W), Image.LANCZOS)
        im.save(out, quality=93)
    for row in doc["irasutoya"]:
        out = CACHE / "irasutoya" / f"{row['key']}.png"
        if not out.exists():
            Image.open(io.BytesIO(get(row["url"].replace("/s72-c/", "/s800/")))).convert("RGBA").save(out)
            time.sleep(1)
    print("ok")


if __name__ == "__main__":
    main()
