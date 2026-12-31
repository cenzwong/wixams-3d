import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { execFileSync } from 'node:child_process';

test('source pixel conversion round-trips rotated and translated coordinates', () => {
  const result = execFileSync('python3', ['-c', [
    'import sys',
    'sys.path.insert(0, "scripts")',
    'from build_alignment_overlays import to_pixel',
    't = dict(a=0.2, b=-0.03, tx=-400, ty=190)',
    'u, v = 1234, 567',
    'p = (t["a"]*u-t["b"]*v+t["tx"], t["b"]*u+t["a"]*v+t["ty"])',
    'x, y = to_pixel(p, t)',
    'assert abs(x-u) < 1e-8 and abs(y-v) < 1e-8',
  ].join('\n')], { encoding: 'utf8' });
  assert.equal(result, '');
});

test('local review includes paired views and existing source assets', () => {
  const path = resolve('docs/qa/alignment-overlays.html');
  const html = readFileSync(path, 'utf8');
  assert.equal((html.match(/<section id=/g) || []).length, 12);
  assert.equal((html.match(/<h3>Context<\/h3>/g) || []).length, 12);
  assert.equal((html.match(/<h3>Detail<\/h3>/g) || []).length, 12);
  const assets = [...html.matchAll(/<image href="([^"]+)"/g)];
  assert.equal(assets.length, 48);
  for (const [, asset] of assets) assert.ok(existsSync(resolve(dirname(path), asset)), asset);
  const views = [...html.matchAll(/viewBox="([^"]+)"/g)].map(m => m[1]);
  for (let i = 0; i < views.length; i += 2) assert.equal(views[i], views[i + 1]);
  assert.match(html, /id="r8-courts-185-186-and-188-193"/);
  for (const n of [185,186,188,189,190,191,192,193]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  assert.match(html, /id="r8-courts-148-153"/);
  for (const n of [148,149,150,151,152,153]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  assert.match(html, /id="r8-courts-154-and-156-162"/);
  for (const n of [154,156,157,158,159,160,161,162]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  assert.match(html, /id="r8-courts-163-170"/);
  for (const n of [163,164,165,166,167,168,169,170]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  assert.match(html, /id="r8-courts-195-202-and-204"/);
  for (const n of [195,196,197,198,199,200,201,202,204]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  assert.match(html, /id="r8-courts-132-147"/);
  for (const n of [132,133,134,135,136,137,138,139,140,141,142,143,144,145,146,147]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  assert.match(html, /id="r8-courts-123-131"/);
  for (const id of ["V2-BARRATT-123", "V2-BARRATT-124", "V2-BARRATT-R8-125", "V2-BARRATT-R8-126", "V2-BARRATT-R8-127", "V2-BARRATT-R8-128", "V2-BARRATT-R8-129", "V2-BARRATT-R8-130", "V2-BARRATT-R8-131"]) assert.ok(html.includes(id));
  assert.match(html, /id="r8-courts-214-219-and-222-224"/);
  for (const n of [214,215,216,217,218,219,222,223,224]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  assert.match(html, /id="r8-courts-234-244"/);
  for (const n of [234,235,236,237,238,239,240,241]) assert.ok(html.includes(`V2-BARRATT-${n}`));
  for (const n of [242,243,244]) assert.ok(html.includes(`V2-BARRATT-R8-${n}`));
});
