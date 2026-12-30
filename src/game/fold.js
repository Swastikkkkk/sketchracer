// Fold: the city bends while you drive through it. The world, the physics and the walls stay as they are; only the last step of every vertex, where it lands on the screen, is moved.
// One piece of code goes into every vertex shader on its way to the driver. It takes the point back from the screen into the space in front of the camera, bends it, and puts it back.
// Used on the /fold page alone: everywhere else the shaders are left untouched.
export const FOLD = { on: false, show: 'fold', t: 0, name: '', k: 0, c: null }, PULSE = { v: 0, t: 0, h: new Float32Array(20), s: new Float32Array(16) }; // PULSE: how hard the music hits now, and over the last half second
const GLSL = `
uniform highp vec4 fA, fB, fP; uniform highp vec3 fU, fF; uniform highp float fE[ 20 ]; uniform highp float fJ;
highp float fsc_( highp float t ) { return abs( t ) < 1e-3 ? 1.0 - t * t / 6.0 : sin( t ) / t; }
highp float fcc_( highp float t ) { return abs( t ) < 1e-3 ? t * 0.5 : ( 1.0 - cos( t ) ) / t; }
highp vec4 fold_( highp vec4 p ) {
  highp vec3 v = vec3( p.x / fP.x, p.y / fP.y, - p.w ); if ( dot( v, v ) > 1.6e7 || p.z >= p.w ) return p; highp vec3 r = cross( fF, fU );
  highp float a = dot( v, fF ) - fB.w, b = dot( v, fU ) + fA.w, c = dot( v, r ), s = a > 0.0 ? a : min( a + 40.0, 0.0 ), e = s > 0.0 ? smoothstep( 0.0, 90.0, s ) : 0.0;
  if ( fJ > 0.0 && b > 0.35 ) { highp float i = min( length( vec2( a, c ) ) / 15.0, 18.0 ); int j = int( i ); b *= 1.0 + fJ * mix( fE[ j ], fE[ j + 1 ], fract( i ) ) * smoothstep( 15.0, 24.0, abs( c ) ); } // each beat runs outwards from the car through the houses
  b += fB.z * e * sin( s * 0.026 - fB.y );
  { highp float w = sign( c ) * max( abs( c ) - 14.5, 0.0 ), q = clamp( w * fA.z, fA.z < 0.0 ? - 1.25 : - 2.9, fA.z < 0.0 ? 1.25 : 2.9 ), m = abs( fA.z ) < 1e-6 ? w : q / fA.z; c = c - w + m * fsc_( q ) - b * sin( q ) + ( w - m ) * cos( q ); b = b * cos( q ) + m * fcc_( q ) + ( w - m ) * sin( q ); }
  { highp float q = clamp( max( s, 0.0 ) * fA.y, - 6.4, 6.4 ), x = c * cos( q ) - b * sin( q ); b = c * sin( q ) + b * cos( q ); c = x; }
  { highp float q = clamp( s * fA.x, fA.x < 0.0 ? - 1.35 : - 3.0, fA.x < 0.0 ? 1.35 : 3.0 ), m = abs( fA.x ) < 1e-6 ? s : q / fA.x; a = a - s + m * fsc_( q ) - b * sin( q ) + ( s - m ) * cos( q ); b = b * cos( q ) + m * fcc_( q ) + ( s - m ) * sin( q ); }
  v = r * c + fU * ( b - fA.w ) + fF * ( a + fB.w ); return vec4( v.x * fP.x, v.y * fP.y, v.z * fP.z + fP.w, - v.z ); }
void main() { fold_main_(); if ( fB.x > 0.5 && gl_Position.w != 1.0 ) gl_Position = fold_( gl_Position ); }
`;
// what the world does, one after the other: [name, seconds, up over your head, corkscrew, sides close to a tube, waves]
const ACTS = [['', 1.6, 0, 0, 0, 0], ['Fold', 13, 1 / 215, 0, 0, 0], ['Corkscrew', 12, 1 / 900, .0095, 0, 0], ['Tunnel', 13, 1 / 1500, 0, 1 / 62, 0], ['Small planet', 12, -1 / 125, 0, -1 / 260, 0], ['Waves', 12, 0, 0, 0, 7.5], ['Everything', 15, 1 / 260, .006, 1 / 130, 3]];
const BEAT = [['', 3, 0, 0, 0, 0], ['', 15, 1 / 900, 0, 1 / 300, 0], ['', 15, 0, 0, 0, 3], ['', 15, 1 / 420, .0018, 0, 0]], STILL = [['', 1e9, 0, 0, 0, 0]], show = () => (FOLD.show === 'fold' ? ACTS : FOLD.show === 'beat' ? BEAT : STILL);
let ver = 1; const locs = new WeakMap(), A = new Float32Array(4), B = new Float32Array(4), P = new Float32Array(4), Up = new Float32Array(3), Fw = new Float32Array(3), cur = [0, 0, 0, 0]; FOLD.c = cur; let act = 0, left = ACTS[0][1], v = 0, at = null, cam0 = null;
export function hook(g) { const ss = g.shaderSource.bind(g), cs = g.createShader.bind(g), up = g.useProgram.bind(g), vs = new WeakSet(); g.createShader = (t) => { const s = cs(t); if (t === g.VERTEX_SHADER) vs.add(s); return s; };
  g.shaderSource = (s, src) => ss(s, vs.has(s) && /projectionMatrix/.test(src) && /void\s+main\s*\(\s*(void)?\s*\)/.test(src) ? src.replace(/void\s+main\s*\(\s*(void)?\s*\)/, 'void fold_main_()') + GLSL : src);
  g.useProgram = (p) => { up(p); if (!p) return; let l = locs.get(p); if (!l) { if (!g.getProgramParameter(p, g.LINK_STATUS)) return; l = { v: 0, b: g.getUniformLocation(p, 'fB'), t: g.getUniformLocation(p, 'fBt') }; if (l.b) for (const k of ['fA', 'fP', 'fU', 'fF', 'fJ', 'fE']) l[k] = g.getUniformLocation(p, k); locs.set(p, l); } if (!l.b || l.v === ver) return; l.v = ver; g.uniform4fv(l.b, B); if (B[0]) { g.uniform4fv(l.fA, A); g.uniform4fv(l.fP, P); g.uniform3fv(l.fU, Up); g.uniform3fv(l.fF, Fw); if (l.fJ) { g.uniform1f(l.fJ, FOLD.show === 'beat' ? .35 : 0); g.uniform1fv(l.fE, PULSE.h); } } if (l.t) g.uniform2f(l.t, PULSE.v, PULSE.t); }; }
// once a frame: where in the show we are. p: the car
export function step(dt, cam, p) { cam0 = cam; dt = Math.min(dt, .1); if (at && dt > 0) { const d = Math.hypot(p.x - at.x, p.z - at.z) / dt; if (d < 130) v += (d - v) * Math.min(1, dt * 2); } at = { x: p.x, y: p.y, z: p.z }; if (dt > 0) { FOLD.t += dt; if ((left -= dt * (.35 + Math.min(1, v / 12))) < 0) { const Q = show(); act = act + 1 >= Q.length ? (Q.length > 1 ? 1 : 0) : act + 1; left = Q[act][1]; } } const T = show()[act]; FOLD.name = T[0]; const q = .5 + .5 * Math.min(1, v / 30), f = 1 - Math.exp(-dt * .85); for (let i = 0; i < 4; i++) cur[i] += (T[i + 2] * q - cur[i]) * f; FOLD.k = Math.min(1, Math.abs(cur[0]) * 200 + Math.abs(cur[1]) * 100 + Math.abs(cur[2]) * 60 + cur[3] / 6); }
// only while the world itself is drawn: not its shadows, reflections or the screen passes
export function begin(cam) { if (!FOLD.on || cam !== cam0) return; const e = cam.matrixWorldInverse.elements, w = cam.matrixWorld.elements, l = Math.hypot(w[8], w[10]) || 1, fx = -w[8] / l, fz = -w[10] / l, M = cam.projectionMatrix.elements; Up[0] = e[4]; Up[1] = e[5]; Up[2] = e[6]; Fw[0] = e[0] * fx + e[8] * fz; Fw[1] = e[1] * fx + e[9] * fz; Fw[2] = e[2] * fx + e[10] * fz; P[0] = M[0]; P[1] = M[5]; P[2] = M[10]; P[3] = M[14];
  A[0] = cur[0]; A[1] = cur[1]; A[2] = cur[2]; A[3] = cam.position.y - at.y; B[0] = 1; B[1] = FOLD.t * 1.5; B[2] = cur[3]; B[3] = Math.max(0, (at.x - cam.position.x) * fx + (at.z - cam.position.z) * fz) + 10; ver++; }
export function end() { if (B[0]) { B[0] = 0; ver++; } }
export const jump = (i) => { act = i; left = 1e9; for (let k = 0; k < 4; k++) cur[k] = show()[i][k + 2]; }; // for looking at one act
