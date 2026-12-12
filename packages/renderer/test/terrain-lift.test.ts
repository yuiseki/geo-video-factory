import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import * as THREE from 'three';
import { addBuildingOutlines, applyFootOpacity, liftBuildingsToTerrain } from '../src/page/terrain-lift.js';

/** Two buildings in one mesh, told apart by _BATCHID: (base, top) = (10, 40) and (20, 30), z up. */
function twoBuildings(): THREE.Mesh {
  const z = [10, 40, 10, 20, 30, 20];
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(z.flatMap((v, i) => [i, 0, v]), 3));
  geometry.setAttribute('_batchid', new THREE.Float32BufferAttribute([0, 0, 0, 1, 1, 1], 1));
  return new THREE.Mesh(geometry, new THREE.MeshBasicMaterial());
}

function worldZ(mesh: THREE.Mesh): number[] {
  mesh.updateMatrixWorld(true);
  const p = mesh.geometry.getAttribute('position');
  return Array.from({ length: p.count }, (_, i) => new THREE.Vector3().fromBufferAttribute(p, i).applyMatrix4(mesh.matrixWorld).z);
}

describe('liftBuildingsToTerrain', () => {
  it('raises each building by (exaggeration - 1) x its own base, keeping its height', () => {
    const mesh = twoBuildings();
    const root = new THREE.Group(); root.add(mesh);
    liftBuildingsToTerrain(root, 2);
    assert.deepEqual(worldZ(mesh).map((v) => Math.round(v * 1000) / 1000), [20, 50, 20, 40, 50, 40]);
  });

  it('works in world space when the tile is stored Y-up and turned by its node', () => {
    const mesh = twoBuildings();
    const p = mesh.geometry.getAttribute('position');
    for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i), p.getZ(i), -p.getY(i));   // to Y-up
    const node = new THREE.Group();
    node.matrixAutoUpdate = false;
    node.matrix.set(1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1);                      // Y-up to Z-up
    node.add(mesh);
    const root = new THREE.Group(); root.add(node);
    liftBuildingsToTerrain(root, 1.5);
    assert.deepEqual(worldZ(mesh).map((v) => Math.round(v * 1000) / 1000), [15, 45, 15, 30, 40, 30]);
  });

  it('lays a ground shadow on the raised terrain vertex by vertex', () => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 10, 1, 0, 30, 0, 1, 20], 3));
    const material = new THREE.MeshBasicMaterial(); material.name = 'city-shadow';
    const mesh = new THREE.Mesh(geometry, material);
    const root = new THREE.Group(); root.add(mesh);
    liftBuildingsToTerrain(root, 2);
    assert.deepEqual(worldZ(mesh), [20, 60, 40]);
  });

  it('leaves everything alone at exaggeration 1', () => {
    const mesh = twoBuildings();
    const root = new THREE.Group(); root.add(mesh);
    liftBuildingsToTerrain(root, 1);
    assert.deepEqual(worldZ(mesh), [10, 40, 10, 20, 30, 20]);
  });
});

describe('addBuildingOutlines', () => {
  it('adds faint edge lines under every building mesh, and none under shadows', () => {
    const box = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial());
    const shadowMaterial = new THREE.MeshBasicMaterial(); shadowMaterial.name = 'city-shadow';
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), shadowMaterial);
    const root = new THREE.Group(); root.add(box, shadow);
    addBuildingOutlines(root, { color: '#ffffff', opacity: 0.3 });
    const lines = box.children.filter((c) => (c as THREE.LineSegments).isLineSegments) as THREE.LineSegments[];
    assert.equal(lines.length, 1);
    assert.equal(lines[0]!.geometry.getAttribute('position').count, 24);                 // 12 edges of a cube
    const material = lines[0]!.material as THREE.LineBasicMaterial;
    assert.equal(material.transparent, true);
    assert.equal(material.opacity, 0.3);
    assert.equal(material.depthWrite, false);
    assert.equal(shadow.children.length, 0);
  });
});

describe('applyFootOpacity', () => {
  it('fades each building by the height of its foot, before any lift, and fades its outline with it', () => {
    const mesh = twoBuildings();                       // feet at 10 and 20 m
    const root = new THREE.Group(); root.add(mesh);
    liftBuildingsToTerrain(root, 2);
    addBuildingOutlines(root, { opacity: 0.5 });
    applyFootOpacity(root, [[10, 1], [30, 0]]);
    assert.deepEqual(Array.from(mesh.geometry.getAttribute('footAlpha').array), [1, 1, 1, 0.5, 0.5, 0.5]);
    const material = mesh.material as THREE.MeshBasicMaterial;
    assert.equal(material.transparent, true);
    assert.equal(material.depthWrite, false);
    const line = mesh.children[0] as THREE.LineSegments;
    const alpha = Array.from(line.geometry.getAttribute('footAlpha').array as Float32Array);
    assert.ok(alpha.length > 0 && alpha.every((a) => a === 1 || a === 0.5));
  });

  it('multiplies the fragment alpha in the shader', () => {
    const mesh = twoBuildings();
    const root = new THREE.Group(); root.add(mesh);
    liftBuildingsToTerrain(root, 1);
    applyFootOpacity(root, [[10, 1], [30, 0]]);
    const shader = { vertexShader: 'void main() {\n#include <begin_vertex>\n}', fragmentShader: 'void main() {\n#include <dithering_fragment>\n}', uniforms: {} };
    (mesh.material as THREE.Material).onBeforeCompile(shader as never, undefined as never);
    assert.match(shader.vertexShader, /attribute float footAlpha;[\s\S]*vFootAlpha = footAlpha;/);
    assert.match(shader.fragmentShader, /gl_FragColor\.a \*= vFootAlpha;/);
  });
});
