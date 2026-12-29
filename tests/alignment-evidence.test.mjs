import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

test('Cromwell evidence separates garages, shared blocks and unknown boundaries', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  for (const id of ['V3-TW1-BLDG-6','V3-TW1-BLDG-27','V3-TW1-BLDG-30']) {
    assert.ok(report.includes(`| ${id} | Ancillary | Roof reviewed | Not applicable | Not applicable |`));
  }
  for (const id of ['V3-TW1-P101','V3-TW1-P102','V3-TW1-P133']) {
    assert.ok(report.includes(`| ${id} | Residential | Indicative roof | Boundary unverified | Unassigned |`));
  }
  assert.ok(report.includes('| V3-TW1-BLOCK-108-116 | Shared block · 9 units |'));
});

test('plan evidence coverage accounts for every published record', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  const table = report.split('## Evidence coverage by plan')[1].split('\n\n')[2];
  const rows = table.split('\n').filter(line => line.startsWith('|')).slice(2);
  const plots = [
    ...JSON.parse(readFileSync('public/data/willow-grove-plots.json')).plots,
    ...JSON.parse(readFileSync('public/data/developer-plans.json')).plots
  ];
  assert.equal(rows.length, new Set(plots.map(p => p.sitePlanId || p.parcel || 'Unassigned')).size);
  assert.equal(rows.reduce((sum, line) => sum + Number(line.split('|')[2].trim()), 0), plots.length);
});
