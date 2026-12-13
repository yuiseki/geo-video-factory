// Thumbnail candidates for titles.md (案 1 to 5) drawn as SVG from thumb_data.py's JSON, captured at 1280x720:
//
//   node projects/2026/12/13/tokyo-dominated-by-konbini/trial/thumbs.mjs <data.json> <work dir> <out dir>
//
// Writes <work dir>/<name>.html and .png; JPGs under 2 MB are made with ffmpeg afterwards.
// 案 6 is not drawn: titles.md sets it aside because it mixes up the two Seibu groups.
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const here = path.dirname(new URL(import.meta.url).pathname);
const require = createRequire(path.join(here, '../../../../packages/renderer/package.json'));
const { chromium } = require('playwright');
const [dataPath, work] = process.argv.slice(2);
const D = JSON.parse(fs.readFileSync(dataPath, 'utf8'));
fs.mkdirSync(work, { recursive: true });

// one colour per chain, the same in every candidate
const COL = { familymart: '#139a48', seven: '#f0662a', lawson: '#2a6fd6', other: '#8b949e' };
const NAME = { familymart: 'ファミリーマート', seven: 'セブン-イレブン', lawson: 'ローソン', other: 'その他' };

// background map of one view: metres around the centre, north up; s = px per metre
function basemap(v, w, h, s, { ox = 0, oy = 0 } = {}) {
  const tx = (p) => `${(w / 2 + (p[0] - ox) * s).toFixed(1)},${(h / 2 - (p[1] - oy) * s).toFixed(1)}`;
  const d = (a, close) => 'M' + a.map(tx).join('L') + (close ? 'Z' : '');
  const layer = (arr, close, attrs) => `<path d="${arr.map((a) => d(a, close)).join('')}" ${attrs}/>`;
  return {
    tx,
    svg: `<rect width="${w}" height="${h}" fill="#ecebe4"/>
${layer(v.parks, true, 'fill="#d5e3c8"')}
${layer(v.water, true, 'fill="#b9d3e6"')}
${layer(v.buildings, true, 'fill="#d6d3c9" stroke="#c4c0b4" stroke-width="0.6"')}
${layer(v.minor, false, `fill="none" stroke="#fff" stroke-width="${Math.max(2, 7 * s)}" stroke-linecap="round"`)}
${layer(v.major, false, `fill="none" stroke="#fff" stroke-width="${Math.max(4, 16 * s)}" stroke-linecap="round"`)}
${layer(v.rail, false, 'fill="none" stroke="#6b6f76" stroke-width="3"')}`,
    poly: (arr, attrs) => layer(arr, true, attrs),
  };
}
function stores(list, tx, r, keep = () => true) {
  // FamilyMart last so the green is on top where markers overlap
  const order = { other: 0, lawson: 1, seven: 2, familymart: 3 };
  return list.filter(keep).sort((a, b) => order[a.chain] - order[b.chain]).map((p) => {
    const [x, y] = tx([p.x, p.y]).split(',');
    return `<circle cx="${x}" cy="${y}" r="${r}" fill="${COL[p.chain]}" stroke="#fff" stroke-width="${r / 3.2}"/>`;
  }).join('');
}
const legend = (chains, x, y, size = 26) => `<div class="legend" style="left:${x}px;top:${y}px;font-size:${size}px">${chains
  .map((c) => `<span><i style="background:${COL[c]}"></i>${NAME[c]}</span>`).join('')}</div>`;
const credit = (text) => `<div class="credit">${text}</div>`;
const OSM = '地図 © OpenStreetMap contributors　店の位置 AllThePlaces (CC0)';

const css = `
* { box-sizing: border-box; margin: 0; padding: 0; }
body { width: 1280px; height: 720px; overflow: hidden; position: relative; background: #ecebe4;
  font-family: "Noto Sans CJK JP", sans-serif; color: #111; }
svg { position: absolute; left: 0; top: 0; }
.h { position: absolute; white-space: nowrap; font-weight: 900; line-height: 1.05; letter-spacing: -0.03em;
  -webkit-text-stroke: 14px #fff; paint-order: stroke fill; }
.fm { color: ${COL.familymart}; }
.red { color: #d7261e; }
.chip { position: absolute; font-weight: 900; padding: 4px 18px 8px; border-radius: 10px; color: #fff; background: #111; }
.legend { position: absolute; display: flex; gap: 22px; font-weight: 700; background: rgba(255,255,255,.88); padding: 8px 16px; border-radius: 8px; }
.legend i { display: inline-block; width: .75em; height: .75em; border-radius: 50%; margin-right: 8px; border: 3px solid #fff; box-shadow: 0 0 0 1px #999; }
.credit { position: absolute; left: 0; bottom: 0; padding: 4px 14px; font-size: 17px; color: #fff; background: rgba(17,17,17,.72); }
`;
const page = (body) => `<!doctype html><meta charset="utf-8"><style>${css}</style><body>${body}</body>`;

const ike = D.views['池袋'];
const in200 = ike.stores.filter((p) => p.in200);
const fami200 = in200.filter((p) => p.chain === 'familymart').length;
if (in200.length !== 24 || fami200 !== 15) throw new Error(`池袋 200 m: ${in200.length} stores, ${fami200} FamilyMart (expected 24 and 15)`);

// a map of Ikebukuro: the station polygon, its 200 m buffer, and the stores inside the buffer
function ikebukuroMap(w, h, s, keep, ox = 0, oy = 0) {
  const b = basemap(ike, w, h, s, { ox, oy });
  return `<svg width="${w}" height="${h}">${b.svg}
${b.poly(ike.buffer200, 'fill="rgba(255,255,255,.35)" stroke="#111" stroke-width="4" stroke-dasharray="14 9"')}
${b.poly(ike.station, 'fill="rgba(17,17,17,.18)" stroke="#111" stroke-width="2"')}
${stores(ike.stores, b.tx, 13, (p) => p.in200 && keep(p))}</svg>`;
}

const loop = D.loop;
function loopMap(w, h, highlight) {
  const xs = loop.track.flat().map((p) => p[0]), ys = loop.track.flat().map((p) => p[1]);
  const s = Math.min(w / (Math.max(...xs) - Math.min(...xs)), h / (Math.max(...ys) - Math.min(...ys))) * 0.86;
  const ox = (Math.max(...xs) + Math.min(...xs)) / 2, oy = (Math.max(...ys) + Math.min(...ys)) / 2;
  const tx = (p) => [w / 2 + (p[0] - ox) * s, h / 2 - (p[1] - oy) * s];
  const track = loop.track.map((a) => 'M' + a.map((p) => tx(p).map((v) => v.toFixed(1)).join(',')).join('L')).join('');
  const st = loop.stations.map((q) => {
    const [x, y] = tx([q.x, q.y]); const r = 4 + q.total * 1.15;
    const hl = highlight[q.name];
    return `<circle cx="${x}" cy="${y}" r="${hl ? r * 1.6 : r}" fill="${hl ? hl.fill : '#fff'}" stroke="#111" stroke-width="${hl ? 5 : 3}"/>`;
  }).join('');
  const labels = loop.stations.filter((q) => highlight[q.name]).map((q) => {
    const [x, y] = tx([q.x, q.y]); const hl = highlight[q.name];
    return `<div class="h" style="left:${x + hl.dx}px;top:${y + hl.dy}px;font-size:${hl.size}px;-webkit-text-stroke-width:9px">${hl.text}</div>`;
  }).join('');
  return { svg: `<svg width="${w}" height="${h}"><path d="${track}" fill="none" stroke="#8a8f96" stroke-width="10" stroke-linejoin="round"/>${st}</svg>`, labels };
}
const n = Object.fromEntries(loop.stations.map((q) => [q.name, q]));

const pages = {
  // 案 1: the 山手線 loop, every station sized by its 200 m count, 池袋 in red
  'an1-yamanote-ikebukuro': (() => {
    const L = loopMap(640, 700, {
      池袋: { fill: '#d7261e', text: `池袋 1位<br>${n['池袋'].total}店`, dx: -300, dy: -30, size: 56 },
      新宿: { fill: '#fff', text: `新宿 ${n['新宿'].total}店`, dx: -190, dy: -24, size: 36 },
      渋谷: { fill: '#fff', text: `渋谷 ${n['渋谷'].total}店`, dx: -190, dy: -24, size: 36 },
      東京: { fill: '#fff', text: `東京 ${n['東京'].total}店`, dx: 40, dy: -24, size: 36 },
    });
    return `<div style="position:absolute;left:600px;top:10px">${L.svg}${L.labels}</div>
<div class="h" style="left:52px;top:70px;font-size:96px">山手線で<br>コンビニ<br>最多は<br><span class="red">池袋</span>!?</div>
<div class="chip" style="left:56px;top:560px;font-size:34px">駅から200m　新宿じゃない</div>`;
  })(),
  // 案 2: Ikebukuro, the 24 stores within 200 m, FamilyMart in green, 15 / 24 big
  'an2-ikebukuro-famima': `${ikebukuroMap(1280, 720, 0.78, () => true, -390, 30)}
<div class="h" style="left:44px;top:28px;font-size:104px">池袋は<br><span class="fm">ファミマ</span>だらけ？</div>
<div class="h" style="left:52px;top:300px;font-size:150px"><span class="fm">15</span><span style="font-size:90px"> / 24店</span></div>
${legend(['familymart', 'seven', 'lawson', 'other'], 52, 520, 24)}
<div class="chip" style="left:52px;top:580px;font-size:30px">山手線1位　駅から200m</div>
${credit(OSM)}`,
  // 案 3 (補足を直したもの): three bars, 新宿 and 渋谷 crossed out
  'an3-not-shinjuku': (() => {
    const bars = [['池袋', n['池袋'].total, '#d7261e', false], ['新宿', n['新宿'].total, '#9aa0a6', true], ['渋谷', n['渋谷'].total, '#9aa0a6', true]];
    const bw = 700 / 24;
    return `<div style="position:absolute;inset:0;background:#f6f5ef"></div>
<div class="h" style="left:52px;top:30px;font-size:44px;-webkit-text-stroke-width:0">山手線でコンビニが一番多い駅は</div>
<div class="h" style="left:46px;top:92px;font-size:100px">新宿じゃない。<br>渋谷でもない。</div>
${bars.map(([name, v, c, x], i) => `<div style="position:absolute;left:80px;top:${345 + i * 112}px;font-weight:900;font-size:64px;line-height:1">${name}</div>
<div style="position:absolute;left:260px;top:${345 + i * 112}px;width:${v * bw}px;height:70px;background:${c};border-radius:6px"></div>
<div style="position:absolute;left:${275 + v * bw}px;top:${345 + i * 112}px;font-weight:900;font-size:60px;line-height:1.1">${v}店</div>
${x ? `<div style="position:absolute;left:${400 + v * bw}px;top:${322 + i * 112}px;font-weight:900;font-size:96px;line-height:1;color:#d7261e">×</div>` : `<div style="position:absolute;left:${420 + v * bw}px;top:${335 + i * 112}px;font-weight:900;font-size:76px;line-height:1;color:#d7261e">1位</div>`}`).join('')}
<div class="chip" style="left:52px;top:670px;font-size:24px;padding:2px 14px 4px">山手線30駅　駅から200mの店の数 (AllThePlaces の5チェーン)</div>`;
  })(),
  // 案 4: the former and the current head office, stores within 800 m, FamilyMart in green
  'an4-two-head-offices': (() => {
    const half = (key, left, label, share) => {
      const v = D.views[key]; const b = basemap(v, 640, 720, 0.36);
      const r800 = 800 * 0.36;
      const fami = v.stores.filter((p) => p.chain === 'familymart').length;
      return `<div style="position:absolute;left:${left}px;top:0;width:640px;height:720px;overflow:hidden"><svg width="640" height="720">${b.svg}
<circle cx="320" cy="360" r="${r800}" fill="rgba(255,255,255,.3)" stroke="#111" stroke-width="4" stroke-dasharray="14 9"/>
${stores(v.stores, b.tx, 9)}
<rect x="304" y="344" width="32" height="32" fill="#111" stroke="#fff" stroke-width="4"/></svg>
<div class="h" style="left:28px;top:150px;font-size:62px">${label}</div>
<div class="h" style="left:28px;top:560px;font-size:44px">ファミマ <span class="fm" style="font-size:84px">${share}</span><span style="font-size:30px"> (${fami}/${v.stores.length}店)</span></div></div>`;
    };
    if (Math.round(100 * D.views.sunshine.stores.filter((p) => p.chain === 'familymart').length / D.views.sunshine.stores.length) !== 52) throw new Error('sunshine share');
    return `${half('sunshine', 0, '池袋＝旧本社', '52%')}${half('msb', 640, '田町＝今の本社', '26%')}
<div style="position:absolute;left:636px;top:0;width:8px;height:720px;background:#fff"></div>
<div class="h" style="left:28px;top:24px;font-size:96px"><span class="fm">ファミマ</span>の地図が、変だ</div>
<div style="position:absolute;left:28px;top:500px;font-weight:700;font-size:26px;background:rgba(255,255,255,.88);padding:4px 12px;border-radius:6px">本社から800m</div>
${credit(OSM)}`;
  })(),
  // 案 5: the same Ikebukuro map, before and after removing FamilyMart
  'an5-remove-famima': `<div style="position:absolute;left:0;top:0;width:640px;height:720px;overflow:hidden">${ikebukuroMap(640, 720, 0.5, () => true, 40, 0)}</div>
<div style="position:absolute;left:640px;top:0;width:640px;height:720px;overflow:hidden">${ikebukuroMap(640, 720, 0.5, (p) => p.chain !== 'familymart', 40, 0)}</div>
<div style="position:absolute;left:636px;top:0;width:8px;height:720px;background:#fff"></div>
<div class="h" style="left:36px;top:24px;font-size:100px"><span class="fm">ファミマ</span>を消すと、</div>
<div class="h" style="left:36px;top:470px;font-size:72px">1位 <span style="font-size:110px">24</span>店</div>
<div class="h" style="left:680px;top:430px;font-size:80px">池袋は<span class="red" style="font-size:140px">4位</span></div>
<div class="h" style="left:684px;top:600px;font-size:44px">9店 (1位は新宿)</div>
${legend(['familymart', 'seven', 'lawson', 'other'], 40, 150, 22)}
${credit(OSM + '　駅から200m')}`,
};

const browser = await chromium.launch();
const pg = await browser.newPage({ viewport: { width: 1280, height: 720 } });
for (const [name, body] of Object.entries(pages)) {
  const html = path.join(work, `${name}.html`);
  fs.writeFileSync(html, page(body));
  await pg.goto('file://' + html, { waitUntil: 'load' });
  await pg.evaluate(() => document.fonts.ready);
  await pg.screenshot({ path: path.join(work, `${name}.png`) });
  console.log(name);
}
await browser.close();
