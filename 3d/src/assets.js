// Unpacks models.bin (see models/tk.py pack()) into three.js groups.
import * as THREE from 'three';
import { inflateSync } from 'fflate';
import { mat } from './mats.js';

const LIB = {};
function undelta16(src, off, n, c) {
  const out = new Uint16Array(n * c), hi = off + n * c;
  for (let k = 0; k < c; k++) { let a = 0; for (let i = 0; i < n; i++) { const j = k * n + i; a = (a + src[off + j] + (src[hi + j] << 8)) & 65535; out[i * c + k] = a; } }
  return out;
}
function undelta8(src, off, n, c) {
  const out = new Uint8Array(n * c);
  for (let k = 0; k < c; k++) { let a = 0; for (let i = 0; i < n; i++) { a = (a + src[off + k * n + i]) & 255; out[i * c + k] = a; } }
  return out;
}
export function loadModels(packed) {
  const raw = inflateSync(packed), dv = new DataView(raw.buffer, raw.byteOffset), jl = dv.getUint32(0, true);
  const J = JSON.parse(new TextDecoder().decode(raw.subarray(4, 4 + jl))), B = 4 + jl;
  for (const M of J) {
    for (const nd of M.nodes) nd.parts = nd.g.map(g => {
      const n = g.v, q = undelta16(raw, B + g.o[0], n, 3), pos = new Float32Array(n * 3);
      for (let i = 0; i < n * 3; i++) pos[i] = g.lo[i % 3] + q[i] / 65535 * g.sz[i % 3];
      const nr = new Int8Array(undelta8(raw, B + g.o[1], n, 3).buffer), c = undelta8(raw, B + g.o[2], n, 4);
      const m = g.i, ib = B + g.o[3], idx = n < 65536 ? new Uint16Array(m) : new Uint32Array(m);
      for (let i = 0, a = 0; i < m; i++) { const z = raw[ib + i] | raw[ib + m + i] << 8 | raw[ib + 2 * m + i] << 16; a += (z >>> 1) ^ -(z & 1); idx[i] = a; }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      const n4 = new Int8Array(n * 4); for (let i = 0; i < n; i++) { n4[i * 4] = nr[i * 3]; n4[i * 4 + 1] = nr[i * 3 + 1]; n4[i * 4 + 2] = nr[i * 3 + 2]; }
      geo.setAttribute('normal', new THREE.BufferAttribute(n4, 4, true));
      geo.setAttribute('tint', new THREE.BufferAttribute(c, 4, true));
      geo.setIndex(new THREE.BufferAttribute(idx, 1));
      geo.computeBoundingSphere();
      return { mat: g.m, geo };
    });
    LIB[M.n] = M;
  }
  return LIB;
}
export const has = n => !!LIB[n];
// Build an instance. Returns a Group whose .parts maps node name -> Object3D
export function make(name, opt = {}) {
  const M = LIB[name]; if (!M) throw new Error('no model ' + name);
  const N = [], parts = {};
  for (const nd of M.nodes) {
    const g = new THREE.Group(); g.name = nd.n;
    if (nd.t) g.position.set(...nd.t);
    g.userData.rest = g.position.clone(); g.userData.x = nd.x || {};
    for (const p of nd.parts) {
      const me = new THREE.Mesh(p.geo, (opt.mats && opt.mats[p.mat]) || mat(p.mat));
      const see = p.mat === 'glass' || p.mat === 'glow' || p.mat === 'water';
      me.castShadow = !see && opt.cast !== false; me.receiveShadow = !see && opt.receive !== false;
      me.userData.mat = p.mat; g.add(me);
    }
    if (nd.p !== undefined) N[nd.p].add(g);
    N.push(g); parts[nd.n] = g;
  }
  const root = N[0]; root.name = name; root.parts = parts; return root;
}
export function tintNode(node, hex) { // recolour one instance's node (white-modelled parts)
  node.traverse(o => { if (o.isMesh) { if (!o.userData.own) { o.material = o.material.clone(); o.material.onBeforeCompile = mat(o.userData.mat).onBeforeCompile; o.material.customProgramCacheKey = mat(o.userData.mat).customProgramCacheKey; o.userData.own = 1; } o.material.color.set(hex); } });
}
