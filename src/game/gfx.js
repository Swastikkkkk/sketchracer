// Shared rendering glue: shader chunk changes (aerial haze, baked far shadows, live reflections) and loaders.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';

export const U = { // uniforms shared by every material
  uBake: { value: null }, uCtl: { value: null }, uTime: { value: 0 }, uCube: { value: null }, uCubeOn: { value: 0 }, uSun: { value: new THREE.Vector3(0, 1, 0) }, uHazeA: { value: new THREE.Color() }, uHazeB: { value: new THREE.Color() }, uHaze: { value: new THREE.Vector3(0.0003, 0.01, 0) },
  uHP: { value: Array.from({ length: 4 }, () => new THREE.Vector3(0, -999, 0)) }, uHD: { value: Array.from({ length: 4 }, () => new THREE.Vector3(0, 0, 1)) }, uFlood: { value: new THREE.Color(0, 0, 0) }, uHead: { value: new THREE.Color(0, 0, 0) },
  uShC: { value: new THREE.Vector3() }, uCam: { value: new THREE.Vector3() }, uWind: { value: 1 },
};
export const MODE = { night: false, wet: false };
const C = THREE.ShaderChunk;
C.common += /* glsl */`
#ifdef SKR
varying vec3 vW;
#endif
`;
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
uniform vec3 uSun, uHazeA, uHazeB, uHaze, uCam;
vec3 skrHaze( vec3 c, vec3 w ) {
  vec3 d = w - uCam; float l = length( d ); d /= max( l, 1e-3 );
  float h = max( 0.0, ( uCam.y + w.y ) * 0.5 - uHaze.z ); float f = 1.0 - exp( - pow( l * uHaze.x, 1.18 ) * exp( - h * uHaze.y * 0.25 ) );
  float s = max( dot( d, uSun ), 0.0 ); vec3 a = mix( uHazeA, uHazeB, pow( s, 6.0 ) * 0.75 + pow( s, 64.0 ) * 0.5 );
  return mix( c, a, clamp( f, 0.0, 0.985 ) );
}
#endif
`;
C.fog_fragment = `
#ifdef SKR
  gl_FragColor.rgb = skrHaze( gl_FragColor.rgb, vW );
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
uniform sampler2D uBake; uniform vec3 uShC;
#ifdef NIGHT
uniform vec3 uHP[ 4 ], uHD[ 4 ], uFlood, uHead;
#endif
float skrSun( float near ) { // r: terrain+trees, g: terrain only
  vec2 b = texture2D( uBake, vW.xz / ${'WORLD'}.0 + 0.5 ).rg; vec2 o = abs( vW.xz + 0.0 - uShC.xy ); float r = max( o.x, o.y );
  return mix( near * smoothstep( 0.0, 0.6, b.g + 0.15 ), b.r, smoothstep( uShC.z * 0.8, uShC.z * 0.97, r ) );
}
#endif
`.replace('WORLD', '2560');
C.lights_fragment_begin = C.lights_fragment_begin.replace(/(directLight\.color \*= )(\( directLight\.visible && receiveShadow \) \? getShadow\( directionalShadowMap[^;]+: 1\.0)( ?);/, (m, a, b) => `#ifdef SKR
  { float skrN = ${b}; directLight.color *= skrSun( skrN ); }
#else
  ${a}${b};
#endif
`);
// night: baked floodlight pools plus up to four pairs of headlights, all through the full BRDF
C.lights_fragment_begin = C.lights_fragment_begin.replace('#if defined( RE_IndirectDiffuse )', /* glsl */`
#if defined( NIGHT ) && defined( RE_Direct ) && defined( USE_SHADOWMAP )
{
  float fl = texture2D( uBake, vW.xz / 2560.0 + 0.5 ).b; vec3 lp = vec3( 0.0, 15.0 - ( vW.y - uCam.y ) * 0.3, 0.0 );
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
#endif
vec3 getIBLRadiance(`).replace('vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );', `
vec4 envMapColor = textureLod( envMap, envMapRotation * reflectVec, roughnessToMip( roughness ) );
#ifdef SKR_CUBE
envMapColor.rgb = mix( envMapColor.rgb, textureLod( uCube, vec3( - reflectVec.x, reflectVec.yz ), pow( roughness, 0.7 ) * 6.5 ).rgb, uCubeOn );
#endif`);

// register a material with the shared hooks. o: { car, cube, vert:[pars,begin], frag:[pars, map], uniforms, key }
export function skr(m, o = {}) {
  m.defines = { ...(m.defines || {}), SKR: '' }; if (MODE.night) m.defines.NIGHT = o.car ? 2 : 4; if (o.car) m.defines.SKR_CAR = ''; if (o.cube) m.defines.SKR_CUBE = '';
  m.onBeforeCompile = (s) => { Object.assign(s.uniforms, U, o.uniforms || {}); if (o.vert) { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + o.vert[0]); s.vertexShader = s.vertexShader.replace(o.vert[2] || '#include <begin_vertex>', (o.vert[2] ? '' : '') + o.vert[1]); }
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
export const loadImg = async (p) => { const r = await fetch(base + p); if (!r.ok) throw new Error('asset ' + p); return createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }); };
export async function loadTex(p, { srgb = true, repeat = false, aniso = 8, flip = true } = {}) {
  const r = await fetch(base + p); const im = await createImageBitmap(await r.blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none', imageOrientation: flip ? 'flipY' : 'none' }); const t = new THREE.Texture(im); t.flipY = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = aniso; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; return t;
}
const cv = (w, h) => (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h }));
export async function loadArray(list, size, srgb, h = size, alpha = false) {
  const data = new Uint8Array(size * h * 4 * list.length); const c = cv(size, h), x = c.getContext('2d', { willReadFrequently: true });
  const ims = await Promise.all(list.map(loadImg)); ims.forEach((im, i) => { x.clearRect(0, 0, size, h); x.drawImage(im, 0, 0, size, h); data.set(x.getImageData(0, 0, size, h).data, i * size * h * 4); im.close(); });
  const t = new THREE.DataArrayTexture(data, size, h, list.length); t.format = THREE.RGBAFormat; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = alpha ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}
export const loadJSON = (p) => fetch(base + p).then((r) => r.json());
let gl; export const loadGLB = (p) => { if (!gl) { gl = new GLTFLoader(); gl.setMeshoptDecoder(MeshoptDecoder); } return gl.loadAsync(base + p); };
export function canvasTex(w, h, draw, opt = {}) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (opt.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; }
export class Geo { // tiny indexed mesh builder
  constructor(...extra) { this.p = []; this.n = []; this.u = []; this.i = []; this.x = extra.map(() => []); this.names = extra; }
  v(x, y, z, nx, ny, nz, u, v, ...e) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); e.forEach((q, k) => this.x[k].push(q)); return this.p.length / 3 - 1; }
  q(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  build(normals) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2)); this.names.forEach((n, k) => g.setAttribute(n, new THREE.Float32BufferAttribute(this.x[k], this.x[k].length / (this.p.length / 3)))); g.setIndex(this.i); if (normals) g.computeVertexNormals(); return g; }
}

// a mesh that exists only for the shadow pass
export function shadowOnly(mesh) { const g = mesh.geometry; if (g.isInstancedBufferGeometry) { mesh.onBeforeRender = () => { g.instanceCount = 0; }; mesh.onBeforeShadow = () => { g.instanceCount = mesh.live || 0; }; mesh.onAfterRender = mesh.onAfterShadow = () => { g.instanceCount = mesh.live || 0; }; } else { const c = g.clone(); c.index = g.index; for (const k in g.attributes) c.setAttribute(k, g.attributes[k]); const n = c.index ? c.index.count : c.attributes.position.count; mesh.geometry = c; mesh.onBeforeRender = () => c.setDrawRange(0, 0); mesh.onBeforeShadow = () => c.setDrawRange(0, n); } mesh.castShadow = true; mesh.receiveShadow = false; return mesh; }
