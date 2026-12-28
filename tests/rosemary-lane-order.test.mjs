import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Rosemary Lane south arm follows the source junction without doubling back',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[ (tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2) ];
  const roads=read('public/data/town-context.json').roads.filter(r=>r.name==='Rosemary Lane' && r.alignmentSource);
  const arm=roads.find(r=>r.pts.length===5);
  assert.ok(arm);
  const pts=arm.pts.map(inv);
  for (const [i,expected] of [[1,[1292,331]],[2,[1307,245]],[3,[1308,220]],[4,[1288,190]]]) {
    assert.ok(Math.hypot(pts[i][0]-expected[0],pts[i][1]-expected[1])<2,JSON.stringify(pts));
  }
  assert.ok(pts.slice(1).every((p,i)=>i===0 || p[1]<pts[i][1]));
});
