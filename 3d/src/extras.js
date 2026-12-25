// Reasons to come back: tips and prizes for playing well, daily goals, and a bond that teaches the pet tricks.
// Everything here pays in bond points or outfits. Cash tips only exist once the story's fixed-pay weeks are over.
import { takeShift } from './difficulty.js';
import { flags } from './rig.js';
const $ = q => document.querySelector(q), W = window, O = {}, wrap = (n, f) => { O[n] = W[n]; W[n] = f; };
const num = (v, d = 0) => typeof v === 'number' && isFinite(v) ? v : d, obj = v => v && typeof v === 'object' && !Array.isArray(v) ? v : {};
const pname = () => S.pet.name || 'your pet', Pname = () => S.pet.name || 'Your pet';
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);

export const EARNED = [ // outfits money cannot buy
  { id: 'medal', name: 'Champion medal', price: 0, kind: 'pet', earn: 'Reach level 5 in Park Fetch', job: 'park' },
  { id: 'couriercap', name: 'Courier cap', price: 0, kind: 'pet', earn: 'Reach level 5 in Delivery Dash', job: 'delivery' },
  { id: 'chefhat', name: 'Chef hat', price: 0, kind: 'pet', earn: 'Reach level 5 in Café Rush', job: 'cafe' },
  { id: 'wings', name: 'Little wings', price: 0, kind: 'pet', earn: 'Reach bond level 3', bond: 3 },
  { id: 'crown', name: 'Royal crown', price: 0, kind: 'pet', earn: 'Reach bond level 6', bond: 6 }];
export const TRICKS = [{ id: 'twirl', name: 'Twirl', bond: 2 }, { id: 'dance', name: 'Happy dance', bond: 4 }, { id: 'roll', name: 'Barrel roll', bond: 5 }, { id: 'flip', name: 'Backflip', bond: 7 }];
const STEPS = [0, 12, 30, 55, 85, 120, 160], TOP = STEPS.length, GOAL = 5, ALL = 5;
export const bondLevel = (b = S.bond) => { let l = 1; while (l < TOP && b >= STEPS[l]) l++; return l; };
const JOB = { park: 'Park Fetch', delivery: 'Delivery Dash', cafe: 'Café Rush' };

// ---- save data the original format does not know about
export function loadExtras() {
  Object.assign(DEFAULTS, { bond: 0, prizes: {}, daily: {}, layout: {}, rides: 0, weather: '' }); let raw = {}; try { raw = JSON.parse(lsGet(SAVE_KEY) || '{}') || {}; } catch (e) { }
  if (S.bond !== undefined) return; S.bond = Math.max(0, Math.round(num(raw.bond))); S.prizes = {}; for (const j in JOB) if (obj(raw.prizes)[j]) S.prizes[j] = true; S.rides = num(raw.rides); S.weather = typeof raw.weather === 'string' ? raw.weather : '';
  const d = obj(raw.daily); S.daily = Array.isArray(d.goals) && typeof d.day === 'string' ? { day: d.day, goals: d.goals.filter(g => g && POOL[g.id]).map(g => ({ id: g.id, n: num(g.n, 1), have: num(g.have), done: !!g.done })), all: !!d.all, care: obj(d.care) } : {};
  S.layout = {}; for (const [k, v] of Object.entries(obj(raw.layout))) if (Array.isArray(v) && v.length === 3 && v.every(x => typeof x === 'number' && isFinite(x))) S.layout[k] = v;
}

// ---- daily goals
const plural = (n, one, many) => n === 1 ? one : many;
const POOL = {
  fetch: { set: 0, n: 40, job: 'park', t: n => `Catch ${n} things at the park` }, orders: { set: 0, n: 10, job: 'cafe', t: n => `Serve ${n} café orders` }, drops: { set: 0, n: 6, job: 'delivery', t: n => `Make ${n} deliveries` }, shifts: { set: 0, n: 1, t: n => `Finish ${plural(n, 'a shift', n + ' shifts')}` },
  combo: { set: 1, n: 8, max: 1, t: n => `Reach a combo of ${n}` }, level: { set: 1, n: 3, max: 1, t: n => `Reach level ${n} in any shift` }, clean: { set: 1, n: 90, max: 1, t: n => `Finish a shift with ${n}% accuracy` },
  pat: { set: 2, n: 3, t: n => `Pat ${pname()} ${n} times` }, play: { set: 2, n: 2, t: n => 'Play with the toy twice' }, feed: { set: 2, n: 1, t: () => `Give ${pname()} a snack` }, trick: { set: 2, n: 2, t: () => 'Do 2 tricks together' }, photo: { set: 2, n: 1, t: () => 'Take a room photo' }, decor: { set: 2, n: 1, t: () => 'Move something in your room' }
};
const today = () => { const d = new Date(); return [d.getFullYear(), d.getMonth() + 1, d.getDate()].map(x => String(x).padStart(2, '0')).join('-'); };
const canWork = job => !(storyMode() && S.weekShifts[job]) && (job !== 'delivery' || S.scooter.owned);
export function daily() {
  if (S.daily.day === today() && S.daily.goals) return S.daily; const was = (S.daily.goals || []).map(g => g.id);
  const from = set => { const ok = Object.keys(POOL).filter(k => { const p = POOL[k]; return p.set === set && (!p.job || canWork(p.job)) && (k !== 'trick' || bondLevel() >= 2) && (k !== 'level' || S.settings.adaptive !== false); }), fresh = ok.filter(k => !was.includes(k)); return pick(fresh.length ? fresh : ok); };
  S.daily = { day: today(), all: false, care: {}, goals: [0, 1, 2].map(from).map(id => ({ id, n: POOL[id].n, have: 0, done: false })) }; save(); return S.daily;
}
export function goal(id, v = 1) {
  const D = daily(), g = D.goals.find(x => x.id === id); if (!g || g.done) return; g.have = Math.min(g.n, POOL[id].max ? Math.max(g.have, v) : g.have + v);
  if (g.have >= g.n) { g.done = true; toast('Goal done: ' + POOL[id].t(g.n) + ' · +' + GOAL + ' bond', 2600); sfx('combo'); addBond(GOAL); if (D.goals.every(x => x.done) && !D.all) { D.all = true; addBond(ALL); setTimeout(() => toast('All goals done today! +' + ALL + ' bond', 2600), 2700); } }
  save(); pill();
}
function care(k) { const D = daily(); if (!D.care) D.care = {}; if (!D.care[k]) { D.care[k] = 1; addBond(1); } } // the first pat, snack, game and nap of the day

// ---- bond
export function addBond(n) {
  n = Math.round(n); if (!(n > 0)) return; const a = bondLevel(); S.bond += n; const b = bondLevel(); save(); pill(true);
  for (let l = a + 1; l <= b; l++) { const t = TRICKS.find(x => x.bond === l), o = EARNED.find(x => x.bond === l); if (o) own(o.id); gifts.push({ l, t, o }); }
}
const own = id => { if (S.cosmetics.indexOf(id) < 0) S.cosmetics.push(id); };
const gifts = []; // shown one at a time, only when nothing else is on screen
function pump() {
  if (!gifts.length || $('#overlay-root').children.length || document.body.classList.contains('decor') || !($('#phone-up') || { classList: { contains: () => true } }).classList.contains('hidden')) return;
  if (currentScreen !== 'home' && !(currentScreen === 'results' && gifts[0].job)) return; const g = gifts.shift(), o = g.o, t = g.t;
  const head = g.job ? 'Level 5 in ' + JOB[g.job] + '!' : 'Bond level ' + g.l + '!', c = o && COS_LIST.find(x => x.id === o.id);
  const ov = openOverlay('ov-gift', head, '<div class="giftart">' + (c ? c.art : '<span class="giftheart">♥</span>') + '</div><p class="gifttxt">' + (o ? esc(Pname()) + ' earned the <b>' + o.name + '</b>. ' + (g.job ? 'Only top workers get one.' : 'You two are getting close.') : t ? esc(Pname()) + ' learned a new trick: <b>' + t.name + '</b>.' : 'You two are closer than ever.') + '</p><button class="btn primary big" id="gift-go" style="width:100%">' + (o ? 'Put it on' : t ? 'Show me' : 'Nice') + '</button><button class="btn ghost" id="gift-later" style="width:100%;margin-top:6px">Later</button>');
  ov.classList.add('center'); sfx('win'); if (!S.settings.reducedMotion) confettiCenter(14);
  $('#gift-later').addEventListener('click', () => { sfx('tap'); closeOverlay(); });
  $('#gift-go').addEventListener('click', () => { closeOverlay(); sfx('select'); if (o) wear(o.id, true); else if (t) trick(t.id); });
}
function wear(id, on) { S.pet.cosmetic = !on && S.pet.cosmetic === id ? null : id; save(); if (currentScreen === 'home') renderHome(); else if ($('#res-pet')) $('#res-pet').innerHTML = petArt(96, ''); }

// ---- tricks
let home = null; const DUR = { twirl: 1700, dance: 2800, roll: 1150, flip: 1200 };
export function trick(id) {
  if (currentScreen !== 'home' || !home) return; const H = home(); if (!H || !H.pet || homePetBusy) return; homePetBusy = true; document.body.classList.add('trick'); H.wake(); H.busy = DUR[id] / 1000 + .4; H.pet.goal = null; H.pet.home = 0; H.pet.rig.lookAt(0, 0);
  setTimeout(() => { H.pet.rig.play(id); petVoice(); sfx(id === 'dance' ? 'flourish' : 'whoosh'); }, 260); setTimeout(() => { document.body.classList.remove('trick'); heartsAt($('#home-pet'), 3); homePetBusy = false; }, DUR[id] + 260);
  S.pet.happiness = clamp(S.pet.happiness + 2, 0, 100); updateHearts(); goal('trick'); save();
}

// ---- home buttons and the pet card
const IC = { decor: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 11V8a3 3 0 0 1 3-3h8a3 3 0 0 1 3 3v3" fill="#F28B82"/><rect x="2.5" y="10" width="19" height="8" rx="3" fill="#6C4CF5"/><rect x="6.5" y="10.5" width="11" height="4.5" rx="1.6" fill="#EAE3FB"/><rect x="4.5" y="17.5" width="2.6" height="3" rx="1" fill="#3A2A50"/><rect x="16.900" y="17.5" width="2.6" height="3" rx="1" fill="#3A2A50"/></svg>', photo: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 6l1.500-2.200h5L16 6h3a2.500 2.500 0 0 1 2.500 2.500v9A2.500 2.500 0 0 1 19 20H5a2.500 2.500 0 0 1-2.500-2.500v-9A2.500 2.500 0 0 1 5 6z" fill="#5F5170"/><circle cx="12" cy="12.800" r="4.600" fill="#FFFDF6"/><circle cx="12" cy="12.800" r="2.900" fill="#6C4CF5"/><circle cx="18.300" cy="9" r="1" fill="#F6C445"/></svg>' };
function bar() {
  let b = $('#homebar'); if (b) return b; b = document.createElement('div'); b.id = 'homebar'; b.innerHTML = '<button id="hb-bond" class="num"></button><span></span><button id="hb-decor" class="hbi" aria-label="Decorate your room">' + IC.decor + '</button><button id="hb-photo" class="hbi" aria-label="Take a room photo">' + IC.photo + '</button>'; $('#screen-home').appendChild(b);
  $('#hb-bond').addEventListener('click', () => { sfx('tap'); openBond(); }); return b;
}
function pill(up) {
  const e = $('#hb-bond'); if (!e) return; const D = daily(), n = D.goals.filter(g => g.done).length; e.innerHTML = '<i>♥</i><span>Bond ' + bondLevel() + '<small>' + (n === 3 ? 'All goals done' : 'Goals ' + n + ' of 3') + '</small></span>'; e.setAttribute('aria-label', 'Bond level ' + bondLevel() + ', ' + n + ' of 3 daily goals done');
  if (up) { e.classList.remove('up'); void e.offsetWidth; e.classList.add('up'); }
}
export function openBond() {
  const D = daily(), l = bondLevel(), a = STEPS[l - 1], z = STEPS[l], next = [...TRICKS, ...EARNED].find(x => x.bond === l + 1);
  const goals = D.goals.map(g => '<div class="goal' + (g.done ? ' done' : '') + '"><i>' + (g.done ? '✓' : '') + '</i><span>' + esc(POOL[g.id].t(g.n)) + '</span><b class="num">' + (g.done ? 'Done' : POOL[g.id].max || g.n === 1 ? '+' + GOAL + ' ♥' : g.have + '/' + g.n) + '</b></div>').join('');
  const tr = TRICKS.map(t => t.bond <= l ? '<button class="btn trickb" data-t="' + t.id + '">' + t.name + '</button>' : '<button class="btn trickb" disabled>' + t.name + '<small>Bond ' + t.bond + '</small></button>').join('');
  const fits = EARNED.map(o => { const have = S.cosmetics.indexOf(o.id) >= 0, on = S.pet.cosmetic === o.id, c = COS_LIST.find(x => x.id === o.id); return '<div class="cositem' + (have ? '' : ' locked') + '"><div class="cosart">' + c.art + '</div><div class="cosinfo"><b>' + o.name + '</b><small>' + (have ? 'Earned' : o.earn) + '</small></div>' + (have ? '<button class="btn' + (on ? ' primary' : '') + '" data-w="' + o.id + '">' + (on ? 'Wearing' : 'Wear') + '</button>' : '') + '</div>'; }).join('');
  const ov = openOverlay('ov-bond', S.pet.name || 'Your pet', '<div class="bondtop"><b class="num">Bond ' + l + '</b><span class="num">' + (z ? S.bond - a + ' / ' + (z - a) : 'Best friends') + '</span></div><div class="bondbar"><i style="width:' + (z ? Math.round((S.bond - a) / (z - a) * 100) : 100) + '%"></i></div>' + (next ? '<p class="bondnext">Next: ' + next.name + '</p>' : '') + '<h3 class="citysec">Today’s goals</h3>' + goals + '<h3 class="citysec">Tricks</h3><div class="tricks">' + tr + '</div><h3 class="citysec">Earned outfits</h3>' + fits + '<p class="finetext" style="margin:8px 0 0;text-align:left">Goals, time together and great shifts grow your bond. New goals arrive every day, and missing a day costs nothing.</p>');
  ov.querySelectorAll('[data-t]').forEach(b => b.addEventListener('click', () => { closeOverlay(); trick(b.dataset.t); })); ov.querySelectorAll('[data-w]').forEach(b => b.addEventListener('click', () => { sfx('select'); wear(b.dataset.w); openBond(); }));
}

export function setupExtras(getHome) {
  home = getHome; EARNED.forEach(c => { if (!COS_LIST.some(x => x.id === c.id)) COS_LIST.push(c); });
  wrap('renderHome', () => { O.renderHome(); bar(); pill(); if (!S.tutorialDone) return; [['#hs-pet', 'pat'], ['#hs-toy', 'play'], ['#hs-bowl', 'feed'], ['#hs-bed', 'nap']].forEach(([q, k]) => { const e = $(q); if (e) e.addEventListener('click', () => { care(k); if (k !== 'nap') goal(k); }); }); });
  wrap('shopRow', c => c.earn && S.cosmetics.indexOf(c.id) < 0 ? '<div class="cositem locked"><div class="cosart">' + c.art + '</div><div class="cosinfo"><b>' + c.name + '</b><small>' + c.earn + '</small></div><span class="chip">To earn</span></div>' : O.shopRow(c));
  wrap('finishJob', (type, res) => {
    const story = storyMode() && !res.quick, sh = takeShift(); O.finishJob(type, res); if (res.quick) return; const tip = sh ? Math.floor(sh.tip) : 0, row = $('#results-col .duerow.total');
    if (tip > 0) { if (story) addBond(tip); else S.wallet += tip; if (row) { const d = document.createElement('div'); d.className = 'duerow tiprow'; d.innerHTML = '<span>Tips' + (sh.why ? '<small>' + sh.why + '</small>' : '') + '</span><span class="num">' + (story ? '+' + tip + ' ♥ bond' : '+' + fm(tip)) + '</span>'; row.before(d); } }
    addBond(1); goal('shifts'); if (type === 'park') goal('fetch', sh ? sh.good : 0); if (type === 'cafe') goal('orders', res.serves || 0); if (type === 'delivery') goal('drops', res.deliveries || 0); goal('combo', res.best || 0); goal('clean', res.acc || 0); if (sh) goal('level', sh.top);
    if (sh && sh.top >= 5 && !S.prizes[type]) { S.prizes[type] = true; const o = EARNED.find(x => x.job === type); own(o.id); gifts.unshift({ job: type, o }); } save(); updateStatus();
  });
  setInterval(pump, 900);
}
