// dev only: renders models on a turntable for visual checks
import * as THREE from 'three';
import { loadModels, make, tintNode } from './assets.js';
import { initRenderer, renderer, Stage } from './core.js';
import * as rig from './rig.js';
const S3 = {};
window.vInit = list => { const c = document.createElement('canvas'); document.body.append(c); initRenderer(c); for (const b64 of list) loadModels(Uint8Array.from(atob(b64), c => c.charCodeAt(0))); S3.rig = rig; };
window.vShot = (list, o = {}) => { // list of [name, ry, tx, tz, pose?]
  const st = new Stage({ fov: o.fov || 26, box: o.box || 2.5, ...(o.stage || {}) }); renderer.setSize(o.w || 900, o.h || 700); st.cam.aspect = (o.w || 900) / (o.h || 700);
  st.scene.background = new THREE.Color(o.bg || '#e9dcc6');
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.MeshStandardMaterial({ color: o.floor || '#d9c5a4', roughness: .95 })); fl.rotation.x = -Math.PI / 2; fl.receiveShadow = true; if (!o.nofloor) st.scene.add(fl);
  for (const [n, ry, x, z, fn] of list) { let g; if (rig[n]) g = rig[n](fn || {}); else g = make(n); const ob = g.root || g; ob.rotation.y = (ry || 0) * Math.PI / 180; ob.position.x = x || 0; ob.position.z = z || 0; ob.position.y = (fn && fn.y) || 0; if (fn && fn.tint) for (const k in fn.tint) tintNode(ob.parts[k], fn.tint[k]); st.scene.add(ob); if (g.pose) g.pose(fn || {}); }
  st.look(...(o.cam || [0, 1.1, 4.2, 0, .5, 0])); st.cam.updateProjectionMatrix(); renderer.render(st.scene, st.cam); return renderer.info.render.triangles;
};
