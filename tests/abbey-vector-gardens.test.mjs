import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {plotOptions} from '../src/data/locationNavigation.js';
import {searchAll} from '../src/data/filters.js';
import {houseTypeDisplayLabel,plotDisplayLabel} from '../src/data/plotLabels.js';
import {homeMediaForPlot} from '../src/data/homeMedia.js';
const read = p => JSON.parse(readFileSync(p, 'utf8'));

test('Abbey landmark plots remain flat boundaries pending roof verification', () => {
  const plots = read('public/data/developer-plans.json').plots
    .filter(p => p.sitePlanId === 'v3-abbey-royal-gardens-svg');
  const details = read('public/data/site-details.json');
  const audit = read('docs/qa/geometry-audit-report.json');
  assert.equal(plots.length, 151);
  assert.ok(plots.every(p => p.geometryAccuracy === 'site_plan_plot_boundary'));
  assert.ok(!details.gardens.some(g => g.id.startsWith('GDN-ABBEY-')));
  const ids = new Set(plots.map(p => p.id));
  assert.ok(!audit.carriagewayHits.some(h => ids.has(h.id)));
  assert.ok(!audit.genuineOverlaps?.some?.(h => ids.has(h.id)));
});

test('Abbey SVG plot IDs and publisher plot-type matches are shown without ordinal confusion', () => {
  const plots = read('public/data/developer-plans.json').plots
    .filter(p => p.sitePlanId === 'v3-abbey-royal-gardens-svg');
  const plot29 = plots.find(p => p.plotNumber === '29');
  const grouped = plots.find(p => p.plotIdentityStatus === 'shared_outline_multiple_plot_ids');
  assert.ok(plot29);
  assert.notEqual(plot29.plotOutlineIndex, 29);
  assert.equal(plot29.houseType, 'The Usher A');
  assert.equal(plot29.bedrooms, 2);
  assert.equal(plot29.houseTypeIdentityStatus, 'developer_page_plot_match');
  assert.equal(plotDisplayLabel(plot29), 'Plot 29');
  assert.equal(houseTypeDisplayLabel(plot29), 'The Usher A');
  assert.equal(homeMediaForPlot(plot29).url, plot29.houseTypeSourceUrl);
  assert.equal(searchAll('29', [plot29], {features:[]})[0].item, plot29);
  assert.ok(grouped);
  assert.equal(grouped.plotNumber, null);
  assert.match(plotDisplayLabel(grouped), /Shared site-plan outline · plots/);
  assert.match(houseTypeDisplayLabel(grouped), /unverified/);
  assert.equal(searchAll('220', [grouped], {features:[]}).length, 0);
  const picker = plotOptions([plot29, grouped]);
  assert.match(picker, />Plot 29 · The Usher A/);
  assert.match(picker, /Shared site-plan outline/);
});
