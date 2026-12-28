import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const plots=read('public/data/willow-grove-plots.json').plots;
const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
function pixel([x,z]) {
  const dx=x-tf.tx,dz=z-tf.ty,d=tf.a*tf.a+tf.b*tf.b;
  return [(tf.a*dx+tf.b*dz)/d,(-tf.b*dx+tf.a*dz)/d];
}
test('Jasmine Lane Denford roofs follow the R8/R9 sheet and share edges',()=>{
  const expected={
    217:[[310,448],[328,448],[328,483],[310,483]],
    218:[[328,448],[345,448],[345,483],[328,483]],
    219:[[345,448],[363,448],[363,483],[345,483]]
  };
  for(const [n,points] of Object.entries(expected)) {
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    assert.match(p.geometryNote,/R8\/R9 sales sheet/);
    const actual=p.footprint.map(pixel);
    points.forEach(([x,y],i)=>assert.ok(Math.hypot(actual[i][0]-x,actual[i][1]-y)<0.05));
  }
});
