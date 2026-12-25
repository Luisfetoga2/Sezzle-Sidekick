// Shared helpers used by every scene: actors that walk, set dressing, floating bits, rain.
import { THREE, Stage, E, V3, blob, damp, clamp, lerp, ease, canvasTex, panel, sky, ground, mixc } from './gl.js';
import { make, tintNode } from './assets.js';
import { mat, dress } from './mats.js';
import { Pet, Person, flags } from './rig.js';
export const PI = Math.PI, S = Math.sin, C = Math.cos;
export const SIZE = { dog: [.62, .52], cat: [.55, .5], turtle: [.62, .56], snake: [.72, .66], capybara: [.66, .66] };
export function put(scene, name, x = 0, y = 0, z = 0, ry = 0, s = 1, o) { const g = make(name, o); g.position.set(x, y, z); g.rotation.y = ry; g.scale.setScalar(s); g.userData.base = V3(x, y, z); scene.add(g); return g; }
const turnTo = (a, b, k, dt) => { let d = (b - a) % (2 * PI); if (d > PI) d -= 2 * PI; if (d < -PI) d += 2 * PI; return a + d * (1 - Math.exp(-k * dt)); };
export class Actor { // pet or person with a floor position, a walk target and a contact shadow
  constructor(scene, rig, x = 0, z = 0, face = 0) {
    this.rig = rig; this.g = new THREE.Group(); this.g.add(rig.root); this.pet = rig instanceof Pet; const s = this.pet ? SIZE[rig.sp] : [.46, .42]; this.sh = blob(s[0] * 1.25, s[1] * 1.3, .40); this.g.add(this.sh);
    this.g.position.set(x, 0, z); this.face = this.g.rotation.y = face; this.home = face; this.goal = null; this.lift = 0; this.liftTo = 0; scene.add(this.g); this.speed = 1.2;
  }
  get pos() { return this.g.position; }
  at(x, z, y = 0, face) { this.g.position.set(x, 0, z); this.lift = this.liftTo = y; this.goal = null; if (face !== undefined) this.face = this.home = this.g.rotation.y = face; return this; }
  walk(x, z, o = {}) { const d = Math.hypot(x - this.pos.x, z - this.pos.z); this.goal = { x, z, cb: o.cb, jump: o.jump || 0 }; this.speed = o.time ? Math.max(.9, d / o.time) : o.speed || 1.1; this.liftTo = o.y || 0; this.home = o.face ?? this.home; if (d < .04) this.arrive(); return this; }
  arrive() { const g = this.goal; this.goal = null; if (g && g.cb) g.cb(); }
  update(dt) {
    const p = this.pos, G = this.goal, r = this.rig; let mv = false;
    if (G) { const dx = G.x - p.x, dz = G.z - p.z, d = Math.hypot(dx, dz), st = Math.min(d, this.speed * dt * Math.min(1, .35 + d * 3)); if (d < .025) this.arrive(); else { p.x += dx / d * st; p.z += dz / d * st; mv = true; this.face = Math.atan2(dx, dz); } if (this.liftTo > this.lift + .01 && d < .55) this.lift = damp(this.lift, this.liftTo, 9, dt); else if (this.liftTo < this.lift) this.lift = damp(this.lift, this.liftTo, 7, dt); }
    else { this.lift = damp(this.lift, this.liftTo, 10, dt); this.face = this.home; }
    this.g.rotation.y = turnTo(this.g.rotation.y, this.face, G ? 9 : 6, dt); const J = G && G.jump ? G.jump * S(PI * clamp(1 - Math.hypot(G.x - p.x, G.z - p.z) / .62, 0, 1)) : 0; r.root.position.y = this.lift + J; this.sh.position.y = this.lift + .008; this.sh.visible = !this.noShadow;
    if (this.pet) { if (mv) { if (r.mode !== 'walk') { this.keep = r.mode === 'sleep' ? 'idle' : r.mode; r.mode = 'walk'; } r.speed = clamp(this.speed / 1.1, .8, 2); } else if (r.mode === 'walk') r.mode = this.rest || 'idle'; } else r.walking = mv;
    r.update(dt); return this;
  }
}
export const petActor = (scene, sp, cos, x, z, face) => new Actor(scene, new Pet(sp, { cosmetic: cos }), x, z, face), manActor = (scene, who, x, z, face) => new Actor(scene, new Person(who), x, z, face);
export function rain(n = 130, w = 3, h = 3, d = 1.4) { // thin falling streaks
  const g = new THREE.BufferGeometry(), p = new Float32Array(n * 6), v = []; for (let i = 0; i < n; i++) v.push([Math.random() * w - w / 2, Math.random() * h, -Math.random() * d, 3.4 + Math.random() * 2]); g.setAttribute('position', new THREE.BufferAttribute(p, 3));
  const m = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#d9e8f7', transparent: true, opacity: .55, toneMapped: false })); m.frustumCulled = false; m.step = dt => { for (let i = 0; i < n; i++) { const q = v[i]; q[1] -= q[3] * dt; if (q[1] < 0) q[1] += h; p.set([q[0], q[1], q[2], q[0] + .02, q[1] + .13, q[2]], i * 6); } g.attributes.position.needsUpdate = true; }; m.step(0); return m;
}
export function motes(n, w, h, d, col = '#fff3cf', size = .035) { // drifting dust, petals or stars
  const g = new THREE.BufferGeometry(), p = new Float32Array(n * 3), s = []; for (let i = 0; i < n; i++) { s.push(Math.random() * 9); p.set([(Math.random() - .5) * w, Math.random() * h, (Math.random() - .5) * d], i * 3); } g.setAttribute('position', new THREE.BufferAttribute(p, 3)); const base = p.slice();
  const t = canvasTex(32, 32, c => { const r = c.createRadialGradient(16, 16, 1, 16, 16, 15); r.addColorStop(0, 'rgba(255,255,255,1)'); r.addColorStop(.4, 'rgba(255,255,255,.7)'); r.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = r; c.fillRect(0, 0, 32, 32); });
  const m = new THREE.Points(g, new THREE.PointsMaterial({ map: t, color: col, size, transparent: true, opacity: .8, depthWrite: false, toneMapped: false })); m.frustumCulled = false; let T = 0; m.step = dt => { T += dt; for (let i = 0; i < n; i++) { p[i * 3] = base[i * 3] + S(T * .3 + s[i]) * .18; p[i * 3 + 1] = (base[i * 3 + 1] + T * .06 + S(T * .5 + s[i]) * .05) % h; } g.attributes.position.needsUpdate = true; }; return m;
}
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export function terrain(w, d, seg, hf, colf) { // rolling painted ground
  const g = new THREE.PlaneGeometry(w, d, seg, Math.round(seg * d / w)); g.rotateX(-PI / 2); const p = g.attributes.position, n = p.count; for (let i = 0; i < n; i++) p.setY(i, hf(p.getX(i), p.getZ(i))); g.computeVertexNormals(); dress(g, '#ffffff'); const t = g.attributes.tint, c = new THREE.Color();
  for (let i = 0; i < n; i++) { c.setStyle(colf(p.getX(i), p.getZ(i)), THREE.LinearSRGBColorSpace); t.setXYZ(i, c.r, c.g, c.b); } const m = new THREE.Mesh(g, mat('grass')); m.receiveShadow = true; return m;
}
export function scatter(scene, name, list) { // many copies of one static prop, drawn together
  const src = make(name), out = new THREE.Group(); src.updateMatrixWorld(true); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = V3(0, 1, 0);
  src.traverse(o => { if (!o.isMesh) return; const im = new THREE.InstancedMesh(o.geometry, o.material, list.length); im.castShadow = o.castShadow; im.receiveShadow = o.receiveShadow; list.forEach((l, i) => { M.compose(V3(l[0], l[3] || 0, l[1]), Q.setFromAxisAngle(Y, l[4] || 0), V3(1, 1, 1).multiplyScalar(l[2] || 1)).multiply(o.matrixWorld); im.setMatrixAt(i, M); }); im.computeBoundingSphere(); out.add(im); }); scene.add(out); return out;
}
export { THREE, Stage, E, V3, make, tintNode, mat, dress, Pet, Person, flags, clamp, lerp, damp, ease, mixc, blob, canvasTex, panel, sky, ground };
