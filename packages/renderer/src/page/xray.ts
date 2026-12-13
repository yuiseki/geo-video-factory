import * as THREE from 'three';

/**
 * Models under the ground (a tunnel, a storage tank, a river in a culvert) drawn through it, as an x-ray: the depth of
 * the terrain and the buildings is cleared before the group is drawn (renderGroup), so the ground hides nothing, while
 * the x-ray models still hide each other in depth order (the river over the plaza over the tank, seen from above).
 * See-through, front faces only (a closed box then shows no inner walls). Give these tiles their own plateauBuildings
 * entry, last in the list: the depth is cleared for what comes after it too.
 */
export interface XrayOptions {
  opacity: number;
}

export function xrayOptions(config: boolean | { opacity?: number } | undefined): XrayOptions | undefined {
  if (!config) return undefined;
  return { opacity: config === true ? 0.7 : config.opacity ?? 0.7 };
}

export function applyXray(root: THREE.Object3D, options: XrayOptions): void {
  root.traverse((object) => {
    const mesh = object as THREE.Mesh;
    if (!mesh.isMesh) return;
    const materials = (Array.isArray(mesh.material) ? mesh.material : [mesh.material]).map((m) => {
      const own = m.clone();
      own.depthTest = true;
      own.depthWrite = true;
      own.transparent = true;
      own.opacity = options.opacity;
      own.side = THREE.FrontSide;
      return own;
    });
    mesh.material = Array.isArray(mesh.material) ? materials : materials[0]!;
    mesh.renderOrder = 10;
  });
}

/** Draws one buildings group; an x-ray group first clears the depth the ground and the buildings left. */
export function renderGroup(
  renderer: { clearDepth: () => void; render: (scene: THREE.Scene, camera: THREE.Camera) => void },
  scene: THREE.Scene, camera: THREE.Camera, xray: boolean,
): void {
  if (xray) renderer.clearDepth();
  renderer.render(scene, camera);
}
