import * as THREE from 'three';
import {
  VISUAL_MODES,
  PLANNING_STYLES,
  CONSTRUCTION_STYLES,
  SALES_STYLES,
  getLegendForMode,
  getPlotStyleForMode,
  filterPlots,
  getHouseTypes,
  searchAll,
} from '../data/filters.js';
import { sceneToLatLon, formatCoords } from '../data/projection.js';
import { createDetailPanel } from './detailPanel.js';
import { createSourcesModal } from './sourcesModal.js';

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
 * Wires UI controls, search, filtering, overlays, raycast picking, hover tooltip,
 * compass, URL hash state, and in-app Norbury 3D House Viewer overlay.
 */
export function mountAppUI({
  engine,
  cameraRig,
  townLayer,
  zoneLayer,
  plotLayer,
  labels,
  data,
}) {
  const plots = data.plots?.plots || [];
  const zones = data.zones;
  const sourcesIndex = new Map((data.sources?.sources || []).map((s) => [s.id, s]));

  // Extract unique street anchors for search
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

  const state = {
    view: 'town',
    mode: 'natural',
    selectedPlotId: null,
    selectedZoneId: null,
    filters: { planning: 'all', construction: 'all', sales: 'all', houseType: 'all', parcel: 'all' },
    layers: { boundaries: true, proposed: true, authority: false, labels: true, masterplanRoads: true },
    sunHour: engine.getSunHour(),
  };

  // --- DOM Mount References ---
  const uiRoot = document.getElementById('ui-root');
  const canvas = engine.renderer.domElement;

  const sourcesModal = createSourcesModal(data.sources);

  // Header quick view buttons
  const header = document.createElement('header');
  header.className = 'topbar';
  header.innerHTML = `
    <div class="topbar__brand">
      <button type="button" class="icon-btn mobile-menu-btn" id="btn-toggle-sidebar" aria-label="Toggle explorer panel">☰</button>
      <div>
        <div class="topbar__eyebrow">BEDFORDSHIRE · 3D DIGITAL TWIN</div>
        <h1 class="topbar__title">Wixams <span>Explorer</span></h1>
      </div>
    </div>
    <nav class="topbar__views" aria-label="Quick views">
      <button type="button" class="view-pill is-active" data-view="town">Town View</button>
      <button type="button" class="view-pill" data-view="v2-willow-grove">Willow Grove</button>
      <button type="button" class="view-pill view-pill--hero" data-view="plot-476">Plot 476 ★</button>
    </nav>
    <div class="topbar__meta">
      <button type="button" class="btn-ghost" id="btn-open-sources">Sources &amp; Accuracy</button>
    </div>
  `;
  uiRoot.appendChild(header);

  // Left Explorer Sidebar
  const houseTypes = getHouseTypes(plots);
  const sidebar = document.createElement('aside');
  sidebar.className = 'sidebar';
  sidebar.id = 'sidebar';
  sidebar.setAttribute('aria-label', 'Explorer controls');
  sidebar.innerHTML = `
    <div class="search-wrap">
      <input type="search" id="search-input" placeholder="Search plot #, house type, zone…" autocomplete="off" />
      <div class="search-results" id="search-results" hidden></div>
    </div>

    <div class="panel-section">
      <div class="panel-label">Villages &amp; Developments</div>
      <div class="zone-group-label">Original Villages</div>
      <div class="nav-list">
        <button type="button" class="nav-item" data-view="v1-lakeview"><span>Lakeview</span><small>V1</small></button>
        <button type="button" class="nav-item" data-view="v2-willow-grove"><span>Willow Grove</span><small>V2 · 341 plots</small></button>
        <button type="button" class="nav-item" data-view="willow-grove-31"><span>↳ Parcel 3.1 (Barratt)</span><small>Norbury 476</small></button>
        <button type="button" class="nav-item" data-view="v3-cromwell-place"><span>Cromwell Place</span><small>V3</small></button>
        <button type="button" class="nav-item" data-view="v4-harrowden-green"><span>Harrowden Green</span><small>V4</small></button>
      </div>
      <div class="zone-group-label">Infrastructure &amp; Proposals</div>
      <div class="nav-list">
        <button type="button" class="nav-item" data-view="town-centre"><span>Town Centre</span><em class="tag-proposed">Proposed</em></button>
        <button type="button" class="nav-item" data-view="station-quarter"><span>Station Quarter</span><em class="tag-proposed">2030</em></button>
        <button type="button" class="nav-item" data-view="wider-proposals"><span>Wider Proposals</span><em class="tag-proposed">Unbuilt</em></button>
      </div>
    </div>

    <div class="panel-section">
      <div class="panel-label">Visual Mode</div>
      <div class="segmented" id="mode-selector" role="group" aria-label="Visual overlay mode">
        ${VISUAL_MODES.map((m) => `<button type="button" data-mode="${m.id}" class="${m.id === 'natural' ? 'is-active' : ''}">${m.label}</button>`).join('')}
      </div>
      <div class="legend" id="legend"></div>
    </div>

    <div class="panel-section">
      <div class="panel-label-row">
        <span class="panel-label">Plot Filters</span>
        <button type="button" class="link-btn" id="btn-reset-filters">Reset</button>
      </div>
      <div class="filter-grid">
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
        <label>
          <span>Sales</span>
          <select id="filter-sales">
            <option value="all">All statuses</option>
            ${Object.entries(SALES_STYLES).map(([k, v]) => `<option value="${k}">${esc(v.label)}</option>`).join('')}
          </select>
        </label>
        <label>
          <span>House Type</span>
          <select id="filter-house">
            <option value="all">All types</option>
            ${houseTypes.map((ht) => `<option value="${esc(ht)}">${esc(ht)}</option>`).join('')}
          </select>
        </label>
      </div>
      <div class="filter-count" id="filter-count"></div>
    </div>

    <div class="panel-section">
      <div class="panel-label">Layers &amp; Daylight</div>
      <div class="toggle-list">
        <label><input type="checkbox" id="lyr-boundaries" checked /> Village boundaries</label>
        <label><input type="checkbox" id="lyr-proposed" checked /> Proposed / unbuilt zones</label>
        <label><input type="checkbox" id="lyr-masterplan-roads" checked /> Masterplan &amp; developer roads</label>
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
    </div>

    <div class="sidebar-footer">
      <button type="button" class="btn-secondary btn-block mobile-sources-btn" id="btn-open-sources-m">Sources &amp; Accuracy</button>
      <div class="attribution">
        © <a href="https://www.openstreetmap.org/copyright/en" target="_blank" rel="noopener">OpenStreetMap</a> (ODbL) · Snapshot 2026-12-22
      </div>
    </div>
  `;
  uiRoot.appendChild(sidebar);

  // Bottom-Right HUD: Compass, Reset, Coord Readout
  const hud = document.createElement('div');
  hud.className = 'hud-br';
  hud.innerHTML = `
    <div class="hud-coords" id="hud-coords">52.08530°N, 0.47180°W</div>
    <div class="hud-buttons">
      <button type="button" class="hud-btn" id="btn-reset-view" title="Reset camera to Town View">↺ Reset</button>
      <button type="button" class="compass-btn" id="btn-compass" title="Align North up" aria-label="Compass — click to face North">
        <span class="compass-rose" id="compass-rose"><b>N</b><i></i></span>
      </button>
    </div>
  `;
  uiRoot.appendChild(hud);

  // Hover Tooltip
  const tooltip = document.createElement('div');
  tooltip.className = 'hover-tooltip';
  tooltip.hidden = true;
  uiRoot.appendChild(tooltip);

  // In-App Norbury 3D House Viewer Overlay (keeps Wixams WebGL mounted underneath!)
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

  const detailPanel = createDetailPanel(uiRoot, {
    sourcesIndex,
    onClose: () => {
      state.selectedPlotId = null;
      state.selectedZoneId = null;
      plotLayer.setSelected(null);
      zoneLayer.setSelected(null);
      detailPanel.hide();
      syncHash();
    },
    onFocusPlot: (plot) => cameraRig.focusPlot(plot, { close: true }),
    onOpenNorbury: (plot) => openNorburyViewer(plot),
  });

  function openNorburyViewer(plot) {
    const url = plot?.detailViewerUrl || 'https://cenzwong.github.io/web/norbury/';
    const frame = norburyOverlay.querySelector('#norbury-frame');
    if (frame.getAttribute('src') !== url) {
      frame.setAttribute('src', url);
    }
    norburyOverlay.querySelector('#norbury-standalone').setAttribute('href', url);
    norburyOverlay.hidden = false;
  }

  norburyOverlay.querySelector('#btn-back-wixams').onclick = () => {
    norburyOverlay.hidden = true;
  };

  // --- State Sync & Legend ---
  function renderLegend() {
    const legEl = sidebar.querySelector('#legend');
    const items = getLegendForMode(state.mode);
    legEl.innerHTML = items
      .map(
        (it) => `
        <div class="legend-item">
          <span class="legend-swatch ${it.dashed ? 'is-dashed' : ''}" style="--sw:${it.color}"></span>
          <span>${esc(it.label)}</span>
        </div>`
      )
      .join('');
  }

  function applyFilters() {
    const matched = filterPlots(plots, state.filters);
    const idSet = new Set(matched.map((p) => p.id));
    plotLayer.setMatchedIds(idSet);
    const countEl = sidebar.querySelector('#filter-count');
    countEl.textContent = `Showing ${matched.length} of ${plots.length} Willow Grove plots`;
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

  function setActiveViewPill(viewId) {
    header.querySelectorAll('.view-pill').forEach((b) => b.classList.toggle('is-active', b.dataset.view === viewId));
    sidebar.querySelectorAll('.nav-item').forEach((b) => b.classList.toggle('is-active', b.dataset.view === viewId));
  }

  function selectPlot(plot, { fly = true, close = false } = {}) {
    state.selectedPlotId = plot.id;
    state.selectedZoneId = null;
    if (plot.isHero) setActiveViewPill('plot-476');
    else setActiveViewPill('v2-willow-grove');
    plotLayer.setSelected(plot.id);
    zoneLayer.setSelected(null);
    detailPanel.showPlot(plot);
    if (fly) cameraRig.focusPlot(plot, { close });
    if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    syncHash();
  }

  function selectZone(feature, { fly = true } = {}) {
    state.selectedZoneId = feature.properties.id;
    state.selectedPlotId = null;
    plotLayer.setSelected(null);
    zoneLayer.setSelected(feature.properties.id);
    detailPanel.showZone(feature);
    if (fly) cameraRig.focusZone(feature);
    if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    syncHash();
  }

  function goToView(viewId) {
    state.view = viewId;
    setActiveViewPill(viewId);

    if (viewId === 'plot-476') {
      const hero = plots.find((p) => p.id === 'V2-BARRATT-476');
      if (hero) selectPlot(hero, { fly: true, close: true });
      return;
    }

    cameraRig.flyToPreset(viewId);
    const zoneFeature = (zones?.features || []).find((f) => f.properties.id === viewId);
    if (zoneFeature) {
      selectZone(zoneFeature, { fly: false });
    } else if (viewId === 'town') {
      state.selectedPlotId = null;
      state.selectedZoneId = null;
      plotLayer.setSelected(null);
      zoneLayer.setSelected(null);
      detailPanel.hide();
    }
    if (window.innerWidth <= 820) sidebar.classList.remove('is-open');
    syncHash();
  }

  function syncHash() {
    const params = new URLSearchParams();
    if (state.view && state.view !== 'town') params.set('view', state.view);
    if (state.mode && state.mode !== 'natural') params.set('mode', state.mode);
    if (state.selectedPlotId) params.set('plot', state.selectedPlotId);
    else if (state.selectedZoneId) params.set('zone', state.selectedZoneId);
    const hash = params.toString();
    const target = hash ? `#${hash}` : window.location.pathname;
    if (hash && window.location.hash !== `#${hash}`) {
      history.replaceState(null, '', target);
    } else if (!hash && window.location.hash) {
      history.replaceState(null, '', window.location.pathname);
    }
  }

  function restoreFromHash() {
    const raw = window.location.hash.replace(/^#/, '');
    if (!raw) return;
    const params = new URLSearchParams(raw);
    const mode = params.get('mode');
    if (mode && VISUAL_MODES.some((m) => m.id === mode)) setVisualMode(mode);
    const plotId = params.get('plot');
    const zoneId = params.get('zone');
    const view = params.get('view');
    if (plotId) {
      const p = plots.find((x) => x.id === plotId);
      if (p) {
        selectPlot(p, { fly: true, close: true });
        return;
      }
    }
    if (zoneId) {
      const z = (zones?.features || []).find((f) => f.properties.id === zoneId);
      if (z) {
        selectZone(z, { fly: true });
        return;
      }
    }
    if (view) goToView(view);
  }

  // --- Event Listeners ---
  header.querySelectorAll('[data-view]').forEach((b) => {
    b.addEventListener('click', () => goToView(b.dataset.view));
  });
  sidebar.querySelectorAll('[data-view]').forEach((b) => {
    b.addEventListener('click', () => goToView(b.dataset.view));
  });
  sidebar.querySelectorAll('#mode-selector button').forEach((b) => {
    b.addEventListener('click', () => setVisualMode(b.dataset.mode));
  });

  header.querySelector('#btn-toggle-sidebar').onclick = () => sidebar.classList.toggle('is-open');
  header.querySelector('#btn-open-sources').onclick = () => sourcesModal.open();
  sidebar.querySelector('#btn-open-sources-m').onclick = () => sourcesModal.open();
  hud.querySelector('#btn-reset-view').onclick = () => goToView('town');
  hud.querySelector('#btn-compass').onclick = () => cameraRig.alignNorth();

  const filterBindings = [
    ['#filter-planning', 'planning'],
    ['#filter-construction', 'construction'],
    ['#filter-sales', 'sales'],
    ['#filter-house', 'houseType'],
  ];
  for (const [sel, key] of filterBindings) {
    sidebar.querySelector(sel).addEventListener('change', (ev) => {
      state.filters[key] = ev.target.value;
      applyFilters();
    });
  }
  sidebar.querySelector('#btn-reset-filters').onclick = () => {
    state.filters = { planning: 'all', construction: 'all', sales: 'all', houseType: 'all', parcel: 'all' };
    for (const [sel] of filterBindings) sidebar.querySelector(sel).value = 'all';
    applyFilters();
  };

  function updateLayers() {
    zoneLayer.setVisibility({
      boundaries: state.layers.boundaries,
      proposed: state.layers.proposed,
      authority: state.layers.authority,
    });
    townLayer.setMasterplanRoadsVisible(state.layers.masterplanRoads);
    labels.setVisible(state.layers.labels);
  }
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
    const hits = searchAll(q, plots, zones, streets);
    if (!hits.length) {
      searchResults.innerHTML = `<div class="search-empty">No matches for "${esc(q)}"</div>`;
      searchResults.hidden = false;
      return;
    }
    searchResults.innerHTML = hits
      .map(
        (h, i) => `
        <button type="button" class="search-hit" data-idx="${i}">
          <strong>${esc(h.label)}</strong>
          <span>${esc(h.sub)}</span>
        </button>`
      )
      .join('');
    searchResults.hidden = false;
    searchResults.querySelectorAll('.search-hit').forEach((btn) => {
      btn.addEventListener('click', () => {
        const hit = hits[Number(btn.dataset.idx)];
        searchResults.hidden = true;
        searchInput.value = hit.label;
        if (hit.type === 'plot') selectPlot(hit.item, { fly: true, close: true });
        else if (hit.type === 'zone') selectZone(hit.item, { fly: true });
        else if (hit.type === 'street') {
          cameraRig.flyTo({ target: [hit.item.x, 0, hit.item.z], offset: [55, 110, 120] });
        }
      });
    });
  }
  searchInput.addEventListener('input', runSearch);
  searchInput.addEventListener('focus', () => { if (searchInput.value.trim()) runSearch(); });
  document.addEventListener('click', (ev) => {
    if (!ev.target.closest('.search-wrap')) searchResults.hidden = true;
  });

  // --- Raycast Picking & Hover ---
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
    raycaster.setFromCamera(pointer, engine.camera);

    // Live ground lat/lon readout
    if (raycaster.ray.intersectPlane(groundPlane, groundPt)) {
      const { lat, lon } = sceneToLatLon(groundPt.x, groundPt.z);
      hud.querySelector('#hud-coords').textContent = formatCoords(lat, lon, 5);
    }

    // Hover plots first (higher specificity)
    const pHits = raycaster.intersectObjects(plotLayer.pickables, false);
    if (pHits.length) {
      const plot = pHits[0].object.userData.plot;
      plotLayer.setHovered(plot.id);
      zoneLayer.setHovered(null);
      canvas.style.cursor = 'pointer';
      const st = getPlotStyleForMode(plot, state.mode);
      tooltip.hidden = false;
      tooltip.innerHTML = `<strong>Plot ${esc(plot.plotNumber)} · ${esc(plot.houseType)}</strong><span>${st ? esc(st.label) : esc(plot.parcelName)}</span>`;
      tooltip.style.transform = `translate3d(${ev.clientX + 14}px, ${ev.clientY + 14}px, 0)`;
      return;
    }

    plotLayer.setHovered(null);
    tooltip.hidden = true;

    const zHits = raycaster.intersectObjects(zoneLayer.pickables, false);
    if (zHits.length) {
      const zFeature = zHits[0].object.userData.zoneFeature;
      zoneLayer.setHovered(zFeature.properties.id);
      canvas.style.cursor = 'pointer';
    } else {
      zoneLayer.setHovered(null);
      canvas.style.cursor = 'grab';
    }
  });

  canvas.addEventListener('pointerleave', () => {
    plotLayer.setHovered(null);
    zoneLayer.setHovered(null);
    tooltip.hidden = true;
  });

  canvas.addEventListener('pointerup', (ev) => {
    if (!downPos) return;
    const moved = Math.hypot(ev.clientX - downPos[0], ev.clientY - downPos[1]);
    downPos = null;
    if (moved > 6) return; // drag/orbit, not click

    setPointerFromEvent(ev);
    raycaster.setFromCamera(pointer, engine.camera);

    const pHits = raycaster.intersectObjects(plotLayer.pickables, false);
    if (pHits.length) {
      selectPlot(pHits[0].object.userData.plot, { fly: false });
      return;
    }
    const zHits = raycaster.intersectObjects(zoneLayer.pickables, false);
    if (zHits.length) {
      selectZone(zHits[0].object.userData.zoneFeature, { fly: false });
    }
  });

  // Expose light inspection handle for automated QA / debugging
  window.__wixams = {
    engine,
    goToView,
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
    }),
  };

  // Compass update hook called from engine loop
  const compassRose = hud.querySelector('#compass-rose');
  function updateHud(camera, controls) {
    compassRose.style.transform = `rotate(${cameraRig.getCompassDegrees().toFixed(1)}deg)`;
    plotLayer.updateLOD(camera.position.distanceTo(controls.target));
    labels.update(camera, controls);
  }

  // Initial state render
  renderLegend();
  applyFilters();
  updateLayers();
  restoreFromHash();

  return { updateHud, selectPlot, selectZone, goToView };
}
