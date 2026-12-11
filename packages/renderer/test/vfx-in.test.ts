import { test } from 'node:test';
import assert from 'node:assert/strict';
import { VFX_IN_PRESETS, afterVfxIn, circleReach, circleUv, vfxInAt, validateVfxIn } from '../src/vfx-in.js';
import type { Overlay, Shot } from '../src/types.js';

const shots = (...list: Shot[]): Shot[] => list;

test('vfxInAt: no transition outside the first seconds of a shot that asks for one', () => {
  const s = shots({ duration: 2 }, { duration: 3, vfxIn: { type: 'glitch', duration: 1 } });
  assert.equal(vfxInAt(s, 0.5), null);
  assert.equal(vfxInAt(s, 1.99), null);
  assert.equal(vfxInAt(s, 3.0), null);
  assert.equal(vfxInAt(s, 4.9), null);
});

test('vfxInAt: progress runs from 0 at the boundary to 1 at the end of the transition', () => {
  const s = shots({ duration: 2 }, { duration: 3, vfxIn: { type: 'tile', duration: 1 } });
  assert.deepEqual(vfxInAt(s, 2), { index: 1, prevIndex: 0, x: 0, duration: 1 });
  const mid = vfxInAt(s, 2.25)!;
  assert.equal(mid.index, 1);
  assert.ok(Math.abs(mid.x - 0.25) < 1e-9);
});

test('vfxInAt: the default length is 0.8 s', () => {
  const s = shots({ duration: 1 }, { duration: 2, vfxIn: { type: 'crossfade' } });
  assert.ok(vfxInAt(s, 1.79));
  assert.equal(vfxInAt(s, 1.81), null);
});

test('validateVfxIn: a spec without transitions is fine', () => {
  assert.deepEqual(validateVfxIn(shots({ duration: 1 }, { duration: 1 })), []);
});

test('validateVfxIn: the first shot has nothing to come from', () => {
  const errors = validateVfxIn(shots({ duration: 1, vfxIn: { type: 'glitch' } }));
  assert.equal(errors.length, 1);
  assert.match(errors[0]!, /shot 0/);
});

test('validateVfxIn: unknown presets are named, with the list of known ones', () => {
  const errors = validateVfxIn(shots({ duration: 1 }, { duration: 1, vfxIn: { type: 'wobble' as never } }));
  assert.match(errors[0]!, /wobble/);
  assert.match(errors[0]!, /glitch/);
});

test('validateVfxIn: presets that feed back on earlier frames are refused, since workers render ranges apart', () => {
  for (const type of ['datamosh', 'pixelsort', 'jpeg-glitch']) {
    const errors = validateVfxIn(shots({ duration: 1 }, { duration: 1, vfxIn: { type: type as never } }));
    assert.match(errors[0]!, /earlier frames/, type);
  }
});

test('validateVfxIn: the transition must fit in its shot and last some time', () => {
  assert.match(validateVfxIn(shots({ duration: 1 }, { duration: 0.5, vfxIn: { type: 'zoom', duration: 0.8 } }))[0]!, /longer than/);
  assert.match(validateVfxIn(shots({ duration: 1 }, { duration: 2, vfxIn: { type: 'zoom', duration: 0 } }))[0]!, /positive/);
});

test('VFX_IN_PRESETS lists only presets without frame-to-frame state', () => {
  assert.ok(VFX_IN_PRESETS.includes('glitch'));
  assert.ok(!VFX_IN_PRESETS.includes('datamosh' as never));
});

test('afterVfxIn: an overlay pinned to the map waits for the transition, since the held frame shows the old place', () => {
  const shot: Shot = { duration: 4, vfxIn: { type: 'glitch', duration: 1 } };
  const label: Overlay = { type: 'label', at: [139, 35], text: 'x' };
  assert.equal(afterVfxIn(shot, label, { since: 0.5, until: Infinity, on: true }).on, false);
  assert.deepEqual(afterVfxIn(shot, label, { since: 1.25, until: Infinity, on: true }), { since: 0.25, until: Infinity, on: true });
});

test('afterVfxIn: screen overlays and shots without a transition are left as they are', () => {
  const ph = { since: 0.5, until: 2, on: true };
  const subtitle: Overlay = { type: 'subtitle', text: 'x' };
  assert.deepEqual(afterVfxIn({ duration: 4, vfxIn: { type: 'glitch' } }, subtitle, ph), ph);
  assert.deepEqual(afterVfxIn({ duration: 4 }, { type: 'label', at: [139, 35], text: 'x' }, ph), ph);
});

test('validateVfxIn: circle opens from a place on the map, given as [lng, lat]', () => {
  assert.deepEqual(validateVfxIn(shots({ duration: 1 }, { duration: 2, vfxIn: { type: 'circle', params: { at: [139.013, 35.32] } } })), []);
  assert.deepEqual(validateVfxIn(shots({ duration: 1 }, { duration: 2, vfxIn: { type: 'circle' } })), [], 'without at it opens from the middle of the screen');
  assert.match(validateVfxIn(shots({ duration: 1 }, { duration: 2, vfxIn: { type: 'circle', params: { at: [35.32, 139.013] } } }))[0]!, /lng, lat/);
  assert.match(validateVfxIn(shots({ duration: 1 }, { duration: 2, vfxIn: { type: 'circle', params: { at: 'Hakone' } } }))[0]!, /lng, lat/);
  assert.match(validateVfxIn(shots({ duration: 1 }, { duration: 2, vfxIn: { type: 'circle', params: { softness: 0 } } }))[0]!, /softness/);
});

test('circleUv: canvas pixels to shader coordinates, origin at the bottom left', () => {
  assert.deepEqual(circleUv({ x: 0, y: 0 }, 200, 100), [0, 1]);
  assert.deepEqual(circleUv({ x: 100, y: 50 }, 200, 100), [0.5, 0.5]);
  assert.deepEqual(circleUv({ x: 200, y: 100 }, 200, 100), [1, 0]);
});

test('circleReach: the circle grows until it covers the farthest corner, in screen proportions', () => {
  const aspect = 16 / 9;
  assert.ok(Math.abs(circleReach([0.5, 0.5], aspect) - Math.hypot(0.5 * aspect, 0.5)) < 1e-12);
  assert.ok(Math.abs(circleReach([0, 0], aspect) - Math.hypot(aspect, 1)) < 1e-12);
  // a center off screen still ends with the whole screen covered
  assert.ok(Math.abs(circleReach([1.5, 0.5], aspect) - Math.hypot(1.5 * aspect, 0.5)) < 1e-12);
});
