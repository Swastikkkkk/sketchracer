// Where a drive can start: metres east and south of India Gate
// name, area, where the car stands, and what it looks at
export const SPOTS = [
  ['India Gate', 'New Delhi', -330, 0, 0, 0], ['Rashtrapati Bhavan', 'New Delhi', -1700, -60, -2900, -98], ['Connaught Place', 'New Delhi', -1066, -2041, -1003, -2133], ['Red Fort', 'Old Delhi', 250, -4790, 812, -4780], ['Jama Masjid', 'Old Delhi', 470, -4190, 300, -4194], ['Lotus Temple', 'South Delhi', 2966, 6864, 2972, 6546], ['Qutub Minar', 'Mehrauli', -4030, 9765, -4130, 9887], ['Akshardham', 'East Delhi', 4882, -490, 4678, -46],
  ['Cyber City', 'Gurugram', -13562, 13372], ['Sector 18', 'Noida', 9188, 4638], ['Expressway, Sector 137', 'Noida', 17500, 11515], ['Hauz Khas', 'South Delhi', -2655, 7301], ['Signature Bridge', 'North Delhi', -150, -10150, 250, -10247], ['Indirapuram', 'Ghaziabad', 13776, -3379], ['Old Faridabad', 'Faridabad', 8303, 22229],
].map(([name, area, x, z, a, b]) => ({ name, area, x, z, to: a == null ? null : [a, b] }));
let P; // area names and the extent of the overview map
export const places = () => (P ||= fetch('/ncr/places.json?v=' + __NCR__).then((r) => r.json()).then((d) => { d.near = (x, z, R = 3500) => { let b = null, m = R; for (const a of d.a) { const q = Math.hypot(a[1] - x, a[2] - z); if (q < m) { m = q; b = a[0]; } } return b || ''; }; return d; }).catch((e) => { P = null; throw e; }));
