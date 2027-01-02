// The campus races: where they run and what they are called. The driving is in race.js
import { LAP, RUN, TOUR, STOPS } from './racelines.js'; import { useRaces } from '../game/tracks.js'; const dist = (x, y) => Math.sqrt(x * x + y * y);
// line: x, z every few metres. loop: it closes. from, to: metres along it where an open course starts and ends. every: metres between checkpoints, or stops: the landmarks that are the checkpoints, with their names. The first is the one everything opens on
export const RACES = [
  { id: 'muj-tour', city: 'muj', name: 'Highland to Highway King', place: 'Manipal University Jaipur', line: TOUR, from: 80, to: STOPS[STOPS.length - 1][1], stops: STOPS, blurb: 'Every landmark in one run. Past Janak and Baba, round the hostels, in at the Main Gate and out by the VIP Gate, then Stoa, D-Town and Theka on the way to the highway.', ends: 'Highway King' },
  { id: 'muj-lap', city: 'muj', name: 'Campus lap', place: 'Manipal University Jaipur', loop: true, line: LAP, every: 260, blurb: 'From the Main Gate past B8 and Baba, round behind the cricket ground, down Vinayak Marg and back.', ends: 'Main Gate' },
  { id: 'muj-ab1', city: 'muj', name: 'Hostels to AB1', place: 'Manipal University Jaipur', line: RUN, from: 60, to: 738, every: 115, blurb: 'You are late for class. Down the back lane, along the hostel boulevard, across the road and through the Main Gate.', ends: 'Academic Block 1' },
];
for (const r of RACES) { const p = r.line[0], n = p.length / 2; r.path = []; let L = 0, s = 0; for (let i = 0; i < n; i++) { if (i) s += dist(p[i * 2] - p[i * 2 - 2], p[i * 2 + 1] - p[i * 2 - 1]); if (r.loop || (s >= r.from && s <= r.to)) r.path.push([p[i * 2], p[i * 2 + 1]]); } if (r.loop) L = s + dist(p[0] - p[n * 2 - 2], p[1] - p[n * 2 - 1]); else L = r.to - r.from; r.len = L; } // path: what the little maps draw
export const raceById = (id) => RACES.find((r) => r.id === id) || null; useRaces(raceById);
