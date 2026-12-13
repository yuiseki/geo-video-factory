// Puts the big words on the three thumbnail backgrounds (make_shots.py, then render.sh) and captures 1280x720 PNGs:
//
//   node thumbnails/release/compose.mjs <project dir> <out dir>
//
// Big words only: no legends, no small notes (they cannot be read at thumbnail size). One colour per meaning:
// FamilyMart green, Seven-Eleven orange, the same as in the video.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const here = path.dirname(new URL(import.meta.url).pathname);
const require = createRequire(path.join(here, '../../../../../../../packages/renderer/package.json'));
const { chromium } = require('playwright');
const [project, out] = process.argv.slice(2);
fs.mkdirSync(out, { recursive: true });

const FM = '#139a48', SEVEN = '#f0662a';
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

const THUMBS = {
  '1-tokyo-peaks': {
    shade: 'linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 45%)',
    words: [
      { x: 44, y: 26, size: 92, text: '東京で一番' },
      { x: 44, y: 130, size: 112, text: 'コンビニに' },
      { x: 44, y: 254, size: 112, text: '支配された町は？', color: '#ffd23f' },
    ],
  },
  '2-walk-5-minutes': {
    shade: 'linear-gradient(270deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 55%)',
    words: [
      { right: 40, y: 150, size: 100, text: '家から' },
      { right: 40, y: 262, size: 100, text: '歩いて5分' },
      { right: 40, y: 400, size: 118, text: 'コンビニは', color: '#ffd23f' },
      { right: 40, y: 530, size: 118, text: '何軒？', color: '#ffd23f' },
    ],
  },
  '3-chain-map': {
    shade: 'linear-gradient(90deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 55%)',
    words: [
      { x: 40, y: 170, size: 116, text: '都心は' },
      { x: 40, y: 296, size: 128, text: 'ファミマ', color: FM, stroke: '#fff' },
      { x: 40, y: 448, size: 116, text: 'まわりは' },
      { x: 40, y: 574, size: 128, text: 'セブン', color: SEVEN, stroke: '#fff' },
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
