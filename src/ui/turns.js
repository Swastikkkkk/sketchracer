// The arrow for each kind of turn: strokes on the same 24 px grid as the icons in bits.jsx. The faint part is the road not taken
const M = (d) => `<g transform="matrix(-1 0 0 1 24 0)">${d}</g>`, a = (d) => `<path d="${d}"/>`, o = (d) => `<path d="${d}" opacity=".38"/>`;
const L = { left: a('M18 21v-8a4 4 0 00-4-4H4.5M9.5 4L4.5 9l5 5'), sharp: a('M17 21V4L7 15.500M7 9.500v6h6'), slight: a('M15.5 21v-6.500L6.5 5M6.5 11V5h6'), keep: o('M13 15l6.5-8.5') + a('M13 21v-6L5 5M5 11V5h6'), slip: o('M16.5 14V3') + a('M16.5 21v-6L6.5 5M6.5 11V5h6') };
const T = { straight: a('M12 20.5v-16M6.5 10L12 4.5l5.5 5.5'), flyover: o('M3 20h18') + a('M3 16c6 0 7-9 13-9h4.5M16.5 3l4 4-4 4'), uturn: a('M6.5 20.5V9.5a5 5 0 0110 0v8M12.5 13.5l4 4 4-4'), arrive: a('M12 21.5c-1-4.5-6.5-6.5-6.5-12a6.5 6.5 0 0113 0c0 5.5-5.5 7.5-6.5 12zM12 11.700a2.2 2.2 0 100-4.4 2.2 2.2 0 000 4.4') };
// clockwise round the circle from the bottom to the exit, as traffic goes here
const ring = (ang) => { const q = ang + Math.PI, t = ((q % 6.2832) + 6.2832) % 6.2832 || 6.2832, s = Math.sin(ang), c = Math.cos(ang), p = (r, k = 0) => `${(12 + r * s + k * c).toFixed(2)} ${(12 - r * c + k * s).toFixed(2)}`; return '<circle cx="12" cy="12" r="3.9" opacity=".38"/>' + a(`M12 21.5V15.9A3.9 3.9 0 ${t > Math.PI ? 1 : 0} 1 ${p(3.9)}L${p(10.4)}`) + a(`M${p(7.3, -3.1)}L${p(10.4)}L${p(7.3, 3.1)}`); };
export function turnIcon(s) { const t = s.type; if (t === 'roundabout') return ring(s.ang); if (T[t]) return T[t]; const [k, d] = t.includes('-') ? t.split('-') : ['left', t], g = L[k] || T.straight; return d === 'right' ? M(g) : g; }
export const straight = T.straight;
// distances the way a sat nav says them
export const dist = (m, mph) => { if (mph) { const mi = m / 1609.34; return mi >= .19 ? [mi < 10 ? mi.toFixed(1) : Math.round(mi), 'mi'] : [Math.round(m * 1.09361 / 10) * 10, 'yd']; } return m >= 950 ? [m < 9950 ? (m / 1000).toFixed(1) : Math.round(m / 1000), 'km'] : [m > 200 ? Math.round(m / 50) * 50 : Math.round(m / 10) * 10, 'm']; };
export const mins = (s) => { const m = Math.max(1, Math.round(s / 60)); return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${m % 60} min`; };
