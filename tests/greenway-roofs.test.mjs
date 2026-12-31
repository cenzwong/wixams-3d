import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read = path => JSON.parse(readFileSync(path,'utf8'));
const plots=read('public/data/developer-plans.json').plots;
const tf=read('scripts/developer_plans_locked.json').transforms.tilia_greenway_view;
function pixel([x,z]) {
  const dx=x-tf.tx, dz=z-tf.ty, d=tf.a*tf.a+tf.b*tf.b;
  return [(tf.a*dx+tf.b*dz)/d,(-tf.b*dx+tf.a*dz)/d];
}
test('reviewed Tilia roofs lie on the traced source-sheet row',()=>{
  for(const n of [80,81,82,83,84]) {
    const p=plots.find(p=>p.id==='V3-GW-TILIA-'+n);
    const pts=p.footprint.map(pixel);
    assert.ok(pts.every(([x,y])=>x>=614 && x<=733 && y>=857 && y<=940));
    assert.match(p.sourceLabel,/Tilia Greenway View/);
  }
  const p=plots.find(p=>p.id==='V3-GW-TILIA-78');
  assert.ok(p.footprint.map(pixel).every(([x,y])=>x>=654 && x<=698 && y>=779 && y<=825));
});

test('source vertices round-trip through the Tilia registration',()=>{
  const expected = {
    78:[[655,793],[677,780],[697,811],[674,824]],
    151:[[480,349],[515,349],[515,371],[480,371]],
    152:[[480,327],[515,327],[515,349],[480,349]],
    153:[[478,294],[514,294],[515,315],[479,315]],
    154:[[478,271],[513,271],[514,294],[478,294]],
    155:[[478,250],[512,250],[513,271],[478,271]],
    80:[[630,859],[650,868],[636.25,901],[615,892]],
    81:[[650,868],[670,877.5],[658.125,910],[636.25,901]],
    82:[[673.125,881.25],[690.625,888.75],[680,918.75],[660,911]],
    83:[[690.625,888.75],[710.625,895.75],[701.25,928.125],[680,918.75]],
    84:[[710.625,895.75],[731,905],[723.125,937],[701.25,928.125]],
  };
  for(const [n,points] of Object.entries(expected)) {
    const actual=plots.find(p=>p.id==='V3-GW-TILIA-'+n).footprint.map(pixel);
    points.forEach(([x,y],i)=>assert.ok(Math.hypot(actual[i][0]-x,actual[i][1]-y)<0.05));
  }
});

test('shared block outline excludes the neighbouring Glemford row',()=>{
  const block=plots.find(p=>p.id==='GV-APT-156-163');
  assert.equal(block.unitCount,8);
  const pts=block.footprint.map(pixel);
  assert.ok(pts.length>4);
  assert.ok(pts.every(([x,y])=>x>=444 && x<=519 && y>=145 && y<=230));
});
