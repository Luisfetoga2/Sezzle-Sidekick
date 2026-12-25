// Live character slots and cached 3D pictures that stand in for the drawings inside cards, sheets and albums.
import { THREE, Stage, E, V3, make, tintNode, put, Pet, Person, blob, sky, panel, ground, flags, S as sin, C as cos, PI, scatter, mixc } from './kit.js';
import { slotMaker, slotOf, snap } from './gl.js';
export const TOYDEF = { dog: '#F28B82', cat: '#A894F2', turtle: '#72C69B', snake: '#4E9A9A', capybara: '#F09A3E' };
export const toyHex = sp => S.toyColor || TOYDEF[sp];
const _q = new THREE.Vector3();
export function fit(st, ob, yaw = .35, pitch = .16, aspect = 1, pad = 1.08, o = {}) { // aim a long lens so the object fills the picture
  ob.updateWorldMatrix(true, true); const f = V3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch)), r = V3(cos(yaw), 0, -sin(yaw)), u = new THREE.Vector3().crossVectors(f, r); let a = [1e9, 1e9, 1e9], b = [-1e9, -1e9, -1e9];
  ob.traverse(m => { if (!m.isMesh || m.userData.blob || m.userData.nofit) return; let v = m; while (v) { if (!v.visible) return; if (v === ob) break; v = v.parent; } const p = m.geometry.attributes.position, k = Math.max(1, Math.floor(p.count / 260)); for (let i = 0; i < p.count; i += k) { _q.fromBufferAttribute(p, i).applyMatrix4(m.matrixWorld); [r, u, f].forEach((ax, j) => { const d = _q.dot(ax); a[j] = Math.min(a[j], d); b[j] = Math.max(b[j], d); }); } });
  if (o.up) b[1] += o.up; const w = (b[0] - a[0]) * pad, h = (b[1] - a[1]) * pad, fov = o.fov || 20, dist = Math.max(h, w / aspect) / 2 / Math.tan(fov * PI / 360) + (b[2] - a[2]) * .5; const c = V3(0, 0, 0).addScaledVector(r, (a[0] + b[0]) / 2).addScaledVector(u, (a[1] + b[1]) / 2 + (o.dy || 0) * h).addScaledVector(f, (a[2] + b[2]) / 2);
  st.cam.fov = fov; st.cam.near = .05; st.cam.far = 80; st.cam.position.copy(c).addScaledVector(f, dist); st.cam.lookAt(c); st.cam.updateMatrixWorld(); return st;
}
const lite = (o = {}) => { const st = new Stage({ hemi: 1.3, sun: 2.1, sunPos: [-3, 5, 6], ...o }); st.sun.castShadow = !!o.cast; return st; };
// ---- live slots
export const slotHTML = (kind, w, h, o = {}, cls = '') => `<canvas class="s3 ${cls}" data-s3="${kind}" data-w="${w}" data-h="${h}" data-o='${JSON.stringify(o)}' style="width:${w}px;height:${h}px" aria-hidden="true"></canvas>`;
const pool = {};
function pooled(key, cv, build) { const p = pool[key]; if (p && !p.cv.isConnected) { p.cv = cv; p.ctx = null; p.done = false; p.acc = 0; return p; } const s = build(); s.cv = cv; pool[key] = s; return s; }
function petState(cls) { cls = cls || ''; return cls.includes('sleep') ? 'sleep' : cls.includes('sit') ? 'sit' : 'idle'; }
slotMaker('pet', cv => {
  const o = JSON.parse(cv.dataset.o), s = pooled('pet' + o.sp + (o.cos || '') + (o.big ? 1 : 0), cv, () => { const st = lite(), p = new Pet(o.sp, { cosmetic: o.cos }); st.scene.add(p.root, blob(.85, .75, .34)); const yaw = o.sp === 'snake' ? .1 : .42; p.pose({ time: 1 }); fit(st, p.root, yaw, .14, 1, 1.12, { up: .10 }); return { stage: st, pet: p, yaw, base: st.cam.position.clone() }; });
  const m = petState(o.cls); s.pet.pose({ mode: m }); if (/cel-/.test(o.cls)) s.pet.play('cel'); else if (/react/.test(o.cls)) s.pet.play('react'); if (/worr|sad/.test(o.cls)) s.pet.mood = 'worried'; else s.pet.mood = 'happy';
  s.update = dt => { if (o.big) s.pet.root.rotation.y = sin(E.t * .7) * .45; s.pet.lookAt(sin(E.t * .5) * .25, 0); s.pet.update(dt); }; return s;
});
export const play = (host, cls) => { const cv = host && host.querySelector('canvas.s3'), s = cv && slotOf(cv); if (s && s.pet) s.pet.play(/react/.test(cls) ? 'react' : 'cel'); };
slotMaker('man', cv => { const o = JSON.parse(cv.dataset.o), s = pooled('man' + o.who + o.pose, cv, () => { const st = lite(), p = new Person(o.who); st.scene.add(p.root); if (o.pose !== 'sit') st.scene.add(blob(.7, .6, .34)); p.pose({ pose: o.pose }); if (o.bust) { fit(st, p.root, .12, .05, 1, 1); const h = p.p.head.getWorldPosition(V3()); st.cam.fov = 13; st.cam.position.set(h.x + .5, h.y + .10, 4.1); st.cam.lookAt(h.x, h.y - .02, 0); } else fit(st, p.root, .22, .10, 1, 1.1); return { stage: st, man: p }; }); s.man.setMood(o.mood || 'happy'); s.update = dt => s.man.update(dt); return s; });
slotMaker('scooter', cv => pooled('scooter', cv, () => { const st = lite(), g = make('scooter'), r = new THREE.Group(); r.add(g); st.scene.add(r, blob(1.5, .8, .36)); fit(st, g, 1.12, .16, 1.38, 1.12); return { stage: st, update: dt => { r.rotation.y = flags.rm ? 0 : sin(E.t * .8) * .30; g.parts.wheelF.rotation.x += dt * 2; g.parts.wheelB.rotation.x += dt * 2; } }; }));
// ---- cached pictures
export const img = (src, w, h, cls = '', style = '') => `<img class="s3i ${cls}" src="${src}" width="${w}" height="${h}" alt="" draggable="false" style="${style}">`;
function solo(key, w, h, build, o = {}) { return snap(key, w, h, () => { const st = lite({ cast: !!o.bg }), g = new THREE.Group(); st.scene.add(g); build(g, st); fit(st, o.on || g, o.yaw ?? .4, o.pitch ?? .28, w / h, o.pad ?? 1.1); if (o.bg) st.shadowBox(2); return { stage: st, bg: o.bg ? new THREE.Color(o.bg) : null }; }); }
const add = (g, name, x = 0, y = 0, z = 0, ry = 0, s = 1) => put(g, name, x, y, z, ry, s);
export function petStill(sp, w, cosm, o = {}) { return snap(['pet', sp, w, cosm, o.mode, o.act, o.yaw].join(), w, w, () => { const st = lite(), p = new Pet(sp, { cosmetic: cosm }); p.pose({ mode: o.mode || 'idle', act: o.act, at: o.at }); st.scene.add(p.root); if (o.head) { fit(st, p.root, .3, .1, 1, 1); } else fit(st, p.root, o.yaw ?? .42, .14, 1, 1.08); return st; }); }
export function kit(kind, sp) {
  const hex = toyHex(sp); return solo(['kit', kind, sp, kind === 'toy' ? hex : ''].join(), 84, 64, g => { g.add(blob(1, .8, .3)); const n = kind === 'carrier' ? 'carrier' : kind === 'supplies' ? 'supplies' : kind + '_' + sp, m = add(g, n); if (kind === 'toy' && m.parts.tint) tintNode(m.parts.tint, hex); const b = new THREE.Box3().setFromObject(m), s = b.getSize(V3()); g.children[0].scale.set(s.x * 1.25, s.z * 1.35, 1); }, { yaw: kind === 'supplies' ? .2 : .45, pitch: kind === 'bed' ? .5 : .3 });
}
const grassy = (g, hex = '#A9D68F') => { const m = ground(hex, 40, 40); m.userData.nofit = 1; g.add(m); };
const shotOf = (key, w, h, bgs, build, cam, o = {}) => snap(key, w, h, () => { const st = lite({ cast: true, sun: 2.3, ...o }); st.shadowBox(o.box || 3.4, o.at || [0, .8, 0]); build(st.scene, st); st.cam.fov = o.fov || 28; st.cam.position.set(...cam.slice(0, 3)); st.cam.lookAt(...cam.slice(3)); return { stage: st, bg: sky(bgs) }; }, o.k || 2);
const PV = '#D9CBD6';
export const LOC = {
  park: () => shotOf('L-park', 80, 80, ['#8ED0F0', '#DDF3F1'], s => { grassy(s); add(s, 'tree_a', -1.05, 0, -.8, 0, 1.15); add(s, 'tree_c', 1.25, 0, -1.4); add(s, 'bush', .55, 0, -.9); add(s, 'flowers_a', -.45, 0, .55); add(s, 'flowers_b', .95, 0, .35); const b = add(s, 'ball', .28, 0, .55, .5, 2.1); tintNode(b.parts.tint, '#F28B82'); const p = new Pet('dog'); p.pose({ act: 'react', at: .4 }); p.root.position.set(-.35, 0, -.1); p.root.rotation.y = .4; s.add(p.root); }, [0, 1.35, 5.4, 0, .82, 0]),
  cafe: () => shotOf('L-cafe', 80, 80, ['#A9DDF2', '#FFF0D8'], s => { s.add(ground(PV, 40, 40, { mat: 'matte' })); add(s, 'b_cafe'); add(s, 'bush', -1.35, 0, 1.1); }, [2.2, 1.9, 8.2, 0, 1.28, 0], { box: 4 }),
  downtown: () => shotOf('L-down', 80, 80, ['#5B4688', '#B77A9B', '#F3B47A'], s => { s.add(ground('#6A5A80', 40, 40, { mat: 'matte' })); add(s, 'b_town', -.4, 0, -2.4, 0, 1.15); add(s, 'scooter', .15, 0, 1.55, 1.15, 1.25); add(s, 'lamppost', -1.35, 0, .7); add(s, 'cone', 1.35, 0, 1.2, 0, 1.2); }, [.2, 1.5, 7.2, .05, 1.42, 0], { sun: 1.6, sunColor: '#ffc99a', hemi: 1.15, fov: 34 }),
  scootshop: () => shotOf('L-scoot', 80, 80, ['#B5DDF0', '#FCEBD6'], s => { s.add(ground(PV, 40, 40, { mat: 'matte' })); add(s, 'b_scoot'); add(s, 'scooter', .85, 0, 1.75, .9, 1.05); }, [-1.6, 1.8, 8.4, .1, 1.25, 0], { box: 4 }),
  petshop: () => shotOf('L-shop', 80, 80, ['#B5E0F0', '#FFF1D9'], s => { s.add(ground(PV, 40, 40, { mat: 'matte' })); add(s, 'b_shop'); add(s, 'flowers_a', 1.35, 0, 1.1); }, [1.7, 1.8, 8.2, 0, 1.25, 0], { box: 4 }),
  bank: () => shotOf('L-bank', 80, 80, ['#BCD4F2', '#EFE6FA'], s => { s.add(ground(PV, 40, 40, { mat: 'matte' })); add(s, 'b_bank'); add(s, 'bush', 1.4, 0, 1.1); add(s, 'bush', -1.4, 0, 1.1); }, [1.7, 1.8, 8.2, 0, 1.25, 0], { box: 4 }),
};
export const icon = k => solo('I-' + k, 44, 44, g => add(g, 'it_' + k), { yaw: k === 'cake' ? .75 : .3, pitch: .34, pad: 1.06 });
const wallpic = (key, wall, floorN, floorHex) => shotOf('C-' + key, 46, 46, [wall, wall], s => { const w = new THREE.Mesh(new THREE.BoxGeometry(6, 5, .1), new THREE.MeshStandardMaterial({ color: wall, roughness: .95 })); w.position.set(0, 2.4, -2.05); w.receiveShadow = true; s.add(w); const f = add(s, floorN || 'floor_wood'); if (floorHex) tintNode(f.parts.floor, floorHex); const pl = add(s, floorN ? 'plant' : 'lamp', floorN ? -.45 : .5, 0, -1.4); if (!floorN) add(s, 'plant', -.55, 0, -1.4); }, floorN ? [0, 3.1, 3.2, 0, .1, -.55] : [0, 1.5, 3.6, 0, 1.05, -1.6], { fov: floorN ? 30 : 30, box: 3 });
export function cosArt(id, ctxsp) {
  const sp = ctxsp || 'dog', im = u => img(u, 46, 46);
  const wear = ['bandana', 'bow', 'outfit', 'flowers', 'partyhat', 'shades', 'cape', 'backpack', 'medal', 'chefhat', 'couriercap', 'crown', 'wings']; if (wear.includes(id)) return im(petStill(sp, 46, id, ['cape', 'backpack', 'wings'].includes(id) ? { yaw: 1.05 } : {}));
  const furn = { chair_plush: .5, chair_bean: .4, table_oak: .3, table_tea: .4, lamp_brass: .2, lamp_moon: .2, bookshelf: .5, fishtank: .3, wallprint: .2 }; if (furn[id] !== undefined) return im(solo('C-' + id, 46, 46, g => { const m = add(g, id); if (id !== 'wallprint') { const s = new THREE.Box3().setFromObject(m).getSize(V3()); g.add(blob(s.x * 1.3, s.z * 1.4, .3)); } }, { yaw: furn[id], pitch: .2 }));
  if (id === 'plant') return im(solo('C-plant', 46, 46, g => { add(g, 'plant_big'); g.add(blob(.9, .8, .3)); })); if (id === 'toycolor') return im(solo('C-toy' + sp + toyHex(sp), 46, 46, g => { const m = add(g, 'toy_' + sp); if (m.parts.tint) tintNode(m.parts.tint, toyHex(sp)); }));
  if (id.startsWith('rug_')) return im(solo('C-' + id, 46, 46, g => add(g, id), { yaw: .2, pitch: .8 }));
  const W = { wall_sage: '#BFD0B4', wall_blush: '#EFC9BF', wall_sky: '#BBD9EC', wall_lavender: '#D3C5EF', wall_butter: '#FBE3A0' }; if (W[id]) return im(wallpic(id, W[id]));
  const F = { floor_walnut: ['floor_wood', '#9C6A45'], floor_checker: ['floor_checker'], floor_carpet: ['floor_carpet', '#EDC4B4'], floor_mint: ['floor_carpet', '#B2D9C6'] }; if (F[id]) return im(wallpic(id, '#F2DFC2', ...F[id])); return '';
}
export function bestFriends() { // the closing polaroid
  const sp = S.pet.species || 'dog', c = S.pet.cosmetic; return snap('best' + sp + c, 280, 224, () => { const st = lite({ cast: true, sun: 2.4 }); st.shadowBox(3.6, [0, .6, 0]); const s = st.scene; grassy(s, '#A4D48C'); add(s, 'hills', 0, 0, -9); add(s, 'tree_a', -2.0, 0, -1.5, 0, 1.25); add(s, 'tree_b', 2.2, 0, -2.4); add(s, 'bush_b', 1.75, 0, -1.0); add(s, 'flowers_a', -1.15, 0, .75); add(s, 'flowers_b', 1.35, 0, .55); add(s, 'flowers_a', 2.1, 0, .2); add(s, 'cloud_a', 1.4, 2.6, -8); add(s, 'cloud_b', -1.2, 3.1, -9);
    const k = new Person('kid'); k.pose({ pose: 'sitfloor', mood: 'happy' }); k.root.position.set(-.42, 0, 0); k.root.rotation.y = .22; k.lookAt(.1); s.add(k.root); const p = new Pet(sp, { cosmetic: c }); p.pose({ mode: 'sit' }); p.root.position.set(.44, 0, .10); p.root.rotation.y = -.28; s.add(p.root, Object.assign(blob(.8, .6), {})); st.cam.fov = 27; st.cam.position.set(0, .95, 4.3); st.cam.lookAt(0, .62, 0); return { stage: st, bg: sky(['#7CC7EE', '#C9ECF3', '#FFF3CF']) }; });
}
