import { test } from 'node:test';
import { curvatureDropM, demCurvatureDrops, eyeCentredSource, farZPixels, floorTileZoom, gcBearingDeg, greatCircleM, rhumbBearingDeg, syntheticHeight } from '../src/earth.js';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {
  gsiToTerrarium,
  demSourceSpec,
  ease,
  cameraAt,
  shotCameraKeys,
  sliceLine,
  locate,
  fadeAlpha,
  wrapSubtitle,
  layoutLines,
  estimateSeconds,
  phase,
  easeOutBack,
  entered,
  typeCount,
  chartGeometry,
} from '../src/lib.js';
import { barsFrame, scatterGeometry } from '../src/chart-geometry.js';
import { buildingExaggerationAt, colorReliefRamp, exaggerationAt, keyedValue } from '../src/terrain.js';
import { parseWav, writeWav } from '../src/voice.js';
import { countValue, counterNumber, odometerColumns } from '../src/counter.js';
import type { CameraKey } from '../src/types.js';

test('GSI DEM: positive, negative and NA pixels', () => {
  const x = 377612;
  assert.equal(gsiToTerrarium(x >> 16, (x >> 8) & 255, x & 255), 3776.12);
  const n = 2 ** 24 - 150;
  assert.equal(gsiToTerrarium(n >> 16, (n >> 8) & 255, n & 255), -1.5);
  assert.equal(gsiToTerrarium(128, 0, 0), 0);
});

test('demSourceSpec builds raster-dem config for gsi and mapterhorn', () => {
  const gsi = demSourceSpec('gsi');
  assert.equal(gsi.source.type, 'raster-dem');
  assert.equal(gsi.source.tileSize, 256);
  assert.equal(gsi.source.encoding, 'terrarium');
  assert.match(gsi.source.tiles[0]!, /^gsidem:\/\//);

  const mh = demSourceSpec('mapterhorn');
  assert.equal(mh.source.type, 'raster-dem');
  assert.equal(mh.source.tileSize, 512);
  assert.equal(mh.source.encoding, 'terrarium');
  assert.equal(mh.source.tiles[0], 'https://tiles.mapterhorn.com/{z}/{x}/{y}.webp');
  assert.match(mh.credit, /Mapterhorn/);

  assert.throws(() => demSourceSpec('unknown-dem'));
});

test('demSourceSpec gsi5a reads the 5 m laser DEM (dem5a_png) up to zoom 15', () => {
  const dem = demSourceSpec('gsi5a');
  assert.equal(dem.source.tiles[0], 'gsidem://cyberjapandata.gsi.go.jp/xyz/dem5a_png/{z}/{x}/{y}.png');
  assert.equal(dem.source.maxzoom, 15);
  assert.equal(dem.source.encoding, 'terrarium');
  assert.match(dem.credit, /国土地理院/);
});

test('exaggerationAt: a number, [seconds, value] keys, and the default that follows plateau buildings', () => {
  assert.equal(exaggerationAt({}, 3), 1.3);
  assert.equal(exaggerationAt({ plateauBuildings: { manifest: 'm.json' } }, 3), 1);
  assert.equal(exaggerationAt({ exaggeration: 2 }, 3), 2);
  const keyed = { exaggeration: [[2, 1], [6, 5]] as [number, number][] };
  assert.equal(exaggerationAt(keyed, 0), 1);
  assert.equal(exaggerationAt(keyed, 4), 3);
  assert.equal(exaggerationAt(keyed, 9), 5);
});

test('ease keeps ends and is monotonic', () => {
  for (const k of ['linear', 'inOut', 'in', 'out'] as const) {
    assert.equal(ease(k, 0), 0);
    assert.equal(ease(k, 1), 1);
    assert.ok(ease(k, 0.6) >= ease(k, 0.4));
  }
});

test('cameraAt interpolates keys and takes the short way round for bearing', () => {
  const keys: CameraKey[] = [
    { t: 0, center: [138, 35], zoom: 10, pitch: 0, bearing: 350 },
    { t: 1, center: [139, 36], zoom: 12, pitch: 60, bearing: 10 },
  ];
  const mid = cameraAt(keys, 0.5, 'linear');
  assert.equal(mid.zoom, 11);
  assert.equal(mid.pitch, 30);
  assert.ok(Math.abs(((mid.bearing % 360) + 360) % 360) < 1e-9 || Math.abs(mid.bearing - 360) < 1e-9);
  assert.ok(Math.abs(mid.center[0] - 138.5) < 1e-9);
  assert.deepEqual(cameraAt(keys, 1, 'linear').center, [139, 36]);
});

test('cameraAt with fly path couples zoom and pan (van Wijk) without high-zoom skidding', () => {
  const zoomIn: CameraKey[] = [
    { t: 0, center: [98.08355, 31.1540786], zoom: 2.01733745 },
    { t: 1, center: [139.7671, 35.6812], zoom: 10 },
  ];
  assert.deepEqual(cameraAt(zoomIn, 0, 'linear', { path: 'fly', width: 640, height: 360 }).center, zoomIn[0]!.center);
  assert.deepEqual(cameraAt(zoomIn, 1, 'linear', { path: 'fly', width: 640, height: 360 }).center, zoomIn[1]!.center);
  const halfIn = cameraAt(zoomIn, 0.5, 'linear', { path: 'fly', width: 640, height: 360 });
  // By halfway through a zoom-in flight, the camera should already be centered near Tokyo instead of inland China.
  assert.ok(halfIn.center[0] > 138, `expected center lng > 138 at t=0.5, got ${halfIn.center[0]}`);
  assert.ok(halfIn.zoom < 7, `expected zoom < 7 at t=0.5, got ${halfIn.zoom}`);

  const zoomOut: CameraKey[] = [
    { t: 0, center: [56.4, 26.4], zoom: 5.2 },
    { t: 1, center: [98.08355, 31.1540786], zoom: 2.01733745 },
  ];
  const earlyOut = cameraAt(zoomOut, 0.2, 'linear', { path: 'fly', width: 640, height: 360 });
  const panFraction = (earlyOut.center[0] - 56.4) / (98.08355 - 56.4);
  // During zoom-out, pan stays slow while zoomed in so the origin stays framed while pulling back.
  assert.ok(panFraction < 0.1, `expected panFraction < 0.1 at t=0.2, got ${panFraction}`);

  // Pure zoom in place falls back to linear zoom without NaN.
  const pureZoom: CameraKey[] = [
    { t: 0, center: [139.7671, 35.6812], zoom: 10 },
    { t: 1, center: [139.7671, 35.6812], zoom: 15 },
  ];
  assert.equal(cameraAt(pureZoom, 0.5, 'linear', { path: 'fly' }).zoom, 12.5);
});

test('sliceLine returns the first fraction of the line by length', () => {
  const line: [number, number][] = [[0, 0], [1, 0], [1, 1]];
  assert.deepEqual(sliceLine(line, 0), [[0, 0], [0, 0]]);
  assert.deepEqual(sliceLine(line, 1), line);
  const half = sliceLine(line, 0.5);
  assert.deepEqual(half[half.length - 1], [1, 0]);
  const q = sliceLine(line, 0.25);
  assert.ok(Math.abs(q[q.length - 1]![0] - 0.5) < 1e-9);
});

test('locate maps a global time to a shot and local progress', () => {
  const shots = [{ duration: 2 }, { duration: 3 }];
  assert.deepEqual(locate(shots, 0), { index: 0, t: 0, sec: 0 });
  assert.deepEqual(locate(shots, 1), { index: 0, t: 0.5, sec: 1 });
  assert.deepEqual(locate(shots, 2.5), { index: 1, t: 0.5 / 3, sec: 0.5 });
  assert.equal(locate(shots, 99).index, 1);
});

test('fadeAlpha fades in and out over the window', () => {
  assert.equal(fadeAlpha([0.2, 0.8], 0.1, 0.1), 0);
  assert.equal(fadeAlpha([0.2, 0.8], 0.5, 0.1), 1);
  assert.ok(Math.abs(fadeAlpha([0.2, 0.8], 0.25, 0.1) - 0.5) < 1e-9);
  assert.equal(fadeAlpha(undefined, 0.5, 0.1), 1);
});

test('countValue counts up and keeps the given decimals', () => {
  assert.equal(countValue({ value: 2500, countUp: [0, 0.5], countEase: 'linear' }, 0.25), '1,250');
  assert.ok(Number(countValue({ value: 2500, countUp: [0, 0.5] }, 0.25).replace(',', '')) > 1250);
  assert.equal(countValue({ value: 2500, countUp: [0.2, 0.5] }, 0.1), '0');
  assert.equal(countValue({ value: 2500, countUp: [0, 0.5] }, 0.9), '2,500');
  assert.equal(countValue({ value: 2.8, decimals: 1 }, 0.1), '2.8');
  assert.equal(countValue({ value: '40〜50' }, 0.1), '40〜50');
  assert.equal(countValue({ value: 1969, from: 1950, grouping: false, countUp: [0, 1], countEase: 'linear' }, 0.5), '1960');
  assert.equal(countValue({ value: 1969, grouping: false }, 0), '1969');
});

test('wrapSubtitle keeps short lines and splits long ones at punctuation near the middle', () => {
  assert.equal(wrapSubtitle('短い字幕', 26), '短い字幕');
  assert.equal(wrapSubtitle('改行は\nそのまま', 4), '改行は\nそのまま');
  const t = 'ここから流れ出す土砂は、平均して毎年ダンプ約3万台分になるんだ。';
  const w = wrapSubtitle(t, 20);
  assert.equal(w.replace('\n', ''), t);
  assert.equal(w.split('\n').length, 2);
  assert.ok(w.split('\n')[0]!.endsWith('、'));
  const n = 'あいうえおかきくけこさしすせそたちつてと';
  assert.equal(wrapSubtitle(n, 12).split('\n')[0]!.length, 10);
});

test('layoutLines puts lines one after another and stretches the shot to fit', () => {
  const r = layoutLines([1.0, 2.0], { duration: 2, padStart: 0.5, pause: 0.25, padEnd: 0.5 });
  assert.equal(r.duration, 4.25);
  assert.deepEqual(r.starts, [0.5, 1.75]);
  assert.ok(Math.abs(r.windows[0]![0] - 0.5 / 4.25) < 1e-9);
  assert.ok(Math.abs(r.windows[0]![1] - 1.75 / 4.25) < 1e-9);
  assert.equal(r.windows[1]![1], 1);
  assert.equal(layoutLines([1.0], { duration: 6, padStart: 0.5, pause: 0.25, padEnd: 0.5 }).duration, 6);
  assert.equal(layoutLines([], { duration: 3 }).duration, 3);
});

test('layoutLines starts a line no earlier than its own at, and clears the subtitle over the gap', () => {
  // second line waits for 5 s; the first subtitle leaves padEnd after its line, not when the next line starts
  const r = layoutLines([1.0, 2.0], { duration: 10, padStart: 0.5, pause: 0.25, padEnd: 0.5 }, [undefined, 5]);
  assert.deepEqual(r.starts, [0.5, 5]);
  assert.equal(r.duration, 10);
  assert.ok(Math.abs(r.windows[0]![1] - 2.0 / 10) < 1e-9);
  assert.ok(Math.abs(r.windows[1]![0] - 5 / 10) < 1e-9);
  // an at earlier than where the line would start anyway changes nothing
  assert.deepEqual(layoutLines([1.0, 2.0], { padStart: 0.5, pause: 0.25, padEnd: 0.5 }, [0, 1]).starts, [0.5, 1.75]);
  // lines after an at follow it, and the shot still stretches to fit
  const s = layoutLines([1.0, 1.0], { duration: 3, padStart: 0.5, pause: 0.25, padEnd: 0.5 }, [2.5]);
  assert.deepEqual(s.starts, [2.5, 3.75]);
  assert.equal(s.duration, 5.25);
});

test('estimateSeconds approximates speech time from characters', () => {
  assert.equal(estimateSeconds('あいうえお、かきくけこ。', 5), 2);
});

test('writeWav and parseWav round-trip 16-bit mono PCM', () => {
  const f = path.join(os.tmpdir(), `flyover-${process.pid}.wav`);
  const s = new Int16Array([0, 1000, -1000, 32767, -32768]);
  writeWav(f, s, 24000);
  const w = parseWav(fs.readFileSync(f));
  fs.rmSync(f);
  assert.equal(w.rate, 24000);
  assert.deepEqual([...w.samples], [...s]);
  assert.ok(Math.abs(w.seconds - 5 / 24000) < 1e-12);
});

test('phase gives seconds since the overlay appeared and until it leaves', () => {
  assert.deepEqual(phase([0.2, 0.8], 0.5, 10), { since: 3, until: 3, on: true });
  assert.equal(phase([0.2, 0.8], 0.1, 10).on, false);
  assert.deepEqual(phase(undefined, 0.5, 4), { since: 2, until: Infinity, on: true });
  assert.equal(phase([0.2, 1], 0.9, 10).until, Infinity);
});

test('easeOutBack overshoots then settles at 1', () => {
  assert.equal(easeOutBack(0), 0);
  assert.ok(Math.abs(easeOutBack(1) - 1) < 1e-12);
  assert.ok(Math.max(...[0.5, 0.6, 0.7, 0.8].map(easeOutBack)) > 1);
});

test('typeCount reveals characters at a steady rate', () => {
  assert.equal(typeCount('あいうえお', 0, 10), 0);
  assert.equal(typeCount('あいうえお', 0.25, 10), 2);
  assert.equal(typeCount('あいうえお', 9, 10), 5);
});

test('chartGeometry maps points into the plot box and measures the path', () => {
  const g = chartGeometry(
    [['2021-01', 100], ['2021-07', 200], ['2022-01', 150]],
    { w: 200, h: 100, pad: [10, 10, 10, 10], ymin: 100, ymax: 200 },
  );
  assert.deepEqual(g.pts[0], [10, 90]);
  assert.deepEqual(g.pts[1]!.map(Math.round), [Math.round(10 + 180 * (181 / 365)), 10]);
  assert.ok(Math.abs(g.pts[2]![0] - 190) < 1e-9);
  assert.ok(g.length > 180);
  assert.ok(Math.abs(g.cum[2]! - g.length) < 1e-9);
});

test('odometerColumns rolls the ones continuously and carries into higher digits only at the rollover', () => {
  // 1234.5: ones half way from 4 to 5, tens still on 3
  assert.deepEqual(odometerColumns(1234.5, 4), [1, 2, 3, 4.5]);
  // 1299.5: the 9s are rolling over, so tens and hundreds move half a step too
  assert.deepEqual(odometerColumns(1299.5, 4), [1, 2.5, 9.5, 9.5]);
  // whole numbers sit exactly on their digits; columns are padded to the final width
  assert.deepEqual(odometerColumns(7, 3), [0, 0, 7]);
  assert.deepEqual(odometerColumns(19756, 5), [1, 9, 7, 5, 6]);
});

test('counterNumber returns the raw counting value for rolling digits', () => {
  assert.equal(counterNumber({ value: 2000, countUp: [0, 1], countEase: 'linear' }, 0.5), 1000);
  assert.equal(counterNumber({ value: 2000 }, 0.1), 2000);
  assert.equal(counterNumber({ value: '19,756' }, 0.1), null);
});

test('shotCameraKeys: explicit keys win, from/to become a two-key move, a lone end stands in for the other', async () => {
  const { shotCameraKeys } = await import('../src/lib.js');
  const cam = (z: number) => ({ center: [0, 0] as [number, number], zoom: z, pitch: 0, bearing: 0 });
  const keys = [{ t: 0, ...cam(1) }, { t: 0.5, ...cam(2) }, { t: 1, ...cam(3) }];
  assert.equal(shotCameraKeys({ duration: 1, keys }), keys);
  assert.deepEqual(shotCameraKeys({ duration: 1, from: cam(1), to: cam(5) }), [{ t: 0, ...cam(1) }, { t: 1, ...cam(5) }]);
  assert.deepEqual(shotCameraKeys({ duration: 1, to: cam(5) }), [{ t: 0, ...cam(5) }, { t: 1, ...cam(5) }]);
  assert.deepEqual(shotCameraKeys({ duration: 1, from: cam(2) }), [{ t: 0, ...cam(2) }, { t: 1, ...cam(2) }]);
});

test('farZPixels turns a draw distance in metres into MapLibre pixels at the camera zoom and latitude', () => {
  // zoom 0 at the equator: the 512 px world spans the circumference
  assert.ok(Math.abs(farZPixels(40075016.686, 0, 0) - 512) < 1e-6);
  // one zoom level doubles the pixels
  assert.ok(Math.abs(farZPixels(1000, 11, 0) / farZPixels(1000, 10, 0) - 2) < 1e-9);
  // at 60 degrees a metre covers twice the pixels of the equator
  assert.ok(Math.abs(farZPixels(1000, 10, 60) / farZPixels(1000, 10, 0) - 2) < 1e-9);
});

test('curvatureDropM: d^2/2R lowered by refraction k', () => {
  assert.ok(Math.abs(curvatureDropM(102660, 0) - 827.1) < 0.5);
  assert.ok(Math.abs(curvatureDropM(102660, 0.13) - 827.1 * 0.87) < 0.5);
  assert.equal(curvatureDropM(0, 0.13), 0);
});

test('demCurvatureDrops: per-pixel drop of a DEM tile, zero under the origin and growing with distance', () => {
  // the z14 tile holding Fujimizaka, 4x4 samples
  const origin: [number, number] = [139.767368, 35.729886];
  const z = 14;
  const n = 2 ** z;
  const x = Math.floor(((origin[0] + 180) / 360) * n);
  const latR = (origin[1] * Math.PI) / 180;
  const y = Math.floor(((1 - Math.log(Math.tan(latR) + 1 / Math.cos(latR)) / Math.PI) / 2) * n);
  const drops = demCurvatureDrops(z, x, y, 4, origin, 0);
  assert.equal(drops.length, 16);
  assert.ok(Math.max(...drops) < 0.7, 'within one z14 tile (corners up to about 2.8 km away) the drop stays under 0.7 m');
  // the z11 tile (about 20 km) holding Mt Fuji, about 100 km away: some 600 to 1100 m
  const fx = Math.floor(((138.7274 + 180) / 360) * 2048);
  const fl = (35.3606 * Math.PI) / 180;
  const fy = Math.floor(((1 - Math.log(Math.tan(fl) + 1 / Math.cos(fl)) / Math.PI) / 2) * 2048);
  const far = demCurvatureDrops(11, fx, fy, 4, origin, 0);
  assert.ok(Math.min(...far) > 600 && Math.max(...far) < 1100, `far drops ${Math.min(...far)}..${Math.max(...far)}`);
});

test('shotCameraKeys: an eye shot starts the map over the eye (the page then places the camera at it)', () => {
  const keys = shotCameraKeys({ eye: { at: [139.76, 35.72], altitude: 22, bearing: 247, pitch: 91 } });
  assert.equal(keys.length, 2);
  assert.deepEqual(keys[0]!.center, [139.76, 35.72]);
  assert.equal(keys[0]!.bearing, 247);
  assert.ok((keys[0]!.pitch ?? 0) <= 85);
});

test('syntheticHeight: a cone falls linearly from its summit, a mesa is flat to its rim, the ground is 0 m', () => {
  const cone = { at: [139, 35] as [number, number], height: 3000, radiusM: 3000, shape: 'cone' as const };
  const mesa = { at: [140, 35] as [number, number], height: 2000, radiusM: 2000, shape: 'mesa' as const };
  assert.ok(Math.abs(syntheticHeight(139, 35, [cone, mesa]) - 3000) < 1e-6);
  // 1500 m east of the cone's summit: half its height
  const east = 1500 / (111194.93 * Math.cos((35 * Math.PI) / 180));
  assert.ok(Math.abs(syntheticHeight(139 + east, 35, [cone]) - 1500) < 2);
  assert.equal(syntheticHeight(140 + east, 35, [mesa]), 2000);
  assert.equal(syntheticHeight(141, 35, [cone, mesa]), 0);
});

test('floorTileZoom: far tiles are not coarser than the floor, near ones keep the distance rule', () => {
  // the camera's requested zoom 18, the centre 100 m away
  assert.equal(floorTileZoom(18, 100, 100, 11), 18);
  assert.ok(Math.abs(floorTileZoom(18, 100, 1600, 11) - 14) < 1e-9);
  assert.equal(floorTileZoom(18, 100, 100000, 11), 11);
});

test('eyeCentredSource: a straight mercator line from the eye leads to the great-circle point of the same bearing and distance', () => {
  const eye: [number, number] = [139.767368, 35.729886];
  const fuji: [number, number] = [138.727363, 35.360626];
  const near = eyeCentredSource(139.777, 35.733, eye);
  // within a kilometre the warp moves a point by centimetres
  assert.ok(greatCircleM(near.at[0], near.at[1], 139.777, 35.733) < 0.5);
  for (const p of [fuji, [139.767368, 36.65] as [number, number], [140.87, 35.72] as [number, number]]) {
    const { at, distanceM, bearingDeg } = eyeCentredSource(p[0], p[1], eye);
    assert.ok(Math.abs(greatCircleM(eye[0], eye[1], at[0], at[1]) - distanceM) < 1, 'distance');
    assert.ok(Math.abs(gcBearingDeg(eye[0], eye[1], at[0], at[1]) - bearingDeg) < 1e-6, 'bearing');
    // the planar bearing on the mercator plane is the rhumb bearing
    assert.ok(Math.abs(bearingDeg - rhumbBearingDeg(eye[0], eye[1], p[0], p[1])) < 1e-6, 'rhumb');
  }
  // Fuji: the rhumb bearing is 246.42°, the great-circle one 246.73°
  assert.ok(Math.abs(gcBearingDeg(eye[0], eye[1], fuji[0], fuji[1]) - 246.726) < 0.01);
  assert.ok(Math.abs(rhumbBearingDeg(eye[0], eye[1], fuji[0], fuji[1]) - 246.423) < 0.01);
});

test('keyedValue holds the ends and falls back without a value', () => {
  assert.equal(keyedValue(undefined, 1, 7), 7);
  assert.equal(keyedValue([], 1, 7), 7);
  assert.equal(keyedValue([[1, 0], [1, 1]], 1, 7), 0);
  assert.equal(keyedValue([[0, 0], [2, 1], [4, 0]], 3, 7), 0.5);
});

test('colorReliefRamp interpolates elevation and rejects stops that do not rise', () => {
  assert.deepEqual(colorReliefRamp([[10, '#000'], [40, '#fff']]), ['interpolate', ['linear'], ['elevation'], 10, '#000', 40, '#fff']);
  assert.throws(() => colorReliefRamp([[10, '#000']]), /at least 2/);
  assert.throws(() => colorReliefRamp([[10, '#000'], [10, '#fff']]), /rise/);
});

test('entered: a carried-over overlay (enter none) is already in place, a popping one follows its progress', () => {
  assert.equal(entered('none', 0), 1);
  assert.equal(entered('none', 0.3), 1);
  assert.equal(entered(undefined, 0), 0);
  assert.equal(entered(undefined, 0.3), 0.3);
  assert.equal(entered('pop', 0.3), 0.3);
});

test('buildingExaggerationAt: buildings follow the terrain only when there is terrain', () => {
  assert.equal(buildingExaggerationAt({ exaggeration: 2, plateauBuildings: {} }, 0), 2);
  assert.equal(buildingExaggerationAt({ exaggeration: [[0, 1], [10, 3]], plateauBuildings: {} }, 5), 2);
  assert.equal(buildingExaggerationAt({ exaggeration: [[0, 0], [10, 2]], plateauBuildings: {} }, 0), 0);   // flat, still terrain
  assert.equal(buildingExaggerationAt({ exaggeration: 0, plateauBuildings: {} }, 0), 1);                 // no terrain: true heights
  assert.equal(buildingExaggerationAt({ plateauBuildings: {} }, 0), 1);
});

test('barsFrame grows the bars to the first row, then moves length and rank to the next row', () => {
  const values = [[1, 3, 2], [3, 1, 2]];
  const at = (since: number) => barsFrame(values, since, { steps: [2], stepSec: 1, growSec: 1, delay: 0.3 });
  const near = (a: number[], b: number[]) => a.forEach((v, i) => assert.ok(Math.abs(v - b[i]!) < 1e-9, `${a} vs ${b}`));
  near(at(0).len, [0, 0, 0]);
  near(at(0).slot, [2, 0, 1]);
  near(at(1.5).len, [1 / 3, 1, 2 / 3]);
  near(at(2.5).len, [2 / 3, 2 / 3, 2 / 3]);
  near(at(2.5).slot, [1, 1, 1]);
  near(at(5).len, [1, 1 / 3, 2 / 3]);
  near(at(5).slot, [0, 2, 1]);
  assert.equal(at(1.5).step, 0);
  assert.equal(at(5).step, 1);
});

test('barsFrame scales each row to its own maximum with normalize, and keeps input order without sort', () => {
  const f = barsFrame([[10, 5], [1, 2]], 9, { steps: [2], normalize: true, sort: false });
  assert.deepEqual(f.len, [0.5, 1]);
  assert.deepEqual(f.slot, [0, 1]);
});

test('scatterGeometry maps points linearly or on log axes into the plot box', () => {
  const lin = scatterGeometry([[0, 0], [10, 20]], { w: 120, h: 220, pad: [10, 10, 10, 10] });
  assert.deepEqual(lin.pts, [[10, 210], [110, 10]]);
  const lg = scatterGeometry([[1, 1], [10, 10], [100, 100]], { w: 120, h: 120, pad: [10, 10, 10, 10], log: true });
  assert.deepEqual(lg.pts.map((p: number[]) => p.map((v: number) => Math.round(v * 1000) / 1000)), [[10, 110], [60, 60], [110, 10]]);
  assert.equal(Math.round(lg.x(10)), 60);
});
