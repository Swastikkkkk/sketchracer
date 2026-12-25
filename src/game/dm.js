// Maths that gives the same bits in every browser and on the server. Math.sin and its kin may differ in the last digit between engines, and a lap replayed from its controls
// would slowly drift away from the one that was driven. These use only + - * / and Math.sqrt, which the standard fixes exactly.
const P1 = 1.5707963267341256, P2 = 6.077100506506192e-11, HP = Math.PI / 2, LN2 = Math.LN2, B = new DataView(new ArrayBuffer(8));
const ks = (x) => { const z = x * x; return x * (1 + z * (-1 / 6 + z * (1 / 120 + z * (-1 / 5040 + z * (1 / 362880 + z * (-1 / 39916800 + z * (1 / 6227020800 - z / 1307674368000))))))); }, kc = (x) => { const z = x * x; return 1 + z * (-.5 + z * (1 / 24 + z * (-1 / 720 + z * (1 / 40320 + z * (-1 / 3628800 + z * (1 / 479001600 - z / 87178291200)))))); };
export function sin(x) { const k = Math.floor(x / HP + .5), r = x - k * P1 - k * P2, q = ((k % 4) + 4) % 4; return q === 0 ? ks(r) : q === 1 ? kc(r) : q === 2 ? -ks(r) : -kc(r); }
export function cos(x) { const k = Math.floor(x / HP + .5), r = x - k * P1 - k * P2, q = ((k % 4) + 4) % 4; return q === 0 ? kc(r) : q === 1 ? -ks(r) : q === 2 ? -kc(r) : ks(r); }
export const tan = (x) => sin(x) / cos(x);
export function atan(x) { let a = x < 0 ? -x : x, inv = false; if (!(a < Infinity)) return a !== a ? a : x < 0 ? -HP : HP; if (a > 1) { a = 1 / a; inv = true; } let n = 0; while (a > .1) { a = a / (1 + Math.sqrt(1 + a * a)); n++; } const z = a * a; let r = a * (1 + z * (-1 / 3 + z * (1 / 5 + z * (-1 / 7 + z * (1 / 9 + z * (-1 / 11 + z * (1 / 13 - z / 15))))))); while (n--) r += r; if (inv) r = HP - r; return x < 0 ? -r : r; }
export function atan2(y, x) { if (x > 0) return atan(y / x); if (x < 0) return y >= 0 ? atan(y / x) + Math.PI : atan(y / x) - Math.PI; return y > 0 ? HP : y < 0 ? -HP : 0; }
export const acos = (x) => (x >= 1 ? 0 : x <= -1 ? Math.PI : HP - atan(x / Math.sqrt(1 - x * x)));
export const hypot = (x, y) => Math.sqrt(x * x + y * y);
export const sq = (x) => x * x;
export function exp(x) { if (x < -700) return 0; if (x > 700) return Infinity; const k = Math.floor(x / LN2 + .5), r = x - k * LN2; let t = 1, s = 1; for (let i = 1; i < 14; i++) { t *= r / i; s += t; } B.setUint32(0, (k + 1023) << 20); B.setUint32(4, 0); return s * B.getFloat64(0); }
