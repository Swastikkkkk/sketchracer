// Living turf: real blades of grass close to the car, one square patch of them repeated on a grid that travels with the camera.
// Every blade stands on the ground, takes its colour from it, bends in gusts, lets the sun through and lies flat where the car stands. Further out the ground's own shader takes over.
import * as THREE from 'three'; import { skr, viewOnly, U } from './gfx.js'; import { rng } from './noise.js';
// blades a patch, size of a patch in metres, patches along a side
const LEVEL = { medium: [60, .64, 34], high: [72, .60, 44], ultra: [76, .58, 54] };
U.uCarP ||= { value: new THREE.Vector4(0, 0, 0, 1) }; // where the car stands: x, z, and the way it points
const PARS = /* glsl */`attribute vec4 aB; attribute vec2 aV, aC; uniform vec3 uCam; uniform vec2 uFwd; uniform vec4 uCarP; uniform float uTime, uWind; uniform vec3 uTf; varying vec3 vTc, vTn; varying float vTh;
float t21( vec2 p ) { p = fract( p * vec2( 123.34, 456.21 ) ); p += dot( p, p + 45.32 ); return fract( p.x * p.y ); }
`;
// uTf: patch size, patches along a side, reach. The host gives vec4 turfAt( root, out colour ): ground height, blade height, how upright, dryness
const BODY = /* glsl */`#include <begin_vertex>
{ float S = uTf.x, N = uTf.y; vec2 mid = uCam.xz + uFwd * uTf.z * 0.62, cell = floor( mid / S ) - floor( N * 0.5 ) + aC; float r0 = t21( cell + 0.5 ), q4 = floor( r0 * 4.0 ); vec2 b = aB.xy - 0.5; b = q4 < 1.0 ? b : q4 < 2.0 ? vec2( - b.y, b.x ) : q4 < 3.0 ? - b : vec2( b.y, - b.x );
  vec2 root = ( cell + 0.5 + b ) * S; float r1 = fract( aB.z + r0 * 7.13 ), r2 = fract( aB.w + r0 * 3.71 ), dd = distance( root, uCam.xz ), rq = distance( root, mid ) / uTf.z, rim = ( 1.0 - 0.45 * smoothstep( 0.35, 0.95, rq ) ) * step( rq, 0.98 - 0.62 * pow( fract( r1 * 3.7 + r2 * 5.1 ), 1.6 ) ); vec3 col; vec4 at = turfAt( root, col );
  float h = at.y * ( 0.55 + 0.75 * r1 ) * rim; vec2 cd = root - uCarP.xy; vec2 cl = abs( vec2( cd.x * uCarP.w - cd.y * uCarP.z, cd.x * uCarP.z + cd.y * uCarP.w ) ); float under = ( 1.0 - smoothstep( 0.85, 1.15, cl.x ) ) * ( 1.0 - smoothstep( 2.1, 2.6, cl.y ) ); h *= 1.0 - 0.7 * under; float on = step( 0.012, h );
  float an = r2 * 6.2832, t = aV.y; vec2 dir = vec2( cos( an ), sin( an ) ), sd = vec2( - dir.y, dir.x ); float w = ( 0.0052 + 0.0042 * r1 + h * 0.022 ) * ( 1.0 + dd * 0.14 ); // a blade never gets thinner than the screen can show
  float gust = 0.5 + 0.5 * sin( root.x * 0.33 + root.y * 0.21 - uTime * 1.9 + 1.3 * sin( root.y * 0.11 + uTime * 0.7 ) ), sway = ( 0.10 + 0.34 * gust * gust + 0.06 * sin( uTime * 6.0 + an * 3.0 ) ) * uWind; float lean = ( 0.22 + 0.55 * r2 ) * at.z;
  vec2 bend = ( dir * lean + vec2( 0.82, 0.57 ) * sway ) * h * t * t; transformed = vec3( root.x, at.x - 0.004, root.y ) + on * vec3( sd.x * aV.x * w * ( 1.0 - 0.45 * t ) + bend.x, h * t * ( 1.0 - 0.22 * t * lean ), sd.y * aV.x * w * ( 1.0 - 0.45 * t ) + bend.y );
  vTh = t; vTn = normalize( vec3( dir.x * 0.26 + sd.x * aV.x * 0.25, 1.0, dir.y * 0.26 + sd.y * aV.x * 0.25 ) ); float dry = step( 1.0 - at.w, fract( r1 * 5.3 + r2 ) ); vTc = mix( col, vec3( dot( col, vec3( 0.75, 0.75, 0.6 ) ) ) * vec3( 1.55, 1.22, 0.62 ), dry * 0.8 ) * mix( vec3( 0.88, 0.96, 0.80 ), vec3( 1.16, 1.08, 1.02 ), r1 ) * mix( 0.74, 1.34, t ) * mix( 1.0, 0.88 + 0.3 * gust, t ); }
`;
export class Turf {
  // o: { pars, at (glsl), uniforms, key }
  constructor(scene, qn, o) {
    const L = LEVEL[qn]; if (!L) return; const [nb, S, N] = L, R = rng(17), g = new THREE.InstancedBufferGeometry(), V = [], A = [], P = [], Nn = [], I = [];
    for (let i = 0; i < nb; i++) { const c = [(i % 6 + R()) / 6 % 1, R(), R(), R()], b = V.length / 2; for (const [x, t] of [[-1, 0], [1, 0], [0, 1]]) { V.push(x, t); A.push(...c); P.push(0, 0, 0); Nn.push(0, 1, 0); } I.push(b, b + 1, b + 2); }
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); g.setAttribute('aV', new THREE.Float32BufferAttribute(V, 2)); g.setAttribute('aB', new THREE.Float32BufferAttribute(A, 4)); g.setIndex(I); const C = []; for (let i = 0; i < N * N; i++) C.push([i % N, Math.floor(i / N)]); C.sort((a, b) => Math.hypot(a[0] - N / 2, a[1] - N / 2) - Math.hypot(b[0] - N / 2, b[1] - N / 2)); const D = C.filter((c) => Math.hypot(c[0] + .5 - N / 2, c[1] + .5 - N / 2) < N / 2 + .6); g.setAttribute('aC', new THREE.InstancedBufferAttribute(new Float32Array(D.flat()), 2)); g.instanceCount = this.full = D.length;
    this.reach = S * N / 2; const m = this.m = new THREE.MeshStandardMaterial({ roughness: .78, metalness: 0, side: THREE.DoubleSide });
    skr(m, { key: 'turf' + o.key, uniforms: { ...o.uniforms, uCarP: U.uCarP, uFwd: U.uFwd || (U.uFwd = { value: new THREE.Vector2() }), uTf: { value: new THREE.Vector3(S, N, this.reach) } }, vert: [o.pars + PARS + o.at, BODY + (o.tail || '')], frag: ['varying vec3 vTc, vTn; varying float vTh;', '{ diffuseColor.rgb = vTc; }'], rep: [['#include <normal_fragment_begin>', 'float faceDirection = 1.0; vec3 normal = normalize( ( viewMatrix * vec4( vTn, 0.0 ) ).xyz ); vec3 nonPerturbedNormal = normal;'], ['#include <lights_fragment_end>', `#include <lights_fragment_end>
 { reflectedLight.indirectSpecular *= 0.25 * vTh; reflectedLight.directSpecular *= 0.55 * vTh * vTh; reflectedLight.indirectDiffuse *= 0.55 + 0.45 * vTh;
 #ifndef NIGHT
 vec3 sL = normalize( ( viewMatrix * vec4( uSun, 0.0 ) ).xyz ); float bk = max( dot( - geometryViewDir, sL ), 0.0 ); reflectedLight.directDiffuse += directLight.color * ( 0.10 + 0.75 * bk * bk * bk ) * vTh * diffuseColor.rgb * vec3( 1.10, 1.12, 0.42 ) * RECIPROCAL_PI;
 #endif
 }`]] });
    const M = this.mesh = new THREE.Mesh(g, m); M.frustumCulled = false; M.receiveShadow = true; M.renderOrder = 2; M.still = true; M.matrixAutoUpdate = false; viewOnly(M); scene.add(M);
  }
  // the slower the machine, the smaller the patch: 0 all of it
  thin(n) { if (this.mesh) this.mesh.geometry.instanceCount = Math.round(this.full * [1, .62, .5, .4][n]); }
  dispose() { if (!this.mesh) return; this.mesh.removeFromParent(); this.mesh.geometry.dispose(); this.m.dispose(); }
}
