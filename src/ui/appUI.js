import geometryAudit from '../../docs/qa/geometry-audit-report.json';
import { planReviewCounts } from '../data/planReviewCounts.js';
import {hasRasterUnitEstimates} from '../data/unitEvidence.js';
import {locationGroups, locationOptions, trailMarkup, plotsAtLocation, locationForPlot, plotOptions} from '../data/locationNavigation.js';
import {budgetPanel} from './budget.js';
import { detailedAlignment } from '../scene/sitePlanLayer.js';
import * as THREE from 'three';
import {
  VISUAL_MODES,
  CONFIDENCE_STYLES,
  PLANNING_STYLES,
  CONSTRUCTION_STYLES,
  SALES_STYLES,
  PRICE_STYLES,
  formatPlotPrice,
  getLegendForMode,
  getPlotStyleForMode,
  filterPlots,
  getHouseTypes,
  getDevelopers,
  searchAll,
} from '../data/filters.js';
import { latLonToScene, sceneToLatLon, formatCoords } from '../data/projection.js';
import { getPlanVersionMeta } from '../data/sitePlanPreference.js';
import { createDetailPanel } from './detailPanel.js';
import { createSourcesModal } from './sourcesModal.js';
import { resolveWalkTarget } from '../scene/walk.js';
import {houseTypeDisplayLabel,plotDisplayLabel} from '../data/plotLabels.js';

function esc(s) {
  return String(s ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function formatHour(h) {
  const hrs = Math.floor(h);
  const mins = Math.round((h - hrs) * 60);
  return `${String(hrs).padStart(2, '0')}:${String(mins).padStart(2, '0')} BST`;
}

/**
 * Wires buyer-centred conceptual views (Future Build-out default, Present Day,
 * Source Site Plans), 2D/3D camera switching, source-plan overlay controls,
 * unified search, progressive-disclosure filters, picking, tooltip, compass,
 * URL hash state, and in-app Norbury 3D House Viewer overlay.
 */
export function mountAppUI({
  walk,
  engine,
  cameraRig,
  townLayer,
  gardenLayer,
  zoneLayer,
  sitePlanLayer,
  plotLayer,
  buildingDetailsLayer,
  labels,
  data,
}) {
  const plots = data.allPlots || data.plots?.plots || [];
  const reviewCounts = planReviewCounts(geometryAudit, plots);
  const zones = data.zones;
  const inventory = data.sitePlanInventory || { plans: [], conflicts: [], metadata: { summary: {} } };
  const sourcesIndex = new Map((data.sources?.sources || []).map((s) => [s.id, s]));
  const inventoryIndex = new Map((inventory.plans || []).map((p) => [p.id, p]));

  // Unique street anchors for search
  const streetMap = new Map();
  for (const rd of data.context?.roads || []) {
    if (!rd.name || !rd.pts?.length) continue;
    const mid = rd.pts[Math.floor(rd.pts.length / 2)];
    if (!streetMap.has(rd.name)) streetMap.set(rd.name, []);
    streetMap.get(rd.name).push(mid);
  }
  const streets = Array.from(streetMap.entries()).map(([name, pts]) => ({
    name,
    x: pts.reduce((s, p) => s + p[0], 0) / pts.length,
    z: pts.reduce((s, p) => s + p[1], 0) / pts.length,
  }));

  const locations = locationGroups((zones?.features || []).map(f => f.properties), data.developerParcels || []);
  const state = {
    conceptualView: 'future', // 'future' (default) | 'source-plans'
    cameraDim: '3d', // '3d' | '2d'
    dimBeforeSource: '3d',
    compareFade: false,
    multiPlans: false,
    roadsOnTop: false,
    planVillageFilter: 'all',
    planDeveloperFilter: 'all',
    planVersionFilter: 'sales_preferred',
    view: 'town',
    mode: 'developer',
    cleanView: false,
    selectedPlotId: null,
    selectedZoneId: null,
    selectedParcelId: null,
    filters: { confidence: 'all', planning: 'all', construction: 'all', sales: 'all', developer: 'all', houseType: 'all', priceTier: 'all', parcel: 'all' },
    layers: { boundaries: true, proposed: true, parcels: true, conceptualMassing: true, gardens: true, fences: false, archDetails: true, authority: false, labels: true, masterplanRoads: true },
    sunHour: engine.getSunHour(),
  };

  const uiRoot = document.getElementById('ui-root');
  const canvas = engine.renderer.domElement;

  const sourcesModal = createSourcesModal(data.sources, inventory);

  // --- Top Bar ---
  const header = document.createElement('header');
  header.className = 'topbar';
  header.innerHTML = `
    <div class="topbar__brand">
      <button type="button" class="icon-btn mobile-menu-btn" id="btn-toggle-sidebar" aria-label="Toggle explorer panel">☰</button>
      <div>
        <div class="topbar__eyebrow">BEDFORDSHIRE · FUTURE TOWN MODEL</div>
        <h1 class="topbar__title">Wixams <span>3D</span></h1>
      </div>
    </div>
    <nav class="topbar__views" id="conceptual-views" aria-label="Conceptual views">
      <button type="button" class="view-pill is-active" data-cv="future">Future Build-out</button>
      <button type="button" class="view-pill" data-cv="source-plans">Source Site Plans</button>
      <button type="button" class="view-pill" id="walk-start">Walk</button>
    </nav>
    <div class="topbar__meta">
      <div class="dim-toggle" id="dim-toggle" role="group" aria-label="2D or 3D camera">
        <button type="button" data-dim="3d" class="is-active">3D</button>
        <button type="button" data-dim="2d">2D</button>
      </div>
      <button type="button" class="btn-ghost btn-hero-shortcut" id="btn-plot-476" title="Jump to Plot 476 · Norbury">Plot 476 ★</button>
      <button type="button" class="btn-ghost" id="btn-clean-view" title="Toggle unobstructed 3D view (H)">Clean</button>
      <button type="button" class="btn-ghost" id="btn-open-sources">Sources &amp; Inventory</button>
    </div>
  `;
  uiRoot.appendChild(header);

  // Contextual banner under topbar (shown for Present Day / Source Site Plans)
  const viewBanner = document.createElement('div');
  viewBanner.className = 'view-banner';
  viewBanner.hidden = true;
  uiRoot.appendChild(viewBanner);

  // --- Left Explorer Sidebar ---
  const houseTypes = getHouseTypes(plots);
  const developers = getDevelopers(plots);
  const planVillageLabels = new Map();
  for (const p of inventory.plans || []) {
    if (!planVillageLabels.has(p.village)) {
      planVillageLabels.set(p.village, p.villageName || p.village.replaceAll('-', ' '));
    }
  }
  const planVillages = ['all', ...planVillageLabels.keys()];
  const planDevOptions = [
    'all',
    'David Wilson Homes',
    'Barratt Homes',
    'Tilia Homes',
    'Hopkins Homes',
    'Abbey New Homes',
    'Taylor Wimpey',
    'Vistry / Amplius',
    'Bellway Homes',
    'Urban&Civic',
    'Network Rail',
  ];

  const sidebar = document.createElement('aside');
  sidebar.className = 'sidebar';
  sidebar.id = 'sidebar';
  sidebar.setAttribute('aria-label', 'Explorer controls');
  sidebar.innerHTML = `
    <div class="search-wrap">
      <input type="search" id="search-input" placeholder="Search plot #, house type, street, village…" autocomplete="off" />
      <div class="search-results" id="search-results" hidden></div>
    </div>

    <div class="panel-section" id="source-plans-panel" hidden>
      <div class="panel-label-row">
        <span class="panel-label">Source Site Plans Inspector</span>
        <button type="button" class="link-btn" id="btn-sp-quick-2d">2D Top-Down</button>
      </div>
      <div class="sp-toolbar">
        <div class="sp-jumps" aria-label="Focus on a site plan">
          <button data-sheet="v3-taylor-wimpey-ph2">Cromwell II</button>
          <button data-sheet="v3-tilia-hopkins-greenway-view-2025">Greenway</button>
          <button data-sheet="v2-barratt-31-1b-sales">Willow 1B</button>
        </div>
        <select id="sp-version-filter" aria-label="Filter plans by version">
          <option value="sales_preferred" selected>Sales plans (planning fallback)</option>
          <option value="all">All versions (Sales + Planning CAD)</option>
          <option value="planning">Approved Planning / CAD only</option>
        </select>
        <select id="sp-village-filter" aria-label="Filter plans by area">
          ${planVillages.map((v) => `<option value="${esc(v)}">${v === 'all' ? 'All Wixams areas' : esc(planVillageLabels.get(v) || v)}</option>`).join('')}
        </select>
        <select id="sp-developer-filter" aria-label="Filter plans by developer">
          ${planDevOptions.map((d) => `<option value="${esc(d)}">${d === 'all' ? 'All developers' : esc(d)}</option>`).join('')}
        </select>
        <label class="sp-compare-toggle">
          <input type="checkbox" id="sp-compare-fade" />
          Compare against 3D geometry (fade buildings)
        </label>
        <label class="sp-compare-toggle">
          <input type="checkbox" id="sp-show-frames" checked />
          Show alignment extent frames
        </label>
        <label class="sp-compare-toggle">
          <input type="checkbox" id="sp-multi" />
          Allow multiple overlapping plans
        </label>
        <label class="sp-compare-toggle">
          <input type="checkbox" id="sp-roads-on-top" />
          Draw 3D model roads over the plan (alignment check)
        </label>
        <label class="sp-swipe-row">
          <span>Swipe compare <code id="sp-swipe-val">100%</code></span>
          <input type="range" id="sp-swipe" min="0.05" max="1" step="0.01" value="1" />
        </label>
      </div>
      <div class="sp-list" id="sp-list"></div>
    </div>

    <div id="filter-conflict-banner" class="filter-conflict-banner" hidden></div>

    <div id="explore-sections">
      <div class="panel-section">
        <div class="panel-label">Color By</div>
        <div class="segmented" id="mode-selector" role="group" aria-label="Visual overlay mode">
          ${VISUAL_MODES.map((m) => `<button type="button" data-mode="${m.id}" class="${m.id === state.mode ? 'is-active' : ''}">${m.label}</button>`).join('')}
        </div>
        <div class="legend" id="legend"></div>
      </div>

      <div class="panel-section">
        <div class="panel-label">Explore Town</div>
        <label class="location-picker">Go to location
          <select id="location-picker" aria-label="Go to village or development">${locationOptions(locations)}</select>
        </label>
        <nav id="location-trail" class="location-trail" aria-label="Location breadcrumb"></nav>
        <label class="location-picker" id="location-plot-label" hidden>Go to plot
          <select id="location-plot-picker" aria-label="Go to plot"></select>
        </label>
        <div class="zone-group-label">Villages</div>
        <div class="nav-list">
          <button type="button" class="nav-item" data-view="v1-lakeview"><span>Lakeview</span><small>V1 · Built</small></button>
          <button type="button" class="nav-item" data-view="v2-willow-grove"><span>Willow Grove</span><small>V2 · Active</small></button>
          <button type="button" class="nav-item" data-view="v3-cromwell-place"><span>Cromwell Place</span><small>V3</small></button>
          <button type="button" class="nav-item" data-view="v4-harrowden-green"><span>Harrowden Green</span><small>V4</small></button>
        </div>
        <div class="zone-group-label">Key Developments</div>
        <div class="nav-list">
          <button type="button" class="nav-item" data-view="parcel-barratt-31"><span>Barratt · Parcel 3.1</span><small>£257k – £539k</small></button>
          <button type="button" class="nav-item" data-view="parcel-barratt-r8r9"><span>Barratt · Parcels R8–R9</span><small>142 plots</small></button>
          <button type="button" class="nav-item" data-view="parcel-dwh-31"><span>David Wilson · Parcel 3.1</span><small>Ph 1 &amp; 2 · 254 homes</small></button>
          <button type="button" class="nav-item" data-view="parcel-dwh-willow-grove"><span>David Wilson · R6–R7</span><small>Approved · Built &amp; Planned</small></button>
          <button type="button" class="nav-item" data-view="parcel-dwh-r1a"><span>David Wilson · R1a</span><small>Approved · Built &amp; Planned</small></button>
          <button type="button" class="nav-item" data-view="parcel-tilia-greenway-view"><span>Tilia · Greenway View</span><small>Tilia Homes · 63 homes</small></button>
          <button type="button" class="nav-item" data-view="parcel-hopkins-greenway-view"><span>Hopkins · Greenway View</span><small>Hopkins Homes · 63 homes</small></button>
          <button type="button" class="nav-item" data-view="parcel-royal-gardens"><span>Royal Gardens</span><small>Abbey Homes</small></button>
          <button type="button" class="nav-item" data-view="parcel-vistry-32"><span>Parcel 3.2 North</span><small>Vistry / Amplius</small></button>
          <button type="button" class="nav-item" data-view="parcel-cromwell-place-tw"><span>Cromwell Place</span><small>Taylor Wimpey</small></button>
          <button type="button" class="nav-item" data-view="parcel-brook-meadows"><span>Brook Meadows</span><small>Bellway Homes</small></button>
        </div>
        <div class="zone-group-label">Infrastructure &amp; Proposed</div>
        <div class="nav-list">
          <button type="button" class="nav-item" data-view="town-centre"><span>Town Centre</span><em class="tag-proposed">Proposed</em></button>
          <button type="button" class="nav-item" data-view="station-quarter"><span>Station Quarter</span><em class="tag-proposed">2030</em></button>
          <button type="button" class="nav-item" data-view="wider-proposals"><span>Wider Proposals</span><em class="tag-proposed">Unbuilt</em></button>
        </div>
      </div>

      <details class="panel-section sidebar-disclosure">
        <summary class="panel-label">Layers &amp; Sunlight</summary>
        <div class="toggle-list">
          <label><input type="checkbox" id="lyr-gardens" checked /> Gardens &amp; landscaping</label>
          <label title="Approximate private garden shapes and edge lines from source plans; not legal boundaries."><input type="checkbox" id="lyr-fences" /> Indicative gardens &amp; edges</label>
          <small>Indicative sales-plan edges only. Legal boundaries may differ.</small>
          <label><input type="checkbox" id="lyr-arch-details" checked /> Architectural facade details</label>
          <label><input type="checkbox" id="lyr-planned" checked /> Proposed / conceptual massing</label>
          <label><input type="checkbox" id="lyr-parcels" checked /> Developer parcel zones</label>
          <label><input type="checkbox" id="lyr-boundaries" checked /> Village boundaries</label>
          <label><input type="checkbox" id="lyr-proposed" checked /> Proposed / unbuilt zones</label>
          <label><input type="checkbox" id="lyr-masterplan-roads" checked /> Developer &amp; masterplan roads</label>
          <label><input type="checkbox" id="lyr-authority" /> Council boundary (Bedford / CBC)</label>
          <label><input type="checkbox" id="lyr-labels" checked /> Map labels</label>
        </div>
        <div class="sun-slider">
          <div class="sun-slider__row">
            <span>June 21 Sunlight</span>
            <code id="sun-readout">${formatHour(state.sunHour)}</code>
          </div>
          <input type="range" id="sun-hour" min="6" max="20.5" step="0.25" value="${state.sunHour}" />
        </div>
      </details>

      <details class="panel-section sidebar-disclosure">
        <summary class="panel-label">Plot Filters</summary>
        <div class="panel-label-row" style="margin-top:4px;">
          <span class="panel-label">Filter by Developer, Type or Price</span>
          <button type="button" class="link-btn" id="btn-reset-filters">Reset</button>
        </div>
        <div class="filter-grid">
          <label class="span-2">
            <span>Developer</span>
            <select id="filter-developer">
              <option value="all">All developers</option>
              ${developers.map((d) => `<option value="${esc(d)}">${esc(d)}</option>`).join('')}
            </select>
          </label>
          <label class="span-2">
            <span>Price Tier</span>
            <select id="filter-price">
              <option value="all">All prices</option>
              ${Object.entries(PRICE_STYLES).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('')}
            </select>
          </label>
          <label class="span-2">
            <span>House Type</span>
            <select id="filter-house">
              <option value="all">All types</option>
              ${houseTypes.map((ht) => `<option value="${esc(ht)}">${esc(ht)}</option>`).join('')}
            </select>
          </label>
          <label class="span-2">
            <span>Confidence</span>
            <select id="filter-confidence">
              <option value="all">All tiers</option>
              ${Object.entries(CONFIDENCE_STYLES).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('')}
            </select>
          </label>
          <label>
            <span>Planning</span>
            <select id="filter-planning">
              <option value="all">All statuses</option>
              ${Object.entries(PLANNING_STYLES).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('')}
            </select>
          </label>
          <label>
            <span>Construction</span>
            <select id="filter-construction">
              <option value="all">All statuses</option>
              ${Object.entries(CONSTRUCTION_STYLES).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('')}
            </select>
          </label>
          <label class="span-2">
            <span>Sales</span>
            <select id="filter-sales">
              <option value="all">All statuses</option>
              ${Object.entries(SALES_STYLES).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('')}
            </select>
          </label>
        </div>
        <div class="filter-count" id="filter-count"></div>
      </details>
    </div>

    <div class="sidebar-footer">
      <button type="button" class="btn-secondary btn-block mobile-sources-btn" id="btn-open-sources-m">Sources &amp; Inventory</button>
      <div class="attribution">
        © <a href="https://www.openstreetmap.org/copyright/en" target="_blank" rel="noopener">OpenStreetMap</a> (ODbL) · Snapshot 2026-12-22
      </div>
    </div>
  `;
  uiRoot.appendChild(sidebar);
  const budget = budgetPanel(plots, () => {
    history.pushState(null, '', window.location.href);
    applyFilters();
    syncHash();
  }, plot => selectPlot(plot));
  sidebar.querySelector('#explore-sections').prepend(budget.panel);

  // Hidden file input for dropping/loading local official site-plan images
  const filePicker = document.createElement('input');
  filePicker.type = 'file';
  filePicker.accept = 'image/png,image/jpeg,image/webp,image/svg+xml';
  filePicker.hidden = true;
  document.body.appendChild(filePicker);
  let pendingFilePlanId = null;
  filePicker.addEventListener('change', async () => {
    const file = filePicker.files?.[0];
    const pid = pendingFilePlanId;
    filePicker.value = '';
    pendingFilePlanId = null;
    if (!file || !pid) return;
    try {
      await sitePlanLayer.loadLocalFileForPlan(pid, file);
    } catch (err) {
      console.error('Failed to load local site-plan image:', err);
    }
  });

  // --- Bottom-Right HUD ---
  const hud = document.createElement('div');
  hud.className = 'hud-br';
  hud.innerHTML = `
    <div class="hud-meta-row">
      <div class="scale-bar" id="scale-bar"><div class="scale-bar__line" id="scale-bar-line"></div><span id="scale-bar-label">100 m</span></div>
      <div class="hud-conf-pill" id="hud-conf-pill" title="Accuracy varies by drawing">Illustrative model</div>
    </div>
    <div class="hud-coords" id="hud-coords">52.08530°N, 0.47180°W</div>
    <div class="hud-buttons">
      <button type="button" class="hud-btn" id="btn-reset-view" title="Reset camera to Town View">↺ Reset</button>
      <button type="button" class="compass-btn" id="btn-compass" title="Align North up" aria-label="Compass — click to face North">
        <span class="compass-rose" id="compass-rose"><b>N</b><i></i></span>
      </button>
    </div>
  `;
  uiRoot.appendChild(hud);

  const tooltip = document.createElement('div');
  tooltip.className = 'hover-tooltip';
  tooltip.hidden = true;
  uiRoot.appendChild(tooltip);

  // In-App Norbury 3D House Viewer Overlay
  const norburyOverlay = document.createElement('div');
  norburyOverlay.className = 'norbury-overlay';
  norburyOverlay.hidden = true;
  norburyOverlay.innerHTML = `
    <div class="norbury-overlay__bar">
      <button type="button" class="btn-primary" id="btn-back-wixams">← Back to Wixams Explorer · Plot 476</button>
      <div class="norbury-overlay__title">Norbury 476 · Detailed 3D House Model (external viewer)</div>
      <a class="btn-ghost" id="norbury-standalone" href="https://cenzwong.github.io/web/norbury/" target="_blank" rel="noopener">Open Standalone ↗</a>
    </div>
    <iframe id="norbury-frame" title="Norbury Plot 476 3D House Viewer" loading="lazy" allow="fullscreen"></iframe>
  `;
  document.body.appendChild(norburyOverlay);

  function resolveOverlayId(planId, opts = {}) {
    return sitePlanLayer.resolvePreferredPlanId(planId, opts);
  }

  const detailPanel = createDetailPanel(uiRoot, {
    sourcesIndex,
    inventoryIndex,
    allPlots: plots,
    context: data.context,
    zones,
    siteDetails: data.siteDetails,
    onClose: () => {
      state.selectedPlotId = null;
      state.selectedZoneId = null;
      state.selectedParcelId = null;
      plotLayer.setSelected(null);
      zoneLayer.setSelected(null);
      zoneLayer.setSelectedParcel(null);
      labels.setSelectedPlot(null);
      detailPanel.hide();
      syncHash();
    },
    onFocusPlot: (plot) => cameraRig.focusPlot(plot, { close: true }),
    onSelectPlot: (plot) => selectPlot(plot, { fly: true, close: true }),
    onSolarPreview: visible => plotLayer.setSolarPreview(visible),
    onOpenNorbury: (plot) => openNorburyViewer(plot),
    onFilterHouseType: (ht, developer) => {
      if (developer) {
        state.filters = { confidence:'all', planning:'all', construction:'all', sales:'all',
          developer, houseType:ht, priceTier:'all', parcel:'all' };
        for (const [selector,key] of filterBindings) sidebar.querySelector(selector).value = state.filters[key];
        budget.reset();
      }
      state.filters.houseType = ht;
      const el = sidebar.querySelector('#filter-house');
      if (el) el.value = ht;
      commitFilterChange();
      renderLegend();
    },
    onOverlayPlan: (planId, ctx = {}) => {
      const targetId = resolveOverlayId(planId, ctx);
      setConceptualView('source-plans');
      if (targetId && sitePlanLayer.entries.has(targetId)) {
        sitePlanLayer.setPlanVisible(targetId, true);
      }
      state.compareFade = true;
      const fadeCb = sidebar.querySelector('#sp-compare-fade');
      if (fadeCb) fadeCb.checked = true;
      townLayer.setBuildingFade(true);
      plotLayer.setBuildingFade(true);
      if (gardenLayer) gardenLayer.setCompareFade(true);
      if (buildingDetailsLayer) buildingDetailsLayer.setFade(true);
      const b = targetId ? sitePlanLayer.focusPlanBounds(targetId) : null;
      if (b) cameraRig.focusExtent(b);
    },
  });

  function openNorburyViewer(plot) {
    const url = plot?.detailViewerUrl || 'https://cenzwong.github.io/web/norbury/';
    const frame = norburyOverlay.querySelector('#norbury-frame');
    if (frame.getAttribute('src') !== url) frame.setAttribute('src', url);
    norburyOverlay.querySelector('#norbury-standalone').setAttribute('href', url);
    norburyOverlay.hidden = false;
  }

  norburyOverlay.querySelector('#btn-back-wixams').onclick = () => {
    norburyOverlay.hidden = true;
  };

  // --- Source Site Plans Inspector Renderer ---
  const spListEl = sidebar.querySelector('#sp-list');
  function renderSourcePlansList() {
    updatePlanBanner();
    const states = sitePlanLayer.getPlanStates();
    const pill = hud.querySelector('#hud-conf-pill');
    const active = state.conceptualView === 'source-plans' ? sitePlanLayer.getVisibleIds() : [];
    const single = active.length === 1 && sitePlanLayer.entries.get(active[0]);
    const alignment = single?.plan?.alignment || {};
    const quality = detailedAlignment(alignment) ? 'Checked' : 'Approximate';
    const error = alignment.independentCheckRmseM;
    pill.textContent = single
      ? single.textureStatus === 'loaded'
        ? quality + (error == null ? '' : ' · RMSE ' + error + ' m')
        : 'Plan · ' + single.textureStatus.replaceAll('_', ' ')
      : active.length ? active.length + ' plans · mixed accuracy' : 'Illustrative model';
    pill.title = single ? single.plan.title + ' · ' + (alignment.checkCount || 0) + ' independent checks' : 'Accuracy varies by drawing';
    pill.classList.toggle('approx', active.length > 0 && !detailedAlignment(alignment));
    const filterVillage = state.planVillageFilter;
    const filterDev = state.planDeveloperFilter.toLowerCase();
    const filterVersion = state.planVersionFilter;
    const filtered = (inventory.plans || []).filter((p) => {
      if (filterVillage !== 'all' && p.village !== filterVillage) return false;
      if (filterDev !== 'all') {
        const devStr = String(p.developer || '').toLowerCase();
        const key = filterDev === 'david wilson homes' ? 'david wilson' : filterDev;
        if (!devStr.includes(key)) return false;
      }
      const isVis = Boolean(states[p.id]?.visible);
      if (filterVersion === 'sales_preferred') {
        if (sitePlanLayer.hasSalesEquivalent(p.id) && !isVis) return false;
      } else if (filterVersion === 'planning') {
        if (p.sourceTier !== '1_approved_planning' && !isVis) return false;
      }
      return true;
    });

    // Order: coverageStatus rank first, then Sales Plans ahead of Planning CAD / Brochures / Masterplans
    const rank = {
      georeferenced_overlay: 0,
      georeferenced_partial: 1,
      catalogued_not_georeferenced: 2,
      superseded: 3,
      missing_plan: 4,
    };
    filtered.sort((a, b) => {
      const visibility = Number(!!states[b.id]?.visible) - Number(!!states[a.id]?.visible);
      if (visibility) return visibility;
      const rDiff = (rank[a.coverageStatus] ?? 9) - (rank[b.coverageStatus] ?? 9);
      if (rDiff !== 0) return rDiff;
      return getPlanVersionMeta(a).sortRank - getPlanVersionMeta(b).sortRank;
    });

    spListEl.innerHTML = filtered
      .map((p) => {
        const st = states[p.id];
        const hasOverlay = Boolean(st?.hasCorners);
        const ver = getPlanVersionMeta(p);
        const review = reviewCounts.get(p.id);
        const al = p.alignment || {};
        const rmseBadge = al.rmseM != null
          ? `fit ${al.rmseM} m${al.independentCheckRmseM != null ? ` · check ${al.independentCheckRmseM} m` : ''}`
          : p.coverageStatus.replaceAll('_', ' ');
        const planCovLabel = (p.planCoverage || p.coverageStatus || 'unknown').replaceAll('_', ' ');
        const modelCovLabel = (p.modelCoverage || 'none').replaceAll('_', ' ');
        const uc = p.unitCounts;
        const unitEstimateNote = hasRasterUnitEstimates(p.id) ? ' · includes area estimates' : '';
        const unitLabel = uc && (uc.digitisedUnits != null || uc.plannedUnits != null)
          ? `${uc.digitisedUnits ?? 0}${uc.plannedUnits ? ` / ${uc.plannedUnits}` : ''} units${unitEstimateNote}`
          : '';
        const isWarn = Boolean(al.warning) || p.coverageStatus === 'superseded' || p.coverageStatus === 'missing_plan';
        const statusLabel = st?.textureStatus === 'loaded'
          ? 'Loaded'
          : st?.textureStatus === 'unavailable'
            ? 'Image unavailable'
            : st?.textureStatus === 'loading'
              ? 'Loading…'
              : st?.textureStatus === 'no_asset'
                ? 'Extent frame only'
                : '';

        return `
          <div class="sp-card sp-status-${esc(p.coverageStatus)}${st?.visible ? ' is-active' : ''}" data-plan-id="${esc(p.id)}">
            <div class="sp-card__head">
              ${hasOverlay
                ? `<label class="sp-card__check"><input type="checkbox" data-sp-toggle="${esc(p.id)}" ${st.visible ? 'checked' : ''} /> <strong>${esc(p.title)}</strong></label>`
                : `<strong>${esc(p.title)}</strong>`
              }
            </div>
            <div class="sp-card__meta">
              <span>${esc(p.developer)}</span>
              <code>${esc(p.drawingRef || 'No ref')}</code>
            </div>
            <div class="sp-card__badges">
              <span class="sp-badge ${ver.badgeClass}">${esc(ver.label)}</span>
              <span class="sp-badge ${p.coverageStatus === 'georeferenced_overlay' ? (detailedAlignment(al) ? 'is-good' : 'approx') : p.coverageStatus === 'missing_plan' ? 'is-miss' : p.coverageStatus === 'superseded' ? 'is-sup' : ''}">${esc(rmseBadge + (hasOverlay && !detailedAlignment(al) ? ' · Approximate' : ''))}</span>
              ${statusLabel ? `<span class="sp-tex-note">${esc(statusLabel)}</span>` : ''}
            </div>
            <div class="sp-card__meta">
              <span>Plan: <code>${esc(planCovLabel)}</code></span>
              <span>3D: <code>${esc(modelCovLabel)}</code>${unitLabel ? ` · ${esc(unitLabel)}` : ''}</span>
            </div>
            ${review && (review.roads || review.roofs) ? `<div class="sp-warn">${review.roads} road flags · ${review.roofs} roof overlap flags. Model checks only, not surveyed boundaries. <a href="https://github.com/cenzwong/wixams-3d/blob/main/docs/qa/geometry-conflict-register.md" target="_blank" rel="noopener">Review evidence ↗</a></div>` : ''}
            ${isWarn && al.warning ? `<div class="sp-warn">${esc(al.warning)}</div>` : ''}
            ${p.supersededBy ? `<div class="sp-warn">Superseded by <code>${esc(p.supersededBy)}</code></div>` : ''}
            ${hasOverlay ? `
              <div class="sp-card__controls">
                <label class="sp-opacity">
                  <span>Opacity</span>
                  <input type="range" min="0" max="1" step="0.05" value="${st.opacity}" data-sp-opacity="${esc(p.id)}" />
                </label>
                <div class="sp-card__btns">
                  <button type="button" class="link-btn" data-sp-zoom="${esc(p.id)}">Zoom to plan</button>
                  <button type="button" class="link-btn" data-sp-load="${esc(p.id)}">Load local image…</button>
                </div>
              </div>
            ` : ''}
            <div class="sp-card__links">
              <a href="${esc(p.url)}" target="_blank" rel="noopener">Official source ↗</a>
            </div>
          </div>`;
      })
      .join('');

    spListEl.querySelectorAll('[data-sp-toggle]').forEach((cb) => {
      cb.addEventListener('change', (ev) => {
        sitePlanLayer.setPlanVisible(ev.target.dataset.spToggle, ev.target.checked);
      });
    });
    spListEl.querySelectorAll('[data-sp-opacity]').forEach((rng) => {
      rng.addEventListener('input', (ev) => {
        sitePlanLayer.setPlanOpacity(ev.target.dataset.spOpacity, ev.target.value);
      });
    });
    spListEl.querySelectorAll('[data-sp-zoom]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const b = sitePlanLayer.focusPlanBounds(btn.dataset.spZoom);
        if (b) {
          sitePlanLayer.setPlanVisible(btn.dataset.spZoom, true);
          cameraRig.focusExtent(b);
        }
      });
    });
    spListEl.querySelectorAll('[data-sp-load]').forEach((btn) => {
      btn.addEventListener('click', () => {
        pendingFilePlanId = btn.dataset.spLoad;
        filePicker.click();
      });
    });
  }
  sidebar.querySelectorAll('[data-sheet]').forEach(button => {
    button.onclick = () => {
      const id = button.dataset.sheet;
      const bounds = sitePlanLayer.focusPlanBounds(id);
      if (!bounds) return;
      for (const key of ['version', 'village', 'developer']) {
        const filter = sidebar.querySelector('#sp-' + key + '-filter');
        filter.value = 'all';
        filter.dispatchEvent(new Event('change'));
      }
      sitePlanLayer.setPlanVisible(id, true);
      spListEl.scrollTop = 0;
      cameraRig.focusExtent(bounds);
      if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    };
  });
  sitePlanLayer.onStateChange(renderSourcePlansList);

  // --- State Sync & Conceptual Views ---
  function renderLegend() {
    const legEl = sidebar.querySelector('#legend');
    const items = getLegendForMode(state.mode);
    const activeDev = state.filters.developer;
    const activePrice = state.filters.priceTier;
    legEl.innerHTML = items
      .map((it) => {
        const isDev = state.mode === 'developer' && it.key;
        const isPrice = state.mode === 'price' && it.key;
        const isAct = (isDev && activeDev === it.key) || (isPrice && activePrice === it.key);
        if (isDev || isPrice) {
          return `
          <button type="button" class="legend-item legend-item--btn ${isAct ? 'is-active' : ''}" data-leg-kind="${isDev ? 'dev' : 'price'}" data-leg-key="${esc(it.key)}">
            <span class="legend-swatch ${it.dashed ? 'is-dashed' : ''}" style="--sw:${it.color}"></span>
            <span>${esc(it.label)}</span>
          </button>`;
        }
        return `
        <div class="legend-item">
          <span class="legend-swatch ${it.dashed ? 'is-dashed' : ''}" style="--sw:${it.color}"></span>
          <span>${esc(it.label)}</span>
        </div>`;
      })
      .join('');
    legEl.querySelectorAll('[data-leg-key]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const kind = btn.dataset.legKind;
        const key = btn.dataset.legKey;
        if (kind === 'dev') {
          state.filters.developer = state.filters.developer === key ? 'all' : key;
          const sel = sidebar.querySelector('#filter-developer');
          if (sel) sel.value = state.filters.developer;
        } else if (kind === 'price') {
          state.filters.priceTier = state.filters.priceTier === key ? 'all' : key;
          const sel = sidebar.querySelector('#filter-price');
          if (sel) sel.value = state.filters.priceTier;
        }
        commitFilterChange();
        renderLegend();
      });
    });
  }

  function getActiveFilters() {
    return Object.entries(state.filters).filter(([, v]) => v && v !== 'all');
  }

  function renderFilterConflictBanner(targetLabel = null) {
    const el = sidebar.querySelector('#filter-conflict-banner');
    if (!el) return;
    const active = getActiveFilters();
    if (!active.length) {
      el.hidden = true;
      el.replaceChildren();
      return;
    }
    const summary = active.map(([k, v]) => `${k}: ${v}`).join(' · ');
    const prefix = targetLabel ? `<strong>${esc(targetLabel)}</strong> may be hidden by active filter (${esc(summary)}).` : `Active filter: <code>${esc(summary)}</code>`;
    el.hidden = false;
    el.innerHTML = `<span>${prefix}</span><button type="button" class="link-btn" id="btn-banner-reset-filters">Reset</button>`;
    el.querySelector('#btn-banner-reset-filters').onclick = () => sidebar.querySelector('#btn-reset-filters').click();
  }

  function applyFilters() {
    const matched = budget.update(filterPlots(plots, state.filters));
    plotLayer.setMatchedIds(new Set(matched.map((p) => p.id)));
    if (buildingDetailsLayer) buildingDetailsLayer.setFiltered(matched.length < plots.length);
    const fc = sidebar.querySelector('#filter-count');
    if (fc) fc.textContent = `Showing ${matched.length} of ${plots.length} interactive plots / blocks`;
    renderFilterConflictBanner(null);
  }

  function setVisualMode(mode) {
    state.mode = mode;
    townLayer.setVisualMode(mode);
    plotLayer.setVisualMode(mode);
    sidebar.querySelectorAll('#mode-selector button').forEach((b) => {
      b.classList.toggle('is-active', b.dataset.mode === mode);
    });
    renderLegend();
    syncHash();
  }

  function updatePlanBanner() {
    if (state.conceptualView !== 'source-plans') return;
    const ids = sitePlanLayer.getVisibleIds();
    const plan = ids.length === 1 ? sitePlanLayer.entries.get(ids[0]).plan : null;
    const mode = state.cameraDim === '2d' ? '2D · North up' : '3D · Perspective';
    viewBanner.textContent = mode + '  /  ' + (plan?.title || (ids.length ? ids.length + ' plans' : 'Select a plan'));
    for (const btn of sidebar.querySelectorAll('[data-sheet]')) {
      btn.setAttribute('aria-pressed', String(ids.includes(btn.dataset.sheet)));
    }
  }

  function setCameraDim(dim) {
    const next = engine.setCameraMode(dim);
    state.cameraDim = next;
    updatePlanBanner();
    header.querySelectorAll('#dim-toggle button').forEach((b) => {
      b.classList.toggle('is-active', b.dataset.dim === next);
    });
    syncHash();
  }

  function applyPlanAppearance(isSource) {
    sitePlanLayer.setLayerVisible(isSource);
    townLayer.setRoadsOnTop(isSource && state.roadsOnTop);
    const shouldFade = isSource && state.compareFade;
    townLayer.setBuildingFade(shouldFade);
    plotLayer.setBuildingFade(shouldFade);
    if (gardenLayer) gardenLayer.setCompareFade(shouldFade);
    if (buildingDetailsLayer) buildingDetailsLayer.setFade(shouldFade);
  }

  function setConceptualView(cv) {
    const prevCv = state.conceptualView;
    state.conceptualView = cv === 'source-plans' ? 'source-plans' : 'future';
    header.querySelectorAll('#conceptual-views [data-cv]').forEach((b) => {
      b.classList.toggle('is-active', b.dataset.cv === state.conceptualView);
    });

    const isSource = state.conceptualView === 'source-plans';

    sidebar.querySelector('#source-plans-panel').hidden = !isSource;
    sidebar.querySelector('#explore-sections').hidden = isSource;


    if (isSource && prevCv !== 'source-plans') {
      state.dimBeforeSource = state.cameraDim;
      setCameraDim('2d');
      const selParcel = state.selectedParcelId ? (data.developerParcels || []).find((p) => p.id === state.selectedParcelId) : null;
      const selPlot = state.selectedPlotId ? plots.find((p) => p.id === state.selectedPlotId) : null;
      const explicitPlanId = selParcel?.sitePlanId
        ? resolveOverlayId(selParcel.sitePlanId, { developer: selParcel.developer, parcel: selParcel.id })
        : selPlot?.sitePlanId
          ? resolveOverlayId(selPlot.sitePlanId, { x: selPlot.x, z: selPlot.z, developer: selPlot.developer, parcel: selPlot.parcel })
          : null;
      if (explicitPlanId && sitePlanLayer.entries.has(explicitPlanId)) {
        sitePlanLayer.setPlanVisible(explicitPlanId, true);
      } else if (sitePlanLayer.getVisibleIds().length === 0) {
        sitePlanLayer.showNearest(engine.controls.target.x, engine.controls.target.z);
      }
    } else if (!isSource && prevCv === 'source-plans') {
      setCameraDim(state.dimBeforeSource || '3d');
    }

    applyPlanAppearance(isSource);
    updateLayers();

    if (isSource) {
      viewBanner.hidden = false;
      updatePlanBanner();
      renderSourcePlansList();
    } else {
      viewBanner.hidden = true;
    }

    syncHash();
  }

  function setActiveNavItem(viewId) {
    sidebar.querySelectorAll('.nav-item').forEach((b) => b.classList.toggle('is-active', b.dataset.view === viewId));
  }

  function selectPlot(plot, { fly = true, close = false } = {}) {
    state.selectedPlotId = plot.id;
    state.selectedZoneId = null;
    state.selectedParcelId = null;
    setActiveNavItem(plot.isHero ? 'parcel-barratt-31' : plot.village);
    plotLayer.setSelected(plot.id);
    zoneLayer.setSelected(null);
    zoneLayer.setSelectedParcel(null);
    labels.setSelectedPlot(plot);
    detailPanel.showPlot(plot);
    if (state.conceptualView === 'source-plans' && plot.sitePlanId) {
      const targetId = resolveOverlayId(plot.sitePlanId, { x: plot.x, z: plot.z, developer: plot.developer, parcel: plot.parcel });
      if (targetId && sitePlanLayer.entries.has(targetId)) sitePlanLayer.setPlanVisible(targetId, true);
    }
    const matched = filterPlots([plot], state.filters);
    if (getActiveFilters().length && !matched.length) renderFilterConflictBanner(plotDisplayLabel(plot));
    if (fly) cameraRig.focusPlot(plot, { close });
    if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    syncHash();
  }

  function selectParcel(parcel, { fly = true } = {}) {
    state.selectedParcelId = parcel.id;
    state.selectedPlotId = null;
    state.selectedZoneId = null;
    setActiveNavItem(parcel.id);
    plotLayer.setSelected(null);
    zoneLayer.setSelected(null);
    zoneLayer.setSelectedParcel(parcel.id);
    labels.setSelectedPlot(null);
    detailPanel.showParcel(parcel);
    if (state.conceptualView === 'source-plans' && parcel.sitePlanId) {
      const targetId = resolveOverlayId(parcel.sitePlanId, { developer: parcel.developer, parcel: parcel.id });
      if (targetId && sitePlanLayer.entries.has(targetId)) sitePlanLayer.setPlanVisible(targetId, true);
    }
    const active = getActiveFilters();
    if (active.length) {
      const parcelPlots = plots.filter(
        (p) => p.sitePlanId === parcel.sitePlanId || (p.developer === parcel.developer && p.village === parcel.village)
      );
      if (parcelPlots.length && !filterPlots(parcelPlots, state.filters).length) {
        renderFilterConflictBanner(parcel.name);
      }
    }
    if (fly && parcel.pts?.length) {
      const xs = parcel.pts.map((p) => p[0]);
      const zs = parcel.pts.map((p) => p[1]);
      const cx = (Math.min(...xs) + Math.max(...xs)) * 0.5;
      const cz = (Math.min(...zs) + Math.max(...zs)) * 0.5;
      const spanM = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...zs) - Math.min(...zs)) * 1.45;
      cameraRig.focusExtent({ center: [cx, cz], spanM });
    }
    if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    syncHash();
  }

  function selectZone(feature, { fly = true } = {}) {
    state.selectedZoneId = feature.properties.id;
    state.selectedPlotId = null;
    state.selectedParcelId = null;
    plotLayer.setSelected(null);
    zoneLayer.setSelected(feature.properties.id);
    zoneLayer.setSelectedParcel(null);
    labels.setSelectedPlot(null);
    detailPanel.showZone(feature);
    if (fly) cameraRig.focusZone(feature);
    if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    syncHash();
  }

  function goToView(viewId) {
    state.view = viewId;
    setActiveNavItem(viewId);

    if (viewId === 'greenway-view') {
      const members = (data.developerParcels || []).filter(p => p.id.endsWith('-greenway-view'));
      const pts = members.flatMap(p => p.pts || []);
      if (pts.length) {
        const xs=pts.map(p=>p[0]), zs=pts.map(p=>p[1]);
        const left=Math.min(...xs), right=Math.max(...xs), top=Math.min(...zs), bottom=Math.max(...zs);
        state.selectedPlotId = state.selectedParcelId = state.selectedZoneId = null;
        plotLayer.setSelected(null); zoneLayer.setSelected(null); zoneLayer.setSelectedParcel(null);
        labels.setSelectedPlot(null); detailPanel.hide();
        cameraRig.focusExtent({center:[(left+right)/2,(top+bottom)/2],spanM:Math.max(right-left,bottom-top)*1.45});
        if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
        syncHash();
      }
      return;
    }
    if (viewId === 'plot-476') {
      const hero = plots.find((p) => p.id === 'V2-BARRATT-476');
      if (hero) selectPlot(hero, { fly: true, close: true });
      return;
    }

    if (viewId.startsWith('parcel-')) {
      const resolvedId = viewId === 'parcel-greenway-view' ? 'parcel-tilia-greenway-view' : viewId;
      const parcel = (data.developerParcels || []).find((p) => p.id === resolvedId);
      if (parcel) {
        selectParcel(parcel, { fly: true });
      } else {
        viewBanner.hidden = false;
        viewBanner.innerHTML = `Parcel <code>${esc(viewId)}</code> is not available in developer-plans.json yet.`;
      }
      return;
    }

    const preset = cameraRig.flyToPreset(viewId);
    if (state.conceptualView === 'source-plans' && preset?.target) {
      sitePlanLayer.showNearest(preset.target[0], preset.target[2]);
    }
    const zoneFeature = (zones?.features || []).find((f) => f.properties.id === viewId);
    if (zoneFeature) {
      selectZone(zoneFeature, { fly: false });
    } else if (viewId === 'town') {
      state.selectedPlotId = null;
      state.selectedZoneId = null;
      state.selectedParcelId = null;
      plotLayer.setSelected(null);
      zoneLayer.setSelected(null);
      zoneLayer.setSelectedParcel(null);
      labels.setSelectedPlot(null);
      detailPanel.hide();
    }
    if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    syncHash();
  }

  let suppressSyncHash = false;
  function updateLocationNavigation() {
    const plot = plots.find(p => p.id === state.selectedPlotId);
    const id = state.selectedParcelId || state.selectedZoneId || (plot ? locationForPlot(locations,plot) : '') || (state.view === 'greenway-view' ? state.view : 'town');
    const picker = sidebar.querySelector('#location-picker');
    if (picker) picker.value = id === 'town' ? '' : id;
    const trail = sidebar.querySelector('#location-trail');
    if (trail) trail.innerHTML = trailMarkup(locations, id);
    const plotLabel = sidebar.querySelector('#location-plot-label');
    const plotPicker = sidebar.querySelector('#location-plot-picker');
    const members = plotsAtLocation(locations,id,plots);
    if (plotLabel) plotLabel.hidden = !members.length;
    if (plotPicker) plotPicker.innerHTML = plotOptions(members,plot?.id);
  }
  function syncHash() {
    updateLocationNavigation();
    if (suppressSyncHash) return;
    const params = new URLSearchParams();
    if (budget.serialize()) params.set('bf', budget.serialize());
    const activeFilters = Object.fromEntries(Object.entries(state.filters).filter(([,v]) => v && v !== 'all'));
    if (Object.keys(activeFilters).length) params.set('f', JSON.stringify(activeFilters));
    if (state.conceptualView && state.conceptualView !== 'future') params.set('cv', state.conceptualView);
    if (state.cameraDim && state.cameraDim !== '3d') params.set('dim', state.cameraDim);
    if (state.view && state.view !== 'town') params.set('view', state.view);
    if (state.mode && state.mode !== 'developer') params.set('mode', state.mode);
    if (state.selectedPlotId) params.set('plot', state.selectedPlotId);
    else if (state.selectedParcelId) params.set('parcel', state.selectedParcelId);
    else if (state.selectedZoneId) params.set('zone', state.selectedZoneId);
    const hash = params.toString();
    const target = hash ? `#${hash}` : window.location.pathname;
    if (hash && window.location.hash !== `#${hash}`) {
      history.replaceState(null, '', target);
    } else if (!hash && window.location.hash) {
      history.replaceState(null, '', window.location.pathname);
    }
  }

  function featureCenterXZ(feature) {
    const geom = feature?.geometry;
    if (!geom) return null;
    let minLat = Infinity, maxLat = -Infinity, minLon = Infinity, maxLon = -Infinity;
    const visit = (c) => {
      if (!Array.isArray(c) || !c.length) return;
      if (typeof c[0] === 'number' && typeof c[1] === 'number') {
        const [lon, lat] = c;
        if (lon < minLon) minLon = lon;
        if (lon > maxLon) maxLon = lon;
        if (lat < minLat) minLat = lat;
        if (lat > maxLat) maxLat = lat;
      } else {
        for (const sub of c) visit(sub);
      }
    };
    visit(geom.coordinates);
    if (!Number.isFinite(minLat)) return null;
    return latLonToScene((minLat + maxLat) * 0.5, (minLon + maxLon) * 0.5);
  }

  function restoreFromHash() {
    const raw = window.location.hash.replace(/^#/, '');
    const params = new URLSearchParams(raw);
    budget.restore(params.get('bf'));
    let saved = {};
    try {
      const rawFilters = params.get('f');
      if (rawFilters && rawFilters.length < 2048) saved = JSON.parse(rawFilters) || {};
    } catch { /* Ignore malformed shared filters. */ }
    for (const [selector,key] of filterBindings) {
      const input = sidebar.querySelector(selector);
      const value = [...input.options].some(o => o.value === saved[key]) ? saved[key] : 'all';
      state.filters[key] = input.value = value;
    }
    state.filters.parcel = 'all';
    applyFilters();
    renderLegend();
    if (!raw) return;
    const cv = params.get('cv');
    const dim = params.get('dim');
    const mode = params.get('mode');
    const plotId = params.get('plot');
    const parcelId = params.get('parcel');
    const zoneId = params.get('zone');
    const view = params.get('view');

    if (cv) setConceptualView(cv);
    if (dim === '2d' || dim === '3d') setCameraDim(dim);
    if (mode && VISUAL_MODES.some((m) => m.id === mode)) setVisualMode(mode);
    if (parcelId) {
      const resolvedParcelId = parcelId === 'parcel-greenway-view' ? 'parcel-tilia-greenway-view' : parcelId;
      const pr = (data.developerParcels || []).find((x) => x.id === resolvedParcelId);
      if (pr) {
        if (cv === 'source-plans' && pr.sitePlanId) {
          const targetId = resolveOverlayId(pr.sitePlanId, { developer: pr.developer, parcel: pr.id });
          if (targetId && sitePlanLayer.entries.has(targetId)) sitePlanLayer.setPlanVisible(targetId, true);
        }
        selectParcel(pr, { fly: true });
        return;
      }
    }
    if (plotId) {
      const p = plots.find((x) => x.id === plotId);
      if (p) {
        if (cv === 'source-plans') {
          const targetId = p.sitePlanId
            ? resolveOverlayId(p.sitePlanId, { x: p.x, z: p.z, developer: p.developer, parcel: p.parcel })
            : null;
          if (targetId && sitePlanLayer.entries.has(targetId)) sitePlanLayer.setPlanVisible(targetId, true);
          else sitePlanLayer.showNearest(p.x, p.z, { village: p.village });
        }
        selectPlot(p, { fly: true, close: true });
        return;
      }
    }
    if (zoneId) {
      const z = (zones?.features || []).find((f) => f.properties.id === zoneId);
      if (z) {
        if (cv === 'source-plans') {
          const c = featureCenterXZ(z);
          if (c) sitePlanLayer.showNearest(c.x, c.z, { village: z.properties.id });
        }
        selectZone(z, { fly: true });
        return;
      }
    }
    if (view) goToView(view);
  }

  header.querySelector('#walk-start').onclick = () => {
    // Keep the map mode, visible sheets and projection intact for walk exit.
    if (state.conceptualView === 'source-plans') applyPlanAppearance(false);
    const selected = resolveWalkTarget(plots, state.selectedPlotId);
    plotLayer.setVisualMode('natural');
    townLayer.setVisualMode('natural');
    walk.enter(selected, () => {
      if (state.conceptualView === 'source-plans') applyPlanAppearance(true);
      plotLayer.setVisualMode(state.mode);
      townLayer.setVisualMode(state.mode);
      header.querySelector('#walk-start').focus({ preventScroll: true });
    });
  };
  // --- Event Listeners ---
  header.querySelectorAll('#conceptual-views [data-cv]').forEach((b) => {
    b.addEventListener('click', () => setConceptualView(b.dataset.cv));
  });
  header.querySelectorAll('#dim-toggle button').forEach((b) => {
    b.addEventListener('click', () => setCameraDim(b.dataset.dim));
  });
  header.querySelector('#btn-plot-476').onclick = () => goToView('plot-476');
  function navigateLocation(id) {
    history.pushState(null, '', window.location.href);
    if (!id || id === 'town') goToView('town');
    else if (id === 'greenway-view') goToView(id);
    else {
      const zone = (zones?.features || []).find(f => f.properties.id === id);
      const parcel = (data.developerParcels || []).find(p => p.id === id);
      if (zone) { state.view = id; selectZone(zone); }
      else if (parcel) { state.view = id; selectParcel(parcel); }
    }
  }
  sidebar.querySelector('#location-picker').addEventListener('change', e => navigateLocation(e.target.value));
  sidebar.querySelector('#location-plot-picker').addEventListener('change', e => {
    const plot = plots.find(p=>p.id===e.target.value);
    if (plot) { history.pushState(null,'',window.location.href); selectPlot(plot,{close:true}); }
  });
  sidebar.querySelector('#location-trail').addEventListener('click', e => {
    const button = e.target.closest('[data-location]');
    if (button) navigateLocation(button.dataset.location);
  });
  window.addEventListener('popstate', () => {
    suppressSyncHash = true;
    state.selectedPlotId = state.selectedParcelId = state.selectedZoneId = null;
    state.view = 'town';
    goToView('town');
    restoreFromHash();
    suppressSyncHash = false;
    updateLocationNavigation();
  });
  sidebar.querySelectorAll('[data-view]').forEach((b) => {
    b.addEventListener('click', () => goToView(b.dataset.view));
  });
  sidebar.querySelectorAll('#mode-selector button').forEach((b) => {
    b.addEventListener('click', () => setVisualMode(b.dataset.mode));
  });

  sidebar.querySelector('#sp-version-filter').addEventListener('change', (ev) => {
    state.planVersionFilter = ev.target.value;
    renderSourcePlansList();
  });
  sidebar.querySelector('#sp-village-filter').addEventListener('change', (ev) => {
    state.planVillageFilter = ev.target.value;
    renderSourcePlansList();
  });
  sidebar.querySelector('#sp-developer-filter').addEventListener('change', (ev) => {
    state.planDeveloperFilter = ev.target.value;
    renderSourcePlansList();
  });
  sidebar.querySelector('#sp-compare-fade').addEventListener('change', (ev) => {
    state.compareFade = ev.target.checked;
    const faded = state.conceptualView === 'source-plans' && state.compareFade;
    townLayer.setBuildingFade(faded);
    plotLayer.setBuildingFade(faded);
    if (gardenLayer) gardenLayer.setCompareFade(faded);
    if (buildingDetailsLayer) buildingDetailsLayer.setFade(faded);
  });
  sidebar.querySelector('#sp-show-frames').addEventListener('change', (ev) => {
    sitePlanLayer.setShowFrames(ev.target.checked);
  });
  sidebar.querySelector('#sp-multi').addEventListener('change', (ev) => {
    state.multiPlans = ev.target.checked;
    sitePlanLayer.setMultiMode(state.multiPlans);
  });
  sidebar.querySelector('#sp-roads-on-top').addEventListener('change', (ev) => {
    state.roadsOnTop = ev.target.checked;
    townLayer.setRoadsOnTop(state.conceptualView === 'source-plans' && state.roadsOnTop);
  });
  sidebar.querySelector('#sp-swipe').addEventListener('input', (ev) => {
    const val = parseFloat(ev.target.value);
    sidebar.querySelector('#sp-swipe-val').textContent = `${Math.round(val * 100)}%`;
    sitePlanLayer.setSwipeFraction(val);
  });
  sidebar.querySelector('#btn-sp-quick-2d').onclick = () => setCameraDim('2d');

  function setCleanView(enabled) {
    state.cleanView = Boolean(enabled);
    document.body.classList.toggle('is-clean-view', state.cleanView);
    const btn = header.querySelector('#btn-clean-view');
    if (btn) {
      btn.textContent = state.cleanView ? 'Show UI' : 'Clean';
      btn.classList.toggle('is-active', state.cleanView);
    }
  }

  header.querySelector('#btn-clean-view').onclick = () => setCleanView(!state.cleanView);
  header.querySelector('#btn-toggle-sidebar').onclick = () => {
    if (state.cleanView) setCleanView(false);
    sidebar.classList.toggle('is-open');
  };
  header.querySelector('#btn-open-sources').onclick = () => sourcesModal.open();
  sidebar.querySelector('#btn-open-sources-m').onclick = () => sourcesModal.open();
  hud.querySelector('#btn-reset-view').onclick = () => goToView('town');
  hud.querySelector('#btn-compass').onclick = () => cameraRig.alignNorth();

  document.addEventListener('keydown', (ev) => {
    if (ev.target.tagName === 'INPUT' || ev.target.tagName === 'SELECT' || ev.target.tagName === 'TEXTAREA') return;
    if (ev.key === 'h' || ev.key === 'H') {
      setCleanView(!state.cleanView);
    } else if (ev.key === 'Escape') {
      if (state.cleanView) setCleanView(false);
      else if (state.selectedPlotId || state.selectedZoneId) {
        state.selectedPlotId = null;
        state.selectedZoneId = null;
        plotLayer.setSelected(null);
        zoneLayer.setSelected(null);
        detailPanel.hide();
        syncHash();
      }
    }
  });

  const filterBindings = [
    ['#filter-confidence', 'confidence'],
    ['#filter-developer', 'developer'],
    ['#filter-price', 'priceTier'],
    ['#filter-planning', 'planning'],
    ['#filter-construction', 'construction'],
    ['#filter-sales', 'sales'],
    ['#filter-house', 'houseType'],
  ];
  function commitFilterChange() {
    history.pushState(null, '', window.location.href);
    applyFilters();
    syncHash();
  }
  for (const [sel, key] of filterBindings) {
    sidebar.querySelector(sel).addEventListener('change', (ev) => {
      state.filters[key] = ev.target.value;
      commitFilterChange();
      if (key === 'developer' || key === 'priceTier') renderLegend();
    });
  }
  sidebar.querySelector('#btn-reset-filters').onclick = () => {
    state.filters = { confidence: 'all', planning: 'all', construction: 'all', sales: 'all', developer: 'all', houseType: 'all', priceTier: 'all', parcel: 'all' };
    budget.reset();
    for (const [sel] of filterBindings) sidebar.querySelector(sel).value = 'all';
    commitFilterChange();
    renderLegend();
  };

  function updateLayers() {
    zoneLayer.setVisibility({
      boundaries: state.layers.boundaries,
      proposed: state.layers.proposed,
      parcels: state.layers.parcels,
      authority: state.layers.authority,
    });
    plotLayer.setConceptualVisible(state.layers.conceptualMassing);
    if (gardenLayer) {
      gardenLayer.setVisible(state.layers.gardens);
      gardenLayer.setBoundaries?.(state.layers.fences);
    }
    sidebar.querySelector('#lyr-fences').disabled = !state.layers.gardens;
    if (buildingDetailsLayer) buildingDetailsLayer.setEnabled(state.layers.archDetails);
    townLayer.setMasterplanRoadsVisible(state.layers.masterplanRoads);
    labels.setVisible(state.layers.labels);
  }
  sidebar.querySelector('#lyr-fences').onchange = (e) => { state.layers.fences = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-gardens').onchange = (e) => { state.layers.gardens = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-arch-details').onchange = (e) => { state.layers.archDetails = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-planned').onchange = (e) => { state.layers.conceptualMassing = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-parcels').onchange = (e) => { state.layers.parcels = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-boundaries').onchange = (e) => { state.layers.boundaries = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-proposed').onchange = (e) => { state.layers.proposed = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-masterplan-roads').onchange = (e) => { state.layers.masterplanRoads = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-authority').onchange = (e) => { state.layers.authority = e.target.checked; updateLayers(); };
  sidebar.querySelector('#lyr-labels').onchange = (e) => { state.layers.labels = e.target.checked; updateLayers(); };

  sidebar.querySelector('#sun-hour').addEventListener('input', (e) => {
    state.sunHour = parseFloat(e.target.value);
    engine.setSunHour(state.sunHour);
    sidebar.querySelector('#sun-readout').textContent = formatHour(state.sunHour);
  });

  // Search autocomplete
  const searchInput = sidebar.querySelector('#search-input');
  const searchResults = sidebar.querySelector('#search-results');

  function runSearch() {
    const q = searchInput.value.trim();
    if (!q) {
      searchResults.hidden = true;
      searchResults.replaceChildren();
      return;
    }
    const hits = searchAll(q, plots, zones, streets, data.developerParcels || []);
    if (!hits.length) {
      searchResults.innerHTML = `<div class="search-empty">No matches for "${esc(q)}"</div>`;
      searchResults.hidden = false;
      return;
    }
    const parcelHits = hits.map((h, i) => ({ h, i })).filter(({ h }) => h.type === 'parcel');
    const otherHits = hits.map((h, i) => ({ h, i })).filter(({ h }) => h.type !== 'parcel');
    const renderHit = ({ h, i }) => `
        <button type="button" class="search-hit" data-idx="${i}">
          <strong>${esc(h.label)}</strong>
          <span>${esc(h.sub)}</span>
        </button>`;
    searchResults.innerHTML =
      (parcelHits.length ? `<div class="search-group-label">Developments &amp; Parcels</div>${parcelHits.map(renderHit).join('')}` : '')
      + (otherHits.length ? `<div class="search-group-label">Plots, Streets &amp; Areas</div>${otherHits.map(renderHit).join('')}` : '');
    searchResults.hidden = false;
    searchResults.querySelectorAll('.search-hit').forEach((btn) => {
      btn.addEventListener('click', () => {
        const hit = hits[Number(btn.dataset.idx)];
        searchResults.hidden = true;
        searchInput.value = hit.label;
        if (hit.type === 'parcel') selectParcel(hit.item, { fly: true });
        else if (hit.type === 'plot') selectPlot(hit.item, { fly: true, close: true });
        else if (hit.type === 'zone') selectZone(hit.item, { fly: true });
        else if (hit.type === 'street') cameraRig.flyTo({ target: [hit.item.x, 0, hit.item.z], offset: [55, 110, 120] });
      });
    });
  }
  searchInput.addEventListener('input', runSearch);
  searchInput.addEventListener('focus', () => { if (searchInput.value.trim()) runSearch(); });
  document.addEventListener('click', (ev) => {
    if (!ev.target.closest('.search-wrap')) searchResults.hidden = true;
  });

  // --- Raycast Picking & Hover (always uses active camera) ---
  const raycaster = new THREE.Raycaster();
  const pointer = new THREE.Vector2();
  const groundPlane = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
  const groundPt = new THREE.Vector3();
  let downPos = null;

  function setPointerFromEvent(ev) {
    const rect = canvas.getBoundingClientRect();
    pointer.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
    pointer.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
  }

  canvas.addEventListener('pointerdown', (ev) => {
    cameraRig.cancel();
    downPos = [ev.clientX, ev.clientY];
  });

  canvas.addEventListener('pointermove', (ev) => {
    setPointerFromEvent(ev);
    raycaster.setFromCamera(pointer, engine.getActiveCamera());

    if (raycaster.ray.intersectPlane(groundPlane, groundPt)) {
      const { lat, lon } = sceneToLatLon(groundPt.x, groundPt.z);
      hud.querySelector('#hud-coords').textContent = formatCoords(lat, lon, 5);
    }

    const pHits = raycaster.intersectObjects(plotLayer.pickables.filter((o) => o.visible), false);
    if (pHits.length) {
      const plot = pHits[0].object.userData.plot;
      plotLayer.setHovered(plot.id);
      zoneLayer.setHovered(null);
      zoneLayer.setHoveredParcel(null);
      canvas.style.cursor = 'pointer';
      const priceText = formatPlotPrice(plot);
      const specBits = [plot.developer, plot.bedrooms ? `${plot.bedrooms} bed` : null, plot.plotConfiguration || null].filter(Boolean).join(' · ');
      tooltip.hidden = false;
      tooltip.innerHTML = `<strong>${esc(plotDisplayLabel(plot))} · ${esc(houseTypeDisplayLabel(plot))}</strong><span>${esc(specBits)}</span><em class="tt-price">${esc(priceText)}</em>`;
      tooltip.style.transform = `translate3d(${ev.clientX + 14}px, ${ev.clientY + 14}px, 0)`;
      return;
    }

    plotLayer.setHovered(null);
    tooltip.hidden = true;

    const zHits = raycaster.intersectObjects(zoneLayer.pickables.filter((o) => o.visible), false);
    if (zHits.length) {
      const ud = zHits[0].object.userData;
      if (ud.parcel) {
        zoneLayer.setHoveredParcel(ud.parcel.id);
        zoneLayer.setHovered(null);
        tooltip.hidden = false;
        tooltip.innerHTML = `<strong>${esc(ud.parcel.name)}</strong><span>${esc(ud.parcel.developer)}</span><em class="tt-price">${esc(ud.parcel.priceRangeLabel || '')}</em>`;
        tooltip.style.transform = `translate3d(${ev.clientX + 14}px, ${ev.clientY + 14}px, 0)`;
      } else if (ud.zoneFeature) {
        zoneLayer.setHovered(ud.zoneFeature.properties.id);
        zoneLayer.setHoveredParcel(null);
      }
      canvas.style.cursor = 'pointer';
    } else {
      zoneLayer.setHovered(null);
      zoneLayer.setHoveredParcel(null);
      canvas.style.cursor = 'grab';
    }
  });

  canvas.addEventListener('pointerleave', () => {
    plotLayer.setHovered(null);
    zoneLayer.setHovered(null);
    zoneLayer.setHoveredParcel(null);
    tooltip.hidden = true;
  });

  canvas.addEventListener('pointerup', (ev) => {
    if (!downPos) return;
    const moved = Math.hypot(ev.clientX - downPos[0], ev.clientY - downPos[1]);
    downPos = null;
    if (moved > 6) return;

    setPointerFromEvent(ev);
    raycaster.setFromCamera(pointer, engine.getActiveCamera());

    const pHits = raycaster.intersectObjects(plotLayer.pickables.filter((o) => o.visible), false);
    if (pHits.length) {
      selectPlot(pHits[0].object.userData.plot, { fly: false });
      return;
    }
    const zHits = raycaster.intersectObjects(zoneLayer.pickables.filter((o) => o.visible), false);
    if (zHits.length) {
      const ud = zHits[0].object.userData;
      if (ud.parcel) selectParcel(ud.parcel, { fly: false });
      else if (ud.zoneFeature) selectZone(ud.zoneFeature, { fly: false });
    }
  });

  window.__wixams = {
    engine,
    goToView,
    setConceptualView,
    setCameraDim,
    setVisualMode,
    selectPlotById: (id) => {
      const p = plots.find((x) => x.id === id);
      if (p) selectPlot(p, { fly: true, close: true });
    },
    getStats: () => ({
      fps: engine.getFps(),
      drawCalls: engine.getDrawCalls(),
      plotCount: plots.length,
      selectedPlotId: state.selectedPlotId,
      mode: state.mode,
      conceptualView: state.conceptualView,
      cameraDim: state.cameraDim,
      activeSitePlans: sitePlanLayer.getVisibleIds(),
    }),
  };

  const compassRose = hud.querySelector('#compass-rose');
  const scaleLine = hud.querySelector('#scale-bar-line');
  const scaleLabel = hud.querySelector('#scale-bar-label');
  function updateHud(camera, controls) {
    const effDist = engine.getEffectiveViewDistance();
    compassRose.style.transform = `rotate(${cameraRig.getCompassDegrees().toFixed(1)}deg)`;
    // Update dynamic metric scale bar from camera frustum height
    const vh = Math.max(1, engine.renderer.domElement.clientHeight || window.innerHeight);
    let worldH;
    if (engine.getCameraMode() === '2d') {
      worldH = (engine.orthoCamera.top - engine.orthoCamera.bottom) / Math.max(0.1, engine.orthoCamera.zoom);
    } else {
      worldH = 2 * effDist * Math.tan(THREE.MathUtils.degToRad(engine.perspCamera.fov * 0.5));
    }
    const pxPerM = vh / Math.max(1, worldH);
    // Use a real 1/2/5 scale interval, never clamp line width independently.
    const unit = 10 ** Math.floor(Math.log10(100 / pxPerM));
    const bestM = [5, 2, 1].find(n => n * unit * pxPerM <= 120) * unit;
    const width = Math.round(bestM * pxPerM) + 'px';
    if (scaleLine.style.width !== width) scaleLine.style.width = width;
    const caption = Number(bestM.toPrecision(3)) + ' m';
    if (scaleLabel.textContent !== caption) scaleLabel.textContent = caption;
    plotLayer.updateLOD(effDist);
    if (gardenLayer) gardenLayer.updateLOD(effDist);
    if (buildingDetailsLayer) buildingDetailsLayer.updateLOD(effDist);
    labels.update(camera, controls, effDist);
  }

  renderLegend();
  applyFilters();
  suppressSyncHash = true;
  setVisualMode(state.mode);
  setConceptualView('future');
  suppressSyncHash = false;
  restoreFromHash();
  updateLocationNavigation();

  return { updateHud, selectPlot, selectParcel, selectZone, goToView };
}
