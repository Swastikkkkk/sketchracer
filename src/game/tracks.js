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
];
export const trackById = (id) => TRACKS.find((t) => t.id === id) || TRACKS[0];
