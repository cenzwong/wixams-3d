import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
test('remaining alignment flags have evidence notes',()=>{
  const audit=JSON.parse(readFileSync('docs/qa/geometry-audit-report.json','utf8'));
  const note=readFileSync('docs/qa/remaining-alignment-evidence.md','utf8');
  for(const hit of audit.carriagewayHits) assert.ok(note.includes(hit.id),hit.id);
  for(const [id, depth] of [['V3-V32-BLDG-29','3.400'],['V3-GW-HOPKINS-28','2.750'],['V2-BARRATT-31P2-4','1.367'],['V2-BARRATT-189','1.329'],['V3-V32-BLDG-36','0.944'],['V2-BARRATT-190','0.530'],['V2-BARRATT-193','0.523']])
    assert.ok(note.includes(`| ${id} |`) && note.includes(`${depth} m`), `${id} measured audit record`);
  for(const pair of audit.buildingOverlaps.topGenuine)
    for(const id of [pair.a,pair.b]) assert.ok(note.includes(id),id);
  assert.match(note,/Hopkins plots 9, 10 and 12 secondary-sheet check/);
  assert.match(note,/39 fit controls/);
  assert.match(note,/20 independent checks/);
  assert.match(note,/Keep both 10\/9 and 10\/12 flags open/);
  assert.match(note,/Tilia affordable plots 88\/91 and 93\/94 secondary-sheet check/);
  assert.match(note,/None of the four plot labels is among the/);
  assert.ok(existsSync('docs/qa/hopkins-9-10-12-individual-source.jpg'));
  assert.ok(existsSync('docs/qa/hopkins-9-10-12-individual-overlay.jpg'));
  assert.ok(existsSync('docs/qa/tilia-aff-88-94-individual-source.jpg'));
  assert.ok(existsSync('docs/qa/tilia-aff-88-94-individual-overlay.jpg'));
});
