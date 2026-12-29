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
