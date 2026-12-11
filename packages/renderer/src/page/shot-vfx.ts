// Shader transitions between shots in the page, frame by frame (shot.vfxIn, src/vfx-in.ts).
// maplibre-vfx-jump's VfxJumpControl plays on requestAnimationFrame and wall-clock time, which a renderer that
// steps through the timeline cannot use. Its JumpEffect is used directly instead: the last frame of the previous
// shot is held, and each frame sets the progress and VFX-JS's clock from the timeline, so a frame looks the same
// whichever worker renders it.
import { Crossfade, ShaderTransition, VFX, type Transition, type TransitionClass, type TransitionUniforms } from '@vfx-js/core';
import {
  Crosszoom, DistortFade, Glitch, GlitchSlide, LensDistortion, PixelScan, PixelStretch, SlitScan, Swipe, Tile, Zoom, ZoomBlur,
} from '@vfx-js/transitions';
import { JumpEffect } from 'maplibre-vfx-jump';
import type { VfxIn, VfxInPreset } from '../types.js';
import { circleReach } from '../vfx-in.js';

/**
 * The new shot opens in a circle that grows from a point on the screen. The point is given each frame in shader
 * coordinates (params.center), so a circle tied to a place on the map follows it while the camera moves.
 */
class GeoCircle extends ShaderTransition<{ center?: [number, number]; aspect?: number; softness?: number }> {
  readonly name = 'geo-circle';
  readonly frag = `
uniform vec2 center;
uniform float reach;
uniform float softness;
vec4 transition(vec2 uv, float t) {
    vec2 aspect = vec2(resolution.x / resolution.y, 1.0);
    float d = length((uv - center) * aspect);
    float edge = t * (reach + softness);
    float mask = 1.0 - smoothstep(edge - softness, edge, d);
    return mix(readFrom(uv), readTo(uv), mask);
}
`;
  uniforms(): TransitionUniforms {
    const center = this.params.center ?? [0.5, 0.5];
    return {
      center,
      reach: circleReach(center, this.params.aspect ?? 16 / 9),
      softness: Math.max(0.001, this.params.softness ?? 0.12),
    };
  }
}

const PRESETS: Record<VfxInPreset, TransitionClass<any>> = {
  crossfade: Crossfade, crosszoom: Crosszoom, 'distort-fade': DistortFade, glitch: Glitch, 'glitch-slide': GlitchSlide,
  'lens-distortion': LensDistortion, 'pixel-scan': PixelScan, 'pixel-stretch': PixelStretch, 'slit-scan': SlitScan,
  swipe: Swipe, tile: Tile, zoom: Zoom, 'zoom-blur': ZoomBlur, circle: GeoCircle,
};

export interface ShotVfx {
  /** Whether the held frame is the one transition `key` comes from. */
  holds(key: number): boolean;
  /** Hold what the map canvas shows now as the frame transition `key` comes from. */
  hold(key: number, spec: VfxIn, durationSec: number): Promise<void>;
  /**
   * Draw the held frame mixed into what the map canvas shows now. `center` (shader coordinates) moves the circle of
   * a `circle` transition; other transitions ignore it.
   */
  mix(x: number, timeSec: number, center?: [number, number]): Promise<void>;
  /** Stop drawing over the map. */
  clear(): void;
}

export async function createShotVfx(canvas: HTMLCanvasElement, container: HTMLElement): Promise<ShotVfx> {
  // Inside the map's container, under the tint and the overlays, at the canvas's own scale.
  const wrapper = document.createElement('div');
  Object.assign(wrapper.style, { position: 'absolute', inset: '0', overflow: 'hidden', pointerEvents: 'none', zIndex: '1' });
  container.appendChild(wrapper);
  const vfx = new VFX({ autoplay: false, scrollPadding: false, pixelRatio: 1, wrapper });
  const effect = new JumpEffect();
  await vfx.add(canvas, { effect, overlay: true });
  let held: number | null = null;
  let transition: Transition | null = null;
  return {
    holds: (key) => held === key,
    async hold(key, spec, durationSec) {
      transition = new PRESETS[spec.type](spec.params ?? {});
      effect.hold(transition, { reverse: false, duration: durationSec }, spec.ease ?? transition.ease, () => {});
      await vfx.update(canvas);
      vfx.render();
      held = key;
    },
    async mix(x, timeSec, center) {
      if (transition instanceof GeoCircle) {
        transition.params.center = center ?? [0.5, 0.5];
        transition.params.aspect = canvas.clientWidth / canvas.clientHeight;
      }
      effect.setProgress(x);
      vfx.setTime(timeSec);
      await vfx.update(canvas);
      vfx.render();
    },
    clear() {
      if (held === null) return;
      effect.end();
      vfx.render();
      held = null;
    },
  };
}
