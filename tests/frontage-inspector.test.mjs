import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';

const script = '.agents/skills/wixams-plan-alignment/scripts/inspect_frontage.py';
const box = ['barratt_r8_r9', '0', '0', '2048', '1433'];

test('frontage inspector labels withheld bays independently of box filtering', () => {
  const code = [
    'import runpy, sys',
    'labels = runpy.run_path(sys.argv[1])["withheld_bay_labels"]',
    'rows = [{"plotId":"A","bay":2,"roadId":"Road A"},{"plotId":"B","bay":1,"roadId":"Road B"}]',
    'print(list(labels(rows, {"A"})))'
  ].join('\n');
  const out = execFileSync('python3', ['-c', code, script], {encoding:'utf8'});
  assert.match(out, /Withheld bay A bay 2 road Road A/);
  assert.doesNotMatch(out, /Road B/);
});

test('resolved Daffodil bays appear as published', () => {
  const out = execFileSync('python3', [script, ...box, '--plot', 'V2-BARRATT-R8-247', '--conflicts'], {encoding:'utf8'});
  assert.match(out, /V2-BARRATT-R8-247 bay 2/);
  assert.doesNotMatch(out, /Withheld bay V2-BARRATT-R8-247/);
});

test('frontage inspector rejects reversed bounds', () => {
  const result = spawnSync('python3', [script, 'barratt_r8_r9', '10', '10', '0', '0'], {encoding:'utf8'});
  assert.notEqual(result.status, 0);
  assert.match(result.stderr, /Bounds must be ordered/);
});
