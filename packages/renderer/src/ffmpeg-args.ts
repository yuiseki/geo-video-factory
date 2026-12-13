// Pure builders for the ffmpeg command lines and the --supersample option of render.ts.
import path from 'node:path';

const MAX_SUPERSAMPLE = 4;

/** `--supersample N`: render N times larger in each direction and scale down at encode. */
export function parseSupersample(value?: string): number {
  if (value === undefined) return 1;
  const n = Number(value);
  if (value.trim() === '' || !Number.isInteger(n) || n < 1 || n > MAX_SUPERSAMPLE) {
    throw new Error(`--supersample must be an integer from 1 to ${MAX_SUPERSAMPLE} (got "${value}")`);
  }
  return n;
}

export function supersampledSize([w, h]: [number, number], factor: number): [number, number] {
  return [w * factor, h * factor];
}

export function downscaleFilter([w, h]: [number, number], factor: number): string | null {
  return factor > 1 ? `scale=${w}:${h}:flags=lanczos` : null;
}

export function transparentEncodeArgs(out: string, vf?: string | null): string[] {
  return [...(vf ? ['-vf', vf] : []), '-c:v', 'qtrle', '-pix_fmt', 'argb', out];
}

// MP3, not AAC: the VS Code video player plays H.264+MP3 mp4 but not H.264+AAC (measured 2026-12-11).
// YouTube accepts MP3 in MP4.
export const MP3_AUDIO_ARGS = ['-c:a', 'libmp3lame', '-b:a', '192k', '-ar', '48000', '-ac', '2'];

export function mp4EncodeArgs(fps: number, mp4: string, vf?: string | null): string[] {
  return [
    ...(vf ? ['-vf', vf] : []),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-maxrate', '20M', '-bufsize', '40M',
    '-profile:v', 'high', '-level:v', '4.1', '-g', String(fps * 2), '-movflags', '+faststart', mp4,
  ];
}

export function stillsSheetArgs(framesDir: string, frameExt: string, sheet: string, count: number): string[] {
  const cols = Math.min(4, count);
  return [
    '-v', 'error', '-y', '-i', path.join(framesDir, '%05d.' + frameExt),
    '-vf', `scale=480:-1,tile=${cols}x${Math.ceil(count / cols)}`, '-frames:v', '1', sheet,
  ];
}

export const LOUDNORM_TARGET = 'I=-14:TP=-1.5:LRA=11';

export function parseLoudnormJson(stderr: string): Record<string, string> {
  return JSON.parse(stderr.slice(stderr.lastIndexOf('{'), stderr.lastIndexOf('}') + 1)) as Record<string, string>;
}

// One fixed gain toward the target loudness (no more than the limiter can take cleanly), then a peak limiter. Not loudnorm's second pass: that
// silently turns dynamic when a linear gain would break the ceiling (VOICEVOX peaks always do) and the level pumps.
export const LOUDNESS_I = -14;
export const PEAK_CEILING_DB = -1.5;
export const MAX_LIMITING_DB = 3; // more than this and speech audibly breaks up

export function loudnessGain(j: Record<string, string>): string {
  const gain = Math.min(LOUDNESS_I - Number(j.input_i), PEAK_CEILING_DB - Number(j.input_tp) + MAX_LIMITING_DB);
  const limit = Math.pow(10, PEAK_CEILING_DB / 20);
  return `volume=${gain.toFixed(2)}dB,alimiter=limit=${limit.toFixed(4)}:level=false:latency=true`;
}
