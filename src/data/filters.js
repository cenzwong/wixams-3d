/**
 * Status metadata, color dictionaries, independent filtering, and unified search.
 * Planning, construction, sales, and geometry accuracy are strictly independent axes.
 */

export const PLANNING_STYLES = {
  reserved_matters_approved: { label: 'RM Approved', color: '#2e6f56', hex: 0x2e6f56 },
  outline_approved: { label: 'Outline Approved', color: '#4c8fb0', hex: 0x4c8fb0 },
  proposed: { label: 'Proposed / Pending', color: '#c4832b', hex: 0xc4832b },
  superseded: { label: 'Superseded', color: '#8a7a9c', hex: 0x8a7a9c },
  unknown_revision: { label: 'Revision Unknown', color: '#7d868c', hex: 0x7d868c },
};

export const CONSTRUCTION_STYLES = {
  completed: { label: 'Completed (OSM)', color: '#2d6a4f', hex: 0x2d6a4f },
  under_construction: { label: 'Under Construction', color: '#d97724', hex: 0xd97724 },
  planned: { label: 'Planned / Not Built', color: '#7892a8', hex: 0x7892a8 },
  site_preparation: { label: 'Site Prep', color: '#e0b03b', hex: 0xe0b03b },
  not_started: { label: 'Not Started', color: '#8fa3ad', hex: 0x8fa3ad },
  unknown: { label: 'Unknown / Unverified', color: '#8d9196', hex: 0x8d9196 },
};

export const DEVELOPER_STYLES = {
  'Barratt Homes': { label: 'Barratt Homes', color: '#b96048', hex: 0xb96048 },
  'David Wilson Homes': { label: 'David Wilson Homes', color: '#8d5284', hex: 0x8d5284 },
  'Tilia Homes': { label: 'Tilia Homes', color: '#2e867a', hex: 0x2e867a },
  'Hopkins Homes': { label: 'Hopkins Homes', color: '#3a6cac', hex: 0x3a6cac },
  'Tilia & Hopkins (Affordable)': { label: 'Tilia & Hopkins (Affordable)', color: '#6b9ebb', hex: 0x6b9ebb },
  'Abbey New Homes': { label: 'Abbey New Homes', color: '#c4842a', hex: 0xc4842a },
  'Taylor Wimpey': { label: 'Taylor Wimpey', color: '#ac4462', hex: 0xac4462 },
  'Vistry / Amplius': { label: 'Vistry / Amplius', color: '#6a8a3e', hex: 0x6a8a3e },
  'Bellway Homes': { label: 'Bellway Homes', color: '#487ea4', hex: 0x487ea4 },
  'Urban&Civic (Proposed)': { label: 'Town Centre (Proposed)', color: '#d48224', hex: 0xd48224 },
};

export const SALES_STYLES = {
  available: { label: 'For Sale', color: '#2c8a56', hex: 0x2c8a56 },
  reserved: { label: 'Reserved', color: '#d6901f', hex: 0xd6901f },
  sold: { label: 'Sold / Completed', color: '#3b6594', hex: 0x3b6594 },
  not_released: { label: 'Coming Soon', color: '#8374a8', hex: 0x8374a8 },
  not_applicable: { label: 'Not For Sale', color: '#6e7b7e', hex: 0x6e7b7e },
  withdrawn: { label: 'Withdrawn', color: '#b04e4e', hex: 0xb04e4e },
  unknown: { label: 'Unknown', color: '#9ca3a8', hex: 0x9ca3a8 },
};

export const CONFIDENCE_STYLES = {
  verified_approved: { label: 'Verified / Approved', color: '#236b54', hex: 0x236b54 },
  developer_illustrative: { label: 'Developer Illustrative', color: '#c4832b', hex: 0xc4832b },
  masterplan_conceptual: { label: 'Masterplan Conceptual', color: '#5c7f99', hex: 0x5c7f99 },
  inferred_schematic: { label: 'Inferred / Schematic', color: '#8a9196', hex: 0x8a9196 },
  missing: { label: 'Missing Data', color: '#b55b5b', hex: 0xb55b5b },
};

export const ACCURACY_STYLES = {
  osm_footprint_matched: { label: 'OSM Footprint Matched', color: '#236b54', hex: 0x236b54 },
  site_plan_gcp_aligned: { label: 'Site-Plan GCP Aligned', color: '#c4832b', hex: 0xc4832b },
  masterplan_conceptual: { label: 'Masterplan Conceptual', color: '#5c7f99', hex: 0x5c7f99 },
  official_residents_map_polygon: { label: 'Community Map Zone', color: '#4c7e91', hex: 0x4c7e91 },
};

export const VISUAL_MODES = [
  { id: 'natural', label: 'Natural' },
  { id: 'confidence', label: 'Confidence' },
  { id: 'developer', label: 'Developer' },
  { id: 'planning', label: 'Planning' },
  { id: 'construction', label: 'Build' },
  { id: 'sales', label: 'Sales' },
];

export function getPlotStyleForMode(plot, mode) {
  if (mode === 'confidence') return CONFIDENCE_STYLES[plot.geometryConfidence] || CONFIDENCE_STYLES.developer_illustrative;
  if (mode === 'developer') return DEVELOPER_STYLES[plot.developer] || { label: plot.developer || 'Developer', color: '#6e7b7e', hex: 0x6e7b7e };
  if (mode === 'planning') return PLANNING_STYLES[plot.planningStatus] || PLANNING_STYLES.unknown_revision;
  if (mode === 'construction') return CONSTRUCTION_STYLES[plot.constructionStatus] || CONSTRUCTION_STYLES.unknown;
  if (mode === 'sales') return SALES_STYLES[plot.salesStatus] || SALES_STYLES.unknown;
  if (mode === 'accuracy') return ACCURACY_STYLES[plot.geometryAccuracy] || ACCURACY_STYLES.site_plan_gcp_aligned;
  return null;
}

export function getLegendForMode(mode) {
  if (mode === 'natural') {
    return [
      { label: 'Verified Built Homes (OSM)', color: '#dfd6c5' },
      { label: 'Developer Illustrative (Barratt 3.1)', color: '#e3d6c1' },
      { label: 'Plot 476 · Norbury', color: '#23493f' },
      { label: 'Proposed Town Centre (26/00991/REM)', color: '#d48224', dashed: true },
      { label: 'Developer / Masterplan Roads', color: '#646c74' },
      { label: 'Proposed Zone Outline', color: '#c4832b', dashed: true },
    ];
  }
  const map = {
    confidence: CONFIDENCE_STYLES,
    developer: DEVELOPER_STYLES,
    planning: PLANNING_STYLES,
    construction: CONSTRUCTION_STYLES,
    sales: SALES_STYLES,
    accuracy: ACCURACY_STYLES,
  }[mode];
  if (!map) return [];
  return Object.entries(map).map(([key, v]) => ({
    key,
    label: v.label,
    color: v.color,
  }));
}

export function filterPlots(plots, criteria = {}) {
  const {
    confidence = 'all',
    planning = 'all',
    construction = 'all',
    sales = 'all',
    houseType = 'all',
    developer = 'all',
    parcel = 'all',
  } = criteria;

  return plots.filter((p) => {
    if (confidence !== 'all' && p.geometryConfidence !== confidence) return false;
    if (planning !== 'all' && p.planningStatus !== planning) return false;
    if (construction !== 'all' && p.constructionStatus !== construction) return false;
    if (sales !== 'all' && p.salesStatus !== sales) return false;
    if (houseType !== 'all' && p.houseType !== houseType) return false;
    if (developer !== 'all' && p.developer !== developer) return false;
    if (parcel !== 'all' && p.parcel !== parcel) return false;
    return true;
  });
}

export function getDevelopers(plots) {
  const set = new Set();
  for (const p of plots) {
    if (p.developer) set.add(p.developer);
  }
  return Array.from(set).sort();
}

export function getHouseTypes(plots) {
  const set = new Set();
  for (const p of plots) {
    if (p.houseType && p.houseType !== 'Unknown') set.add(p.houseType);
  }
  return Array.from(set).sort();
}

export function searchAll(query, plots, zones, streets = []) {
  const q = String(query || '').trim().toLowerCase();
  if (!q) return [];

  const results = [];
  const qClean = q.replace(/^plot\s+/i, '');

  // 1. Exact or prefix plot number matches first
  for (const p of plots) {
    const pn = String(p.plotNumber).toLowerCase();
    const ht = String(p.houseType || '').toLowerCase();
    const id = String(p.id || '').toLowerCase();
    const dev = String(p.developer || '').toLowerCase();
    const devName = String(p.developmentName || '').toLowerCase();
    if (pn === qClean) {
      results.push({ type: 'plot', score: 100, item: p, label: `Plot ${p.plotNumber} · ${p.houseType}`, sub: `${p.parcelName} · ${p.developer}` });
    } else if (pn.startsWith(qClean) && /^\d+$/.test(qClean)) {
      results.push({ type: 'plot', score: 75, item: p, label: `Plot ${p.plotNumber} · ${p.houseType}`, sub: `${p.parcelName} · ${p.developer}` });
    } else if (ht.includes(q) || id.includes(q) || dev.includes(q) || devName.includes(q)) {
      results.push({ type: 'plot', score: p.isHero ? 90 : 55, item: p, label: `Plot ${p.plotNumber} · ${p.houseType}`, sub: `${p.parcelName} · ${p.developer}` });
    }
  }

  // 2. Zones / Villages
  for (const f of zones?.features || []) {
    const pr = f.properties;
    if (pr.category === 'local_authority') continue;
    const name = String(pr.name || '').toLowerCase();
    if (name.includes(q)) {
      results.push({
        type: 'zone',
        score: name.startsWith(q) ? 80 : 60,
        item: f,
        label: pr.name,
        sub: pr.isProposed ? 'Proposed / unbuilt zone' : pr.folder,
      });
    }
  }

  // 3. Street names
  for (const st of streets) {
    const name = String(st.name || '').toLowerCase();
    if (name.includes(q)) {
      results.push({
        type: 'street',
        score: name.startsWith(q) ? 68 : 48,
        item: st,
        label: st.name,
        sub: 'Street',
      });
    }
  }

  results.sort((a, b) => b.score - a.score || a.label.localeCompare(b.label));
  return results.slice(0, 12);
}
