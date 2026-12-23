// Ground: chunked terrain, verge ribbons, distant ranges, water, plus the baked sun/occlusion map.
import * as THREE from 'three';
import { WORLD, GRID } from './track.js';
import { fbm, ridged, vnoise, smooth, clamp, lerp } from './noise.js';
import { U, skr, loadArray, loadTex, GLSL_NOISE, Geo } from './gfx.js';

export const BIOMES = {
  alpine: { layers: ['grass', 'forest', 'rock', 'gravel'], tint: [[.74, .8, .62], [.8, .9, .7], [1, 1, 1], [1, 1, 1]], albedo: [.085, .115, .045], rock: [.66, .8], snow: 185, trees: [['fir_a', 1.15, 3], ['fir_b', 1.1, 2], ['pine_a', 1.05, 1], ['pine_c', 1, 1]], under: ['small'], grass: [.9, 1.12, .72], card: [0, 1, 2], far: [.055, .085, .04], blade: 1 },
  coast: { layers: ['drygrass', 'soil', 'cliff', 'gravel'], tint: [[.62, .74, .5], [1, 1, 1], [1, 1, 1], [1, 1, 1]], albedo: [.17, .15, .08], rock: [.7, .84], snow: 1e5, trees: [['jac', .52, 2], ['pine_a', .8, 2], ['pine_c', .75, 1], ['small', 1.5, 2]], under: ['island'], grass: [1.25, 1.2, .72], card: [1, 3, 3], far: [.10, .10, .06], blade: .9 },
  desert: { layers: ['sand', 'dirt', 'redrock', 'gravel'], tint: [[1, 1, 1], [1, 1, 1], [1, 1, 1], [1.25, .82, .56]], albedo: [.36, .20, .115], rock: [.8, .92], snow: 1e5, trees: [['island', 1.1, 3], ['quiver', 1.7, 1]], under: ['island'], grass: [2.3, 1.7, .9], card: [3, 3, 3], far: [.34, .17, .09], blade: .28 },
};
const CELL = WORLD / GRID, HALF = WORLD / 2;

const FRAG_PARS = GLSL_NOISE + /* glsl */`
uniform highp sampler2DArray uGD, uGN; uniform sampler2D uCtl; uniform vec3 uTint[4]; uniform vec2 uRock; uniform float uSnow, uWet;
varying vec3 vNW; vec3 skrN; float skrR;
#ifdef VERGE
varying float vE;
#endif
vec4 tapD( vec2 p, float l, float far ) { vec3 a = texture( uGD, vec3( p * 0.36, l ) ).rgb, b = texture( uGD, vec3( p.yx * 0.053 + 0.37, l ) ).rgb, c = texture( uGD, vec3( p * 0.0101, l ) ).rgb; float m = dot( c, vec3( 0.333 ) ); vec3 r = mix( a, b, 0.35 + 0.5 * far ); return vec4( r * ( 0.62 + 0.38 * clamp( m / max( dot( b, vec3( 0.333 ) ), 0.02 ), 0.4, 1.8 ) ), dot( a, vec3( 0.333 ) ) ); }
vec3 tapN( vec2 p, float l ) { return texture( uGN, vec3( p * 0.36, l ) ).xyz * 2.0 - 1.0; }
`;
const FRAG_MAP = /* glsl */`
{
  vec3 gN = normalize( vNW ); float dist = distance( vW, uCam ), far = smoothstep( 12.0, 110.0, dist ); vec2 p = vW.xz; vec4 ctl = texture2D( uCtl, p / 2560.0 + 0.5 );
  float n1 = vn( p * 0.11 ), n2 = vn( p * 0.9 ), n3 = vn( p * 0.021 );
  float rock = smoothstep( uRock.y, uRock.x, gN.y + ( n1 - 0.5 ) * 0.14 );
  float grav = smoothstep( 0.42, 0.56, ctl.g + ( n2 - 0.5 ) * 0.22 ); float forest = smoothstep( 0.32, 0.7, ctl.r + ( n1 - 0.5 ) * 0.5 ); float worn = 0.0;
  #ifdef VERGE
    worn = smoothstep( 1.25, 0.0, vE + ( n2 - 0.5 ) * 1.1 ) * 0.8 + smoothstep( 0.62, 0.86, n1 ) * smoothstep( 5.0, 1.0, vE ) * 0.6;
  #endif
  vec4 a = tapD( p, 0.0, far ); vec3 col = a.rgb * uTint[0] * ( 0.82 + 0.36 * n3 ); vec3 nn = far < 0.99 ? tapN( p, 0.0 ) : vec3( 0, 0, 1 ); float rough = 0.94;
  float wf = clamp( max( forest, worn ) , 0.0, 1.0 ); if ( wf > 0.01 ) { vec4 b = tapD( p + 7.3, 1.0, far ); wf = smoothstep( 0.25, 0.75, wf + ( b.a - a.a ) * 0.5 ); col = mix( col, b.rgb * uTint[1], wf ); if ( far < 0.99 ) nn = mix( nn, tapN( p + 7.3, 1.0 ), wf ); }
  if ( grav > 0.01 ) { vec4 b = tapD( p, 3.0, far ); col = mix( col, b.rgb * uTint[3], grav ); if ( far < 0.99 ) nn = mix( nn, tapN( p, 3.0 ), grav ); }
  vec3 wn = normalize( gN + vec3( nn.x, 0.0, - nn.y ) * ( 0.75 * ( 1.0 - far ) ) );
  if ( rock > 0.01 ) { vec3 w = pow( abs( gN ), vec3( 3.0 ) ); w /= w.x + w.y + w.z; vec3 q = vW * 0.55; vec3 rc = tapD( q.zy, 2.0, far ).rgb * w.x + tapD( q.xz, 2.0, far ).rgb * w.y + tapD( q.xy, 2.0, far ).rgb * w.z; float strat = vn( vec2( vW.y * 0.35 + n1 * 1.5, n3 * 4.0 ) ); rc *= 0.68 + 0.6 * strat; vec3 rn = w.x > w.z ? vec3( 0.0, tapN( q.zy, 2.0 ).yx ) : vec3( tapN( q.xy, 2.0 ).xy, 0.0 ); col = mix( col, rc * uTint[2], rock ); wn = normalize( mix( wn, normalize( gN + rn * 0.8 ), rock ) ); rough = mix( rough, 0.86, rock ); }
  float snow = smoothstep( uSnow - 22.0, uSnow + 45.0, vW.y + ( n1 - 0.5 ) * 40.0 + ( n3 - 0.5 ) * 60.0 ) * smoothstep( 0.5, 0.78, gN.y ); col = mix( col, vec3( 0.80, 0.84, 0.90 ), snow ); rough = mix( rough, 0.62, snow );
  col *= mix( 1.0, 0.62, uWet * ( 1.0 - snow ) ); rough = mix( rough, rough * 0.72, uWet );
  diffuseColor.rgb = col * mix( 1.0, ctl.b, 0.85 ); skrN = wn; skrR = rough;
}`;
function groundMat(b, tex, verge, wet, rock) {
  const T = BIOMES[b]; const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }); if (verge) m.defines = { VERGE: '' };
  return skr(m, { key: 'ground' + (verge ? 'V' : '') + (rock ? 'R' : ''), uniforms: { uGD: { value: tex[0] }, uGN: { value: tex[1] }, uTint: { value: T.tint.map((c) => new THREE.Vector3(...c)) }, uRock: { value: rock ? new THREE.Vector2(1.1, 1.3) : new THREE.Vector2(...T.rock) }, uSnow: { value: T.snow }, uWet: { value: wet } },
    vert: ['varying vec3 vNW;' + (verge ? 'attribute float aE; varying float vE;' : ''), '#include <begin_vertex>\n vNW = ' + 'normal' + ';' + (verge ? 'vE = aE;' : '')], frag: [FRAG_PARS, FRAG_MAP], rep: [['#include <roughnessmap_fragment>', 'float roughnessFactor = skrR;'], ['#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( skrN, 0.0 ) ).xyz );']] });
}

export async function buildTerrain(track, scene, sky, q) {
  const def = track.def, B = BIOMES[def.biome], H = track.H, D = track.D, N = GRID + 1; const [gd, gn] = await Promise.all([loadArray(B.layers.map((l) => `tex/${l}_d.webp`), q.tex, true), loadArray(B.layers.map((l) => `tex/${l}_n.webp`), q.tex, false)]);
  const wet = sky.L.wet || 0, mat = groundMat(def.biome, [gd, gn], false, wet), vmat = groundMat(def.biome, [gd, gn], true, wet); const group = new THREE.Group(); scene.add(group);
  const nrm = (a, b) => { const l = H[b * N + Math.max(0, a - 1)], r = H[b * N + Math.min(GRID, a + 1)], u = H[Math.max(0, b - 1) * N + a], d = H[Math.min(GRID, b + 1) * N + a]; const x = (l - r) / (2 * CELL), z = (u - d) / (2 * CELL), k = 1 / Math.hypot(x, 1, z); return [x * k, k, z * k]; };
  // sink the grid under the verge ribbons
  const Y = (a, b) => { const e = D[b * N + a]; return H[b * N + a] - (e < 400 ? 1.1 * smooth(21, 15.5, e - vergeExtra(track, a, b)) : 0); };
  const CH = 10, cs = GRID / CH;
  for (let gb = 0; gb < CH; gb += 2) for (let ga = 0; ga < CH; ga += 2) { const g = new Geo(); for (let cb = gb; cb < gb + 2; cb++) for (let ca = ga; ca < ga + 2; ca++) {
    let near = 1e9; for (let b = 0; b <= cs; b += 5) for (let a = 0; a <= cs; a += 5) near = Math.min(near, D[(cb * cs + b) * N + ca * cs + a]); const st = near < 90 ? 1 : near < 1000 ? 2 : 4, m = cs / st, W = m + 3, o = g.p.length / 3;
    for (let b = -1; b <= m + 1; b++) for (let a = -1; a <= m + 1; a++) { const A = ca * cs + clamp(a, 0, m) * st, Bz = cb * cs + clamp(b, 0, m) * st, sk = a < 0 || b < 0 || a > m || b > m; const n = nrm(A, Bz); g.v(A * CELL - HALF, Y(A, Bz) - (sk ? (st > 1 ? 45 : 5) : 0), Bz * CELL - HALF, ...n, 0, 0); }
    for (let b = 0; b < W - 1; b++) for (let a = 0; a < W - 1; a++) { const i = o + b * W + a; g.i.push(i, i + W, i + 1, i + 1, i + W, i + W + 1); } }
    const me = new THREE.Mesh(g.build(), mat); me.receiveShadow = true; me.renderOrder = 4; group.add(me);
  }
  buildVerge(track, group, vmat); buildFar(track, group, B, q); return { group, mat, vmat, rockMat: groundMat(def.biome, [gd, gn], false, wet, true), B, dispose() { gd.dispose(); gn.dispose(); } };
}
const tmpO = {};
function vergeExtra(track, a, b) { const x = a * CELL - HALF, z = b * CELL - HALF, i = track.find(x, z, 80); if (i < 0) return 0; track.locate(x, z, i, tmpO); return track.at(tmpO.d > 0 ? track.bL : track.bR, tmpO) - track.at(track.hw, tmpO); }
function buildVerge(track, group, mat) {
  const n = track.n, SEG = 120, o = {}; const E = [0, .5, 1.3, 2.6, 4.6, 7.5, 11, 15.5, 20, 25];
  for (let c = 0; c < n; c += SEG) { const g = new Geo('aE'), m = Math.min(SEG, n - c), W = E.length; for (const side of [1, -1]) { const q0 = g.p.length / 3;
    for (let k = 0; k <= m; k++) { const i = (c + k) % n, hw = track.hw[i], lim = (side > 0 ? track.bL : track.bR)[i] - hw; for (let e = 0; e < W; e++) {
      const inv = -side * track.k[i]; const f = Math.min(1, (lim + 16) / 25); let ee = E[e] * f; const mx = side * track.k[i] > 0 ? Math.max(4, .92 / Math.abs(track.k[i]) - hw) : 1e9; ee = Math.min(ee, mx); const d = (hw + ee) * side, x = track.x[i] + track.tz[i] * d, z = track.z[i] - track.tx[i] * d; o.i = i; o.q = (i + 1) % n; o.u = 0; o.d = d; let y = ee < lim + 1 ? track.corridorY(o) : 0; if (ee >= lim - 1) { const gy = track.grid(track.H, x, z); y = ee < lim + 1 ? lerp(y, gy, (ee - lim + 1) / 2) : gy; } if (e === 0) y -= .012; if (e === W - 1) y -= .35; if (e === W - 2) y += .0; g.v(x, y, z, 0, 1, 0, 0, 0, ee); } }
    for (let k = 0; k < m; k++) for (let e = 0; e < W - 1; e++) { const a = q0 + k * W + e; if (side < 0) g.i.push(a, a + W, a + 1, a + 1, a + W, a + W + 1); else g.i.push(a, a + 1, a + W, a + 1, a + W + 1, a + W); }
    } const geo = g.build(true); // soften seams between segments
    const nn = geo.attributes.normal; for (const q0 of [0, (m + 1) * W]) for (const k of [0, m]) for (let e = 0; e < W; e++) { const a = q0 + k * W + e, b = q0 + Math.abs(k - (k ? 1 : -1)) * W + e; nn.setXYZ(a, nn.getX(b), nn.getY(b), nn.getZ(b)); }
    const me = new THREE.Mesh(geo, mat); me.receiveShadow = true; me.renderOrder = 4; group.add(me); }
}
function buildFar(track, group, B, q) {
  const d = track.def, g = new Geo(), A = 260, R = 56, col = []; const far = (x, z, r) => { if (d.sea && z > d.sea.d + 40) return -40; const t = smooth(1300, 2700, Math.max(Math.abs(x), Math.abs(z))); if (d.biome === 'alpine') return track.natural(x, z) * (1 - t) + t * (60 + (1000 * ridged(x / 2100 + 3, z / 2100, 7, d.seed + 31) + 90 * fbm(x / 420, z / 420, 4, 77)) * smooth(1200, 3800, r)); if (d.biome === 'desert') { const m = smooth(.02, .1, fbm(x / 900, z / 900, 4, d.seed + 40)); return lerp(track.natural(x, z), m * 190 + 14 * vnoise(x / 160, z / 160, 5), t); } return lerp(track.natural(x, z), (60 + 420 * ridged(x / 1900, z / 1900, 5, d.seed + 31)) * smooth(d.sea.d + 40, d.sea.d - 200, z), t); };
  for (let r = 0; r <= R; r++) for (let a = 0; a <= A; a++) { const rr = 1210 * Math.pow(6.2, r / R), t = a / A * Math.PI * 2; let sq = 1; if (r < 26) { const m = Math.max(Math.abs(Math.cos(t)), Math.abs(Math.sin(t))); sq = lerp(1 / m, 1, r / 26); } const x = Math.cos(t) * rr * sq, z = Math.sin(t) * rr * sq; const y = far(x, z, Math.hypot(x, z)) - (r === 0 ? 30 : 0); g.v(x, y, z, 0, 1, 0, 0, 0); }
  for (let r = 0; r < R; r++) for (let a = 0; a < A; a++) { const i = r * (A + 1) + a; g.i.push(i, i + 1, i + A + 1, i + 1, i + A + 2, i + A + 1); }
  const geo = g.build(true); const m = new THREE.MeshStandardMaterial({ roughness: .95 });
  skr(m, { key: 'far', uniforms: { uFar: { value: new THREE.Vector3(...B.far) }, uGD: { value: null }, uRockC: { value: d.biome === 'desert' ? new THREE.Vector3(.36, .15, .08) : new THREE.Vector3(.17, .165, .16) }, uSnow: { value: d.biome === 'alpine' ? 400 : 1e6 } }, vert: ['varying vec3 vNW;', '#include <begin_vertex>\n vNW = normal;'],
    frag: [GLSL_NOISE + 'varying vec3 vNW; uniform vec3 uFar, uRockC; uniform float uSnow; vec3 fN; float fb( vec2 p ) { return vn( p ) * 0.5 + vn( p * 2.1 + 3.0 ) * 0.27 + vn( p * 4.3 ) * 0.15 + vn( p * 8.7 ) * 0.08; }', `{ vec3 n = normalize( vNW ); float a = fb( vW.xz * 0.011 + vW.y * 0.004 ), b = fb( vec2( vW.x + vW.z, vW.y * 2.4 ) * 0.02 ); vec2 e = vec2( 14.0, 0.0 ); float h0 = fb( vW.xz * 0.0065 ), hx = fb( ( vW.xz + e.xy ) * 0.0065 ), hz = fb( ( vW.xz + e.yx ) * 0.0065 ); n = normalize( n + vec3( h0 - hx, 0.0, h0 - hz ) * 3.4 ); fN = n; float rock = smoothstep( 0.86, 0.62, n.y + ( a - 0.5 ) * 0.35 ) ; float tl = smoothstep( uSnow - 40.0, uSnow - 170.0, vW.y + ( a - 0.5 ) * 160.0 ); vec3 c = mix( uRockC * 1.1, uFar * ( 0.6 + 0.8 * a ), tl * ( 1.0 - rock * 0.8 ) ); c = mix( c, uRockC * ( 0.5 + b ), rock ); float s = smoothstep( uSnow, uSnow + 130.0, vW.y + ( a - 0.5 ) * 260.0 ) * smoothstep( 0.55, 0.8, n.y + ( b - 0.5 ) * 0.4 ); diffuseColor.rgb = mix( c, vec3( 0.82, 0.86, 0.93 ), s ); }`], rep: [['#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( fN, 0.0 ) ).xyz );'], ['vec2 b = texture2D( uBake', 'if ( max( abs( vW.x ), abs( vW.z ) ) > 1275.0 ) return 1.0; vec2 b = texture2D( uBake'].slice(0, 0)].filter((r) => r.length) });
  const me = new THREE.Mesh(geo, m); me.receiveShadow = true; me.renderOrder = 5; me.frustumCulled = false; group.add(me);
}

// sun visibility (terrain self-shadow + tree shade) and control map
export function bakeMaps(track, sky, trees, q) {
  const S = 1280, px = WORLD / S, d = sky.dir, hl = Math.hypot(d.x, d.z), dx = d.x / hl, dz = d.z / hl, tan = d.y / hl; const hv = new Float32Array((GRID + 1) ** 2).fill(1), N = GRID + 1, H = track.H;
  if (sky.id !== 'overcast') for (let b = 0; b < N; b += 1) for (let a = 0; a < N; a += 1) { const x = a * CELL - HALF, z = b * CELL - HALF, h = H[b * N + a] + .5; let v = 1; for (let s = 8; s < 900; s *= 1.22) { const X = x + dx * s, Z = z + dz * s; if (Math.abs(X) > HALF || Math.abs(Z) > HALF) break; const e = (h + tan * s - track.grid(H, X, Z)) / (s * .035 + 1.2); if (e < v) v = e; if (v <= 0) { v = 0; break; } } hv[b * N + a] = v; }
  const shade = new Float32Array(S * S), occ = new Float32Array(S * S); const splat = (A, x, z, rx, rz, amt, ang) => { const c = Math.cos(ang), s = Math.sin(ang), R = Math.max(rx, rz); const i0 = Math.max(0, Math.floor((x - R + HALF) / px)), i1 = Math.min(S - 1, Math.ceil((x + R + HALF) / px)), j0 = Math.max(0, Math.floor((z - R + HALF) / px)), j1 = Math.min(S - 1, Math.ceil((z + R + HALF) / px)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const X = (i + .5) * px - HALF - x, Z = (j + .5) * px - HALF - z, u = (X * c + Z * s) / rx, v = (-X * s + Z * c) / rz, r = u * u + v * v; if (r < 1) A[j * S + i] += amt * (1 - r); } };
  const ang = Math.atan2(dz, dx); for (const t of trees) { const len = Math.min(70, t.h * .55 / tan); if (sky.id !== 'overcast') splat(shade, t.x - dx * len, t.z - dz * len, Math.max(t.r * .9, len * .8), t.r * .95, 1.15, ang); splat(occ, t.x, t.z, t.r * 1.9, t.r * 1.9, .5, 0); }
  const lit = new Float32Array(S * S); if (sky.L.night) for (const l of track.lamps()) { splat(lit, l.x + l.nx * 9, l.z + l.nz * 9, 40, 40, .62, 0); splat(lit, l.x + l.nx * 7, l.z + l.nz * 7, 17, 17, .5, 0); } const bk = new Uint8Array(S * S * 4), ct = new Uint8Array(S * S * 4), o = {};
  for (let j = 0; j < S; j++) for (let i = 0; i < S; i++) { const x = (i + .5) * px - HALF, z = (j + .5) * px - HALF, k = (j * S + i) * 4, t = track.grid(hv, x, z), e = track.grid(track.D, x, z); bk[k] = 255 * t * Math.exp(-1.7 * shade[j * S + i]); bk[k + 1] = 255 * t; bk[k + 2] = 255 * Math.min(1, lit[j * S + i] ** 2 * .72 + lit[j * S + i] * .10); bk[k + 3] = 255;
    let g = 0; if (e < 26 && e > 0) { const h = track.find(x, z, 40); if (h >= 0) { track.surface(x, z, h, o); g = track.gravel(o) && Math.abs(o.d) < o.lim - .8 ? 1 : 0; } } ct[k] = 255 * clamp(occ[j * S + i] * 1.25, 0, 1); ct[k + 1] = 255 * g; ct[k + 2] = 255 * clamp(1 - occ[j * S + i] * .42, .4, 1); ct[k + 3] = 255; }
  const mk = (a) => { const t = new THREE.DataTexture(a, S, S); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; }; U.uBake.value = mk(bk); U.uCtl.value = mk(ct); return { bk, ct, S };
}
export function buildWater(track, scene, sky, cube) {
  const d = track.def; if (!d.lake && !d.sea) return null; const g = d.lake ? new THREE.PlaneGeometry(d.lake.r * 3.4, d.lake.r * 3.4) : new THREE.PlaneGeometry(16000, 8000); g.rotateX(-Math.PI / 2); const m = new THREE.MeshPhysicalMaterial({ color: d.sea ? 0x04161c : 0x06140f, roughness: .06, metalness: 0, transparent: !d.sea, opacity: .93, ior: 1.33 }); const cu = { value: cube };
  skr(m, { key: 'water' + (cube ? 'c' : ''), uniforms: { uWC: cu }, frag: [GLSL_NOISE + `uniform float uTime; uniform samplerCube uWC; vec3 wN; float wR; float wv( vec2 p, float t ) { return vn( p + t * vec2( 0.9, 0.35 ) ) + 0.5 * vn( p * 2.3 - t * vec2( 0.5, 0.9 ) ) + 0.25 * vn( p * 5.1 + t ); }`, `{ float D = distance( vW, uCam ); vec2 p = vW.xz * ${d.sea ? '0.16' : '0.42'}; float e = 0.12, t = uTime * ${d.sea ? '0.7' : '0.5'}; float a = wv( p, t ), b = wv( p + vec2( e, 0.0 ), t ), c = wv( p + vec2( 0.0, e ), t ); float amp = ${d.sea ? '0.11' : '0.045'} / ( 1.0 + D * 0.0016 ); vec2 fw = fwidth( p ); float al = clamp( max( fw.x, fw.y ) * 1.3, 0.0, 8.0 ); amp /= 1.0 + al * al * 2.0; wR = mix( 0.06, 0.26, al / ( al + 0.7 ) ); wN = normalize( vec3( ( a - b ) / e * amp, 1.0, ( a - c ) / e * amp ) ); }`], rep: [['#include <roughnessmap_fragment>', 'float roughnessFactor = wR;'], ['#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( wN, 0.0 ) ).xyz );']] });
  const me = new THREE.Mesh(g, m); me.position.set(d.lake ? d.lake.x * (d.scale || .84) * 0 + d.lake.x : 0, track.waterY, d.lake ? d.lake.z : d.sea.d + 3900); me.receiveShadow = true; scene.add(me); return me;
}
