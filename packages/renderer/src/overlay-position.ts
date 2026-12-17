/** Position a map-anchored label in the overlay's 1920px design coordinate system. */
export function labelPosition(
  point: { x: number; y: number },
  scale: number,
  offset: [number, number] = [0, 0],
): { left: string; top: string } {
  return { left: `${point.x / scale + offset[0]}px`, top: `${point.y / scale + offset[1]}px` };
}

/** Resolve leader line and tag border colors for a label overlay. */
export function labelAccent(color?: string): {
  leaderStroke: string;
  tagStyle: Record<string, string>;
} {
  const c = color?.trim();
  if (!c) {
    return { leaderStroke: '#ffee54', tagStyle: {} };
  }
  return {
    leaderStroke: c,
    tagStyle: { background: 'rgba(22, 22, 29, 0.90)', border: `3px solid ${c}` },
  };
}

/** Return true when any overlay is a fullscreen panel that replaces the map view. */
export function hasFullscreenPanel(
  overlays: Array<{ type: string; fullscreen?: boolean; show?: [number, number] }> = [],
  t?: number,
): boolean {
  // t is the shot's progress (0..1). Without it, any fullscreen panel counts (the panel fills the whole shot).
  const onScreen = (show?: [number, number]) => t === undefined || !show || (t >= show[0] && t <= show[1]);
  return overlays.some((o) => o.type === 'panel' && o.fullscreen === true && onScreen(o.show));
}

/** Compute clamped 0..1 expansion progress for a panel zooming from map card to fullscreen and back. */
export function panelExpandProgress(
  expand: [number, number] | undefined,
  t: number,
  collapse?: [number, number],
): number {
  if (!expand) return 0;
  const [e0, e1] = expand;
  if (t <= e0) return 0;
  if (t < e1 && e1 > e0) return Number(((t - e0) / (e1 - e0)).toFixed(12));
  if (!collapse) return 1;
  const [c0, c1] = collapse;
  if (t <= c0) return 1;
  if (t >= c1 || c1 <= c0) return 0;
  return Number((1 - (t - c0) / (c1 - c0)).toFixed(12));
}

export interface Rect {
  x: number;
  y: number;
  w: number;
  h: number;
}

/** Linearly interpolate between two screen rectangles. */
export function lerpRect(from: Rect, to: Rect, p: number): Rect {
  return {
    x: from.x + (to.x - from.x) * p,
    y: from.y + (to.y - from.y) * p,
    w: from.w + (to.w - from.w) * p,
    h: from.h + (to.h - from.h) * p,
  };
}

/** Credit text: one line per credit in the corner block, or all on one line (duplicates dropped) for the bottom bar. */
export function creditText(credits: string[], bar: boolean): string {
  return bar ? [...new Set(credits)].join(' / ') : credits.join('\n');
}

/**
 * Inline style of the credit box. The default is a block in the bottom-right corner (bottom-left when a reaction
 * character stands on the right). With `bar`, the credits run as one thin line along the bottom edge, so the corner
 * stays free for the picture. Subtitles push either form up.
 */
/** Height of the one-line credit bar: line height 18px plus 2px padding above and below. */
export const creditBarHeight = 22;

/** Where the subtitle band stands: on top of the credit bar, which always keeps the frame's bottom edge. */
export function subtitleBottom(bar: boolean): string {
  return bar ? `${creditBarHeight}px` : '0px';
}

export function creditBoxStyle(bar: boolean, hasSub: boolean, left: boolean): Record<string, string> {
  if (bar) {
    // the bar is always the bottom edge (owner, 2026-12-13): subtitles move up instead, see subtitleBottom
    return {
      left: '0px', right: '0px', bottom: '0px', maxWidth: 'none', textAlign: 'center',
      whiteSpace: 'nowrap', overflow: 'hidden', padding: '2px 12px', lineHeight: `${creditBarHeight - 4}px`,
      background: 'rgba(0, 0, 0, 0.45)', textShadow: 'none',
    };
  }
  return {
    bottom: hasSub ? '196px' : '16px',
    ...(left ? { left: '24px', right: 'auto', textAlign: 'left' } : { left: 'auto', right: '24px', textAlign: 'right' }),
  };
}

/** One overlay element on screen, as the overlap check sees it. */
export interface OverlayBox {
  kind: string;
  text: string;
  rect: { left: number; top: number; right: number; bottom: number };
  /** Effective opacity (the element's times its ancestors'). */
  opacity: number;
}

/** Overlay kinds that carry text a viewer must read. */
export const TEXT_KINDS = ['label', 'counter', 'quote', 'chapter', 'note', 'legend', 'subtitle', 'chart', 'choropleth-label'];
/** Kinds that hide what is under them but have no text of their own to protect (a fullscreen panel is a backdrop). */
export const COVER_KINDS = ['panel', 'sticker', 'photo-marker-card', 'reaction'];

/**
 * Pairs of visible overlays where text overlaps other text or a picture, as "kind: text" strings. Two pictures may
 * overlap; text may sit on a fullscreen panel. Boxes must overlap by more than 2 px both ways.
 */
export function overlapPairs(boxes: OverlayBox[]): [string, string][] {
  const name = (b: OverlayBox) => `${b.kind}: ${b.text.trim().slice(0, 40)}`;
  const shown = boxes.filter((b) => b.opacity > 0.1 && (TEXT_KINDS.includes(b.kind) || COVER_KINDS.includes(b.kind)));
  const out: [string, string][] = [];
  for (let i = 0; i < shown.length; i++) {
    for (let j = i + 1; j < shown.length; j++) {
      const a = shown[i]!, b = shown[j]!;
      if (!TEXT_KINDS.includes(a.kind) && !TEXT_KINDS.includes(b.kind)) continue;
      const w = Math.min(a.rect.right, b.rect.right) - Math.max(a.rect.left, b.rect.left);
      const h = Math.min(a.rect.bottom, b.rect.bottom) - Math.max(a.rect.top, b.rect.top);
      if (w > 2 && h > 2) out.push(TEXT_KINDS.includes(a.kind) ? [name(a), name(b)] : [name(b), name(a)]);
    }
  }
  return out;
}
