// Mechanical data for every car, keyed by car id. Geometry (wheelbase split, tracks, radii) lives in
// cars.js, so weight distribution follows from the wheel positions around the centre of mass.
// tq: [rpm, Nm] full-throttle crank torque. gears x final = overall ratio. mu: peak friction at static
// load, fr = front/rear; ap: slip angle at peak (rad); kp: slip ratio at peak; C: Magic Formula shape
// (higher = sharper drop past the peak). hz: ride frequency. arb: N per m of left/right travel gap.
const PS = 735.5;
const S = {
  corsaro: {
    mass: 1550, cg: .47, yawK: .90, // kg, m (also the resting height of the origin), yaw inertia / (m a b)
    eng: { cyl: 12, litres: 6.5, idle: 950, red: 8500, launch: 4200, inertia: .30, tq: [[0, 330], [1500, 440], [3000, 560], [4500, 650], [5800, 690], [7000, 672], [8000, 638], [8500, 612], [9200, 380]] },
    gears: [3.9, 2.44, 1.81, 1.46, 1.19, .98, .84], final: 3.70, rev: 3.3, shift: .07, eff: .87, // ISR single clutch
    rwd: .72, diffF: [30, .10], diffR: [90, .35], centre: 420, // rear torque share; [preload Nm, lock per Nm]; centre coupling Nm
    tyre: { mu: [1.33, 1.425], kp: .095, ap: [.118, 0.092], C: 1.42, ls: .10, relax: .32, opt: 88 },
    brakes: { max: 1.55, bias: .60, fade: .06 }, // g at full pedal, front share, fraction lost when cooked
    susp: { hz: [2.15, 2.3], bump: .5, reb: .75, arb: [26000, 17000], stop: .055, rc: [.04, .07], anti: [.25, .3] },
    aero: { cda: .80, cla: 1.0, front: .42 }, lock: .58, // m^2, m^2, front share of downforce; rad
  },
  nocturne: {
    mass: 1400, cg: .46, yawK: .90,
    eng: { cyl: 8, litres: 3.8, idle: 1000, red: 8250, launch: 4000, inertia: .20, turbo: .30, spool: .28, ev: 1, tq: [[0, 700], [1500, 860], [3000, 960], [4500, 990], [6000, 985], [7300, 962], [8250, 850], [8900, 450]] }, // motor fills most of the lag
    gears: [3.15, 2.2, 1.68, 1.34, 1.10, .93, .80], final: 3.32, rev: 3.4, shift: .045, eff: .88,
    rwd: .71, diffF: [20, .08], diffR: [80, .32], centre: 0, // front axle is electric: no shaft between the ends
    tyre: { mu: [1.39, 1.481], kp: .095, ap: [.112, 0.086], C: 1.45, ls: .10, relax: .30, opt: 92 },
    brakes: { max: 1.75, bias: .59, fade: .05 },
    susp: { hz: [2.5, 2.65], bump: .5, reb: .78, arb: [30000, 20000], stop: .05, rc: [.04, .06], anti: [.3, .35] },
    aero: { cda: .98, cla: 2.3, front: .43, active: 1 }, lock: .56,
  },
  falcata: {
    mass: 1200, cg: .46, yawK: .86,
    eng: { cyl: 8, litres: 4.3, idle: 1000, red: 8600, launch: 4600, inertia: .16, flat: 1, tq: [[0, 200], [1500, 290], [3000, 375], [4500, 432], [6000, 452], [7000, 440], [8000, 422], [8600, 398], [9200, 240]] },
    gears: [3.1, 2.2, 1.67, 1.33, 1.09, .92, .80], final: 4.30, rev: 3.1, shift: .08, eff: .86,
    rwd: 1, diffF: [0, 0], diffR: [70, .32], centre: 0,
    tyre: { mu: [1.33, 1.445], kp: .095, ap: [.120, 0.092], C: 1.40, ls: .09, relax: .30, opt: 85 },
    brakes: { max: 1.6, bias: .58, fade: .06 },
    susp: { hz: [2.1, 2.25], bump: .5, reb: .75, arb: [18000, 10500], stop: .06, rc: [.04, .06], anti: [.22, .3] },
    aero: { cda: .80, cla: .95, front: .42 }, lock: .58,
  },
  kaida: {
    mass: 1500, cg: .49, yawK: .97,
    eng: { cyl: 6, litres: 3.0, idle: 900, red: 7200, launch: 3900, inertia: .19, turbo: .52, spool: .55, tq: [[0, 330], [1500, 450], [2600, 590], [3600, 655], [5000, 655], [6000, 625], [6800, 580], [7200, 535], [7800, 300]] },
    gears: [3.9, 2.35, 1.66, 1.27, 1.01, .80], final: 3.48, rev: 4.2, shift: .11, eff: .85,
    rwd: .60, diffF: [40, .15], diffR: [90, .35], centre: 500,
    tyre: { mu: [1.29, 1.333], kp: .095, ap: [.118, 0.095], C: 1.40, ls: .10, relax: .33, opt: 85 },
    brakes: { max: 1.55, bias: .62, fade: .08 },
    susp: { hz: [2.0, 2.1], bump: .5, reb: .72, arb: [22000, 19000], stop: .06, rc: [.05, .09], anti: [.25, .25] },
    aero: { cda: .88, cla: .95, front: .40 }, lock: .60,
  },
  rampart: {
    mass: 1750, cg: .51, yawK: 1.0,
    eng: { cyl: 8, litres: 5.8, idle: 800, red: 7000, launch: 2900, inertia: .27, blower: 1, tq: [[0, 480], [1500, 700], [2500, 800], [4000, 835], [5200, 800], [6250, 742], [7000, 650], [7600, 330]] },
    gears: [2.66, 1.82, 1.30, 1.0, .77, .62], final: 3.40, rev: 2.9, shift: .20, eff: .87, // six-speed manual, quick hands
    rwd: 1, diffF: [0, 0], diffR: [110, .42], centre: 0,
    tyre: { mu: [1.235, 1.312], kp: .105, ap: [.125, 0.102], C: 1.36, ls: .10, relax: .38, opt: 82 },
    brakes: { max: 1.5, bias: .62, fade: .09 },
    susp: { hz: [1.75, 1.8], bump: .42, reb: .68, arb: [24000, 13500], stop: .07, rc: [.06, .11], anti: [.2, .25] },
    aero: { cda: .93, cla: .35, front: .45 }, lock: .70,
  },
  brute: {
    mass: 1700, cg: .54, yawK: 1.02,
    eng: { cyl: 8, litres: 7.2, idle: 750, red: 6000, launch: 2000, inertia: .38, tq: [[0, 430], [1000, 540], [2000, 620], [3200, 655], [4200, 640], [5000, 602], [5600, 520], [6000, 440], [6600, 200]] },
    gears: [2.52, 1.88, 1.46, 1.0], final: 3.35, rev: 2.6, shift: .34, eff: .80, // four on the floor
    rwd: 1, diffF: [0, 0], diffR: [120, .38], centre: 0, live: 1, // solid axle: prop-shaft torque loads one side
    tyre: { mu: [1.05, 1.107], kp: .12, ap: [.165, 0.128], C: 1.28, ls: .11, relax: .55, opt: 75 }, // tall bias-ply style
    brakes: { max: 1.05, bias: .64, fade: .22 },
    susp: { hz: [1.35, 1.4], bump: .30, reb: .48, arb: [18000, 0], stop: .085, rc: [.05, .20], anti: [.05, .3] },
    aero: { cda: 1.02, cla: -.12, front: .7 }, lock: .72,
  },
  dhora: {
    mass: 1720, cg: .70, yawK: 1.02,
    eng: { cyl: 4, litres: 2.0, idle: 850, red: 6200, launch: 2400, inertia: .22, turbo: .45, spool: .5, tq: [[0, 150], [1000, 200], [1750, 330], [3000, 340], [4000, 325], [5000, 270], [5800, 205], [6200, 170], [6800, 80]] },
    gears: [4.17, 2.34, 1.52, 1.14, .87, .69], final: 3.73, rev: 3.5, shift: .30, eff: .82,
    rwd: .55, diffF: [20, .05], diffR: [120, .40], centre: 300, live: 1, // part-time four-wheel drive on a solid rear axle
    tyre: { mu: [.92, .96], kp: .105, ap: [.155, .128], C: 1.24, ls: .10, relax: .38, opt: 70 }, // all-terrain blocks
    brakes: { max: 1.0, bias: .63, fade: .16 },
    susp: { hz: [1.35, 1.45], bump: .36, reb: .58, arb: [26000, 9000], stop: .13, rc: [.10, .28], anti: [.1, .3] },
    aero: { cda: 1.46, cla: -.05, front: .5 }, lock: .66,
  },
};
// one-number summaries used for AI speed profiles: grip = sustained lateral g / 1.12, power relative to
// 268 W/kg at the wheels, brake = usable stopping g, plus the aero terms they need (see Track.speedProfile)
const LAT = { corsaro: 1.12, nocturne: 1.19, falcata: 1.13, kaida: 1.1, rampart: 1.06, brute: .86, dhora: .78 };
const STOP = { corsaro: 1.2, nocturne: 1.27, falcata: 1.2, kaida: 1.17, rampart: 1.12, brute: .9, dhora: .85 };
for (const k in S) {
  const s = S[k]; let p = 0; for (let r = 1000; r <= s.eng.red; r += 100) { let i = 1; while (s.eng.tq[i][0] < r) i++; const a = s.eng.tq[i - 1], b = s.eng.tq[i]; p = Math.max(p, (a[1] + (b[1] - a[1]) * (r - a[0]) / (b[0] - a[0])) * r / 9549.3); }
  s.kw = p; s.ps = Math.round(p * 1000 / PS); s.power = p * 1000 * s.eff / s.mass / 268; s.grip = LAT[k] / 1.12; s.brake = STOP[k];
}
export const SPEC = S;
