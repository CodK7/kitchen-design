// North Lantern · 3D viewer. Bundled by build_viewer.py (esbuild) into ../viewer.html with the GLB inlined.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { PointerLockControls } from 'three/examples/jsm/controls/PointerLockControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { RectAreaLightUniformsLib } from 'three/examples/jsm/lights/RectAreaLightUniformsLib.js';

performance.mark('kd-script');
const KD = JSON.parse(document.getElementById('kd-data').textContent);

// Two changes to how three.js shades the 30-odd lights, both leaving the picture the same pixel for pixel:
// 1. a light is skipped where its contribution is exactly zero (out of range, outside the spot cone, facing
//    away from the surface, behind a panel light): about a third less GPU work;
// 2. the point, spot and panel lights run in a real loop instead of being copied out once per light, so each
//    shader is a fraction of the size and compiles far faster (the old copies cost ~10 s at load on Windows).
// The loops keep three.js's own version wherever shadows or spot-light maps are in use (none are, here).
{
  const call = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
  const rcall = 'RE_Direct_RectArea( rectAreaLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );';
  const guard = `#if defined( STANDARD ) && ! defined( USE_CLEARCOAT )
		if ( directLight.visible && dot( geometryNormal, directLight.direction ) > 0.0 ) ${call}
		#else
		${call}
		#endif`;
  const rguard = `if ( rectAreaLight.color != vec3( 0.0 ) && dot( cross( rectAreaLight.halfWidth, rectAreaLight.halfHeight ), geometryPosition - rectAreaLight.position ) <= 0.0 ) ${rcall}`;
  const plain = {
    point: `#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )
	for ( int i = 0; i < NUM_POINT_LIGHTS; i ++ ) {
		getPointLightInfo( pointLights[ i ], geometryPosition, directLight );
		${guard}
	}
#endif
`,
    spot: `#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )
	for ( int i = 0; i < NUM_SPOT_LIGHTS; i ++ ) {
		getSpotLightInfo( spotLights[ i ], geometryPosition, directLight );
		${guard}
	}
#endif
`,
    rect: `#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )
	for ( int i = 0; i < NUM_RECT_AREA_LIGHTS; i ++ ) {
		RectAreaLight rectAreaLight = rectAreaLights[ i ];
		${rguard}
	}
#endif
`,
  };
  const src = THREE.ShaderChunk.lights_fragment_begin;
  const at = (s) => src.indexOf(s);
  const iP = at('#if ( NUM_POINT_LIGHTS > 0 ) && defined( RE_Direct )'), iS = at('#if ( NUM_SPOT_LIGHTS > 0 ) && defined( RE_Direct )');
  const iD = at('#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )'), iR = at('#if ( NUM_RECT_AREA_LIGHTS > 0 ) && defined( RE_Direct_RectArea )');
  const iI = at('#if defined( RE_IndirectDiffuse )');
  const either = (orig, loop) => `#if defined( USE_SHADOWMAP ) || ( NUM_SPOT_LIGHT_MAPS > 0 )\n${orig.split(call).join(guard).split(rcall).join(rguard)}\n#else\n${loop}#endif\n`;
  if (iP > 0 && iP < iS && iS < iD && iD < iR && iR < iI && src.includes(call) && src.includes(rcall)) {
    THREE.ShaderChunk.lights_fragment_begin = src.slice(0, iP)
      + either(src.slice(iP, iS), plain.point) + either(src.slice(iS, iD), plain.spot)
      + src.slice(iD, iR).split(call).join(guard)
      + either(src.slice(iR, iI), plain.rect) + src.slice(iI);
  }
}
// kitchen frame (d along the window wall, w out from it, z up) -> glTF (x, y up, z)
const P = (d, w, z) => new THREE.Vector3(1.92 - d, z, 6.37 - w);
const EYE = 1.60;

const $ = (s) => document.querySelector(s);

// ---------------------------------------------------------------------------------------------
// language: English / Arabic. Static labels carry their Arabic in data-ar (and data-ar-label for aria-label);
// the scene notes and hints below are switched here. The choice is remembered when the browser allows it.
let LANG = document.documentElement.lang === 'ar' ? 'ar' : 'en';
let uiReady = false;   // the hint and scene note exist once start() has set the mode and scene
const tr = (en, ar) => (LANG === 'ar' ? ar : en);
const TITLE = { en: 'North Lantern · 3D viewer', ar: 'فانوس الشمال · عرض ثلاثي الأبعاد' };
function setLang(l, save) {
  LANG = l;
  const h = document.documentElement; h.lang = l; h.dir = l === 'ar' ? 'rtl' : 'ltr'; document.title = TITLE[l];
  document.querySelectorAll('[data-ar]').forEach((el) => {
    if (el.dataset.en === undefined) el.dataset.en = el.textContent;
    el.textContent = l === 'ar' ? el.dataset.ar : el.dataset.en;
  });
  document.querySelectorAll('[data-ar-label]').forEach((el) => {
    if (el.dataset.enLabel === undefined) el.dataset.enLabel = el.getAttribute('aria-label');
    el.setAttribute('aria-label', l === 'ar' ? el.dataset.arLabel : el.dataset.enLabel);
  });
  document.querySelectorAll('#lang button').forEach((b) => { const on = b.dataset.set === l; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); });
  if (uiReady) refreshTexts();
  setPanels(panelsOpen);
  if (save) { try { localStorage.setItem('kd-lang', l); } catch (e) { /* storage blocked */ } }
}
// one arrow tab at the screen edge shows or hides every panel together (title card, hint, control bar).
// Phones start with the panels hidden so the model is visible; larger screens start with them shown.
let panelsOpen = !window.matchMedia('(max-width: 720px)').matches;
function setPanels(open) {
  panelsOpen = open;
  document.body.classList.toggle('collapsed', !open);
  const b = $('#panels');
  b.setAttribute('aria-expanded', open);
  b.setAttribute('aria-label', open ? tr('Hide the panels', 'إخفاء القوائم') : tr('Show the panels', 'إظهار القوائم'));
  b.title = b.getAttribute('aria-label');
}
$('#panels').addEventListener('click', () => setPanels(!panelsOpen));
document.querySelectorAll('#lang button').forEach((b) => b.addEventListener('click', () => setLang(b.dataset.set, true)));
setLang(LANG, false);
const canvas = $('#c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.localClippingEnabled = true;
RectAreaLightUniformsLib.init();

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(60, 1, 0.05, 80);
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const orbit = new OrbitControls(camera, canvas);
orbit.enableDamping = true;
orbit.dampingFactor = 0.08;
orbit.maxPolarAngle = Math.PI * 0.495;
orbit.minDistance = 0.4;
orbit.maxDistance = 22;
const walk = new PointerLockControls(camera, canvas);

// ---------------------------------------------------------------------------------------------
// drawing on demand. Nothing is drawn while nothing changes. While the camera moves, frames are drawn at a
// lower resolution chosen from the measured frame time; when it stops, one full-quality frame is drawn.
const STEPS = [0.3, 0.36, 0.42, 0.5, 0.6, 0.7, 0.85, 1, 1.25, 1.5, 2];
let stillCap = 2;                  // lowered once if a full-quality frame is too slow on this machine
let stillDpr = Math.min(window.devicePixelRatio || 1, stillCap);
let motionIdx = STEPS.indexOf(1);
let dirty = true, stillPending = false, kicked = false, pointerDown = false;
let lastMotion = 0, prevTick = 0, prevTickMoved = false, lastAdjust = 0, calibMs = 0;
const invalidate = () => { dirty = true; };
const kick = () => { kicked = true; };
const topMotionIdx = () => { let i = 0; while (i + 1 < STEPS.length && STEPS[i + 1] <= stillDpr + 1e-6) i++; return i; };
function draw(ratio) {
  if (Math.abs(renderer.getPixelRatio() - ratio) > 1e-3) renderer.setPixelRatio(ratio);
  renderer.render(scene, camera);
}
const gaps = [];          // recent times between moving frames; the median ignores a one-off stall
function adapt(now) {   // keep moving frames near 30-45 fps; frame cost grows with the pixel count
  if (gaps.length < 5 || now - lastAdjust < 250) return;
  const med = [...gaps].sort((a, b) => a - b)[gaps.length >> 1];
  if (med > 40 && motionIdx > 0) {
    const want = STEPS[motionIdx] * Math.sqrt(30 / med), floor = Math.max(0, motionIdx - 2);
    do motionIdx--; while (motionIdx > floor && STEPS[motionIdx] > want);
  } else if (med < 21 && motionIdx < topMotionIdx()) motionIdx++;
  else return;
  lastAdjust = now; gaps.length = 0;
}
// the first few frames after loading are timed (full quality, the same picture) to pick the moving resolution
let calibTicks = 0;
const calibGaps = [], calibPx = new Uint8Array(4);
function fromCost(ms) {
  calibMs = ms;
  while (ms > 160 && stillDpr > 1) {   // a very dense screen on a weak GPU: keep the still frame under ~0.16 s
    const s = Math.max(1, STEPS[Math.max(0, STEPS.findIndex((v) => v >= stillDpr) - 1)]);
    ms *= (s / stillDpr) ** 2; stillDpr = stillCap = s; dirty = true;
  }
  const want = Math.max(0.5, stillDpr * Math.sqrt(26 / Math.max(ms, 1)));   // start no lower than half; the frame-time check can go lower
  motionIdx = 0;
  while (motionIdx < topMotionIdx() && STEPS[motionIdx + 1] <= want) motionIdx++;
}
orbit.addEventListener('start', () => { pointerDown = true; });
orbit.addEventListener('end', () => { pointerDown = false; });
walk.addEventListener('change', kick);

window.__kd = { renderer, scene, camera, THREE, stats: () => ({ stillDpr, motionDpr: STEPS[motionIdx], ratio: renderer.getPixelRatio(), calibMs: Math.round(calibMs) }) };   // for tools/viewer/perf.cjs

// ---------------------------------------------------------------------------------------------
// lights that do not come from the model: north windows, the hall's own light, ambient
const hemi = new THREE.HemisphereLight(0xe3eaee, 0xc9b38f, 0.5);
scene.add(hemi);
function rect(w, h, color, pos, look) {
  const l = new THREE.RectAreaLight(color, 0, w, h);
  l.position.copy(pos);
  l.lookAt(look);
  scene.add(l);
  return l;
}
const winBig = rect(1.50, 1.70, 0xe8eff5, P(3.46, 0.03, 1.85), P(3.46, 3, 1.85));
const winSlot = rect(1.20, 0.50, 0xe8eff5, P(6.325, 0.03, 1.25), P(6.325, 3, 1.25));
const hallGlow = rect(1.29, 2.30, 0xffe2bf, P(0.31, 4.905, 1.17), P(3, 4.905, 1.17));

// ---------------------------------------------------------------------------------------------
// state
let kitchen = null, shell = null;
const groups = {};          // scene-level key -> {mats: [], lights: [{light, full}]}
const shellMats = [];
const obstacles = [];       // plan boxes the walker cannot enter
const clip = new THREE.Plane(new THREE.Vector3(0, -1, 0), 1.25);
const LEVEL_KEYS = Object.keys(KD.levels.evening).sort((a, b) => b.length - a.length);
const groupOf = (name) => LEVEL_KEYS.find((k) => name.startsWith(k));
const G = (k) => (groups[k] ??= { mats: [], lights: [] });

const LS = 0.16;   // physical outputs -> viewer (no bounce light in a forward renderer, so direct light is kept modest)
function addLight(key, light, full) {
  light.userData.full = full * LS;
  G(key).lights.push(light);
  scene.add(light);
  if (light.target) scene.add(light.target);
}

function worldBox(o) { return new THREE.Box3().setFromObject(o); }

function buildLights() {
  const seen = new Set();
  kitchen.traverse((o) => {
    if (!o.isMesh || !o.name.startsWith('light_')) return;
    const key = groupOf(o.name);
    if (key) {
      const m = o.material.clone();
      m.userData.base = o.name.includes('pendant') ? 3.0 : 2.4;
      o.material = m;
      G(key).mats.push(m);
    }
  });
  const node = (n) => kitchen.getObjectByName(n);
  const lm2cd = (lm) => lm / (4 * Math.PI);
  kitchen.traverse((o) => {
    if (!o.isMesh || seen.has(o.name)) return;
    seen.add(o.name);
    const n = o.name;
    const b = worldBox(o), c = b.getCenter(new THREE.Vector3()), s = b.getSize(new THREE.Vector3());
    if (/^light_down_\d+$/.test(n)) {
      const l = new THREE.SpotLight(0xffd7a8, 0, 9, 0.62, 0.65, 2);
      l.position.set(c.x, b.min.y - 0.01, c.z);
      l.target.position.set(c.x, 0, c.z);
      addLight('light_down', l, 650 / (2 * Math.PI * (1 - Math.cos(0.62))));
    } else if (/^light_pendant_\d+_shade$/.test(n)) {
      const l = new THREE.PointLight(0xffc68a, 0, 7, 2);
      l.position.copy(c);
      addLight('light_pendant', l, lm2cd(400) * 1.6);
    } else if (n.startsWith('light_up_')) {
      const len = Math.max(s.x, s.z);
      const l = new THREE.PointLight(0xffd3a0, 0, 4, 2);
      l.position.set(c.x, b.max.y + 0.35, c.z);
      addLight('light_up', l, lm2cd(500 * len) * 1.4);
    } else if (n.startsWith('light_under_wallcab')) {      // the four strips under the wall cupboards (along x or z)
      const along = s.x >= s.z, len = along ? s.x : s.z;
      const l = rect(along ? len : 0.12, along ? 0.12 : len, 0xffe0b8, new THREE.Vector3(c.x, b.min.y - 0.01, c.z), new THREE.Vector3(c.x, 0, c.z));
      l.userData.full = 900 / (Math.PI * 0.12) * 0.25 * LS * 2;
      G('light_under_wallcab').lights.push(l);
    } else if (n === 'light_line_B4_diffuser') {
      const l = rect(0.12, s.z, 0xffe3c0, new THREE.Vector3(c.x, b.min.y - 0.01, c.z), new THREE.Vector3(c.x, 0, c.z));
      l.userData.full = 800 * s.z / (Math.PI * s.z * 0.12) * 0.25 * LS * 2;
      G('light_line_B4_diffuser').lights.push(l);
    } else if (n === 'light_hood_task') {
      const l = new THREE.SpotLight(0xffe2c0, 0, 3, 0.9, 0.7, 2);
      l.position.set(c.x, b.min.y - 0.01, c.z);
      l.target.position.set(c.x, 0, c.z);
      addLight('light_hood_task', l, 800 / (2 * Math.PI * (1 - Math.cos(0.9))));
    } else if (/^light_wallcab_.*_inside$/.test(n)) {
      const l = new THREE.PointLight(0xffd3a0, 0, 1.2, 2);
      l.position.set(c.x, c.y - 0.25, c.z);
      addLight('light_wallcab', l, lm2cd(300 * Math.max(s.x, 0.3)) * 2);
    } else if (n === 'light_painting_lens') {
      const l = new THREE.SpotLight(0xffd9b0, 0, 3, 0.75, 0.8, 2);
      l.position.copy(c);
      l.target.position.copy(P(...KD.painting_c));
      addLight('light_painting_lens', l, 350 / (2 * Math.PI * (1 - Math.cos(0.75))));
    } else if (/^light_shelf_hood_(left|right)_2$/.test(n)) {
      const l = new THREE.PointLight(0xffd3a0, 0, 2, 2);
      l.position.set(c.x, c.y - 0.15, c.z);
      addLight('light_shelf_hood', l, lm2cd(250 * 0.35 * 3) * 1.5);
    }
  });
}

const SCENES = {
  cooking: { bg: 0x2e3542, env: 0.30, hemi: 0.30, win: 1.2, hall: 3, exp: 1.0 },
  day: { bg: 0xdfe6ea, env: 0.55, hemi: 0.75, win: 11, hall: 2, exp: 1.0 },
  evening: { bg: 0x1d2635, env: 0.12, hemi: 0.12, win: 0, hall: 3, exp: 1.0 },
};
let sceneKind = 'evening';
function setScene(kind) {
  sceneKind = kind;
  const S = SCENES[kind], L = KD.levels[kind];
  scene.background = new THREE.Color(S.bg);
  scene.environmentIntensity = S.env;
  hemi.intensity = S.hemi;
  winBig.intensity = S.win; winSlot.intensity = S.win * 0.8;
  hallGlow.intensity = S.hall;
  renderer.toneMappingExposure = S.exp;
  for (const [k, g] of Object.entries(groups)) {
    const lv = L[k] ?? 0;
    for (const m of g.mats) m.emissiveIntensity = m.userData.base * lv;
    for (const l of g.lights) l.intensity = l.userData.full * lv;
  }
  document.querySelectorAll('[data-scene]').forEach((b) => b.classList.toggle('on', b.dataset.scene === kind));
  $('#scene-note').textContent = (LANG === 'ar' ? KD.scene_notes_ar : KD.scene_notes)[kind];
  invalidate();
}

let shellMode = 'cut';
function setShell(mode) {
  shellMode = mode;
  if (shell) shell.visible = mode !== 'off';
  for (const m of shellMats) { m.clippingPlanes = mode === 'cut' ? [clip] : []; m.needsUpdate = true; }
  document.querySelectorAll('[data-shell]').forEach((b) => b.classList.toggle('on', b.dataset.shell === mode));
  invalidate();
}

// ---------------------------------------------------------------------------------------------
// camera moves
let tween = null;
function flyTo(pos, target, fov = 60, ms = 900) {
  const p0 = camera.position.clone(), t0 = orbit.target.clone(), f0 = camera.fov, t = performance.now();
  tween = { p0, t0, f0, pos, target, fov, t, ms };
}
function view(name) {
  const v = KD.views[name];
  if (!v) return;
  setMode('orbit');
  setShell(v.cut ? 'cut' : 'full');
  flyTo(P(...v.pos), P(...v.target), v.fov);
  document.querySelectorAll('[data-view]').forEach((b) => b.classList.toggle('on', b.dataset.view === name));
  if (v.scene && v.scene !== sceneKind) setScene(v.scene);
}

let mode = 'orbit';
function hintText(m) {
  if (m === 'walk') {
    return matchMedia('(pointer: coarse)').matches
      ? tr('Drag to look · hold the arrows to walk', 'اسحب لتنظر حولك · اضغط على الأسهم مطوّلاً لتمشي')
      : tr('Click the room to look around · W A S D or arrows to walk · Esc to stop', 'انقر على الغرفة لتنظر حولك · W A S D أو الأسهم للمشي · Esc للتوقف');
  }
  return tr('Drag to orbit · right-drag to pan · scroll to zoom', 'اسحب للدوران · اسحب بالزر الأيمن للتحريك · مرّر العجلة للتقريب');
}
function refreshTexts() {
  $('#hint').textContent = hintText(mode);
  $('#scene-note').textContent = (LANG === 'ar' ? KD.scene_notes_ar : KD.scene_notes)[sceneKind];
}
function setMode(m, keep = false) {
  mode = m;
  document.querySelectorAll('[data-mode]').forEach((b) => b.classList.toggle('on', b.dataset.mode === m));
  orbit.enabled = m === 'orbit';
  $('#hint').textContent = hintText(m);
  $('#pad').hidden = !(m === 'walk' && matchMedia('(pointer: coarse)').matches);
  if (m === 'walk') {
    tween = null;
    if (shellMode === 'off') setShell('full');
    const pos = camera.position.clone();
    const inside = (p) => free(p.x, p.z);
    if (!inside(pos) || pos.y > 2.6) camera.position.copy(P(5.0, 4.75, EYE));
    camera.position.y = EYE;
    const dir = new THREE.Vector3(); camera.getWorldDirection(dir); dir.y = 0;
    if (dir.lengthSq() < 1e-4) dir.set(1, 0, 0);
    camera.lookAt(camera.position.clone().add(dir.normalize()));
    camera.fov = 66; camera.updateProjectionMatrix();
  } else if (!keep) {
    walk.unlock();
    const dir = new THREE.Vector3(); camera.getWorldDirection(dir);
    orbit.target.copy(camera.position).addScaledVector(dir, 2.2);
  }
  invalidate();
}

// walkable floor: the kitchen outline (minus the lobby corner), away from the furniture
function free(x, z) {
  const d = 1.92 - x, w = 6.37 - z, r = 0.22;
  if (d < r || d > 7.26 - r || w < r || w > 5.55 - r) return false;
  if (d > 5.25 - r && w > 4.02 - r) return false;
  for (const b of obstacles) if (x > b.min.x - r && x < b.max.x + r && z > b.min.z - r && z < b.max.z + r) return false;
  return true;
}

const keys = new Set();
addEventListener('keydown', (e) => { keys.add(e.code); });
addEventListener('keyup', (e) => keys.delete(e.code));
canvas.addEventListener('click', () => { if (mode === 'walk' && !matchMedia('(pointer: coarse)').matches) walk.lock(); });
// touch look + pad
let touchLook = null, padDir = 0;
canvas.addEventListener('pointerdown', (e) => { if (mode === 'walk' && e.pointerType !== 'mouse') touchLook = { x: e.clientX, y: e.clientY }; });
addEventListener('pointermove', (e) => {
  if (!touchLook) return;
  const dx = e.clientX - touchLook.x, dy = e.clientY - touchLook.y;
  touchLook = { x: e.clientX, y: e.clientY };
  const eul = new THREE.Euler(0, 0, 0, 'YXZ').setFromQuaternion(camera.quaternion);
  eul.y -= dx * 0.005; eul.x = Math.max(-1.2, Math.min(1.2, eul.x - dy * 0.005));
  camera.quaternion.setFromEuler(eul);
  kick();
});
addEventListener('pointerup', () => { touchLook = null; });
for (const [id, v] of [['#fwd', 1], ['#back', -1]]) {
  const b = $(id);
  b.addEventListener('pointerdown', (e) => { e.preventDefault(); padDir = v; });
  b.addEventListener('pointerup', () => { padDir = 0; });
  b.addEventListener('pointerleave', () => { padDir = 0; });
}

function stepWalk(dt) {
  let f = padDir, s = 0;
  if (keys.has('KeyW') || keys.has('ArrowUp')) f += 1;
  if (keys.has('KeyS') || keys.has('ArrowDown')) f -= 1;
  if (keys.has('KeyD') || keys.has('ArrowRight')) s += 1;
  if (keys.has('KeyA') || keys.has('ArrowLeft')) s -= 1;
  if (!f && !s) return false;
  const sp = (keys.has('ShiftLeft') || keys.has('ShiftRight') ? 2.4 : 1.3) * dt;
  const fwd = new THREE.Vector3(); camera.getWorldDirection(fwd); fwd.y = 0; fwd.normalize();
  const right = new THREE.Vector3().crossVectors(fwd, camera.up).normalize();
  const mv = fwd.multiplyScalar(f).add(right.multiplyScalar(s)).normalize().multiplyScalar(sp);
  const p = camera.position;
  if (free(p.x + mv.x, p.z + mv.z)) { p.x += mv.x; p.z += mv.z; }
  else if (free(p.x + mv.x, p.z)) p.x += mv.x;
  else if (free(p.x, p.z + mv.z)) p.z += mv.z;
  p.y = EYE;
  return true;
}

// ---------------------------------------------------------------------------------------------
function resize() {
  const w = innerWidth, h = innerHeight;
  stillDpr = Math.min(window.devicePixelRatio || 1, stillCap);
  if (motionIdx > topMotionIdx()) motionIdx = topMotionIdx();
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  invalidate();
}
addEventListener('resize', resize);

const clock = new THREE.Clock();
const lastQ = new THREE.Quaternion(), lastP = new THREE.Vector3();
function loop(now) {
  requestAnimationFrame(loop);
  const dt = Math.min(clock.getDelta(), 0.05);
  let moved = kicked; kicked = false;
  if (tween) {
    const k = Math.min(1, (performance.now() - tween.t) / tween.ms), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    camera.position.lerpVectors(tween.p0, tween.pos, e);
    orbit.target.lerpVectors(tween.t0, tween.target, e);
    camera.fov = tween.f0 + (tween.fov - tween.f0) * e;
    camera.updateProjectionMatrix();
    if (k >= 1) tween = null;
    moved = true;
  }
  if (mode === 'orbit') {
    orbit.dampingFactor = 1 - Math.pow(0.92, Math.min(dt, 0.1) * 60);   // the same glide in time at any frame rate
    if (orbit.update()) {
      moved = true;
      // the last of the damping drift (under ~0.02 degree a frame) is settled at once, so the sharp frame comes sooner
      if (!pointerDown && !tween) {
        const turn = 2 * Math.acos(Math.min(1, Math.abs(lastQ.dot(camera.quaternion))));
        const shift = lastP.distanceTo(camera.position) / Math.max(0.5, camera.position.distanceTo(orbit.target));
        if (turn + shift < 0.0004) { orbit.enableDamping = false; orbit.update(); orbit.enableDamping = true; moved = false; dirty = true; }
      }
    }
  } else if (stepWalk(dt)) moved = true;
  lastQ.copy(camera.quaternion); lastP.copy(camera.position);
  if (calibTicks > 0) {
    if (moved) calibTicks = 0;                       // the user is already moving: the frame-time check takes over
    else {
      const gl = renderer.getContext(), t = performance.now();
      draw(stillDpr);
      gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, calibPx);   // waits for the GPU, so the time is the frame's real cost
      if (calibTicks <= 3) calibGaps.push(performance.now() - t);
      if (--calibTicks === 0) fromCost(Math.min(...calibGaps));
      prevTickMoved = false; prevTick = now;
      return;
    }
  }
  if (moved) {
    if (prevTickMoved) { gaps.push(now - prevTick); if (gaps.length > 7) gaps.shift(); }
    adapt(now);
    draw(STEPS[motionIdx]);
    lastMotion = now; stillPending = true; dirty = false;
  } else if (dirty || (stillPending && now - lastMotion > 180)) {
    draw(stillDpr);
    dirty = false; stillPending = false;
  }
  prevTickMoved = moved; prevTick = now;
}

// ---------------------------------------------------------------------------------------------
document.querySelectorAll('[data-mode]').forEach((b) => b.addEventListener('click', () => setMode(b.dataset.mode)));
document.querySelectorAll('[data-scene]').forEach((b) => b.addEventListener('click', () => setScene(b.dataset.scene)));
document.querySelectorAll('[data-shell]').forEach((b) => b.addEventListener('click', () => setShell(b.dataset.shell)));
document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => view(b.dataset.view)));

function base64Bytes(s) {
  if (typeof Uint8Array.fromBase64 === 'function') return Uint8Array.fromBase64(s);
  const bin = atob(s), n = bin.length, u = new Uint8Array(n);
  for (let i = 0; i < n; i++) u[i] = bin.charCodeAt(i);
  return u;
}

async function start() {
  resize();
  const bin = base64Bytes(document.getElementById('kd-glb').textContent.trim());
  performance.mark('kd-decoded');
  const gltf = await new GLTFLoader().parseAsync(bin.buffer, '');
  performance.mark('kd-parsed');
  scene.add(gltf.scene);
  // the window glass: plain see-through glass instead of a refracting one, which made the GPU draw the room twice
  gltf.scene.traverse((o) => {
    if (!o.isMesh || !(o.material.transmission > 0)) return;
    const m = o.material, t = m.transmission;
    o.material = new THREE.MeshStandardMaterial({
      name: m.name, color: m.color, roughness: m.roughness, metalness: 0, side: m.side,
      transparent: true, opacity: 1 - t, depthWrite: false,
    });
    m.dispose();
  });
  shell = gltf.scene.getObjectByName('SHELL_base');
  kitchen = gltf.scene.getObjectByName('KITCHEN_design');
  shell.traverse((o) => {
    if (!o.isMesh) return;
    o.material = o.material.clone();
    o.material.side = THREE.DoubleSide;
    shellMats.push(o.material);
  });
  kitchen.traverse((o) => {
    if (o.isMesh && o.name.startsWith('finish_limewash')) { o.material = o.material.clone(); shellMats.push(o.material); }
  });
  kitchen.traverse((o) => {
    if (!o.isMesh) return;
    if (/^(base_|tall_|island_|bench_|fridge_|stool_\d+_seat)/.test(o.name)) {
      const b = worldBox(o);
      if (b.min.y < 1.0) obstacles.push(b);
    }
    if (o.material && o.material.transparent) o.material.depthWrite = false;
  });
  buildLights();
  setShell('cut');
  setScene('evening');
  const v = KD.views['oblique'];
  camera.position.copy(P(...v.pos)); orbit.target.copy(P(...v.target)); camera.fov = v.fov; camera.updateProjectionMatrix();
  document.querySelector('[data-view="oblique"]').classList.add('on');
  setMode('orbit', true);
  uiReady = true;
  performance.mark('kd-built');
  // compile the shaders in parallel (where the browser can) before the first frame, instead of one by one inside it;
  // the uncut shell too (most views use it), drawn once behind the loading screen so its first use does not stall
  if (renderer.compileAsync) await renderer.compileAsync(scene, camera);
  setShell('full');
  if (renderer.compileAsync) await renderer.compileAsync(scene, camera);
  performance.mark('kd-compiled');
  draw(stillDpr);
  setShell('cut');
  orbit.update();          // let the controls take in the starting camera, so the first tick is not seen as movement
  lastQ.copy(camera.quaternion); lastP.copy(camera.position);
  draw(stillDpr);
  dirty = false;
  performance.mark('kd-first-frame');
  $('#loading').classList.add('done');
  setTimeout(() => { calibTicks = 5; }, 700);   // after the loading screen has faded, so its fade is not timed too
  requestAnimationFrame(loop);
}
start().catch((e) => { $('#loading').textContent = tr('Could not open the model: ', 'تعذّر فتح النموذج: ') + e.message; console.error(e); });
