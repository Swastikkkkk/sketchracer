// The garage. Fictional cars; model credits in `credit`. Geometry in metres, body space: y 0 is the
// ground, z 0 is the centre of mass, +z forward, +x the driver's left. Mechanical data in specs.js.
import { SPEC } from './specs.js';
const car = (id, name, kind, desc, dim, x) => ({ id, name, kind, desc, dim, spec: SPEC[id], ...x });
export const CARS = [
  car('corsaro', 'Corsaro V12', 'Mid-engine supercar', 'Naturally aspirated V12 behind your head. Sharp, loud and wide.', { front: 1.50, rear: 1.18, track: .84, trackR: .83, radius: .345, radiusR: .355, halfLen: 2.35, halfWid: 1.02, height: 1.14 }, { cam: { eye: [.36, 1.0, -.05], bonnet: [0, 1.0, .9] }, exhaust: [[.15, .5, -2.3], [-.15, .5, -2.3]] }),
  car('nocturne', 'Nocturne', 'Hypercar', 'Active aero and a hybrid V8. The fastest thing here, if you can hold it.', { front: 1.45, rear: 1.20, track: .84, trackR: .83, radius: .345, radiusR: .36, halfLen: 2.16, halfWid: 1.0, height: 1.18 }, { cam: { eye: [.34, .98, .1], bonnet: [0, .98, .9] }, exhaust: [[.4, .4, -2.1], [-.4, .4, -2.1]] }),
  car('falcata', 'Falcata GT', 'Lightweight exotic', 'Mid-engine, rear-drive, low and light. Lives for corners.', { front: 1.45, rear: 1.15, track: .84, trackR: .84, radius: .33, radiusR: .34, halfLen: 2.3, halfWid: 1.02, height: 1.16 }, { cam: { eye: [.34, 1.0, .1], bonnet: [0, 1.0, .9] }, exhaust: [[.35, .35, -2.2], [-.35, .35, -2.2]] }),
  car('kaida', 'Kaida R', 'Turbo coupe', 'Twin-turbo straight six, all-wheel drive, big wing.', { front: 1.38, rear: 1.32, track: .82, trackR: .82, radius: .34, radiusR: .34, halfLen: 2.3, halfWid: .98, height: 1.28 }, { cam: { eye: [.36, 1.08, -.2], bonnet: [0, 1.08, .8] }, exhaust: [[.4, .32, -2.2]] }),
  car('rampart', 'Rampart 5.8', 'Modern muscle', 'Supercharged V8 and rear drive. Fast in a line, busy in a bend.', { front: 1.42, rear: 1.36, track: .82, trackR: .82, radius: .35, radiusR: .355, halfLen: 2.35, halfWid: .98, height: 1.3 }, { cam: { eye: [.36, 1.1, -.25], bonnet: [0, 1.12, .8] }, exhaust: [[.55, .3, -2.3], [-.55, .3, -2.3]] }),
  car('brute', 'Brute 440', 'Classic muscle', 'Big-block 1970 fastback on narrow tyres. Slides everywhere.', { front: 1.42, rear: 1.45, track: .78, trackR: .78, radius: .34, radiusR: .345, halfLen: 2.5, halfWid: .98, height: 1.34 }, { cam: { eye: [.36, 1.12, -.25], bonnet: [0, 1.16, .8] }, exhaust: [[.5, .28, -2.45], [-.5, .28, -2.45]] }),
];
export const carById = (id) => CARS.find((c) => c.id === id) || CARS[0];
