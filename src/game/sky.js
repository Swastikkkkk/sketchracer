import * as THREE from 'three';
import { U, MODE, TW, loadTex, loadJSON } from './gfx.js';
// Look presets. sun: irradiance at normal incidence; haze: density per metre
export const LIGHTS = {
  day: { label: 'Day', file: 'day', el: 44, sun: [7.4, 6.7, 5.7], haze: 0.00024, k: [.70, 1, 1.38], exp: 1.06, sky: 1.1, sat: 1.07, tint: [.97, 1.0, .97] },
  late: { label: 'Late', file: 'late', el: 19, sun: [8.2, 6.0, 3.7], haze: 0.00036, k: [.76, 1, 1.4], exp: 1.12, sky: 1, sat: 1.05 },
  sunset: { label: 'Sunset', file: 'sunset', el: 7.5, sun: [8.6, 4.3, 1.55], haze: 0.00033, k: [.84, 1, 1.28], exp: 1.26, sky: .95, sat: 1.06 },
  overcast: { label: 'Rain', file: 'overcast', el: 52, sun: [0.75, 0.77, 0.8], haze: 0.0009, k: [.94, 1, 1.08], exp: 1.5, sky: 1.0, sat: .95, wet: 1 },
  night: { label: 'Night', file: 'night', el: 38, sun: [.16, .2, .3], haze: 0.00045, exp: 1.5, sky: .05, sat: 1.08, night: 1, tint: [.55, .8, 1.5] },
  fog: { label: 'Fog', file: 'overcast', el: 38, sun: [1.25, 1.15, .98], haze: 0.0050, k: [.98, 1, 1.02], exp: 1.5, sky: 1.0, sat: .95, flat: 1, mist: [1, 1.5] },
  storm: { label: 'Storm', file: 'overcast', el: 52, sun: [.34, .38, .44], haze: 0.0017, k: [.92, 1, 1.1], exp: 1.75, sky: .5, sat: .88, wet: 1, flat: 1, storm: 1, tint: [.86, .95, 1.08], grip: .78, mist: [.75, 5] },
  wetnight: { label: 'Night rain', file: 'night', el: 38, sun: [.13, .16, .24], haze: 0.0011, exp: 1.5, sky: .045, sat: 1.08, night: 1, wet: 1, tint: [.6, .8, 1.35] },
  snowing: { label: 'Snowfall', file: 'overcast', el: 40, sun: [.95, .98, 1.05], haze: 0.0026, k: [.97, 1, 1.05], exp: 1.38, sky: 1.0, sat: .95, flat: 1, snow: 1, grip: .80, mist: [1, 2.6] },
};
LIGHTS.overcast.flat = 1; LIGHTS.overcast.mist = [.6, 5];
const VS = `varying vec3 vD; void main(){ vD = ( modelMatrix * vec4( position, 0.0 ) ).xyz; vec4 p = projectionMatrix * vec4( mat3( viewMatrix ) * vD, 1.0 ); gl_Position = p.xyww; }`;
const FS = TW + `varying vec3 vD; uniform sampler2D tSky; uniform float rot, gain, disc; uniform float stars; uniform vec2 mist; uniform vec3 tint, sunD, sunC, ground, hazeA;
void main(){ vec3 d = normalize( vD ); float az = atan( d.z, d.x ) - rot; float u = fract( az / 6.2831853 + 1.0 ); float el = asin( clamp( d.y, 0.0, 1.0 ) ) / 1.5707963;
 vec2 uv = vec2( u, clamp( el, 0.002, 0.998 ) ); vec3 e = textureLod( tSky, uv, 0.0 ).rgb; e = pow( e, vec3( 2.2 ) ); vec3 c = e / max( 1.0 - e, 0.02 ); if ( stars > 0.5 ) c = max( c - 0.42, 0.0 ) * 6.0 + 0.10 + 0.55 * exp( - max( d.y, 0.0 ) * 7.0 ); c *= gain * tint;
 float s = max( dot( d, sunD ), 0.0 ); c += sunC * disc * ( smoothstep( 0.99995, 0.99998, s ) * 60.0 + pow( s, 1800.0 ) * 1.2 + pow( s, 160.0 ) * 0.12 );
 c = mix( hazeA, c, smoothstep( -0.01, 0.10, d.y ) * 0.75 + 0.25 );
 c = mix( c, hazeA * 1.03, mist.x * exp( - max( d.y, 0.0 ) * mist.y ) );
 if ( d.y < 0.0 ) c = mix( c, ground, smoothstep( 0.0, -0.06, d.y ) );
 gl_FragColor = vec4( tw( c ), 1.0 ); }`;
export async function buildSky(R, scene, id, sunAz, groundAlbedo) {
  const L = LIGHTS[id] || LIGHTS.day; MODE.night = !!L.night; MODE.wet = !!L.wet; U.uFlood.value.setRGB(...(L.night ? [6.2, 5.6, 4.7] : [0, 0, 0])); U.uHead.value.setRGB(...(L.night ? [640, 600, 530] : [0, 0, 0])); const meta = (await loadJSON('sky/sky.json'))[L.file], tex = await loadTex(`sky/${L.file}.webp`, { srgb: false, aniso: 1 }); tex.wrapS = THREE.RepeatWrapping; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
  const el = L.el * Math.PI / 180, dir = new THREE.Vector3(Math.cos(sunAz) * Math.cos(el), Math.sin(el), Math.sin(sunAz) * Math.cos(el)); U.uSun.value.copy(dir);
  const tint = new THREE.Color(...(L.tint || [1, 1, 1])); const hor = new THREE.Color(...meta.hor).multiply(tint).multiplyScalar(L.sky), sun = new THREE.Color(...L.sun), skyE = new THREE.Color(...meta.skyE).multiply(tint).multiplyScalar(L.night || L.storm ? L.sky : 1);
  U.uHazeA.value.copy(hor).lerp(skyE.clone().multiplyScalar(.36), .35); U.uHazeB.value.copy(sun).multiplyScalar(L.flat ? .3 : .22).add(hor); U.uHaze.value.set(L.haze, 0.006, 0); U.uHazeK.value.set(...(L.k || [1, 1, 1]));
  const ga = groundAlbedo[0] * .3 + groundAlbedo[1] * .6 + groundAlbedo[2] * .1, g = new THREE.Color(...groundAlbedo.map((v) => v * .35 + ga * .65)).multiply(sun.clone().multiplyScalar(dir.y).add(skyE)).multiplyScalar(1 / Math.PI);
  const un = { uTW: U.uTW, tSky: { value: tex }, rot: { value: sunAz - meta.az }, gain: { value: L.sky }, disc: { value: L.flat ? 0 : L.night ? 4 : 1 }, tint: { value: tint }, stars: { value: L.night ? 1 : 0 }, sunD: { value: dir }, sunC: { value: sun }, ground: { value: g }, hazeA: { value: U.uHazeA.value }, mist: { value: new THREE.Vector2(...(L.mist || [0, 1])) } };
  const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: un, side: THREE.BackSide, depthWrite: false, toneMapped: false }); const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), mat); mesh.frustumCulled = false; mesh.renderOrder = 6; scene.add(mesh);
  const es = new THREE.Scene(), m2 = mat.clone(); m2.uniforms = { ...un, disc: { value: 0 } }; m2.vertexShader = `varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }`; es.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m2)); let rt; const relight = (R) => { rt?.dispose(); const pm = new THREE.PMREMGenerator(R); rt = pm.fromScene(es, 0, .1, 100); scene.environment = rt.texture; pm.dispose(); }; relight(R);
  const light = new THREE.DirectionalLight(sun, 1); light.castShadow = true; scene.add(light, light.target);
  // lightning: k lifts the sky and the light for an instant
  const flash = (k) => { un.gain.value = L.sky * (1 + 3.2 * k); light.intensity = 1 + 9 * k; scene.environmentIntensity = 1 + 1.6 * k; };
  return { L, id, dir, flash, mesh, light, relight, sunColor: sun, dispose() { tex.dispose(); m2.dispose(); es.children[0].geometry.dispose(); rt.dispose(); mat.dispose(); mesh.geometry.dispose(); light.shadow.dispose(); } };
}
