import { addBuildingOutlines, applyFootOpacity, createMotionUniforms, markFeet, patchBuildingMotion, type MotionUniforms } from './terrain-lift.js';
import { applyXray, beginGroup, xrayOptions } from './xray.js';
import * as THREE from 'three';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { isBakedGltf, prepareBakedScene } from './baked-tiles.js';
import { focusBuildings, updateFocus, type FocusGroup } from './building-focus.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { MercatorCoordinate, type Map as MapLibre, type CustomLayerInterface, type CustomRenderMethodInput } from 'maplibre-gl';
import type { PlateauBuildingsConfig } from '../types.js';
import { tileHeightOffset, wgs84Ecef } from './plateau-coordinates.js';
import { applyBuildingAppearance, applyBuildingOpacity, neutralizePbr, resolveIdVariants, setBuildingDepthPass, toStudyModelWhite } from './plateau-materials.js';
import { createPlateauFacadeTextureUniforms, createPlateauRoofUniforms } from './plateau-facade-glsl.js';
import { populatePlateauStreetScene } from './plateau-street-scene.js';
import { createCityProxyMaterial, createCityShadowMaterial, createCityUniforms, type CityRoofPhoto, type CityUniforms } from './city-materials.js';
import { buildingOpacity, cityLight, groupDrawn, keyframeValue, localMeters, paintRadius, revealRadius } from './city-timeline.js';
import { applyCityLight, createCityLightRig, usePhotoNeutralOutput, type CityLightRig } from './city-light-rig.js';

interface ModelTile {
  glb: string;
  kind?: string;
  /** 'enu': positions are local east/up/south meters around the manifest center (city-proxy). */
  frame?: string;
  /** Aerial photo draped on city-proxy roofs. */
  roof_texture?: { image: string; bounds_m: [number, number, number, number] };
  rtc: [number, number, number];
  bytes?: number;
  ids?: string[];
  facade_colors?: (string | null)[];
}

export interface ModelManifest {
  format: 'geo-video-factory.plateau-3d/1';
  center?: [number, number];
  /** Aerial photo for the roofs of untextured PLATEAU buildings, in local meters around center. */
  roof_texture?: { image: string; bounds_m: [number, number, number, number] };
  tiles: ModelTile[];
}

export interface PlateauRenderStats {
  loadedTiles: number;
  totalTiles: number;
  triangles: number;
  drawCalls: number;
  objectCount: number;
}

export function rowBasis(longitude: number, latitude: number): THREE.Matrix4 {
  const lambda = longitude * Math.PI / 180;
  const phi = latitude * Math.PI / 180;
  const east = [-Math.sin(lambda), Math.cos(lambda), 0];
  const north = [-Math.sin(phi) * Math.cos(lambda), -Math.sin(phi) * Math.sin(lambda), Math.cos(phi)];
  const up = [Math.cos(phi) * Math.cos(lambda), Math.cos(phi) * Math.sin(lambda), Math.sin(phi)];
  return new THREE.Matrix4().set(
    east[0]!, east[1]!, east[2]!, 0,
    north[0]!, north[1]!, north[2]!, 0,
    up[0]!, up[1]!, up[2]!, 0,
    0, 0, 0, 1,
  );
}

export function yUpToZUp(): THREE.Matrix4 {
  return new THREE.Matrix4().set(1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1);
}

export async function readManifest(path: string): Promise<{ manifest: ModelManifest; url: URL }> {
  const url = new URL(path, window.location.origin + '/');
  const response = await fetch(url);
  if (!response.ok) throw new Error(`PLATEAU manifest ${response.status}: ${url}`);
  const manifest = await response.json() as ModelManifest;
  if (manifest.format !== 'geo-video-factory.plateau-3d/1' || !Array.isArray(manifest.tiles)) {
    throw new Error('unsupported PLATEAU buildings manifest format');
  }
  if (!manifest.tiles.length) throw new Error('PLATEAU buildings manifest has no tiles');
  return { manifest, url };
}

export function batchUntexturedMeshes(root: THREE.Object3D): void {
  root.updateMatrixWorld(true);
  const identity = new THREE.Matrix4();
  const candidates: THREE.Mesh[] = [];
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh || Array.isArray(mesh.material)) return;
    const mat = mesh.material as THREE.MeshStandardMaterial;
    if (!mat || mat.map) return;
    const batchAttr =
      mesh.geometry.attributes._batchid ??
      mesh.geometry.attributes._BATCHID ??
      mesh.geometry.attributes._FEATURE_ID_0 ??
      mesh.geometry.attributes._feature_id_0;
    if (!mesh.geometry.attributes.position || !batchAttr) return;
    if (!mesh.geometry.attributes._batchid) {
      mesh.geometry.setAttribute('_batchid', batchAttr);
    }
    candidates.push(mesh);
  });
  if (candidates.length <= 16) return;
  const geometries: THREE.BufferGeometry[] = [];
  for (const mesh of candidates) {
    const src = mesh.geometry;
    const geom = new THREE.BufferGeometry();
    geom.setAttribute('position', src.attributes.position!.clone());
    if (src.attributes.normal) geom.setAttribute('normal', src.attributes.normal.clone());
    geom.setAttribute('_batchid', src.attributes._batchid!.clone());
    if (src.index) geom.setIndex(src.index.clone());
    if (!mesh.matrixWorld.equals(identity)) geom.applyMatrix4(mesh.matrixWorld);
    geometries.push(geom);
  }
  const merged = mergeGeometries(geometries, false);
  for (const geom of geometries) geom.dispose();
  if (!merged) return;
  for (const mesh of candidates) {
    mesh.parent?.remove(mesh);
    mesh.geometry.dispose();
    (mesh.material as THREE.Material).dispose();
  }
  root.add(new THREE.Mesh(merged, new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.92, metalness: 0 })));
}

/** glTF facade textures default to no anisotropic filtering: walls seen at a low angle turn to mush. */
export const FACADE_ANISOTROPY = 16;

export function tuneMaterials(root: THREE.Object3D): void {
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    mesh.frustumCulled = false;
    mesh.castShadow = false;
    mesh.receiveShadow = false;
    for (const material of (Array.isArray(mesh.material) ? mesh.material : [mesh.material])) {
      if (!material) continue;
      material.side = THREE.DoubleSide;
      neutralizePbr(material);
      toStudyModelWhite(material);
      const map = (material as THREE.MeshStandardMaterial).map;
      if (map) map.anisotropy = FACADE_ANISOTROPY;
    }
  });
}

export interface PlateauBuildingsLayer {
  stats: () => PlateauRenderStats;
  /** Apply the time-driven reveal and lighting for the frame at `sec`. */
  update: (sec: number) => void;
}

interface BuildingGroup {
  scene: THREE.Scene;
  localToMercator: THREE.Matrix4;
  lights: CityLightRig;
  city: CityUniforms;
  config: PlateauBuildingsConfig;
  currentOpacity: number;
  focus: FocusGroup[];
  motion: MotionUniforms;
  totalTiles: number;
  loadedTiles: () => number;
}

/** One manifest: its own origin, lights and wave uniforms, so several cities can share a render. */
async function loadGroup(config: PlateauBuildingsConfig): Promise<BuildingGroup> {
  const motion = createMotionUniforms();
  const { manifest, url } = await readManifest(config.manifest);
  if (!manifest.center) throw new Error('PLATEAU manifest must define a WGS84 center');
  const center = manifest.center;
  const origin = wgs84Ecef([center[0], center[1], 0]);
  const phi = center[1] * Math.PI / 180;
  const lambda = center[0] * Math.PI / 180;
  const east = [-Math.sin(lambda), Math.cos(lambda), 0];
  const north = [-Math.sin(phi) * Math.cos(lambda), -Math.sin(phi) * Math.sin(lambda), Math.cos(phi)];
  const up = [Math.cos(phi) * Math.cos(lambda), Math.cos(phi) * Math.sin(lambda), Math.sin(phi)];
  const dot = (a: number[], b: number[]) => a[0]! * b[0]! + a[1]! * b[1]! + a[2]! * b[2]!;
  const scene = new THREE.Scene();
  const lights = createCityLightRig();
  scene.add(lights.ambient, lights.sun, lights.fill);
  const city = createCityUniforms();
  const roofUniforms = createPlateauRoofUniforms();
  const facadeUniforms = createPlateauFacadeTextureUniforms();
  const growOrigin = config.reveal ? localMeters(config.reveal.center, center) : [0, 0];
  city.uCityGrowOrigin.value.set(growOrigin[0]!, growOrigin[1]!);
  city.uCityGrowWidth.value = config.reveal?.width ?? 120;
  const draco = new DRACOLoader().setDecoderPath('/node_modules/three/examples/jsm/libs/draco/').setWorkerLimit(2);
  const loader = new GLTFLoader().setDRACOLoader(draco);
  const originMercator = MercatorCoordinate.fromLngLat(center, 0);
  const meterScale = originMercator.meterInMercatorCoordinateUnits();
  const localToMercator = new THREE.Matrix4()
    .makeTranslation(originMercator.x, originMercator.y, originMercator.z)
    .multiply(new THREE.Matrix4().makeScale(meterScale, -meterScale, meterScale));
  const yToZ = yUpToZUp();
  const basis = rowBasis(center[0], center[1]);
  const heightOffset = config.heightOffset ?? 0;
  const workerCount = Math.max(1, Math.min(8, Math.floor(config.workers ?? 3)));
  const loadPhoto = async (image: string) => {
    const texture = await new THREE.TextureLoader().loadAsync(new URL(image, url).href);
    texture.colorSpace = THREE.SRGBColorSpace;
    texture.anisotropy = 8;
    return texture;
  };
  if (manifest.roof_texture && config.appearance !== false) {
    const [x0, y0, x1, y1] = manifest.roof_texture.bounds_m;
    roofUniforms.uPlateauRoofPhoto.value = await loadPhoto(manifest.roof_texture.image);
    roofUniforms.uPlateauRoofMin.value.set(x0, y0);
    roofUniforms.uPlateauRoofSize.value.set(x1 - x0, y1 - y0);
    roofUniforms.uPlateauRoofOn.value = 1;
  }
  if (config.roofPhotoNear) {
    const [w, s, e, n] = config.roofPhotoNear.bbox;
    const [x0, y0] = localMeters([w, s], center);
    const [x1, y1] = localMeters([e, n], center);
    roofUniforms.uPlateauRoofNear.value = await loadPhoto(new URL(config.roofPhotoNear.image, window.location.origin + '/').href);
    roofUniforms.uPlateauRoofNearMin.value.set(x0, y0);
    roofUniforms.uPlateauRoofNearSize.value.set(x1 - x0, y1 - y0);
    roofUniforms.uPlateauRoofNearOn.value = 1;
  }
  if (config.roofPhotoMaxZ !== undefined) roofUniforms.uPlateauRoofMaxZ.value = config.roofPhotoMaxZ;
  await populatePlateauStreetScene(scene, config, center, facadeUniforms);
  let cursor = 0;
  let loadedTiles = 0;
  const focus: FocusGroup[] = [];
  const loadWorker = async () => {
    while (cursor < manifest.tiles.length) {
      const tile = manifest.tiles[cursor++]!;
      const modelUrl = new URL(tile.glb, url).href;
      const gltf = await loader.loadAsync(modelUrl);
      const baked = isBakedGltf(gltf);                 // PLATEAU++ v0.1.0+: the look is in the GLB
      if (!baked) batchUntexturedMeshes(gltf.scene);
      const delta = tile.rtc.map((value, index) => value - origin[index]!) as [number, number, number];
      const localPosition: [number, number, number] = [dot(east, delta), dot(north, delta), dot(up, delta) + tileHeightOffset(tile.kind, heightOffset, tile.frame)];
      const translate = new THREE.Matrix4().makeTranslation(...localPosition);
      gltf.scene.matrixAutoUpdate = false;
      if (tile.frame === 'enu') {
        gltf.scene.matrix.copy(yToZ);
      } else {
        gltf.scene.matrix.copy(translate).multiply(basis).multiply(yToZ);
      }
      if (baked) {
        prepareBakedScene(gltf.scene, city);
      } else if (tile.kind === 'city-proxy' || tile.kind === 'city-shadow') {
        tuneMaterials(gltf.scene);
        let roof: CityRoofPhoto | undefined;
        if (tile.kind === 'city-proxy' && tile.roof_texture) {
          roof = { texture: await loadPhoto(tile.roof_texture.image), bounds: tile.roof_texture.bounds_m };
        }
        const material = tile.kind === 'city-proxy' ? createCityProxyMaterial(roof, city) : createCityShadowMaterial(city);
        gltf.scene.traverse((object) => {
          const mesh = object as THREE.Mesh;
          if (mesh.isMesh) mesh.material = material;
        });
      } else if (config.appearance !== false) {
        tuneMaterials(gltf.scene);
        // No building is left flat: photo textures stay, untextured buildings get a facade and the
        // aerial photo on their roofs as the paint wave passes. appearance: false is untouched PLATEAU.
        const variants = resolveIdVariants(tile.ids, config.facadeTextures?.idVariants);
        applyBuildingAppearance(gltf.scene, tile.facade_colors ?? (tile.ids ?? []).map(() => null), modelUrl, true, { city, roof: roofUniforms, facade: facadeUniforms }, variants, config.roofPhoto === "all");
      } else {
        tuneMaterials(gltf.scene);
      }
      if (config.focus && tile.ids?.length) focus.push(...focusBuildings(gltf.scene, tile.ids, config.focus));
      const xray = xrayOptions(config.xray);
      markFeet(gltf.scene, Boolean(xray));
      if (xray) applyXray(gltf.scene, xray);
      if (config.outline) addBuildingOutlines(gltf.scene, config.outline);
      if (config.opacityByFoot) applyFootOpacity(gltf.scene, config.opacityByFoot);
      patchBuildingMotion(gltf.scene, motion, Boolean(config.opacityByFoot));
      scene.add(gltf.scene);
      loadedTiles++;
    }
  };
  try {
    await Promise.all(Array.from({ length: workerCount }, loadWorker));
  } finally {
    draco.dispose();
  }
  return { scene, localToMercator, lights, city, config, currentOpacity: 1, focus, motion, totalTiles: manifest.tiles.length, loadedTiles: () => loadedTiles };
}

export async function addPlateauBuildings(
  map: MapLibre,
  configs: PlateauBuildingsConfig | PlateauBuildingsConfig[],
  exaggeration: (sec: number) => number = () => 1,
): Promise<PlateauBuildingsLayer> {
  const list = Array.isArray(configs) ? configs : [configs];
  const groups = await Promise.all(list.map((config) => loadGroup(config)));
  let renderer: THREE.WebGLRenderer | undefined;
  const camera = new THREE.Camera();
  const layer: CustomLayerInterface = {
    id: 'plateau-buildings-3d',
    type: 'custom',
    renderingMode: '3d',
    onAdd: (_map, gl) => {
      renderer = new THREE.WebGLRenderer({ canvas: map.getCanvas(), context: gl, antialias: true });
      renderer.localClippingEnabled = true; // focus groups that rise are cut at the ground
      renderer.autoClear = false;
      usePhotoNeutralOutput(renderer);
    },
    render: (_gl, args: CustomRenderMethodInput) => {
      if (!renderer) return;
      const projection = args.defaultProjectionData.mainMatrix as unknown as number[];
      renderer.resetState();
      for (const group of groups) {
        if (!groupDrawn(group.currentOpacity)) continue;
        camera.projectionMatrix.fromArray(projection).multiply(group.localToMercator);
        beginGroup(renderer, Boolean(group.config.xray));
        // faded-by-foot buildings skip the front-surface pass: a faint building in front must not hide a dense one behind
        if (group.currentOpacity < 0.999 && !group.config.opacityByFoot) {
          setBuildingDepthPass(group.scene, true);
          renderer.render(group.scene, camera);
          setBuildingDepthPass(group.scene, false);
          applyBuildingOpacity(group.scene, group.currentOpacity);
          renderer.render(group.scene, camera);
        } else {
          renderer.render(group.scene, camera);
        }
      }
    },
    onRemove: () => {
      renderer?.dispose();
      renderer = undefined;
    },
  };
  const styleLayers = map.getStyle().layers ?? [];
  const firstSymbol = styleLayers.find((item) => item.type === 'symbol')?.id;
  map.addLayer(layer, firstSymbol);
  const rasterLayers = styleLayers.filter((item) => item.type === 'raster').map((item) => item.id);
  const nightKeys = list.find((config) => config.night)?.night;
  const update = (sec: number) => {
    for (const group of groups) {
      group.city.uCityGrowRadius.value = revealRadius(group.config.reveal, sec);
      group.city.uCityPaintRadius.value = paintRadius(group.config.reveal, sec);
      group.motion.uTerrainLift.value = exaggeration(sec) - 1;
      group.motion.uGrowLevel.value = group.config.grow ? keyframeValue(group.config.grow.level, sec) : 1e9;
      group.motion.uGrowWidth.value = group.config.grow?.width ?? 4;
      if (group.config.opacity !== undefined) {
        group.currentOpacity = buildingOpacity(group.config.opacity, sec);
        applyBuildingOpacity(group.scene, group.currentOpacity);
      }
      updateFocus(group.focus, sec);
    }
    if (nightKeys) {
      const night = keyframeValue(nightKeys, sec);
      const light = cityLight(night);
      for (const group of groups) {
        applyCityLight(group.lights, light);
        group.city.uCityWindows.value = light.windows;
        group.city.uCityShadow.value = light.shadow;
        group.city.uCityNight.value = night;
      }
      for (const id of rasterLayers) {
        map.setPaintProperty(id, 'raster-brightness-max', light.mapBrightness);
        map.setPaintProperty(id, 'raster-saturation', light.mapSaturation);
      }
    }
    map.triggerRepaint();
  };
  return {
    update,
    stats: () => ({
      loadedTiles: groups.reduce((sum, group) => sum + group.loadedTiles(), 0),
      totalTiles: groups.reduce((sum, group) => sum + group.totalTiles, 0),
      triangles: renderer?.info.render.triangles ?? 0,
      drawCalls: renderer?.info.render.calls ?? 0,
      objectCount: groups.reduce((sum, group) => sum + group.scene.children.length, 0),
    }),
  };
}
