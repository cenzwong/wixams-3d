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
