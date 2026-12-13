import { barsFrame, scatterGeometry } from '../chart-geometry.js';
import { ease, easeOutBack } from '../lib.js';
import type { BarsOverlay, ScatterOverlay } from '../types.js';
import { clamp01, el, esc, type Inn, outCubic } from './overlay-dom.js';

const ACCENT = '#ffd23f';
const card = (o: { caption?: string; credit?: string }, inn: Inn, svg: string) =>
  (o.caption ? `<span class="cap" style="opacity:${inn(0.3, 0.2)}">${esc(o.caption)}</span>` : '') +
  svg +
  (o.credit ? `<span class="cr" style="opacity:${inn(0.3, 0.4)}">${esc(o.credit)}</span>` : '');
const fmt = (v: number, decimals = 0, unit = '') => `${(+v).toLocaleString('en-US', { maximumFractionDigits: decimals })}${unit}`;

/** Bar chart whose bars grow, then change length and swap places as the values move from one row to the next. */
export function drawBars(o: BarsOverlay, since: number, inn: Inn, out: number): void {
  const n = o.labels.length;
  const W = o.width ?? 900;
  const top = o.stepCaptions ? 56 : 8;
  const H = o.height ?? top + n * 44 + 8;
  const rowH = (H - top - 8) / n;
  const labelW = 170;
  const x0 = labelW + 14;
  const span = W - x0 - (o.showValues ? 110 : 20);
  const f = barsFrame(o.values, since, { steps: o.steps, stepSec: o.stepSec, normalize: o.normalize, sort: o.sort });
  const masked = (i: number) => o.mask === true || (Array.isArray(o.mask) && o.mask.includes(i));
  let svg = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;
  if (o.stepCaptions) {
    const lastMove = f.step > 0 ? since - o.steps![f.step - 1]! : since;
    const k = f.step > 0 ? clamp01(lastMove / 0.5) : inn(0.4, 0.2);
    svg += `<text x="0" y="36" class="stepcap" style="opacity:${k}">${esc(o.stepCaptions[f.step] ?? '')}</text>`;
  }
  for (let i = 0; i < n; i++) {
    const y = top + f.slot[i]! * rowH;
    const hi = (o.highlight ?? []).includes(i);
    const fill = hi ? ACCENT : (o.colors?.[i] ?? '#8b949e');
    const w = Math.max(0, f.len[i]! * span);
    svg += `<text x="${labelW}" y="${y + rowH * 0.68}" class="lab${hi ? ' hi' : ''}">${esc(masked(i) ? '？' : o.labels[i]!)}</text>`;
    svg += `<rect class="bar${hi ? ' hi' : ''}" x="${x0}" y="${y + rowH * 0.14}" width="${w.toFixed(1)}" height="${(rowH * 0.72).toFixed(1)}" rx="4" style="fill:${esc(fill)}"/>`;
    if (o.showValues) {
      const v = o.values[f.step]![i]!;
      svg += `<text x="${x0 + w + 10}" y="${y + rowH * 0.68}" class="val" style="opacity:${clamp01(f.len[i]! * 4)}">${esc(fmt(v, o.decimals, o.unit))}</text>`;
    }
  }
  svg += '</svg>';
  const [x, y] = o.screen ?? [1000, 150];
  el('chart bars', card(o, inn, svg), { left: x + 'px', top: y + 'px', width: W + 'px', opacity: out, clipPath: `inset(0 ${100 * (1 - outCubic(inn(0.5)))}% 0 0)` });
}

/** Scatter plot whose points drop in from left to right; then y = x draws and the highlighted points are ringed. */
export function drawScatter(o: ScatterOverlay, since: number, inn: Inn, out: number): void {
  const W = o.width ?? 900;
  const H = o.height ?? 640;
  const g = scatterGeometry(o.points, { w: W, h: H, pad: [24, 30, 74, 96], log: o.log, xmin: o.xmin, xmax: o.xmax, ymin: o.ymin, ymax: o.ymax });
  const drop = o.dropSec ?? 1.6;
  const order = o.points.map((p, i) => [p[0], i] as const).sort((a, b) => a[0] - b[0]);
  const rank = new Array<number>(o.points.length);
  order.forEach(([, i], r) => { rank[i] = r; });
  const r0 = o.pointR ?? 4;
  const hiOn = o.highlightAt !== undefined && since >= o.highlightAt;
  let svg = `<svg width="${W}" height="${H}" viewBox="0 0 ${W} ${H}"><g style="opacity:${inn(0.4, 0.1)}">`;
  svg += `<line x1="${g.plot.x}" x2="${g.plot.x + g.plot.w}" y1="${g.plot.y + g.plot.h}" y2="${g.plot.y + g.plot.h}" class="axis"/>`;
  svg += `<line x1="${g.plot.x}" x2="${g.plot.x}" y1="${g.plot.y}" y2="${g.plot.y + g.plot.h}" class="axis"/>`;
  for (const [v, lab] of o.xticks ?? []) svg += `<text x="${g.x(v)}" y="${g.plot.y + g.plot.h + 30}" class="xtick">${esc(lab)}</text>`;
  for (const [v, lab] of o.yticks ?? []) svg += `<text x="${g.plot.x - 12}" y="${g.y(v) + 7}" class="ytick">${esc(lab)}</text>`;
  if (o.xlabel) svg += `<text x="${g.plot.x + g.plot.w / 2}" y="${H - 6}" class="xlab">${esc(o.xlabel)}</text>`;
  if (o.ylabel) svg += `<text x="${-(g.plot.y + g.plot.h / 2)}" y="26" transform="rotate(-90)" class="ylab">${esc(o.ylabel)}</text>`;
  svg += '</g>';
  const n = Math.max(1, o.points.length);
  g.pts.forEach(([px, py], i) => {
    const t0 = 0.3 + (drop * rank[i]!) / n;
    const k = clamp01((since - t0) / 0.35);
    if (k <= 0) return;
    const hi = hiOn && (o.highlight ?? []).includes(i);
    const fall = (1 - ease('out', k)) * 60;
    svg += `<circle cx="${px.toFixed(1)}" cy="${(py - fall).toFixed(1)}" r="${(hi ? r0 * 2.2 : r0 * (0.5 + 0.5 * easeOutBack(k))).toFixed(2)}" class="dot${hi ? ' hi' : ''}" style="opacity:${k}"/>`;
    if (hi) {
      const r = ((since - o.highlightAt!) % 1.4) / 1.4;
      svg += `<circle cx="${px.toFixed(1)}" cy="${py.toFixed(1)}" r="${(r0 * 2.2 + r * 26).toFixed(1)}" class="ring" style="opacity:${((1 - r) * 0.8).toFixed(2)}"/>`;
    }
  });
  if (o.diagonal) {
    const xs = o.points.map((p) => p[0]);
    const ys = o.points.map((p) => p[1]);
    const lo = Math.max(o.xmin ?? Math.min(...xs), o.ymin ?? Math.min(...ys));
    const hi = Math.min(o.xmax ?? Math.max(...xs), o.ymax ?? Math.max(...ys));
    const p = ease('inOut', clamp01((since - 0.3 - drop - 0.2) / 0.8));
    if (p > 0) {
      const [ax, ay, bx, by] = [g.x(lo), g.y(lo), g.x(hi), g.y(hi)];
      svg += `<line x1="${ax}" y1="${ay}" x2="${ax + (bx - ax) * p}" y2="${ay + (by - ay) * p}" class="diag"/>`;
      if (o.diagonalLabel && p >= 1) svg += `<text x="${bx - 8}" y="${by + 34}" class="diaglab">${esc(o.diagonalLabel)}</text>`;
    }
  }
  svg += '</svg>';
  const [x, y] = o.screen ?? [1000, 150];
  el('chart scatter', card(o, inn, svg), { left: x + 'px', top: y + 'px', width: W + 'px', opacity: out, clipPath: `inset(0 ${100 * (1 - outCubic(inn(0.5)))}% 0 0)` });
}
