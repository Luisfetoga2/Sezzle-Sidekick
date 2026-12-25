// Animated characters: four-legged pets, the snake, people and café customers.
import * as THREE from 'three';
import { make, tintNode } from './assets.js';
import { mat } from './mats.js';
const V3 = THREE.Vector3, PI = Math.PI, S = Math.sin, C = Math.cos;
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const ease = t => t * t * (3 - 2 * t), bump = t => S(PI * clamp(t, 0, 1));
export const flags = { rm: false }; // reduced motion

function lids(P, open, joy) { const shut = open < .32; joy = !!joy; for (const d of 'LR') { const e = P['eye' + d]; if (!e) continue; e.visible = !shut; e.scale.y = Math.max(.3, open); if (P['lid' + d]) { P['lid' + d].visible = shut && !joy; P['joy' + d].visible = shut && joy; } } }
class Blinker { constructor() { this.t = Math.random() * 3; this.n = 2 + Math.random() * 3; }
  step(dt) { this.t += dt; if (this.t > this.n) { this.t = 0; this.n = 2.2 + Math.random() * 3.6; } return this.t < .15 ? 1 - bump(this.t / .15) * .92 : 1; } }

export class Pet {
  constructor(sp, o = {}) {
    this.sp = sp; this.root = new THREE.Group(); this.bob = new THREE.Group(); this.root.add(this.bob);
    const g = this.g = make(o.model || sp), P = this.p = g.parts; this.bob.add(g); this.info = g.userData.x;
    this.time = Math.random() * 9; this.mode = 'idle'; this.w = { walk: 0, sit: 0, sleep: 0, ride: 0 }; this.phase = 0; this.speed = 1; this.act = null; this.blink = new Blinker(); this.look = { yaw: 0, pitch: 0, y: 0, p: 0 }; this.mood = 'happy';
    if (sp !== 'snake') {
      const hip = P.body.userData.rest; this.spine = new THREE.Group(); this.spine.position.copy(hip); g.add(this.spine);
      for (const n of ['body', 'head', 'neck', 'tail', 'legFL', 'legFR']) if (P[n] && P[n].parent === g) { P[n].position.sub(hip); this.spine.add(P[n]); }
      this.rest = {}; for (const n in P) this.rest[n] = P[n].position.clone(); this.hip = hip.clone();
    } else { this.tube = new SnakeTube(); g.add(this.tube.mesh); }
    this.setCos(o.cosmetic || null); this.update(0);
  }
  setCos(k) {
    this.cos = k; const P = this.p, on = { cos_bow: k === 'bow', cos_bandana: k === 'bandana', cos_cap: k === 'outfit', cos_necker: k === 'outfit', cos_shirt: k === 'outfit', cos_flowers: k === 'flowers', cos_party: k === 'partyhat', cos_shades: k === 'shades', cos_cape: k === 'cape', cos_pack: k === 'backpack', cos_medal: k === 'medal', cos_chef: k === 'chefhat', cos_courier: k === 'couriercap', cos_royal: k === 'crown', cos_wings: k === 'wings', collar: !['bandana', 'outfit', 'cape', 'medal'].includes(k), orange: !['outfit', 'bow', 'flowers', 'partyhat', 'chefhat', 'couriercap', 'crown'].includes(k) };
    for (const n in on) if (P[n]) P[n].visible = on[n]; return this;
  }
  play(name, dur) { const D = { react: .6, cel: 1.3, chomp: .5, catch: .45, nuzzle: 1.4, play: 1.2, eat: 2.2, twirl: 1.7, dance: 2.8, roll: 1.15, flip: 1.2 }; this.act = { n: name, t: 0, d: dur || D[name] || .8 }; return this; }
  lookAt(yaw, pitch = 0) { this.look.yaw = clamp(yaw, -.9, .9); this.look.pitch = clamp(pitch, -.6, .5); return this; }
  pose(o) { if (o.mode) { this.mode = o.mode; for (const k in this.w) this.w[k] = k === o.mode ? 1 : 0; } if (o.cos) this.setCos(o.cos); if (o.act) { this.play(o.act); this.act.t = (o.at ?? .5) * this.act.d; } this.time = o.time ?? 1; this.phase = o.phase ?? .8; this.update(0); }
  update(dt) {
    this.time += dt; const t = this.time, P = this.p, W = this.w, k = flags.rm ? .35 : 1;
    for (const m in W) W[m] = damp(W[m], this.mode === m ? 1 : 0, 9, dt);
    const L = this.look; L.y = damp(L.y, L.yaw, 6, dt); L.p = damp(L.p, L.pitch, 6, dt);
    const sp = this.sp, slow = sp === 'turtle' ? .75 : sp === 'capybara' ? .85 : 1; this.phase += dt * 11 * this.speed * slow;
    let hop = 0, spin = 0, tilt = 0, sq = 1, sway = 0, headUp = 0, dip = 0, eyes = this.blink.step(dt), a = this.act, tongue = 1, turnZ = 0, turnX = 0;
    if (a) {
      a.t += dt; const u = clamp(a.t / a.d, 0, 1);
      if (a.n === 'react' || a.n === 'catch') { hop = bump(u) * .16; sq = 1 + .10 * S(u * PI * 2); headUp = bump(u) * .25; }
      else if (a.n === 'cel') {
        if (sp === 'dog') { spin = ease(u) * PI * 2; hop = Math.abs(S(u * PI * 2)) * .2; }
        else if (sp === 'cat') { hop = bump(u * 1.5) * .3; tilt = -.35 * bump(u * 1.5); sq = u > .66 ? 1 - .12 * bump((u - .66) * 3) : 1; }
        else if (sp === 'turtle') { hop = .05 * bump(u); sway = S(u * PI * 5) * .16 * bump(u); headUp = .5 * bump(u); sq = 1 + .06 * bump(u); }
        else if (sp === 'snake') { sway = S(u * PI * 4) * .22 * bump(u); sq = 1 + .1 * S(u * PI * 4); }
        else { hop = Math.abs(S(u * PI * 3)) * .07; sway = S(u * PI * 3) * .12; headUp = .2 * bump(u); }
        if (flags.rm) { hop *= .3; spin = 0; sway *= .4; }
        eyes = Math.min(eyes, 1 - .75 * bump(u));
      } else if (a.n === 'chomp') headUp = -.7 * bump(u);
      else if (a.n === 'eat') { const e = ease(clamp(a.t / .3, 0, 1)) * ease(clamp((a.d - a.t) / .35, 0, 1)); headUp = e * ((sp === 'turtle' ? -.62 : -1.02) - .16 * S(a.t * 15)); tilt = e * (sp === 'snake' ? 0 : sp === 'turtle' ? .22 : .66); dip = e * (sp === 'turtle' ? 0 : .055); eyes = Math.min(eyes, 1 - .6 * e); }
      else if (a.n === 'nuzzle') { headUp = .15 * bump(u); sway = S(u * PI * 3) * .06; eyes = Math.min(eyes, .15 + .85 * (1 - bump(u * 1.1))); }
      else if (a.n === 'play') { tilt = .32 * bump(u); hop = Math.abs(S(u * PI * 3)) * .05; }
      else if (a.n === 'twirl') { const q = ease(u); spin = flags.rm ? 0 : q * PI * 4; hop = Math.abs(S(u * PI * 4)) * .07; sway = bump(u) * .10; sq = 1 + .06 * S(u * PI * 8); headUp = .3 * bump(u); eyes = Math.min(eyes, 1 - .7 * bump(u)); }
      else if (a.n === 'dance') { const e = ease(clamp(u * 6, 0, 1)) * ease(clamp((1 - u) * 6, 0, 1)), b = a.t * 7.2; sway = S(b) * .20 * e * k; hop = Math.abs(S(b)) * .065 * e; spin = S(b * .5) * .5 * e * k; sq = 1 + S(b * 2) * .06 * e; headUp = (.15 + .22 * S(b * 2)) * e; eyes = Math.min(eyes, 1 - .5 * e); }
      else if (a.n === 'roll' || a.n === 'flip') { const c = clamp((u - .20) / .60, 0, 1), crouch = bump(u / .22) * (u < .22 ? 1 : 0) + bump((u - .80) / .20) * (u > .80 ? 1 : 0); hop = bump(c) * (flags.rm ? .12 : .52); sq = 1 - .16 * crouch; if (!flags.rm) { const q = (c * c * (3 - 2 * c) * .5 + c * .5) * PI * 2; if (a.n === 'roll') turnZ = q; else turnX = -q; } headUp = .2 * bump(c); }
      if (u >= 1) this.act = null;
    }
    const sl = W.sleep, sit = W.sit, wk = W.walk, rd = W.ride, br = S(t * 1.95) * .5 + .5;
    if (sl > .5) eyes = .08;
    const mid = sp === 'snake' ? .24 : sp === 'turtle' ? .28 : .38; // rolls and flips turn around the middle of the body
    this.bob.position.set(turnZ ? mid * S(turnZ) : 0, hop + (turnZ || turnX ? mid - mid * C(turnZ || turnX) : 0), turnX ? -mid * S(turnX) : 0); this.bob.rotation.set(turnX, spin, sway + turnZ); this.bob.scale.set(1 / Math.sqrt(sq), sq, 1 / Math.sqrt(sq));
    lids(P, eyes, a && (a.n === 'cel' || a.n === 'nuzzle' || a.n === 'react') && sl < .5);
    if (sp === 'snake') { this.snake(t, wk, sl, headUp, k); return; }
    const R = this.rest, H = this.hip, ph = this.phase, bounce = Math.abs(S(ph)) * .022 * wk, low = Math.max(0, H.y - (sp === 'turtle' ? .145 : .165));
    this.spine.position.set(0, H.y + bounce - dip - sit * (H.y * .40) - Math.max(sl, 0) * low, H.z); this.spine.rotation.x = -sit * .52 + tilt * .9 + wk * S(ph * 2) * .025;
    P.body.scale.set(1, 1 + .018 * br * (1 + sl), 1); P.body.position.copy(R.body);
    const sw = wk * (sp === 'turtle' ? .45 : .62) * k, leg = (n, p) => { P[n].rotation.set(S(ph + p) * sw, 0, 0); P[n].position.copy(R[n]); P[n].position.y += Math.max(0, C(ph + p)) * .025 * wk; };
    leg('legFL', 0); leg('legBR', .35); leg('legFR', PI); leg('legBL', PI + .35);
    for (const n of ['legFL', 'legFR']) { P[n].rotation.x += sit * .52 - sl * 1.25 - tilt * 1.6 + rd * .1; P[n].position.y += sl * .035; P[n].position.z += sl * .03; }
    const s = sp === 'turtle' ? .6 : 1;
    for (const n of ['legBL', 'legBR']) { const q = Math.max(sit * 1.05, sl * 1.2) * s; P[n].rotation.x -= q; P[n].position.y -= (sit * H.y * .52 + sl * low) * 1.0; P[n].position.z += sit * .07 + sl * .02; P[n].rotation.z = (n === 'legBL' ? 1 : -1) * Math.max(sit, sl) * .28; }
    const tw = sp === 'dog' ? 9 : sp === 'cat' ? 2.4 : 4.2, ta = sp === 'dog' ? .42 : sp === 'cat' ? .22 : .16, worry = this.mood === 'worried';
    P.tail.rotation.set(sit * .35 + (worry ? .5 : 0), S(t * tw) * ta * (1 - sl * .85) * k * (worry ? .3 : 1), S(t * tw * .5) * .05);
    const hd = P.head; hd.position.copy(R.head); if (P.neck) { P.neck.position.copy(R.neck); P.neck.rotation.x = headUp * -.3; hd.position.z += (S(t * .8) * .5 + .5) * .018; }
    hd.rotation.set(sit * .46 - tilt * .8 - headUp + L.p + S(t * 1.85) * .022 * k + S(ph * 2 + .6) * .05 * wk + sl * .30 + (worry ? .16 : 0), L.y * (1 - sl), S(t * .9) * .035 * k + (this.tiltHead || 0) + sl * .16);
    hd.position.y -= sl * .05;
    if (P.earL) { const e = Math.pow(Math.max(0, S(t * 1.15)), 24) * .3 + S(ph * 2) * .16 * wk + hop * .9; P.earL.rotation.z = e + (worry ? .1 : 0); P.earR.rotation.z = -Math.pow(Math.max(0, S(t * .97 + 1)), 24) * .3 - S(ph * 2) * .16 * wk - hop * .9; }
    if (P.tongue && sp === 'dog') P.tongue.scale.y = sl > .5 || worry ? .01 : .8 + .25 * S(t * 7);
    if (P.orange) { P.orange.position.copy(R.orange); P.orange.position.y += Math.max(0, hop * .7) + (this.act && this.act.n === 'cel' && sp === 'capybara' ? bump(this.act.t / this.act.d) * .22 : 0); P.orange.rotation.z = S(t * 1.6) * .05; }
  }
  snake(t, wk, sl, up, k) {
    const P = this.p, T = this.tube, ph = this.phase; T.shape(t, wk, sl, ph, up, this.look, k);
    const h = T.head; P.head.position.copy(h.p); P.head.rotation.set(-up * .5 + this.look.p + S(t * 1.6) * .03 * k + sl * .1, this.look.y + h.yaw, S(t * 1.1) * .05 * k);
    const f = Math.max(0, S(t * 1.45)); P.tongue.scale.set(1, 1, f > .8 && sl < .5 ? .6 + .6 * S((f - .8) * 5 * PI) : .02); P.tongue.visible = f > .8 && sl < .5;
    const seat = (n, u) => { if (!P[n] || !P[n].visible) return; T.frame(u, P[n]); };
    seat('cos_bandana', .945); seat('cos_necker', .945); seat('cos_shirt', .86); seat('cos_cape', .945); seat('cos_pack', .9); seat('cos_medal', .945); seat('cos_wings', .9);
  }
}
class SnakeTube { // body swept along a curve every frame, painted once
  constructor() {
    const n = this.n = 176, m = this.m = 30, geo = new THREE.BufferGeometry(), c = n * (m + 1);
    this.pos = new Float32Array(c * 3); this.nor = new Float32Array(c * 3); const tint = new Uint8Array(c * 4), idx = [];
    const A = [79, 165, 162], D = [47, 116, 118], B = [214, 240, 230], M = [120, 196, 188];
    for (let i = 0; i < n; i++) for (let j = 0; j <= m; j++) {
      const u = i / (n - 1), a = j / m * 2 * PI, back = C(a), side = Math.abs(S(a)), cell = (u * 13) % 1 - .5, an = Math.min(a, 2 * PI - a), dia = Math.hypot(cell / .40, an / 1.05), low = Math.hypot((Math.abs(cell) - .5) / .13, (an - 1.35) / .30);
      const st = (e, w, x) => { const q = clamp((x - e) / w * .5 + .5, 0, 1); return q * q * (3 - 2 * q); }, mix = (p, q, k) => p.map((v, i) => v + (q[i] - v) * k);
      let q = mix(A, D, 1 - st(1, .34, dia)); q = mix(q, M, 1 - st(.52, .34, dia)); q = mix(q, D, .7 * (1 - st(1, .6, low))); const seg = st(.0, .6, C(u * PI * 2 * 30)) * .5; q = mix(q, mix(B, [176, 214, 204], seg), 1 - st(-.38, .16, back)); if (u < .05) q = mix(D, q, u / .05);
      tint.set([...q, 255 * (back < 0 ? .8 : 1)], (i * (m + 1) + j) * 4);
      if (i < n - 1 && j < m) { const o = i * (m + 1) + j; idx.push(o, o + 1, o + m + 2, o, o + m + 2, o + m + 1); }
    }
    geo.setAttribute('position', new THREE.BufferAttribute(this.pos, 3)); geo.setAttribute('normal', new THREE.BufferAttribute(this.nor, 3)); geo.setAttribute('tint', new THREE.BufferAttribute(tint, 4, true)); geo.setIndex(idx);
    this.mesh = new THREE.Mesh(geo, mat('vinyl')); this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false;
    this.head = { p: new V3(), yaw: 0 }; this.pts = Array.from({ length: 18 }, () => new V3()); this.curve = new THREE.CatmullRomCurve3(this.pts, false, 'centripetal'); this.C = Array.from({ length: n }, () => new V3()); this.T = Array.from({ length: n }, () => new V3());
  }
  shape(t, wk, sl, ph, up, look, k) {
    const N = this.pts.length, sway = S(t * 1.1) * .02 * k, br = S(t * 1.9) * .006;
    for (let i = 0; i < N; i++) { // blend between a coil and a slither
      const u = i / (N - 1); let x, y, z; const cu = Math.min(1, u / .74);
      const an = -2.3 + cu * PI * 2 * 1.92, r = .30 - .125 * cu; x = S(an) * r; z = C(an) * r - .02; y = .072 + ease(clamp((cu - .42) / .3, 0, 1)) * .125 + br * cu; if (u < .06) y = .035;
      if (u > .74) { const v = (u - .74) / .26, l = Math.max(0, -up - .3), h = (1 - sl) * (.33 + up * .12 - l * .24) + .06 * sl; const ex = S(-2.3 + PI * 3.84) * .175, ez = C(-2.3 + PI * 3.84) * .175 - .02; x = ex * (1 - ease(v)) + sway * v; y = .197 + h * (v * .55 + .45 * ease(v)); z = ez * (1 - ease(v)) + (-.10 * S(v * PI) + .03 * v * v + sl * .22 * v + l * .46 * v * v); }
      if (wk > .01) { const zz = (u - 1) * 1.15 + .42, w2 = S(u * 11 - ph * .75) * .105 * (1 - Math.pow(u, 6)) * (.5 + u * .5); let yy = .072 - (1 - u) * .025; if (u > .84) { const v = (u - .84) / .16; yy += ease(v) * .25; } x += (w2 - x) * wk; y += (yy - y) * wk; z += (zz - z) * wk; }
      this.pts[i].set(x, y, z);
    }
    this.curve.updateArcLengths(); const n = this.n, m = this.m, up0 = new V3(0, 1, 0), b = new V3(), nn = new V3(), q = new V3();
    for (let i = 0; i < n; i++) this.curve.getPointAt(i / (n - 1), this.C[i]);
    for (let i = 0; i < n; i++) {
      const c = this.C[i], T = this.T[i].copy(this.C[Math.min(n - 1, i + 1)]).sub(this.C[Math.max(0, i - 1)]).normalize(), u = i / (n - 1);
      const lift = clamp((u - .76) / .14, 0, 1); nn.copy(up0); if (lift > 0) nn.set(0, 1 - lift, -lift * 1.2 + .001); nn.addScaledVector(T, -nn.dot(T)).normalize(); b.crossVectors(T, nn);
      const r = u < .3 ? .012 + .062 * Math.sin(u / .3 * PI / 2) : .074 + .006 * S((u - .3) / .7 * PI);
      for (let j = 0; j <= m; j++) { const a = j / m * 2 * PI; q.copy(nn).multiplyScalar(C(a)).addScaledVector(b, S(a)); const o = (i * (m + 1) + j) * 3; this.nor[o] = q.x; this.nor[o + 1] = q.y; this.nor[o + 2] = q.z; this.pos[o] = c.x + q.x * r; this.pos[o + 1] = c.y + q.y * r; this.pos[o + 2] = c.z + q.z * r; }
    }
    const g = this.mesh.geometry; g.attributes.position.needsUpdate = g.attributes.normal.needsUpdate = true;
    const e = this.C[n - 1]; this.head.p.set(e.x, e.y + .045, e.z + .085); this.head.yaw = 0;
  }
  frame(u, ob) { const i = clamp(Math.round(u * (this.n - 1)), 1, this.n - 2), T = this.T[i], f = new V3(0, 0, 1); f.addScaledVector(T, -f.dot(T)); if (f.lengthSq() < .05) f.set(0, -1, 0).addScaledVector(T, T.y); f.normalize(); const x = new V3().crossVectors(T, f); ob.matrix.makeBasis(x, T, f); ob.quaternion.setFromRotationMatrix(ob.matrix); ob.position.copy(this.C[i]); }
}

const POSES = { // joint targets in radians: [x,y,z]
  stand: { armL: [.02, 0, .16], armR: [.02, 0, -.16], foreL: [-.22, 0, 0], foreR: [-.22, 0, 0] },
  sad: { armL: [.05, 0, .06], armR: [.05, 0, -.06], foreL: [-.12, 0, 0], foreR: [-.12, 0, 0], torso: [.12, 0, 0], head: [.26, 0, 0] },
  wave: { armL: [.02, 0, .16], foreL: [-.22, 0, 0], armR: [-.3, 0, -2.45], foreR: [0, 0, -.5], head: [-.06, 0, .08] },
  cheer: { armL: [-.2, 0, 2.6], armR: [-.2, 0, -2.6], foreL: [0, 0, .3], foreR: [0, 0, -.3], head: [-.12, 0, 0] },
  kneel: { hy: -.17, legR: [-1.5, 0, 0], shinR: [1.5, 0, 0], legL: [.12, 0, 0], shinL: [1.45, 0, 0], armR: [-1.15, 0, .12], foreR: [-.35, 0, 0], armL: [-.95, 0, -.1], foreL: [-.5, 0, 0], torso: [.16, 0, 0], head: [.16, 0, 0] },
  sit: { hy: -.02, legL: [-1.45, .16, 0], legR: [-1.45, -.16, 0], shinL: [1.4, 0, 0], shinR: [1.4, 0, 0], armL: [-.45, 0, .06], armR: [-.45, 0, -.06], foreL: [-.5, 0, 0], foreR: [-.5, 0, 0] },
  sitfloor: { hy: -.27, legL: [-1.42, .22, 0], legR: [-1.42, -.22, 0], shinL: [.12, 0, 0], shinR: [.12, 0, 0], armL: [.35, 0, .4], armR: [-.6, 0, -.1], foreL: [0, 0, 0], foreR: [-.6, 0, 0], torso: [-.06, 0, 0] },
  ride: { hy: -.02, legL: [-1.05, .10, 0], legR: [-1.05, -.10, 0], shinL: [1.0, 0, 0], shinR: [1.0, 0, 0], armL: [-1.05, 0, .16], armR: [-1.05, 0, -.16], foreL: [-.32, 0, 0], foreR: [-.32, 0, 0], torso: [.10, 0, 0], head: [-.08, 0, 0] },
  hold: { armL: [-.75, 0, .02], armR: [-.75, 0, -.02], foreL: [-1.0, -.35, 0], foreR: [-1.0, .35, 0] },
  give: { armL: [.02, 0, .16], foreL: [-.22, 0, 0], armR: [-1.25, 0, -.05], foreR: [-.2, 0, 0], torso: [.08, 0, 0] },
  throw: { armL: [-.3, 0, .3], foreL: [-.4, 0, 0], armR: [-2.5, 0, -.25], foreR: [-.3, 0, 0], torso: [-.06, -.2, 0] },
  phone: { armL: [.02, 0, .12], foreL: [-.22, 0, 0], armR: [-.85, .1, .0], foreR: [-1.25, 0, 0], head: [.28, 0, 0] },
  type: { armL: [-.55, 0, .1], armR: [-.55, 0, -.1], foreL: [-1.0, 0, 0], foreR: [-1.0, 0, 0], head: [.1, 0, 0] },
};
const JOINTS = ['armL', 'armR', 'foreL', 'foreR', 'legL', 'legR', 'shinL', 'shinR', 'torso', 'head'];
export class Person {
  constructor(who = 'kid') {
    this.root = make(who); this.p = this.root.parts; this.time = Math.random() * 5; this.blink = new Blinker(); this.poseName = 'stand'; this.walk = 0; this.walking = false; this.phase = 0; this.look = { yaw: 0, pitch: 0, y: 0, p: 0 };
    this.cur = {}; for (const j of JOINTS) this.cur[j] = [0, 0, 0]; this.hy = 0; this.rate = 8; this.setMood('happy'); this.pose({ pose: 'stand' });
  }
  setMood(m) { this.mood = m; const P = this.p; P.mouthHappy.visible = m === 'happy'; P.mouthSad.visible = m === 'sad'; P.mouthOpen.visible = m === 'open'; if (P.tear) P.tear.visible = m === 'sad'; return this; }
  to(name, rate = 8) { this.poseName = name; this.rate = rate; return this; }
  lookAt(yaw, pitch = 0) { this.look.yaw = clamp(yaw, -1, 1); this.look.pitch = clamp(pitch, -.5, .5); return this; }
  pose(o) { if (o.pose) { this.poseName = o.pose; const T = POSES[o.pose]; for (const j of JOINTS) this.cur[j] = [...(T[j] || [0, 0, 0])]; this.hy = T.hy || 0; } if (o.mood) this.setMood(o.mood); if (o.walk) { this.walk = 1; this.walking = true; this.phase = o.phase ?? .9; } this.update(0); }
  update(dt) {
    this.time += dt; const t = this.time, P = this.p, T = POSES[this.poseName] || POSES.stand, k = flags.rm ? .3 : 1;
    this.walk = damp(this.walk, this.walking ? 1 : 0, 10, dt); this.phase += dt * 9.5; const L = this.look; L.y = damp(L.y, L.yaw, 6, dt); L.p = damp(L.p, L.pitch, 6, dt);
    this.hy = damp(this.hy, T.hy || 0, this.rate, dt); const w = this.walk, s = S(this.phase);
    for (const j of JOINTS) { const g = T[j] || [0, 0, 0], c = this.cur[j]; for (let i = 0; i < 3; i++) c[i] = damp(c[i], g[i], this.rate, dt); P[j].rotation.set(c[0], c[1], c[2]); }
    P.hips.position.y = P.hips.userData.rest.y + this.hy + Math.abs(C(this.phase)) * .022 * w;
    P.legL.rotation.x += s * .62 * w; P.legR.rotation.x -= s * .62 * w; P.shinL.rotation.x += Math.max(0, C(this.phase)) * .75 * w; P.shinR.rotation.x += Math.max(0, -C(this.phase)) * .75 * w;
    if (this.poseName === 'stand' || this.poseName === 'sad') { P.armL.rotation.x -= s * .5 * w; P.armR.rotation.x += s * .5 * w; }
    if (this.poseName === 'wave') P.foreR.rotation.z += S(t * 9) * .35 * k;
    if (this.poseName === 'cheer') { P.armL.rotation.z += S(t * 11) * .16 * k; P.armR.rotation.z -= S(t * 11) * .16 * k; }
    if (this.poseName === 'kneel') P.armR.rotation.x += S(t * 4.5) * .10 * k;
    P.torso.scale.set(1, 1 + S(t * 1.8) * .006, 1); P.armL.rotation.z += S(t * 1.8) * .012; P.armR.rotation.z -= S(t * 1.8) * .012;
    P.head.rotation.x += L.p + S(t * 1.5) * .015 * k; P.head.rotation.y += L.y; P.head.rotation.z += S(t * .8) * .025 * k;
    const b = this.blink.step(dt); lids(P, b, true); const sad = this.mood === 'sad';
    P.browL.rotation.z = sad ? -.34 : 0; P.browR.rotation.z = sad ? .34 : 0; const by = sad ? .008 : this.mood === 'open' ? .008 : 0; P.browL.position.y = P.browL.userData.rest.y + by; P.browR.position.y = P.browR.userData.rest.y + by;
    if (P.tear && sad) { const u = (t * .45) % 1; P.tear.position.y = P.tear.userData.rest.y - u * .05; P.tear.scale.setScalar(u < .15 ? u / .15 : u > .8 ? (1 - u) / .2 + .001 : 1); }
  }
}
export class Customer {
  constructor(v = 0, face = '#F2C9A9') { this.root = make('cust' + v); this.p = this.root.parts; tintNode(this.p.skin, face); tintNode(this.p.pawL, face); tintNode(this.p.pawR, face); this.time = Math.random() * 6; this.blink = new Blinker(); this.hap = 0; this.setMood('happy'); this.update(0); }
  setMood(m) { this.mood = m; const P = this.p; P.mouthHappy.visible = m === 'happy' || m === 'wait'; P.mouthSad.visible = m === 'angry' || m === 'meh'; P.mouthOpen.visible = m === 'joy'; return this; }
  pose(o) { if (o.mood) this.setMood(o.mood); this.update(0); }
  update(dt) { this.time += dt; const t = this.time, P = this.p, k = flags.rm ? .3 : 1, an = this.mood === 'angry', me = this.mood === 'meh', j = this.mood === 'joy';
    P.head.rotation.set(an ? .1 : S(t * 1.3) * .03, an ? S(t * 26) * .05 * k : S(t * .7) * .1 * k, S(t * 1.1) * .04 * k); P.head.position.y = P.head.userData.rest.y + S(t * 2) * .004 + (j ? Math.abs(S(t * 9)) * .03 : 0);
    P.torso.scale.y = 1 + S(t * 2) * .008; P.armL.rotation.x = j ? -1.1 + S(t * 14) * .2 : an ? -.25 : S(t * 1.2) * .03; P.armR.rotation.x = j ? -1.1 - S(t * 14) * .2 : an ? -.25 : -S(t * 1.2) * .03;
    lids(P, this.blink.step(dt), true); P.browL.visible = P.browR.visible = an || me; P.browL.scale.setScalar(me ? .8 : 1); P.browR.scale.setScalar(me ? .8 : 1); }
}
// viewer helpers
export const pet = o => new Pet(o.sp, o), person = o => new Person(o.who), cust = o => new Customer(o.v || 0, o.face);
