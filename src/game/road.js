// Asphalt, markings, kerbs, and dynamic skid marks.
import * as THREE from 'three';
import { kerbY } from './track.js';
import { skr, loadTex, GLSL_NOISE, Geo } from './gfx.js';
export async function buildRoad(track, scene, sky) {
  const [ad, an] = await Promise.all([loadTex('tex/asphalt_d.webp', { srgb: false, repeat: true, aniso: 16 }), loadTex('tex/asphalt_n.webp', { srgb: false, repeat: true, aniso: 8 })]); const n = track.n, group = new THREE.Group(); scene.add(group);
  const wet = sky.L.wet ? 1 : 0, m = new THREE.MeshStandardMaterial({ roughness: .9, metalness: 0 });
  skr(m, { key: 'road', uniforms: { uAD: { value: ad }, uAN: { value: an }, uWet: { value: wet }, uLen: { value: track.length }, uKind: { value: track.def.biome === 'desert' ? 1 : 0 } }, vert: ['attribute vec4 aR; varying vec4 vR; varying vec3 vNW;', '#include <begin_vertex>\n vR = aR; vNW = normal;'],
    frag: [GLSL_NOISE + 'uniform sampler2D uAD, uAN; uniform float uWet, uLen, uKind; varying vec4 vR; varying vec3 vNW; vec3 rN; float rR;', /* glsl */`{
  float d = vR.x, s = vR.y, hw = vR.z, ln = vR.w; float dist = distance( vW, uCam ), far = smoothstep( 8.0, 70.0, dist ); vec2 p = vW.xz;
  vec3 t1 = texture2D( uAD, p * 0.42 ).rgb, t2 = texture2D( uAD, p * 0.047 ).rgb, t3 = texture2D( uAD, p.yx * 0.0113 ).rgb; vec3 nn = texture2D( uAN, p * 0.42 ).xyz * 2.0 - 1.0;
  float lane = vn( vec2( d * 0.55 + 3.0, s * 0.012 ) ); float grain = mix( t1.b, t1.r, 0.45 );
  float al = 0.092 * ( 0.52 + 0.96 * mix( grain, 0.5, far * 0.75 ) ) * ( 0.80 + 0.42 * t2.g ) * ( 0.80 + 0.40 * t3.r ) * ( 0.9 + 0.2 * lane );
  // resurfaced patches with a sealed seam
  float seg = floor( s / 137.0 ), k = h21( vec2( seg, 3.7 ) ); float patch_ = step( 0.62, k ) * step( abs( s - ( seg + 0.5 ) * 137.0 ), 26.0 + 20.0 * k ); al *= mix( 1.0, 0.78, patch_ );
  float seam = smoothstep( 0.035, 0.012, abs( d - 0.18 * sin( s * 0.011 ) - 0.06 * ( vn( vec2( s * 0.9, 1.0 ) ) - 0.5 ) ) ); al *= 1.0 - 0.45 * seam * ( 1.0 - 0.5 * far );
  // rubbered-in racing line, two tyre tracks
  float g = d - ln; float w1 = exp( - pow( ( g - 0.85 ) / 0.55, 2.0 ) ) + exp( - pow( ( g + 0.85 ) / 0.55, 2.0 ) ) + 0.55 * exp( - pow( g / 2.0, 2.0 ) ); float rub = clamp( w1, 0.0, 1.0 ) * ( 0.55 + 0.45 * vn( vec2( s * 0.05, d * 1.6 ) ) ); al *= 1.0 - 0.46 * rub;
  vec3 c = vec3( al ) * mix( vec3( 0.98, 1.0, 1.03 ), vec3( 1.06, 1.0, 0.93 ), t3.g * 0.6 + uKind * 0.4 );
  float rough = mix( 0.90, 0.70, rub ) - 0.12 * ( t1.g - 0.5 );
  // dust pulled in from the verge
  float e = hw - abs( d ); float dust = smoothstep( 1.1, 0.0, e + ( vn( p * 1.7 ) - 0.5 ) * 0.9 ) * 0.55; c = mix( c, mix( vec3( 0.13, 0.115, 0.08 ), vec3( 0.34, 0.2, 0.12 ), uKind ), dust );
  // paint
  float wear = smoothstep( 0.16, 0.5, vn( p * 3.1 ) * 0.6 + t1.b * 0.7 ); float aw = fwidth( d ) * 0.8 + 0.004; float edge = smoothstep( 0.075 + aw, 0.075 - aw, abs( e - 0.27 ) ); float line = edge;
  float sL = s > uLen * 0.5 ? s - uLen : s; float as = fwidth( sL ) * 0.8 + 0.004;
  if ( sL > -0.2 && sL < 1.4 ) { vec2 q = floor( vec2( d / 0.6, sL / 0.6 ) ); float ck = mod( q.x + q.y, 2.0 ); float in_ = step( 0.0, sL ) * step( sL, 1.2 ) * step( abs( d ), hw - 0.35 ); c = mix( c, mix( vec3( 0.03 ), vec3( 0.72 ), ck ), in_ * 0.93 ); line *= 1.0 - in_; }
  float gs = - sL - 6.0; if ( gs > 0.0 && gs < 100.0 ) { float id = floor( gs / 9.0 ), f = gs - id * 9.0; float side = mod( id, 2.0 ) < 0.5 ? 1.0 : -1.0; float cx = d - side * 2.9; float bar = smoothstep( as, -as, abs( f - 0.5 ) - 0.07 ) * step( abs( cx ), 1.45 ); float arm = smoothstep( aw, -aw, abs( abs( cx ) - 1.38 ) - 0.07 ) * step( 0.43, f ) * step( f, 1.6 ); line = max( line, max( bar, arm ) ); }
  c = mix( c, vec3( 0.70, 0.70, 0.67 ), line * wear * 0.92 ); rough = mix( rough, 0.55, line * wear );
  float pud = uWet * smoothstep( 0.46, 0.72, vn( p * 0.16 ) * 0.65 + 0.35 * vn( p * 0.6 ) + 0.10 * rub + smoothstep( 1.8, 0.2, e ) * 0.2 ); c *= mix( 1.0, 0.55, uWet ); rough = mix( rough, 0.34, uWet * 0.8 ); rough = mix( rough, 0.05, pud ); c *= 1.0 - 0.4 * pud;
  vec3 gN = normalize( vNW ); rN = normalize( gN + vec3( nn.x, 0.0, - nn.y ) * 0.55 * ( 1.0 - far ) * ( 1.0 - 0.95 * pud ) ); rR = clamp( rough, 0.04, 1.0 ); diffuseColor.rgb = c; }`], rep: [['#include <roughnessmap_fragment>', 'float roughnessFactor = rR;'], ['#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( rN, 0.0 ) ).xyz );']] });
  const SEG = 150, W = 12, o = {};
  for (let c = 0; c < n; c += SEG) { const g = new Geo('a', 'b', 'c', 'd'); const M = Math.min(SEG, n - c); const R = [];
    for (let k = 0; k <= M; k++) { const i = (c + k) % n, hw = track.hw[i], s = (c + k) * track.step; o.i = i; o.q = (i + 1) % n; o.u = 0; const nx0 = track.grade[i], b = track.bank[i]; let nx = -track.tx[i] * nx0 - track.tz[i] * b, nz = -track.tz[i] * nx0 + track.tx[i] * b; const l = 1 / Math.hypot(nx, 1, nz);
      for (let e = 0; e <= W; e++) { const d = (e / W * 2 - 1) * hw; o.d = d; g.v(track.x[i] + track.tz[i] * d, track.corridorY(o), track.z[i] - track.tx[i] * d, nx * l, l, nz * l, 0, 0); R.push(d, s, hw, track.line[i]); } }
    for (let k = 0; k < M; k++) for (let e = 0; e < W; e++) { const a = k * (W + 1) + e; g.i.push(a, a + W + 1, a + 1, a + 1, a + W + 1, a + W + 2); }
    g.names = []; const geo = g.build(); geo.setAttribute('aR', new THREE.Float32BufferAttribute(R, 4)); const me = new THREE.Mesh(geo, m); me.receiveShadow = true; me.matrixAutoUpdate = false; group.add(me); }
  // winding check: first triangle must face up
  { const p = group.children[0].geometry, a = p.attributes.position, ix = p.index, v = [0, 1, 2].map((k) => new THREE.Vector3().fromBufferAttribute(a, ix.getX(k))); if (v[1].sub(v[0]).cross(v[2].sub(v[0])).y < 0) for (const c of group.children) { const I = c.geometry.index.array; for (let k = 0; k < I.length; k += 3) { const t = I[k]; I[k] = I[k + 1]; I[k + 1] = t; } } }
  // kerbs
  const km = new THREE.MeshStandardMaterial({ roughness: .62, side: THREE.DoubleSide }); const kc = { alpine: ['0.50,0.012,0.010', '0.66,0.66,0.64'], coast: ['0.02,0.12,0.36', '0.74,0.74,0.72'], desert: ['0.60,0.10,0.02', '0.74,0.72,0.66'] }[track.def.biome];
  skr(km, { key: 'kerb' + track.def.biome, vert: ['varying vec2 vK;', '#include <begin_vertex>\n vK = uv;'], frag: [GLSL_NOISE + 'varying vec2 vK;', `{ float w = fwidth( vK.y ) + 0.01; float b = abs( fract( vK.y / 3.0 ) - 0.5 ) * 3.0; float m = smoothstep( 0.75 - w, 0.75 + w, b ); vec3 c = mix( vec3( ${kc[0]} ), vec3( ${kc[1]} ), m ); float d = vn( vW.xz * 2.3 ) * 0.5 + vn( vW.xz * 7.0 ) * 0.5; c *= 0.72 + 0.4 * d; float rub = smoothstep( 1.1, 0.2, vK.x ) * vn( vec2( vK.y * 0.12, 2.0 ) ); c *= 1.0 - 0.5 * rub; diffuseColor.rgb = c; }`] });
  const g = new Geo(), E = [-.03, 0.12, .35, .75, 1.2, 1.35, 1.42];
  for (const side of [1, -1]) { const A = side > 0 ? track.kL : track.kR; let prev = -1; for (let kk = 0; kk <= n * 3; kk++) { const f = kk / 3, i = Math.floor(f) % n, q = (i + 1) % n, u = f - Math.floor(f), a = A[i] + (A[q] - A[i]) * u; if (a < .12) { prev = -1; continue; } const row = g.p.length / 3, ramp = Math.min(1, (a - .1) / .5); o.i = i; o.q = q; o.u = u; const hw = track.at(track.hw, o), tx = track.at(track.tx, o), tz = track.at(track.tz, o), x = track.at(track.x, o), z = track.at(track.z, o), s = f * track.step; for (const e of E) { const d = (hw + e) * side; o.d = d; let y = track.corridorY(o) + (kerbY(Math.max(0, e)) + .012 * Math.sin(s * 7.5) * (e > .2 ? 1 : 0)) * ramp + .006; if (e > 1.4) y -= .22; g.v(x + tz * d, y, z - tx * d, 0, 1, 0, e, s); } if (prev >= 0) for (let e = 0; e < E.length - 1; e++) side > 0 ? g.q(prev + e, prev + e + 1, row + e + 1, row + e) : g.q(prev + e, row + e, row + e + 1, prev + e + 1); prev = row; } }
  if (g.i.length) { const kg = g.build(true); const N = kg.attributes.normal; let up = 0; for (let i = 0; i < N.count; i++) up += N.getY(i); if (up < 0) { const I = kg.index.array; for (let k = 0; k < I.length; k += 3) { const t = I[k]; I[k] = I[k + 1]; I[k + 1] = t; } for (let i = 0; i < N.count; i++) N.setXYZ(i, -N.getX(i), -N.getY(i), -N.getZ(i)); } const me = new THREE.Mesh(kg, km); me.receiveShadow = true; group.add(me); }
  return { group, mat: m };
}
export class Skids {
  constructor(scene, max = 2600) { this.max = max; this.i = 0; const g = this.g = new THREE.BufferGeometry(); this.p = new Float32Array(max * 12); this.a = new Float32Array(max * 8); const ix = new Uint32Array(max * 6); for (let i = 0; i < max; i++) ix.set([i * 4, i * 4 + 2, i * 4 + 1, i * 4 + 1, i * 4 + 2, i * 4 + 3], i * 6); g.setAttribute('position', new THREE.BufferAttribute(this.p, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('aS', new THREE.BufferAttribute(this.a, 2).setUsage(THREE.DynamicDrawUsage)); g.setIndex(new THREE.BufferAttribute(ix, 1));
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, vertexShader: 'attribute vec2 aS; varying vec2 v; void main(){ v = aS; gl_Position = projectionMatrix * viewMatrix * vec4( position, 1.0 ); }', fragmentShader: 'varying vec2 v; void main(){ float e = smoothstep( 1.0, 0.6, abs( v.x ) ); gl_FragColor = vec4( vec3( 0.012 ), v.y * e * ( 0.75 + 0.25 * sin( v.x * 14.0 ) ) ); }' }); this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 1; scene.add(this.mesh); this.last = new Map(); }
  add(key, x, y, z, lx, lz, s) { const L = this.last.get(key); const w = .15; if (s <= .02) { if (L) this.last.delete(key); return; } if (L && (L.x - x) ** 2 + (L.z - z) ** 2 < .16) return; const c = { x, y: y + .012, z, a: [x + lx * w, y + .012, z + lz * w], b: [x - lx * w, y + .012, z - lz * w], s }; if (L && (L.x - x) ** 2 + (L.z - z) ** 2 < 9) { const k = this.i, P = this.p, A = this.a; P.set(L.a, k * 12); P.set(L.b, k * 12 + 3); P.set(c.a, k * 12 + 6); P.set(c.b, k * 12 + 9); A.set([1, L.s, -1, L.s, 1, s, -1, s], k * 8); this.i = (k + 1) % this.max; this.dirty = true; } this.last.set(key, c); }
  flush() { if (this.dirty) { this.g.attributes.position.needsUpdate = true; this.g.attributes.aS.needsUpdate = true; this.dirty = false; } }
}
