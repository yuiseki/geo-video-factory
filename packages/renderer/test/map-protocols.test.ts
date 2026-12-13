import { test, beforeEach, afterEach } from 'node:test';
import assert from 'node:assert/strict';
import { registerImageOverlay, registerMapProtocols } from '../src/page/map-protocols.js';
import { gsiToTerrarium, terrariumRGB } from '../src/lib.js';
import { demCurvatureDrops, eyeCentredSource, syntheticHeight, tilePixelCentres } from '../src/earth.js';

type Handler = (params: { url: string }, abort: AbortController) => Promise<{ data: ArrayBuffer }>;
const handlers = new Map<string, Handler>();

interface Draw { args: number[] }
let draws: Draw[] = [];
let fetches: string[] = [];
let bitmaps = 0;

const g = globalThis as Record<string, unknown>;
const saved: Record<string, unknown> = {};

// "PNG" = the raw RGBA bytes, so tests can read back what a handler produced.
class FakeCanvas {
  pixels: Uint8ClampedArray;
  constructor(public w: number, public h: number) {
    this.pixels = new Uint8ClampedArray(w * h * 4);
  }
  getContext() {
    const canvas = this;
    return {
      createImageData: (w: number, h: number) => ({ data: new Uint8ClampedArray(w * h * 4) }),
      drawImage: (bmp: { pixels?: Uint8ClampedArray }, ...args: number[]) => {
        if (bmp.pixels) canvas.pixels = new Uint8ClampedArray(bmp.pixels);
        draws.push({ args });
      },
      getImageData: () => ({ data: new Uint8ClampedArray(canvas.pixels) }),
      putImageData: (img: { data: Uint8ClampedArray }) => { canvas.pixels = new Uint8ClampedArray(img.data); },
    };
  }
  async convertToBlob() {
    const bytes = this.pixels;
    return { arrayBuffer: async () => bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) };
  }
}

const tileOf = (fill: [number, number, number, number] | null) => {
  const px = new Uint8ClampedArray(256 * 256 * 4);
  if (fill) for (let i = 0; i < px.length; i += 4) px.set(fill, i);
  return px;
};
const read = (r: { data: ArrayBuffer }) => new Uint8ClampedArray(r.data);

function stubFetch(responses: Record<string, { ok: boolean; pixels?: Uint8ClampedArray }>) {
  g.fetch = async (url: string) => {
    fetches.push(String(url));
    const hit = Object.entries(responses).find(([k]) => String(url).includes(k))?.[1] ?? { ok: false };
    return { ok: hit.ok, status: hit.ok ? 200 : 404, blob: async () => ({ pixels: hit.pixels }) };
  };
}

beforeEach(() => {
  for (const k of ['OffscreenCanvas', 'createImageBitmap', 'fetch']) saved[k] = g[k];
  handlers.clear();
  draws = [];
  fetches = [];
  bitmaps = 0;
  g.OffscreenCanvas = FakeCanvas;
  g.createImageBitmap = async (blob: { pixels?: Uint8ClampedArray }) => { bitmaps++; return { pixels: blob.pixels }; };
  registerMapProtocols(((name: string, h: Handler) => { handlers.set(name, h); }) as never);
});
afterEach(() => { for (const [k, v] of Object.entries(saved)) g[k] = v; });

const run = (name: string, url: string) => handlers.get(name)!({ url }, new AbortController());

test('registers the four custom protocols', () => {
  assert.deepEqual([...handlers.keys()].sort(), ['gsidem', 'gsiclear', 'imgtile', 'synthdem'].sort());
});

test('gsidem: fetches over https and re-encodes elevations as terrarium', async () => {
  // R=0,G=1,B=0 -> x=256 -> 2.56 m
  stubFetch({ 'dem_png/10/1/2': { ok: true, pixels: tileOf([0, 1, 0, 255]) } });
  const out = read(await run('gsidem', 'gsidem://cyberjapandata.gsi.go.jp/xyz/dem_png/10/1/2.png'));
  assert.equal(fetches[0], 'https://cyberjapandata.gsi.go.jp/xyz/dem_png/10/1/2.png');
  const [r, gg, b] = terrariumRGB(gsiToTerrarium(0, 1, 0));
  assert.deepEqual([...out.slice(0, 4)], [r, gg, b, 255]);
  assert.deepEqual([...out.slice(-4)], [r, gg, b, 255]);
});

test('gsidem: no-data pixels become 0 m and a 404 tile is flat 0 m (terrarium 128,0,0)', async () => {
  stubFetch({ nodata: { ok: true, pixels: tileOf([128, 0, 0, 255]) } });
  const [r0, g0, b0] = terrariumRGB(0);
  const nodata = read(await run('gsidem', 'gsidem://h/nodata'));
  assert.deepEqual([...nodata.slice(0, 4)], [r0, g0, b0, 255]);
  const missing = read(await run('gsidem', 'gsidem://h/missing'));
  assert.deepEqual([...missing.slice(0, 4)], [128, 0, 0, 255]);
  assert.equal(missing.length, 256 * 256 * 4);
  assert.equal(bitmaps, 1, 'a 404 does not decode an image');
});

test('gsidem: 5 m DEM no-data pixels are filled from the 10 m DEM, and a missing 5 m tile is all 10 m', async () => {
  const fine = tileOf([0, 1, 0, 255]);
  fine.set([128, 0, 0, 255], 0);
  stubFetch({ 'dem5a_png/15/2/4': { ok: true, pixels: fine }, 'dem_png/14/1/2': { ok: true, pixels: tileOf([0, 2, 0, 255]) } });
  const out = read(await run('gsidem', 'gsidem://h/xyz/dem5a_png/15/2/4.png'));
  assert.deepEqual(fetches, ['https://h/xyz/dem5a_png/15/2/4.png', 'https://h/xyz/dem_png/14/1/2.png']);
  assert.deepEqual([...out.slice(0, 3)], terrariumRGB(gsiToTerrarium(0, 2, 0)));
  assert.deepEqual([...out.slice(4, 7)], terrariumRGB(gsiToTerrarium(0, 1, 0)));

  fetches = [];
  stubFetch({ 'dem_png/14/1/2': { ok: true, pixels: tileOf([0, 2, 0, 255]) } });
  const missing = read(await run('gsidem', 'gsidem://h/xyz/dem5a_png/15/3/5.png'));
  assert.deepEqual([...missing.slice(-4, -1)], terrariumRGB(gsiToTerrarium(0, 2, 0)));
});

test('gsidem: a complete 5 m tile does not fetch the 10 m tile', async () => {
  stubFetch({ 'dem5a_png/15/2/4': { ok: true, pixels: tileOf([0, 1, 0, 255]) } });
  await run('gsidem', 'gsidem://h/xyz/dem5a_png/15/2/4.png');
  assert.deepEqual(fetches, ['https://h/xyz/dem5a_png/15/2/4.png']);
});

test('gsiclear: black and mosaic-gray pixels turn transparent, photo pixels are kept', async () => {
  const px = tileOf([200, 120, 60, 255]);
  px.set([0, 0, 0, 255], 0);
  px.set([52, 52, 52, 255], 4);
  stubFetch({ photo: { ok: true, pixels: px } });
  const out = read(await run('gsiclear', 'gsiclear://h/photo.jpg'));
  assert.deepEqual([...out.slice(0, 8)], [0, 0, 0, 0, 52, 52, 52, 0]);
  assert.deepEqual([...out.slice(8, 12)], [200, 120, 60, 255]);
});

test('gsiclear: a missing tile is an empty transparent tile', async () => {
  stubFetch({});
  const out = read(await run('gsiclear', 'gsiclear://h/none.jpg'));
  assert.equal(out.every((v) => v === 0), true);
});

test('imgtile: draws the image at the bbox position and decodes the file only once for many tiles', async () => {
  registerImageOverlay('ov-test', '/assets/map.png', [-180, -85.0511287798, 180, 85.0511287798]);
  stubFetch({ 'assets/map.png': { ok: true, pixels: tileOf([10, 20, 30, 255]) } });
  await run('imgtile', 'imgtile://ov-test/0/0/0');
  await run('imgtile', 'imgtile://ov-test/1/0/0');
  await run('imgtile', 'imgtile://ov-test/1/1/1');
  assert.deepEqual(fetches, ['/assets/map.png']);
  assert.equal(bitmaps, 1);
  assert.equal(draws.length, 3);
  assert.ok(Math.abs(draws[0]!.args[2]! - 256) < 1e-6, 'z0 tile: full width');
  assert.ok(Math.abs(draws[1]!.args[2]! - 512) < 1e-6, 'z1 tile: world is twice the tile');
});

test('imgtile: a tile outside the bbox is blank and the image is not drawn', async () => {
  registerImageOverlay('ov-small', '/assets/s.png', [139, 35, 140, 36]);
  stubFetch({ 's.png': { ok: true, pixels: tileOf([1, 2, 3, 255]) } });
  const out = read(await run('imgtile', 'imgtile://ov-small/1/0/0'));
  assert.equal(draws.length, 0);
  assert.equal(out.every((v) => v === 0), true);
});

test('imgtile: failures name the file or the url', async () => {
  registerImageOverlay('ov-missing', '/assets/missing.png', [0, 0, 1, 1]);
  stubFetch({});
  await assert.rejects(run('imgtile', 'imgtile://ov-missing/0/0/0'), /missing\.png: HTTP 404/);
  await assert.rejects(run('imgtile', 'imgtile://bad-url'), /invalid imgtile url/);
});

test('perf budget: converting a 256x256 elevation tile takes well under 200 ms', async () => {
  stubFetch({ dem: { ok: true, pixels: tileOf([0, 100, 200, 255]) } });
  const t0 = performance.now();
  for (let i = 0; i < 10; i++) await run('gsidem', 'gsidem://h/dem');
  const per = (performance.now() - t0) / 10;
  assert.ok(per < 200, `${per.toFixed(0)} ms per tile`);
});

test('gsidem with a curvature origin lowers each pixel by the drop seen from there, 404 tiles too', async () => {
  const origin: [number, number] = [139.767368, 35.729886];
  handlers.clear();
  registerMapProtocols(((name: string, h: Handler) => { handlers.set(name, h); }) as never, { curvature: { origin, k: 0.13 } });
  stubFetch({ 'dem_png/11/1813/806': { ok: true, pixels: tileOf([0, 1, 0, 255]) } });
  const out = read(await run('gsidem', 'gsidem://cyberjapandata.gsi.go.jp/xyz/dem_png/11/1813/806.png'));
  const drops = demCurvatureDrops(11, 1813, 806, 256, origin, 0.13);
  const decode = (i: number) => out[i]! * 256 + out[i + 1]! + out[i + 2]! / 256 - 32768;
  assert.ok(Math.abs(decode(0) - (2.56 - drops[0]!)) < 0.01, `first pixel ${decode(0)} vs ${2.56 - drops[0]!}`);
  const last = 256 * 256 - 1;
  assert.ok(Math.abs(decode(last * 4) - (2.56 - drops[last]!)) < 0.01);
  const missing = read(await run('gsidem', 'gsidem://cyberjapandata.gsi.go.jp/xyz/dem_png/11/1813/807.png'));
  const missingDrop = demCurvatureDrops(11, 1813, 807, 256, origin, 0.13)[0]!;
  assert.ok(Math.abs(missing[0]! * 256 + missing[1]! + missing[2]! / 256 - 32768 + missingDrop) < 0.01);
});

test('synthdem: draws the synthetic peaks into a terrarium tile without fetching anything', async () => {
  handlers.clear();
  const peak = { at: [0.0001, -0.0001] as [number, number], height: 1000, radiusM: 100000, shape: 'mesa' as const };
  registerMapProtocols(((name: string, h: Handler) => { handlers.set(name, h); }) as never, { synthetic: [peak] });
  const out = read(await run('synthdem', 'synthdem://1/1/1.png'));
  assert.equal(fetches.length, 0);
  // the top-left pixel of z1/1/1 sits just south-east of (0, 0), on the mesa
  const h = out[0]! * 256 + out[1]! + out[2]! / 256 - 32768;
  assert.ok(Math.abs(h - 1000) < 0.01, `height ${h}`);
  const far = out[(255 * 256 + 255) * 4]! * 256 + out[(255 * 256 + 255) * 4 + 1]! - 32768;
  assert.ok(Math.abs(far) < 0.01);
});

test('synthdem with eyeCentred: each pixel takes the height of its eye-centred source point', async () => {
  handlers.clear();
  const eye: [number, number] = [139.767368, 35.729886];
  // z11 tile under the eye-centred source of a point 100 km south-west: heights vary across the tile
  const cone = { at: [138.727363, 35.360626] as [number, number], height: 3000, radiusM: 20000 };
  registerMapProtocols(((name: string, h: Handler) => { handlers.set(name, h); }) as never, { synthetic: [cone], eyeCentred: { origin: eye } });
  const [z, x, y] = [11, 1813, 808];
  const out = read(await run('synthdem', `synthdem://${z}/${x}/${y}.png`));
  const centres = tilePixelCentres(z, x, y, 256);
  for (const i of [0, 128 * 256 + 128, 255 * 256 + 255]) {
    const [lng, lat] = centres[i]!;
    const want = syntheticHeight(...eyeCentredSource(lng, lat, eye).at, [cone]);
    const got = out[i * 4]! * 256 + out[i * 4 + 1]! + out[i * 4 + 2]! / 256 - 32768;
    assert.ok(Math.abs(got - want) < 0.01, `pixel ${i}: ${got} vs ${want}`);
  }
});
