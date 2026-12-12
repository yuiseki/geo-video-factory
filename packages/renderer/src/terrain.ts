// Terrain over time. No DOM, no MapLibre: shared by the browser page and the node tests.

/**
 * Terrain exaggeration at a time: a fixed number, or [seconds, value] keys interpolated linearly.
 * Without a value, 1 under PLATEAU buildings (they carry true heights) and 1.3 otherwise.
 */
export function exaggerationAt(
  spec: { exaggeration?: number | [number, number][]; plateauBuildings?: unknown },
  sec: number,
): number {
  const ex = spec.exaggeration;
  if (ex === undefined) return spec.plateauBuildings ? 1 : 1.3;
  if (typeof ex === 'number') return ex;
  if (!ex.length) return spec.plateauBuildings ? 1 : 1.3;
  if (sec <= ex[0]![0]) return ex[0]![1];
  for (let i = 1; i < ex.length; i++) {
    const [t1, v1] = ex[i]!;
    if (sec <= t1) {
      const [t0, v0] = ex[i - 1]!;
      return t1 === t0 ? v1 : v0 + ((v1 - v0) * (sec - t0)) / (t1 - t0);
    }
  }
  return ex[ex.length - 1]![1];
}
