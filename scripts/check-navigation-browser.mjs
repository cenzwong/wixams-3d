import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import assert from 'node:assert/strict';

const browser = await chromium.launch({
  headless: true, executablePath: process.env.CHROMIUM,
  args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
try {
  for (const viewport of [{ width: 390, height: 844 }, { width: 1440, height: 844 }]) {
    for (const mode of ['svg', 'webgl']) {
      const mobile = viewport.width < 600;
      const context = await browser.newContext({ viewport, hasTouch: mobile });
      const page = await context.newPage();
      page.setDefaultTimeout(30000);
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.goto('http://127.0.0.1:4173/' + (mode === 'svg' ? '#fallback=svg' : ''), { waitUntil: 'domcontentloaded' });
      const picker = page.locator(mode === 'svg' ? '#svg-place' : '#location-picker');
      await picker.waitFor({ state: 'attached', timeout: 60000 });
      if (mode === 'webgl') {
        assert.equal(await page.locator('#svg-place').count(), 0, 'WebGL must not silently fall back');
        assert.ok(await page.locator('canvas').count(), 'WebGL canvas missing');
      }
      const openPanel = async () => {
        if (mode !== 'webgl' || !mobile) return;
        const toggle = page.locator('#btn-toggle-sidebar');
        const sidebar = page.locator('#location-picker').locator('xpath=ancestor::aside[1]');
        if (await sidebar.count() && !(await sidebar.getAttribute('class') || '').includes('is-open'))
          await toggle.tap();
      };
      if (mode === 'webgl') {
        await page.locator('[data-dim="2d"]').click();
        await page.waitForFunction(() => new URLSearchParams(location.hash.slice(1)).get('dim') === '2d');
      }
      await openPanel();
      for (const place of ['v3-cromwell-place', 'greenway-view', 'parcel-tilia-greenway-view']) {
        await picker.selectOption(place, { force: true });
        await page.waitForFunction(({ mode, place }) => {
          const h = new URLSearchParams(location.hash.slice(1));
          return h.get(mode === 'svg' ? 'place' : 'view') === place;
        }, { mode, place });
        await openPanel();
        const trail = page.locator(mode === 'svg' ? '#svg-location-trail' : '#location-trail');
        assert.ok((await trail.textContent()).includes('Cromwell Place'));
      }
      await page.goBack();
      await page.waitForFunction(selector => document.querySelector(selector)?.value === 'greenway-view',
        mode === 'svg' ? '#svg-place' : '#location-picker');
      await page.goForward();
      await page.waitForFunction(selector => document.querySelector(selector)?.value === 'parcel-tilia-greenway-view',
        mode === 'svg' ? '#svg-place' : '#location-picker');
      await page.reload({ waitUntil: 'domcontentloaded' });
      await picker.waitFor({ state: 'attached', timeout: 60000 });
      assert.equal(await picker.inputValue(), 'parcel-tilia-greenway-view');
      await openPanel();
      const trail = page.locator(mode === 'svg' ? '#svg-location-trail' : '#location-trail');
      const town = trail.locator('[data-location="town"]');
      if (mobile) await town.tap();
      else { await town.focus(); await page.keyboard.press('Enter'); }
      await page.waitForFunction(() => !new URLSearchParams(location.hash.slice(1)).get('place')
        && !new URLSearchParams(location.hash.slice(1)).get('view'));
      await page.goBack();
      await picker.waitFor({ state: 'attached' });
      assert.equal(await picker.inputValue(), 'parcel-tilia-greenway-view');
      if (mode === 'svg' && mobile) {
        await page.locator('#svg-plot').selectOption('V3-GW-TILIA-129');
        const detail = page.locator('.svg-fallback-card');
        const budgetSummary = page.locator('.budget-panel summary');
        assert.equal(await detail.isVisible(), true, 'plot card should show before opening budget');

        const matchingTypes = detail.locator('.svg-matching-types');
        await matchingTypes.focus();
        await page.keyboard.press('Enter');
        await page.waitForFunction(() => document.querySelector('.budget-panel')?.open
          && document.querySelector('.svg-fallback-card')?.hidden);
        assert.ok((await page.locator('.budget-detail-note').innerText()).includes('Close Budget & results'));
        assert.equal(await page.locator('.budget-detail-note').getAttribute('role'), 'status');
        assert.equal(await page.locator('.budget-detail-note').getAttribute('aria-live'), 'polite');
        assert.equal(await page.evaluate(() => document.activeElement === document.querySelector('.budget-panel summary')), true,
          'keyboard focus should move to the open budget summary when its focused plot card is hidden');

        await budgetSummary.click();
        await page.waitForFunction(() => !document.querySelector('.budget-panel')?.open
          && !document.querySelector('.svg-fallback-card')?.hidden
          && !document.querySelector('.budget-detail-note'));

        await budgetSummary.click();
        await page.waitForFunction(() => document.querySelector('.budget-panel')?.open
          && document.querySelector('.svg-fallback-card')?.hidden);
        assert.ok((await page.locator('.budget-detail-note').innerText()).includes('Close Budget & results'));

        await page.locator('.budget-panel .link-btn').click();
        await page.waitForFunction(() => {
          const buttons = [...document.querySelectorAll('.budget-list button')];
          return buttons.length >= 31 && buttons.at(-1)?.textContent === 'Show more';
        });
        const showMore = page.locator('.budget-list button').last();
        await showMore.focus();
        await page.keyboard.press('Enter');
        await page.waitForFunction(() => {
          const list = document.querySelector('.budget-list');
          return list?.contains(document.activeElement)
            && document.activeElement?.textContent === 'Show more';
        });
        assert.equal(await page.evaluate(() => document.querySelector('.budget-list')?.contains(document.activeElement)), true,
          'keyboard focus should remain in the result list after loading more');

        await budgetSummary.click();
        await page.waitForFunction(() => !document.querySelector('.budget-panel')?.open
          && !document.querySelector('.svg-fallback-card')?.hidden
          && !document.querySelector('.budget-detail-note'));
      }
      if (mode === 'webgl') {
        await page.locator('[data-dim="3d"]').click();
        await page.waitForFunction(() => !new URLSearchParams(location.hash.slice(1)).get('dim'));
        await openPanel();
        assert.equal(await picker.inputValue(), 'parcel-tilia-greenway-view');
      }
      if (mobile && mode === 'webgl') {
        const panel = await page.locator('.detail-panel').boundingBox();
        assert.ok(panel && panel.y > viewport.height / 2, 'Details cover the selected map centre');
      }
      assert.deepEqual(errors, [], mode + ' page errors');
      if (process.env.QA_DIR) await page.screenshot({path: `${process.env.QA_DIR}/${mode}-${viewport.width}.png`});
      await context.close();
      console.log('Navigation passed:', mode, viewport.width);
    }
  }
} finally {
  await browser.close();
}
