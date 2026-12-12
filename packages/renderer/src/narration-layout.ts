// Spoken lines in a shot: subtitle wrapping, where each line starts, and draft timing without a voice engine.
import type { TimeWindow } from './types.js';

// One subtitle = one spoken line. Keep it to two rows: split a long line at the punctuation
// closest to the middle (or at the middle when there is none). Existing line breaks are kept.
export function wrapSubtitle(text: string, max = 26): string {
  if (text.includes('\n') || [...text].length <= max) return text;
  const chars = [...text];
  const mid = chars.length / 2;
  let best = -1;
  chars.forEach((c, i) => {
    if ('、。，,！？!?」）)'.includes(c) && i < chars.length - 1) {
      if (best < 0 || Math.abs(i + 1 - mid) < Math.abs(best - mid)) best = i + 1;
    }
  });
  if (best < 0 || Math.abs(best - mid) > chars.length * 0.3) best = Math.floor(mid);
  return chars.slice(0, best).join('') + '\n' + chars.slice(best).join('');
}

const round6 = (x: number): number => Math.round(x * 1e6) / 1e6;

// Lay spoken lines (their audio seconds) out in a shot: padStart, line, pause, line, ..., padEnd.
// The shot is stretched when the lines need more time than `duration`. Subtitle windows are in
// shot progress (0..1); each subtitle stays until the next line starts, the last one to the end.
// `ats` holds each line's own earliest start (seconds into the shot), so a line can wait for the
// motion it talks about; a subtitle followed by such a wait leaves padEnd after its line.
export function layoutLines(
  secs: number[],
  { duration = 0, padStart = 0.3, pause = 0.25, padEnd = 0.4 }: { duration?: number; padStart?: number; pause?: number; padEnd?: number } = {},
  ats: (number | undefined)[] = [],
): { duration: number; starts: number[]; windows: TimeWindow[] } {
  if (!secs.length) return { duration, starts: [], windows: [] };
  const starts: number[] = [];
  const ends: number[] = [];
  let t = padStart;
  secs.forEach((s, i) => {
    t = Math.max(t, ats[i] ?? 0);
    starts.push(round6(t));
    ends.push(round6(t + s));
    t += s + (i < secs.length - 1 ? pause : 0);
  });
  const need = round6(t + padEnd);
  const d = Math.max(duration, need);
  const windows: TimeWindow[] = starts.map((s, i) => {
    if (i === starts.length - 1) return [s / d, 1];
    const next = starts[i + 1]!;
    const waited = next > ends[i]! + pause + 1e-6;
    return [s / d, (waited ? Math.min(next, ends[i]! + padEnd) : next) / d];
  });
  return { duration: d, starts, windows };
}

// Rough speech time for drafts without a voice engine (characters per second, punctuation ignored).
export function estimateSeconds(text: string, cps = 6.5): number {
  const n = [...text.replace(/[\s、。，,．.！？!?「」『』（）()…・]/g, '')].length;
  return Math.round((n / cps) * 100) / 100;
}
