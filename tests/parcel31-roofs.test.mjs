import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const plots=read('public/data/developer-plans.json').plots;
const tf=read('scripts/developer_plans_locked.json').transforms.dwh_barratt_parcel31_ph2;
const roofs=read('data-src/digitised/parcel31_ph2_reviewed_roofs.json').roofs;
function pixel([x,z]) {
  const dx=x-tf.tx,dz=z-tf.ty,d=tf.a*tf.a+tf.b*tf.b;
  return [(tf.a*dx+tf.b*dz)/d,(-tf.b*dx+tf.a*dz)/d];
}
test('Parcel 31 Phase 2 reviewed roof outlines survive publication',()=>{
  for (const [id,expected] of Object.entries(roofs)) {
    const p=plots.find(p=>p.id===id);
    assert.ok(p,id);
    assert.match(p.geometryNote,/Wall lines and legal boundaries unverified/);
    assert.equal(p.footprint.length,expected.length,id);
    p.footprint.map(pixel).forEach(([x,y],i)=>
      assert.ok(Math.hypot(x-expected[i][0],y-expected[i][1])<0.05,id));
  }
});
test('Cromwell separate roof blocks retain the estimated unit total',()=>{
  const parts=plots.filter(p=>['V3-TW2-BLDG-36','V3-TW2-BLDG-36-part2'].includes(p.id));
  assert.equal(parts.length,2);
  assert.equal(parts.reduce((n,p)=>n+p.unitCount,0),4);
  assert.ok(parts.every(p=>p.geometryNote));
});
