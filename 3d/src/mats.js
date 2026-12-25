// The toy look: vertex-painted vinyl, felt, wood, gloss, metal and glass with baked occlusion.
import * as THREE from 'three';
const SPEC = {
  vinyl: { roughness: .5, rim: .20, env: .55 }, soft: { roughness: .95, rim: .42, env: .4 }, wood: { roughness: .62, rim: .06, env: .4 },
  matte: { roughness: .92, rim: .05, env: .35 }, gloss: { roughness: .14, rim: .12, env: 1.0 }, metal: { roughness: .28, metalness: .85, rim: .1, env: 1.25 },
  grass: { roughness: .95, rim: .12, env: .35 }, glass: { roughness: .05, rim: .5, env: 1.2, transparent: true, opacity: .22, depthWrite: false },
  water: { roughness: .08, rim: .3, env: 1.0, transparent: true, opacity: .86 }, glow: { basic: true },
};
export const U = { time: { value: 0 }, aoTint: { value: new THREE.Color(.42, .27, .36) }, rimColor: { value: new THREE.Color(1, .93, .84) }, rimK: { value: 1 } };
const cache = {};
export function mat(name) {
  if (cache[name]) return cache[name];
  const s = SPEC[name] || SPEC.vinyl; let m;
  if (s.basic) m = new THREE.MeshBasicMaterial({ toneMapped: false });
  else m = new THREE.MeshStandardMaterial({ roughness: s.roughness, metalness: s.metalness || 0, envMapIntensity: s.env, transparent: !!s.transparent, opacity: s.opacity ?? 1, depthWrite: s.depthWrite ?? true });
  if (name === 'glass') m.side = THREE.DoubleSide;
  m.name = name; m.userData.rim = s.rim || 0;
  patch(m, s, name); return cache[name] = m;
}
export function patch(m, s, key) {
  m.onBeforeCompile = sh => {
    sh.uniforms.uTime = U.time; sh.uniforms.uAoTint = U.aoTint; sh.uniforms.uRimColor = U.rimColor; sh.uniforms.uRimK = U.rimK;
    sh.vertexShader = 'attribute vec4 tint; varying vec4 vTint; varying vec3 vWp; uniform float uTime;\n' + sh.vertexShader
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vTint=vec4(pow(tint.rgb,vec3(2.2)),tint.a);
        ${key === 'water' ? 'transformed.y+=sin(uTime*1.6+position.x*5.)*.006+cos(uTime*1.3+position.z*6.)*.006;' : ''}
        vWp=(modelMatrix*vec4(transformed,1.)).xyz;`);
    let f = 'varying vec4 vTint; varying vec3 vWp; uniform float uTime,uRimK; uniform vec3 uAoTint,uRimColor;\n' + sh.fragmentShader
      .replace('#include <color_fragment>', '#include <color_fragment>\n diffuseColor.rgb*=vTint.rgb;');
    if (!s.basic) f = f.replace('#include <aomap_fragment>', `
        vec3 aoI=mix(uAoTint,vec3(1.),vTint.a); aoI*=aoI;
        reflectedLight.indirectDiffuse*=aoI; reflectedLight.directDiffuse*=mix(vec3(1.),aoI,.45);
        reflectedLight.indirectSpecular*=vTint.a*vTint.a; reflectedLight.directSpecular*=vTint.a;
        float ndv=saturate(dot(normal,normalize(vViewPosition)));
        float rimF=pow(1.-ndv,3.)*vTint.a;
        reflectedLight.indirectDiffuse+=rimF*${(s.rim || 0).toFixed(3)}*uRimK*(uRimColor*.55+diffuseColor.rgb*.9);`);
    sh.fragmentShader = f;
  };
  m.customProgramCacheKey = () => 'sk-' + key;
}
// plain coloured geometry made at runtime needs the same attributes
export function dress(geo, hex = '#ffffff', ao = 1) {
  const c = new THREE.Color(hex), n = geo.attributes.position.count, a = new Uint8Array(n * 4), s = c.clone().convertLinearToSRGB();
  for (let i = 0; i < n; i++) { a[i * 4] = s.r * 255; a[i * 4 + 1] = s.g * 255; a[i * 4 + 2] = s.b * 255; a[i * 4 + 3] = ao * 255; }
  geo.setAttribute('tint', new THREE.BufferAttribute(a, 4, true)); return geo;
}
