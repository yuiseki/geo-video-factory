"""写真を Wikimedia Commons から tmp/.cache/first-sunrise/photos/ へ取り、作者とライセンスを credits.json に書く。
CC0、パブリックドメイン、CC BY 以外なら止まる。 Usage: python3 body/fetch_photos.py"""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
OUT = ROOT / 'tmp/.cache/first-sunrise/photos'
UA = {'User-Agent': 'video-photo-fetch/1.0'}
PHOTOS = {  # 手元の名前: (Commons のファイル名, 使う場面)
    'inubo': ('Chiba Inubosaki xl.jpg', 'ch01 犬吠埼灯台'),
    'hatsuhi': ('2018 nen Gantan Hatsuhinode 20180101 2.jpg', 'ch08 元日に初日の出を待つ人'),
    'hatsuhi2': ('2017 nen Gantan Hatsuhinode 20170101.jpg', 'ch10 初日の出'),
    'fuji': ('Mt. Fuji sunrise Sep 2 502am.jpg', 'ch02 富士山からの日の出'),
    'minami': ('Aerial-View-Minamitori-Island-1987.jpg', 'ch03 南鳥島の空撮 (1987 年)'),
    'yonaguni': ('Yonaguni Island ISS039.jpg', 'ch05 与那国島 (国際宇宙ステーションから)'),
    'kiritimati': ('Kiritimati or Christmas Island (14376735445).jpg', 'ch09 キリバスのクリスマス島'),
}


def get(u):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e:
            err = e; time.sleep(15 * (k + 1))
    raise err


OUT.mkdir(parents=True, exist_ok=True)
cred = {}
for key, (title, use) in PHOTOS.items():
    q = dict(action='query', format='json', titles='File:' + title, prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=1280 if key == 'yonaguni' else 1920)
    i = next(iter(json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)))['query']['pages'].values()))['imageinfo'][0]
    m = i['extmetadata']; strip = lambda k: re.sub(r'\s+', ' ', re.sub('<[^>]*>', '', m.get(k, {}).get('value', ''))).strip()
    lic = strip('LicenseShortName')
    if 'SA' in lic or 'NC' in lic or not re.match(r'(CC BY|CC0|Public domain)', lic):
        raise SystemExit(f'{title}: license {lic}')
    p = OUT / f'{key}.jpg'
    if not p.exists():
        p.write_bytes(get(i.get('thumburl') or i['url'])); time.sleep(5)
    cred[key] = dict(title=title, author=strip('Artist'), license=lic, source=i['descriptionurl'], use=use, date=strip('DateTimeOriginal'), description=strip('ImageDescription')[:200])
    print(key, lic, cred[key]['author'], '|', cred[key]['date'], '|', cred[key]['description']); time.sleep(3)
(Path(__file__).with_name('credits.json')).write_text(json.dumps(cred, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
