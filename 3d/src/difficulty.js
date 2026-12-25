// Shifts that keep up with the player. Wraps the original rules instead of copying them.
//   heat 0..1 = how much harder than the original game this shift currently is (0 is exactly the original).
// Clean play warms a shift up, mistakes cool it down, and each job remembers where the player settled.
const $ = q => document.querySelector(q), W = window, O = {}, wrap = (n, f) => { O[n] = W[n]; W[n] = f; };
const clamp01 = v => Math.max(0, Math.min(1, v)), JOBS = ['park', 'delivery', 'cafe'], LEVELS = 5;
// how much each kind of moment moves the heat
const FEEL = {
  park: { good: .015, miss: -.012, bad: -.12 },
  delivery: { good: .015, miss: -.003, bad: -.17 },
  cafe: { good: .072, miss: -.20, bad: -.11 }
};
let shift = null, lastLevel = null;

export function setupDifficulty() {
  // the original save format has no place for these, so they are read back here
  DEFAULTS.skill = { park: 0, delivery: 0, cafe: 0, best: 0 }; DEFAULTS.settings.adaptive = true;
  let raw = {}; try { raw = JSON.parse(lsGet(SAVE_KEY) || '{}') || {}; } catch (e) { }
  const k = raw.skill || {}, num = v => typeof v === 'number' && isFinite(v) ? v : 0;
  if (!S.skill) S.skill = { park: clamp01(num(k.park)), delivery: clamp01(num(k.delivery)), cafe: clamp01(num(k.cafe)), best: Math.max(0, Math.min(LEVELS, num(k.best))) };
  if (S.settings.adaptive === undefined) S.settings.adaptive = !(raw.settings && raw.settings.adaptive === false);
  park(); delivery(); cafe(); ends(); settings();
}

// one record per shift, made the first time a shift asks for it
function of(g, job) {
  if (g.ad) return g.ad;
  const on = S.settings.adaptive !== false && !g.quick; // the quick shift is a safety net: it stays gentle
  const a = g.ad = shift = { job, on, heat: on ? (S.skill[job] || 0) * .75 : 0, level: 1, top: 1, sum: 0, n: 0, good: 0, bad: 0, tip: 0, extra: 0, why: '' };
  a.level = a.top = 1 + Math.min(LEVELS - 1, Math.floor(a.heat * LEVELS)); badge(a); return a;
}
function feel(a, d) {
  if (!a.on || !d) return; a.heat = clamp01(a.heat + d);
  const up = 1 + Math.min(LEVELS - 1, Math.floor(a.heat * LEVELS));
  if (up > a.level) { a.level = up; a.top = Math.max(a.top, up); badge(a, true); const t = 'Level ' + up + (up === LEVELS ? ' · top speed!' : ' · picking up the pace!'); a.job === 'cafe' ? cfNote(t) : gnote(t); sfx('combo'); }
  else if (a.heat < (a.level - 1) / LEVELS - .06) { a.level = up; badge(a); } // easing off is quiet
}
// tips: every catch, delivery or served item at level 4 and 5 adds a little to the jar
const TIP = [0, 0, 0, 0, .22, .34], TIP_MAX = 8;
function earn(a, n) { if (!a.on || n <= 0 || !document.body.classList.contains('three')) return; const w = Math.floor(a.tip), r = a.early && a.level === 3 ? TIP[4] : TIP[a.level]; a.tip = Math.min(TIP_MAX, a.tip + n * r); if (Math.floor(a.tip) !== w) badge(a); }
export function bonusTip(g, job, n, why) { const a = of(g, job); a.extra += n; a.why = a.why ? a.why + ', ' + why.toLowerCase() : why; badge(a); }
export const record = (g, job) => of(g, job);
let ended = null; export const takeShift = () => { const e = ended; ended = null; return e; };
const climb = a => 1 - .5 * a.heat, slip = a => 1 + 2.4 * a.heat; // the last levels are earned slowly, and dropped items weigh more up there
function track(a, g, dt) { const f = FEEL[a.job]; earn(a, g.good - a.good); feel(a, (g.good - a.good) * f.good * climb(a) + (g.bad - a.bad) * f.bad); a.good = g.good; a.bad = g.bad; a.sum += a.heat * dt; a.n += dt; }
function badge(a, up) {
  const host = $(a.job === 'cafe' ? '#cafe-stage' : '#gamewrap'); if (!host) return; let b = host.querySelector('.lvl');
  if (!b) { b = document.createElement('div'); b.className = 'lvl num'; host.appendChild(b); }
  const tips = Math.floor(a.tip) + a.extra; b.classList.toggle('hidden', !a.on && !tips); b.innerHTML = (a.on ? '<span>Level ' + a.level + '</span><i>' + Array.from({ length: LEVELS }, (_, i) => '<b class="' + (i < a.level ? 'on' : '') + '"></b>').join('') + '</i>' : '') + (tips ? '<em>Tips ' + (storyMode() ? '♥' + tips : '$' + tips) + '</em>' : ''); b.setAttribute('aria-label', 'Level ' + a.level + ' of ' + LEVELS);
  if (up) { b.classList.remove('up'); void b.offsetWidth; b.classList.add('up'); }
}

function park() {
  // speed never passes the pace of a late original week, so it stays readable
  const pace = h => { const base = (1 + (1 - G.t / G.dur) * 1.25) * (1 + gameWeekLevel() * .10); return { base, k: Math.max(base, Math.min(base * (1 + .70 * h), 3.6)) / base }; };
  wrap('spawnParkObj', (ramp, prog) => {
    O.spawnParkObj(ramp, prog); const a = of(G, 'park'), o = G.objs[G.objs.length - 1];
    if (o && o.type !== 'mud' && Math.random() < .16 * a.heat) { o.type = 'mud'; o.r = 21; }
  });
  wrap('parkUpdate', dt => {
    const g = G, a = of(g, 'park'), p = pace(a.heat), slow = g.slow > 0 ? .42 : 1, was = g.objs.slice();
    if (a.on) g.st -= dt * .50 * a.heat;
    O.parkUpdate(dt); if (G !== g) return; if (!a.on) return;
    for (const o of g.objs) if (!(g.magnet > 0 && o.type === 'coin')) o.y += o.vy * p.base * slow * dt * (p.k - 1);
    let miss = 0; for (const o of was) if (o.type !== 'mud' && o.type !== 'golden' && o.y > CH + 42 && !o.gone) { o.gone = 1; miss++; }
    track(a, g, dt); feel(a, miss * FEEL.park.miss * slip(a));
  });
}

function delivery() {
  wrap('spawnDelRow', prog => {
    const n = G.objs.length; O.spawnDelRow(prog); const a = of(G, 'delivery'), o = G.objs[n];
    // two lanes blocked at once: there is always a free lane, and a jump clears both
    if (o && o.type === 'obstacle' && a.heat > .3 && Math.random() < (a.heat - .15) * .75) G.objs.push({ type: 'obstacle', sub: ['cone', 'puddle', 'car'][Math.floor(Math.random() * 3)], lane: (o.lane + (Math.random() < .5 ? 1 : 2)) % 3, y: o.y });
  });
  const tick = dt => {
    const g = G, a = of(g, 'delivery'), prog = 1 - g.t / g.dur, wk = gameWeekLevel(), spd = 230 * (1 + prog * 1.15) * (1 + wk * .07) * (g.slow > 0 ? .45 : 1), k = Math.max(1, Math.min(1 + .55 * a.heat, 820 / (spd || 1)));
    // rows arrive sooner, but never closer together than a jump takes
    if (a.on) { const gap = Math.max(.30, .79 - wk * .018) / (1 + prog * .85), want = Math.max(Math.min(gap, .37), gap / (1 + .45 * a.heat)); g.sp -= dt * (gap / want - 1); }
    const was = g.objs.slice(); O.delUpdate(dt); if (G !== g || !a.on) return; const add = spd * (k - 1) * dt;
    for (const o of g.objs) o.y += add; g.roadY = (g.roadY + add) % 56;
    let miss = 0; for (const o of was) if (!o.done && !o.gone && o.type !== 'obstacle' && o.type !== 'golden' && o.y > CH * .74 + 40) { o.gone = 1; miss++; }
    track(a, g, dt); feel(a, miss * FEEL.delivery.miss);
  };
  // short steps, so nothing can skip past the scooter at high speed on a slow phone
  wrap('delUpdate', dt => { const g = G, n = dt > .03 ? 2 : 1; for (let i = 0; i < n && G === g; i++) tick(dt / n); });
}

function cafe() {
  wrap('cfSpawn', () => {
    if (!CF || CF.custs.length >= 3) return; const a = of(CF, 'cafe'), size = CF.orderAmt, h = a.heat; CF.orderAmt = Math.min(4.4, size + .95 * h); const n0 = CF.custs.length; O.cfSpawn();
    if (!CF) return; CF.orderAmt = Math.min(4.4, size * 1.05); const c = CF.custs[n0]; if (!c || !a.on) return;
    const base = c.patMax, least = Math.min(base, 2.0 + .85 * c.order.length); c.pat = c.patMax = Math.max(least, base / (1 + 1.5 * h));
  });
  wrap('cfServe', k => {
    const g = CF; if (!g) return; const got = g.good, a = of(g, 'cafe'), c = g.custs[0], left = c ? c.pat / c.patMax : 0, serves = g.serves, bad = g.bad; O.cfServe(k); if (CF !== g || !a.on) return; earn(a, g.good - got);
    if (g.serves > serves) feel(a, FEEL.cafe.good * climb(a) * clamp01((left - .25) / .45)); // only quick service counts as too easy
    if (g.bad > bad) feel(a, FEEL.cafe.bad);
  });
  wrap('cfAngry', c => { const g = CF; O.cfAngry(c); if (g && CF === g) feel(of(g, 'cafe'), FEEL.cafe.miss); });
}

function ends() {
  for (const [n, job] of [['startPark', 'park'], ['startDelivery', 'delivery']]) wrap(n, function () { O[n].apply(this, arguments); if (G && currentScreen === 'game' && G.type === job) of(G, job); }); // the badge is right from the countdown on
  const close = () => { const a = shift; shift = null; lastLevel = null; ended = a ? { job: a.job, top: a.on ? a.top : 0, tip: Math.floor(a.tip) + a.extra, why: a.why, good: a.seen || 0 } : null; if (!a || !a.on) return; lastLevel = { top: a.top, best: a.top > (S.skill.best || 0) && a.top > 1 }; S.skill.best = Math.max(S.skill.best || 0, a.top); S.skill[a.job] = +clamp01((S.skill[a.job] || 0) * .35 + a.heat * .65).toFixed(3); };
  for (const n of ['parkEnd', 'delEnd', 'cafeEnd']) wrap(n, () => { const g = n === 'cafeEnd' ? CF : G; if (g) { shift = g.ad || null; if (shift) shift.seen = g.good; close(); } O[n](); });
  wrap('finishJob', (type, res) => {
    O.finishJob(type, res); const l = lastLevel; lastLevel = null; const row = $('#results-col .duerow.total'); if (!l || res.quick || !row || l.top < 2) return;
    const s = document.createElement('span'); s.className = 'riskchip lvlchip'; s.textContent = 'Reached level ' + l.top + ' of ' + LEVELS + (l.best ? ' · new best!' : ''); row.before(s);
  });
}

function settings() {
  wrap('openSettings', () => {
    O.openSettings(); const rm = $('#tg-rm'); if (!rm || $('#tg-ad')) return; const row = document.createElement('div'); row.className = 'setrow'; const on = S.settings.adaptive !== false;
    row.innerHTML = '<span>Shifts adapt to me<small class="setnote">Play well and they speed up</small></span><button class="tgl' + (on ? ' on' : '') + '" id="tg-ad" role="switch" aria-checked="' + on + '" aria-label="Shifts adapt to me"></button>'; rm.closest('.setrow').after(row);
    row.querySelector('button').addEventListener('click', function () { const v = S.settings.adaptive = S.settings.adaptive === false; this.classList.toggle('on', v); this.setAttribute('aria-checked', v); save(); sfx('tap'); });
  });
}
