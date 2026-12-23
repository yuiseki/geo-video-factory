"""本編の写真とイラストを取り、body/assets/ に置き、出典を body/credits.json に書く。

写真は共有の置き場 (packages/pipeline/photos/photo_store.py) に原本を一度だけ置き、body/assets/ には
幅 2200 px までに縮めた写しを置く。使うのは CC0、パブリックドメイン、CC BY だけで、ほかは止める。
いらすとやは 1 作品 20 点まで。tmp/.cache/irasutoya/ にある元の絵を写す。

Usage (母艦で):
    python3 projects/2026/12/15/joya-no-kane/body/fetch_materials.py
"""
from __future__ import annotations

import html
import io
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
from photos import photo_store  # noqa: E402

UA = {"User-Agent": "geo-video-factory/1.0"}
# 置く名前: (Wikimedia Commons のファイル名、使う章と場面)
PHOTOS = {
    "nihonbashi_snow": ("東都名所. , 日本橋雪中 - 広重画Nihonbashi Secchū - Hiroshige-ga - btv1b105267708.jpg", "第1章と第9章 江戸の町"),
    "zojoji_newyear": ("New Year 2009 at Zojoji 18.jpg", "第9章 チャンネル登録の呼びかけ"),
    "joya_kumagaya": ("Shōgan-ji temple, Kumagaya - Dec 31, 2023.jpg", "第4章 大みそかの寺"),
    "joya_mitsutera": ("New Year's Eve Bell at Mitsutera Mido-Suji.jpg", "第9章 視聴者への問いかけ"),
    "chionin_monks": ("Rinkacho, Higashiyama Ward, Kyoto, Kyoto Prefecture 605-0062, Japan - panoramio (2).jpg", "第5章 知恩院の除夜の鐘"),
    "chionin_1890": ("Grote klok in de Chion-in tempel in Kyoto, Japan, RP-F-2003-147-88.jpg", "第5章 知恩院の大鐘"),
    "haibutsu_burn": ("Haibutsu kishaku in the Meiji.jpg", "第6章 廃仏毀釈"),
    "haibutsu_bell": ("Nagane Tanaka Haibutsu Kishaku.jpg", "第6章 廃仏毀釈"),
    "toyosu": ("Toyosu mansions.jpg", "第7章 豊洲"),
    "toyosu_wide": ("Toyosu IMG 5517.jpg", "第7章 豊洲"),
    "bell_tokyo": ("Anyo-ji bell tower 2025-08-03.jpg", "第1章 東京の寺の鐘楼"),
}
# Commons の日付が撮影日や刊行年でない物。根拠は調べた記録にある
DATES = {
    "haibutsu_burn": "1873〜74年（明治6〜7年）刊『開化乃入口』の挿絵。Commons の 1884 は合わない",
    "joya_mitsutera": "撮影日は不明。Commons の 2024-08-17 は投稿の時刻",
}
IRASUTOYA = ["joyanokane", "joyanokane_obousan", "job_obousan", "edojidai_man", "edojidai_woman",
             "house_souon", "radio", "radio_happy_man", "kotatsu_couple", "window_nijumado_snow",
             "toshikoshi_soba_family", "meiwaku_bike_souon_night"]


def get(url: str) -> bytes:
    for k in range(6):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            time.sleep(60 * (k + 1))
    raise RuntimeError(f"throttled: {url}")


def plain(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def allowed(lic: str) -> bool:
    if re.search(r"\b(SA|NC|ND)\b|GFDL", lic):
        return False
    return bool(re.match(r"(CC0|Public domain|PD\b|No restrictions|CC BY \d)", lic, re.I))


def main() -> None:
    assets = HERE / "assets"
    assets.mkdir(exist_ok=True)
    credits = {"photos": [], "irasutoya": {"source": "https://www.irasutoya.com/", "note": "いらすとやの規約の範囲 (1 作品 20 点まで)",
                                            "files": [f"{n}.png" for n in IRASUTOYA]}}
    for name, (title, scene) in PHOTOS.items():
        q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": "File:" + title, "prop": "imageinfo",
                                    "iiprop": "url|extmetadata|size", "iiurlwidth": 1920})
        page = next(iter(json.loads(get("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"].values()))
        info = page["imageinfo"][0]
        if info["width"] <= 1920:       # 原寸でなく、Commons が作り置きしている幅で取る
            q2 = q.replace("iiurlwidth=1920", f"iiurlwidth={max(w for w in (330, 500, 960, 1280) if w < info['width'])}")
            info = {**info, "thumburl": next(iter(json.loads(get("https://commons.wikimedia.org/w/api.php?" + q2))["query"]["pages"].values()))["imageinfo"][0]["thumburl"]}
        m = info["extmetadata"]
        lic = m["LicenseShortName"]["value"]
        if not allowed(lic):
            raise SystemExit(f"{title}: licence {lic!r} is not CC0 / PD / CC BY")
        row = {"source": "wikimedia_commons", "title": page["title"], "original_url": info["url"].split("?")[0],
               "landing_url": info["descriptionurl"], "license": lic, "license_url": m.get("LicenseUrl", {}).get("value", ""),
               "creator": plain(m.get("Artist", {}).get("value", "")), "date": DATES.get(name) or plain(m.get("DateTimeOriginal", {}).get("value", ""))}
        ref = photo_store.photo_ref(row)
        if photo_store.path(ref) is None:
            photo_store.put(row, get(info["thumburl"].split("?")[0]))
            time.sleep(20)
        with Image.open(photo_store.path(ref)) as im:
            im = im.convert("RGB")
            im.thumbnail((2200, 2200), Image.LANCZOS)
            im.save(assets / f"{name}.jpg", quality=93)
        credits["photos"].append({"file": f"{name}.jpg", "scene": scene, "photo": ref, **{k: row[k] for k in (
            "title", "creator", "license", "license_url", "landing_url", "date")}, "changes": "切り抜き、縮小、明るさの調整"})
        (HERE / "credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(name, lic, "|", row["creator"][:50], im.size, flush=True)
    for n in IRASUTOYA:
        shutil.copyfile(REPO / "tmp" / ".cache" / "irasutoya" / f"{n}.png", assets / f"{n}.png")
    (HERE / "credits.json").write_text(json.dumps(credits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("== done ==")


if __name__ == "__main__":
    main()
