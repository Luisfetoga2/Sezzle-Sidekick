// Decorate mode: drag furniture around the real room, turn it, and take a framed photo to keep or share.
import { THREE, flags, clamp } from './kit.js';
import { E, frame, ray, onPlane, capture, toPage } from './gl.js';
import { MOVABLE } from './room.js';
import { homeView } from './scenes.js';
import { BOUNDS, boxOf, boxes, overlap, reach } from './floor.js';
import { goal } from './extras.js';
import { snd } from './audio.js';
const $ = q => document.querySelector(q), W = window, O = {}, wrap = (n, f) => { O[n] = W[n]; W[n] = f; };
const FIXED = ['bowl', 'toy'], NAMES = { chair: 'Chair', table: 'Table', lamp: 'Lamp', bed: 'Bed', bowl: 'Bowls', toy: 'Toy', carrier: 'Carrier', scooter: 'Scooter', plant: 'Plant', big: 'Big plant', shelf: 'Bookshelf', tank: 'Fish tank', rug: 'Rug' };
const ROUND = ['bed', 'plant', 'big', 'lamp', 'toy', 'rug']; let disc, plate;
let home, H = null, sel = null, drag = null, mark = null, moved = false, start = null;
const round = v => Math.round(v * 1000) / 1000, tilt = a => Math.atan2(Math.sin(a), Math.cos(a));

function layer() {
  let l = $('#decor'); if (l) return l; l = document.createElement('div'); l.id = 'decor'; l.className = 'hidden'; l.innerHTML = '<div id="dc-pad"></div><p id="dc-hint" aria-live="polite"></p><div class="dcbar"><button class="btn" id="dc-turn">Turn</button><button class="btn" id="dc-reset">Reset</button><button class="btn primary" id="dc-done">Done</button></div>'; $('#screen-home').appendChild(l);
  const p = l.querySelector('#dc-pad'); p.addEventListener('pointerdown', down); p.addEventListener('pointermove', move); p.addEventListener('pointerup', up); p.addEventListener('pointercancel', up);
  l.querySelector('#dc-turn').addEventListener('click', turn); l.querySelector('#dc-reset').addEventListener('click', () => confirmDialog('Put everything back where it was at first?', 'Reset room', () => { S.layout = {}; save(); sfx('select'); H.R.arrange(S.layout); H.map = null; select(null); })); l.querySelector('#dc-done').addEventListener('click', () => { sfx('select'); leave(); }); return l;
}
const say = t => { $('#dc-hint').textContent = t; };
export function enter() {
  H = home(); if (!H || !H.pet || currentScreen !== 'home') return; layer().classList.remove('hidden'); document.body.classList.add('decor'); H.wake(); H.decor = true; H.pet.goal = null; H.busy = 0; homePetBusy = true; moved = false; sfx('tap'); coachClear();
  if (!mark) { disc = new THREE.CircleGeometry(.5, 40); plate = new THREE.PlaneGeometry(1, 1); mark = new THREE.Mesh(plate, new THREE.MeshBasicMaterial({ color: '#6C4CF5', transparent: true, opacity: .30, depthWrite: false, toneMapped: false })); mark.rotation.order = 'YXZ'; mark.renderOrder = 3; H.R.s.add(mark); } select(null);
}
export function leave() {
  if (!H || !H.decor) return; if (drag) up(); select(null); H.decor = false; homePetBusy = false; $('#decor').classList.add('hidden'); document.body.classList.remove('decor'); H.map = null; H.pinned = null; save(); if (moved) goal('decor'); if (currentScreen === 'home') coachQueue(true);
}
function select(s) { sel = s; const t = $('#dc-turn'); t.disabled = !s || FIXED.includes(s); say(s ? NAMES[s] + (FIXED.includes(s) ? ' · drag to move' : ' · drag to move, or turn it') : 'Drag anything on the floor to move it'); show(true); }
function show(ok) { if (!mark) return; const o = sel && H.R.items[sel]; mark.visible = !!o; if (!o) return; const b = boxOf(o, sel, o.position.x, o.position.z, o.rotation.y); mark.position.set(b.x, .034, b.z); mark.rotation.set(-Math.PI / 2, b.a, 0); mark.scale.set(b.w * 2 + .10, b.d * 2 + .10, 1); mark.geometry = ROUND.includes(sel) ? disc : plate; mark.material.color.set(ok ? '#6C4CF5' : '#E4574F'); }
const fits = s => { if (s === 'rug') return true; const o = H.R.items[s], me = boxOf(o, s, o.position.x, o.position.z, o.rotation.y, .84); return !boxes(H.R).some(b => b.slot !== s && overlap(me, b)); };
function keepIn(s) { const o = H.R.items[s], b = boxOf(o, s, o.position.x, o.position.z, o.rotation.y), r = reach(b); const z = clamp(b.z, BOUNDS[2] + r[1], BOUNDS[3] - r[1]), c = toPage(H.stage, [0, 0, z]).x, k = toPage(H.stage, [1, 0, z]).x - c, lo = Math.max(BOUNDS[0] + r[0], -c / k + r[0] * .8), hi = Math.min(BOUNDS[1] - r[0], (E.W - c) / k - r[0] * .8), x = lo > hi ? 0 : clamp(b.x, lo, hi); /* never off the edge of the screen */ H.R.move(s, o.position.x + x - b.x, o.position.z + z - b.z, o.rotation.y); }
function find(x, y) { // what is under the finger; the rug only when nothing stands on it
  const r = ray(H.stage, x, y); let best = null; for (const s of MOVABLE) { const o = H.R.items[s]; if (!o) continue; const h = r.intersectObject(o, true)[0]; if (h && (!best || (best.s === 'rug') || s !== 'rug' && h.distance < best.d)) if (!(best && s === 'rug')) best = { s, d: h.distance, p: h.point }; }
  if (best && best.s !== 'rug') return best; const g = onPlane(H.stage, x, y, [0, 1, 0], 0); let n = null, nd = .30; for (const s of MOVABLE) { const o = H.R.items[s]; if (!o || s === 'rug') continue; const d = Math.hypot(o.position.x - g.x, o.position.z - g.z); if (d < nd) { nd = d; n = { s, p: g.clone() }; } } return n || best; // small things are easy to miss, so near is good enough
}
const at = e => { const a = $('#app').getBoundingClientRect(); return [e.clientX - a.left, e.clientY - a.top]; };
function down(e) { e.preventDefault(); if (drag) return; const [x, y] = at(e), f = find(x, y); if (!f) { select(null); return; } try { e.currentTarget.setPointerCapture(e.pointerId); } catch (_) { } const o = H.R.items[f.s]; select(f.s); delete o.userData.pop; start = [o.position.x, o.position.z, o.rotation.y]; drag = { id: e.pointerId, y: f.p.y, dx: o.position.x - f.p.x, dz: o.position.z - f.p.z, x, py: y, on: false }; sfx('tap'); vib(8); }
function move(e) {
  if (!drag || e.pointerId !== drag.id) return; const [x, y] = at(e); if (!drag.on && Math.hypot(x - drag.x, y - drag.py) < 6) return; drag.on = true; const g = onPlane(H.stage, x, y, [0, 1, 0], drag.y), o = H.R.items[sel]; H.R.move(sel, g.x + drag.dx, g.z + drag.dz, o.rotation.y); keepIn(sel); const ok = fits(sel); show(ok); o.position.y = .05; o.userData.up = .05; say(ok ? NAMES[sel] : 'No room for it there');
}
function up() { if (!drag) return; const d = drag; drag = null; const o = H.R.items[sel]; if (!o) return; o.position.y = 0; o.userData.up = 0; if (d.on) drop(); }
function drop() {
  const o = H.R.items[sel]; if (!fits(sel)) { H.R.move(sel, ...start); say('No room there, so it went back'); snd('whoosh', .5, 1.2); show(true); return false; }
  S.layout[sel] = [round(o.position.x), round(o.position.z), round(tilt(o.rotation.y))]; start = [o.position.x, o.position.z, o.rotation.y]; moved = true; save(); H.map = null; say(NAMES[sel] + (FIXED.includes(sel) ? ' moved' : ' moved · turn it if you like')); sfx('pop'); vib(6); show(true); makeWay(); return true;
}
function makeWay() { const M = H.grid(), p = H.pet.pos; if (M.free(p.x, p.z, .10)) return; let best = null, bd = 9; for (let x = -1.7; x <= 1.7; x += .2) for (let z = -1.4; z <= 2.3; z += .2) if (M.free(x, z)) { const d = Math.hypot(x - p.x, z - p.z); if (d < bd) { bd = d; best = [x, z]; } } if (best) { H.pet.rest = 'idle'; H.pet.walk(best[0], best[1], { speed: 1.8, face: .1 }); H.pet.rig.play('react'); } } // the pet steps aside
function turn() {
  const o = sel && H.R.items[sel]; if (!o || FIXED.includes(sel)) return; const s = [o.position.x, o.position.z, o.rotation.y]; start = s;
  for (let i = 1; i < 8; i++) { H.R.move(sel, s[0], s[1], tilt(s[2] + i * Math.PI / 4)); keepIn(sel); if (fits(sel)) { drop(); return; } } H.R.move(sel, ...s); say('No room to turn it here'); sfx('buzz'); // skips angles that would bump into something
}

// ---- photo card
export function takePhoto() {
  H = home(); if (!H || !H.pet || currentScreen !== 'home') return; leave(); H.wake(); H.pet.goal = null; H.pet.home = H.pet.face = .12; H.pet.g.rotation.y = .12; H.pet.rest = 'sit'; H.pet.rig.pose({ mode: 'sit' }); H.pet.rig.lookAt(0, 0); H.busy = 2; snd('shutter', .9);
  const w = 1000, h = 1120, m = mark && mark.visible; if (m) mark.visible = false; H.shot = true; let pic; try { pic = capture(H.stage, w, h, r => { const v = homeView(r); v.w = 4.30; frame(H.stage, r, v); }); } finally { H.shot = false; H.layout(); }
  const c = document.createElement('canvas'); c.width = 1080; c.height = 1350; const g = c.getContext('2d'); g.fillStyle = '#FFFBF0'; g.fillRect(0, 0, 1080, 1350); g.save(); g.beginPath(); g.roundRect(40, 40, w, h, 26); g.clip(); g.drawImage(pic, 40, 40); g.restore();
  g.textAlign = 'center'; g.fillStyle = '#3A2757'; let fs = 76; const n = S.pet.name || 'My pet'; do { g.font = '600 ' + fs + 'px Fredoka, ui-rounded, sans-serif'; fs -= 4; } while (g.measureText(n).width > 940 && fs > 24); g.fillText(n, 540, 1254); g.font = '800 32px Nunito, sans-serif'; g.fillStyle = '#6C4CF5'; g.fillText('Sezzle Sidekick', 540, 1312);
  const url = c.toDataURL('image/jpeg', .92), file = 'sidekick-room.jpg', ov = openOverlay('ov-photo', 'Your room', '<img id="ph-img" src="' + url + '" alt="Photo of your room"><div class="phbtns"><button class="btn primary big hidden" id="ph-share">Share</button><a class="btn big" id="ph-save" href="' + url + '" download="' + file + '">Save photo</a></div><p class="finetext" style="margin:8px 0 0">You can also press and hold the picture to save it.</p>'); ov.classList.add('center'); goal('photo');
  let blob = null; const HOLD = 'Press and hold the picture to save it', host = window.claude && typeof window.claude.use === 'function' ? window.claude : null; let saver = null; if (host) Promise.resolve(host.use('downloads')).then(d => { saver = d; }).catch(() => { }); // on a claude.ai page only its own save dialog may write files
  $('#ph-save').addEventListener('click', e => { sfx('select'); if (!host) return; e.preventDefault(); if (!saver || !blob) { toast(HOLD, 2600); return; } saver.save({ filename: file, data: blob }).then(() => toast('Photo saved', 1800), x => { if (!x || x.code !== 'declined') toast(HOLD, 2600); }); });
  c.toBlob(b => { blob = b; const s = $('#ph-share'); if (!b || !s || !navigator.canShare) return; let f; try { f = new File([b], file, { type: 'image/jpeg' }); if (!navigator.canShare({ files: [f] })) return; } catch (e) { return; } s.classList.remove('hidden'); $('#ph-save').classList.remove('primary'); s.addEventListener('click', () => { sfx('tap'); navigator.share({ files: [f], title: 'Sezzle Sidekick' }).catch(x => { if (x && x.name !== 'AbortError') toast(HOLD, 2600); }); }); }, 'image/jpeg', .92);
}
export function setupDecor(getHome) {
  home = getHome; wrap('renderHome', () => { O.renderHome(); const d = $('#hb-decor'); if (d && !d.dataset.on) { d.dataset.on = 1; d.addEventListener('click', enter); $('#hb-photo').addEventListener('click', takePhoto); } });
  wrap('showScreen', id => { if (id !== 'home') leave(); O.showScreen(id); });
}
