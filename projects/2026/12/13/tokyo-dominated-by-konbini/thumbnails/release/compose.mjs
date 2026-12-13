// Puts the big words on the three thumbnail backgrounds (make_shots.py, then render.sh) and captures 1280x720 PNGs:
//
//   node thumbnails/release/compose.mjs <project dir> <out dir>
//
// Big words only: no legends, no small notes (they cannot be read at thumbnail size). No answer either: no town
// names, no winning chain, no ranking. Yellow marks the question, as the video's accent.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const here = path.dirname(new URL(import.meta.url).pathname);
const require = createRequire(path.join(here, '../../../../../../../packages/renderer/package.json'));
const { chromium } = require('playwright');
const [project, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });

const bg = (name) => 'data:image/jpeg;base64,' +
  fs.readFileSync(path.join(project, 'out/thumbs', name, 'frames/00000.jpg')).toString('base64');

const css = `
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; height: 720px; overflow: hidden; position: relative; font-family: "Noto Sans CJK JP", sans-serif; }
.bg { position: absolute; inset: 0; background-size: cover; background-position: center; }
.shade { position: absolute; inset: 0; }
.h { position: absolute; white-space: nowrap; font-weight: 900; line-height: 1.08; letter-spacing: -0.02em;
  color: #fff; -webkit-text-stroke: 16px #111; paint-order: stroke fill; }
`;

const Y = '#ffd23f';  // the one thing to look at, as in the video
const LEFT = 'linear-gradient(90deg, rgba(0,0,0,.62) 0%, rgba(0,0,0,0) 58%)';
const THUMBS = {
  'w1-raised-question': {
    shade: 'linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 45%)',
    words: [
      { x: 44, y: 26, size: 92, text: '東京で一番' },
      { x: 44, y: 130, size: 112, text: 'コンビニに' },
      { x: 44, y: 254, size: 112, text: '支配された町は？', color: Y },
    ],
  },
  'w2-raised-from-west': {
    shade: 'linear-gradient(180deg, rgba(0,0,0,.45) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 70%, rgba(0,0,0,.55) 100%)',
    words: [
      { x: 44, y: 22, size: 100, text: '東京で一番コンビニに' },
      { right: 44, y: 580, size: 108, text: '支配された街は？', color: Y },
    ],
  },
  'w3-flat-mesh': {
    shade: LEFT,
    words: [
      { x: 40, y: 150, size: 100, text: '東京23区の' },
      { x: 40, y: 270, size: 108, text: 'コンビニを' },
      { x: 40, y: 410, size: 116, text: '8,210マスで', color: Y },
      { x: 40, y: 540, size: 116, text: '数えた', color: Y },
    ],
  },
  'w4-every-store': {
    shade: LEFT,
    words: [
      { x: 40, y: 150, size: 100, text: '東京23区の' },
      { x: 40, y: 270, size: 116, text: 'コンビニを' },
      { x: 40, y: 410, size: 116, text: '全部', color: Y },
      { x: 40, y: 540, size: 116, text: '地図にした', color: Y },
    ],
  },
  'w4b-store-heat': {
    shade: LEFT,
    words: [
      { x: 40, y: 150, size: 100, text: '東京23区の' },
      { x: 40, y: 270, size: 116, text: 'コンビニを' },
      { x: 40, y: 410, size: 116, text: '全部', color: Y },
      { x: 40, y: 540, size: 116, text: '地図にした', color: Y },
    ],
  },
  'w5-wards-question': {
    shade: LEFT,
    words: [
      { x: 40, y: 170, size: 108, text: '区ごとに' },
      { x: 40, y: 300, size: 108, text: '一番多い' },
      { x: 40, y: 440, size: 116, text: 'コンビニは？', color: Y },
    ],
  },
  'w6-walking-reaches': {
    shade: LEFT,
    words: [
      { x: 40, y: 150, size: 96, text: '東京の8,210か所' },
      { x: 40, y: 270, size: 96, text: 'から歩いて5分' },
      { x: 40, y: 410, size: 116, text: 'コンビニは', color: Y },
      { x: 40, y: 540, size: 116, text: '何軒？', color: Y },
    ],
  },
};

const word = (w) => `<div class="h" style="${w.right !== undefined ? `right:${w.right}px` : `left:${w.x}px`};top:${w.y}px;` +
  `font-size:${w.size}px;${w.color ? `color:${w.color};` : ''}${w.stroke ? `-webkit-text-stroke-color:${w.stroke};` : ''}">${w.text}</div>`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
for (const [name, t] of Object.entries(THUMBS)) {
  const html = `<!DOCTYPE html><meta charset="utf-8"><style>${css}</style>
<div class="bg" style="background-image:url(${bg(name)})"></div><div class="shade" style="background:${t.shade}"></div>
${t.words.map(word).join('\n')}`;
  await page.setContent(html);
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(out, `${name}.png`) });
  console.log(name);
}
await browser.close();
