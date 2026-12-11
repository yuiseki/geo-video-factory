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

/** Great-circle distance in metres between [lng, lat] points (a sphere of the mean radius). */
export function greatCircleM(lng1: number, lat1: number, lng2: number, lat2: number): number {
  const r = Math.PI / 180;
  const a = Math.sin(((lat2 - lat1) * r) / 2) ** 2 + Math.cos(lat1 * r) * Math.cos(lat2 * r) * Math.sin(((lng2 - lng1) * r) / 2) ** 2;
  return 2 * EARTH_RADIUS_M * Math.asin(Math.min(1, Math.sqrt(a)));
}

/** [lng, lat] of the centre of every pixel of web-mercator tile z/x/y, `size` x `size`, row by row. */
export function tilePixelCentres(z: number, x: number, y: number, size: number): [number, number][] {
  const n = 2 ** z;
  const out: [number, number][] = [];
  for (let py = 0; py < size; py++) {
    const lat = (Math.atan(Math.sinh(Math.PI * (1 - (2 * (y + (py + 0.5) / size)) / n))) * 180) / Math.PI;
    for (let px = 0; px < size; px++) out.push([((x + (px + 0.5) / size) / n) * 360 - 180, lat]);
  }
  return out;
}

/**
 * The curvature drop for every pixel centre of a web-mercator tile z/x/y of `size` x `size` pixels, row by row,
 * measured along the great circle from `origin` [lng, lat]. Subtract it from a DEM tile and a flat renderer draws
 * the horizon as an eye at `origin` sees it.
 */
export function demCurvatureDrops(z: number, x: number, y: number, size: number, origin: [number, number], k: number): number[] {
  return tilePixelCentres(z, x, y, size).map(([lng, lat]) => curvatureDropM(greatCircleM(origin[0], origin[1], lng, lat), k));
}

/** A made-up mountain with a known summit, for checking what a renderer draws against geometry. */
export interface SyntheticPeak {
  at: [number, number];
  height: number;
  radiusM: number;
  /** cone: falls linearly to the rim; mesa: flat top to the rim, then a cliff. */
  shape?: 'cone' | 'mesa';
}

/** Height in metres at [lng, lat]: the highest of the peaks there, 0 m elsewhere. */
export function syntheticHeight(lng: number, lat: number, peaks: SyntheticPeak[]): number {
  let h = 0;
  for (const p of peaks) {
    const d = greatCircleM(p.at[0], p.at[1], lng, lat);
    if (d > p.radiusM) continue;
    h = Math.max(h, p.shape === 'mesa' ? p.height : p.height * (1 - d / p.radiusM));
  }
  return h;
}

/**
 * A tile zoom for MapLibre's `calculateTileZoom`: one zoom level coarser for every doubling of the distance past the
 * centre (MapLibre's own rule without its pitch terms), never below `floor`. MapLibre draws a terrain tile as a
 * 128 x 128 mesh, so a far tile of low zoom flattens a summit between its vertices (a z7 tile: about 2 km apart).
 */
export function floorTileZoom(requestedZoom: number, distanceToCenter: number, distanceToTile: number, floor: number): number {
  return Math.max(floor, requestedZoom + Math.log2(distanceToCenter / Math.max(distanceToTile, 1e-9)));
}

const D = Math.PI / 180;

/** Initial great-circle bearing in degrees [0, 360) from the first [lng, lat] point to the second. */
export function gcBearingDeg(lng1: number, lat1: number, lng2: number, lat2: number): number {
  const dl = (lng2 - lng1) * D;
  const y = Math.sin(dl) * Math.cos(lat2 * D);
  const x = Math.cos(lat1 * D) * Math.sin(lat2 * D) - Math.sin(lat1 * D) * Math.cos(lat2 * D) * Math.cos(dl);
  return ((Math.atan2(y, x) / D) + 360) % 360;
}

const mercY = (lat: number): number => Math.log(Math.tan(Math.PI / 4 + (lat * D) / 2));

/** Rhumb-line bearing: the direction of the straight line between the two points on the web-mercator plane. */
export function rhumbBearingDeg(lng1: number, lat1: number, lng2: number, lat2: number): number {
  return ((Math.atan2((lng2 - lng1) * D, mercY(lat2) - mercY(lat1)) / D) + 360) % 360;
}

/**
 * MapLibre draws the world on the web-mercator plane, so from an eye at `origin` a point drawn at [lng, lat] is seen
 * along the rhumb bearing, at its mercator distance scaled by the eye's metres per unit. This gives the point whose
 * great-circle bearing and distance from the eye are those: the ground that should be drawn at [lng, lat] for the
 * eye to see the world as it is (tiles resampled this way are eye-centred, azimuthal equidistant around the eye).
 */
export function eyeCentredSource(lng: number, lat: number, origin: [number, number]): { at: [number, number]; distanceM: number; bearingDeg: number } {
  const dx = (lng - origin[0]) * D * EARTH_RADIUS_M * Math.cos(origin[1] * D);
  const dy = (mercY(lat) - mercY(origin[1])) * EARTH_RADIUS_M * Math.cos(origin[1] * D);
  const distanceM = Math.hypot(dx, dy);
  const bearingDeg = ((Math.atan2(dx, dy) / D) + 360) % 360;
  const p1 = origin[1] * D;
  const t = bearingDeg * D;
  const dr = distanceM / EARTH_RADIUS_M;
  const p2 = Math.asin(Math.sin(p1) * Math.cos(dr) + Math.cos(p1) * Math.sin(dr) * Math.cos(t));
  const l2 = origin[0] * D + Math.atan2(Math.sin(t) * Math.sin(dr) * Math.cos(p1), Math.cos(dr) - Math.sin(p1) * Math.sin(p2));
  return { at: [l2 / D, p2 / D], distanceM, bearingDeg };
}
