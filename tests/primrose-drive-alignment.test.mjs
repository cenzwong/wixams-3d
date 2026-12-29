import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Primrose Drive clears the 243 frontage and retains its junctions',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads.filter(r=>r.name==='Primrose Drive');
  const pts=roads.flatMap(r=>r.pts).map(inv);
  for(const [x,y] of [[547,532],[594,539],[677,550],[726,555],[763,556],[800,540],[859,550]])
    assert.ok(pts.some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
  assert.ok(!hits.some(h=>h.id==='V2-BARRATT-R8-243' && h.roadName==='Primrose Drive'));
});
