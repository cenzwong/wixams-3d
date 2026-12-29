import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Brook Meadows local Meadow Road follows the approved carriageway',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.bellway_parcel4_23_01008;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads;
  const i=roads.findIndex(r=>r.name==='Meadow Road' && r.alignmentSource?.includes('approved Parcel 4'));
  assert.ok(i>=0);
  const pts=roads[i].pts.map(inv);
  for(const [x,y] of [[940,619],[942,725],[945,810],[949,900]])
    assert.ok(pts.some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
  for(const n of [4,7,12])
    assert.ok(!hits.some(h=>h.id==='V4-BM-BLDG-'+n && h.roadIndex===i),String(n));
});
