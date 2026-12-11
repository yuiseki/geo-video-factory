// Shader transitions between shots (shot.vfxIn): which frames are inside one, and which specs cannot be rendered.
// The pixels are made in the page (page/shot-vfx.ts) with maplibre-vfx-jump's JumpEffect and @vfx-js/transitions.
import type { Overlay, Shot, VfxInPreset } from './types.js';

export const VFX_IN_DEFAULT_DURATION = 0.8;

export const VFX_IN_PRESETS: readonly VfxInPreset[] = [
  'crossfade', 'crosszoom', 'distort-fade', 'glitch', 'glitch-slide', 'lens-distortion', 'pixel-scan',
  'pixel-stretch', 'slit-scan', 'swipe', 'tile', 'zoom', 'zoom-blur', 'circle',
];

// These blend each frame with the ones before it. Workers render separate ranges of frames, and a frame is
// rendered alone on retry, so their output would depend on where a range starts.
const STATEFUL = ['datamosh', 'pixelsort', 'jpeg-glitch'];

export interface VfxInFrame {
  /** The shot being entered. */
  index: number;
  /** The shot whose last frame is held and transitioned from. */
  prevIndex: number;
  /** Linear progress of the transition, 0 at the boundary. */
  x: number;
  duration: number;
}

export function vfxInAt(shots: Shot[], sec: number): VfxInFrame | null {
  let start = 0;
  for (let i = 0; i < shots.length; i++) {
    const shot = shots[i]!;
    const d = shot.duration ?? 0;
    if (sec < start + d || i === shots.length - 1) {
      if (!shot.vfxIn || i === 0) return null;
      const duration = shot.vfxIn.duration ?? VFX_IN_DEFAULT_DURATION;
      const local = sec - start;
      if (local < 0 || local >= duration) return null;
      return { index: i, prevIndex: i - 1, x: local / duration, duration };
    }
    start += d;
  }
  return null;
}

export function validateVfxIn(shots: Shot[]): string[] {
  const errors: string[] = [];
  shots.forEach((shot, i) => {
    const v = shot.vfxIn;
    if (!v) return;
    const where = `shot ${i} vfxIn`;
    if (i === 0) {
      errors.push(`${where}: the first shot has no previous shot to come from`);
      return;
    }
    if (STATEFUL.includes(v.type)) {
      errors.push(`${where}: "${v.type}" blends each frame with earlier frames, which separate workers cannot reproduce; use one of ${VFX_IN_PRESETS.join(', ')}`);
    } else if (!VFX_IN_PRESETS.includes(v.type)) {
      errors.push(`${where}: unknown type "${v.type}"; use one of ${VFX_IN_PRESETS.join(', ')}`);
    }
    if (v.type === 'circle') errors.push(...circleErrors(where, v.params ?? {}));
    const duration = v.duration ?? VFX_IN_DEFAULT_DURATION;
    if (!(duration > 0)) errors.push(`${where}: duration must be positive (got ${duration})`);
    else if (duration > (shot.duration ?? 0)) errors.push(`${where}: duration ${duration} s is longer than the shot (${shot.duration ?? 0} s)`);
  });
  return errors;
}

function circleErrors(where: string, params: Record<string, unknown>): string[] {
  const errors: string[] = [];
  const at = params.at;
  if (at !== undefined) {
    const ok = Array.isArray(at) && at.length === 2 && at.every((v) => typeof v === 'number' && Number.isFinite(v))
      && Math.abs(at[0] as number) <= 180 && Math.abs(at[1] as number) <= 85;
    if (!ok) errors.push(`${where}: circle params.at must be [lng, lat] (got ${JSON.stringify(at)})`);
  }
  if (params.softness !== undefined && !(typeof params.softness === 'number' && params.softness > 0)) {
    errors.push(`${where}: circle params.softness must be a positive number (got ${JSON.stringify(params.softness)})`);
  }
  return errors;
}

/** A point on the canvas in CSS pixels as shader coordinates: 0 to 1, origin at the bottom left. */
export function circleUv(point: { x: number; y: number }, width: number, height: number): [number, number] {
  return [point.x / width, 1 - point.y / height];
}

/**
 * How far the circle must grow from `center` (shader coordinates) to cover the whole screen: the distance to the
 * farthest corner, with x stretched by the aspect ratio so the circle is round on screen.
 */
export function circleReach(center: [number, number], aspect: number): number {
  const [u, v] = center;
  return Math.max(...[[0, 0], [1, 0], [0, 1], [1, 1]].map(([cu, cv]) => Math.hypot((cu! - u) * aspect, cv! - v)));
}

type Phase = { since: number; until: number; on: boolean };

/**
 * An overlay pinned to the map (one with `at`) starts when the shot's transition ends: until then the held frame of
 * the previous place is on screen, and a label of the new place would float over it.
 */
export function afterVfxIn(shot: Shot, overlay: Overlay, ph: Phase): Phase {
  if (!shot.vfxIn || !('at' in overlay) || !overlay.at) return ph;
  const delay = shot.vfxIn.duration ?? VFX_IN_DEFAULT_DURATION;
  return { since: ph.since - delay, until: ph.until, on: ph.on && ph.since >= delay };
}
