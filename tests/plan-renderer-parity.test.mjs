import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { makeFlatPoly } from '../src/scene/gardenLayer.js';
import { ptsAttr } from '../src/scene/svgFallback.js';

const read = path => JSON.parse(readFileSync(path, 'utf8'));
const plots = read('public/data/willow-grove-plots.json').plots
  .concat(read('public/data/developer-plans.json').plots);
const gardens = read('public/data/site-details.json').gardens;
const close = (a, b) => Math.abs(a - b) < 0.0001;

for (const id of ['V2-BARRATT-476', 'V2-BARRATT-R8-292', 'V2-BARRATT-31P2-10']) {
  test('2D and 3D use the same roof and reviewed garden coordinates: ' + id, () => {
    const plot = plots.find(p => p.id === id);
    assert.ok(plot, id);
    const rings = [plot.footprint, ...gardens
      .filter(g => g.plotId === id && g.reviewStatus === 'indicative')
      .map(g => g.pts)];
    for (const ring of rings) {
      const svg = ptsAttr(ring).split(' ').map(p => p.split(',').map(Number));
      assert.deepEqual(svg, ring);
      const geometry = makeFlatPoly(ring);
      assert.ok(geometry);
      const pos = geometry.getAttribute('position');
      assert.ok(pos.count >= 3);
      for (let i = 0; i < pos.count; i++) {
        assert.ok(close(pos.getY(i), 0));
        assert.ok(svg.some(([x, z]) => close(pos.getX(i), x) && close(pos.getZ(i), z)),
          '3D vertex must match a 2D source vertex');
      }
      geometry.dispose();
    }
  });
}
