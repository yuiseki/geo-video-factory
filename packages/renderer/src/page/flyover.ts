// Browser entry point: coordinates map setup and deterministic frame rendering.
import { creditBoxStyle, creditText, overlapPairs, type OverlayBox } from '../overlay-position.js';
import * as maplibregl from 'maplibre-gl';
import { cameraAt, locate, shotCameraKeys } from '../lib.js';
import { farZPixels, floorTileZoom } from '../earth.js';
import { buildingExaggerationAt, exaggerationAt, keyedValue } from '../terrain.js';
import type { Shot, ShotSpec } from '../types.js';
import { buildMapStyle } from './map-style.js';
import { registerMapProtocols } from './map-protocols.js';
import type { MapLibreMap } from './map-types.js';
import { preloadChoroplethLabels } from './choropleth-dom.js';
import { configureOverlayRenderer, drawOverlays, setOverlayTime } from './overlays.js';
import { addPlateauBuildings, type PlateauBuildingsLayer } from './plateau-buildings.js';
import { circleUv, vfxInAt } from '../vfx-in.js';
import { createShotVfx, type ShotVfx } from './shot-vfx.js';

let map: MapLibreMap;
let spec: ShotSpec;
let overlayEl: HTMLElement;
let buildings: PlateauBuildingsLayer | undefined;
let shotVfx: ShotVfx | undefined;

function settle(timeoutMs = 40000): Promise<'idle' | 'timeout'> {
  return new Promise((resolve) => {
    const timer = setTimeout(() => resolve('timeout'), timeoutMs);
    map.once('idle', () => {
      clearTimeout(timer);
      resolve('idle');
    });
    map.triggerRepaint();
  });
}

const scale = () => (spec.width ?? 1920) / 1920;

async function init(s: ShotSpec): Promise<'idle' | 'timeout'> {
  spec = s;
  overlayEl = document.getElementById('overlay')!;
  const tintEl = document.getElementById('tint')!;
  const stage = document.getElementById('stage')!;
  stage.style.transform = `scale(${scale()})`;
  const mapEl = document.getElementById('map')!;
  Object.assign(mapEl.style, {
    width: (spec.width ?? 1920) + 'px',
    height: (spec.height ?? 1080) + 'px',
    transform: `scale(${1 / scale()})`,
    transformOrigin: '0 0',
  });
  if (spec.layer === 'map') {
    // the picture only: decorations are rendered as their own layer and laid over at the end
    for (const id of ['overlay', 'tint', 'credit']) document.getElementById(id)!.style.display = 'none';
  } else if (spec.layer === 'overlay') {
    document.documentElement.style.background = 'transparent';
    document.body.style.background = 'transparent';
    stage.style.background = 'transparent';
    mapEl.style.visibility = 'hidden';
  }
  registerMapProtocols(undefined, { curvature: spec.earthCurvature, synthetic: spec.syntheticPeaks, eyeCentred: spec.eyeCentred });
  const style = buildMapStyle(spec);
  const creditEl = document.getElementById('credit')!;
  creditEl.textContent = creditText([...style.credits, ...(spec.credits ?? [])], !!spec.creditBar);
  if (spec.creditBar) {
    // One line across the frame: shrink the type until the whole line fits (not below 9px).
    Object.assign(creditEl.style, creditBoxStyle(true, false, false), { fontSize: '13px' });
    for (let px = 13; px > 9 && creditEl.scrollWidth > creditEl.clientWidth; px--) creditEl.style.fontSize = `${px - 1}px`;
  }
  const { credits: _credits, ...mapStyle } = style;
  const first = cameraAt(shotCameraKeys(spec.shots[0]!), 0);
  map = new maplibregl.Map({
    container: 'map',
    style: mapStyle as unknown as maplibregl.StyleSpecification,
    center: first.center,
    zoom: first.zoom + (spec.zoomOffset ?? 0),
    pitch: first.pitch,
    bearing: first.bearing,
    maxPitch: spec.maxPitch ?? 85,
    // an eye camera sets the centre's own elevation; clamping it to the ground would move the eye
    centerClampedToGround: !spec.shots.some((shot) => shot.eye),
    interactive: false,
    fadeDuration: 0,
    attributionControl: false,
    canvasContextAttributes: { preserveDrawingBuffer: true, antialias: true },
    pixelRatio: 1,
  }) as unknown as MapLibreMap;
  if (spec.fov !== undefined) {
    map.setVerticalFieldOfView(spec.fov);
  }
  if (spec.cameraPadding) {
    const padding = spec.cameraPadding;
    map.setPadding({
      top: (padding.top ?? 0) * scale(),
      right: (padding.right ?? 0) * scale(),
      bottom: (padding.bottom ?? 0) * scale(),
      left: (padding.left ?? 0) * scale(),
    });
  }
  configureOverlayRenderer({ map, spec, overlayEl, tintEl });
  await Promise.all([new Promise<void>((resolve) => map.once('load', resolve)), preloadChoroplethLabels(spec)]);
  if (spec.demTileZoomFloor !== undefined) {
    // every source: the terrain mesh is built per drawn tile (the photo's), the DEM only textures it
    const floor = spec.demTileZoomFloor;
    const real = map as unknown as maplibregl.Map;
    for (const id of Object.keys(real.getStyle().sources)) {
      const source = real.getSource(id) as unknown as { calculateTileZoom?: unknown } | undefined;
      if (!source) continue;
      source.calculateTileZoom = (z: number, toTile2d: number, toTileZ: number, toCenter3d: number) =>
        floorTileZoom(z, toCenter3d, Math.hypot(toTile2d, toTileZ), floor);
    }
  }
  if (spec.terrainMeshSize) {
    // MapLibre's terrain mesh resolution is internal; set it before the first terrain tile is drawn
    const terrain = (map as unknown as { terrain?: { meshSize: number; _meshCache: Record<string, unknown> } }).terrain;
    if (terrain) {
      terrain.meshSize = Math.min(250, spec.terrainMeshSize);
      terrain._meshCache = {};
    }
  }
  if (spec.plateauBuildings) {
    // buildings stand on the raised ground, frame by frame
    buildings = await addPlateauBuildings(map as unknown as maplibregl.Map, spec.plateauBuildings, (sec) => buildingExaggerationAt(spec, sec));
  }
  // the decoration layer has no map to transition
  if (spec.layer !== 'overlay' && spec.shots.some((shot) => shot.vfxIn)) {
    const real = map as unknown as maplibregl.Map;
    shotVfx = await createShotVfx(real.getCanvas(), real.getContainer());
  }
  return settle();
}

function jumpToShot(index: number, t: number): void {
  const shot = spec.shots[index]!;
  if (shot.eye) {
    const real = map as unknown as maplibregl.Map;
    const e = shot.eye;
    real.jumpTo(real.calculateCameraOptionsFromCameraLngLatAltRotation(e.at, e.altitude, e.bearing, e.pitch));
    if (spec.drawDistanceM) extendDrawDistance(spec.drawDistanceM);
    return;
  }
  const cam = cameraAt(shotCameraKeys(shot), t, shot.ease ?? 'inOut', {
    path: shot.path,
    curve: shot.curve,
    width: spec.width,
    height: spec.height,
  });
  map.jumpTo({ ...cam, zoom: cam.zoom + (spec.zoomOffset ?? 0) });
  if (spec.drawDistanceM) extendDrawDistance(spec.drawDistanceM);
}

interface DepthRangeTransform {
  height: number;
  zoom: number;
  center: { lat: number };
  overrideNearFarZ(nearZ: number, farZ: number): void;
}

/** Push the far plane out to `metres` (the tile cover follows the frustum); the near plane stays MapLibre's own. */
function extendDrawDistance(metres: number): void {
  // MapLibre 6 keeps the drawn transform on its internal camera (not in the public typings); overrideNearFarZ is the
  // transform's own way to set the depth range
  const tr = (map as unknown as { _camera: { transform: DepthRangeTransform } })._camera.transform;
  tr.overrideNearFarZ(tr.height / 50, farZPixels(metres, tr.zoom, tr.center.lat));
}

/** Where a `circle` transition opens from, in shader coordinates, at the current camera. */
function vfxCenter(shot: Shot): [number, number] | undefined {
  const at = shot.vfxIn?.type === 'circle' ? shot.vfxIn.params?.at : undefined;
  if (!Array.isArray(at)) return undefined;
  const canvas = (map as unknown as maplibregl.Map).getCanvas();
  return circleUv(map.project(at as [number, number]), canvas.clientWidth, canvas.clientHeight);
}

async function frame(sec: number): Promise<'idle' | 'timeout'> {
  setOverlayTime(sec);
  const { index, t } = locate(spec.shots, sec);
  const shot = spec.shots[index]!;
  const vfxIn = shotVfx ? vfxInAt(spec.shots, sec) : null;
  if (shotVfx && vfxIn && !shotVfx.holds(vfxIn.index)) {
    // the previous shot's last frame, once per transition in each worker
    const prev = spec.shots[vfxIn.prevIndex]!;
    jumpToShot(vfxIn.prevIndex, 1);
    buildings?.update(sec - vfxIn.x * vfxIn.duration);
    drawOverlays(vfxIn.prevIndex, prev, 1, 'map');
    await settle();
    await shotVfx.hold(vfxIn.index, shot.vfxIn!, vfxIn.duration);
  }
  jumpToShot(index, t);
  if (Array.isArray(spec.exaggeration) && spec.exaggeration.some(([, v]) => v > 0)) map.setTerrain({ source: 'dem', exaggeration: exaggerationAt(spec, sec) });
  if (Array.isArray(spec.colorRelief?.opacity)) map.setPaintProperty('relief-tint', 'color-relief-opacity', keyedValue(spec.colorRelief.opacity, sec, 1));
  buildings?.update(sec);
  drawOverlays(index, shot, t, 'map');
  const result = await settle();
  if (vfxIn) await shotVfx!.mix(vfxIn.x, sec, vfxCenter(shot));
  else shotVfx?.clear();
  drawOverlays(index, shot, t, 'dom');
  await Promise.all([...overlayEl.querySelectorAll('img')].map((image) => image.decode().catch(() => console.error('panel image failed: ' + image.src))));
  return result;
}

function totalSeconds(): number {
  return spec.shots.reduce((sum, shot) => sum + (shot.duration ?? 0), 0);
}

/** Text overlapping other text or a picture in the current frame (render.ts --check-label-overlap). */
function overlaps(): [string, string][] {
  const root = document.getElementById('overlay');
  const boxes: OverlayBox[] = [...document.querySelectorAll('#overlay .o')].map((e) => {
    let opacity = 1;
    for (let n: Element | null = e; n && n !== root; n = n.parentElement) opacity *= Number(getComputedStyle(n).opacity);
    const r = e.getBoundingClientRect();
    return { kind: e.classList[1] ?? '', text: e.textContent ?? '', opacity, rect: { left: r.left, top: r.top, right: r.right, bottom: r.bottom } };
  });
  return overlapPairs(boxes);
}

(window as unknown as Record<string, unknown>).FLY = { init, frame, totalSeconds, overlaps, get map() { return map; }, get plateauStats() { return buildings?.stats(); } };
(window as unknown as Record<string, unknown>).FLY_READY = true;
