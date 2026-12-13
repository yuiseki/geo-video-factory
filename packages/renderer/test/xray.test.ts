import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import * as THREE from 'three';
import { applyXray, renderGroup, xrayOptions } from '../src/page/xray.js';

function box(material: THREE.Material = new THREE.MeshStandardMaterial()): THREE.Mesh {
  return new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), material);
}

describe('applyXray', () => {
  it('draws a mesh see-through, front faces, after the rest; depth is kept among x-ray models (the ground depth is cleared)', () => {
    const mesh = box();
    const root = new THREE.Group(); root.add(mesh);
    applyXray(root, { opacity: 0.6 });
    const m = mesh.material as THREE.MeshStandardMaterial;
    assert.equal(m.depthTest, true);
    assert.equal(m.depthWrite, true);
    assert.equal(m.transparent, true);
    assert.equal(m.opacity, 0.6);
    assert.equal(m.side, THREE.FrontSide);
    assert.ok(mesh.renderOrder > 0);
  });

  it('keeps each mesh its own material, so two x-ray tiles can differ', () => {
    const shared = new THREE.MeshStandardMaterial();
    const a = box(shared); const b = box(shared);
    const ra = new THREE.Group(); ra.add(a);
    const rb = new THREE.Group(); rb.add(b);
    applyXray(ra, { opacity: 0.3 });
    applyXray(rb, { opacity: 0.9 });
    assert.equal((a.material as THREE.Material).opacity, 0.3);
    assert.equal((b.material as THREE.Material).opacity, 0.9);
  });
});

describe('xrayOptions', () => {
  it('reads true as the default opacity and an object as given', () => {
    assert.deepEqual(xrayOptions(true), { opacity: 0.7 });
    assert.deepEqual(xrayOptions({ opacity: 0.4 }), { opacity: 0.4 });
    assert.equal(xrayOptions(undefined), undefined);
    assert.equal(xrayOptions(false), undefined);
  });
});

describe('renderGroup', () => {
  it('clears the depth (the ground and the buildings) before drawing an x-ray group, and only then', () => {
    const calls: string[] = [];
    const renderer = { clearDepth: () => calls.push('clear'), render: () => calls.push('render') };
    renderGroup(renderer, new THREE.Scene(), new THREE.Camera(), true);
    renderGroup(renderer, new THREE.Scene(), new THREE.Camera(), false);
    assert.deepEqual(calls, ['clear', 'render', 'render']);
  });
});
