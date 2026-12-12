import * as THREE from 'three';

/**
 * Buildings that stand on an exaggerated terrain. MapLibre draws the ground at elevation x exaggeration, while a tile's
 * buildings are in metres above sea level; each building (one _BATCHID) is moved up by (exaggeration - 1) x its lowest
 * point, so it keeps its own height and its foot meets the raised ground. A ground shadow (material "city-shadow")
 * is raised vertex by vertex, as the ground is. Scene z is up, in metres above sea level (the PLATEAU height offset
 * already applied); the move is made once on the geometry, so it holds a constant exaggeration only.
 */
export function liftBuildingsToTerrain(root: THREE.Object3D, exaggeration: number): void {
  if (Math.abs(exaggeration - 1) < 1e-9) return;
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
