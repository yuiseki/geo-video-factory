import { test } from 'node:test';
import assert from 'node:assert/strict';
import { hasFullscreenPanel, labelAccent, labelPosition, lerpRect, panelExpandProgress } from '../src/overlay-position.js';

test('label offsets move the text in design pixels without moving the map anchor', () => {
  assert.deepEqual(labelPosition({ x: 800, y: 400 }, 2, [24, -40]), { left: '424px', top: '160px' });
  assert.deepEqual(labelPosition({ x: 800, y: 400 }, 2), { left: '400px', top: '200px' });
});

test('labelAccent uses default leader color when omitted and styles tag border when color is provided', () => {
  assert.deepEqual(labelAccent(), { leaderStroke: '#ffee54', tagStyle: {} });
  assert.deepEqual(labelAccent('  '), { leaderStroke: '#ffee54', tagStyle: {} });
  assert.deepEqual(labelAccent('#ff6b35'), {
    leaderStroke: '#ff6b35',
    tagStyle: { background: 'rgba(22, 22, 29, 0.90)', border: '3px solid #ff6b35' },
  });
});

test('hasFullscreenPanel detects when a fullscreen panel hides the underlying map credit', () => {
  assert.equal(hasFullscreenPanel([]), false);
  assert.equal(hasFullscreenPanel([{ type: 'panel', fullscreen: false }]), false);
  assert.equal(hasFullscreenPanel([{ type: 'panel', fullscreen: true }]), true);
});

test('hasFullscreenPanel hides the map credit only while the fullscreen panel is on screen', () => {
  // a photo shown for a few seconds inside a long shot must not take the credit bar away for the whole shot
  const photo = [{ type: 'panel', fullscreen: true, show: [0.4, 0.6] as [number, number] }];
  assert.equal(hasFullscreenPanel(photo, 0.2), false);
  assert.equal(hasFullscreenPanel(photo, 0.5), true);
  assert.equal(hasFullscreenPanel(photo, 0.8), false);
  assert.equal(hasFullscreenPanel([{ type: 'panel', fullscreen: true }], 0.8), true);
});

test('panelExpandProgress and lerpRect smoothly expand and collapse a map card', () => {
  assert.equal(panelExpandProgress(undefined, 0.5), 0);
  assert.equal(panelExpandProgress([0.2, 0.4], 0.1), 0);
  assert.equal(panelExpandProgress([0.2, 0.4], 0.3), 0.5);
  assert.equal(panelExpandProgress([0.2, 0.4], 0.5), 1);
  assert.equal(panelExpandProgress([0.2, 0.4], 0.7, [0.6, 0.8]), 0.5);
  assert.equal(panelExpandProgress([0.2, 0.4], 0.9, [0.6, 0.8]), 0);
  assert.deepEqual(
    lerpRect({ x: 1000, y: 200, w: 400, h: 300 }, { x: 0, y: 0, w: 1920, h: 1080 }, 0.5),
    { x: 500, y: 100, w: 1160, h: 690 },
  );
});

test('credits stay a right-aligned block by default and become one thin line along the bottom edge with creditBar', async () => {
  const { creditText, creditBoxStyle, creditBarHeight, subtitleBottom } = await import('../src/overlay-position.js');
  assert.equal(creditText(['a', 'b'], false), 'a\nb');
  assert.equal(creditText(['a', 'b'], true), 'a / b');
  assert.equal(creditText(['a', 'a', 'b'], true), 'a / b');

  const block = creditBoxStyle(false, false, false);
  assert.equal(block.bottom, '16px');
  assert.equal(block.right, '24px');
  assert.equal(block.textAlign, 'right');
  assert.equal(creditBoxStyle(false, true, false).bottom, '196px');
  assert.equal(creditBoxStyle(false, false, true).left, '24px');

  const bar = creditBoxStyle(true, false, false);
  assert.equal(bar.bottom, '0px');
  assert.equal(bar.left, '0px');
  assert.equal(bar.right, '0px');
  assert.equal(bar.whiteSpace, 'nowrap');
  assert.equal(bar.maxWidth, 'none');
  // the credit line is always the frame's bottom edge (owner, 2026-12-13); a subtitle sits on top of it
  assert.equal(creditBoxStyle(true, true, false).bottom, '0px');
  assert.equal(creditBarHeight, 22);
  assert.equal(subtitleBottom(true), '22px');
  assert.equal(subtitleBottom(false), '0px');
});
