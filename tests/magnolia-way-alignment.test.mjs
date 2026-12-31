import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Magnolia Way follows the reviewed source centreline and retains junctions',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads;
  const mag=roads.filter(r=>r.name==='Magnolia Way');
  const points=mag.flatMap(r=>r.pts).map(inv);
  for(const [x,y] of [[434,316],[449,400],[479,515],[526,654],[525,674],[518,692],[590,740],[671,760]])
    assert.ok(points.some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const junction=mag.flatMap(r=>r.pts).find(p=>Math.hypot(inv(p)[0]-479,inv(p)[1]-515)<2);
  assert.ok(roads.some(r=>r.name==='Primrose Drive' && r.pts.some(p=>Math.hypot(p[0]-junction[0],p[1]-junction[1])<0.03)));
});

test('Magnolia corner follows the curved asphalt below 204',()=>{
  const t=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(t.a*(x-t.tx)+t.b*(z-t.ty))/(t.a**2+t.b**2),
    (-t.b*(x-t.tx)+t.a*(z-t.ty))/(t.a**2+t.b**2)];
  const roads=read('public/data/town-context.json').roads;
  const i=roads.findIndex(r=>r.name==='Magnolia Way' && r.alignmentSource?.includes('corner bend'));
  assert.ok(i>=0);
  for(const [x,y] of [[500,706],[470,700],[420,688],[350,672]])
    assert.ok(roads[i].pts.map(inv).some(([u,v])=>Math.hypot(u-x,v-y)<2));
  assert.ok(!read('docs/qa/geometry-audit-report.json').carriagewayHits.some(h=>h.id==='V2-BARRATT-204' && h.roadIndex===i));
});
