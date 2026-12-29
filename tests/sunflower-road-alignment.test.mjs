import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Sunflower Road follows the corner beside plots 154 and 170',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads.filter(r=>r.name==='Sunflower Road');
  const pts=roads.flatMap(r=>r.pts).map(inv);
  for(const [x,y] of [[1360,805],[1360,697],[1360,652],[1355,600],[1274,805]])
    assert.ok(pts.some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
  for(const n of [154,170])
    assert.ok(!hits.some(h=>h.id==='V2-BARRATT-'+n && h.roadName==='Sunflower Road'));
});
