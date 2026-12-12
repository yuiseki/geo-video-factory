import { test } from 'node:test';
import assert from 'node:assert/strict';
import * as THREE from 'three';
import { focusBuildings, partitionTriangles, updateFocus } from '../src/page/building-focus.js';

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

function tallTile(): THREE.Group {
  // building a: one flat triangle at z 0; building b: a triangle from z 10 (its base) to z 40 (its roof)
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([
    0, 0, 0, 1, 0, 0, 0, 1, 0,
    0, 0, 10, 1, 0, 10, 0, 0, 40,
  ]), 3));
  g.setAttribute('_FEATURE_ID_0', new THREE.BufferAttribute(new Float32Array([0, 0, 0, 1, 1, 1]), 1));
  const root = new THREE.Group();
  root.add(new THREE.Mesh(g, new THREE.MeshStandardMaterial()));
  return root;
}

test('updateFocus: rise keys sink the buildings by their height and slide them up out of the ground', () => {
  const root = tallTile();
  const groups = focusBuildings(root, ['bldg_a', 'bldg_b'], [{ ids: ['bldg_b'], rise: [[0, 0], [2, 1]] }]);
  const mesh = groups[0]!.meshes[0]!;
  const zOffset = () => { mesh.updateMatrixWorld(true); return new THREE.Vector3().setFromMatrixPosition(mesh.matrixWorld).z; };
  updateFocus(groups, 0);
  assert.ok(Math.abs(zOffset() + 30) < 1e-6, 'at rise 0 the roof (z 40) is down at the base (z 10)');
  const plane = (mesh.material as THREE.Material).clippingPlanes![0]!;
  assert.ok(Math.abs(plane.distanceToPoint(new THREE.Vector3(5, 5, 10))) < 1e-6, 'the ground plane is at the base');
  assert.ok(plane.distanceToPoint(new THREE.Vector3(0, 0, 9)) < 0, 'below the base is cut away');
  updateFocus(groups, 1); // rise 0.5, eased out (cubic): 0.875 up
  assert.ok(Math.abs(zOffset() + 30 * 0.125) < 1e-6);
  updateFocus(groups, 2);
  assert.ok(Math.abs(zOffset()) < 1e-6, 'at rise 1 the building stands where it was');
  assert.equal(mesh.visible, true);
});

test('updateFocus: without rise keys a building is not moved or cut', () => {
  const root = tallTile();
  const groups = focusBuildings(root, ['bldg_a', 'bldg_b'], [{ ids: ['bldg_b'], opacity: 0.5 }]);
  updateFocus(groups, 0);
  const mesh = groups[0]!.meshes[0]!;
  mesh.updateMatrixWorld(true);
  assert.equal(new THREE.Vector3().setFromMatrixPosition(mesh.matrixWorld).z, 0);
  assert.ok(!(mesh.material as THREE.Material).clippingPlanes?.length);
});

test('updateFocus: glow keys fade the colour in over time, from the plain building to a flat colour', () => {
  const root = tileScene();
  // PLATEAU++ bakes lit windows as the emissive texture (pp_bake.py)
  (root.children[0] as THREE.Mesh).material = new THREE.MeshStandardMaterial({ emissiveMap: new THREE.Texture() });
  const groups = focusBuildings(root, ['bldg_a', 'bldg_b'], [{ ids: ['bldg_b'], color: '#ff0000', glow: [[0, 0], [2, 1]] }]);
  const m = groups[0]!.meshes[0]!.material as THREE.MeshStandardMaterial;
  assert.equal(m.emissiveMap, null, 'no baked emissive map, which would print lit windows in the colour');
  updateFocus(groups, 0);
  assert.equal(m.emissiveIntensity, 0, 'at glow 0 the building looks as loaded');
  assert.deepEqual(m.color.toArray(), [1, 1, 1]);
  updateFocus(groups, 2);
  assert.ok(m.emissiveIntensity > 0.8, 'at glow 1 the colour shines');
  assert.ok(m.color.r < 0.01, 'and the texture is darkened, so the building reads as one flat colour, not coloured windows');
  updateFocus(groups, 1);
  assert.ok(m.emissiveIntensity > 0 && m.emissiveIntensity < 0.8);
});

test('updateFocus: a colour without glow keys keeps the fixed glow', () => {
  const groups = focusBuildings(tileScene(), ['bldg_a', 'bldg_b'], [{ ids: ['bldg_b'], color: '#ff0000' }]);
  updateFocus(groups, 5);
  const m = groups[0]!.meshes[0]!.material as THREE.MeshStandardMaterial;
  assert.equal(m.emissiveIntensity, 0.6);
  assert.deepEqual(m.color.toArray(), [1, 1, 1]);
});
