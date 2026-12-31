import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Bellflower Road turns clear of the 131 and 135 roofs',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads.filter(r=>r.name==='Bellflower Road');
  const pts=roads.flatMap(r=>r.pts).map(inv);
  for(const [x,y] of [[1746,420],[1703,455],[1676,501]])
    assert.ok(pts.some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
  for(const id of ['V2-BARRATT-135','V2-BARRATT-R8-131'])
    assert.ok(!hits.some(h=>h.id===id && h.roadName==='Bellflower Road'),id);
});
