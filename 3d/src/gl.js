// Frame loop, camera fitting to page elements, live 3D slots inside cards, and cached snapshots.
import * as THREE from 'three';
import { initRenderer, renderer, Stage, q } from './core.js';
import { U, mat, dress } from './mats.js';
import { flags } from './rig.js';
export const E = { scene: null, app: null, cv: null, W: 1, H: 1, dpr: 1, t: 0, cost: 16, level: 0, ready: false, manual: false };
export const V3 = (x, y, z) => new THREE.Vector3(x, y, z);
export const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), ease = t => t * t * (3 - 2 * t);
export const mixc = (a, b, t) => '#' + new THREE.Color().setStyle(a, THREE.LinearSRGBColorSpace).lerp(new THREE.Color().setStyle(b, THREE.LinearSRGBColorSpace), clamp(t, 0, 1)).getHexString(THREE.LinearSRGBColorSpace);
export const vis = el => el && el.isConnected && !el.classList.contains('hidden');
let fade = null, fctx = null, fadeT = 0;
export function boot3D(app) {
  E.app = app; const cv = E.cv = document.createElement('canvas'); cv.id = 'gl3d'; cv.setAttribute('aria-hidden', 'true'); app.prepend(cv);
  initRenderer(cv); fade = document.createElement('canvas'); fade.id = 'gl3dfade'; fade.setAttribute('aria-hidden', 'true'); cv.after(fade); fctx = fade.getContext('2d');
  const big = Math.min(screen.width, screen.height) > 700; E.maxDpr = big ? 2 : 2; resize(); addEventListener('resize', resize);
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); E.lost = true; }); cv.addEventListener('webglcontextrestored', () => { E.lost = false; });
}
export function resize() {
  const r = E.app.getBoundingClientRect(); E.W = Math.max(2, Math.round(r.width)); E.H = Math.max(2, Math.round(r.height));
  E.r = renderer; E.dpr = Math.min(devicePixelRatio || 1, E.maxDpr, [2, 1.6, 1.25, 1][E.level]); renderer.setPixelRatio(E.dpr); renderer.setSize(E.W, E.H, false); E.cv.style.width = E.W + 'px'; E.cv.style.height = E.H + 'px';
  fade.width = Math.round(E.W * Math.min(E.dpr, 1.5)); fade.height = Math.round(E.H * Math.min(E.dpr, 1.5)); if (E.scene && E.scene.layout) E.scene.layout();
}
export const rectOf = el => { const a = E.app.getBoundingClientRect(), r = el.getBoundingClientRect(); return { x: r.left - a.left, y: r.top - a.top, w: Math.max(1, r.width), h: Math.max(1, r.height) }; };
// Frame a w x h window (metres, measured at the target) inside a page rectangle; the canvas shows whatever lies around it too.
export function frame(st, rect, v) {
  const c = st.cam, d = Math.hypot(v.p[0] - v.t[0], v.p[1] - v.t[1], v.p[2] - v.t[2]), a = rect.w / rect.h, vs = Math.max(v.h || 0, (v.w || 0) / a); c.fov = 2 * Math.atan(vs / 2 / d) * 180 / Math.PI; c.aspect = a; c.near = v.near || .1; c.far = v.far || 140;
  c.position.set(...v.p); c.lookAt(...v.t); c.setViewOffset(rect.w, rect.h, -rect.x, -rect.y, E.W, E.H); c.updateProjectionMatrix(); c.updateMatrixWorld(); st.rect = rect;
}
const _v = new THREE.Vector3(), _r = new THREE.Raycaster(), _p = new THREE.Plane();
export function toPage(st, p) { _v.copy(p.isVector3 ? p : _v.set(...p)).project(st.cam); return { x: (_v.x + 1) / 2 * E.W, y: (1 - _v.y) / 2 * E.H, z: _v.z }; }
export function ray(st, x, y) { _r.setFromCamera({ x: x / E.W * 2 - 1, y: 1 - y / E.H * 2 }, st.cam); return _r; }
export function onPlane(st, x, y, n, d, out = new THREE.Vector3()) { _p.normal.set(...n); _p.constant = -d; return ray(st, x, y).ray.intersectPlane(_p, out) || out.set(0, 0, 0); }
const _b = new THREE.Box3(); // page rectangle covering an object
export function pageBox(st, ob) {
  _b.makeEmpty(); ob.updateWorldMatrix(true, true); ob.traverse(o => { if (o.isMesh && o.visible) { if (!o.geometry.boundingBox) o.geometry.computeBoundingBox(); const b = o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld); if (!b.isEmpty() && isFinite(b.min.x)) _b.union(b); } });
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (let i = 0; i < 8; i++) { const s = toPage(st, V3(i & 1 ? _b.max.x : _b.min.x, i & 2 ? _b.max.y : _b.min.y, i & 4 ? _b.max.z : _b.min.z)); x0 = Math.min(x0, s.x); x1 = Math.max(x1, s.x); y0 = Math.min(y0, s.y); y1 = Math.max(y1, s.y); } return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
}
export function place(el, box, host, pad = 0, min = 0) { // pin an html element over a page box, in host coordinates
  const h = rectOf(host); let { x, y, w, h: hh } = box; x -= pad; y -= pad; w += pad * 2; hh += pad * 2; if (w < min) { x -= (min - w) / 2; w = min; } if (hh < min) { y -= (min - hh) / 2; hh = min; }
  const s = el.style; s.left = (x - h.x) + 'px'; s.top = (y - h.y) + 'px'; s.width = w + 'px'; s.height = hh + 'px'; s.right = 'auto'; s.bottom = 'auto';
}
// ---- soft contact shadow, gradients, canvases as textures
let blobT = null;
let glowT; export function glow(hex, w, op = .75) { // soft additive light
  if (!glowT) { const c = document.createElement('canvas'); c.width = c.height = 96; const g = c.getContext('2d'), r = g.createRadialGradient(48, 48, 2, 48, 48, 47); r.addColorStop(0, 'rgba(255,255,255,.9)'); r.addColorStop(.35, 'rgba(255,255,255,.38)'); r.addColorStop(.7, 'rgba(255,255,255,.10)'); r.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = r; g.fillRect(0, 0, 96, 96); glowT = new THREE.CanvasTexture(c); }
  return new THREE.Mesh(new THREE.PlaneGeometry(w, w), new THREE.MeshBasicMaterial({ map: glowT, color: hex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false, opacity: op }));
}
export function blob(w = .6, d = w, k = .34) {
  if (!blobT) { const c = document.createElement('canvas'); c.width = c.height = 96; const g = c.getContext('2d'), r = g.createRadialGradient(48, 48, 4, 48, 48, 47); r.addColorStop(0, 'rgba(58,28,44,1)'); r.addColorStop(.45, 'rgba(58,28,44,.62)'); r.addColorStop(1, 'rgba(58,28,44,0)'); g.fillStyle = r; g.fillRect(0, 0, 96, 96); blobT = new THREE.CanvasTexture(c); blobT.colorSpace = THREE.SRGBColorSpace; }
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: blobT, transparent: true, depthWrite: false, opacity: k, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); m.rotation.x = -Math.PI / 2; m.scale.set(w, d, 1); m.position.y = .006; m.renderOrder = 1; m.userData.blob = true; return m;
}
export function sky(stops) { // full-screen vertical gradient that can be repainted
  const c = document.createElement('canvas'); c.width = 8; c.height = 256; const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.key = '';
  t.paint = s => { const k = s.join(); if (k === t.key) return; t.key = k; const l = g.createLinearGradient(0, 0, 0, 256); s.forEach((x, i) => l.addColorStop(i / (s.length - 1), x)); g.fillStyle = l; g.fillRect(0, 0, 8, 256); t.needsUpdate = true; }; t.paint(stops); return t;
}
export function canvasTex(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
export const panel = (tex, w, h, o = {}) => new THREE.Mesh(new THREE.PlaneGeometry(w, h), new (o.lit ? THREE.MeshStandardMaterial : THREE.MeshBasicMaterial)({ map: tex, transparent: !!o.alpha, toneMapped: !!o.lit, ...(o.lit ? { roughness: .8 } : {}) }));
export function ground(hex, w = 60, d = 60, o = {}) { const g = dress(new THREE.PlaneGeometry(w, d, 1, 1), hex), m = new THREE.Mesh(g, mat(o.mat || 'grass')); m.rotation.x = -Math.PI / 2; m.receiveShadow = true; return m; }
// ---- slots: small canvases inside the page, painted with the same renderer
const slots = new WeakMap(), makers = {}; export const slotMaker = (k, fn) => { makers[k] = fn; };
export const forget = cv => slots.delete(cv); export const slotOf = cv => slots.get(cv);
function shoot(st, w, h, ctx, cw, ch, bg) {
  const c = st.cam; c.aspect = w / h; if (c.view) c.clearViewOffset(); c.updateProjectionMatrix(); renderer.setScissorTest(true); renderer.setViewport(0, 0, w, h); renderer.setScissor(0, 0, w, h); renderer.setClearColor(0, 0); const keep = st.scene.background; if (bg) st.scene.background = bg; renderer.render(st.scene, c); st.scene.background = keep;
  const pw = Math.round(w * E.dpr), ph = Math.round(h * E.dpr); ctx.clearRect(0, 0, cw, ch); ctx.drawImage(E.cv, 0, E.cv.height - ph, pw, ph, 0, 0, cw, ch); renderer.setScissorTest(false);
}
let turn = 0;
function drawSlots(dt) {
  const list = E.app.querySelectorAll('canvas.s3'); if (!list.length) return; turn++; let n = 0; const A = E.app.getBoundingClientRect();
  list.forEach((cv, i) => {
    let s = slots.get(cv); if (s && s.still && s.done) return; const r = cv.getBoundingClientRect(); if (r.width < 4 || r.bottom < A.top || r.top > A.bottom || r.right < A.left || r.left > A.right) return; const p = cv.closest('.hidden,.screen:not(.active)'); if (p) return; if (cv.closest('.sheet:not(.open)')) return;
    if (!s) { try { s = makers[cv.dataset.s3](cv); } catch (e) { console.error(e); s = { still: 1, done: 1 }; } slots.set(cv, s); if (!s.stage) return; s.acc = 0; }
    s.acc += dt; if (s.done && (i + turn) % (list.length > 2 ? 3 : 2) && !E.manual) return; if (n++ > 3) return; const w = cv.offsetWidth || +cv.dataset.w, h = cv.offsetHeight || +cv.dataset.h, k = Math.min(E.dpr, 2), cw = Math.round(w * k), ch = Math.round(h * k); if (cv.width !== cw || cv.height !== ch) { cv.width = cw; cv.height = ch; }
    s.update && s.update(Math.min(s.acc, .1), w, h); s.acc = 0; shoot(s.stage, Math.min(w, E.W), Math.min(h, E.H), s.ctx || (s.ctx = cv.getContext('2d')), cw, ch, s.bg); s.done = true;
  });
}
const shots = {}; // cached stills, returned as data urls
export function snap(key, w, h, build, k = 2) {
  if (shots[key]) return shots[key]; const o = build(), st = o.stage || o, dp = E.dpr; if (E.dpr !== k) { E.dpr = k; renderer.setPixelRatio(k); renderer.setSize(Math.max(E.W, w), Math.max(E.H, h), false); }
  const c = document.createElement('canvas'); c.width = w * k; c.height = h * k; if (st.sun.castShadow) renderer.shadowMap.needsUpdate = true; shoot(st, w, h, c.getContext('2d'), c.width, c.height, o.bg); if (dp !== k) { E.dpr = dp; renderer.setPixelRatio(dp); } renderer.setSize(E.W, E.H, false);
  if (o.canvas) return c; return shots[key] = c.toDataURL(o.bg ? 'image/jpeg' : 'image/png', .9);
}
// one large picture of a full scene, for the photo card
export function capture(st, w, h, aim) {
  const W0 = E.W, H0 = E.H; renderer.setPixelRatio(1); renderer.setSize(w, h, false); E.W = w; E.H = h; const c = document.createElement('canvas'); c.width = w; c.height = h;
  try { aim({ x: 0, y: 0, w, h }); renderer.shadowMap.needsUpdate = true; renderer.setScissorTest(false); renderer.setViewport(0, 0, w, h); renderer.render(st.scene, st.cam); c.getContext('2d').drawImage(E.cv, 0, 0, w, h); } finally { E.W = W0; E.H = H0; resize(); } return c;
}
// ---- main loop
export function go(scene) {
  if (E.scene === scene) return; if (E.scene && E.drawn && !flags.rm) { fctx.clearRect(0, 0, fade.width, fade.height); try { paint(0); fctx.drawImage(E.cv, 0, 0, fade.width, fade.height); fade.style.opacity = 1; fadeT = 1; } catch (e) { } }
  if (E.scene && E.scene.leave) E.scene.leave(); E.scene = scene; if (scene) { scene.layout && scene.layout(); scene.enter && scene.enter(); }
}
function paint(dt) { const s = E.scene; if (!s) return; if (dt !== 0) s.update(dt); renderer.setViewport(0, 0, E.W, E.H); renderer.render(s.stage.scene, s.stage.cam); E.drawn = true; }
export function step(dt) {
  if (!E.ready || E.lost) return; E.t += dt; U.time.value = E.t; if (E.tick) E.tick(dt); drawSlots(dt);
  if (E.scene) paint(dt); else { renderer.setClearColor(0, 0); renderer.setViewport(0, 0, E.W, E.H); renderer.clear(); }
  if (fadeT > 0) { fadeT = Math.max(0, fadeT - dt * 3.2); fade.style.opacity = ease(fadeT); }
}
let last = 0, slow = 0, warm = 0;
export function run() {
  const f = now => { if (!E.manual) requestAnimationFrame(f); const dt = Math.min(.06, Math.max(0, (now - last) / 1000)); const raw = now - last; last = now; if (document.hidden) return; step(dt);
    if (raw < 200 && ++warm > 40) { E.cost = E.cost * .95 + raw * .05; slow = E.cost > 27 ? slow + 1 : Math.max(0, slow - 2); if (slow > 90 && E.level < 3) { E.level++; slow = 0; E.cost = 16; warm = 0; if (E.level > 1) { q.shadow = 1024; } resize(); } } }; requestAnimationFrame(f);
}
export { Stage, renderer, THREE, U };
