/** Distances on the earth for views that reach the horizon: draw distance, curvature and refraction. */
/**
 * A draw distance in metres as a MapLibre depth (pixels at this zoom and latitude, 512 px tiles), for
 * `transform.overrideNearFarZ`. MapLibre ends the view where its flat horizon meets the ground, under 2 km for an
 * eye at street level, so a far mountain needs the far plane pushed out.
 */
export function farZPixels(distanceM: number, zoom: number, latDeg: number): number {
  const circumference = 40075016.686 * Math.cos((latDeg * Math.PI) / 180);
  return (distanceM * 512 * 2 ** zoom) / circumference;
}

const EARTH_RADIUS_M = 6371000;

/** How far the ground at `distanceM` sits below the eye's horizontal plane: the earth's curvature d^2/2R, of which
 * refraction (coefficient k, 0.13 by the usual surveying convention) gives back the share k. */
export function curvatureDropM(distanceM: number, k: number): number {
  return ((distanceM * distanceM) / (2 * EARTH_RADIUS_M)) * (1 - k);
}

/**
 * The curvature drop for every pixel centre of a web-mercator tile z/x/y of `size` x `size` pixels, row by row,
 * measured along the great circle from `origin` [lng, lat]. Subtract it from a DEM tile and a flat renderer draws
 * the horizon as an eye at `origin` sees it.
 */
export function demCurvatureDrops(z: number, x: number, y: number, size: number, origin: [number, number], k: number): number[] {
  const n = 2 ** z;
  const lat0 = (origin[1] * Math.PI) / 180;
  const lng0 = (origin[0] * Math.PI) / 180;
  const out: number[] = [];
  for (let py = 0; py < size; py++) {
    const merc = Math.PI * (1 - (2 * (y + (py + 0.5) / size)) / n);
    const lat = Math.atan(Math.sinh(merc));
    for (let px = 0; px < size; px++) {
      const lng = ((x + (px + 0.5) / size) / n) * 2 * Math.PI - Math.PI;
      const a = Math.sin((lat - lat0) / 2) ** 2 + Math.cos(lat0) * Math.cos(lat) * Math.sin((lng - lng0) / 2) ** 2;
      out.push(curvatureDropM(2 * EARTH_RADIUS_M * Math.asin(Math.min(1, Math.sqrt(a))), k));
    }
  }
  return out;
}
