"""Compose the 30-second opening (opening.md) into out/opening/opening.mp4, 1280x720, 30 fps, H.264 + MP3.

    <pipeline venv python> opening/compose.py maps     # the three map layers and their label positions (simple_map.py)
    <pipeline venv python> opening/compose.py overlays # HTML overlays (labels, subtitles, card) shot transparent
    <pipeline venv python> opening/compose.py video    # every frame, then ffmpeg with the narration

Inputs: opening/timeline.json; the photo assets/commons/...01.jpg (photos.md); the renders out/opening-eye-a/frames and out/opening-eye-b/frames (shots/opening-eye-*.json);
work/opening-narration/frag_*.wav. Map: the viewshed of work/viewshed and work/viewshed-terrain, the same as thumbnail mapB.

The map part: the pink (where the summit is in sight without buildings) spreads in a circle from the slope during
line 4; during line 5 a second circle from the slope replaces it with the map with buildings, as if the buildings
went up from there. Only the drawing is animated: each pixel is either the "without" or the "with" map.
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

P = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(P / 'thumbnail'))
sys.path.insert(0, str(P / "opening"))
from map_style import CSS  # noqa: E402
import make_maps as mm  # noqa: E402

T = json.loads((P / 'opening/timeline.json').read_text())
O = P / 'out/opening'
W, H, FPS = 1280, 720, 30
BBOX = '139.70,35.685,139.86,35.785'
LIMIT = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=8G', '-p', 'MemorySwapMax=0', '-p', 'CPUQuota=400%', '--']
PY = sys.executable


def maps() -> None:
    for name, mode, extra in (('V-base', 'with', ['--alpha=0']), ('V-without', 'without', ['--alpha=0.5', '--edge']),
                              ('V-with', 'with', ['--alpha=0.5', '--edge'])):
        subprocess.run(LIMIT + [PY, str(P / 'thumbnail/simple_map.py'), f'--name={name}', f'--bbox={BBOX}', f'--size={W}x{H}',
                                f'--mode={mode}'] + extra, check=True, cwd=P)


SUB = """<div style="position:absolute;left:0;right:0;bottom:72px;text-align:center">
<span style="display:inline-block;max-width:1100px;font-size:38px;font-weight:900;color:#fff;line-height:1.3;
 padding:4px 18px;border-radius:8px;background:rgba(22,22,29,0.55);word-break:keep-all">{}</span></div>"""
TAG = '<div class="tag" style="left:{}px;top:{}px;font-size:{}px">{}</div>'


def page(body: str) -> str:
    return CSS.replace('background: #fff;', 'background: transparent;') + mm.NODOT + body + '</body></html>'


def overlays() -> None:
    O.mkdir(parents=True, exist_ok=True)
    pages = {}
    pages['photo'] = page(
        '<div class="kick" style="left:24px;top:22px;font-size:34px;background:rgba(22,22,29,0.75);color:#fff">日暮里富士見坂 (荒川区西日暮里)</div>'
        )
    cred = '<div class="credit" style="left:12px;bottom:6px;top:auto;font-size:{fs}px">{text}</div>'
    pages['credit-cc0'] = page(cred.format(fs=13, text='写真: Higa4 (Wikimedia Commons、CC0)、2021 年 12 月'))
    pages['credit-mon'] = page(cred.format(fs=15, text='標識の写真: ryota_n「富士見坂」Monumento、2023 年 3 月 (monumen.to/spots/15878) より引用'))
    quote = ('<div class="abs" style="left:36px;top:{top}px;width:600px;padding:16px 22px;border-radius:10px;'
             'background:rgba(22,22,29,0.82);color:#fff;border-left:10px solid {bar}">'
             '<div style="font-size:20px;font-weight:700;opacity:0.85">{who}</div>'
             '<div style="font-size:38px;font-weight:900;line-height:1.3;word-break:keep-all">{text}</div></div>')
    pages['quote1'] = page(quote.format(top=150, bar='#9fc3ea', who='標識 (荒川区教育委員会)',
                                        text=mm.headline(['「現在でも富士山を', '望むことができる坂」'], '\0', '#fff')))
    pages['quote2'] = page(quote.format(top=330, bar='#ff5fae', who='本文の横に貼り足された紙',
                                        text=mm.headline(['「最近まで地上から', '富士山が見える坂でした」'], '\0', '#fff')))
    pages['eye-a'] = page(
        '<div class="kick" style="left:24px;top:22px;font-size:34px;background:rgba(22,22,29,0.75);color:#fff">日暮里富士見坂の上から</div>'
        + TAG.format(24, 84, 20, '計算図 (地形と 3D 都市モデル)')
        )
    lab = mm.labels('V-with', 0, 0, ['足立区', '荒川区', '台東区', '墨田区', '北区', '文京区', '豊島区', '葛飾区'],
                    ['日暮里', '北千住', '池袋'], 34, 22)
    for k, (text, bg, fg) in {'map-without': ('建物なし', '#fff', '#16161d'), 'map-with': ('建物あり', '#16161d', '#fff')}.items():
        pages[k] = page(lab
                        + f'<div class="kick" style="left:20px;top:20px;font-size:40px;background:{bg};color:{fg};border:4px solid #16161d">{text}</div>'
                        + f'<div class="leg" style="left:20px;top:96px"><span class="sw" style="background:{mm.MAGENTA_A};border:3px solid #8f0050"></span>富士山が見える場所</div>'
                        + f'<div class="credit" style="left:12px;bottom:6px;top:auto;font-size:13px">{mm.CREDIT}</div>')
    pages['card'] = page('<div class="abs" style="left:0;top:250px;width:1280px;height:220px;background:rgba(22,22,29,0.82)"></div>'
                         '<div class="h" style="left:0;top:296px;width:1280px;text-align:center;font-size:84px;color:#fff">'
                         + mm.headline(['どのビルが、', '富士山を隠した？'], '富士山', '#ff5fae').replace('<br>', '') + '</div>')
    for line in T['lines']:
        pages[f"sub-{line['id']}"] = page(SUB.format(mm.headline([line['text']], '\0', '#fff')))
    for k, html in pages.items():
        (O / f'{k}.html').write_text(html)
    script = """import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('../../../../../packages/renderer/package.json'));
const { chromium } = require('playwright');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
for (const k of process.argv.slice(2)) {
  await page.goto('file://' + path.resolve(`out/opening/${k}.html`), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: `out/opening/${k}.png`, omitBackground: true });
}
await browser.close();
"""
    (O / 'shoot.mjs').write_text(script)
    subprocess.run(['node', str(O / 'shoot.mjs'), *pages], check=True, cwd=P)


def ease(x: float) -> float:
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def rgb(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert('RGB'), np.float32)


def rgba(path: Path) -> np.ndarray:
    return np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255.0


def over(img: np.ndarray, ov: np.ndarray, a: float = 1.0) -> np.ndarray:
    al = ov[..., 3:4] * a
    return img * (1 - al) + ov[..., :3] * 255 * al


def zoom(img: np.ndarray, s: float, cx: float, cy: float) -> np.ndarray:
    """Scale by s about (cx, cy) in pixels and crop back to the frame: a slow push-in on a fixed camera."""
    if s <= 1.0001:
        return img
    im = Image.fromarray(img.astype(np.uint8))
    w, h = W / s, H / s
    x0, y0 = cx - (cx / W) * w, cy - (cy / H) * h
    return np.asarray(im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h)), np.float32)


def frame_at(frames: Path, t: float) -> np.ndarray:
    n = len(list(frames.glob('*.jpg')))
    return rgb(frames / f'{min(n - 1, max(0, round(t * FPS))):05d}.jpg')


# in photo 01 (4032x3024): where the push ends, the sign's sentence 「現在でも富士山を望むことができる坂である」 (two
# columns) and the note pasted beside it 「最近まで地上から富士山が見える坂でした」 (read from a crop, photos.md)
SIGN_VIEW = (1960, 870, 4032, 2036)
# the light panel of the sign (top-left, top-right, bottom-right, bottom-left), read on a grid; the right side is nearer
SIGN_CORNERS = [(3040, 1145), (3720, 1148), (3720, 1775), (3037, 1728)]
# where the straightened panel ends up on screen: the right, leaving the left for the quote cards
SIGN_UPRIGHT = [(680, 34), (1228, 34), (1228, 554), (680, 554)]   # above the subtitles
# after straightening, the camera moves over the upright sign so the words can be read: first the sign's two
# columns, then the pasted note. Each view is a region of SIGN_RECT fitted into FOCUS_BOX on screen.
FOCUS_BOX = (660, 24, 1244, 556)
VIEW_TEXT = (380, 90, 490, 692)
VIEW_NOTE = (330, 370, 410, 706)
# once straightened, the sign dissolves into a frontal, sharp photo of the same sign, quoted with its source:
# ryota_n, Monumento, 2023-03-21 (https://monumen.to/spots/15878; photos.md). The views and the sidelines below are in
# that photo's pixels (1213x809), read on a grid; MON_PANEL is the light panel's corners (TL, TR, BR, BL).
MON_PHOTO = 'assets/quote/monumento-15878/original.jpeg'
MON_PANEL = [(228, 45), (980, 45), (980, 758), (228, 758)]
# sidelines (x, y0, y1) in that photo's pixels, measured from the ink (pixels darker than 110) rather than by eye:
# each line runs in the blank gap beside its column and spans exactly its glyphs.
# 「現在でも富士山を」: ink x 443-476, y 405-698 (next column starts at x 501) -> line at x 484, right of it
# 「望むことができる坂である」: ink x 384-416, y 101-547 without the 。 (next column at 443) -> x 425
# the note 「最近まで地上から富士山が見える坂でした」: ink x 362-377, y 380-693. On its right the strip's edge and the
# next column (x 384) leave only 6 px, so the line runs in the 12 px gap on its left (x 350-361) -> x 356
SIGN_TEXT = [(484, 405, 698), (425, 101, 547)]
SIGN_NOTE = [(356, 380, 693)]


def view_corners(view: tuple) -> np.ndarray:
    """Screen positions of the corners of SIGN_RECT when the region `view` of it fills FOCUS_BOX (aspect kept)."""
    vx0, vy0, vx1, vy1 = view
    bx0, by0, bx1, by1 = FOCUS_BOX
    s = min((bx1 - bx0) / (vx1 - vx0), (by1 - by0) / (vy1 - vy0))
    ox = (bx0 + bx1) / 2 - s * (vx0 + vx1) / 2
    oy = (by0 + by1) / 2 - s * (vy0 + vy1) / 2
    return np.float32([[ox + s * x, oy + s * y] for x, y in MON_PANEL])


def video() -> None:
    a, mp, b, x, ph = T['eye_a'], T['map'], T['eye_b'], T['crossfade'], T['photo']
    photo = Image.open(P / 'assets/commons/Nippori-Fujimi-zaka_(Nishi-Nippori,_Arakawa)_01.jpg').convert('RGB')
    # full resolution (4032x3024): the push ends on the sign, which is legible at this size (photos.md)
    PW, PH = photo.size
    photo_np = np.asarray(photo)
    mon = np.asarray(Image.open(P / MON_PHOTO).convert('RGB'))
    mon_frame = np.ones(mon.shape[:2], np.float32)
    fa, fb = P / 'out/opening-eye-a/frames', P / 'out/opening-eye-b/frames'
    base, wo, wi = (rgb(P / f'out/thumbnail/map-V-{k}.png') for k in ('base', 'without', 'with'))
    eye = json.loads((P / 'out/thumbnail/map-V-with.json').read_text())['eye']['日暮里富士見坂']
    yy, xx = np.mgrid[0:H, 0:W]
    dist = np.hypot(xx - eye[0], yy - eye[1])
    rmax = float(dist.max()) + 40
    L = {line['id']: line for line in T['lines']}
    ov = {k: rgba(O / f'{k}.png') for k in ['photo', 'credit-cc0', 'credit-mon', 'quote1', 'quote2', 'eye-a', 'map-without', 'map-with', 'card'] + [f'sub-{i}' for i in L]}
    spread, shrink = mp['spread'], mp['with']
    feather = 60.0
    O.mkdir(parents=True, exist_ok=True)
    total = round(T['duration'] * FPS)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', str(O / 'video.mp4')], stdin=subprocess.PIPE)
    for f in range(total):
        t = f / FPS

        def photo_() -> np.ndarray:
            # 1) push from the whole slope to the sign; 2) straighten the sign, photographed at an angle, so that it
            # faces the viewer (the projective transform that takes its four corners to an upright rectangle);
            # 3) outline the sign's sentence and the note pasted beside it. The panels below the sign, with others'
            # pictures, leave the frame before it grows.
            e = ease(min(t / ph['push'], 1.0))
            w = PW + (SIGN_VIEW[2] - SIGN_VIEW[0] - PW) * e
            h = w * H / W
            cx = PW / 2 + ((SIGN_VIEW[0] + SIGN_VIEW[2]) / 2 - PW / 2) * e
            cy = PH / 2 + ((SIGN_VIEW[1] + SIGN_VIEW[3]) / 2 - PH / 2) * e
            x0 = min(max(cx - w / 2, 0), PW - w)
            y0 = min(max(cy - h / 2, 0), PH - h)
            k = W / w
            seen = np.float32([[(x - x0) * k, (y - y0) * k] for x, y in SIGN_CORNERS])   # the sign as the crop shows it
            g = ease(min(max((t - ph['push']) / ph['straighten'], 0.0), 1.0))
            dst = seen + (np.float32(SIGN_UPRIGHT) - seen) * g
            zz = 0.0
            for key, view in (('zoom_text', VIEW_TEXT), ('zoom_note', VIEW_NOTE)):
                z = ease(min(max((t - ph[key]) / ph['zoom'], 0.0), 1.0))
                zz = max(zz, z)
                if z > 0:
                    dst = dst + (view_corners(view) - dst) * z
            M = cv2.getPerspectiveTransform(np.float32(SIGN_CORNERS), dst)
            Mm = cv2.getPerspectiveTransform(np.float32(MON_PANEL), dst)   # the quoted photo, same sign, same place
            img = cv2.warpPerspective(photo_np, M, (W, H), flags=cv2.INTER_AREA if k < 0.5 else cv2.INTER_CUBIC,
                                      borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
            m = ease(min(max((t - ph['push'] - ph['straighten'] * 0.5) / (ph['straighten'] * 0.7), 0.0), 1.0))
            if m > 0:
                mi = cv2.warpPerspective(mon, Mm, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32)
                inside = cv2.warpPerspective(mon_frame, Mm, (W, H), flags=cv2.INTER_LINEAR)[..., None] * m
                img = img * (1 - inside) + mi * inside
            if g > 0:   # outside the sign, the street fades back under a dark veil so the straightened sign stands out
                mask = np.zeros((H, W), np.float32)
                cv2.fillConvexPoly(mask, dst.astype(np.int32), 1.0)
                if zz > 0:   # zoomed in: only the focus box stays bright, the cards on the left sit on a dark ground
                    box = np.zeros((H, W), np.float32)
                    box[FOCUS_BOX[1]:FOCUS_BOX[3], FOCUS_BOX[0]:FOCUS_BOX[2]] = 1.0
                    box = cv2.GaussianBlur(box, (0, 0), 6)
                    mask = mask * (1 - zz + zz * box)
                img = img * (1 - 0.55 * g * (1 - mask[..., None]))
            # a sideline (傍線) to the right of each column, drawn top to bottom, columns in reading order (right first)
            for key, boxes, col in (('quote1', SIGN_TEXT, (70, 150, 255)), ('quote2', SIGN_NOTE, (255, 60, 150))):
                d = (t - ph[key]) / 0.9 * len(boxes)   # how many columns are underlined so far
                if d <= 0:
                    continue
                lay = img.copy()
                for i, bx in enumerate(boxes):
                    u = ease(min(max(d - i, 0.0), 1.0))
                    if u <= 0:
                        continue
                    x, y0, y1 = bx
                    seg = np.float32([[x, y0], [x, y0 + (y1 - y0) * u]]).reshape(-1, 1, 2)
                    q = cv2.perspectiveTransform(seg, Mm).reshape(-1, 2)
                    cv2.line(lay, tuple(int(round(v)) for v in q[0]), tuple(int(round(v)) for v in q[1]), col, 5, cv2.LINE_AA)
                a = ease(min(d, 1.0) / 0.4) if d < 0.4 else 1.0
                img = img * (1 - a) + lay * a
            img = over(img, ov['photo'])
            img = over(img, ov['credit-cc0'], 1 - m)
            img = over(img, ov['credit-mon'], m)
            img = over(img, ov['quote1'], ease((t - ph['quote1']) / 0.35))
            return over(img, ov['quote2'], ease((t - ph['quote2']) / 0.35))

        def eye_a() -> np.ndarray:
            ta = t - a['start']
            img = zoom(frame_at(fa, ta), 1 + 0.06 * ta / a['duration'], W * 0.47, H * 0.40)
            img = over(img, ov['eye-a'], 1 - ease((ta - (a['duration'] - x - 0.6)) / 0.5))
            return img

        def map_() -> np.ndarray:
            r1 = rmax * ease((t - spread[0]) / (spread[1] - spread[0]))
            m1 = np.clip((r1 - dist) / feather + 0.5, 0, 1)[..., None] if r1 > 0 else 0.0
            img = base * (1 - m1) + wo * m1
            r2 = rmax * ease((t - shrink[0]) / (shrink[1] - shrink[0]))
            if r2 > 0:
                m2 = np.clip((r2 - dist) / feather + 0.5, 0, 1)[..., None]
                img = img * (1 - m2) + wi * m2
            k = ease((t - shrink[0]) / 0.4)
            img = over(img, ov['map-without'], 1 - k)
            return over(img, ov['map-with'], k)

        def eye_b() -> np.ndarray:
            tb = t - b['start']
            img = zoom(frame_at(fb, tb), 1 + 0.03 * tb / b['duration'], W * 0.47, H * 0.40)
            return over(img, ov['card'], ease((t - b['card']) / 0.3))

        if t < a['start']:
            img = photo_()
        elif t < ph['end']:
            k = (t - a['start']) / (ph['end'] - a['start'])   # the overlap is not always x long
            img = photo_() * (1 - k) + eye_a() * k
        elif t < mp['start']:
            img = eye_a()
        elif t < mp['start'] + x:
            k = (t - mp['start']) / x
            img = eye_a() * (1 - k) + map_() * k
        elif t < b['start']:
            img = map_()
        elif t < b['start'] + x:
            k = (t - b['start']) / x
            img = map_() * (1 - k) + eye_b() * k
        else:
            img = eye_b()
        for i, line in L.items():
            if line['start'] - 0.1 <= t <= line['end'] + 0.25:
                img = over(img, ov[f'sub-{i}'])
        ff.stdin.write(np.clip(img, 0, 255).astype(np.uint8).tobytes())
    ff.stdin.close()
    ff.wait()
    mux()


def mux() -> None:
    """Narration: each line at its start, over out/opening/video.mp4."""
    n = P / 'work/opening-narration'
    ins, filt = [], []
    for k, line in enumerate(T['lines']):
        ins += ['-i', str(n / f"frag_{line['id']}.wav")]
        ms = round(line['start'] * 1000)
        filt.append(f'[{k + 1}:a]aresample=48000,adelay={ms}|{ms}[a{k}]')
    mix = ''.join(f'[a{k}]' for k in range(len(T['lines']))) + f'amix=inputs={len(T["lines"])}:normalize=0,apad,atrim=0:{T["duration"]}[aout]'
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', str(O / 'video.mp4'), *ins, '-filter_complex', ';'.join(filt + [mix]),
                    '-map', '0:v', '-map', '[aout]', '-c:v', 'copy', '-c:a', 'libmp3lame', '-b:a', '192k', '-shortest', str(O / 'opening.mp4')],
                   check=True)
    print('written', O / 'opening.mp4', f'{T["duration"]} s')


if __name__ == '__main__':
    {'maps': maps, 'overlays': overlays, 'video': video, 'mux': mux}[sys.argv[1]]()
