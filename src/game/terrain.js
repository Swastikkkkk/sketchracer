// Ground: chunked terrain, verge ribbons, distant ranges, water, plus the baked sun/occlusion map.
import { relief } from './replay.js';
import * as THREE from 'three';
import { WORLD, GRID } from './track.js';
import { fbm, ridged, vnoise, smooth, clamp, lerp, due, rest } from './noise.js';
import { U, drop, skr, loadArray, loadTex, loadImg, loadJSON, GLSL_NOISE, Geo, MODE } from './gfx.js';

export const BIOMES = {
  alpine: { layers: ['grass', 'forest', 'rock', 'gravel'], albedo: [.085, .115, .045], rock: [.70, .82], apron: [.035, .10, .05], grav: [.27, .25, .21], mean: [[.085, .125, .032], [.115, .092, .045], [.20, .195, .18], [.30, .275, .23]], trees: [['fir_a', 1.15, 3], ['fir_b', 1.1, 2], ['pine_a', 1.05, 1], ['pine_c', 1, 1]], under: ['small'], grass: [.9, 1.12, .72], card: [0, 1, 2], far: [.055, .085, .04], blade: 1 },
  coast: { layers: ['drygrass', 'soil', 'cliff', 'gravel'], albedo: [.17, .15, .08], rock: [.72, .85], apron: [.17, .17, .165], grav: [.36, .295, .205], mean: [[.27, .215, .105], [.24, .19, .125], [.36, .30, .22], [.30, .275, .23]], trees: [['jac', .52, 2], ['pine_a', .8, 2], ['pine_c', .75, 1], ['small', 1.5, 2]], under: ['island'], grass: [1.25, 1.2, .72], card: [1, 3, 3], far: [.10, .10, .06], blade: .9 },
  desert: { layers: ['sand', 'dirt', 'redrock', 'gravel'], albedo: [.36, .20, .115], rock: [.76, .90], apron: [.27, .20, .15], grav: [.45, .30, .20], mean: [[.44, .235, .125], [.36, .21, .13], [.40, .165, .082], [.30, .275, .23]], trees: [['island', 1.1, 3], ['quiver', 1.7, 1]], under: ['island'], grass: [2.3, 1.7, .9], card: [3, 3, 3], far: [.34, .17, .09], blade: .28 },
};
// other faces of the alpine country: same relief and rock, different season or latitude. floor: what lies under the trees
Object.assign(BIOMES, {
  autumn: { ...BIOMES.alpine, albedo: [.15, .10, .04], floor: [.17, .075, .025], apron: [.10, .10, .095], far: [.13, .08, .03], grass: [1.1, 1.0, .6] },
  snow: { ...BIOMES.alpine, layers: ['sand', 'forest', 'rock', 'gravel'], mean: [[.44, .235, .125], ...BIOMES.alpine.mean.slice(1)], albedo: [.62, .66, .72], floor: [.60, .63, .68], apron: [.34, .36, .39], grav: [.60, .62, .66], far: [.6, .64, .7] },
  moor: { ...BIOMES.alpine, albedo: [.11, .09, .045], floor: [.085, .055, .05], apron: [.10, .10, .095], grav: [.24, .23, .21], far: [.10, .08, .04] },
});
export const lookOf = (d) => d.look || d.biome;
const CELL = WORLD / GRID, HALF = WORLD / 2;

// ---- baked landscape (tools/bake_land.*): eroded heights, painted ground colour, distant ranges
const RA = 768, RR = 96, R0 = 1210, RK = 6.2, SQ = 26 / 56; // far ring, same numbers as bake_land.py
const h16 = (d, [lo, hi], n) => { const o = new Float32Array(n), k = (hi - lo) / 8191; for (let i = 0; i < n; i++) o[i] = lo + ((d[i * 4] << 5) | (d[i * 4 + 1] >> 3)) * k; return o; };
const pixels = async (p, w, h) => { const im = await loadImg(p), W = w || im.width, H = h || im.height, c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(W, H) : Object.assign(document.createElement('canvas'), { width: W, height: H }), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingEnabled = !!w; x.drawImage(im, 0, 0, W, H); im.close(); return { d: x.getImageData(0, 0, W, H).data, W, H }; };
// the heights of a land without a road, for a drawn circuit. relief: how much of its hills is left in the middle of the map
export async function loadField(def) { const m = (await loadJSON('land/land.json'))[def.land], p = await pixels(`land/${def.land}_h.webp`); return relief(h16(p.d, m.h, p.W * p.H), def); }
// its ground colours, with the tarmac of the paddock and the trodden ground of the stands painted in
async function painted(track, url) { const [{ d, W }, so] = await Promise.all([pixels(url), pixels(url.replace('_c.', '_a.'), 2048, 2048)]); for (let i = 3; i < d.length; i += 4) d[i] = so.d[i - 3]; /* colour and bare soil come as two opaque pictures: a canvas loses the colour under see-through texels */ const px = WORLD / W, o = {}, L = track.length, dry = track.def.biome === 'desert', snow = track.def.look === 'snow', sr = (c) => 255 * (c <= .0031308 ? c * 12.92 : 1.055 * c ** (1 / 2.4) - .055), pad = (dry ? [.24, .165, .115] : [.115, .112, .105]).map(sr), fan = (snow ? [.58, .60, .64] : dry ? [.40, .25, .15] : [.20, .175, .125]).map(sr), mix = (k, c, a, s) => { for (let q = 0; q < 3; q++) d[k + q] += (c[q] - d[k + q]) * a; d[k + 3] = Math.max(d[k + 3], s * a); }; const seen = new Uint8Array(W * W);
  if (!track.def.road && !track.def.trail) for (let s = -30; s < 300; s += 1) for (let e = -34; e < 54; e += 1) { const right = e > 0, i = Math.floor((((s % L) + L) % L) / track.step) % track.n, D = (right ? -1 : 1) * ((right ? track.bR : track.bL)[i] + Math.abs(e)), p = track.pos(s, D, o), a = Math.floor((p.x + HALF) / px), b = Math.floor((p.z + HALF) / px); for (let v = 0; v < 2; v++) for (let u = 0; u < 2; u++) { const X = a + u, Z = b + v; if (X < 0 || Z < 0 || X >= W || Z >= W || seen[Z * W + X]) continue; seen[Z * W + X] = 1; const n = 3 * vnoise(X * px / 14, Z * px / 14, 9), f = right ? smooth(-14, -4, s) * smooth(196, 184, s) * smooth(1.5, 3, e) * smooth(52, 47, e + n) * .92 : smooth(20, 40, s) * smooth(290, 270, s) * smooth(3, 5, -e) * smooth(30, 24, -e + n) * .6; if (f > .01) mix((Z * W + X) * 4, right ? pad : fan, f, right ? 255 : 178); } }
  const t = new THREE.DataTexture(d, W, W); t.colorSpace = THREE.SRGBColorSpace; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t; }
// swaps the height field for the eroded one (identical up to the barriers) and fetches the painted maps
export async function loadLand(track) {
  const id = track.def.land || track.def.id, blank = !!track.def.land, meta = (await loadJSON('land/land.json'))[id]; const [h, r, soil, mac, fc, fs] = await Promise.all([pixels(`land/${id}_h.webp`), pixels(`land/${id}_r.webp`), pixels(`land/${id}_${blank ? 'a' : 'c'}.webp`, 1280, 1280), blank ? painted(track, `land/${id}_c.webp`) : loadTex(`land/${id}_c.webp`, { flip: false, aniso: 8 }), loadTex(`land/${id}_f.webp`, { flip: false, aniso: 8 }), loadTex(`land/${id}_s.webp`, { flip: false, srgb: false, aniso: 4 })]);
  const H = blank ? track.H : h16(h.d, meta.h, h.W * h.H), D = track.D; if (!blank) for (let i = 0; i < H.length; i++) if (D[i] < 24) { H[i] = Math.abs(H[i] - track.H[i]) < .08 ? track.H[i] : H[i]; } track.H.set(H); const S = new Uint8Array(1280 * 1280); for (let i = 0; i < S.length; i++) S[i] = soil.d[i * 4 + (blank ? 0 : 3)];
  fc.wrapS = fs.wrapS = THREE.RepeatWrapping; drop(U.uMac.value); U.uMac.value = mac; track.land = { ring: h16(r.d, meta.r, r.W * r.H), soil: S, fc, fs, at(x, z) { // ground height anywhere, near field or ring
    if (Math.max(Math.abs(x), Math.abs(z)) < 1278) return track.grid(track.H, x, z); const t = Math.atan2(z, x) / Math.PI / 2, a = (t < 0 ? t + 1 : t) * RA, d = Math.hypot(x, z), m = 1 / Math.max(Math.abs(x) / d, Math.abs(z) / d); let lo = 0, hi = 1; for (let i = 0; i < 14; i++) { const q = (lo + hi) / 2; if (R0 * RK ** q * (q < SQ ? lerp(m, 1, q / SQ) : 1) < d) lo = q; else hi = q; } const r = Math.min(RR - 1e-3, lo * RR), i = a | 0, j = r | 0, u = a - i, v = r - j, g = (y, k) => this.ring[y * RA + k % RA]; return (g(j, i) * (1 - u) + g(j, i + 1) * u) * (1 - v) + (g(j + 1, i) * (1 - u) + g(j + 1, i + 1) * u) * v; } }; return track.land;
}
// rock strata by altitude: [thickness, colour] from the bottom up, repeated with jitter
const STRATA = { alpine: [[9, [.20, .19, .175]], [4, [.15, .145, .135]], [12, [.225, .215, .195]], [3, [.12, .118, .11]], [7, [.21, .20, .18]]], coast: [[6, [.38, .325, .24]], [2, [.25, .20, .14]], [8, [.42, .365, .28]], [3, [.31, .25, .175]], [5, [.40, .34, .25]]], desert: [[7, [.40, .155, .075]], [2, [.27, .10, .055]], [9, [.46, .20, .10]], [2.5, [.56, .33, .20]], [5, [.36, .135, .07]], [1.5, [.22, .085, .05]], [8, [.44, .18, .088]], [3, [.52, .27, .15]]] };
function strataTex(b, seed) { const N = 1024, d = new Uint8Array(N * 4), L = STRATA[b] || STRATA.alpine; let i = 0, k = Math.floor(vnoise(seed, 1, 3) * 4 + 4), prev = L[0][1]; while (i < N) { const [t, c] = L[k++ % L.length], n = Math.max(2, Math.round(t * (.6 + .8 * (vnoise(k * 1.7, 2, 4) * .5 + .5)) * 2)), j = 1 + .2 * vnoise(k * 2.3, 5, 6); for (let a = 0; a < n && i < N; a++, i++) { const e = Math.min(1, a / 1.5 + .35), m = 1 + .16 * vnoise(i * .9, 7, 8); for (let q = 0; q < 3; q++) d[i * 4 + q] = 255 * Math.sqrt(clamp(lerp(prev[q], c[q] * j, e) * m, 0, 1)); d[i * 4 + 3] = 255; } prev = c.map((v) => v * j); }
  const t = new THREE.DataTexture(d, 1, N); t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; } // half a metre per texel
const FRAG_PARS = GLSL_NOISE + /* glsl */`
uniform highp sampler2DArray uGD, uGN; uniform sampler2D uCtl, uMac, uStr; uniform vec3 uFloor, uMean[4], uApron, uGrav; uniform vec2 uRock; uniform float uWet;
varying vec3 vNW; vec3 skrN; float skrR;
#ifdef VERGE
varying vec3 vE;
#endif
vec3 tapN( vec2 p, float l ) { return texture( uGN, vec3( p * 0.36, l ) ).xyz * 2.0 - 1.0; }
vec3 strata( float y ) { vec3 c = texture2D( uStr, vec2( 0.5, y / 512.0 ) ).rgb; return c * c; }
`;
// colour comes from the painted map (one texel per 1.25 m), the scans only add their relief to it, so nothing repeats in the distance
const FRAG_MAP = /* glsl */`
{
  vec3 gN = normalize( vNW ); float dist = distance( vW, uCam ), far = smoothstep( 14.0, 120.0, dist ), fade = 1.0 - 0.75 * smoothstep( 90.0, 420.0, dist ); vec2 p = vW.xz; vec3 col, wn; float rough = 0.94, rock = 1.0; vec4 ctl = texture2D( uCtl, p / 2560.0 + 0.5 );
  float n1 = vn( p * 0.11 ), n2 = vn( p * 0.9 ), n3 = vn( p * 0.023 + 3.1 );
  #ifndef ROCKS
  rock = smoothstep( uRock.y, uRock.x, gN.y + ( n1 - 0.5 ) * 0.16 ); vec4 mac = texture2D( uMac, p / 2560.0 + 0.5 ); col = mac.rgb; float grav = smoothstep( 0.42, 0.56, ctl.g + ( n2 - 0.5 ) * 0.22 ), wf = smoothstep( 0.32, 0.7, ctl.r + ( n1 - 0.5 ) * 0.5 ), soil = mac.a * 0.9, rake = 0.0;
  col *= mix( vec3( 1.0 ), mix( vec3( 0.80, 0.90, 0.86 ), vec3( 1.22, 1.09, 0.94 ), 0.62 * n3 + 0.38 * n1 ), MACRO ); // damp hollows, dry crowns
  soil = max( soil, 0.75 * ( 1.0 - rock ) * smoothstep( uRock.y + 0.10, uRock.y, gN.y + ( n1 - 0.5 ) * 0.16 ) ); // scree below the rock
  #ifdef VERGE
    float e = vE.x, L = vE.y; float worn = smoothstep( 1.3, 0.0, e + ( n2 - 0.5 ) * 1.2 ) * 0.85 + smoothstep( 0.60, 0.84, n1 ) * smoothstep( 6.0, 1.0, e ) * 0.55; soil = max( soil, worn );
    #ifdef WILD
    grav = 0.0; soil = min( soil, 0.35 + 0.5 * n1 ); // a trail has no shoulder: the ground of the forest comes right up to it
    #endif
    if ( e < L + 0.2 ) { float w = fwidth( e ) + 0.05, in_ = smoothstep( 13.8, 14.2, L ); grav = in_ * smoothstep( 5.2 - w, 5.2 + w, e + ( n2 - 0.5 ) * 0.25 ); rake = grav * ( 1.0 - smoothstep( 0.05, 0.16, w - 0.05 ) );
      #ifndef DRY
      col *= 1.0 + 0.10 * ( smoothstep( -0.25, 0.25, sin( e * 2.2 ) ) - 0.5 ) * smoothstep( 1.6, 2.4, e );
      #endif
    }
    soil = max( soil, smoothstep( 0.75, 0.35, abs( e - L ) + ( n2 - 0.5 ) * 0.4 ) * 0.8 );
  #endif
  vec3 a = texture( uGD, vec3( p * 0.36, 0.0 ) ).rgb, b = texture( uGD, vec3( p.yx * 0.053 + 0.37, 0.0 ) ).rgb; vec3 rt = mix( a, b, 0.32 + 0.45 * far ) / uMean[ 0 ]; vec3 nn = far < 0.99 ? tapN( p, 0.0 ) : vec3( 0.0, 0.0, 1.0 ); float ha = dot( a, vec3( 0.333 ) );
  if ( dist > 260.0 ) { col = mix( mix( col, uFloor * ( 0.55 + 0.4 * n1 ), wf * 0.8 ), uGrav * ( 0.86 + 0.28 * n1 ), grav ); wf = 0.0; grav = soil = 0.0; } // out there the painted map says it all
  if ( wf > 0.01 ) { vec3 c = texture( uGD, vec3( p * 0.36 + 0.7, 1.0 ) ).rgb; wf = smoothstep( 0.25, 0.75, wf + ( dot( c, vec3( 0.333 ) ) - ha ) * 0.8 ); rt = mix( rt, c / uMean[ 1 ], wf ); col = mix( col, uFloor * ( 0.55 + 0.4 * n1 ), wf * 0.8 ); if ( far < 0.99 ) nn = mix( nn, tapN( p + 2.0, 1.0 ), wf ); }
  float gs = max( grav, soil ); if ( gs > 0.02 ) { vec3 c = texture( uGD, vec3( p * 0.36, 3.0 ) ).rgb; float sw = smoothstep( 0.22, 0.70, soil + ( dot( c, vec3( 0.333 ) ) - ha ) * 0.9 ) * ( 1.0 - 0.0 * grav ); gs = max( grav, sw ); rt = mix( rt, c / uMean[ 3 ], gs );
    #if defined( VERGE ) && ! defined( WILD )
    col = mix( col, uGrav * vec3( 0.68, 0.66, 0.60 ), sw * smoothstep( L + 1.5, L, e ) * 0.75 );
    #endif
    col = mix( col, uGrav * ( 0.86 + 0.28 * n1 ), grav ); if ( far < 0.99 ) nn = mix( nn, tapN( p, 3.0 ), gs ); }
  col *= mix( vec3( 1.0 ), clamp( rt, 0.0, 2.6 ), fade );
  #ifdef VERGE
    if ( e < L + 1.6 && dist < 130.0 ) { // wheels that ran wide, washed gravel, ground shaded and damp at the foot of the barrier
      float fe = fwidth( e ), wa = 0.16 + fe, e0 = 0.35 + 3.4 * vn( p * 0.031 + 7.0 ) + grav * ( 4.0 + 7.0 * n3 ), r1 = smoothstep( wa, 0.05, abs( e - e0 ) ) + smoothstep( wa, 0.05, abs( e - e0 - 1.62 ) );
      r1 = min( r1, 1.0 ) * smoothstep( 0.40, 0.60, n3 ) * ( 0.5 + 0.5 * n2 ) * smoothstep( 130.0, 70.0, dist ) * clamp( 0.22 / wa, 0.0, 1.0 ) * step( e, L - 0.4 ); col *= 1.0 - RUT * r1; rake *= 1.0 - r1;
      col *= 1.0 - 0.13 * grav * smoothstep( 0.35, 0.8, n1 );
      float ft = smoothstep( 1.5, 0.15, abs( e - L + 0.1 ) ) * smoothstep( 130.0, 70.0, dist ); col *= mix( vec3( 1.0 ), vec3( 0.60, 0.66, 0.58 ), ft * ( 0.55 + 0.45 * n2 ) * MACRO );
    }
  #endif
  #ifdef VERGE
    if ( rake > 0.01 ) col *= 1.0 + 0.24 * rake * sin( e * 21.0 + 1.5 * n1 ) * ( 0.4 + 0.6 * n2 );
    if ( vE.z > 0.02 ) { float w = fwidth( e ) + 0.03, ap = smoothstep( 1.36 - w, 1.36 + w, e ) * smoothstep( 2.55 + w, 2.55 - w, e ) * smoothstep( 0.25, 0.5, vE.z ); col = mix( col, uApron * ( 0.62 + 0.5 * n2 ) * mix( 1.0, dot( rt, vec3( 0.333 ) ), 0.35 ), ap * ( 0.96 - 0.35 * smoothstep( 0.45, 0.8, n1 ) ) ); nn = mix( nn, vec3( 0.0, 0.0, 1.0 ), ap * 0.8 ); rough = mix( rough, 0.8, ap ); }
  #endif
  wn = normalize( gN + vec3( nn.x, 0.0, - nn.y ) * ( 0.8 * ( 1.0 - far ) ) );
  #endif
  if ( rock > 0.01 ) { vec2 w = pow( abs( gN.xz ) + 0.02, vec2( 4.0 ) ); w /= w.x + w.y; vec3 q = vW * 0.40; vec3 m2 = uMean[ 2 ]; vec3 rc = texture( uGD, vec3( q.zy * 0.36, 2.0 ) ).rgb * w.x + texture( uGD, vec3( q.xy * 0.36, 2.0 ) ).rgb * w.y; vec3 rb = texture( uGD, vec3( q.zy * 0.052 + 0.3, 2.0 ) ).rgb * w.x + texture( uGD, vec3( q.xy * 0.052 + 0.3, 2.0 ) ).rgb * w.y; float lum = dot( mix( rc, rb, 0.5 + 0.3 * far ), vec3( 0.333 ) ) / dot( m2, vec3( 0.333 ) );
    vec3 st = strata( vW.y + ( n1 - 0.5 ) * 2.6 + vn( p * 0.013 ) * 14.0 ); vec3 rn = w.x > w.y ? vec3( 0.0, tapN( q.zy, 2.0 ).yx ) : vec3( tapN( q.xy, 2.0 ).xy, 0.0 ); vec3 c = st * clamp( 0.12 + 0.9 * lum, 0.25, 1.9 ) * ( 0.80 + 0.35 * n1 ); 
    #ifdef ROCKS
    vec3 gc = texture2D( uMac, p / 2560.0 + 0.5 ).rgb; float mean = dot( c, vec3( 0.333 ) ); c = mix( c, ( gc * 0.55 + 0.45 * dot( gc, vec3( 0.333 ) ) ) * clamp( 0.25 + 0.8 * lum, 0.3, 1.7 ), 0.55 ); col = mix( c * 0.85, gc * ( 0.6 + 0.4 * n2 ), smoothstep( 0.55, 0.95, gN.y + ( n2 - 0.5 ) * 0.5 ) * 0.6 ); wn = normalize( gN + rn * 0.8 ); // same dust, moss or snow as the ground around it
    #else
    col = mix( col, c, rock ); wn = normalize( mix( wn, normalize( gN + rn * ( 0.9 - 0.5 * far ) + vec3( 0.0, ( dot( st, vec3( 1.0 ) ) - dot( m2, vec3( 1.0 ) ) ) * 0.5, 0.0 ) ), rock ) );
    #endif
    rough = mix( rough, 0.88, rock ); }
  col *= mix( 1.0, 0.62, uWet ); rough = mix( rough, rough * 0.72, uWet );
  #ifdef VERGE
  if ( uWet > 0.0 ) { float pud = uWet * smoothstep( 0.62, 0.74, vn( p * 0.35 ) * 0.7 + 0.3 * n2 ) * smoothstep( 0.2, 0.6, max( soil, grav ) ); rough = mix( rough, 0.07, pud ); col *= 1.0 - 0.45 * pud; wn = normalize( mix( wn, vec3( 0.0, 1.0, 0.0 ), pud ) ); }
  #endif
  #ifdef PAVED
  { vec2 r = p / 1.2, f = abs( fract( r ) - 0.5 ), w = fwidth( r ); float jt = min( 1.0, smoothstep( 0.48 - w.x, 0.485, f.x ) + smoothstep( 0.48 - w.y, 0.485, f.y ) ) * smoothstep( 0.5, 0.1, max( w.x, w.y ) ); col = vec3( 0.115, 0.112, 0.112 ) * ( 0.75 + 0.35 * n1 + 0.22 * h21( floor( r ) ) * smoothstep( 0.6, 0.1, w.x ) + 0.15 * n2 ) * ( 1.0 - 0.5 * jt ); wn = gN; rough = 0.36 + 0.35 * n1 + 0.2 * jt; }
  #endif
  diffuseColor.rgb = col * mix( 1.0, ctl.b, 0.8 ); skrN = wn; skrR = rough;
}`;
function groundMat(b, tex, verge, wet, rock) {
  const T = BIOMES[b]; const m = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 }); const paved = MODE.lab && MODE.night; m.defines = { ...(paved ? { PAVED: '' } : {}), ...(verge ? { VERGE: '' } : {}), ...(rock ? { ROCKS: '' } : {}), ...(b === 'desert' ? { DRY: '' } : {}), MACRO: b === 'snow' ? '0.30' : b === 'desert' ? '0.60' : '1.0', RUT: b === 'snow' ? '0.22' : '0.42' };
  return skr(m, { key: 'ground' + (paved ? 'P' : '') + (verge ? 'V' : '') + (rock ? 'R' : '') + (b === 'desert' ? 'D' : ''), uniforms: { uGD: { value: tex[0] }, uGN: { value: tex[1] }, uStr: { value: tex[2] }, uFloor: { value: new THREE.Vector3(...(T.floor || T.mean[1])) }, uMean: { value: T.mean.map((c) => new THREE.Vector3(...c)) }, uGrav: { value: new THREE.Vector3(...T.grav) }, uApron: { value: new THREE.Vector3(...T.apron) }, uRock: { value: new THREE.Vector2(...T.rock) }, uWet: { value: wet } },
    vert: ['varying vec3 vNW;' + (verge ? 'attribute vec3 aE; varying vec3 vE;' : ''), '#include <begin_vertex>\n vNW = normal;' + (verge ? 'vE = aE;' : '')], frag: [FRAG_PARS, FRAG_MAP], rep: [['#include <roughnessmap_fragment>', 'float roughnessFactor = skrR;'], ['#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( skrN, 0.0 ) ).xyz );']] });
}

export async function buildTerrain(track, scene, sky, q) {
  const def = track.def, B = BIOMES[lookOf(def)], H = track.H, D = track.D, N = GRID + 1; const [gd, gn] = await Promise.all([loadArray(B.layers.map((l) => `tex/${l}_d.webp`), q.tex, true), loadArray(B.layers.map((l) => `tex/${l}_n.webp`), q.tex, false)]);
  if (sky.id === 'day') U.uHaze.value.x *= 1.4; const st = strataTex(def.biome, def.seed), wet = sky.L.wet || 0, mat = groundMat(lookOf(def), [gd, gn, st], false, wet), vmat = groundMat(lookOf(def), [gd, gn, st], true, wet); const group = new THREE.Group(); scene.add(group);
  const nrm = (a, b) => { const l = H[b * N + Math.max(0, a - 1)], r = H[b * N + Math.min(GRID, a + 1)], u = H[Math.max(0, b - 1) * N + a], d = H[Math.min(GRID, b + 1) * N + a]; const x = (l - r) / (2 * CELL), z = (u - d) / (2 * CELL), k = 1 / Math.hypot(x, 1, z); return [x * k, k, z * k]; };
  // sink the grid under the verge ribbons
  const Y = (a, b) => { const e = D[b * N + a]; return H[b * N + a] - (e < 400 ? 1.1 * smooth(21, 15.5, e - vergeExtra(track, a, b)) : 0); };
  const CH = 10, cs = GRID / CH;
  for (let gb = 0; gb < CH; gb += 2) for (let ga = 0; ga < CH; ga += 2) { if (due()) await rest(); const g = new Geo(); for (let cb = gb; cb < gb + 2; cb++) for (let ca = ga; ca < ga + 2; ca++) {
    let near = 1e9; for (let b = 0; b <= cs; b += 5) for (let a = 0; a <= cs; a += 5) near = Math.min(near, D[(cb * cs + b) * N + ca * cs + a]); const st = near < 90 ? 1 : near < 320 ? 2 : near < 900 || cs % 8 ? 4 : 8, m = cs / st, W = m + 3, o = g.p.length / 3;
    for (let b = -1; b <= m + 1; b++) for (let a = -1; a <= m + 1; a++) { const A = ca * cs + clamp(a, 0, m) * st, Bz = cb * cs + clamp(b, 0, m) * st, sk = a < 0 || b < 0 || a > m || b > m; const n = nrm(A, Bz); g.v(A * CELL - HALF, Y(A, Bz) - (sk ? (st > 1 ? 45 : 5) : 0), Bz * CELL - HALF, ...n, 0, 0); }
    for (let b = 0; b < W - 1; b++) for (let a = 0; a < W - 1; a++) { const i = o + b * W + a; g.i.push(i, i + W, i + 1, i + 1, i + W, i + W + 1); } }
    const me = new THREE.Mesh(g.build(), mat); me.receiveShadow = true; me.renderOrder = 4.5; // after the verge, which hides much of it
    group.add(me);
  }
  if (def.trail) vmat.defines.WILD = '';
  await buildVerge(track, group, vmat); await rest(); await buildFar(track, group, st, sky); return { group, mat, vmat, rockMat: groundMat(lookOf(def), [gd, gn, st], false, wet, true), B, dispose() { for (const t of [gd, gn, st, U.uMac.value, track.land.fc, track.land.fs]) drop(t); U.uMac.value = null; track.land = null; } };
}
const tmpO = {};
function vergeExtra(track, a, b) { const x = a * CELL - HALF, z = b * CELL - HALF, i = track.find(x, z, 80); if (i < 0) return 0; track.locate(x, z, i, tmpO); return track.at(tmpO.d > 0 ? track.bL : track.bR, tmpO) - track.at(track.hw, tmpO); }
async function buildVerge(track, group, mat) {
  const n = track.n, SEG = 120, o = {}; const E = [0, .5, 1.3, 2.6, 4.6, 7.5, 11, 15.5, 20, 25];
  for (let c = 0; c < n; c += SEG) { if (due()) await rest(); const g = new Geo('aE', 'aL', 'aK'), m = Math.min(SEG, n - c), W = E.length; for (const side of [1, -1]) { const q0 = g.p.length / 3;
    for (let k = 0; k <= m; k++) { const i = (c + k) % n, hw = track.hw[i], lim = (side > 0 ? track.bL : track.bR)[i] - hw; for (let e = 0; e < W; e++) {
      const kb = side > 0 ? track.kL : track.kR; const f = Math.min(1, (lim + 16) / 25); let ee = E[e] * f; const mx = side * track.k[i] > 0 ? Math.max(4, .92 / Math.abs(track.k[i]) - hw) : 1e9; ee = Math.min(ee, mx); const d = (hw + ee) * side, x = track.x[i] + track.tz[i] * d, z = track.z[i] - track.tx[i] * d; o.i = i; o.q = (i + 1) % n; o.u = 0; o.d = d; let y = ee < lim + 1 ? track.corridorY(o) : 0; if (ee >= lim - 1) { const gy = track.grid(track.H, x, z); y = ee < lim + 1 ? lerp(y, gy, (ee - lim + 1) / 2) : gy; } if (e === 0) y -= .012; if (e === W - 1) y -= .35; if (e === W - 2) y += .0; g.v(x, y, z, 0, 1, 0, 0, 0, ee, lim, kb[i]); } }
    for (let k = 0; k < m; k++) for (let e = 0; e < W - 1; e++) { const a = q0 + k * W + e; if (side > 0) g.i.push(a, a + W, a + 1, a + 1, a + W, a + W + 1); else g.i.push(a, a + 1, a + W, a + 1, a + W + 1, a + W); }
    } const ex = g.x; g.names = ['aE']; g.x = [ex[0].flatMap((v, i) => [v, ex[1][i], ex[2][i]])]; const geo = g.build(true); // soften seams between segments
    const nn = geo.attributes.normal; for (const q0 of [0, (m + 1) * W]) for (const k of [0, m]) for (let e = 0; e < W; e++) { const a = q0 + k * W + e, b = q0 + Math.abs(k - (k ? 1 : -1)) * W + e; nn.setXYZ(a, nn.getX(b), nn.getY(b), nn.getZ(b)); }
    const me = new THREE.Mesh(geo, mat); me.receiveShadow = true; me.renderOrder = 4; group.add(me); }
}
// everything past the map square: a polar mesh of baked heights in eight wedges, coloured by two baked panoramas
async function buildFar(track, group, st, sky) {
  const { ring, fc, fs } = track.land, hw = R0 * RK, C = 120, N = Math.ceil(hw / C) * 2 + 1, top = new Float32Array(N * N).fill(-1e3), px = (a, r) => { const t = a / RA * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), q = r / RR, k = R0 * RK ** q * (q < SQ ? lerp(1 / Math.max(Math.abs(c), Math.abs(s)), 1, q / SQ) : 1); return [c * k, s * k]; }, X = new Float32Array((RR + 1) * RA), Z = new Float32Array(X.length); const ci = (v) => clamp(Math.round(v / C) + (N >> 1), 0, N - 1);
  for (let r = 0; r <= RR; r++) for (let a = 0; a < RA; a++) { const i = r * RA + a, [x, z] = px(a, r); X[i] = x; Z[i] = z; const k = ci(z) * N + ci(x); if (ring[i] > top[k]) top[k] = ring[i]; }
  // sun visibility per vertex, marched over a coarse grid of summit heights
  const d = sky.dir, hl = Math.hypot(d.x, d.z), dx = d.x / hl, dz = d.z / hl, tan = d.y / hl, V = new Float32Array(X.length); for (let i = 0; i < V.length; i++) { if (!(i & 255) && due()) await rest(); let v = 1; if (!sky.L.flat) for (let s = 190; s < 5200 && v > 0; s *= 1.24) { const x = X[i] + dx * s, z = Z[i] + dz * s; if (Math.max(Math.abs(x), Math.abs(z)) > hw) break; const u = x / C + (N >> 1), w = z / C + (N >> 1), a = u | 0, b = w | 0, f = u - a, g = w - b, k = b * N + a; const h = (top[k] * (1 - f) + (top[k + 1] ?? -1e3) * f) * (1 - g) + ((top[k + N] ?? -1e3) * (1 - f) + (top[k + N + 1] ?? -1e3) * f) * g; if (h > -900) v = Math.min(v, .5 + (ring[i] + 14 + tan * s - h) / (s * .05 + 10)); } V[i] = clamp(v, 0, 1); }
  const m = new THREE.MeshStandardMaterial({ roughness: .96 }); m.defines = { FAR: '' }; const dry = track.def.biome === 'desert', look = lookOf(track.def), wood = { alpine: [.030, .052, .024, 260], autumn: [.085, .050, .020, 250], snow: [.055, .075, .070, 230], moor: [.050, .055, .028, 120], coast: [.055, .062, .030, 210] }[look] || [0, 0, 0, 0];
  skr(m, { key: 'far' + (dry ? 'D' : ''), uniforms: { uWood: { value: new THREE.Vector4(...wood) }, uFC: { value: fc }, uFS: { value: fs }, uStr: { value: st } }, vert: ['attribute float aS; varying float vSV; varying vec2 vF;', '#include <begin_vertex>\n vF = uv; vSV = aS;'],
    frag: [GLSL_NOISE + 'varying vec2 vF; uniform sampler2D uFC, uFS, uStr; uniform vec4 uWood; vec3 fN;', `{ vec3 s = texture2D( uFS, vF ).rgb; vec2 xz = s.rb * 2.0 - 1.0; float d1 = vn( vW.xz * 0.061 ) * 0.6 + vn( vW.xz * 0.19 + 7.0 ) * 0.4, d2 = vn( vec2( vW.x + vW.y * 0.6, vW.z - vW.y * 0.6 ) * 0.33 ), k = smoothstep( 3800.0, 1100.0, distance( vW, uCam ) ); fN = normalize( vec3( xz.x + ( d2 - 0.5 ) * 0.16 * k, sqrt( max( 0.04, 1.0 - dot( xz, xz ) ) ), xz.y + ( d1 - 0.5 ) * 0.16 * k ) ); vec3 c = texture2D( uFC, vF ).rgb * ( 1.0 + ( ( d1 - 0.5 ) * 0.5 + ( d2 - 0.5 ) * 0.55 ) * k );
      ${dry ? 'float rk = smoothstep( 0.90, 0.72, fN.y ); vec3 l = texture2D( uStr, vec2( 0.5, ( vW.y + d1 * 7.0 ) / 512.0 ) ).rgb; c = mix( c, l * l * ( 0.62 + 0.6 * d2 ), rk * 0.88 );' : 'float wd = vn( vW.xz * 0.0043 ) * 0.62 + vn( vW.xz * 0.019 + 5.0 ) * 0.38; wd = smoothstep( 0.47, 0.56, wd + ( d1 - 0.5 ) * 0.10 ) * smoothstep( 0.60, 0.76, s.g > 0.0 ? fN.y : 1.0 ) * smoothstep( uWood.w + 50.0, uWood.w - 50.0, vW.y + ( d1 - 0.5 ) * 60.0 ); c = mix( c, uWood.rgb * ( 0.45 + 1.1 * mix( 0.5, d1 * 0.5 + d2 * 0.5, k ) ), wd * 0.82 );'} diffuseColor.rgb = c * ( 0.35 + 0.65 * s.g ); }`], rep: [['#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( fN, 0.0 ) ).xyz );']] });
  const W8 = RA / 8; for (let w = 0; w < 8; w++) { if (due()) await rest(); const g = new Geo('aS'); for (let r = 0; r <= RR; r++) for (let a = 0; a <= W8; a++) { const A = w * W8 + a, i = r * RA + A % RA, q = Math.max(Math.abs(X[i]), Math.abs(Z[i])); g.v(X[i], ring[i] - 34 * smooth(1296, 1262, q), Z[i], 0, 1, 0, (A) / RA, r / RR, V[i]); }
    for (let r = 0; r < RR; r++) for (let a = 0; a < W8; a++) { const i = r * (W8 + 1) + a, j = i + W8 + 1; g.i.push(i, i + 1, j, i + 1, j + 1, j); } const me = new THREE.Mesh(g.build(), m); me.geometry.computeBoundingSphere(); me.receiveShadow = true; me.renderOrder = 5; group.add(me); }
}

// sun visibility (terrain self-shadow + tree shade) and control map
export async function bakeMaps(track, sky, trees, q) {
  const S = 1280, px = WORLD / S, d = sky.dir, hl = Math.hypot(d.x, d.z), dx = d.x / hl, dz = d.z / hl, tan = d.y / hl; const hv = new Float32Array((GRID + 1) ** 2).fill(1), N = GRID + 1, H = track.H;
  if (!sky.L.flat) for (let b = 0; b < N; b += 1) { if (due()) await rest(); for (let a = 0; a < N; a += 1) { const x = a * CELL - HALF, z = b * CELL - HALF, h = H[b * N + a] + .5; let v = 1; for (let s = 8; s < 900; s *= 1.22) { const X = x + dx * s, Z = z + dz * s; if (Math.abs(X) > HALF || Math.abs(Z) > HALF) break; const e = (h + tan * s - track.grid(H, X, Z)) / (s * .035 + 1.2); if (e < v) v = e; if (v <= 0) { v = 0; break; } } hv[b * N + a] = v; } }
  const stL = track.def.biome === 'desert' ? .42 : .8, steep = (x, z) => { const a = clamp(Math.round((x + HALF) / CELL), 1, GRID - 1), b = clamp(Math.round((z + HALF) / CELL), 1, GRID - 1), k = b * (GRID + 1) + a, H = track.H; return Math.hypot(H[k + 1] - H[k - 1], H[k + GRID + 1] - H[k - GRID - 1]) / (2 * CELL) > stL; }; const soil = track.land.soil, wy = track.waterY, shade = new Float32Array(S * S), occ = new Float32Array(S * S); const splat = (A, x, z, rx, rz, amt, ang) => { const c = Math.cos(ang), s = Math.sin(ang), R = Math.max(rx, rz); const i0 = Math.max(0, Math.floor((x - R + HALF) / px)), i1 = Math.min(S - 1, Math.ceil((x + R + HALF) / px)), j0 = Math.max(0, Math.floor((z - R + HALF) / px)), j1 = Math.min(S - 1, Math.ceil((z + R + HALF) / px)); for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const X = (i + .5) * px - HALF - x, Z = (j + .5) * px - HALF - z, u = (X * c + Z * s) / rx, v = (-X * s + Z * c) / rz, r = u * u + v * v; if (r < 1) A[j * S + i] += amt * (1 - r); } };
  const ang = Math.atan2(dz, dx); for (const t of trees) { if (due()) await rest(); const len = Math.min(70, t.h * .55 / tan); if (!sky.L.flat) splat(shade, t.x - dx * len, t.z - dz * len, Math.max(t.r * .9, len * .8), t.r * .95, 1.15, ang); splat(occ, t.x, t.z, t.r * 1.9, t.r * 1.9, .5, 0); }
  const lit = new Float32Array(S * S); if (sky.L.night) for (const l of track.lamps()) { splat(lit, l.x + l.nx * 9, l.z + l.nz * 9, 40, 40, .62, 0); splat(lit, l.x + l.nx * 7, l.z + l.nz * 7, 17, 17, .5, 0); } const bk = new Uint8Array(S * S * 4), ct = new Uint8Array(S * S * 4), o = {};
  for (let j = 0; j < S; j++) { if (due()) await rest(); for (let i = 0; i < S; i++) { const x = (i + .5) * px - HALF, z = (j + .5) * px - HALF, k = (j * S + i) * 4, t = track.grid(hv, x, z), e = track.grid(track.D, x, z); bk[k] = 255 * t * Math.exp(-1.7 * shade[j * S + i]); bk[k + 1] = 255 * t; bk[k + 2] = 255 * Math.min(1, lit[j * S + i] ** 2 * .72 + lit[j * S + i] * .10); bk[k + 3] = 255;
    let g = 0; if (e < 26 && e > 0) { const h = track.find(x, z, 40); if (h >= 0) { track.surface(x, z, h, o); g = track.gravel(o) && Math.abs(o.d) < o.lim - .8 ? 1 : 0; } } ct[k] = 255 * clamp(occ[j * S + i] * 1.25, 0, 1); ct[k + 1] = g ? 255 : soil[j * S + i] > 150 || steep(x, z) ? 76 : 0; // 76: no grass blades, ground keeps its painted colour
     ct[k + 2] = 255 * clamp(1 - occ[j * S + i] * .42, .4, 1); const wd = wy > -900 ? wy - track.grid(H, x, z) : 0; ct[k + 3] = wd > 0 ? 255 - Math.min(250, wd * 20) : 255; } }
  const mk = (a) => { const t = new THREE.DataTexture(a, S, S); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; }; U.uBake.value = mk(bk); U.uCtl.value = mk(ct); return { bk, ct, S };
}
export function buildWater(track, scene, sky, cube) {
  const d = track.def; if (!d.lake && !d.sea) return null; const g = d.lake ? new THREE.PlaneGeometry(d.land ? 2540 : d.lake.r * 3.4, d.land ? 2540 : d.lake.r * 3.4) : new THREE.PlaneGeometry(16000, d.land ? 10000 : 8000); g.rotateX(-Math.PI / 2); const m = new THREE.MeshPhysicalMaterial({ color: d.sea ? 0x04161c : 0x06140f, roughness: .06, metalness: 0, transparent: !d.sea, opacity: .93, ior: 1.33 }); const cu = { value: cube };
  skr(m, { key: 'water' + (cube ? 'c' : ''), uniforms: { uWC: cu }, frag: [GLSL_NOISE + `uniform float uTime; uniform sampler2D uCtl; uniform samplerCube uWC; vec3 wN; float wR; float wv( vec2 p, float t ) { return vn( p + t * vec2( 0.9, 0.35 ) ) + 0.5 * vn( p * 2.3 - t * vec2( 0.5, 0.9 ) ) + 0.25 * vn( p * 5.1 + t ); }`, `{ float D = distance( vW, uCam ); vec2 p = vW.xz * ${d.sea ? '0.16' : '0.42'}; float e = 0.12, t = uTime * ${d.sea ? '0.7' : '0.5'}; float a = wv( p, t ), b = wv( p + vec2( e, 0.0 ), t ), c = wv( p + vec2( 0.0, e ), t ); float amp = ${d.sea ? '0.11' : '0.045'} / ( 1.0 + D * 0.0016 ); vec2 fw = fwidth( p ); float al = clamp( max( fw.x, fw.y ) * 1.3, 0.0, 8.0 ); amp /= 1.0 + al * al * 2.0; wR = mix( 0.06, 0.26, al / ( al + 0.7 ) ); wN = normalize( vec3( ( a - b ) / e * amp, 1.0, ( a - c ) / e * amp ) );
    // depth from the control map: pale shallows, foam where the swell runs out
    vec2 q = abs( vW.xz ); float dep = max( q.x, q.y ) < 1270.0 ? ( 1.0 - texture2D( uCtl, vW.xz / 2560.0 + 0.5 ).a ) * 12.75 : 12.0; diffuseColor.rgb = mix( ${d.sea ? 'vec3( 0.035, 0.105, 0.10 )' : 'vec3( 0.045, 0.060, 0.035 )'}, diffuse, smoothstep( 0.2, 7.0, dep ) );
    ${d.sea ? 'if ( dep < 5.0 ) { float n = vn( vW.xz * 0.22 + t * 0.12 ), m = vn( vW.xz * 1.7 - t * 0.4 ) * 0.6 + vn( vW.xz * 4.1 + t * 0.3 ) * 0.4; float run = 0.5 + 0.5 * sin( uTime * 0.55 + n * 6.0 - dep * 2.6 ); float fo = smoothstep( 1.5, 0.1, dep + ( n - 0.5 ) * 1.2 ) * smoothstep( 0.30, 0.62, m ) + smoothstep( 0.90, 1.0, run ) * smoothstep( 4.0, 0.8, dep ) * smoothstep( 0.42, 0.6, m ); fo = clamp( fo, 0.0, 0.9 ); diffuseColor.rgb = mix( diffuseColor.rgb, vec3( 0.72, 0.76, 0.77 ), fo ); wR = mix( wR, 0.8, fo ); }' : ''} }`], rep: [['#include <roughnessmap_fragment>', 'float roughnessFactor = wR;'], ['#include <normal_fragment_maps>', 'normal = normalize( ( viewMatrix * vec4( wN, 0.0 ) ).xyz );']] });
  const me = new THREE.Mesh(g, m); me.position.set(d.lake && !d.land ? d.lake.x : 0, track.waterY, d.lake ? (d.land ? 0 : d.lake.z) : d.sea.d + (d.land ? 2900 : 3900)); /* a land people draw on has water in every arm the map shows */ me.receiveShadow = true; scene.add(me); return me;
}
