"""Take the photos the chapters use from Wikimedia Commons, after checking each one's licence again.

    python3 fetch_photos.py

PICKS names each photo by its Commons file name, with the slot (research/photo-slots.md) and the caption. For each:
the file page's extmetadata must say CC0, public domain or CC BY (no SA, NC or ND); the picture, 1920 px wide at most,
goes into the shared photo store (packages/pipeline/photos/photo_store.py) and a copy into assets/photos/ (not in git);
research/photos.json keeps the licence, author, URL and the credit line the shots print.
"""
import html
import json
import re
import shutil
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))
from photos import photo_store  # noqa: E402

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "geo-video-research/0.1"}

# (slot, Commons file name, caption on screen)
PICKS = [
    ("1a", "Shibuya's_Ginza_line_seen_from_Hikarie_2.jpg", "渋谷ヒカリエから見た、銀座線の渋谷駅"),
    ("1a", "Under_the_Ginza_platform_in_Shibuya.jpg", "道路の上を渡る、銀座線のホーム"),
    ("1b", "旧東急東横線渋谷駅_-_panoramio_(1).jpg", "ビルの壁から出てくる銀座線 (2013年まで)"),
    ("2a", "Tokyo-Metro_Series17000-17192_Shibuya-STA.jpg", "地下5階の副都心線のホーム"),
    ("2b", "Tokyu_Shibuya_Station_2009_(3990415088).jpg", "地上にあったころの東横線の渋谷駅 (2009年)"),
    ("2c", "JR_Shibuya_Station_from_platform_3_2022_July_12_04-44PM.jpeg", "山手線の隣に並んだ、埼京線のホーム"),
    ("3a", "Terminus_of_Inokashira_line_in_Shibuya_2.jpg", "京王井の頭線の渋谷駅"),
    ("3b", "渋谷駅上空のひばり号.png", "昭和27年の渋谷駅前 (路面電車、バス、空中ケーブル)"),
    ("4a", "Shibuya_station_redevelopment,_July_2026_(48965).jpg", "国道246号の上を覆う首都高速"),
    ("4b", "Shibuya_station_renewal,_April_2025_(42580).jpg", "国道246号の上に、通路と首都高速が重なる"),
    ("4c", "Shuto_Expressway_Route3,_Shibuya_bridge.jpg", "首都高速3号渋谷線"),
    ("5a", "Miyamasu-Zaka-Shibuya-01.jpg", "宮益坂"),
    ("5b", "Maruyama-cho_Shibuya.jpg", "道玄坂の裏の円山町の石段"),
    ("5d", "Views_from_Shibuya_Stream_3.jpg", "道路の上を渡る歩行者デッキ"),
    ("6a", "Shibuya_River_and_Shibuya_Stream.jpg", "渋谷川"),
    ("6c", "Shibuya_River_at_high_level_during_typhoon.jpg", "台風で水かさの増した渋谷川"),
    ("7a", "Shibuya_station_redevelopment_2024.jpg", "工事の続く渋谷駅 (2024年)"),
    ("7a", "Views_from_Shibuya_Stream_2.jpg", "工事の続く渋谷駅の東口"),
    ("7b", "Tokyo_Metro_Giniza_Line_Shibuya_Station_Miyamasuzaka_District_Gate_(temporary_gate).jpeg", "仮設の改札 (2016年)"),
    ("8a", "Shibuyastation-1920s-front.jpg", "大正のころの渋谷駅"),
]

CREATOR = {"Unknown author": "作者不明"}


def allowed(licence: str) -> bool:
    s = licence.lower()
    if re.search(r"\b(sa|nc|nd)\b|gfdl|fair use", s):
        return False
    return s.startswith(("cc0", "public domain", "pd", "cc by"))


def get(url, params=None, tries=5):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def info(name):
    q = json.loads(get(API, {"action": "query", "format": "json", "titles": f"File:{name}", "prop": "imageinfo",
                             "iiprop": "url|extmetadata|size", "iiurlwidth": 1920}))
    page = next(iter(q["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    meta = {k: v.get("value", "") for k, v in ii["extmetadata"].items()}
    def plain(s):
        s = re.sub(r'<span style="display: none;">.*?</span>', "", s)       # the hidden copy of 「Unknown author」
        s = html.unescape(re.sub(r"<[^>]+>", "", s))
        return re.sub(r"\s*\((talk|User:[^)]*)\)|^Taken by\s+", "", s).strip()
    return {
        "title": page["title"], "landing_url": ii["descriptionurl"], "original_url": ii["url"],
        "download_url": ii.get("thumburl") if ii["width"] > 1920 else ii["url"],
        "license": meta.get("LicenseShortName", ""), "license_url": meta.get("LicenseUrl", ""),
        "creator": CREATOR.get(plain(meta.get("Artist", "")), plain(meta.get("Artist", ""))) or "作者不明", "date": plain(meta.get("DateTimeOriginal", "")),
        "source": "wikimedia_commons",
    }


def main():
    out, records = HERE / "assets" / "photos", []
    out.mkdir(parents=True, exist_ok=True)
    for slot, name, caption in PICKS:
        row = info(name)
        if not allowed(row["license"]):
            print(f"skip {name}: {row['license']}")
            continue
        local = out / name.replace("'", "")
        if not local.exists():
            data = get(row["download_url"])
            ref = photo_store.put(row, data)
            shutil.copyfile(photo_store.path(ref), local)
            time.sleep(2)
        else:
            ref = photo_store.photo_ref(row)
        licence = "パブリックドメイン" if row["license"].lower().startswith(("public domain", "pd")) else row["license"]
        records.append({"slot": slot, "file": local.name, "photo": ref, "caption": caption, **row,
                        "credit": f"写真：{row['creator']} (Wikimedia Commons, {licence})"})
        print(f"{slot} {local.name}: {row['license']}, {row['creator']}")
    (HERE.parent / "research" / "photos.json").write_text(json.dumps(records, ensure_ascii=False, indent=1) + "\n",
                                                          encoding="utf-8")


if __name__ == "__main__":
    main()
