import * as THREE from 'three';
import { LAYER_Y, RENDER_ORDER } from './layerStack.js';

function pointInQuadXZ(x, z, corners) {
  let inside = false;
  for (let i = 0, j = corners.length - 1; i < corners.length; j = i++) {
    const [xi, zi] = corners[i];
    const [xj, zj] = corners[j];
    if ((zi > z) !== (zj > z) && x < ((xj - xi) * (z - zi)) / ((zj - zi) || 1e-12) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

/**
 * Renders georeferenced source site-plan raster overlays and plan-extent frames
 * on a single deterministic plane (LAYER_Y.sitePlan) above roads/rings using
 * exact similarity-transformed cornersXZ ([TL, TR, BR, BL]). Defaults to
 * single-plan mode (multiMode = false) with all plans initially hidden so
 * overlapping transparent quads do not shimmer or sort ambiguously.
 */
export function buildSitePlanLayer(inventory, { maxAnisotropy = 4 } = {}) {
  const group = new THREE.Group();
  group.name = 'SitePlanOverlayLayer';
  group.visible = false;

  const framesGroup = new THREE.Group();
  framesGroup.name = 'SitePlanFrames';
  group.add(framesGroup);

  const quadsGroup = new THREE.Group();
  quadsGroup.name = 'SitePlanQuads';
  group.add(quadsGroup);

  const loader = new THREE.TextureLoader();
  const entries = new Map();
  const listeners = new Set();
  let layerVisible = false;
  let showFrames = true;
  let multiMode = false;
  let lastShownId = null;

  function emitChange() {
    const snap = getPlanStates();
    for (const cb of listeners) cb(snap);
  }

  function makeCornerQuadGeo(cornersXZ, y) {
    // cornersXZ order: [TL, TR, BR, BL]
    const [tl, tr, br, bl] = cornersXZ;
    const positions = new Float32Array([
      tl[0], y, tl[1],
      tr[0], y, tr[1],
      br[0], y, br[1],
      bl[0], y, bl[1],
    ]);
    // Image top (V=1) maps to TL/TR; bottom (V=0) maps to BL/BR
    const uvs = new Float32Array([
      0, 1,
      1, 1,
      1, 0,
      0, 0,
    ]);
    const indices = [0, 3, 2, 0, 2, 1];
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    geo.setAttribute('uv', new THREE.BufferAttribute(uvs, 2));
    geo.setIndex(indices);
    geo.computeVertexNormals();
    return geo;
  }

  function frameStyleForPlan(plan) {
    if (plan.coverageStatus === 'superseded') return { color: 0x8a7a9c, dashed: true };
    const al = plan.alignment || {};
    const fitOk = al.rmseM != null && al.rmseM <= 8;
    const checkOk = al.independentCheckRmseM == null || al.independentCheckRmseM <= 8;
    if (plan.coverageStatus === 'georeferenced_overlay' && fitOk && checkOk) {
      return { color: 0x23493f, dashed: false };
    }
    return { color: 0xc4832b, dashed: true };
  }

  // Draw wider masterplan underneath detailed parcel plans
  const orderedPlans = [...(inventory?.plans || [])].sort((a, b) => {
    const aWide = a.village === 'town-wide' ? 0 : 1;
    const bWide = b.village === 'town-wide' ? 0 : 1;
    return aWide - bWide;
  });

  orderedPlans.forEach((plan, idx) => {
    const corners = plan.alignment?.cornersXZ;
    if (!Array.isArray(corners) || corners.length !== 4) return;

    const hasLocalAsset = Boolean(plan.overlayAsset?.localPath);
    const quadGeo = makeCornerQuadGeo(corners, LAYER_Y.sitePlan);
    const mat = new THREE.MeshBasicMaterial({
      color: hasLocalAsset ? 0xd9e0d7 : 0xc4832b,
      transparent: true,
      opacity: hasLocalAsset ? 0.14 : 0.10,
      depthWrite: false,
      side: THREE.DoubleSide,
    });
    const mesh = new THREE.Mesh(quadGeo, mat);
    mesh.renderOrder = RENDER_ORDER.sitePlanBase + idx;
    mesh.name = `SitePlan_${plan.id}`;
    quadsGroup.add(mesh);

    // Extent border frame
    const fStyle = frameStyleForPlan(plan);
    const framePts = [...corners, corners[0]].map(([x, z]) => new THREE.Vector3(x, LAYER_Y.sitePlanFrame, z));
    const frameGeo = new THREE.BufferGeometry().setFromPoints(framePts);
    const frameMat = fStyle.dashed
      ? new THREE.LineDashedMaterial({
          color: fStyle.color,
          dashSize: plan.village === 'town-wide' ? 28 : 10,
          gapSize: plan.village === 'town-wide' ? 14 : 6,
          transparent: true,
          opacity: 0.9,
        })
      : new THREE.LineBasicMaterial({
          color: fStyle.color,
          transparent: true,
          opacity: 0.92,
        });
    const frame = new THREE.Line(frameGeo, frameMat);
    if (fStyle.dashed) frame.computeLineDistances();
    frame.renderOrder = RENDER_ORDER.sitePlanFrames;
    framesGroup.add(frame);

    const xs = corners.map((c) => c[0]);
    const zs = corners.map((c) => c[1]);
    const center = [
      (Math.min(...xs) + Math.max(...xs)) * 0.5,
      (Math.min(...zs) + Math.max(...zs)) * 0.5,
    ];
    const spanM = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...zs) - Math.min(...zs));

    // All plans start hidden; Source Plans view activates one nearest plan by default
    const defaultVisible = false;
    const defaultOpacity = plan.village === 'town-wide' ? 0.55 : 0.78;

    const entry = {
      plan,
      mesh,
      frame,
      corners,
      center,
      spanM,
      visible: defaultVisible,
      opacity: defaultOpacity,
      textureStatus: hasLocalAsset ? 'idle' : 'no_asset', // idle | loading | loaded | unavailable | no_asset
      texture: null,
      objectUrl: null,
    };
    mesh.visible = defaultVisible;
    frame.visible = defaultVisible && showFrames;
    entries.set(plan.id, entry);
  });

  function applyTextureToEntry(entry, tex, status = 'loaded') {
    if (entry.texture && entry.texture !== tex) entry.texture.dispose();
    tex.colorSpace = THREE.SRGBColorSpace;
    tex.anisotropy = maxAnisotropy;
    tex.needsUpdate = true;
    entry.texture = tex;
    entry.textureStatus = status;
    entry.mesh.material.map = tex;
    entry.mesh.material.color.setHex(0xffffff);
    entry.mesh.material.opacity = entry.opacity;
    entry.mesh.material.needsUpdate = true;
    emitChange();
  }

  function ensureLoaded(entry) {
    if (entry.textureStatus !== 'idle') return;
    const path = entry.plan.overlayAsset?.localPath;
    if (!path) {
      entry.textureStatus = 'no_asset';
      return;
    }
    entry.textureStatus = 'loading';
    emitChange();
    loader.load(
      path,
      (tex) => applyTextureToEntry(entry, tex, 'loaded'),
      undefined,
      () => {
        entry.textureStatus = 'unavailable';
        entry.mesh.material.map = null;
        entry.mesh.material.color.setHex(0xc4832b);
        entry.mesh.material.opacity = 0.14;
        entry.mesh.material.needsUpdate = true;
        emitChange();
      }
    );
  }

  function ensureVisibleLoaded() {
    if (!layerVisible) return;
    for (const entry of entries.values()) {
      if (entry.visible) ensureLoaded(entry);
    }
  }

  function hideAllExcept(keepId) {
    for (const [eid, e] of entries.entries()) {
      if (eid === keepId) continue;
      e.visible = false;
      e.mesh.visible = false;
      e.frame.visible = false;
    }
  }

  function setLayerVisible(vis) {
    layerVisible = Boolean(vis);
    group.visible = layerVisible;
    ensureVisibleLoaded();
    emitChange();
  }

  function setPlanVisible(id, vis) {
    const entry = entries.get(id);
    if (!entry) return;
    const next = Boolean(vis);
    if (next && !multiMode) {
      hideAllExcept(id);
    }
    entry.visible = next;
    entry.mesh.visible = next;
    entry.frame.visible = next && showFrames;
    if (next) {
      lastShownId = id;
      if (layerVisible) ensureLoaded(entry);
    }
    emitChange();
  }

  function setMultiMode(enabled) {
    multiMode = Boolean(enabled);
    if (!multiMode) {
      const visibleIds = getVisibleIds();
      if (visibleIds.length > 1) {
        const keep = lastShownId && entries.get(lastShownId)?.visible ? lastShownId : visibleIds[0];
        hideAllExcept(keep);
        lastShownId = keep;
      }
    }
    emitChange();
  }

  function getVisibleIds() {
    const out = [];
    for (const [id, e] of entries.entries()) {
      if (e.visible) out.push(id);
    }
    return out;
  }

  function showNearest(x, z, { village } = {}) {
    const candidates = [];
    for (const entry of entries.values()) {
      const p = entry.plan;
      if (
        p.coverageStatus === 'georeferenced_overlay'
        && p.village !== 'town-wide'
        && p.id !== 'v2-dwh-barratt-willow-grove-2024'
      ) {
        candidates.push(entry);
      }
    }
    if (!candidates.length) return null;

    const villageMatches = village ? candidates.filter((e) => e.plan.village === village) : [];
    const pool = villageMatches.length ? villageMatches : candidates;

    // Prefer a quad whose corners contain (x, z); among multiple, pick the smallest span
    const containing = pool
      .filter((e) => pointInQuadXZ(x, z, e.corners))
      .sort((a, b) => a.spanM - b.spanM);

    let chosen = containing[0];
    if (!chosen) {
      chosen = pool.reduce((best, cur) => {
        const dCur = Math.hypot(cur.center[0] - x, cur.center[1] - z);
        const dBest = Math.hypot(best.center[0] - x, best.center[1] - z);
        return dCur < dBest ? cur : best;
      });
    }
    setPlanVisible(chosen.plan.id, true);
    return chosen.plan.id;
  }

  function setPlanOpacity(id, value) {
    const entry = entries.get(id);
    if (!entry) return;
    const clamped = Math.max(0, Math.min(1, Number(value)));
    entry.opacity = clamped;
    if (entry.textureStatus === 'loaded') {
      entry.mesh.material.opacity = clamped;
    } else {
      entry.mesh.material.opacity = Math.min(0.28, clamped * 0.25);
    }
    emitChange();
  }

  function setShowFrames(vis) {
    showFrames = Boolean(vis);
    for (const entry of entries.values()) {
      entry.frame.visible = entry.visible && showFrames;
    }
    emitChange();
  }

  function loadLocalFileForPlan(id, file) {
    const entry = entries.get(id);
    if (!entry || !file) return Promise.reject(new Error('Plan entry not found'));
    if (entry.objectUrl) URL.revokeObjectURL(entry.objectUrl);
    const url = URL.createObjectURL(file);
    entry.objectUrl = url;
    entry.textureStatus = 'loading';
    emitChange();
    return new Promise((resolve, reject) => {
      loader.load(
        url,
        (tex) => {
          if (!entry.visible) {
            if (!multiMode) hideAllExcept(id);
            entry.visible = true;
            entry.mesh.visible = true;
            entry.frame.visible = showFrames;
            lastShownId = id;
          }
          applyTextureToEntry(entry, tex, 'loaded');
          resolve(tex);
        },
        undefined,
        (err) => {
          entry.textureStatus = 'unavailable';
          emitChange();
          reject(err);
        }
      );
    });
  }

  function getPlanStates() {
    const out = {};
    for (const [id, e] of entries.entries()) {
      out[id] = {
        visible: e.visible,
        opacity: e.opacity,
        textureStatus: e.textureStatus,
        hasCorners: true,
        hasLocalAsset: Boolean(e.plan.overlayAsset?.localPath),
      };
    }
    return out;
  }

  function focusPlanBounds(id) {
    const entry = entries.get(id);
    if (!entry) return null;
    return { center: entry.center, spanM: entry.spanM };
  }

  function onStateChange(cb) {
    listeners.add(cb);
    return () => listeners.delete(cb);
  }

  return {
    group,
    entries,
    setLayerVisible,
    setPlanVisible,
    setMultiMode,
    getVisibleIds,
    showNearest,
    setPlanOpacity,
    setShowFrames,
    loadLocalFileForPlan,
    getPlanStates,
    focusPlanBounds,
    onStateChange,
  };
}
