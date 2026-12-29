import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
test('remaining alignment flags have evidence notes',()=>{
  const audit=JSON.parse(readFileSync('docs/qa/geometry-audit-report.json','utf8'));
  const note=readFileSync('docs/qa/remaining-alignment-evidence.md','utf8');
  for(const hit of audit.carriagewayHits) assert.ok(note.includes(hit.id),hit.id);
  for(const pair of audit.buildingOverlaps.topGenuine)
    for(const id of [pair.a,pair.b]) assert.ok(note.includes(id),id);
});
