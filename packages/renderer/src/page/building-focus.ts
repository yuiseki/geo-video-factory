import * as THREE from 'three';
import { buildingOpacity, keyframeValue } from './city-timeline.js';

/**
 * Single buildings by id: made see-through, tinted or taken away over time, the rest of the city untouched. A
 * PLATEAU++ tile is one mesh per material with a feature index per vertex; the triangles of the named buildings move
 * to meshes of their own (sharing the vertex buffers) with their own copy of the material.
 */
export interface BuildingFocus {
  ids: string[];
  /** 0..1, or [seconds, 0..1] keys. 0 hides the buildings. */
  opacity?: number | [number, number][];
  /** A glow in this colour, to point the buildings out. */
  color?: string;
  /**
   * [seconds, 0..1] keys for the colour: 0 the building as loaded, 1 one flat colour (the texture darkened under the
   * glow, so it reads as a marked building rather than coloured windows). Without keys the glow is fixed at 0.6.
   */
  glow?: [number, number][];
  /**
   * [seconds, 0..1] keys: 0 sunk into the ground by the group's height, 1 standing. In between the buildings slide
   * up out of the ground (eased out), cut at the lowest base of the group so nothing shows below it.
   */
  rise?: [number, number][];
}

interface RiseState {
  /** The mesh's own matrix as loaded. */
  matrix: THREE.Matrix4;
  /** World z of the lowest vertex and the world height of the group's triangles. */
  base: number;
  height: number;
}

export interface FocusGroup {
  focus: BuildingFocus;
  meshes: THREE.Mesh[];
  rise?: Map<THREE.Mesh, RiseState>;
}

export function partitionTriangles(
  index: ArrayLike<number> | null,
  vertexCount: number,
  feature: (vertex: number) => number,
  pick: Map<number, number>,
): { keep: number[]; picked: Map<number, number[]> } {
  const keep: number[] = [];
  const picked = new Map<number, number[]>();
  const count = index ? index.length : vertexCount;
  for (let i = 0; i + 2 < count; i += 3) {
    const a = index ? index[i]! : i;
    const b = index ? index[i + 1]! : i + 1;
    const c = index ? index[i + 2]! : i + 2;
    const group = pick.get(Math.round(feature(a)));
    const into = group === undefined ? keep : (picked.get(group) ?? picked.set(group, []).get(group)!);
    into.push(a, b, c);
  }
  return { keep, picked };
}

const FEATURE_ATTRIBUTES = ['_FEATURE_ID_0', '_feature_id_0', '_BATCHID', '_batchid'];

/** Split the named buildings of one tile (its ids in feature order) out of `root`; one group per focus entry. */
export function focusBuildings(root: THREE.Object3D, tileIds: string[], focuses: BuildingFocus[]): FocusGroup[] {
  const groups: FocusGroup[] = focuses.map((focus) => ({ focus, meshes: [] }));
  const pick = new Map<number, number>();
  const position = new Map(tileIds.map((id, i) => [id, i]));
  focuses.forEach((focus, g) => {
    for (const id of focus.ids) {
      const i = position.get(id);
      if (i !== undefined) pick.set(i, g);
    }
  });
  if (!pick.size) return groups;
  const meshes: THREE.Mesh[] = [];
  root.traverse((o) => { if ((o as THREE.Mesh).isMesh) meshes.push(o as THREE.Mesh); });
  for (const mesh of meshes) {
    const geometry = mesh.geometry;
    const attr = FEATURE_ATTRIBUTES.map((name) => geometry.getAttribute(name)).find(Boolean);
    if (!attr || Array.isArray(mesh.material) || geometry.groups.length) continue;
    const { keep, picked } = partitionTriangles(geometry.index?.array ?? null, attr.count, (v) => attr.getX(v), pick);
    if (!picked.size) continue;
    geometry.setIndex(keep);
    for (const [g, triangles] of picked) {
      const part = new THREE.BufferGeometry();
      for (const [name, attribute] of Object.entries(geometry.attributes)) part.setAttribute(name, attribute);
      part.setIndex(triangles);
      const material = (mesh.material as THREE.Material).clone();
      const color = groups[g]!.focus.color;
      if (color && (material as THREE.MeshStandardMaterial).emissive) {
        (material as THREE.MeshStandardMaterial).emissive.set(color);
        (material as THREE.MeshStandardMaterial).emissiveIntensity = groups[g]!.focus.glow ? 0 : 0.6;
        material.userData.baseColor = (material as THREE.MeshStandardMaterial).color.clone();
        // a baked emissive map (lit windows) would print the window pattern in the glow colour
        if (groups[g]!.focus.glow) (material as THREE.MeshStandardMaterial).emissiveMap = null;
      }
      const copy = new THREE.Mesh(part, material);
      copy.position.copy(mesh.position);
      copy.quaternion.copy(mesh.quaternion);
      copy.scale.copy(mesh.scale);
      copy.matrixAutoUpdate = mesh.matrixAutoUpdate;
      copy.matrix.copy(mesh.matrix);
      copy.frustumCulled = false;
      copy.renderOrder = 1;
      mesh.parent!.add(copy);
      groups[g]!.meshes.push(copy);
    }
  }
  return groups;
}

/** World z range of the triangles a mesh draws (its index), with the parents' matrices as they are now. */
function worldZRange(mesh: THREE.Mesh): [number, number] {
  mesh.updateWorldMatrix(true, false);
  const position = mesh.geometry.getAttribute('position');
  const index = mesh.geometry.index;
  const v = new THREE.Vector3();
  let lo = Infinity;
  let hi = -Infinity;
  const n = index ? index.count : position.count;
  for (let i = 0; i < n; i++) {
    v.fromBufferAttribute(position, index ? index.getX(i) : i).applyMatrix4(mesh.matrixWorld);
    lo = Math.min(lo, v.z);
    hi = Math.max(hi, v.z);
  }
  return [lo, hi];
}

/** Sink each mesh of a rising group by (1 - eased rise) of the group's height, along world z, cut at its base. */
function updateRise(group: FocusGroup, sec: number): void {
  const keys = group.focus.rise;
  if (!keys?.length) return;
  if (!group.rise) {
    group.rise = new Map();
    const ranges = group.meshes.map(worldZRange);
    const base = Math.min(...ranges.map((r) => r[0]));
    const height = Math.max(...ranges.map((r) => r[1])) - base;
    for (const mesh of group.meshes) {
      group.rise.set(mesh, { matrix: mesh.matrix.clone(), base, height });
      const material = mesh.material as THREE.Material;
      material.clippingPlanes = [new THREE.Plane(new THREE.Vector3(0, 0, 1), -base)];
    }
  }
  const g = Math.min(1, Math.max(0, keyframeValue(keys, sec)));
  const up = 1 - (1 - g) ** 3;
  for (const [mesh, state] of group.rise) {
    const sink = new THREE.Matrix4().makeTranslation(0, 0, -(1 - up) * state.height);
    const parentWorld = mesh.parent ? (mesh.parent.updateWorldMatrix(true, false), mesh.parent.matrixWorld) : new THREE.Matrix4();
    // world = parentWorld * matrix; we want world' = sink * parentWorld * matrix0
    mesh.matrix.copy(parentWorld).invert().multiply(sink).multiply(parentWorld).multiply(state.matrix);
    mesh.matrixAutoUpdate = false;
    mesh.matrixWorldNeedsUpdate = true;
  }
}

/** Set each group's opacity for time `sec`: see-through below 1, hidden at 0; and its rise out of the ground. */
export function updateFocus(groups: FocusGroup[], sec: number): void {
  for (const group of groups) {
    updateRise(group, sec);
    const opacity = buildingOpacity(group.focus.opacity, sec);
    const glow = group.focus.glow && group.focus.color ? Math.min(1, Math.max(0, keyframeValue(group.focus.glow, sec))) : null;
    for (const mesh of group.meshes) {
      const material = mesh.material as THREE.Material;
      const standard = material as THREE.MeshStandardMaterial;
      if (glow !== null && standard.emissive && material.userData.baseColor) {
        standard.emissiveIntensity = 0.9 * glow;
        standard.color.copy(material.userData.baseColor as THREE.Color).multiplyScalar(1 - glow);
      }
      mesh.visible = opacity > 0.001;
      material.transparent = opacity < 0.999;
      material.opacity = opacity;
      material.depthWrite = opacity >= 0.999;
    }
  }
}
