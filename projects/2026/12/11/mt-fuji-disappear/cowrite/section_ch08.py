"""Chapter 8 (script v0.7): Reiwa's Fuji, from the observatories. One shot file and its voice track.

    python cowrite/section_ch08.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch08)

A light chapter of photos (research-observatories.md): the Metropolitan Government Building and the view from it,
Nerima ward office with the ward's own diamond-Fuji photo (quoted small), the Skytree and its view west, and the view
from Roppongi Hills. The "camera rises to the observatory" of the script is a slow upward pan over the CC0 photo of the
building (panel motion 'up'), not a 3D rise. The backdrop is the aerial photo of Tokyo, tinted.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_late import (CARD, COMMONS, GSI_PHOTO, MAPBASE, P, VOICE, commons, counter, panel, sticker, tag,  # noqa: E402
                          timeline, shot, upscale, write)

TOKYO = {'center': [139.70, 35.69], 'zoom': 11.2, 'pitch': 0, 'bearing': 0}
TOKYO2 = dict(TOKYO, zoom=11.35)
NERIMA_Q = '練馬区「展望ロビー、展望レストラン、ハーブテラス、喫茶コーナー」(city.nerima.tokyo.jp) より引用'


def upright(name):
    """A copy with the EXIF rotation applied, so the renderer cannot show it on its side."""
    from PIL import Image, ImageOps
    d = P / 'work/ch08'
    d.mkdir(parents=True, exist_ok=True)
    out = d / name
    if not out.exists():
        ImageOps.exif_transpose(Image.open(P / 'assets/commons' / name)).convert('RGB').save(out, quality=92)
    src = f'work/ch08/{name}'
    COMMONS[src] = COMMONS[f'assets/commons/{name}']
    return src


TOCHO = 'Tokyo_Metropolitan_Government_Building_No.1_-_Shinjuku,_Tokyo_-_DSC05442.jpg'
SKYTREE = upright('20240117_Tokyo_Skytree_10.32.37.jpg')
DIAMOND_Q = upscale('assets/quote/nerima-tenbo/DSC02632.jpg', 700)


def card(frags, overlays, **kw):
    return dict({'frags': frags, 'from': TOKYO, 'to': TOKYO2, 'tint': CARD, 'overlays': overlays}, **kw)


cuts = [
    card(['141'], [{'type': 'chapter', 'text': '令和の富士山は、展望台から', 'show': [0, 0.55]},
                   sticker('surprised', (960, 640), 460, show=[0.6, 1])], chapter_start=True),
    card(['142'], [commons(TOCHO, '東京都庁 (新宿区)', motion='up'),
                   tag((1560, 540), '高い所に上るのが近道', show=[0.3, 1])]),
    card(['143'], [commons('東京都庁からの風景_-_panoramio.jpg', '東京都庁から見た西の景色'),
                   counter((120, 200), 202, 'm', caption='地上からの高さ', scale=1.1),
                   counter((120, 460), '無料', '', caption='東京都庁の展望室', scale=1.1, show=[0.2, 1]),
                   tag((960, 960), '冬 (12 月から 2 月) は、富士山を望める日が多い (都の案内)', show=[0.5, 1])]),
    card(['144'], [commons('Diamond_Fuji_20140129.jpg', 'ダイヤモンド富士 (2014 年 1 月 29 日)'),
                   tag((960, 960), '日暮里富士見坂から失われたダイヤモンド富士は、今も楽しまれている', show=[0.3, 1])]),
    card(['145'], [commons('Nerima_Ward_Office_2023-02-12.jpg', '練馬区役所 (練馬区)', full=False, xy=(60, 300), width=860),
                   panel(DIAMOND_Q, '練馬区役所の展望ロビーから見たダイヤモンド富士 (令和7年11月21日撮影)', NERIMA_Q,
                         full=False, xy=(1000, 300), width=860, show=[0.2, 1]),
                   counter((60, 110), '21日ごろ', '', caption='毎年 1 月と 11 月に、ダイヤモンド富士', show=[0.45, 1]),
                   tag((960, 1000), '展望ロビー: 地上 80 m、無料', show=[0.6, 1])]),
    card(['146'], [panel(SKYTREE, '東京スカイツリー (墨田区)', COMMONS[SKYTREE], full=False, xy=(120, 100), width=470),
                   commons('View_of_Western_Tokyo,_Japan_(51380096100).jpg', '東京スカイツリーから見た西の景色',
                           full=False, xy=(680, 220), width=1150, show=[0.15, 1]),
                   tag((1255, 960), 'ダイヤモンド富士の日を知らせている', show=[0.35, 1])]),
    card(['147'], [commons('冨嶽三十六景_礫川雪の旦-Morning_after_the_Snow_at_Koishikawa_in_Edo_(Koishikawa_yuki_no_ashita),'
                           '_from_the_series_Thirty-six_Views_of_Mount_Fuji_(Fugaku_sanjūrokkei)_MET_DP141032.jpg',
                           '江戸の人々: 坂の上から (葛飾北斎「礫川雪の旦」)', full=False, xy=(60, 260), width=880),
                   commons('Shibuya_and_Mount_Fuji_seen_from_Roppongi_Hills.jpg', '令和の人々: 展望台から (六本木ヒルズから)',
                           full=False, xy=(980, 260), width=880, show=[0.45, 1])]),
    card(['148'], [sticker('kangaeru', (960, 660), 400),
                   tag((960, 230), '地上から富士山が見える坂は、もう残っていない？', show=[0.15, 1])]),
]

at, TOTAL = timeline(cuts)
spec = dict(MAPBASE)
spec['credits'] = [GSI_PHOTO, VOICE]
spec['shots'] = [shot(c) for c in cuts]

if __name__ == '__main__':
    write(sys.argv[1] if len(sys.argv) > 1 else 'ch08', spec, cuts)
