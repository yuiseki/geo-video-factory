// Thumbnails S2 (and S2 at 2x and 3x), S3, S7, S8, S8L and S9 of thumbs.md, from the backgrounds the renderer drew (shots/thumb-bg-*.json, --layer map):
//
//   node projects/2026/12/12/shibuya-complex-valley/trial/thumbs.mjs
//
// Writes out/thumbnail/s2.html, s3.html and their 1280x720 PNGs; JPGs under 2 MB are made with ffmpeg afterwards.
// The backgrounds are scaled up 6% from the top left so that the renderer's small credit line at the bottom right
// falls outside the frame; the sources go in the video description instead.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const here = path.dirname(new URL(import.meta.url).pathname);
const require = createRequire(path.join(here, '../../../../packages/renderer/package.json'));
const { chromium } = require('playwright');
const out = path.join(here, 'out', 'thumbnail');
fs.mkdirSync(out, { recursive: true });
const bg = (name) => 'file://' + path.join(here, 'out', `thumb-bg-${name}`, 'frames', '00000.jpg');

const css = `
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; height: 720px; overflow: hidden; position: relative; background: #0b111a;
  font-family: "Noto Sans CJK JP", sans-serif; color: #fff; }
.bg { position: absolute; top: 0; left: 0; width: 1280px; height: 720px; object-fit: cover;
  transform: scale(1.06); transform-origin: 0 0; }
.half { position: absolute; top: 0; width: 640px; height: 720px; overflow: hidden; }
.half .bg { width: 1280px; }
.headline { position: absolute; font-weight: 900; line-height: 1.08; letter-spacing: -0.02em;
  -webkit-text-stroke: 3px #0b111a; paint-order: stroke fill; text-shadow: 0 6px 24px rgba(0,0,0,.85); }
.accent { color: #fde047; }
.tag { position: absolute; font-weight: 900; font-size: 34px; padding: 6px 16px; border-radius: 6px;
  background: rgba(11,17,26,.82); border: 3px solid #fff; }
.scrim-top { position: absolute; inset: 0 0 auto 0; height: 300px;
  background: linear-gradient(180deg, rgba(8,13,22,.85), rgba(8,13,22,0)); }
`;

const pages = {
  // S2: the same camera, buildings on the left, the valley without buildings on the right
  s2: `
<div class="half" style="left:0"><img class="bg" src="${bg('buildings')}" style="left:-320px"></div>
<div class="half" style="left:640px"><img class="bg" src="${bg('valley-x1')}" style="left:-320px"></div>
<div style="position:absolute;left:636px;top:0;width:8px;height:720px;background:#fff"></div>
<div class="scrim-top"></div>
<div class="headline" style="left:48px;top:36px;font-size:92px">ビルを消したら、<br><span class="accent">渋谷</span>は谷だった</div>
`,
  // S3: the valley raised 3 times; each tag starts on a pixel whose tint reads its height (about 17 m and 36 m)
  s3: `
<img class="bg" src="${bg('valley')}">
<div class="scrim-top"></div>
<div class="headline" style="left:48px;top:36px;font-size:110px"><span class="accent">渋谷</span>は、谷の底</div>
<div class="tag" style="left:600px;top:272px;border-color:#2f7f9e">谷底 標高 約15m</div>
<div class="tag" style="left:110px;top:582px;border-color:#e8d48a">台地 標高 約35m</div>
`,
  // S7: the message in one picture: the valley, and every railway, main road and deck crammed into its bottom
  s7: `
<img class="bg" src="${bg('crammed')}">
<div class="scrim-top" style="height:340px"></div>
<div class="headline" style="left:48px;top:30px;font-size:104px"><span class="accent">渋谷</span>は谷。<br>そこに全部、詰めこんだ</div>
`,
  // S8: the valley raised 1.5 times, PLATEAU++ buildings faint and standing on it; S8L adds every railway and road
  s8: `
<img class="bg" src="${bg('dense')}">
<div class="scrim-top" style="height:260px"></div>
<div class="headline" style="left:48px;top:26px;font-size:112px">複雑すぎる谷、<span class="accent">渋谷</span></div>
`,
  s8l: `
<img class="bg" src="${bg('dense-lines')}">
<div class="scrim-top" style="height:260px"></div>
<div class="headline" style="left:48px;top:26px;font-size:112px">複雑すぎる谷、<span class="accent">渋谷</span></div>
`,
  // S2 at 2x: buildings standing on the raised ground on the left, the same valley without them on the right
  s2x2: `
<div class="half" style="left:0"><img class="bg" src="${bg('buildings-x2')}" style="left:-320px"></div>
<div class="half" style="left:640px"><img class="bg" src="${bg('valley-x2')}" style="left:-320px"></div>
<div style="position:absolute;left:636px;top:0;width:8px;height:720px;background:#fff"></div>
<div class="scrim-top" style="height:240px"></div>
<div class="headline" style="left:48px;top:26px;font-size:112px">複雑すぎる谷、<span class="accent">渋谷</span></div>
`,
  // S2 at 3x: buildings standing on the raised ground on the left, the same valley without them on the right
  s2x3: `
<div class="half" style="left:0"><img class="bg" src="${bg('buildings-x3')}" style="left:-320px"></div>
<div class="half" style="left:640px"><img class="bg" src="${bg('valley-x3')}" style="left:-320px"></div>
<div style="position:absolute;left:636px;top:0;width:8px;height:720px;background:#fff"></div>
<div class="scrim-top" style="height:240px"></div>
<div class="headline" style="left:48px;top:26px;font-size:112px">複雑すぎる谷、<span class="accent">渋谷</span></div>
`,
  // S9: S8 with each building as dense as it stands deep (opacityByFoot): the valley floor full, the uplands faint
  s9: `
<img class="bg" src="${bg('depth')}">
<div class="scrim-top" style="height:260px"></div>
<div class="headline" style="left:48px;top:26px;font-size:112px">複雑すぎる谷、<span class="accent">渋谷</span></div>
`,
};

const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
for (const [name, body] of Object.entries(pages)) {
  const file = path.join(out, `${name}.html`);
  fs.writeFileSync(file, `<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><style>${css}</style></head><body>${body}</body></html>`);
  await page.goto('file://' + file, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: path.join(out, `${name}.png`) });
  console.log(path.join(out, `${name}.png`));
}
await browser.close();
