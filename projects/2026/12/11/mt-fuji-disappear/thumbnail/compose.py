"""Background images for the three thumbnails, composed from renders already made (no new rendering).

    python thumbnail/compose.py

Inputs (all reproducible from this project's shots and analysis):
- out/eye-tele/frames/00000.jpg: the eye at the top of the slope, 6 deg telephoto toward Fuji, PLATEAU++ buildings.
- work/far/tele-truth.npz: the skyline the same camera would see with terrain only, computed from the GSI DEM along
  WGS84 geodesics with curvature and refraction (analysis/far_terrain.py truth). The mountains drawn from it are a
  silhouette of that computation, not a photograph.
Outputs: out/thumbnail/{a,b,c}-hero.png (1280x720).
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

P = Path(__file__).resolve().parent.parent
OUT = P / 'out/thumbnail'
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1280, 720
SKY = np.array([112, 159, 215])

city = np.asarray(Image.open(P / 'out/eye-tele/frames/00000.jpg').convert('RGB')).astype(float)
is_sky = np.abs(city - SKY).sum(axis=2) < 30
rows = np.load(P / 'work/far/tele-truth.npz')['rows']          # terrain meets the sky, per column
summit_row = rows.min()

# --- zoom: crop around Fuji and scale to 1280x720 (the frame's credits fall outside the crop) ----------------------
ZOOM = 1.8
top = int(np.argmin(rows))
cw, ch = int(W / ZOOM), int(H / ZOOM)
x0 = int(np.clip(top - cw * 0.52, 0, W - cw))
y0 = int(np.clip(summit_row - ch * 0.42, 0, H - ch))


def zoom(a, resample=Image.LANCZOS):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)) if isinstance(a, np.ndarray) else a
    return np.asarray(im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), resample)).astype(float)


# --- a clean sky and the computed mountains ---------------------------------------------------------------------
yy = np.arange(H)[:, None, None] / H
sky = (np.array([46, 98, 180]) * (1 - yy) + np.array([190, 214, 238]) * yy) * np.ones((1, W, 1))
lo_, hi_ = top, top                                              # Fuji: around the summit, down to where
while lo_ > 0 and rows[lo_ - 1] < summit_row + 62:               # the front ranges take over
    lo_ -= 1
while hi_ < W - 1 and rows[hi_ + 1] < summit_row + 62:
    hi_ += 1
foot = np.interp(np.arange(W), [lo_, hi_], [rows[lo_], rows[hi_]])
R_ = np.arange(H)[:, None]
below = R_ >= rows[None, :]
in_fuji = (np.arange(W)[None, :] >= lo_) & (np.arange(W)[None, :] <= hi_) & (R_ < foot[None, :] + 30)
far_col = np.array([150, 170, 198])                               # Fuji: farther, paler
near_col = np.array([70, 92, 124])                                # the front ranges: nearer, darker
d = np.clip((R_ - rows[None, :]) / 50, 0, 1)[..., None]
haze = np.clip(1 - (R_ - rows[None, :]) / 140, 0, 1)[..., None]  # the front ranges: hazier near their ridge
near = near_col * (1 - 0.5 * d) + np.array([52, 70, 98]) * 0.5 * d
near = near * (1 - 0.35 * haze) + np.array([140, 160, 190]) * 0.35 * haze
fade = np.clip((R_ - (foot[None, :] - 18)) / 48, 0, 1)[..., None]    # Fuji's foot sinks into the haze
fuji_body = far_col * (1 - 0.35 * d) + np.array([120, 140, 170]) * 0.35 * d
mount = np.where(in_fuji[..., None], fuji_body * (1 - fade) + near * fade, near)
rng = np.random.default_rng(3)
gullies = np.convolve(rng.normal(0, 1, W), np.ones(5) / 5, 'same') * 7     # ragged snow line along the slopes
snow = below & in_fuji & (R_ < (summit_row + 30 + gullies + 0.25 * (np.abs(np.arange(W) - top)) * 0)[None, :])
snow_depth = np.clip((R_ - rows[None, :]) / 40, 0, 1)
snow_col = (np.array([250, 252, 255]) * (1 - snow_depth[..., None]) + np.array([214, 224, 238]) * snow_depth[..., None])
mount = np.where(snow[..., None], snow_col, mount)
fuji_view = np.where(below[..., None], mount, sky)               # the view with no buildings at all
fuji_view = np.asarray(Image.fromarray(fuji_view.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))).astype(float)

city_clean = np.where(is_sky[..., None], sky, city)               # today: the same sky, buildings in front
bld = ~is_sky
Zc, Zf = zoom(city_clean), zoom(fuji_view)
Zcity = zoom(city)
Zb = zoom(Image.fromarray((bld * 255).astype(np.uint8)), Image.BILINEAR) > 127
zrows = (rows - y0) * ZOOM                                         # the skyline in zoomed pixels
zcols = (np.arange(W) - x0) * ZOOM
edge = np.asarray(Image.fromarray((Zb * 255).astype(np.uint8)).filter(ImageFilter.FIND_EDGES)) > 0
edge = np.asarray(Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0


def save(a, name):
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(OUT / name)


# --- A: today, with the computed outline of Fuji drawn over the buildings ------------------------------------------
im = Image.fromarray(Zc.astype(np.uint8)).convert('RGBA')
ov = Image.new('RGBA', (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(ov)
pts = [(float(zcols[u]), float(zrows[u])) for u in range(lo_, hi_ + 1)]
for width, colour in ((22, (0, 0, 0, 150)), (12, (255, 255, 255, 255))):
    for i in range(0, len(pts) - 1, 9):
        dr.line(pts[i:i + 6], fill=colour, width=width)
im = Image.alpha_composite(im, ov).convert('RGB')
im.save(OUT / 'a-hero.png')

# --- B: an x-ray lens on the buildings, Fuji behind them ------------------------------------------------------------
cx, cy, r = int(zcols[top]), int(zrows[top] + 60), 270
Y, X = np.mgrid[0:H, 0:W]
lens = (X - cx) ** 2 + (Y - cy) ** 2 <= r * r
ghost = np.where(Zb[..., None], 0.22 * Zcity + 0.78 * Zf, Zf)
ghost[edge] = 0.45 * ghost[edge] + 0.55 * np.array([200, 240, 255])
b = np.where(lens[..., None], ghost, Zc * 0.7)
im = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
ImageDraw.Draw(im).ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 214, 64), width=12)
im.save(OUT / 'b-hero.png')
(OUT / 'b-lens.txt').write_text(f'{cx} {cy} {r}\n')

# --- C: before and after, the same view side by side ----------------------------------------------------------------
# after: the computed view with every building in this crop removed; the buildings stay as faint outlines so it reads
# as a removal, not a photograph.
Za = Zf.copy()
Za[edge] = 0.55 * Za[edge] + 0.45 * np.array([255, 255, 255])
half = W // 2
sx = int(np.clip(zcols[top] - half / 2, 0, W - half))
left = Zc[:, sx:sx + half]
right = Za[:, sx:sx + half]
c = np.concatenate([left, right], axis=1)
c[:, half - 5:half + 5] = 255
save(c, 'c-hero.png')
print('summit row', summit_row, 'fuji columns', lo_, hi_, 'crop', x0, y0, cw, ch, 'lens', cx, cy, r)
