import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, readdirSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
const readJson = (rel) => JSON.parse(readFileSync(join(root, rel), 'utf8'));

function collectCanonicalIds() {
  const roadIds = new Set();
  const plotIds = new Set();

  const mp = readJson('scripts/masterplan_roads.json');
  for (const r of mp.roads || []) {
    if (r.id) roadIds.add(r.id);
  }
  const dp = readJson('scripts/developer_plans.json');
  for (const r of dp.roads || []) {
    if (r.id) roadIds.add(r.id);
  }

  const digDir = join(root, 'data-src', 'digitised');
  for (const fn of readdirSync(digDir)) {
    if (!fn.endsWith('.json')) continue;
    const obj = JSON.parse(readFileSync(join(digDir, fn), 'utf8'));
    if (!obj || typeof obj !== 'object') continue;
    for (const r of obj.roads || []) {
      if (r.id) roadIds.add(r.id);
    }
    for (const b of obj.buildings || []) {
      if (b.id) plotIds.add(b.id);
    }
  }
  return { roadIds, plotIds };
}

test('every non-OSM road in town-context.json traces to a canonical source with provenance', () => {
  const ctx = readJson('public/data/town-context.json');
  const { roadIds } = collectCanonicalIds();
  const devRoads = ctx.roads.filter((r) => r.source && r.source !== 'osm');
  assert.ok(devRoads.length > 0, 'expected non-OSM roads in town-context.json');

  for (const r of devRoads) {
    assert.ok(r.id, `non-OSM road missing id: ${JSON.stringify(r)}`);
    assert.ok(
      roadIds.has(r.id),
      `non-OSM road id "${r.id}" not found in scripts/masterplan_roads.json, scripts/developer_plans.json, or data-src/digitised/*.json`
    );
    assert.ok(
      Boolean(r.sitePlanId || r.sourceLabel),
      `non-OSM road "${r.id}" missing sitePlanId and sourceLabel`
    );
  }
});

test('every non-town-centre plot in developer-plans.json traces to data-src/digitised', () => {
  const dp = readJson('public/data/developer-plans.json');
  const { plotIds } = collectCanonicalIds();
  const residentialPlots = dp.plots.filter((p) => p.village !== 'town-centre');
  assert.ok(residentialPlots.length > 0, 'expected non-town-centre developer plots');

  for (const p of residentialPlots) {
    assert.ok(
      plotIds.has(p.id) ||
        (p.id === 'V3-TW2-BLDG-36-part2' && plotIds.has('V3-TW2-BLDG-36') &&
         p.geometryNote?.includes('Second separate roof')),
      `developer plot id "${p.id}" not found in data-src/digitised/*.json`
    );
  }
});

test('every file in data-src/MANIFEST.json matches its recorded sha256 and byte length', () => {
  const manifest = readJson('data-src/MANIFEST.json');
  assert.ok(Array.isArray(manifest.files) && manifest.files.length >= 10);
  for (const entry of manifest.files) {
    const abs = join(root, entry.path);
    const buf = readFileSync(abs);
    const digest = createHash('sha256').update(buf).digest('hex');
    assert.equal(buf.length, entry.bytes, `byte length mismatch for ${entry.path}`);
    assert.equal(digest, entry.sha256, `sha256 mismatch for ${entry.path}`);
  }
});
