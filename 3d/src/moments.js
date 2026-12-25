// One surprise in every shift. Winning adds a tip, and missing it never costs anything extra.
//   Park Fetch: a rival dog races for a big bone.  Delivery Dash: rain or night rides.  Café Rush: a VIP drops in.
import { bonusTip, record } from './difficulty.js';
import { snd } from './audio.js';
const W = window, O = {}, wrap = (n, f) => { O[n] = W[n]; W[n] = f; }, between = (a, b) => a + Math.random() * (b - a);
export const RIVAL = 'Rocky', TIPS = { bone: 3, ride: 3, vip: 4 };

export function setupMoments() { park(); delivery(); cafe(); }

function park() {
  // rival: { s: 'run' | 'got' | 'sad', side, x, y, t, d, bone }
  const enter = (g, heat) => { const side = Math.random() < .5 ? -1 : 1, y = between(CH * .30, CH * .46), bone = { type: 'bone', bx: CW * (side < 0 ? between(.60, .76) : between(.24, .40)), x: 0, y, vy: 0, ph: 0, r: 34 }; g.objs.push(bone); g.rv = { s: 'run', side, x: side < 0 ? -46 : CW + 46, x0: side < 0 ? -46 : CW + 46, y, t: 0, d: 3.5 - 1.2 * heat, bone }; gnote(RIVAL + ' wants that bone! Tap it first!'); snd('dog', .8, .78); };
  wrap('parkUpdate', dt => {
    const g = G; O.parkUpdate(dt); if (G !== g || g.quick) return; const a = record(g, 'park'), left = g.t / g.dur;
    if (!g.rvAt) g.rvAt = [between(.52, .68), between(.20, .28)]; if (g.rvAt.length && left < g.rvAt[0] && !g.rv && g.t > 5) { const n = g.rvAt.shift(); if (n > .4 || a.heat > .45) enter(g, a.heat); }
    const r = g.rv; if (!r) return; const d = dt * (g.slow > 0 ? .42 : 1); r.t += d;
    if (r.s === 'run') { const u = Math.min(1, r.t / r.d); r.x = r.x0 + (r.bone.bx - r.x0) * (u * (.55 + .45 * u)); if (u >= 1) { const i = g.objs.indexOf(r.bone); if (i >= 0) g.objs.splice(i, 1); r.bone.taken = 1; r.s = 'got'; r.t = 0; r.dir = r.side < 0 ? 1 : -1; gnote(RIVAL + ' got the bone this time'); snd('whoosh', .7, .8); } }
    else if (r.s === 'got') { r.x += r.dir * d * (150 + 420 * Math.min(1, r.t)); r.y -= d * 14; if (r.x < -90 || r.x > CW + 90) g.rv = null; }
    else { if (r.t > .75) r.x += (r.side < 0 ? -1 : 1) * d * 190; if (r.x < -90 || r.x > CW + 90) g.rv = null; }
  });
  wrap('collectPark', (o, x, y) => { O.collectPark(o, x, y); if (o.type !== 'bone' || !G) return; const r = G.rv; if (r) { r.s = 'sad'; r.t = 0; } bonusTip(G, 'park', TIPS.bone, 'Beat ' + RIVAL); gnote('You beat ' + RIVAL + ' to it! Tip +' + TIPS.bone); addFloat(x, y - 40, 'Got it!', '#8A5BFF', true); sfx('flourish'); });
}

function delivery() {
  const NAME = { rain: 'Rainy ride', night: 'Night ride' };
  wrap('startDelivery', function () {
    O.startDelivery.apply(this, arguments); const g = G; if (!g || g.type !== 'delivery' || g.wx !== undefined || currentScreen !== 'game') return;
    const n = S.rides || 0, last = S.weather || ''; g.wx = n === 0 ? '' : last ? (Math.random() < .55 ? '' : last === 'rain' ? 'night' : 'rain') : pick(['rain', 'night']); S.rides = n + 1; S.weather = g.wx; if (g.wx) record(g, 'delivery').early = true; // the first ride is always a clear day
  });
  wrap('spawnDelRow', prog => { const g = G, n = g.objs.length; O.spawnDelRow(prog); if (g.wx === 'rain') for (let i = n; i < g.objs.length; i++) { const o = g.objs[i]; if (o.type === 'obstacle' && o.sub === 'cone' && Math.random() < .65) o.sub = 'puddle'; } });
  wrap('delUpdate', dt => { const g = G; if (g.wx && !g.said && g.time > .5) { g.said = 1; gnote(NAME[g.wx] + ' · tips start at level 3'); } O.delUpdate(dt); });
  wrap('delEnd', () => { const g = G; if (g && g.wx && g.bad <= 2 && g.good > 5) bonusTip(g, 'delivery', TIPS.ride, 'Smooth ' + NAME[g.wx].toLowerCase()); O.delEnd(); });
}

function cafe() {
  wrap('cfSpawn', () => {
    const g = CF; if (!g || g.custs.length >= 3) return; if (g.vipAt === undefined) g.vipAt = between(.45, .72); const now = g.run && !g.vip && g.t / g.dur < g.vipAt, size = g.orderAmt; if (now) g.orderAmt = Math.max(1, 3 - .95 * record(g, 'cafe').heat); const n = g.custs.length;
    O.cfSpawn(); if (CF !== g || !now) return; g.orderAmt = Math.min(4.4, size * 1.05); const c = g.custs[n]; if (!c) return; g.vip = c; c.vip = true; c.pat = c.patMax = c.patMax * 1.35; c.el.classList.add('vip'); cfNote('A VIP is here! Serve them well'); snd('bell', .8, 1.15);
  });
  wrap('cfServe', k => { const g = CF, c = g && g.custs[0]; O.cfServe(k); if (CF !== g || !c || !c.vip || c.paid || !c.served.every(Boolean)) return; c.paid = 1; bonusTip(g, 'cafe', TIPS.vip, 'Happy VIP'); cfNote('The VIP loved it! Tip +' + TIPS.vip); sfx('flourish'); });
}
