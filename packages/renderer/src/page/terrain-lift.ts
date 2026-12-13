import * as THREE from 'three';
import { keyframeValue } from './city-timeline.js';

/**
 * Buildings that move with the ground and grow or wither, worked out in the shader so both can change every frame.
 *
 * MapLibre draws the ground at elevation x exaggeration, while a tile's buildings are in metres above sea level. Each
 * building (one _BATCHID) knows its foot, its lowest point in world height (markFeet). A vertex at world height h
 * moves up by buildingShift(foot, h, lift, grow): lift = exaggeration - 1 puts the foot on the raised ground and keeps
 * the building's height; grow (0..1) scales the height above the foot, 0 being flat. grow comes from a level in metres:
 * buildings whose foot is below the level stand (growOf). A ground shadow (material "city-shadow") is its own foot,
 * vertex by vertex, so it lies on the raised ground and goes with the buildings above the level.
 * Scene z is up, in metres above sea level (the PLATEAU height offset already applied); tile nodes only turn and move.
 */

/** Metres to move a vertex at world height h up, for a building whose foot is at foot. */
export function buildingShift(foot: number, h: number, lift: number, grow: number): number {
  return lift * foot + (h - foot) * (grow - 1);
}

/** How far a building whose foot is at foot has grown, 0..1, with the level at level and a front width metres wide. */
export function growOf(foot: number, level: number, width: number): number {
  return Math.min(1, Math.max(0, (level - foot) / width));
}

function isShadow(mesh: THREE.Mesh): boolean {
  const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
  return materials.some((m) => m?.name === 'city-shadow');
}

/**
 * Sets the attribute "foot" on every mesh: its building's lowest world height (a shadow vertex: its own height).
 * perVertex gives every vertex its own height, so the lift scales all heights by the exaggeration: what lies under the
 * ground (an x-ray tunnel or tank) stays as deep below the raised ground as the ground was raised.
 */
export function markFeet(root: THREE.Object3D, perVertex = false): void {
  root.updateMatrixWorld(true);
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    const position = mesh.geometry.getAttribute('position') as THREE.BufferAttribute | undefined;
    if (!position) return;
    const shadow = perVertex || isShadow(mesh);
    const batch = mesh.geometry.getAttribute('_batchid') ?? mesh.geometry.getAttribute('_BATCHID');
    const v = new THREE.Vector3();
    const z = new Float64Array(position.count);
    for (let i = 0; i < position.count; i++) z[i] = v.fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld).z;
    const base = new Map<number, number>();
    if (!shadow) {
      for (let i = 0; i < position.count; i++) {
        const id = batch ? batch.getX(i) : 0;
        base.set(id, Math.min(base.get(id) ?? Infinity, z[i]!));
      }
    }
    const foot = new Float32Array(position.count);
    for (let i = 0; i < position.count; i++) foot[i] = shadow ? z[i]! : base.get(batch ? batch.getX(i) : 0)!;
    mesh.geometry.setAttribute('foot', new THREE.BufferAttribute(foot, 1));
  });
}

export interface BuildingOutline {
  /** CSS colour of the edges. Defaults to white. */
  color?: string;
  /** Edge opacity (0..1). Defaults to 0.35. */
  opacity?: number;
  /** Faces meeting at more than this angle (degrees) get an edge. Defaults to 30. */
  angle?: number;
}

const positionKey = (p: THREE.BufferAttribute | THREE.InterleavedBufferAttribute, i: number) =>
  `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`;

/** Faint edge lines on every building mesh (not on ground shadows), drawn without writing depth; they keep the foot. */
export function addBuildingOutlines(root: THREE.Object3D, outline: BuildingOutline): void {
  const material = new THREE.LineBasicMaterial({
    color: outline.color ?? '#ffffff', transparent: true, opacity: outline.opacity ?? 0.35, depthWrite: false,
  });
  material.name = 'building-outline';
  const meshes: THREE.Mesh[] = [];
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (mesh.isMesh && !isShadow(mesh)) meshes.push(mesh);
  });
  for (const mesh of meshes) {
    const edges = new THREE.EdgesGeometry(mesh.geometry, outline.angle ?? 30);
    const foot = mesh.geometry.getAttribute('foot');
    if (foot) {
      const position = mesh.geometry.getAttribute('position');
      const byPosition = new Map<string, number>();
      for (let i = 0; i < position.count; i++) byPosition.set(positionKey(position, i), foot.getX(i));
      const p = edges.getAttribute('position');
      const lineFoot = new Float32Array(p.count);
      for (let i = 0; i < p.count; i++) lineFoot[i] = byPosition.get(positionKey(p, i)) ?? 0;
      edges.setAttribute('foot', new THREE.BufferAttribute(lineFoot, 1));
    }
    mesh.add(new THREE.LineSegments(edges, material));
  }
}

/**
 * Buildings faded by how deep they stand: keys [[foot metres, opacity 0..1], ...] (held at the ends) give each
 * building and its outline the attribute footAlpha. patchBuildingMotion(..., true) multiplies it into the alpha.
 */
export function applyFootOpacity(root: THREE.Object3D, keys: [number, number][]): void {
  root.traverse((object) => {
    const geometry = (object as THREE.Mesh).geometry as THREE.BufferGeometry | undefined;
    const foot = geometry?.getAttribute('foot');
    if (!geometry || !foot || !((object as THREE.Mesh).isMesh || (object as THREE.LineSegments).isLineSegments)) return;
    const alpha = new Float32Array(foot.count);
    for (let i = 0; i < foot.count; i++) alpha[i] = keyframeValue(keys, foot.getX(i));
    geometry.setAttribute('footAlpha', new THREE.BufferAttribute(alpha, 1));
  });
}

export interface MotionUniforms {
  /** exaggeration - 1 */
  uTerrainLift: { value: number };
  /** metres above sea level: buildings with their foot below it stand */
  uGrowLevel: { value: number };
  /** metres over which a building grows as the level passes its foot */
  uGrowWidth: { value: number };
}

export function createMotionUniforms(): MotionUniforms {
  return { uTerrainLift: { value: 0 }, uGrowLevel: { value: 1e9 }, uGrowWidth: { value: 4 } };
}

const patched = new WeakSet<THREE.Material>();

function patchMaterial(material: THREE.Material, uniforms: MotionUniforms, footAlpha: boolean): void {
  if (patched.has(material)) return;
  patched.add(material);
  const previous = material.onBeforeCompile;
  const previousKey = material.customProgramCacheKey;
  material.onBeforeCompile = (shader, renderer) => {
    previous.call(material, shader, renderer);
    Object.assign(shader.uniforms, uniforms);
    shader.vertexShader = `attribute float foot;
uniform float uTerrainLift;
uniform float uGrowLevel;
uniform float uGrowWidth;
varying float vGrow;
${footAlpha ? 'attribute float footAlpha;\nvarying float vFootAlpha;\n' : ''}` + shader.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
// tile nodes only turn and move, so the transpose turns world up into the mesh's own frame
vec3 bmUp = transpose(mat3(modelMatrix)) * vec3(0.0, 0.0, 1.0);
float bmHeight = (modelMatrix * vec4(transformed, 1.0)).z;
vGrow = clamp((uGrowLevel - foot) / uGrowWidth, 0.0, 1.0);
float bmShift = uTerrainLift * foot + (bmHeight - foot) * (vGrow - 1.0);
transformed += bmUp * bmShift;
${footAlpha ? 'vFootAlpha = footAlpha;' : ''}`);
    shader.fragmentShader = `varying float vGrow;\n${footAlpha ? 'varying float vFootAlpha;\n' : ''}`
      + shader.fragmentShader.replace('#include <dithering_fragment>', `#include <dithering_fragment>
if (vGrow < 0.01) discard;
${footAlpha ? 'gl_FragColor.a *= vFootAlpha;' : ''}`);
  };
  material.customProgramCacheKey = () => `${previousKey.call(material)}|motion${footAlpha ? '-alpha' : ''}`;
  if (footAlpha) {
    material.transparent = true;
    material.depthWrite = false;
  }
  material.needsUpdate = true;
}

/** Moves every mesh and outline that has a foot in the shader (see the top of this file); footAlpha fades them too. */
export function patchBuildingMotion(root: THREE.Object3D, uniforms: MotionUniforms, footAlpha = false): void {
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!(mesh.isMesh || (object as THREE.LineSegments).isLineSegments) || !mesh.geometry.getAttribute('foot')) return;
    mesh.frustumCulled = false;                          // the bounds do not know the shader's move
    for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) patchMaterial(m, uniforms, footAlpha);
  });
}
