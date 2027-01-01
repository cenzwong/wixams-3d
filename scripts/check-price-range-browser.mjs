import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
import assert from 'node:assert/strict';
const { chromium } = createRequire(import.meta.url)('playwright');

const id = 'V2-DWH-R6R7-10-P2328';
const moretonId = 'V2-DWH-31P2-34';
const moretonSitePlanId = 'v2-dwh-barratt-parcel31-ph2';
const output = process.env.QA_DIR || '/tmp/wixams-price-review';
const siteUrl = process.env.SITE_URL || 'http://127.0.0.1:4173';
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

    const moreton = await browser.newPage({ viewport: { width, height }, hasTouch: width < 600 });
    moreton.setDefaultTimeout(60000);
    const moretonErrors = [];
    moreton.on('pageerror', error => moretonErrors.push(error.message));
    const moretonHash = mode === 'svg'
      ? `#fallback=svg&place=plot%3A${moretonId}`
      : `#cv=source-plans&dim=2d&plot=${moretonId}`;
    await moreton.goto(`${siteUrl}/${moretonHash}`, { waitUntil: 'domcontentloaded' });
    const moretonCard = moreton.locator(mode === 'svg' ? '.svg-fallback-card' : '.detail-panel');
    await moretonCard.waitFor({ state: 'visible' });
    const moretonContent = await moretonCard.innerText();
    assert.match(moretonContent, /£835,000 asking/);
    assert.match(moretonContent, /Reference area estimate/);
    assert.match(moretonContent, /2,361 ft²/);
    assert.match(moretonContent, /another development/);
    await moreton.screenshot({ path: `${output}/dwh-moreton-card-${mode}-${width}.png`, fullPage: false });
    if (mode === 'svg') {
      await moreton.locator('.budget-panel summary').click();
      await moreton.getByLabel('Site plan / parcel').selectOption(moretonSitePlanId);
      await moreton.getByLabel('Developer').selectOption('David Wilson Homes');
      await moreton.getByLabel('Home type').selectOption('Moreton');
      await moreton.getByLabel('Max £/ft²').fill('400');
      await moreton.getByLabel('Area evidence').selectOption('verified');
      let budgetStatus = await moreton.locator('.budget-status').innerText();
      assert.match(budgetStatus, /No matches/);
      await moreton.getByLabel('Area evidence').selectOption('reference');
      budgetStatus = await moreton.locator('.budget-status').innerText();
      assert.match(budgetStatus, /1 record/);
      const result = moreton.locator('.budget-list button').first();
      await result.waitFor({ state: 'visible' });
      const resultText = await result.innerText();
      assert.match(resultText, /Plot 165/);
      assert.match(resultText, /possible match/);
      assert.match(resultText, /reference area estimate/);
      assert.match(resultText, /£353\.7\/ft²/);
      const areaEvidence = moreton.locator('.budget-list details');
      assert.equal(await areaEvidence.count(), 1);
      assert.match(await areaEvidence.locator('p').textContent(), /another development/);
      assert.equal(await areaEvidence.locator('a').count(), 3);
      await moreton.locator('.budget-list').scrollIntoViewIfNeeded();
      await moreton.screenshot({ path: `${output}/dwh-moreton-budget-${mode}-${width}.png`, fullPage: false });
      console.log(`Moreton reference filter passed: ${mode} ${width}×${height}`);
    }
    assert.deepEqual(moretonErrors, []);
    console.log(`Moreton card passed: ${mode} ${width}×${height}`);
    await moreton.close();
    await page.close();
  }
} finally {
  await browser.close();
}
