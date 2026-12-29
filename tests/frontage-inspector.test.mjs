import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';

const script = '.agents/skills/wixams-plan-alignment/scripts/inspect_frontage.py';
const box = ['barratt_r8_r9', '0', '0', '2048', '1433'];

test('frontage inspector reports selected withheld bays separately', () => {
  const out = execFileSync('python3', [script, ...box, '--plot', 'V2-BARRATT-R8-247', '--conflicts'], {encoding:'utf8'});
  assert.match(out, /Withheld bay V2-BARRATT-R8-247 bay 2 road Daffodil Drive/);
  const resolved = execFileSync('python3', [script, ...box, '--plot', 'V2-BARRATT-272', '--conflicts'], {encoding:'utf8'});
  assert.doesNotMatch(resolved, /Withheld bay V2-BARRATT-272/);
  assert.doesNotMatch(out, /Withheld bay V2-BARRATT-273/);
});

test('frontage inspector rejects reversed bounds', () => {
  const result = spawnSync('python3', [script, 'barratt_r8_r9', '10', '10', '0', '0'], {encoding:'utf8'});
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /Bounds must be ordered/);
});
