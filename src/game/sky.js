import { NEON_SKY, BEAT_SKY } from './lab.js';
import * as THREE from 'three';
import { U, MODE, TW, GLSL_NOISE, loadTex, loadJSON } from './gfx.js';
// Look presets. sun: irradiance at normal incidence; haze: density per metre
export const LIGHTS = {
  day: { label: 'Day', file: 'day', el: 44, sun: [7.4, 6.7, 5.7], haze: 0.00024, k: [.70, 1, 1.38], exp: 1.06, sky: 1.1, sat: 1.07, tint: [.97, 1.0, .97] },
  late: { label: 'Late', file: 'late', el: 15, sun: [9.6, 6.6, 3.7], haze: 0.00042, k: [.84, 1, 1.28], exp: 1.12, sky: 1.05, sat: 1.15, amb: 1.75, gold: .7 },
  sunset: { label: 'Sunset', file: 'sunset', el: 7.5, sun: [12.2, 5.9, 2.0], haze: 0.00040, k: [.86, 1, 1.24], exp: 1.36, sky: 1.05, sat: 1.2, amb: 2.1, gold: 1 },
  overcast: { label: 'Rain', file: 'overcast', el: 52, sun: [0.75, 0.77, 0.8], haze: 0.0009, k: [.94, 1, 1.08], exp: 1.5, sky: 1.0, sat: .95, wet: 1 },
  night: { label: 'Night', file: 'night', el: 38, sun: [.16, .2, .3], haze: 0.00045, exp: 1.5, sky: .05, sat: 1.08, night: 1, tint: [.55, .8, 1.5], mist: [1, 5] },
  fog: { label: 'Fog', file: 'overcast', el: 38, sun: [1.25, 1.15, .98], haze: 0.0050, k: [.98, 1, 1.02], exp: 1.5, sky: 1.0, sat: .95, flat: 1, mist: [1, 1.5] },
  storm: { label: 'Storm', file: 'overcast', el: 52, sun: [.34, .38, .44], haze: 0.0017, k: [.92, 1, 1.1], exp: 1.75, sky: .5, sat: .88, wet: 1, flat: 1, storm: 1, tint: [.86, .95, 1.08], grip: .78, mist: [.75, 5] },
  wetnight: { label: 'Night rain', file: 'night', el: 38, sun: [.13, .16, .24], haze: 0.0016, exp: 1.42, sky: .060, sat: 1.04, night: 1, wet: 1, tint: [.86, .88, 1.06], mist: [1, 1.9] },
  snowing: { label: 'Snowfall', file: 'overcast', el: 40, sun: [.95, .98, 1.05], haze: 0.0026, k: [.97, 1, 1.05], exp: 1.38, sky: 1.0, sat: .95, flat: 1, snow: 1, grip: .80, mist: [1, 2.6] },
};
// the air over Rajasthan: dust in all of it, so the horizon is a pale warm white and the blue only comes through overhead. a, b: colour of the haze away from the sun and towards it, z, m: sky overhead and halfway down, amb: colour of the light in the shade (pale ground and walls throw warm light back into it), cir: thin high cloud
export const DUSTY = {
  day: { a: [.95, .925, .87], b: [1.62, 1.46, 1.22], z: [.29, .43, .68], m: [.68, .79, .90], exp: 1.15, haze: .00085, k: [.93, 1, 1.07], amb: [1.34, 1.08, .84], cir: .55 },
  late: { a: [.90, .835, .73], b: [2.0, 1.52, .98], z: [.30, .40, .59], m: [.72, .77, .82], exp: 1.2, haze: .00095, k: [.94, 1, 1.06], amb: [1.26, 1.06, .84], cir: .5 },
  sunset: { a: [.66, .49, .39], b: [2.3, 1.22, .55], z: [.21, .27, .43], m: [.62, .52, .48], exp: 1.32, haze: .0009, k: [.95, 1, 1.05], amb: [1.26, 1.0, .82], cir: .8 },
  night: { a: [.052, .045, .038], b: [.075, .070, .066], z: [.0050, .0065, .0115], m: [.020, .021, .025], haze: .001, k: [.97, 1, 1.03], amb: [1.9, 1.8, 1.75], cir: .3 },
};
// Delhi: less dust in it than the desert, so more blue overhead, a greyer horizon and crisper shade
export const DELHI = {
  day: { ...DUSTY.day, a: [.80, .83, .86], b: [1.45, 1.36, 1.22], z: [.17, .32, .64], m: [.50, .66, .86], haze: .00042, amb: [1.12, 1.03, .94], cir: .5, exp: 1.02 },
  late: { ...DUSTY.late, a: [.78, .77, .75], b: [1.85, 1.45, 1.0], z: [.20, .32, .58], m: [.58, .68, .80], haze: .00048, amb: [1.12, 1.03, .92], cir: .5 },
  sunset: { ...DUSTY.sunset, a: [.58, .49, .46], b: [2.2, 1.18, .58], z: [.15, .23, .44], m: [.55, .50, .52], haze: .00050, amb: [1.12, 1.0, .92], cir: .8, exp: 1.48 },
  night: { ...DUSTY.night, a: [.105, .080, .060], b: [.12, .095, .075], z: [.0085, .0100, .0165], m: [.042, .036, .036] },
};
LIGHTS.overcast.flat = 1; LIGHTS.overcast.mist = [.6, 5];
const VS = `varying vec3 vD; void main(){ vD = ( modelMatrix * vec4( position, 0.0 ) ).xyz; vec4 p = projectionMatrix * vec4( mat3( viewMatrix ) * vD, 1.0 ); gl_Position = p.xyww; }`;
const FS = TW + GLSL_NOISE + `varying vec3 vD; uniform sampler2D tSky; uniform float rot, gain, disc; uniform float stars; uniform vec2 mist; uniform vec3 tint, sunD, sunC, ground, hazeA, hazeB, amb, zen, mid; uniform float cir, uTime;
void main(){ vec3 d = normalize( vD ); float az = atan( d.z, d.x ) - rot; float u = fract( az / 6.2831853 + 1.0 ); float el = asin( clamp( d.y, 0.0, 1.0 ) ) / 1.5707963;
 vec2 uv = vec2( u, clamp( el, 0.002, 0.998 ) ); vec3 e = textureLod( tSky, uv, 0.0 ).rgb; e = pow( e, vec3( 2.2 ) ); vec3 c = e / max( 1.0 - e, 0.02 ); if ( stars > 0.5 ) c = max( c - 0.42, 0.0 ) * 6.0 + 0.10 + 0.55 * exp( - max( d.y, 0.0 ) * 7.0 ); c *= gain * tint;
 float s = max( dot( d, sunD ), 0.0 ); c += sunC * disc * ( smoothstep( 0.99995, 0.99998, s ) * 60.0 + pow( s, 1800.0 ) * 1.2 + pow( s, 160.0 ) * 0.12 );
 #ifdef DUSTY
 float y = max( d.y, 0.0 ), s2 = s * s; c = mix( zen, mid, exp( - y * 2.4 ) ); c += sunC * ( s2 * s2 * s2 * 0.016 + pow( s, 40.0 ) * 0.035 );
 vec3 hz = mix( hazeA, hazeB, s2 * 0.22 + s2 * s2 * s2 * 0.45 + pow( s, 40.0 ) * 0.33 ); // the colour far things fade into, see skrHaze
 #ifdef ENV
 c *= amb;
 #else
 if ( d.y > 0.03 ) { vec2 q = d.xz / ( d.y + 0.14 ) + uTime * 0.0012; q = vec2( q.x * 0.83 + q.y * 0.56, q.y * 0.83 - q.x * 0.56 ) * vec2( 0.55, 1.5 ); q += 0.9 * vec2( vn( q * 0.8 ), vn( q * 0.8 + 5.0 ) ); float n = vn( q ) * 0.5 + vn( q * 2.6 + 3.0 ) * 0.26 + vn( q * vec2( 6.0, 11.0 ) ) * 0.15 + vn( q * vec2( 15.0, 29.0 ) ) * 0.09; c = mix( c, hz * 1.12, smoothstep( 0.40, 0.86, n ) * cir * smoothstep( 0.03, 0.3, d.y ) ); }
 #endif
 c = mix( c, hz, 0.95 * exp( - y * 6.0 ) + 0.05 );
 #ifndef ENV
 if ( d.y < 0.0 ) c = hz;
 #endif
 #else
 c = mix( hazeA, c, smoothstep( -0.01, 0.10, d.y ) * 0.75 + 0.25 );
 #endif
 c = mix( c, hazeA * 1.03, mist.x * exp( - max( d.y, 0.0 ) * mist.y ) );
 #if ! defined( DUSTY ) || defined( ENV )
 if ( d.y < 0.0 ) c = mix( c, ground, smoothstep( 0.0, -0.06, d.y ) );
 #endif
 gl_FragColor = vec4( tw( c ), 1.0 ); }`;
export async function buildSky(R, scene, id, sunAz, groundAlbedo) {
  const L = LIGHTS[id] || LIGHTS.day; MODE.night = !!L.night; MODE.wet = !!L.wet; U.uFlood.value.setRGB(...(L.night ? (L.wet ? [6.4, 5.1, 3.5] : [6.2, 5.6, 4.7]) : [0, 0, 0])); U.uHead.value.setRGB(...(L.night ? [640, 600, 530] : [0, 0, 0])); const meta = (await loadJSON('sky/sky.json'))[L.file], tex = await loadTex(`sky/${L.file}.webp`, { srgb: false, aniso: 1 }); tex.wrapS = THREE.RepeatWrapping; tex.generateMipmaps = false; tex.minFilter = THREE.LinearFilter;
  const el = L.el * Math.PI / 180, dir = new THREE.Vector3(Math.cos(sunAz) * Math.cos(el), Math.sin(el), Math.sin(sunAz) * Math.cos(el)); U.uSun.value.copy(dir);
  const tint = new THREE.Color(...(L.tint || [1, 1, 1])); const hor = new THREE.Color(...meta.hor).multiply(tint).multiplyScalar(L.sky), sun = new THREE.Color(...L.sun), skyE = new THREE.Color(...meta.skyE).multiply(tint).multiplyScalar(L.night || L.storm ? L.sky : 1);
  U.uHazeA.value.copy(hor).lerp(skyE.clone().multiplyScalar(.36), .35); U.uHazeB.value.copy(sun).multiplyScalar(L.flat ? .3 : .22 + .06 * (L.gold || 0)).add(hor); U.uGold.value = MODE.city || MODE.lab ? 0 : L.gold || 0; U.uHaze.value.set(L.haze, 0.006, 0); U.uHazeK.value.set(...(L.k || [1, 1, 1])); const D = MODE.lab ? (L.night ? (MODE.lab === 'beat' ? BEAT_SKY : NEON_SKY) : null) : MODE.city ? ((MODE.delhi ? DELHI : DUSTY)[id]) : null; if (D) { U.uHazeA.value.setRGB(...D.a); U.uHazeB.value.setRGB(...D.b); U.uHaze.value.x = D.haze; U.uHazeK.value.set(...D.k); }
  const ga = groundAlbedo[0] * .3 + groundAlbedo[1] * .6 + groundAlbedo[2] * .1, g = new THREE.Color(...groundAlbedo.map((v) => v * .35 + ga * .65)).multiply(sun.clone().multiplyScalar(dir.y).add(skyE)).multiplyScalar(1 / Math.PI);
  const un = { uTW: U.uTW, tSky: { value: tex }, rot: { value: sunAz - meta.az }, gain: { value: L.sky }, disc: { value: L.flat ? 0 : L.night ? 4 : 1 }, tint: { value: tint }, stars: { value: L.night ? 1 : 0 }, sunD: { value: dir }, sunC: { value: sun }, ground: { value: g }, hazeA: { value: U.uHazeA.value }, hazeB: { value: U.uHazeB.value }, amb: { value: new THREE.Vector3(...(D?.amb || [1, 1, 1])) }, zen: { value: new THREE.Vector3(...(D?.z || [0, 0, 0])) }, mid: { value: new THREE.Vector3(...(D?.m || [0, 0, 0])) }, cir: { value: D?.cir || 0 }, uTime: U.uTime, mist: { value: new THREE.Vector2(...(L.mist || [0, 1])) } };
  const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: un, defines: D ? { DUSTY: '' } : {}, side: THREE.BackSide, depthWrite: false, toneMapped: false }); const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), mat); mesh.frustumCulled = false; mesh.renderOrder = 6; scene.add(mesh);
  const es = new THREE.Scene(), m2 = mat.clone(); m2.defines = { ...mat.defines, ENV: '' }; m2.uniforms = { ...un, disc: { value: 0 } }; m2.vertexShader = `varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }`; es.add(new THREE.Mesh(new THREE.SphereGeometry(10, 48, 32), m2)); let rt; const relight = (R) => { rt?.dispose(); const pm = new THREE.PMREMGenerator(R); rt = pm.fromScene(es, 0, .1, 100); scene.environment = rt.texture; pm.dispose(); }; relight(R);
  const light = new THREE.DirectionalLight(sun, 1); light.castShadow = true; scene.add(light, light.target);
  // lightning: k lifts the sky and the light for an instant
  const flash = (k) => { un.gain.value = L.sky * (1 + 3.2 * k); light.intensity = 1 + 9 * k; scene.environmentIntensity = 1 + 1.6 * k; };
  return { L, D, id, dir, flash, mesh, light, relight, sunColor: sun, dispose() { tex.dispose(); m2.dispose(); es.children[0].geometry.dispose(); rt.dispose(); mat.dispose(); mesh.geometry.dispose(); light.shadow.dispose(); } };
}
