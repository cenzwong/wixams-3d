import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

test('closed loop road gaps retain access review without implying two dead ends',()=>{
  const report=JSON.parse(readFileSync('docs/road-topology-report.json'));
  const rows=report.endpoints2_5To10m.filter(r=>r.id==='mp25-station-approach');
  assert.equal(rows.length,2);
  assert.ok(rows.every(r=>r.closedLoop));
  assert.deepEqual(rows[0].xz,rows[1].xz);
  assert.match(readFileSync('docs/road-topology-report.md','utf8'),/closed loop/);
});

test('endpoint review register accounts for every gap without claiming a missing connection',()=>{
  const report=JSON.parse(readFileSync('docs/road-topology-report.json'));
  const register=readFileSync('docs/qa/road-endpoint-review.md','utf8');
  const rows=[...report.endpointsGt10m,...report.endpoints2_5To10m];
  assert.equal(rows.length,20);
  for(const row of rows){
    const label=`\`${row.id}\``;
    assert.ok(register.includes(label),`missing endpoint ${row.id}`);
    assert.ok(register.includes(`${row.gapM.toFixed(1)} |`),`missing gap ${row.id}`);
  }
  assert.match(register,/Unclassified; approved phase and kerb\/layout evidence needed/);
  assert.match(register,/One shared closed-loop point; possible future junction/);
  assert.match(register,/Do not snap or extend geometry/);
  assert.match(register,/BorBPC65\/4\/20/);
  assert.match(register,/4\.17 m RMSE/);
  assert.match(register,/too coarse to resolve kerb clearances/);
  assert.match(register,/Keep related endpoints unclassified/);
});
