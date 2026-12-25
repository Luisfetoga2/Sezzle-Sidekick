// Recorded soundtrack and layered effects. Any sound that cannot be decoded falls back to the original synth.
import { E } from './gl.js';
const O = {}, clamp01 = x => Math.max(0, Math.min(1, x)), sm = (a, b, x) => { x = clamp01((x - a) / (b - a)); return x * x * (3 - 2 * x); };
let D, META, sprite = null, off = 0, spriteP = null, sfxBus = null, musBus = null, ambBus = null, cur = null; const bufs = new Map(), PAD = .25;
const STEMS = { op_sad: ['op_sad'], hope: ['hope'], shop: ['shop'], home: ['home_a', 'home_b', 'home_c'], park: ['park', 'park_hot'], cafe: ['cafe', 'cafe_hot'], delivery: ['delivery', 'delivery_hot'], trip: ['trip'] };
const bytes = s => { const b = atob(s), n = b.length, u = new Uint8Array(n); for (let i = 0; i < n; i++) u[i] = b.charCodeAt(i); return u.buffer; };
const decode = (a, key) => new Promise((ok, no) => { try { const p = a.decodeAudioData(bytes(D[key]), ok, no); if (p && p.catch) p.catch(no); } catch (e) { no(e); } });
const get = (a, key) => { let q = bufs.get(key); if (!q) { q = decode(a, key); bufs.set(key, q); q.catch(() => bufs.delete(key)); } return q; };
function keep(keys) { for (const k of [...bufs.keys()]) if (!keys.includes(k)) bufs.delete(k); } // decoded music is large, so only what plays stays
const sv = () => S.settings.soundVol == null ? 1 : S.settings.soundVol, mv = () => S.settings.musicVol == null ? 1 : S.settings.musicVol;
function bus() { const a = ac(); if (!a) return null; if (!sfxBus) { const c = a.createDynamicsCompressor(); c.threshold.value = -12; c.ratio.value = 5; c.attack.value = .004; c.release.value = .16; c.connect(a.destination); sfxBus = a.createGain(); sfxBus.connect(c); musBus = a.createGain(); musBus.gain.value = 0; musBus.connect(c); ambBus = a.createGain(); ambBus.connect(c); } return a; }
function warm() { if (sprite || spriteP) return; const a = bus(); if (!a) return; spriteP = decode(a, 'sfx').then(b => { const d = b.getChannelData(0), n = Math.min(d.length, b.sampleRate * .4 | 0); let i = 0; while (i < n && Math.abs(d[i]) < .16) i++; off = i < n ? i / b.sampleRate - .0535 : 0; sprite = b; }).catch(() => { }); }
// name, volume, pitch, delay → false when the caller should use the old synth
export function snd(name, vol = 1, rate = 1, delay = 0) {
  if (!S.settings.sound || APP_HIDDEN) return true; const m = META.sfx && META.sfx[name]; if (!m) return false; if (sv() <= .0001) return true; if (!sprite) { warm(); return false; } const a = bus(); if (!a) return false;
  const s = a.createBufferSource(), g = a.createGain(); s.buffer = sprite; s.playbackRate.value = rate; g.gain.value = vol * sv(); s.connect(g); g.connect(sfxBus); s.start(a.currentTime + delay, Math.max(0, m[0] + off), m[1]); return true;
}
const levels = (n, l, x) => n === 'home' ? [1, [0, .45, .85, .95, 1][l] ?? 1, [0, 0, .35, .8, 1][l] ?? 1] : [1, sm(.28, .75, x)];
const rate = (n, l, x) => n === 'home' ? [.93, .97, 1, 1.02, 1.04][l] || 1.04 : 1 + x * (n === 'delivery' ? .10 : .08);
function shape(t = .5) { if (!cur || !cur.g) return; const a = AC, now = a.currentTime, L = levels(cur.name, cur.lvl, MUSIC.intens); cur.g.forEach((g, i) => g.gain.setTargetAtTime(L[i] || 0, now, t)); cur.s.forEach(s => s.playbackRate.setTargetAtTime(rate(cur.name, cur.lvl, MUSIC.intens), now, t)); }
const vol = () => (MUSIC.duck ? .3 : 1) * .62 * mv();
function kill(c, fade) { if (!c) return; c.dead = true; if (!c.out) return; const now = AC.currentTime; c.out.gain.cancelScheduledValues(now); c.out.gain.setTargetAtTime(0, now, fade ? .22 : .05); c.s.forEach(s => { try { s.stop(now + (fade ? 1.4 : .3)); } catch (e) { } }); }
function playMusic(name, lvl) {
  if (name === 'op_hope') name = 'hope'; if (name === 'hope' && E.trip) name = 'trip'; lvl = lvl || 0; MUSIC.want = { name, lvl }; if (!S.settings.music || mv() <= 0) { stopMusic(true); return; } if (cur && cur.name === name) { MUSIC.timer = 1; if (cur.lvl !== lvl) { cur.lvl = lvl; shape(1.2); } return; }
  stopMusic(true); const a = bus(); if (!a || !STEMS[name]) return; const keys = STEMS[name].map(k => 'm_' + k), c = cur = { name, lvl, s: [], g: null }; MUSIC.name = name; MUSIC.lvl = lvl; MUSIC.timer = 1; MUSIC.intens = 0; keep(keys);
  Promise.all(keys.map(k => get(a, k))).then(B => { if (c.dead) return; c.out = a.createGain(); c.out.gain.value = 0; c.out.connect(musBus); musBus.gain.value = vol(); const L = levels(name, c.lvl, MUSIC.intens), t0 = a.currentTime + .06; c.g = B.map((b, i) => { const s = a.createBufferSource(), g = a.createGain(), len = META['m_' + STEMS[name][i]].L; s.buffer = b; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + len; s.playbackRate.value = rate(name, c.lvl, MUSIC.intens); g.gain.value = L[i] || 0; s.connect(g); g.connect(c.out); s.start(t0, PAD); c.s.push(s); return g; }); c.out.gain.setTargetAtTime(1, t0, .28); }).catch(() => { if (cur === c) { cur = null; restore(); O.musicPlay(name === 'trip' ? 'hope' : name, lvl); } });
}
function stopMusic(fade) { kill(cur, fade); cur = null; MUSIC.name = null; MUSIC.timer = null; }
function applyVol() { if (mv() <= 0) { stopMusic(true); return; } if (!cur && MUSIC.want) { playMusic(MUSIC.want.name, MUSIC.want.lvl); return; } if (musBus) musBus.gain.setTargetAtTime(vol(), AC.currentTime, .1); }
function restore() { for (const k of ['musicPlay', 'musicStop', 'musicApplyVol', 'musicDuck', 'musicIntensity']) window[k] = O[k]; MUSIC.timer = null; }
// quiet beds under the scenes
const amb = {}; let ambT = 0;
function bed() {
  const id = currentScreen, lv = homeMusicLevel(), on = S.settings.sound && !APP_HIDDEN && sv() > 0, w = {}; if (id === 'opening') w.rain = .55; else if (id === 'home') { if (lv < 2) w.rain = .20; else w.birds = .16; } else if (id === 'city') w.birds = .26; else if (id === 'game' && G) { if (G.wx === 'rain') w.rain = .5; else if (G.wx !== 'night') w.birds = G.type === 'park' ? .34 : .08; } else if (E.trip) { if (E.trip === 'lagoon') w.waves = .5; else { w.birds = E.dusk ? 0 : .3; w.fire = .30; } } else if (id === 'title') w.birds = .14;
  for (const k of ['rain', 'birds', 'waves', 'fire']) { const v = on ? (w[k] || 0) * sv() : 0, q = amb[k]; if (v > 0 && !q) { const a = AC; if (!a || a.state !== 'running' || !bus()) continue; const o = amb[k] = { v: 0 }; decode(a, 'a_' + k).then(b => { const s = a.createBufferSource(), g = a.createGain(); s.buffer = b; s.loop = true; s.loopStart = PAD; s.loopEnd = PAD + META['a_' + k].L; g.gain.value = 0; s.connect(g); g.connect(ambBus); s.start(0, PAD + Math.random() * 4); o.g = g; o.s = s; }).catch(() => { }); } else if (q && q.g && Math.abs(q.v - v) > .004) { q.v = v; q.g.gain.setTargetAtTime(v, AC.currentTime, .7); q.z = 0; } else if (q && q.g && v === 0) { q.z = (q.z || 0) + 1; if (q.z > 20) { q.s.stop(); delete amb[k]; } } }
}
export function tickAudio(dt) { ambT += dt; if (ambT > .3) { ambT = 0; bed(); } }
export function initAudio(d) {
  D = d.data; META = d.meta; if (!D || !D.sfx || !window.AudioContext && !window.webkitAudioContext) return; for (const k of ['musicPlay', 'musicStop', 'musicApplyVol', 'musicDuck', 'musicIntensity', 'sfx', 'petVoice', 'tone']) O[k] = window[k];
  const was = MUSIC.want; O.musicStop(false); window.musicPlay = playMusic; window.musicStop = stopMusic; window.musicApplyVol = applyVol; window.musicDuck = on => { MUSIC.duck = on; if (musBus) musBus.gain.setTargetAtTime(vol(), AC.currentTime, .15); }; let lx = 0; window.musicIntensity = x => { MUSIC.intens = clamp01(x || 0); if (Math.abs(MUSIC.intens - lx) > .02) { lx = MUSIC.intens; shape(.6); } };
  const J = () => 1 + (Math.random() - .5) * .05; window.sfx = n => { if (!S.settings.sound) return; const c = n === 'coin' ? 1 + Math.min(14, (G && G.running ? G.combo : CF && CF.run ? CF.combo : 0) || 0) * .016 : J(); if (!snd(n, 1, c)) O.sfx(n); };
  window.petVoice = sp => { if (!S.settings.sound) return; sp = sp || (S.pet && S.pet.species) || 'dog'; const alt = Math.random() < .42; if (sp === 'cat' && currentScreen === 'home' && Math.random() < .35) { if (snd('purr')) return; } if (!snd(alt && META.sfx[sp + '2'] ? sp + '2' : sp, 1, .97 + Math.random() * .07)) O.petVoice(sp); };
  window.tone = function (f, dur, type, v, delay, slide) { if (f === 660 && slide === 990 && S.settings.sound && snd('jump', 1, J())) return; O.tone.apply(this, arguments); };
  const wake = () => { warm(); if (MUSIC.want && !cur) playMusic(MUSIC.want.name, MUSIC.want.lvl); }; addEventListener('pointerdown', wake, { capture: true }); addEventListener('keydown', wake, { capture: true }); if (was) MUSIC.want = was;
}
export const audioState = () => ({ cur: cur && { n: cur.name, l: cur.lvl, playing: !!cur.g, g: cur.g && cur.g.map(g => +g.gain.value.toFixed(2)) }, sprite: !!sprite, off, amb: Object.keys(amb), bufs: [...bufs.keys()], ctx: AC && AC.state });
