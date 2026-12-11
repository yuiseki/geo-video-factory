import * as THREE from 'three';
import { buildingOpacity } from './city-timeline.js';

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
}

export interface FocusGroup {
  focus: BuildingFocus;
  meshes: THREE.Mesh[];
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
        (material as THREE.MeshStandardMaterial).emissiveIntensity = 0.6;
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

/** Set each group's opacity for time `sec`: see-through below 1, hidden at 0. */
export function updateFocus(groups: FocusGroup[], sec: number): void {
  for (const group of groups) {
    const opacity = buildingOpacity(group.focus.opacity, sec);
    for (const mesh of group.meshes) {
      const material = mesh.material as THREE.Material;
      mesh.visible = opacity > 0.001;
      material.transparent = opacity < 0.999;
      material.opacity = opacity;
      material.depthWrite = opacity >= 0.999;
    }
  }
}
