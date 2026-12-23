"""写真を Wikimedia Commons から tmp/.cache/first-sunrise/photos/ へ取り、作者とライセンスを credits.json に書く。
CC0、パブリックドメイン、CC BY 以外なら止まる。 Usage: python3 body/fetch_photos.py"""
import io, json, re, time, urllib.parse, urllib.request
from pathlib import Path

from PIL import Image

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'AGENTS.md').exists())
OUT = ROOT / 'tmp/.cache/first-sunrise/photos'
UA = {'User-Agent': 'video-photo-fetch/1.0'}
PHOTOS = {  # 手元の名前: (Commons のファイル名, 使う場面, 画面の帯の表記)。表記は配布元の規約の求める形。どの写真も切り抜き、拡大し、文字を重ねている
    'inubo': ('Chiba Inubosaki xl.jpg', 'ch01 犬吠埼灯台', '犬吠埼灯台（© Keisuke_U / FIND/47、クリエイティブ・コモンズ・ライセンス【表示4.0 国際】）を改変して作成'),
    'hatsuhi': ('2018 nen Gantan Hatsuhinode 20180101 2.jpg', 'ch06 ch08 初日の出 (掛川市の国安海岸)', '掛川市 観光・CP課「初日の出スポットの写真」（出典: 掛川市ウェブサイト、CC BY 4.0）を加工して作成'),
    'hatsuhi2': ('2017 nen Gantan Hatsuhinode 20170101.jpg', 'ch08 ch10 初日の出 (掛川市の国安海岸)', '掛川市 観光・CP課「初日の出スポットの写真」（出典: 掛川市ウェブサイト、CC BY 4.0）を加工して作成'),
    'fuji': ('Mt. Fuji sunrise Sep 2 502am.jpg', 'ch02 富士山頂からの日の出', 'Photos of Japan / Wikimedia Commons（CC0）'),
    'minami': ('Aerial-View-Minamitori-Island-1987.jpg', 'ch03 南鳥島の空撮 (1987 年)', 'Don Sutherland, U.S. Air Force / Wikimedia Commons（パブリックドメイン）'),
    'yonaguni': ('Yonaguni Island ISS039.jpg', 'ch05 与那国島 (国際宇宙ステーションから)', 'NASA / Wikimedia Commons（パブリックドメイン）'),
    'kiritimati': ('Kiritimati or Christmas Island (14376735445).jpg', 'ch09 キリバスのクリスマス島', 'Calvin Smith「Kiritimati or Christmas Island」（CC BY 2.0）を加工して作成'),
}

CHANGES = '縮小、切り抜き、ゆっくりした寄り、一部を暗くする、文字と図を重ねる'


def get(u):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e:
            err = e; time.sleep(15 * (k + 1))
    raise err


OUT.mkdir(parents=True, exist_ok=True)
# 地球の画像: NASA Earth Observatory「Blue Marble: Next Generation」(陰影と海底地形つき、2004 年 8 月)。4096x2048 に縮める
# 説明と利用条件: https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/ (please credit "NASA Earth Observatory")
EARTH = 'https://assets.science.nasa.gov/content/dam/science/esd/eo/images/bmng/bmng-topography-bathymetry/august/world.topo.bathy.200408.3x5400x2700.jpg'
if not (OUT.parent / 'earth_bmng_200408_4096.jpg').exists():
    Image.open(io.BytesIO(get(EARTH))).convert('RGB').resize((4096, 2048), Image.LANCZOS).save(OUT.parent / 'earth_bmng_200408_4096.jpg', quality=92)
cred = {}
CRED = Path(__file__).with_name('credits.json')
old = json.loads(CRED.read_text(encoding='utf-8')) if CRED.exists() else {}  # 手で確かめた作者、元の配布先、日付の注は残す
for key, (title, use, band) in PHOTOS.items():
    q = dict(action='query', format='json', titles='File:' + title, prop='imageinfo', iiprop='url|extmetadata', iiurlwidth=1280 if key == 'yonaguni' else 1920)
    i = next(iter(json.loads(get('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q)))['query']['pages'].values()))['imageinfo'][0]
    m = i['extmetadata']; strip = lambda k: re.sub(r'\s+', ' ', re.sub('<[^>]*>', '', m.get(k, {}).get('value', ''))).strip()
    lic = strip('LicenseShortName')
    if 'SA' in lic or 'NC' in lic or not re.match(r'(CC BY|CC0|Public domain)', lic):
        raise SystemExit(f'{title}: license {lic}')
    p = OUT / f'{key}.jpg'
    if not p.exists():
        p.write_bytes(get(i.get('thumburl') or i['url'])); time.sleep(5)
    cred[key] = dict(title=title, author=strip('Artist'), license=lic, source=i['descriptionurl'], use=use, band=band, license_url=strip('LicenseUrl'), changes=CHANGES, date=strip('DateTimeOriginal'), description=strip('ImageDescription')[:200])
    cred[key].update({k: x for k, x in old.get(key, {}).items() if k in ('author', 'origin', 'date_note')})
    print(key, lic, cred[key]['author'], '|', cred[key]['date'], '|', cred[key]['description']); time.sleep(3)
CRED.write_text(json.dumps(cred, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
