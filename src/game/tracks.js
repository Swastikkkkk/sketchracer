import { TRAIL_LIST } from './trails.js';
// Circuit definitions. Points are corners: x, z, radius in metres; everything else is generated from them.
export const TRACKS = [
  {
    id: 'valdorna', name: 'Valdorna', place: 'Alpine forest', biome: 'alpine', seed: 11, light: 'day',
    blurb: 'Long climb through the pines, a downhill hairpin by the lake, then flat out home.',
    hill: 34, hillScale: 620, lake: { x: 70, z: -190, r: 165, depth: 16 },
    pts: [[-690,440,55],[430,452,34],[455,250,120],[655,170,42],[610,-20,75],[395,-15,30],[372,-215,60],[650,-300,48],[655,-500,17],[395,-430,130],[215,-505,120],[-60,-420,170],[-370,-520,48],[-455,-290,32],[-215,-225,24],[-245,-20,40],[-560,-85,70],[-600,150,26],[-440,185,22],[-470,300,24],[-700,290,40]],
  },
  {
    id: 'costa', name: 'Porto Salina', place: 'Cliffside coast', biome: 'coast', seed: 23, light: 'sunset',
    blurb: 'Fast sweepers above the sea with the sun in your eyes.',
    hill: 26, hillScale: 520, sea: { d: 306 },
    pts: [[-600,270,80],[-250,300,260],[110,262,260],[560,300,55],[690,90,60],[560,-110,30],[360,-70,40],[330,85,26],[120,95,28],[70,-120,90],[270,-250,38],[230,-470,48],[-60,-500,60],[-140,-270,45],[-370,-150,60],[-470,-330,30],[-700,-330,40],[-760,30,160]],
  },
  {
    id: 'redrock', name: 'Red Mesa', place: 'Desert canyon', biome: 'desert', seed: 37, light: 'late',
    blurb: 'Hard sun, big stops and a banked bowl cut into the rock.',
    hill: 22, hillScale: 480,
    pts: [[-560,370,38],[480,362,30],[500,190,24],[330,170,24],[310,40,80],[600,-60,90],[620,-330,70],[430,-520,60],[240,-330,22],[90,-420,28],[60,-190,60],[-200,-150,120],[-330,-420,50],[-640,-440,36],[-650,-150,60],[-390,-60,24],[-380,110,24],[-660,140,34]],
  },
  {
    id: 'kurogane', name: 'Kurogane Pass', place: 'Autumn mountain pass', biome: 'alpine', look: 'autumn', seed: 58, light: 'late',
    blurb: 'Hairpin after hairpin up through red and gold woods, then a blind run back down.',
    hill: 74, hillScale: 640, rise: .8,
    pts: [[-700,424,50],[350,432,60],[530,330,40],[705,395,34],[745,190,45],[560,110,20],[715,0,20],[545,-105,20],[725,-235,28],[620,-470,60],[385,-400,28],[290,-515,30],[80,-470,60],[115,-260,24],[330,-215,24],[200,-60,26],[370,95,26],[180,215,34],[0,120,50],[-60,-160,60],[-215,-430,50],[-480,-510,60],[-575,-310,28],[-370,-190,26],[-420,20,46],[-690,-60,40],[-735,190,60]],
  },
  {
    id: 'nordfjell', name: 'Nordfjell', place: 'Winter fells', biome: 'alpine', look: 'snow', seed: 71, light: 'day',
    blurb: 'Clean black tarmac through deep snow. Fast, open and freezing.',
    hill: 40, hillScale: 700, lake: { x: -250, z: 205, r: 118, depth: 12, drop: 24 },
    pts: [[-650,452,60],[480,440,90],[705,300,80],[650,60,50],[430,125,42],[260,20,40],[430,-120,56],[705,-200,50],[640,-480,70],[330,-400,60],[100,-520,50],[-120,-360,40],[50,-180,42],[-80,-10,50],[-330,-90,60],[-420,-330,50],[-700,-420,60],[-745,-100,90],[-560,90,36],[-715,260,45]],
  },
  {
    id: 'varrich', name: 'Glen Varrich', place: 'Highland moor', biome: 'alpine', look: 'moor', seed: 94, light: 'late',
    blurb: 'Heather, lochs and huge sweepers over open hills. Nowhere to hide from the wind.',
    hill: 46, hillScale: 560, rise: .55, lake: { x: 375, z: 0, r: 120, depth: 14, drop: 30 },
    pts: [[-720,436,60],[380,450,110],[650,340,50],[570,175,55],[725,-30,80],[570,-310,100],[300,-215,40],[180,-420,60],[-100,-520,110],[-265,-300,64],[-70,-150,42],[140,-70,40],[95,160,46],[-160,190,56],[-330,40,42],[-480,-200,76],[-725,-190,56],[-620,60,44],[-765,225,56]],
  },
];
let drawn = null; export const useDrawn = (f) => { drawn = f; }; // draw.js knows the circuits people made
let raced = null; export const useRaces = (f) => { raced = f; }, isRace = (id) => /^muj-./.test(String(id || '')); // ncr/courses.js knows the races on the real maps, and comes after the menu
// the open highways of the endless mode, one in each land: a long loop of near straights, three lanes each way, that the traffic mode never comes to the end of
const NAMES = { valdorna: 'Forest highway', costa: 'Coast highway', redrock: 'Desert highway', kurogane: 'Autumn highway', nordfjell: 'Snow highway', varrich: 'Moor highway' }, roads = {};
export const ROADS = TRACKS.map((t) => 'road-' + t.id), isRoad = (id) => /^road-/.test(String(id || ''));
// the Lab's own: long straights for Neon and Beat, one bend after another for Fold. lab: which place is built round it. w: how far it swings from side to side, and how often
const LABS = { 'road-neon': { on: 'varrich', lab: 'neon', name: 'Neon', place: 'A city that never was', R: 300, w: [5, 3, 3, 7], relief: .02, seed: 71 }, 'road-beat': { on: 'redrock', lab: 'beat', name: 'Beat', place: 'A valley of sound', R: 420, w: [26, 5, 8, 11], relief: .03, seed: 72 }, 'road-fold': { on: 'valdorna', lab: 'fold', name: 'Fold', place: 'A green city of glass', R: 470, w: [34, 7, 10, 13], relief: .12, seed: 73 } };
function highway(id) { if (roads[id]) return roads[id]; const Q = LABS[id], b = TRACKS.find((t) => (Q ? t.id === Q.on : 'road-' + t.id === id)); if (!b) return null; const sea = !!b.sea, X = 1085, Z = sea ? 640 : 1040, cz = sea ? -430 : 0, W = Q?.w || [15, 5, 9, 9], R = Q ? Q.R : sea ? 430 : 470, side = [[X - R, Z - R, 0], [-(X - R), Z - R, 1], [-(X - R), -(Z - R), 2], [X - R, -(Z - R), 3]], P = []; // four long straights joined by wide bends
  side.forEach(([cx, z, q]) => { for (let i = 0; i <= 40; i++) { const a = (q + i / 40) * Math.PI / 2; P.push([cx + Math.cos(a) * R, z + Math.sin(a) * R]); } }); const path = [], n = P.length; let s = 0; for (let i = 0; i < n; i++) { const a = P[i], c = P[(i + 1) % n], l = Math.hypot(c[0] - a[0], c[1] - a[1]), m = Math.max(1, Math.round(l / 6)); for (let k = 0; k < m; k++) path.push([a[0] + (c[0] - a[0]) * k / m, a[1] + (c[1] - a[1]) * k / m, s + l * k / m]); s += l; }
  const w = Math.PI * 2 / s, out = path.map((p, i) => { const q = path[(i + 1) % path.length], a = path[(i - 1 + path.length) % path.length], tx = q[0] - a[0], tz = q[1] - a[1], l = Math.hypot(tx, tz), o = W[0] * Math.sin(p[2] * w * W[1]) + W[2] * Math.sin(p[2] * w * W[3] + 1); return [p[0] - tz / l * o, p[1] + tx / l * o + cz]; }); /* it wanders a little, as roads do */ return (roads[id] = { ...b, id, base: b.id, land: 'b_' + b.id, relief: .55, road: true, name: NAMES[b.id], place: b.place, path: out, pts: null, ...(Q && { lab: Q.lab, name: Q.name, place: Q.place, relief: Q.relief, seed: Q.seed }) }); }
export const TRAILS = TRAIL_LIST.map((q) => { const b = TRACKS.find((t) => t.id === q.on); return { ...b, ...q, base: b.id, land: 'b_' + b.id, blurb: q.place }; }); // the blindfold mode's own
export const trackById = (id) => TRACKS.find((t) => t.id === id) || TRAILS.find((t) => t.id === id) || raced?.(id) || (isRoad(id) ? highway(id) : null) || drawn?.(id) || TRACKS[0];
// how high the water stands in each land. Working it out needs the whole circuit of that land and cost a quarter of a second at every load (tools/replay-test.mjs checks these)
export const WATER = { valdorna: -18.41566984126522, costa: -14, redrock: 0, kurogane: 0, nordfjell: -29.483961657258227, varrich: -17.613668277156894 };
