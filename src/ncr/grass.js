// Grass where the satellite sees green: tufts in 8 m squares around the car, thicker and greener where the ground is greener.
import * as THREE from 'three'; import { skr } from '../game/gfx.js'; import { TS } from './decode.js'; import { Turf } from '../game/turf.js';
const S = 8, h2 = (a, b) => { const v = Math.sin(a * 12.9898 + b * 78.233) * 43758.5453; return v - Math.floor(v); };
export class Grass {
  constructor(scene, rep, city, q) {
    this.city = city; this.R = { low: 0, medium: 30, high: 42, ultra: 52 }[q] ?? 30; this.per = q === 'ultra' ? 190 : q === 'high' ? 150 : 100; if (!this.R) return; const r = Math.ceil(this.R / S) + 1, slots = this.slots = Math.ceil(r * r * 3.6); this.free = Array.from({ length: slots }, (_, i) => i); this.on = new Map();
    const P = [], N = [], H = [], B = 7; for (let i = 0; i < B; i++) { const a = i / B * 6.283 + i, d = .03 + .11 * h2(i, 3), c = Math.cos(a), s = Math.sin(a), w = .014 + .01 * h2(i, 5), l = .6 + .4 * h2(i, 7), e = .10 + .16 * h2(i, 9), x = c * d, z = s * d, px = -s * w, pz = c * w; for (const [X, Y, Z, h] of [[x - px, 0, z - pz, 0], [x + px, 0, z + pz, 0], [x + c * e * .35 + px * .7, .55 * l, z + s * e * .35 + pz * .7, .55], [x - px, 0, z - pz, 0], [x + c * e * .35 + px * .7, .55 * l, z + s * e * .35 + pz * .7, .55], [x + c * e, l, z + s * e, 1]]) { P.push(X, Y, Z); N.push(c * .35, .9, s * .35); H.push(h); } }
    const G = this.G = new THREE.InstancedBufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); G.setAttribute('aH', new THREE.Float32BufferAttribute(H, 1)); this.a = new THREE.InstancedBufferAttribute(new Float32Array(slots * this.per * 4), 4); this.b = new THREE.InstancedBufferAttribute(new Float32Array(slots * this.per * 2), 2); for (const x of [this.a, this.b]) x.setUsage(THREE.DynamicDrawUsage); G.setAttribute('iA', this.a); G.setAttribute('iB', this.b); G.instanceCount = slots * this.per;
    this.m = skr(new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0, side: THREE.DoubleSide }), { key: 'citygrass', vert: ['uniform vec3 uCam; uniform float uTime, uWind; attribute float aH; attribute vec4 iA; attribute vec2 iB; varying float vH, vG;', `#include <begin_vertex>\n { float d = distance( iA.xz, uCam.xz ), k = iA.w * ( 1.0 - smoothstep( ${(this.R * .62).toFixed(1)}, ${this.R.toFixed(1)}, d ) ), c = cos( iB.x ), s = sin( iB.x ); transformed = vec3( c * position.x - s * position.z, position.y, s * position.x + c * position.z ) * vec3( 1.5, 1.0, 1.5 ) * k; transformed.x += aH * aH * k * 0.35 * sin( uTime * 1.7 + iA.x * 0.6 + iA.z * 0.4 ) * uWind; transformed += iA.xyz; vH = aH; vG = iB.y; vCY = 0.3; }`], frag: ['varying float vH, vG; float gR, gM; vec3 gE;', '{ vec3 dry = vec3( 0.27, 0.22, 0.10 ), wet = vec3( 0.075, 0.125, 0.030 ); diffuseColor.rgb = mix( dry, wet, vG ) * mix( 0.45, 1.25, vH ); gR = 0.85; gM = 0.0; gE = vec3( 0.0 ); }'], rep }); const M = this.mesh = new THREE.Mesh(G, this.m); M.frustumCulled = false; M.receiveShadow = true; M.layers.set(1); /* not in reflections */ M.renderOrder = 4; M.still = true; M.matrixAutoUpdate = false; scene.add(M);
  }
  fill(i, cx, cz) { // one square: positions from the ground, density from the greenness of that spot
    const A = this.a.array, B = this.b.array, o = i * this.per, t = this.city.tile(cx * S + 4, cz * S + 4), g = t?.green; for (let k = 0; k < this.per; k++) { const j = (o + k) * 4, x = (cx + h2(cx + k * .37, cz - k)) * S, z = (cz + h2(cz - k * .71, cx + k)) * S; let v = 0; if (g) { const u = Math.min(511, Math.max(0, Math.floor((x - t.cx + TS / 2) / 2))), w = Math.min(511, Math.max(0, Math.floor((z - t.cz + TS / 2) / 2))); v = g[w * 512 + u] / 255; } const r = h2(x, z), on = v > .10 + r * .5 && !(this.skip && this.skip(x, z)); A[j] = x; A[j + 1] = on ? this.city.dem(x, z) - .02 : -999; A[j + 2] = z; A[j + 3] = on ? .10 + .20 * h2(z, x) * (.5 + v) : 0; B[(o + k) * 2] = r * 6.283; B[(o + k) * 2 + 1] = Math.min(1, Math.max(0, v * 1.5 - .35 + (h2(x * 3, z) - .5) * .3)); }
    for (const a of [this.a, this.b]) { a.addUpdateRange(o * a.itemSize, this.per * a.itemSize); a.needsUpdate = true; }
  }
  update(p) {
    if (!this.R) return; for (const a of [this.a, this.b]) if (a.updateRanges.length > 24) a.clearUpdateRanges(); const px = p.x / S, pz = p.z / S, r = this.R / S; for (const [k, s] of this.on) if (Math.hypot(s.x + .5 - px, s.z + .5 - pz) > r + 1.2) { this.on.delete(k); this.free.push(s.i); }
    let n = 0; const lim = this.on.size < 20 ? 40 : 4; for (let j = Math.floor(pz - r); j <= pz + r && n < lim; j++) for (let i = Math.floor(px - r); i <= px + r && n < lim; i++) { if (Math.hypot(i + .5 - px, j + .5 - pz) > r + .5) continue; const k = i * 100003 + j; if (this.on.has(k) || !this.free.length || !this.city.tile(i * S + 4, j * S + 4)) continue; const s = { x: i, z: j, i: this.free.pop() }; this.on.set(k, s); this.fill(s.i, i, j); n++; }
  }
  dispose() { if (!this.R) return; this.mesh.removeFromParent(); this.G.dispose(); this.m.dispose(); }
}

// ---- mown grass of the campus: every lawn, pitch and the cricket ground, blade by blade near the car. A small moving map tells the shader how high the ground is and how long the grass
const NW = 96, ST = .5, wrap = (i) => ((i % NW) + NW) % NW;
const TINT = /* glsl */`uniform sampler2D uTw;
vec4 tw_( ivec2 i ) { ivec2 k = ivec2( mod( vec2( i ), ${NW}.0 ) ); return texelFetch( uTw, k, 0 ); }
vec4 turfAt( vec2 p, out vec3 col ) {
  vec2 u = p / ${ST.toFixed(1)} - 0.5, f0 = floor( u ), f = u - f0; ivec2 i = ivec2( f0 ); vec4 a = tw_( i ), b = tw_( i + ivec2( 1, 0 ) ), c = tw_( i + ivec2( 0, 1 ) ), d = tw_( i + ivec2( 1, 1 ) ), m = mix( mix( a, b, f.x ), mix( c, d, f.x ), f.y ), n = f.x < 0.5 ? ( f.y < 0.5 ? a : c ) : ( f.y < 0.5 ? b : d );
  float md = vn( p * 0.21 + 7.0 ), b2 = vn( p * 0.055 + 3.0 ), cl = vn( p * 2.3 ) * 0.6 + vn( p * 7.1 ) * 0.4, h = m.g; vec3 g = vec3( 0.092, 0.158, 0.022 ); float dry = 0.10;
  if ( n.b > 30.0 && n.b < 32.0 ) { vec2 q = p - vec2( 35.9, - 317.1 ); g *= 1.0 + 0.10 * sign( sin( q.x * 0.5712 ) ) * step( length( q ), 70.0 ); float y = smoothstep( 0.50, 0.85, md * 0.55 + b2 * 0.45 ) * 0.8; g = mix( g, g * vec3( 1.42, 1.10, 1.05 ), y ); dry += 0.3 * y; h *= 1.0 - 0.75 * smoothstep( 0.70, 0.84, md * 0.6 + b2 * 0.3 + 0.06 ); if ( abs( q.x ) < 13.0 && abs( q.y ) < 14.5 ) { g = mix( g, vec3( 0.245, 0.200, 0.092 ), 0.85 ); } }
  else { g *= 0.92; float y = smoothstep( 0.5, 0.85, md ) * 0.6; g = mix( g, g * vec3( 1.35, 1.10, 1.0 ), y ); dry += 0.25 * y; }
  if ( n.b > 11.5 && n.b < 12.5 ) { dry = 0.35; h *= 0.35 + 1.1 * cl; }
  col = g * ( 0.72 + 0.56 * cl ); h *= 0.80 + 0.4 * cl; return vec4( m.r, step( 0.004, n.g ) * h, n.b > 11.5 && n.b < 12.5 ? 1.5 : 1.0, dry ); }
`;
export class Lawn {
  constructor(scene, city, q, extra, noise) {
    this.city = city; this.x = extra; this.d = new Float32Array(NW * NW * 4); this.t = new THREE.DataTexture(this.d, NW, NW, THREE.RGBAFormat, THREE.FloatType); this.t.needsUpdate = true; this.ox = this.oz = 1e9;
    this.turf = new Turf(scene, q, { key: 'lawn', pars: noise, at: TINT, uniforms: { uTw: { value: this.t } }, tail: '\n vCY = 0.3;' }); this.mesh = this.turf.mesh; this.near = [];
  }
  // [length of the grass, kind] at a spot: 0 where none is mown
  kind(x, z) {
    const X = x - 35.9, Z = z + 317.1, r = Math.hypot(X, Z); if (r < 78) { if (Math.abs(Z) < 11.7 && Math.abs(X) < 9.4 && Math.abs(X - Math.round(X / 3.75) * 3.75) < 1.8) return NO; return [Math.abs(r - 69.5) < .5 ? 0 : Math.abs(X) < 13 && Math.abs(Z) < 14.5 ? .026 : r < 69 ? .058 : .085, 31]; }
    const T = this.city.tile(x, z); if (!T) return NO; const c = T.ground[Math.min(511, Math.max(0, ((z - T.cz + TS / 2) / 2) | 0)) * 512 + Math.min(511, Math.max(0, ((x - T.cx + TS / 2) / 2) | 0))]; if (c < 32) return NO; const own = this.x.plots[c > 127 ? c - 128 : c - 32]; // the same plot the ground is painted as
    for (const p of this.near) { if (p !== own) continue; const t = Math.floor(p[7] + .5); const a = x - p[0], b = z - p[1], u = Math.abs(a * p[2] + b * p[3]) - p[4] + p[6], v = Math.abs(-a * p[3] + b * p[2]) - p[5] + p[6], s = Math.hypot(Math.max(u, 0), Math.max(v, 0)) + Math.min(Math.max(u, v), 0) - p[6]; if (s > -.35) continue; if (t === 12) for (const w of this.x.walk || []) { const ux = w[2] - w[0], uz = w[3] - w[1], f = Math.max(0, Math.min(1, ((x - w[0]) * ux + (z - w[1]) * uz) / (ux * ux + uz * uz + 1e-6))); if (Math.hypot(x - w[0] - ux * f, z - w[1] - uz * f) < w[4] + .3) return NO; } return t === 0 ? [.095, 0] : t === 5 ? [.065, 5] : t === 12 ? [.20, 12] : NO; }
    return NO;
  }
  update(p, f) {
    if (!this.mesh) return; const R = this.turf.reach, i0 = Math.round((p.x + f.x * R * .62) / ST) - NW / 2, j0 = Math.round((p.z + f.z * R * .62) / ST) - NW / 2; if (Math.abs(i0 - this.ox) < 3 && Math.abs(j0 - this.oz) < 3) return;
    const cx = (i0 + NW / 2) * ST, cz = (j0 + NW / 2) * ST; if (!this.city.tile(cx, cz)) return; this.near = (this.x.plots || []).filter((q) => { const t = Math.floor(q[7] + .5); return (t === 0 || t === 5 || t === 12) && Math.hypot(q[0] - cx, q[1] - cz) < Math.hypot(q[4], q[5]) + NW * ST * .71; }); const any = this.near.length || Math.hypot(cx - 35.9, cz + 317.1) < 78 + NW * ST * .71; this.mesh.visible = !!any; if (!any) { this.ox = this.oz = 1e9; return; }
    const D = this.d, all = Math.abs(i0 - this.ox) >= NW || Math.abs(j0 - this.oz) >= NW; for (let j = j0; j < j0 + NW; j++) for (let i = i0; i < i0 + NW; i++) { if (!all && i >= this.ox && i < this.ox + NW && j >= this.oz && j < this.oz + NW) continue; const o = (wrap(j) * NW + wrap(i)) * 4, x = (i + .5) * ST, z = (j + .5) * ST, k = this.kind(x, z); D[o] = this.city.dem(x, z); D[o + 1] = k[0]; D[o + 2] = k[1]; }
    this.ox = i0; this.oz = j0; this.t.needsUpdate = true;
  }
  dispose() { this.turf.dispose(); this.t.dispose(); }
}
const NO = [0, 99];
