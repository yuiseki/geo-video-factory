import assert from 'node:assert/strict';
import { describe, it } from 'node:test';
import * as THREE from 'three';
import {
  addBuildingOutlines, applyFootOpacity, buildingShift, createMotionUniforms, growOf, markFeet, patchBuildingMotion,
} from '../src/page/terrain-lift.js';

/** Two buildings in one mesh, told apart by _BATCHID: (base, top) = (10, 40) and (20, 30), z up. */
function twoBuildings(): THREE.Mesh {
  const z = [10, 40, 10, 20, 30, 20];
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.Float32BufferAttribute(z.flatMap((v, i) => [i, 0, v]), 3));
  geometry.setAttribute('_batchid', new THREE.Float32BufferAttribute([0, 0, 0, 1, 1, 1], 1));
  return new THREE.Mesh(geometry, new THREE.MeshBasicMaterial());
}

const feet = (g: THREE.BufferGeometry) => Array.from(g.getAttribute('foot').array as Float32Array);
const fakeShader = () => ({
  vertexShader: 'void main() {\n#include <begin_vertex>\n}', fragmentShader: 'void main() {\n#include <dithering_fragment>\n}',
  uniforms: {} as Record<string, unknown>,
});

describe('markFeet', () => {
  it('gives every vertex its building\'s foot, in world height', () => {
    const mesh = twoBuildings();
    const root = new THREE.Group(); root.add(mesh);
    markFeet(root);
    assert.deepEqual(feet(mesh.geometry), [10, 10, 10, 20, 20, 20]);
  });

  it('measures the foot in world space when the tile is stored Y-up and turned by its node', () => {
    const mesh = twoBuildings();
    const p = mesh.geometry.getAttribute('position');
    for (let i = 0; i < p.count; i++) p.setXYZ(i, p.getX(i), p.getZ(i), -p.getY(i));   // to Y-up
    const node = new THREE.Group();
    node.matrixAutoUpdate = false;
    node.matrix.set(1, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0, 0, 0, 0, 1);                      // Y-up to Z-up
    node.add(mesh);
    const root = new THREE.Group(); root.add(node);
    markFeet(root);
    assert.deepEqual(feet(mesh.geometry), [10, 10, 10, 20, 20, 20]);
  });

  it('gives a ground shadow vertex its own height', () => {
    const geometry = new THREE.BufferGeometry();
    geometry.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, 10, 1, 0, 30, 0, 1, 20], 3));
    const material = new THREE.MeshBasicMaterial(); material.name = 'city-shadow';
    const root = new THREE.Group(); root.add(new THREE.Mesh(geometry, material));
    markFeet(root);
    assert.deepEqual(feet(geometry), [10, 30, 20]);
  });

  it('with perVertex gives every vertex its own height, so the shift scales heights by e (true vertical exaggeration)', () => {
    const mesh = twoBuildings();
    const root = new THREE.Group(); root.add(mesh);
    markFeet(root, true);
    assert.deepEqual(feet(mesh.geometry), [10, 40, 10, 20, 30, 20]);
    // a vertex at -25 m, raised 3x, sits at -75 m: depths below the raised ground scale with the ground
    assert.equal(-25 + buildingShift(-25, -25, 2, 1), -75);
  });
});

describe('the motion of a building vertex', () => {
  it('stands on terrain raised e times: up by (e - 1) x foot, keeping its height', () => {
    assert.equal(buildingShift(10, 40, 1, 1), 10);          // e = 2: the roof goes from 40 to 50
    assert.equal(buildingShift(10, 10, 1, 1), 10);          // and the foot from 10 to 20
    assert.equal(buildingShift(10, 40, 0, 1), 0);
  });

  it('withers into its foot as grow goes to 0', () => {
    assert.equal(buildingShift(10, 40, 0, 0.5), -15);       // the roof at 25, half way down
    assert.equal(buildingShift(10, 40, 1, 0), -20);         // e = 2, flat: the roof lands on the raised foot, 20
  });

  it('grows as the level passes its foot', () => {
    assert.equal(growOf(15, 1e9, 4), 1);
    assert.equal(growOf(15, 13, 4), 0);
    assert.equal(growOf(15, 17, 4), 0.5);
    assert.equal(growOf(15, 19, 4), 1);
  });
});

describe('patchBuildingMotion', () => {
  it('moves vertices in the shader with shared uniforms, and drops withered fragments', () => {
    const mesh = twoBuildings();
    const root = new THREE.Group(); root.add(mesh);
    markFeet(root);
    const uniforms = createMotionUniforms();
    patchBuildingMotion(root, uniforms);
    const shader = fakeShader();
    (mesh.material as THREE.Material).onBeforeCompile(shader as never, undefined as never);
    assert.equal(shader.uniforms.uTerrainLift, uniforms.uTerrainLift);
    assert.match(shader.vertexShader, /attribute float foot;/);
    assert.match(shader.vertexShader, /uTerrainLift \* foot \+ \(bmHeight - foot\) \* \(vGrow - 1\.0\)/);
    assert.match(shader.fragmentShader, /if \(vGrow < 0\.01\) discard;/);
    assert.equal(mesh.frustumCulled, false);
  });

  it('carries the foot onto the outlines so they move with their building', () => {
    const box = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial());
    box.position.set(0, 0, 5.5);
    const root = new THREE.Group(); root.add(box);
    markFeet(root);
    addBuildingOutlines(root, {});
    const line = box.children[0] as THREE.LineSegments;
    assert.ok(feet(line.geometry).every((f) => f === 5));
    patchBuildingMotion(root, createMotionUniforms());
    const shader = fakeShader();
    (line.material as THREE.Material).onBeforeCompile(shader as never, undefined as never);
    assert.match(shader.vertexShader, /transformed \+= bmUp \* bmShift;/);
  });
});

describe('addBuildingOutlines', () => {
  it('adds faint edge lines under every building mesh, and none under shadows', () => {
    const box = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial());
    const shadowMaterial = new THREE.MeshBasicMaterial(); shadowMaterial.name = 'city-shadow';
    const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), shadowMaterial);
    const root = new THREE.Group(); root.add(box, shadow);
    markFeet(root);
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
  it('fades each building by the height of its foot, and its outline with it', () => {
    const mesh = twoBuildings();                       // feet at 10 and 20 m
    const root = new THREE.Group(); root.add(mesh);
    markFeet(root);
    addBuildingOutlines(root, { opacity: 0.5 });
    applyFootOpacity(root, [[10, 1], [30, 0]]);
    assert.deepEqual(Array.from(mesh.geometry.getAttribute('footAlpha').array), [1, 1, 1, 0.5, 0.5, 0.5]);
    const line = mesh.children[0] as THREE.LineSegments;
    const alpha = Array.from(line.geometry.getAttribute('footAlpha').array as Float32Array);
    assert.ok(alpha.length > 0 && alpha.every((a) => a === 1 || a === 0.5));
    const uniforms = createMotionUniforms();
    patchBuildingMotion(root, uniforms, true);
    const material = mesh.material as THREE.MeshBasicMaterial;
    assert.equal(material.transparent, true);
    assert.equal(material.depthWrite, false);
    const shader = fakeShader();
    material.onBeforeCompile(shader as never, undefined as never);
    assert.match(shader.vertexShader, /vFootAlpha = footAlpha;/);
    assert.match(shader.fragmentShader, /gl_FragColor\.a \*= vFootAlpha;/);
  });
});
