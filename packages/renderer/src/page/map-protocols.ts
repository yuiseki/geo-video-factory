import * as maplibregl from 'maplibre-gl';
import { gsiToTerrarium, terrariumRGB } from '../lib.js';
import { curvatureDropM, demCurvatureDrops, eyeCentredSource, syntheticHeight, tilePixelCentres, type SyntheticPeak } from '../earth.js';
import { clearNoDataPixels, demFallback, fillGsiNoData, imageTileRect, parseImgTileUrl } from './tile-math.js';

type AddProtocol = typeof maplibregl.addProtocol;

/** Lower the terrain by the earth's curvature as an eye at `origin` sees it (refraction coefficient k). */
export interface MapProtocolOptions {
  curvature?: { origin: [number, number]; k?: number };
  /** Peaks drawn by the synthdem:// tiles (DEM name 'synthetic'), for checking the renderer against geometry. */
  synthetic?: SyntheticPeak[];
  /** Resample the terrain around an eye so that bearings and distances from it are great-circle ones (src/earth.ts
   * eyeCentredSource); the curvature drop then follows the same distance. */
  eyeCentred?: { origin: [number, number] };
}

function registerSyntheticDem(add: AddProtocol, options: MapProtocolOptions): void {
  add('synthdem', async (params) => {
    const m = /(\d+)\/(\d+)\/(\d+)\.png$/.exec(params.url);
    if (!m) throw new Error(`synthdem: no z/x/y in ${params.url}`);
    const [z, x, y] = [Number(m[1]), Number(m[2]), Number(m[3])];
    const drops = curvatureDrops(`/${z}/${x}/${y}.png`, options);
    const canvas = new OffscreenCanvas(256, 256);
    const ctx = canvas.getContext('2d', { willReadFrequently: true })!;
    const out = ctx.createImageData(256, 256);
    const eye = options.eyeCentred?.origin;
    const k = options.curvature?.k ?? 0.13;
    tilePixelCentres(z, x, y, 256).forEach(([lng, lat], i) => {
      let h: number;
      if (eye) {
        const src = eyeCentredSource(lng, lat, eye);
        h = syntheticHeight(src.at[0], src.at[1], options.synthetic ?? []) - (options.curvature ? curvatureDropM(src.distanceM, k) : 0);
      } else {
        h = syntheticHeight(lng, lat, options.synthetic ?? []) - (drops ? drops[i]! : 0);
      }
      const [r, g, b] = terrariumRGB(h);
      out.data[i * 4] = r;
      out.data[i * 4 + 1] = g;
      out.data[i * 4 + 2] = b;
      out.data[i * 4 + 3] = 255;
    });
    ctx.putImageData(out, 0, 0);
    const blob = await canvas.convertToBlob({ type: 'image/png' });
    return { data: await blob.arrayBuffer() };
  });
}

function curvatureDrops(url: string, options: MapProtocolOptions): number[] | null {
  const c = options.curvature;
  const m = /\/(\d+)\/(\d+)\/(\d+)\.png$/.exec(url);
  if (!c || !m) return null;
  return demCurvatureDrops(Number(m[1]), Number(m[2]), Number(m[3]), 256, c.origin, c.k ?? 0.13);
}

/** RGBA of a GSI elevation PNG, or null when the tile is missing. */
async function gsiPixels(url: string, abort: AbortController): Promise<Uint8ClampedArray | null> {
  const res = await fetch(url, { signal: abort.signal });
  if (!res.ok) return null;
  const ctx = new OffscreenCanvas(256, 256).getContext('2d', { willReadFrequently: true })!;
  ctx.drawImage(await createImageBitmap(await res.blob()), 0, 0);
  return ctx.getImageData(0, 0, 256, 256).data;
}

function registerGsiDem(add: AddProtocol, options: MapProtocolOptions): void {
  add('gsidem', async (params, abort) => {
    const url = params.url.replace('gsidem://', 'https://');
    const drops = curvatureDrops(url, options);
    let src = await gsiPixels(url, abort);
    // A 5 m tile has holes where there was no laser survey, or is missing: fill them from the 10 m DEM.
    const fallback = demFallback(url);
    if (fallback && (!src || hasGsiNoData(src))) {
      src ??= new Uint8ClampedArray(256 * 256 * 4).map((_, i) => (i % 4 === 0 ? 128 : 0));
      const coarse = await gsiPixels(fallback.url, abort);
      if (coarse) fillGsiNoData(src, coarse, fallback.dz, fallback.ox, fallback.oy);
    }
    const canvas = new OffscreenCanvas(256, 256);
    const ctx = canvas.getContext('2d', { willReadFrequently: true })!;
    const out = ctx.createImageData(256, 256);
    if (src) {
      for (let i = 0; i < src.length; i += 4) {
        const h = gsiToTerrarium(src[i]!, src[i + 1]!, src[i + 2]!) - (drops ? drops[i >> 2]! : 0);
        const [r, g, b] = terrariumRGB(h);
        out.data[i] = r;
        out.data[i + 1] = g;
        out.data[i + 2] = b;
        out.data[i + 3] = 255;
      }
    } else {
      // 404 = outside the tiled area: flat 0 m (below the eye's horizon when curvature is on)
      for (let i = 0; i < out.data.length; i += 4) {
        if (drops) {
          const [r, g, b] = terrariumRGB(-drops[i >> 2]!);
          out.data[i] = r;
          out.data[i + 1] = g;
          out.data[i + 2] = b;
        } else {
          out.data[i] = 128;
        }
        out.data[i + 3] = 255;
      }
    }
    ctx.putImageData(out, 0, 0);
    const blob = await canvas.convertToBlob({ type: 'image/png' });
    return { data: await blob.arrayBuffer() };
  });
}

function hasGsiNoData(d: Uint8ClampedArray): boolean {
  for (let i = 0; i < d.length; i += 4) if (d[i] === 128 && d[i + 1] === 0 && d[i + 2] === 0) return true;
  return false;
}

// Old photo tiles in JPEG paint "no data" black (sea, gaps between flights). Make near-black transparent
// so the current photo shows through instead of black holes.
function registerClearBlack(add: AddProtocol): void {
  add('gsiclear', async (params, abort) => {
    const res = await fetch(params.url.replace('gsiclear://', 'https://'), { signal: abort.signal });
    if (!res.ok) {
      const empty = new OffscreenCanvas(256, 256);
      empty.getContext('2d');
      return { data: await (await empty.convertToBlob({ type: 'image/png' })).arrayBuffer() };
    }
    const bmp = await createImageBitmap(await res.blob());
    const canvas = new OffscreenCanvas(256, 256);
    const ctx = canvas.getContext('2d', { willReadFrequently: true })!;
    ctx.drawImage(bmp, 0, 0);
    const img = ctx.getImageData(0, 0, 256, 256);
    clearNoDataPixels(img.data);
    ctx.putImageData(img, 0, 0);
    return { data: await (await canvas.convertToBlob({ type: 'image/png' })).arrayBuffer() };
  });
}

const IMAGES: Record<string, { src: string; bbox: [number, number, number, number]; bitmap?: Promise<ImageBitmap> }> = {};

function registerImageTiles(add: AddProtocol): void {
  add('imgtile', async (params) => {
    const { id, z, x, y } = parseImgTileUrl(params.url);
    const im = IMAGES[id]!;
    im.bitmap ??= fetch(im.src)
      .then((r) => {
        if (!r.ok) throw new Error(`image ${im.src}: HTTP ${r.status}`);
        return r.blob();
      })
      .then(createImageBitmap);
    const bmp = await im.bitmap;
    const canvas = new OffscreenCanvas(256, 256);
    const ctx = canvas.getContext('2d')!;
    const rect = imageTileRect(z, x, y, im.bbox);
    if (rect) ctx.drawImage(bmp, rect.x, rect.y, rect.w, rect.h);
    return { data: await (await canvas.convertToBlob({ type: 'image/png' })).arrayBuffer() };
  });
}

/** `add` is injectable so the handlers can be exercised without a browser. */
export function registerMapProtocols(add: AddProtocol = maplibregl.addProtocol, options: MapProtocolOptions = {}): void {
  registerGsiDem(add, options);
  registerSyntheticDem(add, options);
  registerClearBlack(add);
  registerImageTiles(add);
}

export function registerImageOverlay(id: string, src: string, bbox: [number, number, number, number]): void {
  IMAGES[id] = { src, bbox };
}
