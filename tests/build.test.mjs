import test from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const dist = join(__dirname, '..', 'dist');

test('dist build contains all expected static assets and datasets', () => {
  const required = [
    'index.html',
    'main.js',
    'styles.css',
    'data/town-zones.geojson',
    'data/town-context.json',
    'data/willow-grove-plots.json',
    'data/developer-plans.json',
    'data/site-plan-inventory.json',
    'data/sources-summary.json',
  ];
  for (const rel of required) {
    assert.ok(existsSync(join(dist, rel)), `missing dist/${rel}`);
  }
});

test('dist/index.html uses only relative asset paths compatible with /wixams-3d/', () => {
  const html = readFileSync(join(dist, 'index.html'), 'utf8');
  assert.ok(html.includes('href="./styles.css"'));
  assert.ok(html.includes('src="./main.js"'));
  assert.ok(!/(?:href|src)="\/(?!\/)/.test(html), 'found root-relative asset path in index.html');
});
