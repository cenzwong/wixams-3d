import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');

const id = 'V2-DWH-R6R7-10-P2328';
const output = process.env.QA_DIR || '/tmp/wixams-price-review';
const siteUrl = process.env.SITE_URL || 'http://127.0.0.1:4175';
mkdirSync(output, { recursive: true });
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
try {
  for (const [mode, width, height] of [
    ['svg', 390, 844],
    ['webgl', 1440, 844],
  ]) {
    const page = await browser.newPage({ viewport: { width, height }, hasTouch: width < 600 });
    page.setDefaultTimeout(60000);
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    const hash = mode === 'svg'
      ? `#fallback=svg&place=plot%3A${id}`
      : `#cv=source-plans&dim=2d&plot=${id}`;
    await page.goto(`${siteUrl}/${hash}`, { waitUntil: 'domcontentloaded' });
    const card = page.locator(mode === 'svg' ? '.svg-fallback-card' : '.detail-panel');
    await card.waitFor({ state: 'visible' });
    const content = await card.innerText();
    assert.match(content, /Last listed £242,250–£249,491 · 6 reserved plots/);
    assert.match(content, /David Wilson Homes Willow Grove live ISP, plots 23–28, observed 2026-12-25/);
    assert.deepEqual(errors, []);
    await page.screenshot({ path: `${output}/dwh-falkirk-${mode}-${width}.png`, fullPage: false });
    console.log(`Price range passed: ${mode} ${width}×${height}`);
    await page.close();
  }
} finally {
  await browser.close();
}
