// Where the pet can walk: furniture footprints on the floor, and a short way around them.
import { THREE } from './kit.js';
import { MOVABLE } from './room.js';
const PAD = .17, STEP = .12, X0 = -1.92, X1 = 1.92, Z0 = -1.8, Z1 = 2.45, NX = Math.round((X1 - X0) / STEP) + 1, NZ = Math.round((Z1 - Z0) / STEP) + 1;
export const BOUNDS = [-2.12, 2.12, -1.98, 2.50]; const SLIM = { plant: .62, big: .62, lamp: .7, scooter: .8 };
function print(o) { // footprint measured on the model itself, standing straight at the origin
  if (o.userData.fp) return o.userData.fp; const inv = new THREE.Matrix4(), b = new THREE.Box3(), v = new THREE.Vector3(); o.updateWorldMatrix(true, true); inv.copy(o.matrixWorld).invert(); const sc = o.userData.sc || o.scale.x || 1;
  o.traverse(m => { if (!m.isMesh || !m.visible) return; const p = m.geometry.attributes.position, M = inv.clone().multiply(m.matrixWorld), st = Math.max(1, Math.floor(p.count / 400)); for (let i = 0; i < p.count; i += st) b.expandByPoint(v.fromBufferAttribute(p, i).applyMatrix4(M)); });
  return o.userData.fp = { cx: (b.min.x + b.max.x) / 2 * sc, cz: (b.min.z + b.max.z) / 2 * sc, w: (b.max.x - b.min.x) / 2 * sc, d: (b.max.z - b.min.z) / 2 * sc };
}
export const boxOf = (o, slot, x, z, ry, k = 1) => { const f = print(o), c = Math.cos(ry), s = Math.sin(ry), q = k * (k < 1 ? SLIM[slot] || 1 : 1); return { slot, x: x + f.cx * c + f.cz * s, z: z - f.cx * s + f.cz * c, a: ry, w: f.w * q, d: f.d * q }; };
const local = (b, x, z) => { const dx = x - b.x, dz = z - b.z, c = Math.cos(b.a), s = Math.sin(b.a); return [Math.abs(dx * c - dz * s), Math.abs(dx * s + dz * c)]; };
const axes = b => [[Math.cos(b.a), -Math.sin(b.a)], [Math.sin(b.a), Math.cos(b.a)]];
export function overlap(p, q) { // turned rectangles, separating axes
  for (const [ax, az] of [...axes(p), ...axes(q)]) { const r = b => { const [u, v] = axes(b); return Math.abs(u[0] * ax + u[1] * az) * b.w + Math.abs(v[0] * ax + v[1] * az) * b.d; }; if (Math.abs((p.x - q.x) * ax + (p.z - q.z) * az) >= r(p) + r(q)) return false; } return true;
}
export const reach = b => { const [u, v] = axes(b); return [Math.abs(u[0]) * b.w + Math.abs(v[0]) * b.d, Math.abs(u[1]) * b.w + Math.abs(v[1]) * b.d]; };
export function boxes(R, k = .84) { const out = []; for (const s of MOVABLE) { const o = R.items[s]; if (o && s !== 'rug') out.push(boxOf(o, s, o.position.x, o.position.z, o.rotation.y, k)); } return out; }
export function floorMap(R) {
  const B = boxes(R), M = { B, inside: (x, z) => x > X0 + .1 && x < X1 - .1 && z > Z0 + .1 && z < Z1 };
  M.free = (x, z, pad = PAD, skip) => M.inside(x, z) && !B.some(b => { if (skip && R.items[b.slot] === skip) return false; const l = local(b, x, z); return l[0] < b.w + pad && l[1] < b.d + pad; });
  M.hit = (x, z, near) => B.some(b => { if (near.includes(b.slot)) return false; const l = local(b, x, z); return l[0] < b.w + PAD && l[1] < b.d + PAD; }); return M;
}
export function floorPath(M, a, b, near = []) {
  const clear = (p, q) => { const d = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.ceil(d / .05); for (let i = 1; i < n; i++) if (M.hit(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, near)) return false; return true; };
  if (clear(a, b)) return [b]; const cell = p => [Math.max(0, Math.min(NX - 1, Math.round((p[0] - X0) / STEP))), Math.max(0, Math.min(NZ - 1, Math.round((p[1] - Z0) / STEP)))], at = i => [X0 + (i % NX) * STEP, Z0 + Math.floor(i / NX) * STEP];
  const s = cell(a), e = cell(b), S0 = s[1] * NX + s[0], E0 = e[1] * NX + e[0], cost = new Float32Array(NX * NZ).fill(1e9), from = new Int32Array(NX * NZ).fill(-1), done = new Uint8Array(NX * NZ), open = [S0]; cost[S0] = 0; const h = i => { const p = at(i); return Math.hypot(p[0] - b[0], p[1] - b[1]); };
  while (open.length) {
    let k = 0; for (let i = 1; i < open.length; i++) if (cost[open[i]] + h(open[i]) < cost[open[k]] + h(open[k])) k = i; const c = open.splice(k, 1)[0]; if (c === E0) break; if (done[c]) continue; done[c] = 1; const cx = c % NX, cz = Math.floor(c / NX);
    for (let dx = -1; dx < 2; dx++) for (let dz = -1; dz < 2; dz++) { const x = cx + dx, z = cz + dz; if (!dx && !dz || x < 0 || z < 0 || x >= NX || z >= NZ) continue; const i = z * NX + x, p = at(i), g = cost[c] + STEP * Math.hypot(dx, dz) * (i !== E0 && M.hit(p[0], p[1], near) ? 30 : 1); if (g < cost[i]) { cost[i] = g; from[i] = c; open.push(i); } } // blocked cells stay possible but costly, so a boxed-in pet can always get out
  }
  const P = [b]; let c = from[E0]; while (c >= 0 && c !== S0) { P.unshift(at(c)); c = from[c]; } const out = []; let p = a, i = 0; while (i < P.length) { let j = P.length - 1; while (j > i && !clear(p, P[j])) j--; out.push(P[j]); p = P[j]; i = j + 1; } return out;
}
