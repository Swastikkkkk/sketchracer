// Nitro: a bottle that empties in about four seconds and fills again as you drive, faster while sliding, and the fire it throws out behind the tail lamps.
import * as THREE from 'three';
import { U, TW } from './gfx.js'; import { clamp } from './noise.js';
const MAX = 16, PUFF = 18, f = new THREE.Vector3(), l = new THREE.Vector3(), u = new THREE.Vector3();
export const BURN = 4.2, FILL = 40;
export class Flames {
  constructor(scene) { // each jet is a run of soft puffs that boil and burn out on the way back, so it reads as fire from behind as well as from the side
    const g = this.g = new THREE.InstancedBufferGeometry(), q = new THREE.PlaneGeometry(2, 2); g.index = q.index; g.setAttribute('position', q.attributes.position); const at = (n) => new THREE.InstancedBufferAttribute(new Float32Array(MAX * PUFF * n), n).setUsage(THREE.DynamicDrawUsage); g.setAttribute('aO', this.o = at(4)); g.setAttribute('aD', this.d = at(4)); const id = new Float32Array(MAX * PUFF); for (let i = 0; i < id.length; i++) id[i] = i % PUFF / PUFF; g.setAttribute('aI', new THREE.InstancedBufferAttribute(id, 1)); g.instanceCount = 0; this.t = { value: 0 }; this.n = 0;
    const m = new THREE.ShaderMaterial({ uniforms: { uTW: U.uTW, t: this.t }, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcColorFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor,
      vertexShader: `attribute vec4 aO, aD; attribute float aI; uniform float t; varying vec2 v; varying vec3 vK; float h( float x ){ return fract( sin( x * 12.9898 ) * 4375.85 ); } void main(){ float c = t * 5.5 + aI + aD.w * 0.37, z = fract( c ), k = floor( c ) + aI * 31.0 + aD.w * 7.0, L = aO.w; vec3 d = normalize( aD.xyz ); vec3 p = aO.xyz + d * z * L; float j = z * ( 0.05 + 0.10 * L ); p += ( vec3( h( k ), h( k + 3.0 ), h( k + 5.0 ) ) - 0.5 ) * j; p.y += z * z * 0.10 * L; float w = ( 0.075 + 0.17 * z * min( 1.3, L ) ) * ( 1.0 - 0.45 * z * z ) * ( 0.75 + 0.5 * h( k + 9.0 ) ); float r = h( k + 1.0 ) * 6.2832 + z * 2.0; v = position.xy; vK = vec3( z, h( k + 2.0 ), L ); vec4 m = viewMatrix * vec4( p, 1.0 ); m.xy += mat2( cos( r ), sin( r ), - sin( r ), cos( r ) ) * position.xy * w; m.z += 0.05; gl_Position = projectionMatrix * m; }`,
      fragmentShader: TW + `uniform float t; varying vec2 v; varying vec3 vK; float h( vec2 p ){ p = fract( p * vec2( 0.1031, 0.1030 ) ); p += dot( p, p.yx + 33.33 ); return fract( ( p.x + p.y ) * p.x * 7.0 ); } float n( vec2 p ){ vec2 i = floor( p ), f = fract( p ); f = f * f * ( 3.0 - 2.0 * f ); return mix( mix( h( i ), h( i + vec2( 1.0, 0.0 ) ), f.x ), mix( h( i + vec2( 0.0, 1.0 ) ), h( i + 1.0 ), f.x ), f.y ); }
        void main(){ float r = length( v ), z = vK.x; if ( r > 1.0 ) discard; vec2 q = v * 1.7 + vK.y * 40.0; float k = n( q ) * 0.6 + n( q * 2.3 + 7.0 ) * 0.4; float a = clamp( ( 1.0 - r ) * 1.7 - k * ( 0.35 + 1.0 * z ), 0.0, 1.0 ); a *= ( 1.0 - z ) * min( 1.0, 0.35 + z * 6.0 ); vec3 c = mix( vec3( 0.7, 2.0, 5.2 ), vec3( 0.55, 0.5, 2.2 ), smoothstep( 0.04, 0.34, z ) ); c = mix( c, vec3( 3.4, 0.95, 0.12 ), smoothstep( 0.22, 0.62, z + 0.35 * ( vK.y - 0.5 ) ) ); c += vec3( 1.6, 1.8, 2.0 ) * ( 1.0 - smoothstep( 0.0, 0.16, z ) ) * a; gl_FragColor = vec4( tw( c * a * 0.46 ), 1.0 ); }` });
    this.mesh = new THREE.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = 7; this.mesh.visible = false; scene.add(this.mesh);
  }
  begin(dt) { this.n = 0; this.t.value = (this.t.value + dt) % 200; }
  add(x, y, z, dx, dy, dz, len, seed) { if (this.n >= MAX) return; const O = this.o.array, D = this.d.array; for (let k = this.n++ * PUFF, e = k + PUFF; k < e; k++) { const i = k * 4; O[i] = x; O[i + 1] = y; O[i + 2] = z; O[i + 3] = len; D[i] = dx; D[i + 1] = dy; D[i + 2] = dz; D[i + 3] = seed; } }
  end() { const n = this.n * PUFF; this.g.instanceCount = n; this.mesh.visible = n > 0; if (n) { this.o.addUpdateRange(0, n * 4); this.d.addUpdateRange(0, n * 4); this.o.needsUpdate = this.d.needsUpdate = true; } }
}
// a rival opens the bottle on a straight, once it is full
export function rival(e, dt) { const c = e.car, still = c.brakeIn < .05 && Math.abs(c.steer) < .06; if ((e.nosT = (e.nosT || 0) - dt) < 0 && (e.nos?.tank ?? 1) > .95 && c.throttle > .96 && Math.abs(c.steer) < .03 && c.speed > 30 && Math.random() < dt * .12) e.nosT = 1.6; return e.nosT > 0 && still; }
// one bottle per car. want: the button. Returns true on the frame it lights
export function bottle(e, want, dt) {
  const c = e.car, N = e.nos ||= { tank: 1, on: false, pop: 0, big: 0, dry: false }; if (!want) N.dry = false; const ok = want && !N.dry && c.gear > 0 && c.throttle + (c.shiftT > 0 ? 1 : 0) > .05 && c.brakeIn < .3 && N.tank > (N.on ? 0 : .06), lit = ok && !N.on; N.on = ok;
  if (ok) { N.tank = Math.max(0, N.tank - dt / BURN); if (!N.tank) N.dry = true; } else if (c.speed > 5) N.tank = Math.min(1, N.tank + dt / FILL * ((c.slipMax || 0) > .5 && c.speed > 10 ? 2 : 1));
  c.nos = clamp((c.nos || 0) + (ok ? dt * 9 : -dt * 6), 0, 1); return lit;
}
// fire, pops and sparks at the tail lamps, from the drawn pose so nothing trails behind the car
export function fire(e, W, dt, own, audio) {
  const N = e.nos, c = e.car, k = c.nos || 0; if (!N || k < .02) return; const B = e.def.lamp.tail, g = e.view.g, p = g.position, q = g.quaternion, F = W.flames, G = W.glows; f.set(0, 0, 1).applyQuaternion(q); l.set(1, 0, 0).applyQuaternion(q); u.set(0, 1, 0).applyQuaternion(q);
  if (dt) { N.big = Math.max(0, N.big - dt * 7); if ((N.pop -= dt) < 0 && N.on) { N.pop = .07 + Math.random() * .2; N.big = .5 + Math.random() * .7; N.side = Math.random() < .5 ? 1 : -1; if (own) audio?.pop(.5 + N.big * .5); } }
  for (let s = -1; s < 2; s += 2) { const b = N.big * (s === N.side ? 1 : .55), len = k * (.95 + .5 * Math.min(1, c.speed / 60) + b * .8) * (.9 + Math.random() * .2), z = B[2] - .02, x = p.x + f.x * z + l.x * B[0] * s + u.x * B[1], y = p.y + f.y * z + l.y * B[0] * s + u.y * B[1], w = p.z + f.z * z + l.z * B[0] * s + u.z * B[1]; F.add(x, y, w, -f.x, -f.y + .05, -f.z, len, s * 2 + e.id);
    G.add(x - f.x * .12, y, w - f.z * .12, .5 + b * .5, (.12 + b * .9) * k, (.3 + b * .3) * k, (1.0 + b * .1) * k);
    if (dt && b > .75 && Math.random() < dt * 26) W.fx.sparks(x - f.x * .3, y, w - f.z * .3, c.v[0] * .8 - f.x * 5, c.v[2] * .8 - f.z * 5, 2); }
}
