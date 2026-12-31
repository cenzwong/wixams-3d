import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const records = [
  ...JSON.parse(readFileSync('public/data/willow-grove-plots.json', 'utf8')).plots,
  ...JSON.parse(readFileSync('public/data/developer-plans.json', 'utf8')).plots,
];
const byId = new Map(records.map(plot => [plot.id, plot]));

const reusedPlotNumberPairs = [
  ['V2-BARRATT-R8-245', 'V2-BARRATT-32B-245'],
  ['V2-BARRATT-R8-246', 'V2-BARRATT-32B-246'],
  ['V2-BARRATT-R8-247', 'V2-BARRATT-32B-247'],
  ['V2-BARRATT-217', 'V2-DWH-31P2-6-P217'],
  ['V2-BARRATT-218', 'V2-DWH-31P2-6-P218'],
  ['V2-BARRATT-219', 'V2-DWH-31P2-10-P219'],
];

function centroid(plot) {
  return plot.footprint.reduce(
    (sum, [x, z]) => [sum[0] + x / plot.footprint.length, sum[1] + z / plot.footprint.length],
    [0, 0],
  );
}

test('reused plot numbers stay distinct across far-apart site plans', () => {
  for (const [firstId, secondId] of reusedPlotNumberPairs) {
    const first = byId.get(firstId);
    const second = byId.get(secondId);
    assert.ok(first, `missing ${firstId}`);
    assert.ok(second, `missing ${secondId}`);
    assert.equal(String(first.plotNumber), String(second.plotNumber));
    assert.notEqual(first.id, second.id);
    assert.notEqual(first.sitePlanId, second.sitePlanId);
    const [x1, z1] = centroid(first);
    const [x2, z2] = centroid(second);
    const separationM = Math.hypot(x1 - x2, z1 - z2);
    assert.ok(separationM > 500, `${firstId} and ${secondId} are ${separationM.toFixed(2)} m apart`);
  }
});
