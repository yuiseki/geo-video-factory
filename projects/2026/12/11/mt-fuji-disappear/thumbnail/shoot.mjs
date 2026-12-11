// Shoot out/thumbnail/<k>.html at 1280x720 (Playwright from packages/renderer). Keys from argv, default a b c d.
import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('../../../../../packages/renderer/package.json'));
const { chromium } = require('playwright');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
const keys = process.argv.slice(2).length ? process.argv.slice(2) : ['a', 'b', 'c', 'd'];
for (const k of keys) {
  await page.goto('file://' + path.resolve(`out/thumbnail/${k}.html`), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: `out/thumbnail/${k}.png` });
}
await browser.close();
