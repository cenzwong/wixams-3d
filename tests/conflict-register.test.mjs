import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {execFileSync} from 'node:child_process';
test('conflict register covers every audited overlap and road conflict',()=>{
  execFileSync('python3',['scripts/build_conflict_register.py','--check']);
  const audit=JSON.parse(readFileSync('docs/qa/geometry-audit-report.json'));
  const register=readFileSync('docs/qa/geometry-conflict-register.md','utf8');
  for(const {a,b} of audit.buildingOverlaps.topGenuine) assert.ok(register.includes(a+' / '+b));
  for(const {id} of audit.carriagewayHits) assert.ok(register.includes('| '+id+' |'));
});
