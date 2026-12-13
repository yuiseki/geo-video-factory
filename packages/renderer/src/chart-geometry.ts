import { ease } from './lib.js';

// A bar chart at one moment: the bars grow to values[0] (growSec after delay), then at each steps[i - 1] seconds
// move over stepSec to values[i], both in length (0..1 of the scale) and in slot (0 = top; fractional while moving).
// normalize scales each row to its own maximum (rows in different units); sort ranks the slots by value, largest first.
export function barsFrame(
  values: number[][],
  since: number,
  { steps = [], stepSec = 0.9, growSec = 1, delay = 0.3, normalize = false, sort = true }:
    { steps?: number[]; stepSec?: number; growSec?: number; delay?: number; normalize?: boolean; sort?: boolean },
): { len: number[]; slot: number[]; step: number } {
  const all = Math.max(...values.flat(), 1e-12);
  const norm = values.map((row) => {
    const m = normalize ? Math.max(...row, 1e-12) : all;
    return row.map((v) => v / m);
  });
  const slots = values.map((row) =>
    sort ? (() => {
      const order = row.map((v, i) => [v, i] as const).sort((a, b) => b[0] - a[0] || a[1] - b[1]);
      const s = new Array<number>(row.length);
      order.forEach(([, i], r) => { s[i] = r; });
      return s;
    })() : row.map((_, i) => i),
  );
  let step = 0;
  for (let i = 1; i < values.length; i++) if (since >= (steps[i - 1] ?? Infinity)) step = i;
  const grow = ease('inOut', Math.max(0, Math.min(1, (since - delay) / growSec)));
  if (step === 0) return { len: norm[0]!.map((v) => v * grow), slot: slots[0]!, step };
  const k = ease('inOut', Math.max(0, Math.min(1, (since - steps[step - 1]!) / stepSec)));
  const mix = (a: number[], b: number[]) => a.map((v, i) => v + (b[i]! - v) * k);
  return { len: mix(norm[step - 1]!, norm[step]!), slot: mix(slots[step - 1]!, slots[step]!), step };
}

// A scatter plot's geometry: points [x, y] into a w x h box with padding [top, right, bottom, left], on linear or
// log10 axes; x and y map one value to its pixel (for ticks and a diagonal).
export function scatterGeometry(
  points: [number, number][],
  { w, h, pad = [20, 20, 40, 60], log = false, xmin, xmax, ymin, ymax }:
    { w: number; h: number; pad?: [number, number, number, number]; log?: boolean; xmin?: number; xmax?: number; ymin?: number; ymax?: number },
): { pts: [number, number][]; x: (v: number) => number; y: (v: number) => number; plot: { x: number; y: number; w: number; h: number } } {
  const f = (v: number) => (log ? Math.log10(Math.max(v, 1e-9)) : v);
  const xs = points.map((p) => f(p[0]));
  const ys = points.map((p) => f(p[1]));
  const x0 = xmin !== undefined ? f(xmin) : Math.min(...xs);
  const x1 = xmax !== undefined ? f(xmax) : Math.max(...xs);
  const y0 = ymin !== undefined ? f(ymin) : Math.min(...ys);
  const y1 = ymax !== undefined ? f(ymax) : Math.max(...ys);
  const [pt, pr, pb, pl] = pad;
  const plot = { x: pl, y: pt, w: w - pl - pr, h: h - pt - pb };
  const x = (v: number) => plot.x + ((f(v) - x0) / (x1 - x0 || 1)) * plot.w;
  const y = (v: number) => plot.y + (1 - (f(v) - y0) / (y1 - y0 || 1)) * plot.h;
  return { pts: points.map((p) => [x(p[0]), y(p[1])]), x, y, plot };
}
