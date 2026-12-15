// 動画のコマを切り出して、文字と矢印を重ねたサムネイル (1280x720 の JPG) を作る。
// 使い方 (packages/renderer の playwright を使うので、そこから呼ぶ):
//   cd packages/renderer && node ../../.agents/skills/geo-video-thumbnail/assets/frame_thumbnail.mjs <spec.json>
// spec.json: { "video": "動画への相対パス (spec.json から)", "out": "出力フォルダ (同)", "thumbs": [ {
//   "name": "f1-xxx", "panels": [ { "t": 秒, "src": [x,y,w,h] (1920x1080 のコマの中の切り出し), "dst": [x,y,w,h] (1280x720 の中) } ],
//   "bands": [ { "dst": [x,y,w,h], "css": "linear-gradient(...)" } ],
//   "texts": [ { "html": "…", "x": 40, "y": 30, "size": 88, "color": "#fff", "align": "left", "width": 1200 } ],
//   "svg": "<circle …/>" (1280x720 の座標) } ] }
// 書体は spec の "font" (ttf への相対パス) か環境変数 THUMB_FONT。無ければ Noto Sans CJK JP Black。
// 出力名に付ける接尾辞は環境変数 THUMB_SUFFIX。
import { createRequire } from "node:module";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

// playwright は呼び出したフォルダ (packages/renderer) の node_modules から読む。
const { chromium } = createRequire(process.cwd() + "/")("playwright");
const specPath = path.resolve(process.argv[2]);
const base = path.dirname(specPath);
const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
const video = path.resolve(base, spec.video);
const out = path.resolve(base, spec.out ?? ".");
const work = fs.mkdtempSync("/tmp/frame-thumb-");
fs.mkdirSync(out, { recursive: true });

const frame = (t) => {
  const f = path.join(work, `f_${String(t).replace(".", "_")}.png`);
  if (!fs.existsSync(f)) execFileSync("ffmpeg", ["-v", "error", "-y", "-ss", String(t), "-i", video, "-frames:v", "1", "-vf", "scale=1920:1080", f]);
  return f;
};

// 文字は 3 枚重ね: 外側の縁 (白か黒)、内側の縁 (赤)、塗り (黄)。YouTube の定番の「黄色に赤い縁取り」。
// "kind": "w" の文字は白に黒い縁 (補足のラベル用)。html のタグは外して描く。
// 太い書体のほうが黄色の塗りが残る。Dela Gothic One (OFL、https://github.com/google/fonts の ofl/delagothicone) を tmp/.cache/fonts/ に置いて使った。
const fontPath = process.env.THUMB_FONT ? path.resolve(process.env.THUMB_FONT) : spec.font ? path.resolve(base, spec.font) : null;
// 文字は SVG の text で描く (縁の角を丸くするため。CSS の text-stroke は角がとがる)。
const esc = (x) => x.replace(/<[^>]+>/g, "").replace(/&/g, "&amp;").replace(/</g, "&lt;");
const layer = (t) => {
  const w = t.kind === "w";
  const mid = t.stroke ?? Math.round(t.size * 0.09), outer = mid + Math.round(t.size * 0.08);
  const at = `x="${t.x}" y="${t.y + t.size * 0.98}" font-size="${t.size}" stroke-linejoin="round" stroke-linecap="round"${t.spacing != null ? ` letter-spacing="${t.spacing}"` : ""}`;
  const L = (stroke, sw, fill) => `<text ${at} fill="${fill}" stroke="${stroke}" stroke-width="${sw * 2}">${esc(t.html)}</text>`;
  return w
    ? L("#000", mid, "#000") + `<text ${at} fill="#fff">${esc(t.html)}</text>`
    : L(t.outer ?? "#fff", outer, t.outer ?? "#fff") + L("#e60012", mid, "#e60012") + `<text ${at} fill="${t.color ?? "#ffe600"}">${esc(t.html)}</text>`;
};
const html = (th) => `<!doctype html><meta charset="utf-8"><style>
${fontPath ? `@font-face{font-family:"Thumb";src:url("file://${fontPath}")}` : ""}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1280px;height:720px;overflow:hidden;background:#000;position:relative;font-family:${fontPath ? '"Thumb",' : ""}"Noto Sans CJK JP","Noto Sans JP",sans-serif;font-weight:${fontPath ? 400 : 900}}
.p{position:absolute;overflow:hidden}.p img{position:absolute;transform-origin:0 0}
.b{position:absolute}
.t{position:absolute;line-height:1.14;letter-spacing:.02em;white-space:nowrap;paint-order:stroke fill;-webkit-text-stroke-linejoin:round;stroke-linejoin:round}
.t.o em,.t.o b{font-style:normal;font-weight:inherit;color:inherit}
.t.f em{font-style:normal;color:#fff}.t.f b{font-weight:inherit;color:#ff3b30}
svg{position:absolute;left:0;top:0}svg text{font-family:inherit;font-weight:inherit}
</style>
${th.panels.map((p) => { const [sx, sy, sw, sh] = p.src ?? [0, 0, 1920, 1080]; const [dx, dy, dw, dh] = p.dst ?? [0, 0, 1280, 720]; const k = Math.max(dw / sw, dh / sh);
  return `<div class="p" style="left:${dx}px;top:${dy}px;width:${dw}px;height:${dh}px"><img src="file://${frame(p.t)}" style="width:${1920 * k}px;height:${1080 * k}px;left:${-sx * k}px;top:${-sy * k}px;${p.filter ? `filter:${p.filter}` : ""}"></div>`; }).join("")}
${(th.bands ?? []).map((b) => `<div class="b" style="left:${b.dst[0]}px;top:${b.dst[1]}px;width:${b.dst[2]}px;height:${b.dst[3]}px;background:${b.css}"></div>`).join("")}
<svg width="1280" height="720" viewBox="0 0 1280 720"><defs><marker id="a" markerWidth="5" markerHeight="5" refX="2.2" refY="2.5" orient="auto"><path d="M0,0 L5,2.5 L0,5 z" fill="#e60012"/></marker></defs>${th.svg ?? ""}${(th.texts ?? []).map(layer).join("")}</svg>`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
for (const th of spec.thumbs) {
  const h = path.join(work, th.name + ".html");
  fs.writeFileSync(h, html(th));
  await page.goto("file://" + h, { waitUntil: "networkidle" });
  await page.evaluate(() => document.fonts.ready);
  const png = path.join(work, th.name + ".png");
  await page.screenshot({ path: png });
  const jpg = path.join(out, th.name + (process.env.THUMB_SUFFIX ?? "") + ".jpg");
  execFileSync("ffmpeg", ["-v", "error", "-y", "-i", png, "-q:v", "3", jpg]);
  console.log(jpg, fs.statSync(jpg).size);
}
await browser.close();
fs.rmSync(work, { recursive: true, force: true });
