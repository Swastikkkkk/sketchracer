// Builds one circuit's scene and owns the renderer.
import * as THREE from 'three';
import { Track } from './track.js';
import { trackById } from './tracks.js';
import { U } from './gfx.js';
import { buildSky } from './sky.js';
import { buildTerrain, bakeMaps, buildWater, BIOMES } from './terrain.js';
import { buildRoad, Skids } from './road.js';
import { planTrees, buildTrees, buildGrass, buildRocks } from './veg.js';
import { buildProps } from './props.js';
import { Particles } from './fx.js';
import { Post } from './post.js';
import { loadCar } from './carview.js';
export const QUALITY = {
  low: { name: 'Low', msaa: 2, shadow: 1024, shR: 42, cube: 0, ao: 0, mb: 0, trees: .55, treeNear: 62, grass: .3, tex: 512, lod: .3, scale: .8, maxPx: 1.5e6 },
  medium: { name: 'Medium', msaa: 2, shadow: 2048, shR: 52, cube: 128, ao: 0, mb: 1, trees: .8, treeNear: 72, grass: .55, tex: 1024, lod: .4, scale: 1, maxPx: 1.45e6 },
  high: { name: 'High', msaa: 4, shadow: 3072, shR: 62, cube: 192, ao: 1, mb: 1, trees: 1, treeNear: 105, grass: 1, tex: 1024, lod: 1, scale: 1, maxPx: 2.4e6 },
  ultra: { name: 'Ultra', msaa: 4, shadow: 4096, shR: 78, cube: 256, ao: 1, mb: 1, trees: 1.15, treeNear: 125, grass: 1.7, tex: 1024, lod: 1.6, scale: 1, maxPx: 5e6 },
};
const AZ = { valdorna: 2.45, costa: 0.34, redrock: 3.55 };
export class World {
  constructor(canvas, qname) {
    this.R = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', stencil: false, depth: false }); this.R.shadowMap.enabled = true; this.R.shadowMap.type = THREE.PCFShadowMap; this.R.toneMapping = THREE.NoToneMapping; this.R.outputColorSpace = THREE.LinearSRGBColorSpace; this.R.info.autoReset = false; this.dyn = 1; this.canvas = canvas; this.setQuality(qname); this.cam = new THREE.PerspectiveCamera(55, 1, .22, 9000);
  }
  setQuality(n) { this.qn = n; this.q = QUALITY[n]; this.post?.dispose(); this.post = new Post(this.R, this.q); this.resize(true); }
  resize(force) { const w = Math.max(2, innerWidth), h = Math.max(2, innerHeight); let pr = Math.min(devicePixelRatio || 1, 2) * this.q.scale; const px = w * h * pr * pr; if (px > this.q.maxPx) pr *= Math.sqrt(this.q.maxPx / px); pr *= this.dyn; const W = Math.round(w * pr) & ~1, H = Math.round(h * pr) & ~1; if (!force && W === this.W && H === this.H) return; this.W = W; this.H = H; this.R.setPixelRatio(1); this.R.setSize(W, H, false); this.post.size(W, H); if (this.cam) { this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); } }
  async load(id, lightId, step = () => {}) {
    this.unload(); const def = trackById(id), q = this.q; const scene = this.scene = new THREE.Scene(); step('Surveying the circuit', .05); await tick(); const t = this.track = new Track(def); t.buildField(); step('Lighting the sky', .15); await tick(); const car = loadCar(); this.sky = await buildSky(this.R, scene, lightId || def.light, AZ[id] ?? 2.2, BIOMES[def.biome].albedo); const plan = await planTrees(t, q); step('Baking light', .28); await tick(); bakeMaps(t, this.sky, plan.trees, q); step('Laying ground', .4); await tick(); this.ground = await buildTerrain(t, scene, this.sky, q); step('Paving', .55); await tick(); this.road = await buildRoad(t, scene, this.sky); step('Planting trees', .66); await tick(); this.trees = await buildTrees(t, scene, this.sky, plan, q); this.grass = await buildGrass(t, scene, q); buildRocks(t, scene, this.ground, q); step('Building the paddock', .8); await tick(); await document.fonts?.ready; this.props = buildProps(t, scene, this.sky, q); this.skids = new Skids(scene); this.fx = new Particles(scene, this.sky); await car;
    const L = this.sky.light, S = L.shadow; S.mapSize.set(q.shadow, q.shadow); const c = S.camera; c.left = c.bottom = -q.shR; c.right = c.top = q.shR; c.near = 1; c.far = 420; c.updateProjectionMatrix(); S.bias = -.0006; S.normalBias = .06; S.radius = 1.6;
    // reflections
    const size = q.cube || 128; this.cubeRT = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cube = new THREE.CubeCamera(.4, 6000, this.cubeRT); scene.add(this.cube); U.uCube.value = null; U.uCubeOn.value = 0;
    if (def.lake || def.sea) { const wrt = this.waterRT = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); const wc = new THREE.CubeCamera(1, 8000, wrt); wc.position.set(def.lake ? def.lake.x : 0, t.waterY + 3, def.lake ? def.lake.z : def.sea.d + 60); this.focus(wc.position); this.trees.update(wc.position, true); wc.update(this.R, scene); this.water = buildWater(t, scene, this.sky, wrt.texture); }
    scene.updateMatrixWorld(true); scene.traverse((o) => { if (o !== scene && !o.isLight && !o.isCamera && o !== this.cube && o !== this.sky.light.target) { o.updateMatrix(); o.matrixAutoUpdate = false; } }); step('Warming up', .92); await tick(); this.frame = 0; this.lamp = 0; return t;
  }
  focus(p) { const d = this.sky.dir, L = this.sky.light, r = this.q.shR, tx = r * 2 / this.q.shadow; const a = new THREE.Vector3(0, 1, 0).cross(d).normalize(), b = d.clone().cross(a); const u = Math.round(p.dot(a) / tx) * tx, v = Math.round(p.dot(b) / tx) * tx, w = p.dot(d); const c = a.multiplyScalar(u).addScaledVector(b, v).addScaledVector(d, w); L.target.position.copy(c); L.position.copy(c).addScaledVector(d, 200); L.target.updateMatrixWorld(); L.updateMatrixWorld(); U.uShC.value.set(p.x, p.z, r * .72); }
  // hide: objects left out of the reflection pass
  reflect(p, hide, faces) { const q = this.q; if (!q.cube) return; const cc = this.cube, R = this.R; cc.position.copy(p); cc.updateMatrixWorld(); if (cc.coordinateSystem !== R.coordinateSystem) { cc.coordinateSystem = R.coordinateSystem; cc.updateCoordinateSystem(); } const g = this.grass.map((m) => m.visible); this.grass.forEach((m) => (m.visible = false)); this.trees.near.forEach((K) => { K.fo.visible = K.tr.visible = false; }); const un = this.trees.uNear.value; this.trees.uNear.value = 6; this.props.small.forEach((m) => (m.visible = false)); hide.forEach((h) => { h._v = h.visible; h.visible = false; }); const au = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; const on = U.uCubeOn.value; U.uCubeOn.value = 0; const keep = U.uCube.value; U.uCube.value = null; const cam0 = U.uCam.value.clone(); U.uCam.value.copy(p); for (const f of faces) { this.cubeRT.texture.generateMipmaps = f === faces[faces.length - 1]; R.setRenderTarget(this.cubeRT, f); R.render(this.scene, cc.children[f]); } R.setRenderTarget(null); U.uCam.value.copy(cam0); U.uCube.value = this.cubeRT.texture; U.uCubeOn.value = 1; R.shadowMap.autoUpdate = au; hide.forEach((h) => { h.visible = h._v; }); this.grass.forEach((m, i) => (m.visible = g[i])); this.trees.uNear.value = un; this.trees.near.forEach((K) => { K.fo.visible = K.tr.visible = K.fo.count > 0; }); this.props.small.forEach((m) => (m.visible = true)); }
  render(dt, o = {}) {
    const cam = this.cam; this.R.info.reset(); cam.updateMatrixWorld(); U.uCam.value.copy(cam.position); U.uTime.value += dt; const f = cam.getWorldDirection(TV); (U.uFwd || (U.uFwd = { value: new THREE.Vector2() })).value.set(f.x, f.z).normalize(); this.focus(o.focus || cam.position); this.trees.update(cam.position); this.skids.flush(); this.fx.update(dt); const k = this.frame++; if (this.q.cube && o.reflectAt && (this.q.ao || k < 2 || k & 1)) this.reflect(o.reflectAt, o.hide || [], k < 2 || (o.cut && this.q.ao) ? [0, 1, 2, 3, 4, 5] : [(this.q.ao ? k : k >> 1) % 6]); this.post.render(this.scene, cam, dt, { exposure: this.sky.L.exp * (o.fade ?? 1), sat: this.sky.L.sat, mb: o.mb, cut: o.cut });
  }
  unload() { if (!this.scene) return; this.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.isInstancedMesh) o.dispose(); }); this.sky?.dispose(); this.ground?.dispose(); this.cubeRT?.dispose(); this.waterRT?.dispose(); U.uBake.value?.dispose(); U.uCtl.value?.dispose(); this.R.renderLists.dispose(); this.scene = null; this.water = null; }
}
const TV = new THREE.Vector3(); const tick = () => new Promise((r) => setTimeout(r, 0));
