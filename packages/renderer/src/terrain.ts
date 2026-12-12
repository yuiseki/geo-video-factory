// Terrain over time. No DOM, no MapLibre: shared by the browser page and the node tests.

/** A fixed number, or [seconds, value] keys interpolated linearly (held before the first and after the last). */
export function keyedValue(value: number | [number, number][] | undefined, sec: number, fallback: number): number {
  if (value === undefined) return fallback;
  if (typeof value === 'number') return value;
  if (!value.length) return fallback;
  if (sec <= value[0]![0]) return value[0]![1];
  for (let i = 1; i < value.length; i++) {
    const [t1, v1] = value[i]!;
    if (sec <= t1) {
      const [t0, v0] = value[i - 1]!;
      return t1 === t0 ? v1 : v0 + ((v1 - v0) * (sec - t0)) / (t1 - t0);
    }
  }
  return value[value.length - 1]![1];
}

/**
 * Terrain exaggeration at a time.
 * Without a value, 1 under PLATEAU buildings (they carry true heights) and 1.3 otherwise.
 */
export function exaggerationAt(
  spec: { exaggeration?: number | [number, number][]; plateauBuildings?: unknown },
  sec: number,
): number {
  return keyedValue(spec.exaggeration, sec, spec.plateauBuildings ? 1 : 1.3);
}

/**
 * The exaggeration buildings stand on: the terrain's while the style has terrain (some exaggeration above 0), else 1,
 * since without terrain the map is flat and buildings keep the true heights they always had.
 */
export function buildingExaggerationAt(
  spec: { exaggeration?: number | [number, number][]; plateauBuildings?: unknown },
  sec: number,
): number {
  const keys = spec.exaggeration;
  const terrain = Array.isArray(keys) ? keys.some(([, v]) => v > 0) : exaggerationAt(spec, 0) > 0;
  return terrain ? Math.max(0, exaggerationAt(spec, sec)) : 1;
}

/** MapLibre color-relief ramp from [metres, colour] stops, in rising order. */
export function colorReliefRamp(stops: [number, string][]): unknown[] {
  if (stops.length < 2) throw new Error('colorRelief needs at least 2 stops');
  for (let i = 1; i < stops.length; i++) {
    if (!(stops[i]![0] > stops[i - 1]![0])) throw new Error('colorRelief stops must rise in elevation');
  }
  return ['interpolate', ['linear'], ['elevation'], ...stops.flat()];
}
