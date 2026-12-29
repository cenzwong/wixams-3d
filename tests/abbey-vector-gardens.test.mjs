import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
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
