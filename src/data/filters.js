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
  site_preparation: { label: 'Site Prep', color: '#e0b03b', hex: 0xe0b03b },
  not_started: { label: 'Not Started', color: '#8fa3ad', hex: 0x8fa3ad },
  unknown: { label: 'Unknown / Unverified', color: '#8d9196', hex: 0x8d9196 },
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

export const ACCURACY_STYLES = {
  osm_footprint_matched: { label: 'OSM Footprint Matched', color: '#236b54', hex: 0x236b54 },
  site_plan_gcp_aligned: { label: 'Site-Plan GCP Aligned', color: '#c4832b', hex: 0xc4832b },
  official_residents_map_polygon: { label: 'Community Map Zone', color: '#4c7e91', hex: 0x4c7e91 },
};

export const VISUAL_MODES = [
  { id: 'natural', label: 'Natural' },
  { id: 'planning', label: 'Planning' },
  { id: 'construction', label: 'Construction' },
  { id: 'sales', label: 'Sales' },
  { id: 'accuracy', label: 'Accuracy' },
];

export function getPlotStyleForMode(plot, mode) {
  if (mode === 'planning') return PLANNING_STYLES[plot.planningStatus] || PLANNING_STYLES.unknown_revision;
  if (mode === 'construction') return CONSTRUCTION_STYLES[plot.constructionStatus] || CONSTRUCTION_STYLES.unknown;
  if (mode === 'sales') return SALES_STYLES[plot.salesStatus] || SALES_STYLES.unknown;
  if (mode === 'accuracy') return ACCURACY_STYLES[plot.geometryAccuracy] || ACCURACY_STYLES.site_plan_gcp_aligned;
  return null;
}

export function getLegendForMode(mode) {
  if (mode === 'natural') {
    return [
      { label: 'Existing / Built Massing', color: '#d7cdb8' },
      { label: 'Willow Grove Interactive Plots', color: '#b97b5f' },
      { label: 'Plot 476 · Norbury', color: '#23493f' },
      { label: 'OSM Construction Footprint', color: '#d89b49' },
      { label: 'Built & Estate Roads (OSM / Developer Plan)', color: '#646c74' },
      { label: 'Proposed Masterplan Roads (2025)', color: '#9c8c74', dashed: true },
      { label: 'Proposed / Unbuilt Zone', color: '#c4832b', dashed: true },
    ];
  }
  const map = {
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
    planning = 'all',
    construction = 'all',
    sales = 'all',
    houseType = 'all',
    parcel = 'all',
  } = criteria;

  return plots.filter((p) => {
    if (planning !== 'all' && p.planningStatus !== planning) return false;
    if (construction !== 'all' && p.constructionStatus !== construction) return false;
    if (sales !== 'all' && p.salesStatus !== sales) return false;
    if (houseType !== 'all' && p.houseType !== houseType) return false;
    if (parcel !== 'all' && p.parcel !== parcel) return false;
    return true;
  });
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
    if (pn === qClean) {
      results.push({ type: 'plot', score: 100, item: p, label: `Plot ${p.plotNumber} · ${p.houseType}`, sub: `${p.parcelName} · ${p.developer}` });
    } else if (pn.startsWith(qClean) && /^\d+$/.test(qClean)) {
      results.push({ type: 'plot', score: 75, item: p, label: `Plot ${p.plotNumber} · ${p.houseType}`, sub: `${p.parcelName} · ${p.developer}` });
    } else if (ht.includes(q) || id.includes(q)) {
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
