// Shoot out/thumbnail/{a,b,c}.html at 1280x720 (Playwright from packages/renderer).
import { createRequire } from 'node:module';
import path from 'node:path';
const require = createRequire(path.resolve('../../../../../packages/renderer/package.json'));
const { chromium } = require('playwright');
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
for (const k of ['a', 'b', 'c']) {
  await page.goto('file://' + path.resolve(`out/thumbnail/${k}.html`), { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.screenshot({ path: `out/thumbnail/${k}.png` });
}
await browser.close();
