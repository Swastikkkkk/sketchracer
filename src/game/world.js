// Builds one circuit's scene and owns the renderer.
import * as THREE from 'three';
import { Track } from './track.js';
import { trackById } from './tracks.js';
import { U, MODE, drop, freeScene, viewOnly, L_VIEW, L_SHADOW } from './gfx.js';
import { buildSky } from './sky.js';
import { CityView } from '../ncr/view.js'; import { loadLand, loadField, buildTerrain, bakeMaps, buildWater, BIOMES, lookOf } from './terrain.js';
import { buildRoad, Skids } from './road.js';
import { planTrees, buildTrees, buildGrass, buildRocks } from './veg.js';
import { buildProps } from './props.js';
import { Particles, Rain, Glows } from './fx.js'; import { Flames } from './nitro.js';
import { Post } from './post.js';
import { loadCars } from './carview.js';
import { GpuClock } from './perf.js';
export const QUALITY = {
  low: { name: 'Low', rays: 0, dof: 0, sharp: 0, rain: 1200, msaa: 2, shadow: 1024, shR: 42, cube: 0, ao: 0, mb: 0, trees: .55, treeNear: 62, grass: .3, tex: 512, lod: .3, scale: .8, maxPx: 1.5e6, floor: .6 },
  medium: { name: 'Medium', rays: 1, dof: 1, sharp: 1, rain: 2600, msaa: 2, shadow: 2048, shR: 52, cube: 128, ao: 0, mb: 1, trees: .8, treeNear: 72, grass: .55, tex: 1024, lod: .4, scale: 1, maxPx: 1.45e6, floor: .7 },
  high: { name: 'High', rays: 1, dof: 1, sharp: 1, rain: 4500, msaa: 4, shadow: 3072, shR: 62, cube: 192, ao: 1, mb: 1, trees: 1, treeNear: 105, grass: 1, tex: 1024, lod: 1, scale: 1, maxPx: 2.4e6, floor: .7 },
  ultra: { name: 'Ultra', rays: 1, dof: 1, sharp: 1, rain: 6500, msaa: 4, shadow: 4096, shR: 78, cube: 256, ao: 1, mb: 1, trees: 1.15, treeNear: 125, grass: 1.7, tex: 1024, lod: 1.6, scale: 1, maxPx: 5e6, floor: .7 },
};
const AZ = { valdorna: 2.45, costa: 0.34, redrock: 3.55 };
export class World {
  constructor(canvas, qname) {
    const o = { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance' }, gl = canvas.getContext('webgl2', o); if (!gl) throw new Error('webgl'); // opaque canvas: nothing for the page compositor to blend
    this.R = new THREE.WebGLRenderer({ canvas, context: gl, ...o }); this.R.shadowMap.enabled = true; this.R.shadowMap.type = THREE.PCFShadowMap; this.R.toneMapping = THREE.NoToneMapping; this.R.outputColorSpace = THREE.LinearSRGBColorSpace; this.R.info.autoReset = false; this.dyn = 1; this.relief = 0; this.canvas = canvas; this.clock = new GpuClock(gl);
    const bf = gl.blitFramebuffer.bind(gl); gl.blitFramebuffer = (a, b, c, d, e, f, g, h, m, k) => { const P = this.post, on = P && c === P.W && d === P.H; bf(a, b, on ? P.w : c, on ? P.h : d, e, f, on ? P.w : g, on ? P.h : h, m, k); }; // resolve only the used corner
    this.cam = new THREE.PerspectiveCamera(55, 1, .22, 9000); this.cam.layers.enable(L_VIEW); this.setQuality(qname);
    canvas.addEventListener('webglcontextlost', () => this.onLost?.());
    canvas.addEventListener('webglcontextrestored', () => { this.clock.lost(); this.onRestore?.(); });
  }
  setQuality(n) { this.qn = n; this.q = QUALITY[n]; this.q.key = n; this.post?.free(); this.post = new Post(this.R, this.q); this.relief = 0; if (this.sky) this.post.setWet(this.sky.L.wet); this.shadows(); this.resize(true); }
  shadows() { if (!this.sky) return; const q = this.q, S = this.sky.light.shadow, c = S.camera, n = this.relief > 1 ? Math.min(1536, q.shadow) : q.shadow; S.mapSize.set(n, n); c.left = c.bottom = -q.shR; c.right = c.top = q.shR; c.near = 1; c.far = 420; c.updateProjectionMatrix(); c.layers.enable(L_VIEW); c.layers.enable(L_SHADOW); S.bias = -.0006; S.normalBias = .06; S.radius = 1.6; }
  resize(force) { const w = Math.max(2, innerWidth), h = Math.max(2, innerHeight); let pr = Math.min(devicePixelRatio || 1, 2) * this.q.scale; const px = w * h * pr * pr; if (px > this.q.maxPx) pr *= Math.sqrt(this.q.maxPx / px); const W = Math.max(2, Math.round(w * pr) & ~1), H = Math.max(2, Math.round(h * pr) & ~1); if (this.cam) { this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); } if (!force && W === this.W && H === this.H) return; this.W = W; this.H = H; this.R.setPixelRatio(1); this.R.setSize(W, H, false); this.post.size(W, H, this.dyn); }
  // share of the full resolution to render at, no reallocation
  setDyn(k) { this.dyn = k; this.post.view(k); }
  // 0: everything, 1: thinner grass and rain, 2: smaller shadow map, slower reflections, no ambient occlusion, 3: no motion blur or sun shafts
  setRelief(n) { this.relief = n; if (this.city?.grass?.mesh) this.city.grass.mesh.visible = n < 3; this.city?.lawn?.turf.thin(n); const P = this.post; P.noAO = n > 1; P.noMB = P.noRays = n > 2; for (const g of this.grass || []) g.geometry.instanceCount = Math.round(g.full * (n ? .6 : 1)); if (this.rain) this.rain.mesh.geometry.instanceCount = Math.round(this.rain.n * (n ? .6 : 1)); this.shadows(); }
  async load(id, lightId, step = () => {}) {
    this.unload(); MODE.city = false; const def = trackById(id); U.uSnow.value = def.look === 'snow' ? 1 : 0; const q = this.q; const scene = this.scene = new THREE.Scene(); step('Surveying the circuit', .05); await tick(); if (def.land) { def.water = new Track({ ...trackById(def.base), id: 'w' }).waterY; if (def.water < -900) def.water = 0; def.field = await loadField(def); } const t = this.track = new Track(def); def.field = null; t.buildField(); t.field = null; await loadLand(t); step('Lighting the sky', .15); await tick(); const car = loadCars(this.carIds); this.sky = await buildSky(this.R, scene, lightId || def.light, AZ[def.base || id] ?? 2.2, BIOMES[lookOf(def)].albedo); const plan = await planTrees(t, q); step('Baking light', .28); await tick(); bakeMaps(t, this.sky, plan.trees, q); step('Laying ground', .4); await tick(); this.ground = await buildTerrain(t, scene, this.sky, q); step('Paving', .55); await tick(); this.road = await buildRoad(t, scene, this.sky); step('Planting trees', .66); await tick(); this.trees = await buildTrees(t, scene, this.sky, plan, q); this.grass = await buildGrass(t, scene, q); buildRocks(t, scene, this.ground, q); step('Building the paddock', .8); await tick(); await document.fonts?.ready; this.props = buildProps(t, scene, this.sky, q); this.skids = new Skids(scene); this.fx = new Particles(scene, this.sky); this.glows = new Glows(scene); this.flames = new Flames(scene); this.rain = rainOf(scene, this.sky.L, q.rain); this.post.setWet(this.sky.L.wet); await car;
    for (const g of this.grass) g.full = g.geometry.instanceCount; for (const m of [...this.grass, this.skids.mesh, this.flames.mesh, this.fx.mesh, this.fx.spark, this.rain?.mesh]) if (m) viewOnly(m); this.shadows();
    // reflections
    const size = q.cube || 128; this.cubeRT = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cube = new THREE.CubeCamera(.4, 6000, this.cubeRT); U.uCube.value = null; U.uCubeOn.value = 0;
    if (def.lake || def.sea) { this.waterRT = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.mirror(); this.water = buildWater(t, scene, this.sky, this.waterRT.texture); this.water.renderOrder = 5; }
    scene.updateMatrixWorld(true); scene.matrixWorldAutoUpdate = false; for (const c of scene.children) c.still = true; scene.traverse((o) => { o.matrixAutoUpdate = false; }); step('Warming up', .92); await tick(); this.frame = 0; this.lamp = 0; if (this.relief) this.setRelief(this.relief); return t;
  }
  // the real city: no circuit, streamed tiles instead
  async loadCity(lightId, at, step = () => {}) {
    this.unload(); MODE.city = true; U.uSnow.value = 0; const q = this.q, scene = this.scene = new THREE.Scene(); step('Reading the map', .1); await tick(); const car = loadCars(this.carIds); this.sky = await buildSky(this.R, scene, lightId || 'late', 2.45, [.20, .17, .13]); if (!this.sky.L.night && !this.sky.L.flat) scene.environmentIntensity = 1.4; /* pale ground and walls all round throw light into the shade */ U.uHaze.value.x *= this.sky.L.wet ? 1.3 : 2.2; U.uHaze.value.y = .002; const V = this.city = new CityView(this, scene); await V.init(lightId); this.track = V.city; this.trees = { near: [], uNear: { value: 0 }, update: (p, f) => V.update(p, f) }; this.grass = []; this.ground = this.road = null; this.props = { lights() {}, small: [] };
    this.skids = new Skids(scene); this.fx = new Particles(scene, this.sky); this.glows = new Glows(scene); this.flames = new Flames(scene); this.rain = rainOf(scene, this.sky.L, q.rain); this.post.setWet(this.sky.L.wet); for (const m of [this.skids.mesh, this.flames.mesh, this.fx.mesh, this.fx.spark, this.rain?.mesh]) if (m) viewOnly(m); this.shadows();
    const size = q.cube || 128; this.cubeRT = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cube = new THREE.CubeCamera(.4, 2500, this.cubeRT); U.uCube.value = null; U.uCubeOn.value = 0; await V.around(at, (k) => step('Building the streets', .2 + .7 * k)); await car;
    scene.updateMatrixWorld(true); scene.matrixWorldAutoUpdate = false; for (const c of scene.children) c.still = true; scene.traverse((o) => { o.matrixAutoUpdate = false; }); step('Warming up', .92); await tick(); this.frame = 0; this.lamp = 0; return this.track;
  }
  // the lake or sea reflects a probe taken once above it
  mirror() { const t = this.track, def = t.def, wc = new THREE.CubeCamera(1, 8000, this.waterRT); wc.position.set(def.lake ? def.lake.x : 0, t.waterY + 3, def.lake ? def.lake.z : def.sea.d + 60); wc.updateMatrixWorld(); this.focus(wc.position); if (this.water) this.water.visible = false; const on = U.uCubeOn.value; U.uCubeOn.value = 0; wc.children.forEach((c) => c.layers.enable(L_VIEW)); this.trees.update(wc.position, null); wc.update(this.R, this.scene); U.uCubeOn.value = on; if (this.water) this.water.visible = true; }
  // the GPU lost everything: three.js uploads its own data again, the rendered probes have to be made anew
  revive() { this.sky.relight(this.R); this.cubeRT.dispose(); this.frame = 0; if (this.waterRT) { this.waterRT.dispose(); this.mirror(); } this.resize(true); }
  focus(p) { const d = this.sky.dir, L = this.sky.light, r = this.q.shR, tx = r * 2 / L.shadow.mapSize.x; const a = FA.set(0, 1, 0).cross(d).normalize(), b = FB.copy(d).cross(a); const u = Math.round(p.dot(a) / tx) * tx, v = Math.round(p.dot(b) / tx) * tx, w = p.dot(d); const c = a.multiplyScalar(u).addScaledVector(b, v).addScaledVector(d, w); L.target.position.copy(c); L.position.copy(c).addScaledVector(d, 200); for (const o of [L.target, L]) { o.updateMatrix(); o.matrixWorld.copy(o.matrix); } U.uShC.value.set(p.x, p.z, r * .72); }
  // hide: objects left out of the reflection pass
  reflect(p, hide, all) { const q = this.q; if (!q.cube) return; const cc = this.cube, R = this.R; cc.position.copy(p); cc.updateMatrixWorld(); if (cc.coordinateSystem !== R.coordinateSystem) { cc.coordinateSystem = R.coordinateSystem; cc.updateCoordinateSystem(); cc.updateMatrixWorld(true); } const un = this.trees.uNear.value; this.trees.uNear.value = 6; for (const h of hide) if (h) { h._v = h.visible; h.visible = false; } const au = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; const keep = U.uCube.value; U.uCubeOn.value = 0; U.uCube.value = null; RC.copy(U.uCam.value); U.uCam.value.copy(p);
    const f0 = all ? 0 : this.face = ((this.face || 0) + 1) % 6, f1 = all ? 5 : f0; for (let f = f0; f <= f1; f++) { this.cubeRT.texture.generateMipmaps = f === f1; R.setRenderTarget(this.cubeRT, f); R.render(this.scene, cc.children[f]); } R.setRenderTarget(null); U.uCam.value.copy(RC); U.uCube.value = this.cubeRT.texture || keep; U.uCubeOn.value = 1; R.shadowMap.autoUpdate = au; for (const h of hide) if (h) h.visible = h._v; this.trees.uNear.value = un; }
  // lightning, near or far, in two or three quick strokes; the thunder follows at the speed of sound
  bolt(dt) { const B = this.bl ||= { t: 3, f: 0, n: 0 }; if (!dt) return; B.t -= dt; if (B.t <= 0) { if (B.n <= 0) { B.n = 2 + Math.floor(Math.random() * 2); B.a = .35 + Math.random() * .65; this.onThunder?.((1 - B.a) * 7 + .3, B.a); } B.f = B.a * (.6 + .4 * Math.random()); B.n--; B.t = B.n > 0 ? .05 + Math.random() * .11 : 5 + Math.random() * 12; } B.f *= Math.exp(-dt * 11); if (B.f < .004) B.f = 0; this.sky.flash(B.f); }
  render(dt, o = NONE) {
    const cam = this.cam, S = this.scene, k = this.frame++; this.R.info.reset(); this.clock.begin(); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position); U.uTime.value += dt; { const C = U.uCld.value; C.x = this.sky.id === 'day' ? .48 : 0; C.z += dt * .016; C.w += dt * .006; } const f = cam.getWorldDirection(TV); (U.uFwd || (U.uFwd = { value: new THREE.Vector2() })).value.set(f.x, f.z).normalize(); this.focus(o.focus || cam.position); this.trees.update(cam.position, f, cam); this.skids.flush(); this.fx.update(dt); this.rain?.update(cam, dt); if (this.sky.L.storm) this.bolt(dt);
    for (const c of S.children) if (!c.still && c.visible) pose(c, null); // only cars and other late arrivals move
    if (this.q.cube && o.reflectAt && (o.all || k < 2 || (this.q.ao && !this.relief ? true : this.relief > 1 ? k % 4 === 1 : k & 1))) this.reflect(o.reflectAt, o.hide || [], o.all || k < 2 || (o.cut && this.q.ao));
    const P = PO; P.exposure = this.sky.L.exp * (o.fade ?? 1); P.sat = this.sky.L.sat; P.mb = o.mb; P.cut = o.cut; P.sun = this.sky.L.flat ? null : this.sky.dir; P.rays = RAYS[this.sky.id]; P.focusDist = o.focusDist; P.lens = o.lens; P.all = o.all; this.post.render(S, cam, dt, P); this.clock.end();
  }
  // Compile every program and upload every buffer and texture now, not when they first come into view: one tiny frame with culling off and everything shown.
  // only: limit it to these branches
  async warm(o = NONE, only) {
    const S = this.scene, keep = [], show = () => { if (only) { for (const c of S.children) c.visible = !!c.isLight || only.includes(c); for (const c of only) c.traverse((m) => { m.visible = true; m.frustumCulled = false; }); } else S.traverse((m) => { m.visible = true; m.frustumCulled = false; }); }; S.traverse((m) => { keep.push(m, m.visible, m.frustumCulled); }); const back = () => { for (let i = 0; i < keep.length; i += 3) { keep[i].visible = keep[i + 1]; keep[i].frustumCulled = keep[i + 2]; } };
    try { if (!this.R.getContext().isContextLost()) { await Promise.race([this.R.compileAsync(S, this.cam), new Promise((r) => setTimeout(r, 15000))]); if (S !== this.scene) return; show(); const d = this.dyn; this.post.view(.12); this.render(0, { ...o, all: true, cut: true }); this.setDyn(d); } } finally { back(); }
  }
  unload() { if (!this.scene) return; this.city?.dispose(); this.city = null; freeScene(this.scene); this.sky?.dispose(); this.ground?.dispose(); this.cubeRT?.dispose(); this.waterRT?.dispose(); drop(U.uBake.value); drop(U.uCtl.value); U.uCube.value = null; U.uCubeOn.value = 0; this.R.renderLists.dispose(); this.scene = this.sky = this.track = this.road = this.trees = this.props = this.ground = this.skids = this.fx = this.glows = this.grass = this.rain = this.water = this.waterRT = null; }
}
// world matrices of the visible part of a branch
function pose(o, P) { if (o.matrixAutoUpdate) o.updateMatrix(); if (P) o.matrixWorld.multiplyMatrices(P.matrixWorld, o.matrix); else o.matrixWorld.copy(o.matrix); o.matrixWorldNeedsUpdate = false; const C = o.children; for (let i = 0; i < C.length; i++) if (C[i].visible) pose(C[i], o); }
const rainOf = (scene, L, n) => (L.wet || L.snow ? new Rain(scene, L.storm ? Math.round(n * 1.7) : n, L) : null);
const TV = new THREE.Vector3(), FA = new THREE.Vector3(), FB = new THREE.Vector3(), RC = new THREE.Vector3(), NONE = {}, PO = {}, RAYS = { day: .10, late: .17, sunset: .20, night: .15 }; const tick = () => new Promise((r) => setTimeout(r, 0));
