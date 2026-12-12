import * as THREE from 'three';
import { keyframeValue } from './city-timeline.js';

/**
 * Buildings that stand on an exaggerated terrain. MapLibre draws the ground at elevation x exaggeration, while a tile's
 * buildings are in metres above sea level; each building (one _BATCHID) is moved up by (exaggeration - 1) x its lowest
 * point, so it keeps its own height and its foot meets the raised ground. A ground shadow (material "city-shadow")
 * is raised vertex by vertex, as the ground is. Scene z is up, in metres above sea level (the PLATEAU height offset
 * already applied); the move is made once on the geometry, so it holds a constant exaggeration only.
 * Each vertex keeps its building's foot (a shadow vertex: its own height), in metres above sea level before the move,
 * as the attribute "foot".
 */
export function liftBuildingsToTerrain(root: THREE.Object3D, exaggeration: number): void {
  const k = exaggeration - 1;
  root.updateMatrixWorld(true);
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    const position = mesh.geometry.getAttribute('position') as THREE.BufferAttribute | undefined;
    if (!position) return;
    const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    const shadow = materials.some((m) => m?.name === 'city-shadow');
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
    if (Math.abs(k) < 1e-9) return;
    // world (0, 0, 1) in the mesh's own frame
    const inverse = new THREE.Matrix3().setFromMatrix4(mesh.matrixWorld).invert();
    const upLocal = new THREE.Vector3(0, 0, 1).applyMatrix3(inverse);
    for (let i = 0; i < position.count; i++) {
      const lift = k * (shadow ? z[i]! : base.get(batch ? batch.getX(i) : 0)!);
      v.fromBufferAttribute(position, i).addScaledVector(upLocal, lift);
      position.setXYZ(i, v.x, v.y, v.z);
    }
    position.needsUpdate = true;
    mesh.geometry.computeBoundingBox();
    mesh.geometry.computeBoundingSphere();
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

/** Faint edge lines on every building mesh (not on ground shadows), drawn without writing depth. */
export function addBuildingOutlines(root: THREE.Object3D, outline: BuildingOutline): void {
  const material = new THREE.LineBasicMaterial({
    color: outline.color ?? '#ffffff', transparent: true, opacity: outline.opacity ?? 0.35, depthWrite: false,
  });
  material.name = 'building-outline';
  const meshes: THREE.Mesh[] = [];
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    if (materials.some((m) => m?.name === 'city-shadow')) return;
    meshes.push(mesh);
  });
  for (const mesh of meshes) mesh.add(new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry, outline.angle ?? 30), material));
}

const patched = new WeakSet<THREE.Material>();

/** Multiplies the fragment alpha by the vertex attribute footAlpha (keeping any patch the material already has). */
function patchFootAlpha(material: THREE.Material): void {
  if (patched.has(material)) return;
  patched.add(material);
  const previous = material.onBeforeCompile;
  const previousKey = material.customProgramCacheKey;
  material.onBeforeCompile = (shader, renderer) => {
    previous.call(material, shader, renderer);
    shader.vertexShader = 'attribute float footAlpha;\nvarying float vFootAlpha;\n'
      + shader.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvFootAlpha = footAlpha;');
    shader.fragmentShader = 'varying float vFootAlpha;\n'
      + shader.fragmentShader.replace('#include <dithering_fragment>', '#include <dithering_fragment>\ngl_FragColor.a *= vFootAlpha;');
  };
  material.customProgramCacheKey = () => previousKey.call(material) + '|footAlpha';
  material.transparent = true;
  material.depthWrite = false;
  material.needsUpdate = true;
}

/**
 * Buildings faded by how deep they stand: keys [[foot metres, opacity 0..1], ...] (held at the ends) give each
 * building an alpha from its foot (the "foot" attribute liftBuildingsToTerrain leaves). Outlines added by
 * addBuildingOutlines fade with the building they belong to. Multiplies the group opacity.
 */
export function applyFootOpacity(root: THREE.Object3D, keys: [number, number][]): void {
  const meshes: THREE.Mesh[] = [];
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (mesh.isMesh && mesh.geometry.getAttribute('foot')) meshes.push(mesh);
  });
  const key = (x: number, y: number, z: number) => `${x.toFixed(3)},${y.toFixed(3)},${z.toFixed(3)}`;
  for (const mesh of meshes) {
    const foot = mesh.geometry.getAttribute('foot');
    const position = mesh.geometry.getAttribute('position');
    const alpha = new Float32Array(foot.count);
    const byPosition = new Map<string, number>();
    for (let i = 0; i < foot.count; i++) {
      alpha[i] = keyframeValue(keys, foot.getX(i));
      byPosition.set(key(position.getX(i), position.getY(i), position.getZ(i)), alpha[i]!);
    }
    mesh.geometry.setAttribute('footAlpha', new THREE.BufferAttribute(alpha, 1));
    for (const m of Array.isArray(mesh.material) ? mesh.material : [mesh.material]) patchFootAlpha(m);
    for (const child of mesh.children) {
      const line = child as THREE.LineSegments;
      if (!line.isLineSegments) continue;
      const p = line.geometry.getAttribute('position');
      const a = new Float32Array(p.count);
      for (let i = 0; i < p.count; i++) a[i] = byPosition.get(key(p.getX(i), p.getY(i), p.getZ(i))) ?? 0;
      line.geometry.setAttribute('footAlpha', new THREE.BufferAttribute(a, 1));
      // each mesh's outline gets its own material, since the patch needs the attribute on every geometry it draws
      line.material = (line.material as THREE.LineBasicMaterial).clone();
      patchFootAlpha(line.material);
    }
  }
}
