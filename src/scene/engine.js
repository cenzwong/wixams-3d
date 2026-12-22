import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import SunCalc from 'suncalc';
import { ORIGIN_LAT, ORIGIN_LON } from '../data/projection.js';

/**
 * Creates the core Three.js renderer, scene, sky atmosphere, SunCalc lighting,
 * OrbitControls, and animation loop.
 */
export function createEngine(container, { onTick, onCameraMove } = {}) {
  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    powerPreference: 'high-performance',
    alpha: false,
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setSize(container.clientWidth || window.innerWidth, container.clientHeight || window.innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0xedf1ea);
  scene.fog = new THREE.Fog(0xedf1ea, 1650, 4800);

  const camera = new THREE.PerspectiveCamera(
    44,
    (container.clientWidth || window.innerWidth) / (container.clientHeight || window.innerHeight),
    1.5,
    9000
  );
  camera.position.set(160, 1080, 1280);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.075;
  controls.maxPolarAngle = Math.PI * 0.472;
  controls.minPolarAngle = 0.08;
  controls.minDistance = 24;
  controls.maxDistance = 3000;
  controls.screenSpacePanning = false;
  controls.target.set(-170, 0, 20);
  camera.position.set(40, 1280, 1480);
  controls.update();

  // Lighting: soft semi-realistic architectural daylight driven by SunCalc
  const hemi = new THREE.HemisphereLight(0xfffaf2, 0xa8b39b, 1.3);
  scene.add(hemi);

  const sun = new THREE.DirectionalLight(0xfff2d8, 2.0);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 0.04;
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
    // SunCalc azimuth is from South clockwise; convert to Three.js (+X East, +Z South)
    const dist = 1900;
    const sx = -dist * Math.cos(alt) * Math.sin(pos.azimuth);
    const sy = dist * Math.sin(alt);
    const sz = dist * Math.cos(alt) * Math.cos(pos.azimuth);
    sun.position.set(controls.target.x + sx, sy, controls.target.z + sz);
    sun.target.position.set(controls.target.x, 0, controls.target.z);

    // Warm golden tint at low sun angles
    const dayFactor = Math.min(1, Math.max(0, (pos.altitude - 0.02) / 0.45));
    sun.color.setHex(0xfff4de).lerp(new THREE.Color(0xffb878), (1 - dayFactor) * 0.72);
    sun.intensity = 0.65 + dayFactor * 1.45;
    hemi.intensity = 0.6 + dayFactor * 0.72;
    const bgHex = new THREE.Color(0xdbe3e4).lerp(new THREE.Color(0xedf1ea), dayFactor);
    scene.background.copy(bgHex);
    scene.fog.color.copy(bgHex);
    skyMat.uniforms.horizonColor.value.copy(bgHex);
    skyMat.uniforms.topColor.value.setHex(0x7d99b8).lerp(new THREE.Color(0xc2d6e4), dayFactor);
    return {
      altitudeDeg: (pos.altitude * 180) / Math.PI,
      azimuthDeg: ((pos.azimuth * 180) / Math.PI + 180 + 360) % 360,
      date: sunDate,
    };
  }

  // Keep shadow frustum fitted tightly to camera distance for crisp shadows at plot scale
  let shadowCenterX = 0;
  let shadowCenterZ = 0;
  let shadowHalf = 1200;
  function updateShadowBounds() {
    const d = camera.position.distanceTo(controls.target);
    const targetHalf = Math.min(1600, Math.max(110, d * 0.85));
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

  // Clamp panning target within reasonable Wixams bounds
  const PAN_LIMIT = { minX: -1450, maxX: 1350, minZ: -1450, maxZ: 1450 };
  function clampTarget() {
    const t = controls.target;
    const ox = t.x;
    const oz = t.z;
    t.x = Math.max(PAN_LIMIT.minX, Math.min(PAN_LIMIT.maxX, t.x));
    t.z = Math.max(PAN_LIMIT.minZ, Math.min(PAN_LIMIT.maxZ, t.z));
    if (t.x !== ox || t.z !== oz) {
      camera.position.x += t.x - ox;
      camera.position.z += t.z - oz;
    }
    t.y = 0;
  }

  setSunHour(sunHour);

  function resize() {
    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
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
    if (dt > 0) {
      fpsSmooth = fpsSmooth * 0.92 + (1 / dt) * 0.08;
    }
    frameCount += 1;

    if (onTick) onTick(dt, ts);
    controls.update();
    clampTarget();
    updateShadowBounds();

    if (onCameraMove) onCameraMove(camera, controls);
    renderer.render(scene, camera);
  }
  rafId = requestAnimationFrame(animate);

  return {
    scene,
    camera,
    controls,
    renderer,
    sun,
    setSunHour,
    getSunHour: () => sunHour,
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
