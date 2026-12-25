// Renderer, light rigs and image-based light shared by every scene.
import * as THREE from 'three';
export let renderer = null, envTex = null;
export function initRenderer(canvas) {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', alpha: true, premultipliedAlpha: true });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  envTex = studioEnv(); return renderer;
}
function studioEnv() { // soft-box studio, gives vinyl its highlights without shipping an HDRI
  const s = new THREE.Scene(), box = (w, h, x, y, z, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); s.add(m); };
  const g = new THREE.SphereGeometry(20, 32, 16), col = new Float32Array(g.attributes.position.count * 3), p = g.attributes.position;
  const top = new THREE.Color('#fff6ea'), mid = new THREE.Color('#e9dfe6'), bot = new THREE.Color('#a98f86'), c = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 20; c.copy(mid).lerp(y > 0 ? top : bot, Math.min(1, Math.abs(y) * 1.4)); col.set([c.r, c.g, c.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  s.add(new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  box(9, 7, -7, 9, 7, '#fff4e2', 5.5); box(5, 8, 11, 5, 3, '#f1ecff', 2.6); box(12, 4, 0, 6, -13, '#fff1dd', 2.2);
  const pm = new THREE.PMREMGenerator(renderer), t = pm.fromScene(s, .035).texture; pm.dispose(); return t;
}
export const q = { shadow: 1536 };
export class Stage { // one 3D set: scene + camera + sun + sky light
  constructor(o = {}) {
    this.scene = new THREE.Scene(); this.scene.environment = envTex; this.scene.environmentIntensity = o.env ?? .55;
    this.cam = new THREE.PerspectiveCamera(o.fov || 32, .5, .1, 120);
    this.hemi = new THREE.HemisphereLight(o.sky || '#fff7ee', o.ground || '#c9a58d', o.hemi ?? 1.25); this.scene.add(this.hemi);
    this.sun = new THREE.DirectionalLight(o.sunColor || '#fff0d8', o.sun ?? 2.1); const L = o.sunPos || [-3, 7, 5]; this.sunDir = new THREE.Vector3(...L);
    this.sun.position.set(...L); this.scene.add(this.sun, this.sun.target);
    this.sun.castShadow = true; const sh = this.sun.shadow; sh.mapSize.set(o.shadow || q.shadow, o.shadow || q.shadow); sh.bias = -.0004; sh.normalBias = .022; sh.radius = o.soft ?? 5;
    this.shadowBox(o.box ?? 4, o.at || [0, 0, 0]);
    this.t = 0;
  }
  shadowBox(r, at = [0, 0, 0]) {
    const c = this.sun.shadow.camera, d = this.sunDir.clone().normalize().multiplyScalar(14); this.sun.target.position.set(...at); this.sun.position.set(at[0] + d.x, at[1] + d.y, at[2] + d.z);
    c.left = c.bottom = -r; c.right = c.top = r; c.near = 1; c.far = 34; c.updateProjectionMatrix();
  }
  look(px, py, pz, tx, ty, tz) { this.cam.position.set(px, py, pz); this.cam.lookAt(tx, ty, tz); }
}
