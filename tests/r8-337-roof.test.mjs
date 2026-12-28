import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = p => JSON.parse(readFileSync(p, 'utf8'));
const tf = read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
function pixel([x,z]) {
  const d = tf.a * tf.a + tf.b * tf.b;
  return [(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/d, (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/d];
}
test('R8 plot 337 roof and numbered bays follow the sales sheet', () => {
  const plot = read('public/data/willow-grove-plots.json').plots.find(p => p.id === 'V2-BARRATT-337');
  assert.ok(plot);
  const roof = plot.footprint.map(pixel);
  assert.ok(roof.every(([x,y]) => x >= 1399.8 && x <= 1441.2 && y >= 211.8 && y <= 247.2));
  const bays = read('public/data/site-details.json').driveways.filter(p => p.plotId === plot.id);
  assert.deepEqual(bays.map(p => p.bay).sort(), [1,2]);
  for (const bay of bays) assert.ok(bay.pts.map(pixel).every(([x]) => x <= 1400.2));
  assert.ok(plot.x !== 44.21 || plot.z !== -196.8);
});
