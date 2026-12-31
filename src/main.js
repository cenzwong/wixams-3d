import { carriagewayHits } from '../docs/qa/geometry-audit-report.json';
import { markRoadConflicts } from './data/roadConflicts.js';
import { loadWixamsData } from './data/loader.js';
import { createWalk } from './scene/walk.js';
import { createEngine } from './scene/engine.js';
import { buildTownLayer } from './scene/townLayer.js';
import { buildGardenLayer } from './scene/gardenLayer.js';
import { buildZoneLayer } from './scene/zoneLayer.js';
import { buildPlotLayer } from './scene/plotLayer.js';
import { buildBuildingDetailsLayer } from './scene/buildingDetails.js';
import { buildSitePlanLayer } from './scene/sitePlanLayer.js';
import { createCameraRig } from './scene/cameraRig.js';
import { createLabelsOverlay } from './scene/labels.js';
import { mountSvgFallback } from './scene/svgFallback.js';
import { mountAppUI } from './ui/appUI.js';

const stage = document.getElementById('stage');
const loaderEl = document.getElementById('loader');
const loaderText = document.getElementById('loader-text');
const loaderBar = document.getElementById('loader-bar');

async function boot() {
  try {
    const data = await loadWixamsData((progress, label) => {
      loaderBar.style.width = `${Math.round(progress * 100)}%`;
      loaderText.textContent = `Loading ${label}…`;
    });

    loaderText.textContent = 'Building 3D town geometry…';

    const allPlots = markRoadConflicts([
      ...(data.plots?.plots || []),
      ...(data.developerPlans?.plots || []),
    ], carriagewayHits);
    const developerParcels = data.developerPlans?.parcels || [];
    const uiRoot = document.getElementById('ui-root');
    const forceSvgFallback = window.location.hash.includes('fallback=svg');

    if (forceSvgFallback) {
      mountSvgFallback(stage, uiRoot, { ...data, allPlots, developerParcels }, { reason: 'Forced 2D fallback' });
      loaderEl.classList.add('is-hidden');
      setTimeout(() => loaderEl.remove(), 350);
      return;
    }

    let uiRef = null;
    let cameraRig = null, walk;
    let engine;
    try {
      engine = createEngine(stage, {
        onTick(dt) {
          const street = walk?.tick(dt);
          if (street) return street;
          if (cameraRig) cameraRig.tick(dt);
        },
        onCameraMove(camera, controls) {
          if (uiRef) uiRef.updateHud(camera, controls);
        },
      });
    } catch (webglErr) {
      console.warn('WebGL unavailable, mounting interactive 2D SVG map fallback:', webglErr);
      mountSvgFallback(stage, uiRoot, { ...data, allPlots, developerParcels }, { reason: 'WebGL unavailable' });
      loaderEl.classList.add('is-hidden');
      setTimeout(() => loaderEl.remove(), 350);
      return;
    }

    cameraRig = createCameraRig(engine);

    const townLayer = buildTownLayer(data.context, { siteDetails: data.siteDetails });
    engine.scene.add(townLayer.group);

    const gardenLayer = buildGardenLayer(data.siteDetails);
    engine.scene.add(gardenLayer.group);

    const zoneLayer = buildZoneLayer(data.zones, developerParcels);
    engine.scene.add(zoneLayer.group);

    const sitePlanLayer = buildSitePlanLayer(data.sitePlanInventory, {
      maxAnisotropy: engine.renderer.capabilities.getMaxAnisotropy(),
    });
    engine.scene.add(sitePlanLayer.group);

    const plotLayer = buildPlotLayer(allPlots, { siteDetails: data.siteDetails });
    engine.scene.add(plotLayer.group);

    const buildingDetailsLayer = buildBuildingDetailsLayer(allPlots, {
      context: data.context,
      siteDetails: data.siteDetails,
    });
    engine.scene.add(buildingDetailsLayer.group);

    const labels = createLabelsOverlay(stage, {
      onSelect({ payload }) {
        if (!uiRef || !payload) return;
        if (payload.type === 'plot') uiRef.selectPlot(payload.plot, { fly: true, close: true });
        else if (payload.type === 'parcel') uiRef.selectParcel(payload.parcel, { fly: true });
        else if (payload.type === 'zone') uiRef.selectZone(payload.feature, { fly: true });
        else if (payload.type === 'view') uiRef.goToView(payload.viewId);
        else if (payload.type === 'street') cameraRig.flyTo({ target: [payload.x, 0, payload.z], offset: [55, 110, 120] });
      },
    });
    labels.populate({ zones: data.zones, plots: allPlots, context: data.context, parcels: developerParcels });

    walk = createWalk(engine, cameraRig, allPlots, data, [plotLayer, gardenLayer, buildingDetailsLayer]);
    uiRef = mountAppUI({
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
      data: { ...data, allPlots, developerParcels },
    });

    loaderEl.classList.add('is-hidden');
    setTimeout(() => loaderEl.remove(), 450);
  } catch (err) {
    console.error('Wixams 3D failed to initialize:', err);
    loaderText.textContent = `Error loading viewer: ${err.message}`;
    loaderText.style.color = '#9e3226';
    loaderBar.style.background = '#9e3226';
  }
}

boot();
