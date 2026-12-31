import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import SunCalc from 'suncalc';
import { ORIGIN_LAT, ORIGIN_LON } from '../data/projection.js';
import { RENDER_ORDER } from './layerStack.js';

/**
 * Creates the core Three.js renderer, scene, sky atmosphere, SunCalc lighting,
 * OrbitControls, 3D Perspective + 2D Orthographic camera switching, and render loop.
 */
export function createEngine(container, { onTick, onCameraMove } = {}) {
  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    powerPreference: 'high-performance',
    alpha: false,
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  const initW = container.clientWidth || window.innerWidth;
  const initH = container.clientHeight || window.innerHeight;
  renderer.setSize(initW, initH);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xedf1ea);
  const sceneFog = new THREE.Fog(0xedf1ea, 1650, 4800);
  scene.fog = sceneFog;

  const perspCamera = new THREE.PerspectiveCamera(44, initW / initH, 2.0, 6500);
  perspCamera.position.set(-100, 1420, 1480);

  const initHalfH = 880;
  const initAspect = initW / initH;
  const orthoCamera = new THREE.OrthographicCamera(
    -initHalfH * initAspect,
    initHalfH * initAspect,
    initHalfH,
    -initHalfH,
    1,
    6000
  );
  orthoCamera.position.set(-260, 1800, -40);
  orthoCamera.up.set(0, 0, -1); // North up in 2D
  orthoCamera.lookAt(-260, 0, -40);

  let cameraMode = '3d';
  let activeCamera = perspCamera;
  let saved3DOffset = new THREE.Vector3(160, 1420, 1520);

  const controls = new OrbitControls(perspCamera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.maxPolarAngle = Math.PI * 0.472;
  controls.minPolarAngle = 0.08;
  controls.minDistance = 24;
  controls.maxDistance = 3000;
  controls.screenSpacePanning = false;
  controls.target.set(-260, 0, -40);
  controls.update();

  // Lighting: soft semi-realistic architectural daylight driven by SunCalc
  const hemi = new THREE.HemisphereLight(0xfffaf2, 0xa8b39b, 1.3);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfff2d8, 2.0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.06;
  const sc = sun.shadow.camera;
  sc.near = 50;
  sc.far = 4200;
  sc.left = -1250;
  sc.right = 1250;
  sc.top = 1250;
  sc.bottom = -1250;
  sc.updateProjectionMatrix();
  scene.add(sun);
  scene.add(sun.target);

  const fill = new THREE.DirectionalLight(0xdce8f2, 0.42);
  fill.position.set(-700, 500, -600);
  scene.add(fill);

  // Subtle horizon gradient dome for architectural calm
  const skyGeo = new THREE.SphereGeometry(5200, 24, 16);
  const skyMat = new THREE.ShaderMaterial({
    side: THREE.BackSide,
    depthWrite: false,
    uniforms: {
      topColor: { value: new THREE.Color(0xc9dae6) },
      horizonColor: { value: new THREE.Color(0xf1f3ec) },
      bottomColor: { value: new THREE.Color(0xdfe3d6) },
    },
    vertexShader: `
      varying vec3 vWorldPos;
      void main() {
        vec4 wp = modelMatrix * vec4(position, 1.0);
        vWorldPos = wp.xyz;
        gl_Position = projectionMatrix * viewMatrix * wp;
      }
    `,
    fragmentShader: `
      uniform vec3 topColor;
      uniform vec3 horizonColor;
      uniform vec3 bottomColor;
      varying vec3 vWorldPos;
      void main() {
        float h = normalize(vWorldPos).y;
        vec3 col = h >= 0.0
          ? mix(horizonColor, topColor, pow(clamp(h, 0.0, 1.0), 0.55))
          : mix(horizonColor, bottomColor, pow(clamp(-h, 0.0, 1.0), 0.4));
        gl_FragColor = vec4(col, 1.0);
      }
    `,
  });
  const skyDome = new THREE.Mesh(skyGeo, skyMat);
  skyDome.renderOrder = RENDER_ORDER.skyDome;
  scene.add(skyDome);

  let sunHour = 13.5; // Default pleasant early-afternoon light on June 21
  const sunDate = new Date('2026-06-21T12:00:00Z');

  function setSunHour(hourFloat) {
    sunHour = Math.max(4, Math.min(22, hourFloat));
    const hrs = Math.floor(sunHour);
    const mins = Math.round((sunHour - hrs) * 60);
    // BST in June is UTC+1
    const d = new Date(Date.UTC(2026, 5, 21, hrs - 1, mins, 0));
    const pos = SunCalc.getPosition(d, ORIGIN_LAT, ORIGIN_LON);
    const alt = Math.max(0.08, pos.altitude);
    const dist = 1900;
    const sx = -dist * Math.cos(alt) * Math.sin(pos.azimuth);
    const sy = dist * Math.sin(alt);
    const sz = dist * Math.cos(alt) * Math.cos(pos.azimuth);
    sun.position.set(controls.target.x + sx, sy, controls.target.z + sz);
    sun.target.position.set(controls.target.x, 0, controls.target.z);

    const dayFactor = Math.min(1, Math.max(0, (pos.altitude - 0.02) / 0.45));
    sun.color.setHex(0xfff4de).lerp(new THREE.Color(0xffb878), (1 - dayFactor) * 0.72);
    sun.intensity = 0.65 + dayFactor * 1.45;
    hemi.intensity = 0.6 + dayFactor * 0.72;
    const bgHex = new THREE.Color(0xdbe3e4).lerp(new THREE.Color(0xedf1ea), dayFactor);
    scene.background.copy(bgHex);
    sceneFog.color.copy(bgHex);
    skyMat.uniforms.horizonColor.value.copy(bgHex);
    skyMat.uniforms.topColor.value.setHex(0x7d99b8).lerp(new THREE.Color(0xc2d6e4), dayFactor);
    return {
      altitudeDeg: (pos.altitude * 180) / Math.PI,
      azimuthDeg: ((pos.azimuth * 180) / Math.PI + 180 + 360) % 360,
      date: sunDate,
    };
  }

  function setCameraMode(mode) {
    const next = mode === '2d' ? '2d' : '3d';
    if (next === cameraMode) return cameraMode;
    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    const aspect = w / h;
    const fovTan = Math.tan(THREE.MathUtils.degToRad(perspCamera.fov * 0.5));

    if (next === '2d') {
      saved3DOffset = perspCamera.position.clone().sub(controls.target);
      if (saved3DOffset.lengthSq() < 1) saved3DOffset.set(160, 1420, 1520);
      const dist = saved3DOffset.length();
      const halfH = Math.max(25, Math.min(1800, dist * fovTan));
      orthoCamera.left = -halfH * aspect;
      orthoCamera.right = halfH * aspect;
      orthoCamera.top = halfH;
      orthoCamera.bottom = -halfH;
      orthoCamera.zoom = 1;
      orthoCamera.position.set(controls.target.x, 1800, controls.target.z);
      orthoCamera.up.set(0, 0, -1);
      orthoCamera.lookAt(controls.target.x, 0, controls.target.z);
      orthoCamera.updateProjectionMatrix();

      activeCamera = orthoCamera;
      cameraMode = '2d';
      controls.object = orthoCamera;
      // OrbitControls caches its original Y-up basis. Keep the map exactly
      // vertical even when damping is still active from a perspective orbit.
      controls.minPolarAngle = controls.maxPolarAngle = 0;
      sun.castShadow = false;
      controls.enableRotate = false;
      controls.screenSpacePanning = true;
      controls.minZoom = 0.25;
      controls.maxZoom = 18;
      scene.fog = null;
      skyDome.visible = false;
      controls.update();
    } else {
      const effHalfH = ((orthoCamera.top - orthoCamera.bottom) * 0.5) / Math.max(0.1, orthoCamera.zoom);
      const effDist = Math.max(40, Math.min(2600, effHalfH / fovTan));
      const dir = saved3DOffset.clone().normalize();
      perspCamera.aspect = aspect;
      perspCamera.updateProjectionMatrix();
      perspCamera.position.copy(controls.target).addScaledVector(dir, effDist);

      activeCamera = perspCamera;
      cameraMode = '3d';
      controls.object = perspCamera;
      controls.minPolarAngle = 0.08;
      controls.maxPolarAngle = Math.PI * 0.472;
      sun.castShadow = true;
      controls.enableRotate = true;
      controls.screenSpacePanning = false;
      scene.fog = sceneFog;
      skyDome.visible = true;
      controls.update();
    }
    return cameraMode;
  }

  function getEffectiveViewDistance() {
    if (cameraMode === '2d') {
      const effHalfH = ((orthoCamera.top - orthoCamera.bottom) * 0.5) / Math.max(0.1, orthoCamera.zoom);
      const fovTan = Math.tan(THREE.MathUtils.degToRad(perspCamera.fov * 0.5));
      return effHalfH / fovTan;
    }
    return perspCamera.position.distanceTo(controls.target);
  }

  // Keep shadow frustum fitted tightly to view span for crisp shadows at plot scale
  let shadowCenterX = 0;
  let shadowCenterZ = 0;
  let shadowHalf = 1200;
  function updateShadowBounds(street = false) {
    const targetHalf = street ? 70 : cameraMode === '2d'
      ? Math.min(1600, Math.max(110, (((orthoCamera.top - orthoCamera.bottom) * 0.5) / Math.max(0.1, orthoCamera.zoom)) * 1.4))
      : Math.min(1600, Math.max(110, perspCamera.position.distanceTo(controls.target) * 0.85));
    const dx = Math.abs(controls.target.x - shadowCenterX);
    const dz = Math.abs(controls.target.z - shadowCenterZ);
    if (Math.abs(targetHalf - shadowHalf) > shadowHalf * 0.25 || dx > shadowHalf * 0.35 || dz > shadowHalf * 0.35) {
      shadowHalf = targetHalf;
      shadowCenterX = controls.target.x;
      shadowCenterZ = controls.target.z;
      sun.shadow.camera.left = -shadowHalf;
      sun.shadow.camera.right = shadowHalf;
      sun.shadow.camera.top = shadowHalf;
      sun.shadow.camera.bottom = -shadowHalf;
      sun.shadow.camera.updateProjectionMatrix();
      setSunHour(sunHour);
    }
  }

  const PAN_LIMIT = { minX: -1550, maxX: 1450, minZ: -1550, maxZ: 1550 };
  function clampTarget() {
    const t = controls.target;
    const ox = t.x;
    const oz = t.z;
    t.x = Math.max(PAN_LIMIT.minX, Math.min(PAN_LIMIT.maxX, t.x));
    t.z = Math.max(PAN_LIMIT.minZ, Math.min(PAN_LIMIT.maxZ, t.z));
    if (t.x !== ox || t.z !== oz) {
      activeCamera.position.x += t.x - ox;
      activeCamera.position.z += t.z - oz;
    }
    t.y = 0;
    if (cameraMode === '2d') {
      orthoCamera.position.x = t.x;
      orthoCamera.position.z = t.z;
      orthoCamera.position.y = 1800;
      orthoCamera.lookAt(t);
    }
  }

  setSunHour(sunHour);

  function resize() {
    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    const aspect = w / h;
    perspCamera.aspect = aspect;
    perspCamera.updateProjectionMatrix();

    const curHalfH = (orthoCamera.top - orthoCamera.bottom) * 0.5;
    orthoCamera.left = -curHalfH * aspect;
    orthoCamera.right = curHalfH * aspect;
    orthoCamera.updateProjectionMatrix();
    renderer.setSize(w, h);
  }
  window.addEventListener('resize', resize);

  let rafId = 0;
  let lastTs = performance.now();
  let fpsSmooth = 60;
  let frameCount = 0;
  let disposed = false;

  function animate(ts) {
    if (disposed) return;
    rafId = requestAnimationFrame(animate);
    const dt = Math.min(0.1, (ts - lastTs) / 1000);
    lastTs = ts;
    if (dt > 0) fpsSmooth = fpsSmooth * 0.92 + (1 / dt) * 0.08;
    frameCount += 1;

    const street = onTick?.(dt, ts);
    if (street) {
      updateShadowBounds(true);
      renderer.render(scene, street);
      return;
    }
    controls.update();
    clampTarget();
    updateShadowBounds();

    if (onCameraMove) onCameraMove(activeCamera, controls);
    if (cameraMode === '3d') {
      const d = perspCamera.position.distanceTo(controls.target);
      const near = THREE.MathUtils.clamp(d * 0.012, 2.0, 18.0);
      if (Math.abs(near - perspCamera.near) > near * 0.15) {
        perspCamera.near = near;
        perspCamera.updateProjectionMatrix();
      }
    }
    renderer.render(scene, activeCamera);
  }
  rafId = requestAnimationFrame(animate);

  return {
    scene,
    get camera() { return activeCamera; },
    perspCamera,
    orthoCamera,
    controls,
    renderer,
    sun,
    setSunHour,
    getSunHour: () => sunHour,
    getCameraMode: () => cameraMode,
    getActiveCamera: () => activeCamera,
    getEffectiveViewDistance,
    setCameraMode,
    getFps: () => Math.round(fpsSmooth),
    getDrawCalls: () => renderer.info.render.calls,
    getFrameCount: () => frameCount,
    resize,
    dispose() {
      disposed = true;
      cancelAnimationFrame(rafId);
      window.removeEventListener('resize', resize);
      controls.dispose();
      renderer.dispose();
    },
  };
}
