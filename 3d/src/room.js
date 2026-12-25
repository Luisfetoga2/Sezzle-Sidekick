// The apartment, shared by the opening scene and home. Everything the shop sells changes real geometry here.
import { THREE, Stage, E, V3, make, tintNode, put, petActor, manActor, rain, motes, S, C, PI, clamp, damp, mixc, blob, canvasTex, panel, sky, flags } from './kit.js';
import { frame, rectOf, toPage, pageBox, place, snap } from './gl.js';

const $ = q => document.querySelector(q);
export const WALLS = { wall_sage: '#BFD0B4', wall_blush: '#EFC9BF', wall_sky: '#BBD9EC', wall_lavender: '#D3C5EF', wall_butter: '#FBE3A0' }, FLOORS = { floor_walnut: ['floor_wood', '#9C6A45'], floor_checker: ['floor_checker', '#ffffff'], floor_carpet: ['floor_carpet', '#F0CFC2'], floor_mint: ['floor_carpet', '#BFE0CF'] };
export const CURT = { null: '#F7ECDD', wall_sage: '#FFF6E6', wall_blush: '#FFF1EA', wall_sky: '#FFF6E6', wall_lavender: '#FBF3FF', wall_butter: '#FFFDF6' };
const ST = [ // mood per payment milestone
  { wall: '#9DA9BC', floor: '#B7A68E', sky: ['#4C5C74', '#73869B', '#93A2B0'], hemi: .95, sun: .75, sunC: '#cfdcf0', env: .42, rain: 1, lamp: .3 },
  { wall: '#C4BDB4', floor: '#C9B392', sky: ['#5D6F88', '#8496A8', '#A9B4BC'], hemi: 1.05, sun: 1.15, sunC: '#ffe3bd', env: .48, rain: 1, lamp: 1 },
  { wall: '#DDCBAE', floor: '#D3B78F', sky: ['#8FB4CF', '#C3D8E4', '#EADFC9'], hemi: 1.18, sun: 1.7, sunC: '#ffecd0', env: .52, rain: 0, lamp: .7 },
  { wall: '#EDD4AB', floor: '#DBBD91', sky: ['#9BCBE8', '#D2E9F2', '#F9EBC8'], hemi: 1.25, sun: 2.0, sunC: '#ffefcf', env: .55, rain: 0, lamp: .8 },
  { wall: '#F7DDAD', floor: '#E3C59B', sky: ['#7FC6EE', '#BFE6F5', '#FFF0C4'], hemi: 1.3, sun: 2.25, sunC: '#fff0cc', env: .58, rain: 0, lamp: .8 }];
export const SPOT = { win: [-1.07, 2.14, -2], door: [1.35, -1.95], chair: [-1.42, -1.22], table: [-.42, -1.42], lamp: [.42, -1.58], rug: [-.34, .62], bed: [1.27, .74], bowl: [.40, 1.74], toy: [1.32, 1.70], carrier: [1.62, -.18], scoot: [-1.42, 1.02], plant: [-1.84, -.10], big: [.86, -1.62], shelf: [1.90, -1.0], tank: [-1.80, -.42] };
export function walls(s, X, zb, y0, hex) { // paint above the picture rail, so tall phones never see past the set
  const h = 5, m = () => new THREE.MeshStandardMaterial({ color: hex, roughness: .95, envMapIntensity: .35 }), out = [[2 * X, 0, zb, 0], [6, -X, zb + 3, PI / 2], [6, X, zb + 3, -PI / 2]].map(q => { const w = new THREE.Mesh(new THREE.PlaneGeometry(q[0], h), m()); w.position.set(q[1], y0 + h / 2, q[2]); w.rotation.y = q[3]; w.receiveShadow = false; s.add(w); return w; }); return out;
}
export class Room {
  constructor() {
    const st = this.stage = new Stage({ box: 3.9, at: [0, .6, .2], sunPos: [-3.4, 7.2, 5.4] }), s = this.s = st.scene; this.bg = s.background = new THREE.Color('#e8d3b4');
    this.room = put(s, 'room'); this.win = put(s, 'window'); this.out = put(s, 'outside'); this.ext = walls(s, 2.15, -2, 4.36, '#fff'); put(s, 'door', SPOT.door[0], 0, SPOT.door[1]); this.cal = put(s, 'calendar', .24, 2.80, -1.965);
    this.sky = sky(['#fff', '#fff']); const sk = panel(this.sky, 16, 10); sk.position.set(-1, 2.4, -8); s.add(sk); this.sunny = new THREE.Mesh(new THREE.CircleGeometry(.42, 32), new THREE.MeshBasicMaterial({ color: '#FFE08A', toneMapped: false })); this.sunny.position.set(-2.05, 3.35, -7.8); s.add(this.sunny); this.clouds = [put(s, 'cloud_a', -2.2, 2.75, -7.2, 0, .8), put(s, 'cloud_b', -.4, 3.2, -7.4, 0, .7)]; this.clouds.forEach(c => c.traverse(o => o.castShadow = false));
    this.rain = rain(150, 3.4, 3.6, 1.6); this.rain.position.set(-1.1, .4, -2.5); s.add(this.rain); this.motes = motes(26, 3.8, 3, 3.4); this.motes.position.z = .3; s.add(this.motes);
    this.calT = panel(canvasTex(8, 8, () => { }), .38, .33, { lit: true }); this.calT.position.set(.24, 2.745, -1.948); s.add(this.calT); this.lampL = new THREE.PointLight('#ffc877', 0, 4.2, 1.6); s.add(this.lampL); this.items = {}; this.lv = 0;
  }
  swap(slot, name, x, y, z, ry = 0, sc = 1) { const o = this.items[slot]; if (o && o.name === name) return o; if (o) this.s.remove(o); if (!name) { this.items[slot] = null; return null; } const g = this.items[slot] = put(this.s, name, x, y, z, ry, sc); if (this.ready && !flags.rm) g.userData.pop = 0; return g; }
  mood(i, snapNow) { this.lvTo = i; if (snapNow) this.lv = i; }
  dress(HS = {}, i = 0, extra = {}) {
    this.HS = HS; const f = FLOORS[HS.floor] || ['floor_wood', null]; const fl = this.swap('floor', f[0], 0, 0, 0); if (fl.userData.pop !== undefined) delete fl.userData.pop; this.floorHex = f[1]; if (this.apN !== f[0]) { if (this.ap) this.s.remove(this.ap); this.apN = f[0]; this.ap = put(this.s, f[0], 0, -.002, f[0] === 'floor_carpet' ? 4.62 : 4.7); } tintNode(this.win.parts.curtain, CURT[HS.wall || null]);
    this.swap('chair', HS.chair || 'chair', SPOT.chair[0], 0, SPOT.chair[1], HS.chair === 'chair_plush' ? .62 : .75); this.swap('table', HS.table || 'table', SPOT.table[0] + (HS.table === 'table_tea' ? .04 : 0), 0, SPOT.table[1] + (HS.table === 'table_tea' ? .16 : 0)); this.swap('lamp', HS.lamp || 'lamp', SPOT.lamp[0], 0, SPOT.lamp[1], 0);
    this.swap('rug', i >= 1 || extra.all ? HS.rug || 'rug' : null, SPOT.rug[0], 0, SPOT.rug[1], 0, HS.rug === 'rug_paw' ? .98 : 1); this.items.floor.traverse(o => { if (o.isMesh) o.castShadow = false; });
    this.swap('plant', i >= 2 || extra.all ? 'plant' : null, SPOT.plant[0], 0, SPOT.plant[1]); this.swap('garland', i >= 3 || extra.all ? 'garland' : null, 0, 0, 0); this.mood(i, !this.ready); this.paint();
  }
  paint() { const a = ST[Math.floor(this.lv)], b = ST[Math.min(4, Math.ceil(this.lv))], t = this.lv % 1, c = (x, y) => mixc(x, y, t), L = (k) => a[k] + (b[k] - a[k]) * t, HS = this.HS || {}, st = this.stage, dim = 1 - .13 * clamp(1 - this.lv, 0, 1);
    const wc = WALLS[HS.wall] || c(a.wall, b.wall); this.ext.forEach(m => m.material.color.set(wc)); tintNode(this.room.parts.walls, WALLS[HS.wall] || c(a.wall, b.wall)); if (this.ap) tintNode(this.ap.parts.floor, this.floorHex || c(a.floor, b.floor)); if (this.items.floor) tintNode(this.items.floor.parts.floor, this.floorHex || c(a.floor, b.floor)); this.sky.paint(a.sky.map((x, i) => c(x, b.sky[i]))); st.hemi.intensity = L('hemi'); st.sun.intensity = L('sun'); st.sun.color.set(c(a.sunC, b.sunC)); st.scene.environmentIntensity = L('env'); this.bg.set(c(mixc(a.wall, '#5a4a52', .25), mixc(b.wall, '#8a6a52', .2)));
    this.rain.material.opacity = .6 * L('rain'); this.rain.visible = L('rain') > .02; this.sunny.visible = this.lv > 2.4; this.motes.visible = this.lv > 1.5; this.lampK = L('lamp'); this.clouds.forEach(q => q.visible = this.lv > 1.4); this.key = this.lv; }
  calendar(txt) { if (this.calKey === txt) return; this.calKey = txt; this.calT.material.map = canvasTex(228, 200, (g, w, h) => { g.fillStyle = '#FFFDF6'; g.fillRect(0, 0, w, h); g.fillStyle = '#4A3565'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '900 54px ui-rounded,system-ui,sans-serif'; const p = txt.split(' '); g.fillText(p[0], w / 2, 62); g.font = '900 84px ui-rounded,system-ui,sans-serif'; g.fillStyle = '#6C4CF5'; g.fillText(p[1] || '', w / 2, 138); }); this.calT.material.needsUpdate = true; }
  picture(slot, on, url, x, y, z, w = .40, model = 'frame', rz = 0) { let g = this.items[slot]; if (!on) { if (g) this.s.remove(g); this.items[slot] = null; return null; } if (!g) { g = this.items[slot] = new THREE.Group(); const f = make(model); g.add(f); g.pic = panel(null, w, w, { lit: true }); g.pic.position.z = .004; g.add(g.pic); g.position.set(x, y, z); g.rotation.z = rz; g.scale.setScalar(w / .40); this.s.add(g); } if (g.url !== url) { g.url = url; const im = new Image(); im.onload = () => { const t = new THREE.Texture(im); t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; g.pic.material.map = t; g.pic.material.needsUpdate = true; }; im.src = url; } return g; }
  update(dt) {
    if (this.lvTo !== undefined && Math.abs(this.lv - this.lvTo) > .004) { this.lv = damp(this.lv, this.lvTo, 1.8, dt); if (Math.abs(this.lv - this.lvTo) < .01) this.lv = this.lvTo; this.paint(); }
    if (this.rain.visible) this.rain.step(dt); if (this.motes.visible) this.motes.step(dt); const t = E.t; this.clouds[0].position.x = -3.4 + (t * .05) % 5; this.clouds[1].position.x = -3.6 + (t * .034 + 2) % 5;
    const c = this.win.parts.curtain; c.rotation.x = S(t * .9) * .006; const g = this.items.garland; if (g) g.parts.bulb.children[0].material.color.setScalar(.92 + S(t * 2) * .08);
    const l = this.items.lamp; if (l) { this.lampL.position.set(l.position.x + (l.name === 'lamp_brass' ? .27 : 0), 1.4, l.position.z + .22); this.lampL.intensity = damp(this.lampL.intensity, 1.5 * (this.lampK || 0), 4, dt); }
    for (const k in this.items) { const o = this.items[k]; if (o && o.userData.pop !== undefined) { const u = o.userData.pop += dt * 2.4, b = o.userData.sc || (o.userData.sc = o.scale.x); const e = u >= 1 ? 1 : 1 - Math.pow(1 - u, 3) * C(u * 7); o.scale.setScalar(b * Math.max(.02, e)); if (u >= 1) delete o.userData.pop; } }
    const q = this.items.tank; if (q) [1, 2, 3].forEach(i => { const f = q.parts['fish' + i], w = t * (.35 + i * .11) + i * 2, x = S(w) * .26, dx = C(w); f.position.set(x, .74 + i * .055 + S(t * 1.3 + i) * .012, .03 * i - .07 + C(w * 1.3) * .03); f.rotation.y = damp(f.rotation.y, dx > 0 ? PI / 2 : -PI / 2, 5, dt) + S(t * 9 + i) * .02; });
    this.ready = true;
  }
}
