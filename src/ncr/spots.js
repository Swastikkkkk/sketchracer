// Where a drive can start: metres east and south of India Gate
export const SPOTS = [
  ['India Gate', 'New Delhi', -246, -27], ['Connaught Place', 'New Delhi', -1066, -2041], ['Red Fort', 'Old Delhi', 695, -4624], ['Lotus Temple', 'South Delhi', 2966, 6864], ['Qutub Minar', 'Mehrauli', -4030, 9765], ['Cyber City', 'Gurugram', -13562, 13372],
  ['Sector 18', 'Noida', 9188, 4638], ['Expressway, Sector 137', 'Noida', 17500, 11515], ['Akshardham', 'East Delhi', 4882, -490], ['Hauz Khas', 'South Delhi', -2655, 7301], ['Indirapuram', 'Ghaziabad', 13776, -3379], ['Old Faridabad', 'Faridabad', 8303, 22229],
].map(([name, area, x, z]) => ({ name, area, x, z }));
let P; // area names and the extent of the overview map
export const places = () => (P ||= fetch('/ncr/places.json').then((r) => r.json()).then((d) => { d.near = (x, z, R = 3500) => { let b = null, m = R; for (const a of d.a) { const q = Math.hypot(a[1] - x, a[2] - z); if (q < m) { m = q; b = a[0]; } } return b || ''; }; return d; }).catch((e) => { P = null; throw e; }));
