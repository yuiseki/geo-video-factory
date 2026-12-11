import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import { focusBuildings, partitionTriangles } from '../src/page/building-focus.js';

test('partitionTriangles: triangles go to the focus group of their first vertex, the rest are kept', () => {
  // 3 triangles, indexed; features per vertex: tri0 -> 0, tri1 -> 1, tri2 -> 2
  const index = [0, 1, 2, 3, 4, 5, 6, 7, 8];
  const feature = [0, 0, 0, 1, 1, 1, 2, 2, 2];
  const { keep, picked } = partitionTriangles(index, 9, (v) => feature[v]!, new Map([[1, 0], [2, 1]]));
  assert.deepEqual(keep, [0, 1, 2]);
  assert.deepEqual(picked.get(0), [3, 4, 5]);
  assert.deepEqual(picked.get(1), [6, 7, 8]);
  // non-indexed geometry: vertex order is the triangle order
  const flat = partitionTriangles(null, 6, (v) => (v < 3 ? 5 : 7), new Map([[7, 0]]));
  assert.deepEqual(flat.keep, [0, 1, 2]);
  assert.deepEqual(flat.picked.get(0), [3, 4, 5]);
});

function tileScene(): THREE.Group {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(18), 3));
  g.setAttribute('_FEATURE_ID_0', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 1, 1, 1]), 1));
  const root = new THREE.Group();
  root.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial()));
  return root;
}

test('focusBuildings: a named building becomes its own mesh with its own material, the rest stays', () => {
  const root = tileScene();
  const groups = focusBuildings(root, ['bldg_a', 'bldg_b'], [{ ids: ['bldg_b'], color: '#ff0000' }]);
  const meshes: THREE.Mesh[] = [];
  root.traverse((o) => { if ((o as THREE.Mesh).isMesh) meshes.push(o as THREE.Mesh); });
  assert.equal(meshes.length, 2);
  assert.deepEqual(Array.from(meshes[0]!.geometry.index!.array), [0, 1, 2]);
  assert.equal(groups[0]!.meshes.length, 1);
  const focused = groups[0]!.meshes[0]!;
  assert.deepEqual(Array.from(focused.geometry.index!.array), [3, 4, 5]);
  assert.notEqual(focused.material, meshes[0]!.material);
  assert.equal((focused.material as THREE.MeshStandardMaterial).emissive.getHexString(), 'ff0000');
});

test('focusBuildings: a tile without the named buildings is left as it is', () => {
  const root = tileScene();
  const before = (root.children[0] as THREE.Mesh).geometry;
  const groups = focusBuildings(root, ['bldg_a', 'bldg_b'], [{ ids: ['bldg_x'] }]);
  assert.equal(groups[0]!.meshes.length, 0);
  assert.equal((root.children[0] as THREE.Mesh).geometry, before);
  assert.equal(root.children.length, 1);
});
