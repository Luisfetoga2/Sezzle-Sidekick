// Connects the 3D sets to the unchanged game script: same flow, same rules, same buttons.
import { E, boot3D, go, run, step, resize, snap, rectOf, place, slotMaker } from './gl.js';
import { loadModels } from './assets.js';
import { flags } from './rig.js';
import { Title, Opening, Shelter, Home, City, Backdrop } from './scenes.js';
import { Park, Dash, Cafe } from './games.js';
import { Vignette, Plane, photo, postcard } from './trips.js';
import { slotHTML, img, kit, LOC, icon, cosArt, bestFriends, play, petStill } from './stills.js';
import { setupDifficulty } from './difficulty.js';
import { setupGuards } from './guards.js';
import { EARNED, loadExtras, setupExtras, openBond, trick, addBond, goal } from './extras.js';
import { setupMoments } from './moments.js';
import { setupDecor } from './decor.js';
import { initAudio, tickAudio, snd, audioState } from './audio.js';
const $ = q => document.querySelector(q), W = window, O = {}; let quiet = 0;
const wrapFn = (n, f) => { O[n] = W[n]; W[n] = f; };
let last = null; const X = {}, scene = (k, C, ...a) => X[k] || (X[k] = new C(...a));
DEFAULTS.homeStyle.rug = null; if (S.homeStyle.rug === undefined) { let r = null; try { r = (JSON.parse(lsGet(SAVE_KEY) || '{}').homeStyle || {}).rug || null; } catch (e) { } S.homeStyle.rug = r; } // the original save format has no rug slot
setupDifficulty();
loadExtras();
setupGuards();
const EXTRA = [ // new things to spend shifts on, all priced like the originals
  { id: 'flowers', name: 'Flower crown', price: 6, kind: 'pet' }, { id: 'partyhat', name: 'Party hat', price: 5, kind: 'pet' }, { id: 'shades', name: 'Sunny shades', price: 8, kind: 'pet' }, { id: 'cape', name: 'Hero cape', price: 10, kind: 'pet' }, { id: 'backpack', name: 'Tiny backpack', price: 12, kind: 'pet' },
  { id: 'wall_sky', name: 'Sky wall paint', price: 8, kind: 'wall' }, { id: 'wall_lavender', name: 'Lavender wall paint', price: 8, kind: 'wall' }, { id: 'wall_butter', name: 'Butter wall paint', price: 8, kind: 'wall' }, { id: 'floor_carpet', name: 'Peach carpet', price: 10, kind: 'floor' }, { id: 'floor_mint', name: 'Mint carpet', price: 10, kind: 'floor' },
  { id: 'chair_bean', name: 'Bean bag', price: 9, kind: 'furn', slot: 'chair' }, { id: 'table_tea', name: 'Low tea table', price: 9, kind: 'furn', slot: 'table' }, { id: 'lamp_moon', name: 'Moon lamp', price: 12, kind: 'furn', slot: 'lamp' }, { id: 'rug_rainbow', name: 'Rainbow rug', price: 9, kind: 'furn', slot: 'rug' }, { id: 'rug_paw', name: 'Paw print rug', price: 8, kind: 'furn', slot: 'rug' }, { id: 'bookshelf', name: 'Cozy bookshelf', price: 12, kind: 'room' }, { id: 'fishtank', name: 'Little fish tank', price: 12, kind: 'room' }];
function art() { // drawings become live models
  wrapFn('petSVG', (sp, size, cls, cos) => { if (quiet) return ''; size = size || 90; return slotHTML('pet', size, size, { sp, cls: cls || '', cos: cos ? S.pet.cosmetic : null, big: size > 140 }, 'pet ' + sp); });
  W.petArt = (size, cls) => W.petSVG(S.pet.species, size, cls, true); wrapFn('charSVG', (pose, size, mood) => quiet ? '' : slotHTML('man', size || 90, size || 90, { who: 'kid', pose: pose === 'sit' ? 'sitfloor' : 'stand', mood: mood || 'happy' })); wrapFn('ownerSVG', size => quiet ? '' : slotHTML('man', size || 76, size || 76, { who: 'owner', pose: 'stand', bust: 1 })); wrapFn('scooterSVG', size => quiet ? '' : slotHTML('scooter', size || 120, Math.round((size || 120) * .72)));
  wrapFn('kitArt', (k, sp) => quiet ? '' : img(kit(k, sp || S.pet.species || 'dog'), 84, 64)); wrapFn('tripPhotoSVG', (k, i, size) => frameImg(photo(TRIP_DESTS[k] ? k : 'trail', i), size || 86)); wrapFn('tripPostcardSVG', (k, size) => `<img class="s3i" src="${postcard(k)}" alt="" style="width:${size || 86}px;height:${size || 86}px">`);
  wrapFn('endSnapScene', () => `<img class="s3best" src="${bestFriends()}" alt="">`); wrapFn('petMoodIn', (sel, cls) => play($(sel), cls)); const lazy = (o, k, f) => { const was = o[k]; let c; Object.defineProperty(o, k, { get: () => c || (c = f() || was), configurable: true, enumerable: true }); };
  for (const k in LOC) if (LOC_ART[k]) lazy(LOC_ART, k, () => `<img class="s3i loc3" src="${LOC[k]()}" alt="">`); for (const k in ITEM_ICONS) lazy(ITEM_ICONS, k, () => img(icon(k), 44, 44, 'itm')); [...EXTRA, ...EARNED].forEach(c => { if (!COS_LIST.some(x => x.id === c.id)) COS_LIST.push(c); }); COS_LIST.forEach(c => Object.defineProperty(c, 'art', { get: () => cosArt(c.id, S.pet.species), configurable: true })); Object.assign(DECOR_STYLE, { wall_sky: { c1: '#BBD9EC', c2: '#A3C6DD' }, wall_lavender: { c1: '#D3C5EF', c2: '#BEADE2' }, wall_butter: { c1: '#FBE3A0', c2: '#EFD080' }, floor_carpet: { f: '#F0CFC2' }, floor_mint: { f: '#BFE0CF' } }); COS_LIST.sort((a, b) => 0);
}
const frameImg = (u, s) => `<span class="s3photo" style="width:${s}px;height:${s}px"><img src="${u}" alt=""></span>`;
function flow() {
  wrapFn('showScreen', id => { O.showScreen(id); route(id); });
  wrapFn('renderHome', () => { quiet = 1; try { O.renderHome(); } finally { quiet = 0; } const H = scene('home', Home); H.sync(); clearInterval(wanderTimer); wanderTimer = setInterval(() => { if (currentScreen === 'home' && !homePetBusy) H.wander(); }, 4600); const on = (q, f) => { const e = $(q); if (e) e.addEventListener('click', f); }; on('#hs-toy', () => H.goToy()); on('#hs-bowl', () => H.goBowl()); on('#hs-bed', () => H.goBed()); on('#hs-pet', () => { if (H.sleep) H.wake(); H.pet.rig.lookAt(0, 0); }); });
  wrapFn('petMood', cls => { const H = X.home; if (H && H.pet && !/sleep/.test(cls || '')) H.mood(cls || ''); });
  wrapFn('startOpening', () => { quiet = 0; O.startOpening(); scene('opening', Opening).start(); });
  wrapFn('buildShop', () => { quiet = 1; try { O.buildShop(); } finally { quiet = 0; } }); wrapFn('enterShop', () => { scene('shop', Shelter).start(); quiet = 1; try { O.enterShop(); } finally { quiet = 0; } setTimeout(() => { quiet = 0; }, 0); clearInterval(shopReactTimer); shopReactTimer = setInterval(() => { if (currentScreen === 'shop' && !X.shop.pick) X.shop.wave(pick(PET_ORDER)); }, 3400); });
  W.adoptionScene = sp => { const cl = $('#shop-petclone'); cl.innerHTML = ''; cl.classList.remove('hidden'); $('#spot-' + sp).classList.add('away'); X.shop.adopt(sp); X.shop.layout(); setTimeout(() => petVoice(S.pet.species), 620); setTimeout(() => heartsAt(cl, 3), 1150); setTimeout(() => W.startOwnerDialog(), 1700); };
  wrapFn('startOwnerDialog', () => { X.shop.owner(); O.startOwnerDialog(); });
  wrapFn('showKitReveal', () => { O.showKitReveal(); setTimeout(() => play($('#kit-pet'), 'cel'), 350 + 5 * 240 + 250); });
  wrapFn('renderCity', () => { O.renderCity(); scene('city', City).sync(); }); wrapFn('renderTitle', () => { $('#ti-scene').innerHTML = ''; quiet = 1; try { O.renderTitle(); } finally { quiet = 0; } });
  for (const [n, k, C] of [['startPark', 'park', Park], ['startDelivery', 'dash', Dash]]) wrapFn(n, function () { O[n].apply(this, arguments); if (G && currentScreen === 'game' && !G.s3) { G.s3 = 1; const s = scene(k, C); s.start(); go(s); } });
  W.parkDraw = W.delDraw = () => { }; wrapFn('startCafe', function () { O.startCafe.apply(this, arguments); if (CF && currentScreen === 'cafe' && !CF.s3) { CF.s3 = 1; const s = scene('cafe', Cafe); s.start(); go(s); } });
  wrapFn('cfServe', k => { const hit = CF && CF.run && !CF.paused && cfNeededBy(k); O.cfServe(k); if (hit && X.cafe) { X.cafe.give(k); snd('cup', .8, .96 + Math.random() * .1); } }); W.cfHandOff = c => { sfx('whoosh'); setTimeout(() => { if (c.el) { c.el.remove(); c.el = null; } }, 500); };
  wrapFn('startPlane', k => { quiet = 1; try { O.startPlane(k); } finally { quiet = 0; } X.plane = new Plane(k); X.trip = null; E.trip = null; go(X.plane); snd('whoosh', .8, .6); });
  wrapFn('startTripVignette', k => { quiet = 1; E.trip = k; E.dusk = 0; musicPlay('trip'); try { O.startTripVignette(k); } finally { quiet = 0; } const v = X.trip = new Vignette(k); X.plane = null; go(v); let n = 0; $('#trip-act').addEventListener('click', () => { if ($('#trip-act').disabled && n < 4) { v.act(++n); snd('shutter', .9, 1, n === 4 ? 1.1 : .55); if (n === 2) snd('jump', .7, .9); if (n === 4) E.dusk = 1; } }); });
  wrapFn('tripFinale', k => { E.trip = null; O.tripFinale(k); X.trip = null; const b = scene('back', Backdrop); b.set('theend'); go(b); });
  $('#screen-city').addEventListener('click', e => { if (e.target.id === 'city-tap') { const a = $('#app').getBoundingClientRect(); sfx('tap'); X.city.tap(e.clientX - a.left, e.clientY - a.top); } });
}
function route(id) {
  if (id === 'shop' && id !== last) snd('bell', .9); if (id !== 'scooter') E.trip = null; last = id;
  const b = () => { const s = scene('back', Backdrop); s.set(id); return s; };
  const map = { title: () => scene('title', Title), opening: () => scene('opening', Opening), shop: () => scene('shop', Shelter), home: () => scene('home', Home), city: () => scene('city', City), game: () => null, cafe: () => null }; if (id === 'scooter' && (X.trip && $('#trip-scene') || X.plane && $('#plane-scene'))) return;
  const s = map[id] ? map[id]() : b(); if (s) go(s);
}
function start() {
  boot3D($('#app')); const D = W.__S3D; for (const k in D.models) { loadModels(Uint8Array.from(atob(D.models[k]), c => c.charCodeAt(0))); D.models[k] = null; }
  const tap = document.createElement('div'); tap.id = 'city-tap'; $('#screen-city').prepend(tap); E.tick = dt => { tickAudio(dt); flags.rm = !!S.settings.reducedMotion; }; flags.rm = !!S.settings.reducedMotion;
  document.body.classList.add('three'); art(); flow(); setupMoments(); setupExtras(() => X.home); setupDecor(() => X.home); initAudio(D.audio || {}); E.ready = true; W.renderTitle(); route(currentScreen); if (currentScreen === 'home') W.renderHome(); run(); const l = $('#s3load'); if (l) { l.classList.add('off'); setTimeout(() => l.remove(), 500); }
}
W.__3d = { E, X, step, go, snap, play, petStill, snd, audioState, openBond, trick, addBond, goal };
const ok = (() => { try { const c = document.createElement('canvas'); const g = c.getContext('webgl2'); if (!g) return false; const x = g.getExtension('WEBGL_lose_context'); if (x) x.loseContext(); return !/[?&]2d\b/.test(location.search); } catch (e) { return false; } })();
if (ok) requestAnimationFrame(() => setTimeout(() => { try { start(); } catch (e) { console.error('3D view unavailable, using the drawn version', e); document.body.classList.remove('three'); for (const k in O) W[k] = O[k]; const l = $('#s3load'); if (l) l.remove(); try { E.ready = false; E.cv && (E.cv.style.display = 'none'); renderTitle(); } catch (e2) { } } }, 30)); else { const l = $('#s3load'); if (l) l.remove(); }
