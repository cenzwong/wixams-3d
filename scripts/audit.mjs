import { readFileSync } from 'node:fs';

const read = (p) => JSON.parse(readFileSync(p, 'utf8'));
const b = read('public/data/willow-grove-plots.json').plots;
const d = read('public/data/developer-plans.json').plots;
const roads = read('public/data/town-context.json').roads;
const raw = read('data-src/digitised/dwh_digitised.json').buildings;

function audit(plots, roadsList) {
  const widths = {
    trunk: 11.5,
    primary: 9.2,
    secondary: 8,
    tertiary: 6.8,
    residential: 5.5,
    service: 3.5,
    planned_primary: 7.4,
    planned_residential: 5.2,
  };
  const segs = roadsList.flatMap((r, i) => {
    const w = r.cls === 'service' && ['driveway', 'parking_aisle', 'drive-through'].includes(r.svc)
      ? 2.6
      : widths[r.cls];
    return w
      ? r.pts.slice(1).map(([x, y], j) => {
          const [a, bPt] = r.pts[j];
          const u = x - a;
          const v = y - bPt;
          return { i, j, a, b: bPt, u, v, w, source: r.source, cls: r.cls, id: r.id || null, name: r.name || null };
        })
      : [];
  });
  const hits = [];
  for (const p of plots) {
    let worst;
    for (const [x, y] of p.footprint || []) {
      for (const s of segs) {
        const { a, b: bPt, u, v, w } = s;
        if (Math.abs(x - a) > Math.abs(u) + 6 || Math.abs(y - bPt) > Math.abs(v) + 6) continue;
        const denom = u * u + v * v;
        if (!denom) continue;
        const t = ((x - a) * u + (y - bPt) * v) / denom;
        if (!(t > 0 && t < 1)) continue;
        const depth = w / 2 - Math.hypot(x - a - t * u, y - bPt - t * v);
        if (depth > 0.1 && (!worst || depth > worst.depth)) {
          worst = { id: p.id, depth: Number(depth.toFixed(4)), ...s };
        }
      }
    }
    if (worst) hits.push(worst);
  }
  return hits;
}

const hits = audit([...b, ...d], roads);
const shifts = raw.map((p) => {
  const q = d.find((x) => x.id === p.id);
  return { id: p.id, deltaM: q ? Number(Math.hypot(p.x - q.x, p.z - q.z).toFixed(4)) : null };
});
console.log(JSON.stringify({ hits, shifts }, null, 2));
