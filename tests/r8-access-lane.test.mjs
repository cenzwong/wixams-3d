import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('the 164–167 access lane stays behind the source roof edges',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads;
  const index=roads.findIndex(r=>r.alignmentSource?.includes('indicative access lane'));
  assert.ok(index>=0);
  const pts=roads[index].pts.map(inv);
  for(const [x,y] of [[1060,794],[1010,792],[965,790],[934,784]])
    assert.ok(pts.some(([u,v])=>Math.hypot(u-x,v-y)<2));
  const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
  for(const n of [164,165,166,167])
    assert.ok(!hits.some(h=>h.id==='V2-BARRATT-'+n && h.roadIndex===index));
});
