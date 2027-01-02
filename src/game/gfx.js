// Shared rendering glue: shader chunk changes (aerial haze, baked far shadows, live reflections) and loaders.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const U = { // uniforms shared by every material
  uBake: { value: null }, uBO: { value: new THREE.Vector3(0, 0, 2560) }, // uBO: centre and size of the baked map in the city
  uGold: { value: 0 }, // a low sun: how far its light spreads through the air
  uSnow: { value: 0 }, uCtl: { value: null }, uMac: { value: null }, // uMac: painted ground colour, rgb linear albedo, a = bare soil, uv = xz / 2560 + .5
  uTime: { value: 0 }, uCld: { value: new THREE.Vector4(0, 1 / 420, 0, 0) }, // shadows of the clouds: depth, scale, drift
  uHazeK: { value: new THREE.Vector3(1, 1, 1) }, uCube: { value: null }, uCubeOn: { value: 0 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uHazeA: { value: new THREE.Color() }, uHazeB: { value: new THREE.Color() }, uHaze: { value: new THREE.Vector3(0.0003, 0.01, 0) },
  uHP: { value: Array.from({ length: 4 }, () => new THREE.Vector3(0, -999, 0)) }, uHD: { value: Array.from({ length: 4 }, () => new THREE.Vector3(0, 0, 1)) }, uFlood: { value: new THREE.Color(0, 0, 0) }, uHead: { value: new THREE.Color(0, 0, 0) },
  uTW: { value: 0 }, uNS: { value: null }, uNM: { value: new THREE.Matrix4() }, uNT: { value: 1 / 1024 }, uShC: { value: new THREE.Vector3() }, uCam: { value: new THREE.Vector3() }, uWind: { value: 1 },
};
// The main pass stores colour as c / ( 1 + max ), undone after the multisample resolve. Averaging that instead of raw HDR keeps an edge between a highlight
// and a dark wall smooth: one bright sample no longer turns the whole pixel white. Off (0) while rendering reflection probes. Additive effects blend with 1 - src.
export const TW = 'uniform float uTW; vec3 tw( vec3 c ) { return c / ( 1.0 + uTW * max( c.r, max( c.g, c.b ) ) ); }\n';
export const MODE = { night: false, wet: false, city: false, lab: null }; // lab: which of the Lab's highways this is
const C = THREE.ShaderChunk;
C.common += /* glsl */`
#ifdef SKR
varying vec3 vW;
#ifdef CITY
varying float vCY;
#endif
#endif
`;
C.uv_vertex += '\n#if defined( SKR ) && defined( CITY )\n vCY = 0.6;\n#endif\n';
C.project_vertex += /* glsl */`
#ifdef SKR
  vec4 skrW = vec4( transformed, 1.0 );
  #ifdef USE_INSTANCING
  skrW = instanceMatrix * skrW;
  #endif
  vW = ( modelMatrix * skrW ).xyz;
#endif
`;
C.fog_pars_fragment = /* glsl */`
#ifdef SKR
${TW}uniform vec3 uSun, uHazeA, uHazeB, uHaze, uHazeK, uCam; uniform float uGold;
vec3 skrHaze( vec3 c, vec3 w ) {
  vec3 d = w - uCam; float l = length( d ); d /= max( l, 1e-3 );
  float h = max( 0.0, ( uCam.y + w.y ) * 0.5 - uHaze.z ); vec3 f = 1.0 - exp( - pow( l * uHaze.x, 1.18 ) * exp( - h * uHaze.y * 0.25 ) * uHazeK ); // blue scatters first: dark hills turn blue, snow turns warm
  float s = max( dot( d, uSun ), 0.0 );
  #ifdef CITY
  float s2 = s * s; vec3 a = mix( uHazeA, uHazeB, s2 * 0.22 + s2 * s2 * s2 * 0.45 + pow( s, 40.0 ) * 0.33 ); // dust throws most light forward, some of it wide
  #else
  vec3 a = mix( uHazeA, uHazeB, min( pow( s, 6.0 ) * 0.75 + pow( s, 64.0 ) * 0.5 + uGold * s * s * 0.28, 1.3 ) ); f = mix( f, 1.0 - ( 1.0 - f ) * ( 1.0 - f ), uGold * s * s ); // against a low sun the air itself shines
  #endif
  return mix( c, a, min( f, vec3( 0.985 ) ) );
}
#endif
`;
C.fog_fragment = `
#ifdef SKR
  gl_FragColor.rgb = tw( skrHaze( gl_FragColor.rgb, vW ) );
  #ifdef SKR_CAR
  gl_FragColor.a = 0.0;
  #endif
  #ifdef SKR_WETA
  gl_FragColor.a = 1.0 - 0.5 * skrWetA;
  #endif
#endif
`;
C.fog_vertex = ''; C.fog_pars_vertex = '';
C.shadowmap_pars_fragment += /* glsl */`
#ifdef SKR
uniform sampler2D uBake; uniform vec3 uShC, uBO; uniform vec4 uCld;
float cldH( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
float cldN( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( cldH( i ), cldH( i + vec2( 1, 0 ) ), f.x ), mix( cldH( i + vec2( 0, 1 ) ), cldH( i + vec2( 1, 1 ) ), f.x ), f.y ); }
float cloud() { if ( uCld.x < 0.01 ) return 1.0; vec2 p = ( vW.xz - uSun.xz / max( uSun.y, 0.2 ) * vW.y ) * uCld.y + uCld.zw; float n = cldN( p ) * 0.62 + cldN( p * 2.7 + 3.1 ) * 0.26 + cldN( p * 6.9 + 8.2 ) * 0.12; return 1.0 - uCld.x * smoothstep( 0.53, 0.69, n ); }
#ifdef NIGHT
uniform vec3 uHP[ 4 ], uHD[ 4 ], uFlood, uHead;
#endif
#ifdef FAR
varying float vSV;
#endif
#if defined( CITY ) && defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 0
// two sun maps: a small sharp one round the camera, drawn every frame, and the wide one, drawn when the camera has moved on
uniform highp sampler2DShadow uNS; uniform mat4 uNM; uniform float uNT;
float cityShadow( sampler2DShadow m, vec2 sz, float k, float bias, float rad, vec4 co ) {
  vec3 n = vec3( 0.0 );
  #ifndef FLAT_SHADED
  n = normalize( ( vec4( vNormal, 0.0 ) * viewMatrix ).xyz ); n *= sign( dot( n, uSun ) );
  #endif
  vec3 p = ( uNM * vec4( vW + n * 0.035, 1.0 ) ).xyz; vec2 e2 = abs( p.xy - 0.5 ); float e = smoothstep( 0.49, 0.42, max( e2.x, e2.y ) ) * step( p.z, 1.0 ), s = 1.0;
  if ( e < 1.0 ) s = getShadow( m, sz, k, bias, rad, co );
  if ( e > 0.0 ) { float a = interleavedGradientNoise( gl_FragCoord.xy ) * PI2, z = p.z - 0.0003, r = uNT * 1.5; vec2 u = vec2( cos( a ), sin( a ) ) * r, v = vec2( - u.y, u.x ); s = mix( s, ( texture( uNS, vec3( p.xy, z ) ) + texture( uNS, vec3( p.xy + u, z ) ) + texture( uNS, vec3( p.xy - u, z ) ) + texture( uNS, vec3( p.xy + v, z ) ) + texture( uNS, vec3( p.xy - v, z ) ) ) * 0.2, e ); }
  return s;
}
#endif
float skrSun( float near ) { // r: terrain+trees, g: terrain only
  #ifdef FAR
  return vSV;
  #endif
  #ifdef LANDMARK
  return near;
  #endif
  #ifdef CITY
  { vec2 cq = vW.xz; // the map holds how high the shadow of the city reaches at each spot
    #ifdef CITYWALL
    cq += vN.xz * 2.6;
    #endif
    float top = texture2D( uBake, ( cq - uBO.xy ) / uBO.z + 0.5 ).r * 127.5, lit = smoothstep( top - 1.0, top + 1.0, vCY ); vec2 co = abs( vW.xz - uShC.xy ); return mix( near * mix( 1.0, lit, smoothstep( 24.0, 36.0, top ) ), lit, smoothstep( uShC.z * 0.8, uShC.z * 0.97, max( co.x, co.y ) ) ); }
  #endif
  vec2 b = texture2D( uBake, vW.xz / ${'WORLD'}.0 + 0.5 ).rg; vec2 o = abs( vW.xz + 0.0 - uShC.xy ); float r = max( o.x, o.y );
  return mix( near * smoothstep( 0.0, 0.6, b.g + 0.15 ), b.r, smoothstep( uShC.z * 0.8, uShC.z * 0.97, r ) );
}
#endif
`.replace('WORLD', '2560');
C.lights_fragment_begin = C.lights_fragment_begin.replace(/(directLight\.color \*= )(\( directLight\.visible && receiveShadow \) \? getShadow\( directionalShadowMap[^;]+: 1\.0)( ?);/, (m, a, b) => `#ifdef SKR
  {
  #ifdef CITY
  #define getShadow cityShadow
  #endif
  float skrN = ${b}; directLight.color *= skrSun( skrN ) * cloud(); }
#else
  ${a}${b};
#endif
`);
// car normals are sampled inside the triangle: at panel gaps thinner than a pixel, extrapolated ones made strings of bright dots
for (const k of ['normal_pars_fragment', 'normal_pars_vertex']) C[k] = C[k].replace('varying vec3 vNormal;', '#ifdef SKR_CAR\n centroid varying vec3 vNormal;\n#else\n varying vec3 vNormal;\n#endif');
// night: baked floodlight pools plus up to four pairs of headlights, all through the full BRDF
C.lights_fragment_begin = C.lights_fragment_begin.replace('#if defined( RE_IndirectDiffuse )', /* glsl */`
#if defined( NIGHT ) && defined( RE_Direct ) && defined( USE_SHADOWMAP )
{
  
  #ifdef CITY
  float fl = texture2D( uBake, ( vW.xz - uBO.xy ) / uBO.z + 0.5 ).b * smoothstep( 9.0, 5.0, vCY );
  #else
  float fl = texture2D( uBake, vW.xz / 2560.0 + 0.5 ).b;
  #endif
  vec3 lp = vec3( 0.0, 15.0 - ( vW.y - uCam.y ) * 0.3, 0.0 );
  if ( fl > 0.004 ) { directLight.visible = true; directLight.direction = normalize( ( viewMatrix * vec4( normalize( vec3( 0.32 * sin( vW.x * 0.05 ), 1.0, 0.32 * cos( vW.z * 0.05 ) ) ), 0.0 ) ).xyz ); directLight.color = uFlood * fl; RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); reflectedLight.directDiffuse += uFlood * fl * 0.07 * material.diffuseColor; }
  for ( int i = 0; i < NIGHT; i ++ ) { vec3 L = uHP[ i ] - vW; float d2 = dot( L, L ); if ( d2 > 12000.0 ) continue; float d = sqrt( d2 ); L /= d; float c = dot( - L, uHD[ i ] ); float cone = smoothstep( 0.80, 0.985, c ); if ( cone <= 0.0 ) continue; directLight.direction = normalize( ( viewMatrix * vec4( L, 0.0 ) ).xyz ); directLight.color = uHead * cone * cone / ( 14.0 + d2 * 0.55 ) * smoothstep( 110.0, 70.0, d ); RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight ); }
}
#endif
#if defined( RE_IndirectDiffuse )`);
if (!C.lights_fragment_begin.includes('uFlood')) console.warn('night hook missing');
if (!C.lights_fragment_begin.includes('skrSun')) console.warn('shadow hook missing');
C.envmap_physical_pars_fragment = C.envmap_physical_pars_fragment.replace('vec3 getIBLRadiance(', `
#ifdef SKR_CUBE
uniform samplerCube uCube; uniform float uCubeOn;
float skN( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); vec4 h = fract( sin( vec4( dot( i, vec2( 12.99, 78.23 ) ), dot( i + vec2( 1, 0 ), vec2( 12.99, 78.23 ) ), dot( i + vec2( 0, 1 ), vec2( 12.99, 78.23 ) ), dot( i + 1.0, vec2( 12.99, 78.23 ) ) ) ) * 43758.55 ); return mix( mix( h.x, h.y, f.x ), mix( h.z, h.w, f.x ), f.y ); }
// where no live reflection is drawn, bodywork still mirrors what it drives past: a dark, uneven skyline that slides along the flanks, and the road below with its pale edge
vec3 skSkyline( vec3 c, vec3 r, float ro ) { float l = max( length( r.xz ), 0.001 ); vec2 a = r.xz / l, w = cameraPosition.xz + a * 24.0; float y = r.y / l, th = 0.07 + 0.30 * skN( w * 0.085 ) * skN( w * 0.031 + 7.0 ) + 0.07 * skN( w * 0.45 ), s = 0.02 + ro * 0.5; c *= mix( 1.0, 0.20 + 0.10 * skN( w * 0.9 ), smoothstep( th + s, th - s, y ) * smoothstep( - 0.03 - s, 0.02, y ) ); if ( y < 0.0 ) { vec2 g = cameraPosition.xz + a * min( 0.6 / max( - y, 0.02 ), 30.0 ); c *= 0.42 + 0.35 * skN( g * 0.55 ); } return c; }
#endif
vec3 getIBLRadiance(`).replace('vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );', `
vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );
#ifdef SKR_CUBE
if ( uCubeOn < 0.5 ) envMapColor.rgb = skSkyline( envMapColor.rgb, vec3( reflectVec ), roughness );
envMapColor.rgb = mix( envMapColor.rgb, textureLod( uCube, vec3( - reflectVec.x, reflectVec.yz ), pow( roughness, 0.7 ) * 6.5 ).rgb, uCubeOn );
#endif`);

// register a material with the shared hooks. o: { car, cube, vert:[pars,begin], frag:[pars, map], uniforms, key }
export function skr(m, o = {}) {
  m.defines = { ...(m.defines || {}), SKR: '' }; if (MODE.city) m.defines.CITY = ''; if (MODE.night) m.defines.NIGHT = o.car ? 2 : 4; if (o.car) m.defines.SKR_CAR = ''; if (o.cube) m.defines.SKR_CUBE = '';
  m.skrU = o.uniforms; m.onBeforeCompile = (s) => { Object.assign(s.uniforms, U, o.uniforms || {}); if (o.vert) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + o.vert[0]); s.vertexShader = s.vertexShader.replace(o.vert[2] || '#include <begin_vertex>', (o.vert[2] ? '' : '') + o.vert[1]); }
    if (o.nvert) s.vertexShader = s.vertexShader.replace('#include <beginnormal_vertex>', o.nvert);
    if (o.frag) { s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + o.frag[0]); s.fragmentShader = s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\n' + o.frag[1]); }
    for (const [a, b] of o.rep || []) { if (!s.fragmentShader.includes(a)) console.warn('missing', a); s.fragmentShader = s.fragmentShader.replace(a, b); } };
  const key = o.key || 'skr'; m.customProgramCacheKey = () => key; return m;
}
export const GLSL_NOISE = /* glsl */`
float h21( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
float vn( vec2 p ) { vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h21( i ), h21( i + vec2( 1, 0 ) ), f.x ), mix( h21( i + vec2( 0, 1 ) ), h21( i + vec2( 1, 1 ) ), f.x ), f.y ); }
`;

const base = (import.meta.env?.BASE_URL || '/') + 'a/';
// One download per file, shared by everyone who asks. A file that hangs for four seconds is asked for a second time past the browser's cache, where a repeat would queue behind the stuck one; the first to arrive wins
const got = new Map(), pull = (url, low) => new Promise((ok, no) => {
  const A = []; let open = 0, done = false; const go = (o) => { const c = new AbortController(); A.push(c); open++; fetch(url, { ...o, signal: c.signal }).then((r) => (r.ok ? r.blob() : Promise.reject(new Error('asset ' + url)))).then((b) => { if (done) return; done = true; clearTimeout(t); for (const q of A) if (q !== c) q.abort(); ok(b); }, (e) => { if (--open || done) return; if (A.length < 2) return again(); done = true; no(e); }); };
  const again = () => { clearTimeout(t); if (!done && A.length < 2) go({ cache: 'no-store' }); }, t = setTimeout(again, low ? 20000 : 4000); go(low ? { priority: 'low' } : {}); });
export const grab = (p, low) => { let g = got.get(p); if (!g) { g = pull(base + p + '?v=' + __ART__, low); got.set(p, g); g.then(() => setTimeout(() => got.delete(p), 20000), () => got.delete(p)); } return g; };
export const loadImg = async (p) => createImageBitmap(await grab(p), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
export async function loadTex(p, { srgb = true, repeat = false, aniso = 8, flip = true } = {}) {
  const im = await createImageBitmap(await grab(p), { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: flip ? 'flipY' : 'none' }); const t = new THREE.Texture(im); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; return t;
}
const cv = (w, h) => (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h }));
export async function loadArray(list, size, srgb, h = size, alpha = false) {
  const data = new Uint8Array(size * h * 4 * list.length); const c = cv(size, h), x = c.getContext('2d', { willReadFrequently: true });
  const ims = await Promise.all(list.map(loadImg)); ims.forEach((im, i) => { x.clearRect(0, 0, size, h); x.drawImage(im, 0, 0, size, h); data.set(x.getImageData(0, 0, size, h).data, i * size * h * 4); im.close(); });
  const t = new THREE.DataArrayTexture(data, size, h, list.length); t.format = THREE.RGBAFormat; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = alpha ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
export const loadJSON = (p) => fetch(base + p + '?v=' + __ART__).then((r) => r.json());
let gl; export const loadGLB = (p) => { if (!gl) { gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder); } return gl.loadAsync(base + p); };
export function canvasTex(w, h, draw, opt = {}) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (opt.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
export class Geo { // tiny indexed mesh builder
  constructor(...extra) { this.p = []; this.n = []; this.u = []; this.i = []; this.x = extra.map(() => []); this.names = extra; }
  v(x, y, z, nx, ny, nz, u, v, ...e) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); e.forEach((q, k) => this.x[k].push(q)); return this.p.length / 3 - 1; }
  q(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  build(normals) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); this.names.forEach((n, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(this.x[k], this.x[k].length / (this.p.length / 3)))); g.setIndex(this.i); if (normals) g.computeVertexNormals(); return g; }
}

// layers: 0 is seen by everything, 1 is left out of the reflection probe, 2 is drawn into shadows only
export const L_VIEW = 1, L_SHADOW = 2;
export const viewOnly = (o) => { o.traverse((m) => m.layers.set(L_VIEW)); return o; };
// a mesh that exists only for the shadow pass
export function shadowOnly(mesh) { mesh.layers.set(L_SHADOW); mesh.castShadow = true; mesh.receiveShadow = false; return mesh; }
// instanced casters get their own depth material: sharing three's with plain meshes makes it look the program up again at every switch
const DM = [0, 1].map(() => new THREE.MeshDepthMaterial()); export const instDepth = (m) => { m.customDepthMaterial = DM[m.instanceColor ? 1 : 0]; return m; };

// static geometry collector: everything added lands in one mesh per square of the map, so a sector is one draw call
export class Batch {
  constructor(cell, names = []) { this.cell = cell; this.names = names; this.b = new Map(); }
  at(x, z) { const k = Math.floor(x / this.cell) + ',' + Math.floor(z / this.cell); let s = this.b.get(k); if (!s) this.b.set(k, (s = { p: [], n: [], i: [], x: this.names.map(() => []) })); return s; }
  // g: indexed or plain geometry, m: optional matrix, ex: per-attribute constant arrays, key: [x, z] deciding the sector
  add(g, m, ex, key) {
    const P = g.attributes.position, N = g.attributes.normal, I = g.index, n = P.count, S = this.at(key[0], key[1]), o = S.p.length / 3; if (m) NM.getNormalMatrix(m);
    for (let i = 0; i < n; i++) { V.fromBufferAttribute(P, i); W.fromBufferAttribute(N, i); if (m) { V.applyMatrix4(m); W.applyMatrix3(NM).normalize(); } S.p.push(V.x, V.y, V.z); S.n.push(W.x, W.y, W.z); }
    ex?.forEach((e, k) => { const A = S.x[k]; for (let i = 0; i < n; i++) for (const q of e) A.push(q); }); if (I) for (let i = 0; i < I.count; i++) S.i.push(o + I.getX(i)); else for (let i = 0; i < n; i++) S.i.push(o + i);
  }
  // sizes: components of each extra attribute, stored as normalised bytes
  build(mat, sizes = []) { const out = []; for (const S of this.b.values()) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(S.p), 3)); const q = new Int8Array(S.n.length / 3 * 4); for (let i = 0, j = 0; i < S.n.length; i += 3, j += 4) for (let k = 0; k < 3; k++) q[j + k] = Math.round(S.n[i + k] * 127); g.setAttribute('normal', new THREE.BufferAttribute(q, 4, true)); this.names.forEach((nm, k) => g.setAttribute(nm, new THREE.BufferAttribute(Uint8Array.from(S.x[k], (v) => Math.round(v * 255)), sizes[k], true))); g.setIndex(new THREE.BufferAttribute(S.p.length / 3 > 65535 ? new Uint32Array(S.i) : new Uint16Array(S.i), 1)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat); m.receiveShadow = true; out.push(m); } this.b.clear(); return out; }
}
const V = new THREE.Vector3(), W = new THREE.Vector3(), NM = new THREE.Matrix3();
// free what a scene graph holds on the GPU. Materials are left to the garbage collector so their programs stay compiled for the next circuit
export function freeScene(root) { const T = new Set(), tex = (t) => t?.isTexture && !t.isRenderTargetTexture && T.add(t); root.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); for (const m of o.material ? [o.material].flat() : []) { for (const k in m) tex(m[k]); for (const u of [m.uniforms, m.skrU]) for (const k in u || {}) if (!(k in U)) tex(u[k]?.value); } }); for (const t of T) drop(t); }
// texture and its copy in main memory
export const drop = (t) => { if (!t) return; t.dispose(); if (t.keep) return; /* made by code once, used by every circuit */ t.image?.close?.(); if (t.isDataTexture || t.isDataArrayTexture) t.source.data = null; };
