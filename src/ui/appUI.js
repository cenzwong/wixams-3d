Warning: truncated output (original token count: 17012)
Total output lines: 1484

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
          <select id="location-picker" aria-label="Go to village …12012 tokens truncated…etMasterplanRoadsVisible(state.layers.masterplanRoads);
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
