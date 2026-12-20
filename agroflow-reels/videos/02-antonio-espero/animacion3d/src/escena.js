// Vídeo 2 · Antonio esperó tres semanas una llamada — 3D realista (Three.js, aspecto stop-motion)
// Determinista: window.renderAt(t) dibuja el instante t.
import * as THREE from 'three';
import F1 from '../../fotos/foto1-llamada.jpg';
import F2 from '../../fotos/foto2-espera.jpg';
import F3 from '../../fotos/foto3-apreton.jpg';
import { Sky } from 'three/examples/jsm/objects/Sky.js';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

const W = 1080, H = 1920;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const col = (h) => new THREE.Color(h);
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// ---------- ruido ----------
function hash2(x, y, s = 0) { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s, 982451653); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
function vnoise(x, y, s = 0) {
  const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf);
  const a = hash2(xi, yi, s), b = hash2(xi + 1, yi, s), c = hash2(xi, yi + 1, s), d = hash2(xi + 1, yi + 1, s);
  return lerp(lerp(a, b, u), lerp(c, d, u), v);
}
function fbm(x, y, oct = 4, s = 0) { let a = 0, f = 1, amp = 0.5, n = 0; for (let i = 0; i < oct; i++) { a += amp * vnoise(x * f, y * f, s + i * 17); n += amp; f *= 2; amp *= 0.5; } return a / n; }
// noise periódico para texturas que se repiten
function tnoise(x, y, p, s) { const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi; const u = xf * xf * (3 - 2 * xf), v = yf * yf * (3 - 2 * yf); const m = (k) => ((k % p) + p) % p; const h = (i, j) => hash2(m(i), m(j), s); return lerp(lerp(h(xi, yi), h(xi + 1, yi), u), lerp(h(xi, yi + 1), h(xi + 1, yi + 1), u), v); }
function tfbm(x, y, p, oct = 4, s = 0) { let a = 0, f = 1, amp = 0.5, n = 0; for (let i = 0; i < oct; i++) { a += amp * tnoise(x * f, y * f, p * f, s + i * 31); n += amp; f *= 2; amp *= 0.5; } return a / n; }

// ---------- texturas procedurales ----------
function makeTex(size, fn, opts = {}) {
  const w = size, h = opts.h || size;
  const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
  const g = cv.getContext('2d'); const img = g.createImageData(w, h); const d = img.data;
  const height = new Float32Array(w * h);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const r = fn(x / w, y / h, x, y); const i = (y * w + x) * 4;
    d[i] = r[0]; d[i + 1] = r[1]; d[i + 2] = r[2]; d[i + 3] = r[3] ?? 255; height[y * w + x] = r[4] ?? 0.5;
  }
  g.putImageData(img, 0, 0);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4;
  let n = null;
  if (opts.normal) {
    const cn = document.createElement('canvas'); cn.width = w; cn.height = h;
    const gn = cn.getContext('2d'); const im2 = gn.createImageData(w, h); const e = im2.data; const k = opts.normal;
    const H_ = (x, y) => height[((y + h) % h) * w + ((x + w) % w)];
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const dx = (H_(x + 1, y) - H_(x - 1, y)) * k, dy = (H_(x, y + 1) - H_(x, y - 1)) * k;
      const l = Math.hypot(dx, dy, 1); const i = (y * w + x) * 4;
      e[i] = (-dx / l * 0.5 + 0.5) * 255; e[i + 1] = (dy / l * 0.5 + 0.5) * 255; e[i + 2] = (1 / l * 0.5 + 0.5) * 255; e[i + 3] = 255;
    }
    gn.putImageData(im2, 0, 0);
    n = new THREE.CanvasTexture(cn); n.wrapS = n.wrapT = THREE.RepeatWrapping;
  }
  return { map: t, normal: n };
}
const mixRGB = (a, b, k) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const hex = (h) => { const c = col(h); return [c.r * 255, c.g * 255, c.b * 255]; };

// tierra de labor
const SOIL = makeTex(512, (u, v) => {
  const n = tfbm(u * 8, v * 8, 8, 5, 1), c = tfbm(u * 40, v * 40, 40, 3, 2), st = tnoise(u * 90, v * 90, 90, 3);
  let rgb = mixRGB(hex('#9c6a4c'), hex('#caa07c'), n);
  rgb = mixRGB(rgb, hex('#7d5238'), smooth((0.55 - c) * 3) * 0.4);
  if (st > 0.86) rgb = mixRGB(rgb, hex('#c9bca6'), 0.7);
  return [...rgb, 255, n * 0.6 + c * 0.4 + (st > 0.86 ? 0.3 : 0)];
}, { normal: 3 });
// franela de cuadros
const FLANNEL = makeTex(256, (u, v, x, y) => {
  const band = (p, w) => { const f = ((p % 1) + 1) % 1; return f < w ? 1 : 0; };
  const red = hex('#a3322a'), dark = hex('#2c1714'), cream = hex('#dcc596');
  const a = band(u * 4, 0.42), b = band(v * 4, 0.42), c1 = band(u * 4 + 0.62, 0.08), c2 = band(v * 4 + 0.62, 0.08);
  let rgb = red;
  if (a && b) rgb = dark; else if (a || b) rgb = mixRGB(red, dark, 0.55);
  if (c1 || c2) rgb = mixRGB(rgb, cream, 0.75);
  const tw = ((x + y) % 4 < 2) ? 1 : 0; const fz = tnoise(u * 64, v * 64, 64, 5);
  rgb = rgb.map((q) => q * (0.9 + tw * 0.08 + fz * 0.08));
  return [...rgb, 255, tw * 0.6 + fz * 0.4];
}, { normal: 2 });
// sarga (pantalón de trabajo / gorra / traje)
function twill(c1, c2, scale = 1) {
  return makeTex(256, (u, v, x, y) => {
    const tw = ((x + y) % 6 < 3) ? 1 : 0, fz = tnoise(u * 32 * scale, v * 32 * scale, 32 * scale, 9), fz2 = tfbm(u * 6, v * 6, 6, 3, 4);
    const rgb = mixRGB(hex(c1), hex(c2), fz2 * 0.6 + tw * 0.25).map((q) => q * (0.92 + fz * 0.12));
    return [...rgb, 255, tw * 0.7 + fz * 0.3];
  }, { normal: 1.6 });
}
const TROUSER = twill('#5e5a40', '#77714f');
const CAPTX = twill('#2f5a2c', '#3f6f37', 2);
const SUIT = twill('#1f3328', '#2b4536', 2);
// piel
const SKIN = (base, red) => makeTex(256, (u, v) => {
  const n = tfbm(u * 10, v * 10, 10, 4, 7), p = tnoise(u * 120, v * 120, 120, 8), b = tfbm(u * 3, v * 3, 3, 2, 12);
  let rgb = mixRGB(hex(base), hex(red), b * 0.45 + n * 0.15);
  rgb = rgb.map((q) => q * (0.96 + p * 0.06));
  return [...rgb, 255, p * 0.7 + n * 0.3];
}, { normal: 1.2 });
const SKIN_A = SKIN('#c98d68', '#b8604a'), SKIN_C = SKIN('#dcae8c', '#c97f66');
// cuero de botas
const LEATHER = makeTex(256, (u, v) => { const n = tfbm(u * 12, v * 12, 12, 4, 21), c = tnoise(u * 80, v * 80, 80, 22); return [...mixRGB(hex('#4a2d1a'), hex('#7a4f2e'), n * 0.8 + c * 0.2), 255, c * 0.5 + n * 0.5]; }, { normal: 2 });
// corteza
const BARK = makeTex(256, (u, v) => { const n = tfbm(u * 6, v * 24, 6, 5, 31), c = tnoise(u * 30, v * 4, 30, 32); const rgb = mixRGB(hex('#3d3026'), hex('#7c6a58'), n * 0.7 + c * 0.3); return [...rgb, 255, n]; }, { normal: 4 });
// hojas de almendro (racimo con transparencia)
const LEAF = (() => {
  const cv = document.createElement('canvas'); cv.width = cv.height = 256; const g = cv.getContext('2d'); const r = rng(5);
  for (let i = 0; i < 26; i++) {
    const x = 30 + r() * 196, y = 30 + r() * 196, a = r() * 6.28, L = 38 + r() * 26, w = L * 0.22;
    g.save(); g.translate(x, y); g.rotate(a);
    const sh = 180 + r() * 60; g.fillStyle = `rgb(${sh * 0.82},${sh},${sh * 0.72})`;
    g.beginPath(); g.moveTo(0, 0); g.quadraticCurveTo(w, L * 0.45, 0, L); g.quadraticCurveTo(-w, L * 0.45, 0, 0); g.fill();
    g.strokeStyle = `rgba(255,255,230,0.35)`; g.lineWidth = 1.2; g.beginPath(); g.moveTo(0, 2); g.lineTo(0, L - 3); g.stroke();
    g.restore();
  }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
})();
// madera, yeso
const WOOD = makeTex(256, (u, v) => { const n = tfbm(u * 3, v * 30, 3, 4, 41), r2 = Math.sin((u * 18 + n * 4) * 6.28) * 0.5 + 0.5; return [...mixRGB(hex('#6b4428'), hex('#a26d43'), r2 * 0.5 + n * 0.5), 255, r2]; }, { normal: 1 });
const PLASTER = makeTex(256, (u, v) => { const n = tfbm(u * 8, v * 8, 8, 5, 51); return [...mixRGB(hex('#d9ccb0'), hex('#efe6d2'), n), 255, n]; }, { normal: 1.5 });
const WHITEWASH = makeTex(256, (u, v) => { const n = tfbm(u * 6, v * 6, 6, 5, 61), s = tnoise(u * 2, v * 40, 2, 62); return [...mixRGB(hex('#d8d1c2'), hex('#f4f0e6'), n * 0.7 + s * 0.3), 255, n]; }, { normal: 1.5 });
const TILES = makeTex(256, (u, v, x, y) => { const row = Math.floor(v * 8), off = row % 2 ? 0.5 : 0; const fu = ((u * 6 + off) % 1); const sh = Math.sin(fu * Math.PI); const n = tnoise(u * 30, v * 30, 30, 71); return [...mixRGB(hex('#7e3a22'), hex('#c36a43'), sh * 0.7 + n * 0.3).map((q) => q * (0.75 + 0.25 * ((v * 8) % 1))), 255, sh]; }, { normal: 3 });
const GRASSHILL = makeTex(256, (u, v) => { const n = tfbm(u * 8, v * 8, 8, 5, 81); return [...mixRGB(hex('#6d7a3e'), hex('#a39a58'), n), 255, n]; });

const pbr = (o) => new THREE.MeshStandardMaterial({ roughness: 0.85, metalness: 0, ...o });
function tex(T, rx, ry) { const m = T.map.clone(); m.repeat.set(rx, ry); m.needsUpdate = true; let n = null; if (T.normal) { n = T.normal.clone(); n.repeat.set(rx, ry); n.needsUpdate = true; } return { map: m, normalMap: n }; }

// ---------- renderer ----------
const canvas = document.getElementById('c'); canvas.width = W; canvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 0.9;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, 0.02, 1200);
scene.fog = new THREE.FogExp2(0xd8d2c0, 0.012);
function mesh(geo, mat, parent, pos, opts = {}) {
  const m = new THREE.Mesh(geo, mat); if (pos) m.position.set(...pos);
  if (opts.rot) m.rotation.set(...opts.rot); if (opts.scale) m.scale.set(...opts.scale);
  m.castShadow = opts.cast !== false; m.receiveShadow = opts.receive !== false; if (parent) parent.add(m); return m;
}
const grp = (parent, pos) => { const g = new THREE.Group(); if (pos) g.position.set(...pos); if (parent) parent.add(g); return g; };
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _s = new THREE.Vector3(), _p = new THREE.Vector3();

// ---------- cielo físico + luces ----------
const sky = new Sky(); sky.scale.setScalar(1500); scene.add(sky);
const SU = sky.material.uniforms;
const sun = new THREE.DirectionalLight(0xffffff, 3);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 0.5, far: 80 });
sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.015; sun.shadow.radius = 3;
scene.add(sun, sun.target);
const hemi = new THREE.HemisphereLight(0xbcd2ee, 0x5e4a34, 0.35); scene.add(hemi);
const moonFill = new THREE.DirectionalLight(0x8fa6dd, 0); scene.add(moonFill, moonFill.target);
// estrellas
const stars = (() => { const r = rng(99), P = []; for (let i = 0; i < 900; i++) { const th = r() * 6.28, ph = Math.acos(r() * 0.95); P.push(Math.sin(ph) * Math.cos(th) * 600, Math.cos(ph) * 600 + 20, Math.sin(ph) * Math.sin(th) * 600); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); return new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false, transparent: true, opacity: 0, fog: false })); })();
scene.add(stars);
// estados de luz: elevación (grados), color del sol, intensidad, turbidez...
const SKY = {
  dawn: { el: 5, tu: 8, ra: 2.6, mie: 0.006, si: 2.2, sc: '#ffb878', hi: 0.35, hs: '#c9d4ee', hg: '#5a4530', fog: '#e2c4a4', fd: 0.014, env: 0.75, ex: 1.05, night: 0 },
  day: { el: 38, tu: 6, ra: 1.6, mie: 0.004, si: 3.2, sc: '#fff1da', hi: 0.4, hs: '#bfd3ee', hg: '#6a5538', fog: '#d6dbdc', fd: 0.012, env: 0.9, ex: 1.0, night: 0 },
  night: { el: -9, tu: 4, ra: 0.6, mie: 0.002, si: 0, sc: '#8fa6dd', hi: 0.25, hs: '#4a5a8a', hg: '#1c1c26', fog: '#1d2540', fd: 0.018, env: 0.15, ex: 1.2, night: 1 },
  sunset: { el: 2.5, tu: 9, ra: 3, mie: 0.008, si: 2.0, sc: '#ff9a55', hi: 0.3, hs: '#d3b4b4', hg: '#4d3526', fog: '#e09a72', fd: 0.014, env: 0.7, ex: 1.0, night: 0 },
};
function mixSky(a, b, k) { const A = SKY[a], B = SKY[b], o = {}; for (const key in A) o[key] = typeof A[key] === 'string' ? col(A[key]).lerp(col(B[key]), k) : lerp(A[key], B[key], k); return o; }
// mapas de entorno precalculados (iluminación ambiental realista)
const pmrem = new THREE.PMREMGenerator(renderer);
const envScene = new THREE.Scene(); const envSky = new Sky(); envSky.scale.setScalar(100); envScene.add(envSky);
const ENV = {};
function sunVec(el, az) { const phi = THREE.MathUtils.degToRad(90 - el), th = az; return new THREE.Vector3().setFromSphericalCoords(1, phi, th); }
for (const k of ['dawn', 'day', 'night', 'sunset']) {
  const s = SKY[k], u = envSky.material.uniforms;
  u.turbidity.value = s.tu; u.rayleigh.value = s.ra; u.mieCoefficient.value = s.mie; u.mieDirectionalG.value = 0.8;
  u.sunPosition.value.copy(sunVec(Math.max(s.el, -2), Math.PI * 0.85));
  ENV[k] = pmrem.fromScene(envScene, 0.02).texture;
}
function applySky(s, az, focus, envKey) {
  const dir = sunVec(s.el, az);
  SU.turbidity.value = s.tu; SU.rayleigh.value = s.ra; SU.mieCoefficient.value = s.mie; SU.mieDirectionalG.value = 0.82;
  SU.sunPosition.value.copy(dir);
  sun.color.copy(s.sc); sun.intensity = s.si * clamp(s.el / 3 + 0.3);
  sun.position.copy(focus).addScaledVector(dir, 30); sun.target.position.copy(focus);
  hemi.intensity = s.hi; hemi.color.copy(s.hs); hemi.groundColor.copy(s.hg);
  moonFill.intensity = s.night * 0.9; moonFill.position.copy(focus).add(V(-8, 10, 6)); moonFill.target.position.copy(focus);
  stars.material.opacity = s.night;
  scene.fog.color.copy(s.fog); scene.fog.density = s.fd;
  scene.environment = ENV[envKey]; scene.environmentIntensity = s.env;
  renderer.toneMappingExposure = s.ex;
  sky.visible = true;
}

// ---------- finca ----------
const farm = grp(scene);
// terreno con caballones a lo largo de las hileras de árboles
{
  const g = new THREE.PlaneGeometry(160, 160, 320, 320); g.rotateX(-Math.PI / 2);
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i), z = p.getZ(i);
    const row = Math.cos(((x - 1.5) / 3) * Math.PI * 2) * 0.5 + 0.5; // 1 en la hilera
    const fade = clamp(1 - Math.hypot(x, z + 20) / 70);
    const y = (Math.pow(row, 3) * 0.09 + (fbm(x * 0.6, z * 0.6, 3, 3) - 0.5) * 0.06) * fade + (fbm(x * 0.03, z * 0.03, 3, 4) - 0.5) * 3 * (1 - fade);
    p.setY(i, y);
  }
  g.computeVertexNormals();
  const T = tex(SOIL, 60, 60);
  mesh(g, pbr({ map: T.map, normalMap: T.normalMap, normalScale: new THREE.Vector2(1.2, 1.2), roughness: 1 }), farm, [0, 0, -20], { cast: false });
}
function groundY(x, z) { const row = Math.cos(((x - 1.5) / 3) * Math.PI * 2) * 0.5 + 0.5; return Math.pow(row, 3) * 0.09 + (fbm(x * 0.6, (z + 20) * 0.6, 3, 3) - 0.5) * 0.06; }
// colinas lejanas
{
  const T = tex({ map: GRASSHILL.map }, 6, 3);
  const hr = rng(7);
  for (let i = 0; i < 16; i++) {
    const s = 25 + hr() * 35;
    const g = new THREE.IcosahedronGeometry(1, 4);
    mesh(g, pbr({ map: T.map, roughness: 1, color: i % 3 ? '#ffffff' : '#d8d0b0' }), farm, [(-1 + 2 * hr()) * 220, -s * 0.62, -150 - hr() * 160], { scale: [s * 2.2, s, s * 1.2], cast: false });
  }
}
// almendros procedurales
const barkT = tex(BARK, 1, 3);
const barkMat = pbr({ map: barkT.map, normalMap: barkT.normalMap, normalScale: new THREE.Vector2(1.5, 1.5), roughness: 0.95 });
const leafMat = new THREE.MeshStandardMaterial({ map: LEAF, alphaTest: 0.45, side: THREE.DoubleSide, roughness: 0.75, color: '#8fb15a' });
function branchGeo(a, b, r0, r1) {
  const d = b.clone().sub(a), L = d.length();
  const g = new THREE.CylinderGeometry(r1, r0, L, 7, 1, false); g.translate(0, L / 2, 0);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V(0, 1, 0), d.normalize())); g.translate(a.x, a.y, a.z);
  return g;
}
function makeTreeTemplate(seed) {
  const r = rng(seed), geos = [], leaves = [];
  const grow = (p, dir, len, rad, depth) => {
    const end = p.clone().addScaledVector(dir, len);
    geos.push(branchGeo(p, end, rad, rad * 0.68));
    if (depth >= 3) { for (let i = 0; i < 4; i++) leaves.push(end.clone().add(V((r() - 0.5) * 0.5, (r() - 0.2) * 0.4, (r() - 0.5) * 0.5))); return; }
    const n = depth === 0 ? 4 : 2 + Math.floor(r() * 2);
    for (let i = 0; i < n; i++) {
      const az = (i / n) * 6.28 + r() * 0.8, spread = depth === 0 ? 0.75 : 0.45 + r() * 0.3;
      const nd = dir.clone().multiplyScalar(1 - spread).add(V(Math.cos(az) * spread, 0.25, Math.sin(az) * spread)).normalize();
      grow(end, nd, len * (0.62 + r() * 0.15), rad * 0.68, depth + 1);
    }
    if (depth >= 1) for (let i = 0; i < 2; i++) leaves.push(end.clone().add(V((r() - 0.5) * 0.4, r() * 0.2, (r() - 0.5) * 0.4)));
  };
  grow(V(0, -0.05, 0), V((r() - 0.5) * 0.15, 1, (r() - 0.5) * 0.15).normalize(), 0.85, 0.12, 0);
  return { geo: mergeGeometries(geos), leaves };
}
const TT = [3, 8, 13, 21, 34].map(makeTreeTemplate);
const treeList = [];
{
  const tr = rng(11);
  for (let row = -4; row <= 4; row++) for (let k = 0; k < 16; k++) {
    const x = row * 3 + 1.5 + (tr() - 0.5) * 0.25, z = -3 - k * 3.2 + (tr() - 0.5) * 0.3;
    if (Math.abs(x) < 1.6 && z > -5) continue;
    treeList.push({ x, z, ry: tr() * 6.28, s: 0.9 + tr() * 0.3, t: Math.floor(tr() * TT.length) });
  }
  const leafCount = treeList.reduce((n, T) => n + TT[T.t].leaves.length, 0);
  const leafGeo = new THREE.PlaneGeometry(0.6, 0.6);
  const leavesIM = new THREE.InstancedMesh(leafGeo, leafMat, leafCount); leavesIM.castShadow = true; leavesIM.receiveShadow = true;
  let li = 0; const lr = rng(12); const tm = new THREE.Matrix4();
  for (const T of treeList) {
    const tpl = TT[T.t];
    const m = mesh(tpl.geo, barkMat, farm, [T.x, groundY(T.x, T.z), T.z], { rot: [0, T.ry, 0], scale: [T.s, T.s, T.s] });
    m.updateMatrix(); tm.copy(m.matrix);
    for (const lp of tpl.leaves) {
      _e.set(lr() * 6.28, lr() * 6.28, lr() * 6.28); _q.setFromEuler(_e);
      const sc = 0.8 + lr() * 0.5;
      _m.compose(lp, _q, _s.set(sc, sc, sc)); _m.premultiply(tm); leavesIM.setMatrixAt(li++, _m);
    }
  }
  farm.add(leavesIM);
}
const LEAF_GREEN = col('#8fb15a'), LEAF_AUT = col('#d39a3c');
function setAutumn(k) { leafMat.color.copy(LEAF_GREEN).lerp(LEAF_AUT, k); }
// hierba: briznas finas instanciadas
{
  const bl = new THREE.PlaneGeometry(0.014, 0.2, 1, 3); bl.translate(0, 0.1, 0);
  const bp = bl.attributes.position; for (let i = 0; i < bp.count; i++) { const y = bp.getY(i); bp.setZ(i, y * y * 1.2); bp.setX(i, bp.getX(i) * (1 - y * 4)); }
  bl.computeVertexNormals();
  const N = 14000;
  const gm = new THREE.MeshStandardMaterial({ color: '#ffffff', side: THREE.DoubleSide, roughness: 0.85 });
  const G = new THREE.InstancedMesh(bl, gm, N); G.receiveShadow = true; G.castShadow = false;
  const r = rng(55); const c = new THREE.Color();
  for (let i = 0; i < N; i++) {
    // matas: grupos de briznas
    const cx = (r() - 0.5) * 16, cz = 4 - Math.pow(r(), 1.4) * 40;
    const x = cx + (r() - 0.5) * 0.2, z = cz + (r() - 0.5) * 0.2;
    const s = 0.5 + r() * 1.0;
    _e.set((r() - 0.5) * 0.6, r() * 6.28, (r() - 0.5) * 0.6); _q.setFromEuler(_e);
    _m.compose(_p.set(x, groundY(x, z) - 0.01, z), _q, _s.set(s, s * (0.6 + r() * 0.8), s)); G.setMatrixAt(i, _m);
    c.set(r() < 0.5 ? '#6f8a3a' : '#9a9a4a').lerp(col('#c2b06a'), r() * 0.5); G.setColorAt(i, c);
  }
  farm.add(G);
  const stones = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.05, 1), pbr({ color: '#9e9384', roughness: 0.95 }), 500);
  stones.castShadow = stones.receiveShadow = true;
  for (let i = 0; i < 500; i++) { const s = 0.3 + r() * 1.4, x = (r() - 0.5) * 18, z = 4 - r() * 40; _e.set(r() * 3, r() * 3, r() * 3); _q.setFromEuler(_e); _m.compose(_p.set(x, groundY(x, z), z), _q, _s.set(s * 1.3, s * 0.6, s)); stones.setMatrixAt(i, _m); }
  farm.add(stones);
  const dripMat = pbr({ color: '#1c1d1e', roughness: 0.45 });
  for (let x = -12; x <= 12; x += 3) mesh(new THREE.CylinderGeometry(0.008, 0.008, 70, 6), dripMat, farm, [x + 1.5, 0.1, -30], { rot: [Math.PI / 2, 0, 0], cast: false });
}
// tubería vieja con válvula
const pipe = grp(farm, [0, 0, -0.9]);
{
  const metal = pbr({ color: '#6c706c', roughness: 0.55, metalness: 0.6 });
  mesh(new THREE.CylinderGeometry(0.07, 0.07, 14, 18), metal, pipe, [0, 0.08, 0], { rot: [0, 0, Math.PI / 2] });
  const rust = pbr({ color: '#8a4521', roughness: 1 }); const rr = rng(21);
  for (let i = 0; i < 40; i++) mesh(new THREE.SphereGeometry(0.03 + rr() * 0.03, 8, 6), rust, pipe, [-6 + rr() * 12, 0.08 + (rr() - 0.3) * 0.07, 0.035 + rr() * 0.035], { scale: [1.8, 0.5, 0.6] });
  for (let i = -3; i <= 3; i++) mesh(new THREE.TorusGeometry(0.078, 0.014, 8, 18), metal, pipe, [i * 1.8, 0.08, 0], { rot: [0, Math.PI / 2, 0] });
}
const valve = grp(pipe, [1.2, 0.08, 0]);
mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.74, 12), pbr({ color: '#6c706c', roughness: 0.5, metalness: 0.6 }), valve, [0, 0.37, 0]);
mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.08, 14), pbr({ color: '#5a5e5a', roughness: 0.5, metalness: 0.6 }), valve, [0, 0.68, 0]);
const valveWheel = mesh(new THREE.TorusGeometry(0.1, 0.016, 10, 24), pbr({ color: '#a8342a', roughness: 0.45, metalness: 0.3 }), valve, [0, 0.74, 0], { rot: [Math.PI / 2, 0, 0] });
for (let i = 0; i < 3; i++) mesh(new THREE.BoxGeometry(0.2, 0.012, 0.012), pbr({ color: '#a8342a', roughness: 0.5 }), valveWheel, [0, 0, 0], { rot: [0, 0, i * 1.05] });
// cortijo
{
  const c = grp(farm, [-7.5, 0, -16]); c.rotation.y = 0.5;
  const wT = tex(WHITEWASH, 2, 1), rT = tex(TILES, 3, 2);
  const white = pbr({ map: wT.map, normalMap: wT.normalMap, roughness: 0.95 }), roof = pbr({ map: rT.map, normalMap: rT.normalMap, roughness: 0.8 });
  mesh(new THREE.BoxGeometry(4.2, 2.4, 2.6), white, c, [0, 1.2, 0]);
  mesh(new THREE.BoxGeometry(2.2, 1.9, 2.0), white, c, [3.0, 0.95, 0.2]);
  for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(4.5, 0.08, 1.65), roof, c, [0, 2.75, s * 0.68], { rot: [s * 0.42, 0, 0] });
  mesh(new THREE.BoxGeometry(2.4, 0.08, 2.3), roof, c, [3.0, 1.98, 0.2], { rot: [0, 0, 0.12] });
  mesh(new THREE.BoxGeometry(0.7, 1.3, 0.06), pbr({ map: tex(WOOD, 1, 1).map, color: '#7a5a3a' }), c, [-0.6, 0.65, 1.31]);
  for (const x of [0.7, 1.6]) { mesh(new THREE.BoxGeometry(0.5, 0.55, 0.05), pbr({ color: '#2c3d46', roughness: 0.2, metalness: 0.2 }), c, [x, 1.5, 1.3]); mesh(new THREE.BoxGeometry(0.6, 0.06, 0.1), white, c, [x, 1.2, 1.33]); }
  mesh(new THREE.BoxGeometry(0.4, 0.8, 0.4), white, c, [1.3, 3.2, -0.4]);
}
// tractor
{
  const tc = grp(farm, [4.6, 0, -7.5]); tc.rotation.y = -0.7;
  const paint = pbr({ color: '#2f6b31', roughness: 0.35, metalness: 0.25 }), rim = pbr({ color: '#d9a83a', roughness: 0.4, metalness: 0.3 }), tyre = pbr({ color: '#1e1e1e', roughness: 0.95 });
  mesh(new RoundedBoxGeometry(0.9, 0.6, 1.7, 3, 0.06), paint, tc, [0, 0.95, 0.2]);
  mesh(new RoundedBoxGeometry(0.8, 0.5, 0.9, 3, 0.06), paint, tc, [0, 0.85, 1.25]);
  mesh(new RoundedBoxGeometry(1.0, 0.07, 1.0, 2, 0.03), paint, tc, [0, 2.0, -0.35]);
  for (const [x, z] of [[-0.45, -0.75], [0.45, -0.75], [-0.45, 0.05], [0.45, 0.05]]) mesh(new THREE.CylinderGeometry(0.025, 0.025, 0.75, 8), pbr({ color: '#222', metalness: 0.5, roughness: 0.4 }), tc, [x, 1.62, z]);
  mesh(new THREE.BoxGeometry(0.85, 0.6, 0.02), new THREE.MeshPhysicalMaterial({ color: 0xbfd8e0, transparent: true, opacity: 0.25, roughness: 0.05 }), tc, [0, 1.62, 0.04], { cast: false });
  mesh(new RoundedBoxGeometry(0.75, 0.25, 0.75, 2, 0.04), pbr({ color: '#333', roughness: 0.6 }), tc, [0, 1.3, -0.35]);
  const tread = new THREE.TorusGeometry(0.58, 0.16, 12, 36);
  for (const s of [-1, 1]) {
    mesh(tread, tyre, tc, [s * 0.7, 0.72, -0.45], { rot: [0, Math.PI / 2, 0], scale: [1, 1, 1.4] });
    mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.3, 24), rim, tc, [s * 0.7, 0.72, -0.45], { rot: [0, 0, Math.PI / 2] });
    mesh(new THREE.TorusGeometry(0.3, 0.1, 10, 28), tyre, tc, [s * 0.58, 0.4, 1.35], { rot: [0, Math.PI / 2, 0], scale: [1, 1, 1.3] });
    mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.2, 18), rim, tc, [s * 0.58, 0.4, 1.35], { rot: [0, 0, Math.PI / 2] });
  }
  mesh(new THREE.CylinderGeometry(0.035, 0.045, 0.7, 10), pbr({ color: '#2a2a2a', metalness: 0.6, roughness: 0.4 }), tc, [0.25, 1.4, 1.35]);
}
mesh(new THREE.CylinderGeometry(1.6, 1.7, 0.9, 32), pbr({ map: tex(WHITEWASH, 3, 1).map, roughness: 0.95, color: '#cfc8b8' }), farm, [6.5, 0.45, -15]);
// hojas cayendo
const fallMat = new THREE.MeshStandardMaterial({ color: 0xc58a2c, side: THREE.DoubleSide, roughness: 0.8 });
const NLEAF = 90;
const fallLeaves = new THREE.InstancedMesh(new THREE.PlaneGeometry(0.06, 0.028), fallMat, NLEAF); fallLeaves.castShadow = true; scene.add(fallLeaves);
const leafData = []; { const lr = rng(33); for (let i = 0; i < NLEAF; i++) leafData.push({ x: -3 + lr() * 6, z: -4 + lr() * 4.5, y0: 2.4 + lr() * 1.4, t0: 13 + lr() * 4.2, sp: 0.5 + lr() * 0.5, ph: lr() * 6.28, rot: lr() * 6.28 }); }
function updateLeaves(t, on) {
  for (let i = 0; i < NLEAF; i++) {
    const L = leafData[i], dt = t - L.t0; let y = L.y0 - dt * L.sp; const sc = !on || dt < 0 ? 0 : 1;
    if (y < 0.03) y = 0.03;
    const air = y > 0.04; const sway = air ? Math.sin(dt * 3 + L.ph) * 0.25 : 0;
    _p.set(L.x + sway, y, L.z + Math.cos(dt * 2 + L.ph) * 0.1);
    _e.set(air ? dt * 4 + L.rot : -Math.PI / 2, L.rot + dt, air ? Math.sin(dt * 5) : 0); _q.setFromEuler(_e);
    _m.compose(_p, _q, _s.set(sc, sc, sc)); fallLeaves.setMatrixAt(i, _m);
  }
  fallLeaves.instanceMatrix.needsUpdate = true;
}

// ---------- personajes realistas (proporciones humanas, cabeza esculpida) ----------
const g3 = (dx, dy, dz, s) => Math.exp(-(dx * dx + dy * dy + dz * dz) / (s * s));
function headGeometry(o) {
  const g = new THREE.SphereGeometry(1, 120, 90); const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    let x = p.getX(i), y = p.getY(i), z = p.getZ(i);
    let d = 0;
    d += 0.09 * smooth(-z * 1.4) * smooth((y + 0.3) * 1.5);                         // cráneo
    d += 0.06 * g3(x * 0.55, y - 0.3, z - 0.93, 0.22);                                // arco ciliar
    d -= 0.075 * (g3(x - 0.36, y - 0.13, z - 0.9, 0.17) + g3(x + 0.36, y - 0.13, z - 0.9, 0.17)); // cuencas
    d += 0.06 * (g3(x - 0.58, y + 0.12, z - 0.76, 0.22) + g3(x + 0.58, y + 0.12, z - 0.76, 0.22)); // pómulos
    if (z > 0.5) { // nariz
      const ny = clamp((0.12 - y) / 0.42); const tip = y < -0.3 ? Math.exp(-((y + 0.3) * (y + 0.3)) / 0.004) : 1;
      const w = 0.085 + 0.075 * ny;
      d += (0.04 + o.nose * Math.pow(ny, 1.6)) * Math.exp(-(x * x) / (w * w)) * tip * smooth((z - 0.6) * 4);
      d += 0.05 * (g3(x - 0.13, y + 0.27, z - 0.93, 0.07) + g3(x + 0.13, y + 0.27, z - 0.93, 0.07)); // aletas
    }
    d += 0.035 * g3(x / 1.7, y + 0.43, z - 0.95, 0.11);   // labio superior
    d -= 0.025 * g3(x / 2.0, y + 0.495, z - 0.97, 0.045);  // comisura
    d += 0.03 * g3(x / 1.5, y + 0.57, z - 0.95, 0.09);    // labio inferior
    d += 0.07 * g3(x * 1.2, y + 0.82, z - 0.72, 0.22);    // barbilla
    d -= 0.035 * (g3(x - 0.86, y - 0.25, z - 0.3, 0.25) + g3(x + 0.86, y - 0.25, z - 0.3, 0.25)); // sienes
    d += o.jowl * (g3(x - 0.55, y + 0.6, z - 0.55, 0.28) + g3(x + 0.55, y + 0.6, z - 0.55, 0.28)); // papada
    let r = 1 + d;
    if (y < 0) { const k = Math.min(1, -y); x *= 1 - (0.2 - o.jowl) * Math.pow(k, 1.5); }
    p.setXYZ(i, x * r * 0.088, y * r * 0.118, z * r * 0.102);
  }
  g.computeVertexNormals(); return g;
}
function irisTex(c1, c2) {
  const cv = document.createElement('canvas'); cv.width = 512; cv.height = 256; const g = cv.getContext('2d');
  g.fillStyle = '#f3eee6'; g.fillRect(0, 0, 512, 256);
  const gr = g.createRadialGradient(128, 128, 0, 128, 128, 46); gr.addColorStop(0, c2); gr.addColorStop(0.7, c1); gr.addColorStop(1, '#1a1410');
  g.fillStyle = gr; g.beginPath(); g.ellipse(128, 128, 44, 44, 0, 0, 7); g.fill();
  g.strokeStyle = 'rgba(0,0,0,0.25)'; for (let i = 0; i < 60; i++) { const a = i / 60 * 6.28; g.beginPath(); g.moveTo(128 + Math.cos(a) * 14, 128 + Math.sin(a) * 14); g.lineTo(128 + Math.cos(a) * 42, 128 + Math.sin(a) * 42); g.stroke(); }
  g.fillStyle = '#080605'; g.beginPath(); g.ellipse(128, 128, 15, 15, 0, 0, 7); g.fill();
  g.strokeStyle = 'rgba(190,80,70,0.25)'; for (let i = 0; i < 14; i++) { g.beginPath(); const y = 40 + i * 13; g.moveTo(240 + i * 9, y); g.bezierCurveTo(200, y + 10, 190, y - 6, 180, y + 4); g.stroke(); }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
// pelos (cejas, bigote, pelo) como hebras instanciadas
function strands(parent, n, place, mat, r = 0.0011, len = 0.016) {
  const geo = new THREE.CapsuleGeometry(r, len, 2, 4); geo.translate(0, len / 2, 0);
  const im = new THREE.InstancedMesh(geo, mat, n); im.castShadow = false; im.receiveShadow = true;
  const R = rng(n * 7 + 3);
  for (let i = 0; i < n; i++) { const { pos, dir, s } = place(R, i); _q.setFromUnitVectors(V(0, 1, 0), dir.normalize()); _m.compose(pos, _q, _s.set(1, s, 1)); im.setMatrixAt(i, _m); }
  parent.add(im); return im;
}
const UP = V(0, -1, 0);
function makeLimb(parent, pos, a, b, rA, rB, matA, matB, taper = 0.85) {
  const root = grp(parent, pos); const upper = grp(root);
  mesh(new THREE.CylinderGeometry(rA * taper, rA, a, 18), matA, upper, [0, -a / 2, 0]);
  mesh(new THREE.SphereGeometry(rA, 18, 12), matA, upper, [0, 0, 0]);
  const lower = grp(upper, [0, -a, 0]);
  mesh(new THREE.SphereGeometry(rA * taper, 16, 12), matA, lower, [0, 0, 0]);
  mesh(new THREE.CylinderGeometry(rB * taper, rB, b, 18), matB || matA, lower, [0, -b / 2, 0]);
  const end = grp(lower, [0, -b, 0]);
  return { root, upper, lower, end, a, b };
}
const _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _qi = new THREE.Quaternion();
function solveIK(L, target, pole) {
  const S = L.root.position; const d0 = _v1.copy(target).sub(S); let d = d0.length(); const max = (L.a + L.b) * 0.999;
  if (d > max) { d0.multiplyScalar(max / d); d = max; }
  const u = d0.clone().normalize(); const x = (L.a * L.a - L.b * L.b + d * d) / (2 * d); const h = Math.sqrt(Math.max(0, L.a * L.a - x * x));
  const p = _v2.copy(pole).addScaledVector(u, -pole.dot(u)).normalize(); const elbow = _v3.copy(u).multiplyScalar(x).addScaledVector(p, h);
  L.upper.quaternion.setFromUnitVectors(UP, elbow.clone().normalize());
  const fore = d0.clone().sub(elbow).normalize(); _qi.copy(L.upper.quaternion).invert(); fore.applyQuaternion(_qi); L.lower.quaternion.setFromUnitVectors(UP, fore);
}
function makeHand(parent, skin, side) {
  const h = grp(parent); const fingers = [];
  mesh(new RoundedBoxGeometry(0.078, 0.09, 0.028, 3, 0.012), skin, h, [0, -0.05, 0]);
  const lens = [[0.036, 0.024, 0.019], [0.041, 0.027, 0.02], [0.039, 0.025, 0.019], [0.03, 0.02, 0.016]];
  for (let i = 0; i < 4; i++) {
    let parentSeg = grp(h, [(-0.027 + i * 0.018) * side, -0.093, 0.002]); const segs = [parentSeg];
    const r = 0.0085 - i * 0.0004;
    for (let j = 0; j < 3; j++) { const L = lens[i][j]; mesh(new THREE.CapsuleGeometry(r * (1 - j * 0.08), L - r, 3, 8), skin, parentSeg, [0, -L / 2, 0]); if (j < 2) { const nx = grp(parentSeg, [0, -L, 0]); segs.push(nx); parentSeg = nx; } }
    fingers.push(segs);
  }
  const th0 = grp(h, [0.038 * side, -0.035, 0.012]); th0.rotation.set(0.5, 0, -0.75 * side);
  mesh(new THREE.CapsuleGeometry(0.01, 0.025, 3, 8), skin, th0, [0, -0.02, 0]);
  const th1 = grp(th0, [0, -0.035, 0]); mesh(new THREE.CapsuleGeometry(0.0095, 0.018, 3, 8), skin, th1, [0, -0.016, 0]);
  return { h, fingers, th0, th1, side };
}
function curlHand(H, k) { for (const segs of H.fingers) segs.forEach((s, j) => { s.rotation.x = k * (j === 0 ? 0.9 : 1.1); }); H.th1.rotation.x = k * 0.6; H.th0.rotation.z = -(0.75 - k * 0.3) * H.side; }
function makePerson(o) {
  const P = { o };
  P.root = grp(scene); P.pelvis = grp(P.root, [0, 0.94, 0]);
  const pT = tex(o.trouserTex, 2, 3);
  const legMat = pbr({ map: pT.map, normalMap: pT.normalMap, roughness: 0.9, color: o.trouserTint || '#ffffff' });
  const lT = tex(LEATHER, 1, 1);
  const bootMat = pbr({ map: lT.map, normalMap: lT.normalMap, roughness: 0.55, color: o.boots || '#ffffff' });
  P.legL = makeLimb(P.pelvis, [0.1, 0, 0], 0.45, 0.44, 0.078, 0.062, legMat, null, 0.82);
  P.legR = makeLimb(P.pelvis, [-0.1, 0, 0], 0.45, 0.44, 0.078, 0.062, legMat, null, 0.82);
  for (const L of [P.legL, P.legR]) {
    mesh(new THREE.CylinderGeometry(0.068, 0.072, 0.05, 18), legMat, L.lower, [0, -0.4, 0]);
    const boot = grp(L.end, [0, 0, 0]);
    mesh(new THREE.CylinderGeometry(0.052, 0.056, 0.1, 16), bootMat, boot, [0, -0.02, 0]);
    mesh(new RoundedBoxGeometry(0.1, 0.075, 0.26, 3, 0.03), bootMat, boot, [0, -0.06, 0.05]);
    mesh(new RoundedBoxGeometry(0.105, 0.02, 0.27, 2, 0.008), pbr({ color: '#1e1610', roughness: 0.9 }), boot, [0, -0.1, 0.05]);
  }
  mesh(new THREE.SphereGeometry(0.17, 24, 16), legMat, P.pelvis, [0, 0.02, 0], { scale: [1.05, 0.6, 0.82] });
  P.torso = grp(P.pelvis, [0, 0.02, 0]);
  const sT = o.shirtTex ? tex(o.shirtTex, 3, 2) : null;
  const shirt = pbr({ map: sT?.map, normalMap: sT?.normalMap, roughness: 0.92, color: o.shirtCol || '#ffffff', ...(o.sheen ? {} : {}) });
  const bw = o.belly ? 1 : 0.84;
  const prof = [[0.001, -0.03], [0.165, -0.025], [0.2 * bw + 0.01, 0.05], [0.235 * bw, 0.16], [0.235 * bw, 0.28], [0.215, 0.39], [0.205, 0.47], [0.17, 0.54], [0.075, 0.585], [0.001, 0.59]];
  const rAt = (y) => { for (let i = 0; i < prof.length - 1; i++) if (y <= prof[i + 1][1]) return lerp(prof[i][0], prof[i + 1][0], (y - prof[i][1]) / (prof[i + 1][1] - prof[i][1])); return 0; };
  const surf = (ang, y, out = 0.004) => { const r = rAt(y) + out; return [Math.sin(ang) * r * 1.0, y, Math.cos(ang) * r * 0.8]; };
  mesh(new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 40), shirt, P.torso, [0, 0, 0], { scale: [1, 1, 0.8] });
  for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.07, 18, 12), shirt, P.torso, [s * 0.2, 0.49, 0], { scale: [1, 0.85, 1] }); // hombros
  mesh(new THREE.TorusGeometry(rAt(0.0) + 0.006, 0.02, 10, 40), pbr({ color: '#3b2416', roughness: 0.5 }), P.torso, [0, 0.0, 0], { rot: [Math.PI / 2, 0, 0], scale: [1, 0.8, 1] });
  mesh(new RoundedBoxGeometry(0.06, 0.045, 0.012, 2, 0.004), pbr({ color: '#b89656', metalness: 0.8, roughness: 0.3 }), P.torso, [0, 0, (rAt(0) + 0.02) * 0.8]);
  if (o.buttons) {
    const bm = pbr({ color: o.buttons, roughness: 0.3 });
    for (const y of [0.1, 0.2, 0.3, 0.4, 0.5]) mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.004, 12), bm, P.torso, surf(0, y, 0.002), { rot: [Math.PI / 2 - 0.15, 0, 0], cast: false });
    for (const s of [-1, 1]) { const pk = surf(s * 0.45, 0.41, 0.003); mesh(new RoundedBoxGeometry(0.075, 0.08, 0.006, 2, 0.003), shirt, P.torso, pk, { rot: [-0.12, s * 0.45, 0] }); const fl = surf(s * 0.45, 0.445, 0.007); mesh(new RoundedBoxGeometry(0.078, 0.025, 0.006, 2, 0.003), shirt, P.torso, fl, { rot: [-0.1, s * 0.45, 0] }); }
    for (const s of [-1, 1]) mesh(new RoundedBoxGeometry(0.075, 0.008, 0.06, 2, 0.003), shirt, P.torso, [s * 0.045, 0.575, 0.085], { rot: [0.95, s * 0.4, s * 0.45] });
  }
  if (o.jacket) {
    const w = pbr({ color: '#efece4', roughness: 0.8 });
    mesh(new THREE.BoxGeometry(0.1, 0.22, 0.01), w, P.torso, [0, 0.47, 0.168], { rot: [-0.32, 0, 0] });
    mesh(new RoundedBoxGeometry(0.035, 0.24, 0.008, 2, 0.003), pbr({ color: o.tie, roughness: 0.5 }), P.torso, [0, 0.44, 0.176], { rot: [-0.3, 0, 0] });
    for (const s of [-1, 1]) mesh(new RoundedBoxGeometry(0.055, 0.26, 0.012, 2, 0.004), shirt, P.torso, [s * 0.072, 0.43, 0.172], { rot: [-0.3, 0, s * 0.32] });
    for (const y of [0.16, 0.27]) mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.005, 12), pbr({ color: '#151515', roughness: 0.3 }), P.torso, surf(0, y, 0.002), { rot: [Math.PI / 2, 0, 0], cast: false });
    mesh(new THREE.CylinderGeometry(0.062, 0.072, 0.045, 20, 1, true), w, P.torso, [0, 0.59, -0.005]);
  }
  const skT = o.skinTex; const skin = new THREE.MeshPhysicalMaterial({ map: skT.map, normalMap: skT.normalMap, normalScale: new THREE.Vector2(0.35, 0.35), roughness: 0.55, sheen: 0.5, sheenColor: new THREE.Color('#d0604a'), sheenRoughness: 0.6 });
  P.skin = skin;
  const sleeve = o.sleeveTex ? pbr({ ...tex(o.sleeveTex, 2, 2), roughness: 0.9 }) : shirt;
  const fore = o.rolled ? skin : sleeve;
  P.armL = makeLimb(P.torso, [0.21, 0.49, 0], 0.29, 0.26, 0.05, 0.04, sleeve, fore, 0.85);
  P.armR = makeLimb(P.torso, [-0.21, 0.49, 0], 0.29, 0.26, 0.05, 0.04, sleeve, fore, 0.85);
  for (const L of [P.armL, P.armR]) {
    if (o.rolled) { mesh(new THREE.TorusGeometry(0.044, 0.016, 10, 20), shirt, L.lower, [0, -0.05, 0], { rot: [Math.PI / 2, 0, 0] }); mesh(new THREE.CylinderGeometry(0.046, 0.044, 0.05, 18), shirt, L.lower, [0, -0.02, 0]); }
    else mesh(new THREE.CylinderGeometry(0.037, 0.038, 0.025, 16), pbr({ color: '#efece4' }), L.lower, [0, -0.245, 0]);
  }
  P.handL = makeHand(P.armL.end, skin, 1); P.handR = makeHand(P.armR.end, skin, -1);
  // cuello y cabeza
  P.neck = grp(P.torso, [0, 0.57, 0]);
  mesh(new THREE.CylinderGeometry(0.05, 0.058, 0.12, 18), skin, P.neck, [0, 0.04, 0.0]);
  P.head = grp(P.neck, [0, 0.16, 0.015]);
  mesh(headGeometry({ nose: o.nose ?? 0.24, jowl: o.jowl ?? 0.0 }), skin, P.head, [0, 0, 0]);
  for (const s of [-1, 1]) { // orejas
    const ear = grp(P.head, [s * 0.088, 0.0, -0.005]); ear.rotation.set(0, s * 0.35, 0);
    mesh(new THREE.SphereGeometry(0.03, 18, 12), skin, ear, [s * 0.006, 0, 0], { scale: [0.35, 1, 0.7] });
    mesh(new THREE.TorusGeometry(0.019, 0.005, 8, 18, 4.4), skin, ear, [s * 0.012, 0.004, 0], { rot: [0, s * Math.PI / 2, -1.2] });
  }
  // ojos
  P.eyes = [];
  const eyeMat = new THREE.MeshPhysicalMaterial({ map: irisTex(o.iris1, o.iris2), roughness: 0.15, clearcoat: 1, clearcoatRoughness: 0.05 });
  for (const s of [-1, 1]) {
    const e = grp(P.head, [s * 0.0318, 0.0155, 0.07]);
    const ball = mesh(new THREE.SphereGeometry(0.0118, 32, 20), eyeMat, e, [0, 0, 0], { cast: false });
    const lid = mesh(new THREE.SphereGeometry(0.0128, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), skin, e, [0, 0, 0], { cast: false });
    const low = mesh(new THREE.SphereGeometry(0.0127, 24, 8, 0, Math.PI * 2, Math.PI * 0.72, Math.PI * 0.28), skin, e, [0, 0, 0], { cast: false });
    const browG = grp(P.head, [s * 0.034, 0.038, 0.085]);
    const browMat = pbr({ color: o.brow, roughness: 0.8 });
    strands(browG, o.browN || 90, (R) => { const u = R() - 0.5; return { pos: V(u * 0.036, (R() - 0.5) * 0.006 - u * u * 0.02, (R() - 0.5) * 0.004 - Math.abs(u) * 0.012), dir: V(s * (0.6 + R() * 0.6) * (u * s > 0 ? 1 : 0.5), 0.5 + R() * 0.3, 0.6), s: 0.4 + R() * 0.6 }; }, browMat, 0.0009, 0.008);
    P.eyes.push({ e, ball, lid, low, brow: browG, s });
  }
  // boca: labios que se rehacen cada fotograma
  P.mouth = grp(P.head, [0, -0.057, 0.1]);
  P.lipMat = pbr({ color: o.lip || '#9a5a4c', roughness: 0.45 });
  P.mouthIn = mesh(new THREE.SphereGeometry(0.02, 16, 10), pbr({ color: '#2a0f0c', roughness: 0.9 }), P.mouth, [0, 0, -0.008], { scale: [1, 0.3, 0.5], cast: false });
  P.teeth = mesh(new RoundedBoxGeometry(0.026, 0.007, 0.008, 2, 0.002), pbr({ color: '#efe8da', roughness: 0.3 }), P.mouth, [0, 0.003, -0.003], { cast: false });
  P.lipU = null; P.lipL = null;
  if (o.moustache) {
    const mm = pbr({ color: o.moustache, roughness: 0.75 });
    strands(P.head, 900, (R) => { const u = R() * 2 - 1; const x = u * 0.034; return { pos: V(x, -0.041 - Math.abs(u) * 0.008 + (R() - 0.5) * 0.006, 0.106 - Math.abs(u) * 0.022 + R() * 0.004), dir: V(u * 0.6, -1, 0.35 + R() * 0.2), s: 0.7 + R() * 0.6 }; }, mm, 0.0012, 0.013);
  }
  if (o.stubble) { const sm = pbr({ color: o.stubble, roughness: 0.9 }); strands(P.head, 1500, (R) => { const a = (R() - 0.5) * 2.2, y = -0.06 - R() * 0.05; return { pos: V(Math.sin(a) * 0.078 * (1 - (-y - 0.06) * 2), y, Math.cos(a) * 0.088 * (1 - (-y - 0.06) * 2)), dir: V(Math.sin(a), -0.4, Math.cos(a)), s: 0.25 }; }, sm, 0.0007, 0.003); }
  if (o.cap) {
    const hairMat = pbr({ color: o.hair, roughness: 0.8 });
    strands(P.head, 2600, (R) => { const a = Math.PI * 0.3 + R() * Math.PI * 1.4, y = -0.03 + R() * 0.06; const rr = 0.1 - Math.max(0, -y) * 0.15; return { pos: V(Math.sin(a + Math.PI) * 0.09 * (1 + R() * 0.03), y, Math.cos(a + Math.PI) * rr - 0.01), dir: V(Math.sin(a + Math.PI) * 0.3, -1, Math.cos(a + Math.PI) * 0.3), s: 0.8 + R() * 0.6 }; }, hairMat, 0.0012, 0.02);
    const cT = tex(CAPTX, 2, 2); const capMat = pbr({ map: cT.map, normalMap: cT.normalMap, roughness: 0.85 });
    mesh(new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2), capMat, P.head, [0, 0.035, -0.008], { scale: [0.097, 0.095, 0.112] });
    mesh(new THREE.TorusGeometry(1, 0.06, 8, 48), capMat, P.head, [0, 0.036, -0.008], { rot: [Math.PI / 2, 0, 0], scale: [0.097, 0.112, 0.1] });
    const visor = new THREE.CylinderGeometry(0.11, 0.11, 0.006, 32, 1, false, -1.0, 2.0); const vp = visor.attributes.position;
    for (let i = 0; i < vp.count; i++) { const x = vp.getX(i), z = vp.getZ(i); vp.setY(i, vp.getY(i) - x * x * 3.5); vp.setZ(i, z * 1.25); }
    visor.computeVertexNormals();
    mesh(visor, capMat, P.head, [0, 0.04, 0.012], { rot: [0.16, 0, 0] });
    mesh(new THREE.SphereGeometry(0.008, 10, 8), capMat, P.head, [0, 0.13, -0.008]);
    mesh(new RoundedBoxGeometry(0.04, 0.022, 0.004, 2, 0.002), pbr({ color: '#d4a84a', roughness: 0.6 }), P.head, [0, 0.085, 0.098], { rot: [-0.55, 0, 0], cast: false });
  } else if (o.hair) {
    const hairMat = pbr({ color: o.hair, roughness: 0.55 });
    mesh(new THREE.SphereGeometry(1, 40, 20, 0, Math.PI * 2, 0, Math.PI * 0.55), hairMat, P.head, [0, 0.012, -0.008], { scale: [0.094, 0.115, 0.108], rot: [-0.25, 0, 0] });
    strands(P.head, 2200, (R) => { const a = R() * 6.28, el = R() * 1.2; return { pos: V(Math.sin(a) * Math.cos(el) * 0.095, 0.02 + Math.sin(el) * 0.105, Math.cos(a) * Math.cos(el) * 0.1 - 0.01), dir: V(Math.sin(a) * 0.4 + 0.5, 0.4, Math.cos(a) * 0.4), s: 0.8 }; }, hairMat, 0.0016, 0.022);
  }
  if (o.glasses) {
    const gm = pbr({ color: '#1a1a1a', roughness: 0.3, metalness: 0.3 });
    for (const s of [-1, 1]) {
      mesh(new THREE.TorusGeometry(0.019, 0.0022, 8, 28), gm, P.head, [s * 0.032, 0.016, 0.097], { cast: false, scale: [1.1, 0.85, 1] });
      mesh(new THREE.CylinderGeometry(0.0016, 0.0016, 0.1, 6), gm, P.head, [s * 0.086, 0.02, 0.05], { rot: [Math.PI / 2, 0, 0], cast: false });
      mesh(new THREE.CircleGeometry(0.019, 24), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: 0.12, roughness: 0, clearcoat: 1 }), P.head, [s * 0.032, 0.016, 0.0975], { cast: false, scale: [1.1, 0.85, 1] });
    }
    mesh(new THREE.CylinderGeometry(0.0018, 0.0018, 0.022, 6), gm, P.head, [0, 0.02, 0.1], { rot: [0, 0, Math.PI / 2], cast: false });
  }
  return P;
}
const antonio = makePerson({
  skinTex: SKIN_A, trouserTex: TROUSER, shirtTex: FLANNEL, boots: '#ffffff', belly: true, rolled: true, buttons: '#e8dfc8',
  brow: '#d9d4ca', browN: 120, moustache: '#d8d3c8', cap: true, hair: '#b9b4aa', nose: 0.3, jowl: 0.05, iris1: '#4e6a3a', iris2: '#8a9a5a', lip: '#9a5c4e',
});
const comercial = makePerson({
  skinTex: SKIN_C, trouserTex: SUIT, shirtTex: SUIT, sleeveTex: SUIT, jacket: true, tie: '#b8862c', boots: '#3a3a3a',
  brow: '#2e2118', hair: '#2e2118', glasses: true, nose: 0.2, jowl: 0, iris1: '#5a3a22', iris2: '#8a6a42', lip: '#a8645a',
});
// móvil con pantalla sin texto
function screenTex(kind) {
  const cv = document.createElement('canvas'); cv.width = 240; cv.height = 480; const g = cv.getContext('2d');
  const rr = (x, y, w, h, r, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
  if (kind === 'call') {
    const gr = g.createLinearGradient(0, 0, 0, 480); gr.addColorStop(0, '#2f5a3a'); gr.addColorStop(1, '#122719'); g.fillStyle = gr; g.fillRect(0, 0, 240, 480);
    g.fillStyle = '#c9d8c2'; g.beginPath(); g.arc(120, 140, 50, 0, 7); g.fill(); g.fillStyle = '#8fa88a'; g.beginPath(); g.arc(120, 125, 19, 0, 7); g.fill(); g.beginPath(); g.ellipse(120, 175, 32, 20, 0, Math.PI, 0); g.fill();
    rr(60, 220, 120, 12, 6, '#e8efe4'); rr(82, 244, 76, 9, 4, '#9db59a');
    g.fillStyle = '#d64a3a'; g.beginPath(); g.arc(120, 400, 30, 0, 7); g.fill(); g.fillStyle = '#fff'; g.fillRect(105, 396, 30, 8);
  } else {
    g.fillStyle = '#ece5d8'; g.fillRect(0, 0, 240, 480); rr(0, 0, 240, 70, 0, '#2f5a3a');
    g.fillStyle = '#c9d8c2'; g.beginPath(); g.arc(40, 40, 19, 0, 7); g.fill(); rr(70, 27, 90, 10, 4, '#e8efe4'); rr(70, 45, 54, 8, 4, '#9db59a');
    rr(72, 110, 150, 64, 14, '#d4ecc4'); rr(86, 128, 112, 9, 4, '#7c8f74'); rr(86, 148, 72, 9, 4, '#7c8f74');
    g.strokeStyle = '#9aa0a0'; g.lineWidth = 4; g.beginPath(); g.moveTo(186, 160); g.lineTo(193, 167); g.lineTo(206, 152); g.stroke();
    rr(16, 420, 208, 40, 20, '#ffffff');
  }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const TEX = { call: screenTex('call'), chat: screenTex('chat') };
const phone = grp(antonio.handR.h, [0, -0.06, 0.022]);
mesh(new RoundedBoxGeometry(0.074, 0.152, 0.009, 3, 0.006), pbr({ color: '#15181a', roughness: 0.25, metalness: 0.5 }), phone, [0, 0, 0]);
const screenMat = new THREE.MeshBasicMaterial({ map: TEX.chat });
mesh(new THREE.PlaneGeometry(0.067, 0.142), screenMat, phone, [0, 0, 0.0048], { cast: false });
const folder = grp(comercial.handL.h, [0, -0.08, 0.025]);
mesh(new RoundedBoxGeometry(0.025, 0.31, 0.23, 2, 0.006), pbr({ color: '#d9a640', roughness: 0.55 }), folder, [0, 0, 0]);

// ---------- pose ----------
function setFace(P, f, t) {
  const ph = (t + (P === antonio ? 0 : 1.3)) % 2.9; const blink = ph < 0.13 ? Math.sin((ph / 0.13) * Math.PI) : 0;
  const l0 = f.lids ?? 0.2; const lids = clamp(l0 + blink * (1 - l0));
  const sur = f.surprise ?? 0, sad = f.sad ?? 0, smile = f.smile ?? 0;
  for (const E of P.eyes) {
    E.ball.rotation.set(-(f.gy ?? 0) * 0.35, (f.gx ?? 0) * 0.45, 0);
    E.lid.rotation.set(lerp(-1.25, 1.6, lids * (1 - sur * 0.7)), 0, -E.s * sad * 0.25);
    E.low.rotation.x = -Math.max(0, smile) * 0.4;
    E.brow.position.y = 0.038 + sur * 0.008 + sad * 0.002 - (f.frown ?? 0) * 0.004;
    E.brow.rotation.z = E.s * (-sad * 0.4 + (f.frown ?? 0) * 0.3);
  }
  const open = clamp((f.open ?? 0) + sur * 0.7);
  const w = 0.022 * (1 + Math.max(0, smile) * 0.15 - sur * 0.25), lift = smile * 0.005;
  const mk = (up) => {
    const pts = []; for (let i = 0; i <= 10; i++) { const u = i / 10 * 2 - 1; const bow = (1 - u * u); const y = (up ? 1 : -1) * open * 0.008 * bow + lift * u * u - (up ? 0 : 0.0005); pts.push(V(u * w, y + (up ? 0.0015 : -0.0015) * bow, (1 - u * u) * 0.006)); }
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 20, up ? 0.0032 : 0.0038, 6, false);
  };
  if (P.lipU) { P.mouth.remove(P.lipU); P.lipU.geometry.dispose(); P.mouth.remove(P.lipL); P.lipL.geometry.dispose(); }
  P.lipU = mesh(mk(true), P.lipMat, P.mouth, [0, 0, 0], { cast: false }); P.lipL = mesh(mk(false), P.lipMat, P.mouth, [0, 0, 0], { cast: false });
  P.mouthIn.scale.set(w / 0.02, 0.05 + open * 0.45, 0.5); P.teeth.visible = open > 0.15; P.teeth.position.y = open * 0.004;
}
function walkFeet(phase, stride) { const s = Math.sin(phase), c = Math.cos(phase); return { L: V(0.11, -0.86 + Math.max(0, c) * 0.08, s * stride), R: V(-0.11, -0.86 + Math.max(0, -c) * 0.08, -s * stride) }; }
const _w = new THREE.Vector3(), _hw = new THREE.Vector3();
function pose(P, p, t) {
  P.root.visible = true; P.root.position.set(...p.pos); P.root.rotation.y = p.rotY ?? 0;
  const breathe = Math.sin(t * 1.9 + (P === antonio ? 0 : 1)) * 0.008;
  const bob = p.walk ? Math.abs(Math.sin(p.walkPh)) * 0.025 : 0; const crouch = p.crouch ?? 0;
  P.pelvis.position.set(p.sway ?? 0, 0.94 + bob - (p.slump ?? 0) * 0.025 - crouch * 0.28, 0);
  P.pelvis.rotation.z = -(p.sway ?? 0) * 0.6;
  P.torso.rotation.set((p.lean ?? 0) + (p.slump ?? 0) * 0.16, p.twist ?? 0, (p.sway ?? 0) * 0.9);
  P.torso.scale.set(1, 1 + breathe + (p.sigh ?? 0) * 0.04, 1 + breathe);
  P.neck.rotation.set((p.headPitch ?? 0) + (p.slump ?? 0) * 0.22, p.headYaw ?? 0, p.headRoll ?? 0);
  const feet = p.walk ? walkFeet(p.walkPh, 0.22) : { L: V(0.12 - (p.sway ?? 0), -0.86 + crouch * 0.28, 0.02 + crouch * 0.1), R: V(-0.12 - (p.sway ?? 0), -0.86 + crouch * 0.28, -0.04 - crouch * 0.1) };
  solveIK(P.legL, feet.L, V(0, 0, 1)); solveIK(P.legR, feet.R, V(0, 0, 1));
  P.root.updateMatrixWorld(true);
  const toTorso = (v) => (p.world ? P.torso.worldToLocal(_w.copy(v)).clone() : v);
  const swing = p.walk ? Math.sin(p.walkPh) * 0.16 : 0;
  const restL = V(0.27, 0.0, 0.06 + swing), restR = V(-0.27, 0.0, 0.06 - swing);
  solveIK(P.armL, p.handL ? toTorso(p.handL) : restL, p.poleL ?? V(0.5, -0.3, -1));
  solveIK(P.armR, p.handR ? toTorso(p.handR) : restR, p.poleR ?? V(-0.5, -0.3, -1));
  P.handL.h.rotation.set(...(p.handRotL ?? [0, 0, 0])); P.handR.h.rotation.set(...(p.handRotR ?? [0, 0, 0]));
  curlHand(P.handL, p.curlL ?? 0.35); curlHand(P.handR, p.curlR ?? 0.35);
  setFace(P, p.face ?? {}, t);
  P.root.updateMatrixWorld(true);
  if (P === antonio) {
    phone.visible = p.phone !== false; screenMat.map = TEX[p.screen ?? 'chat'];
    P.head.getWorldPosition(_hw); if (p.phoneAim) _hw.add(p.phoneAim); phone.lookAt(_hw); phone.updateMatrixWorld(true);
  }
}
const headWorld = (P) => { P.head.getWorldPosition(_hw); return _hw.clone(); };
const H_LOOK = V(-0.05, 0.36, 0.33);
const H_EAR = V(-0.12, 0.72, 0.045);
const H_HIP_L = V(0.235, 0.08, 0.0), H_HIP_R = V(-0.235, 0.08, 0.0);
const REST_R = V(-0.27, 0.0, 0.08);

const clay = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.82, metalness: 0, ...o });
const flat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, metalness: 0, ...o });
const plT = tex(PLASTER, 3, 2), wdT = tex(WOOD, 2, 2);
// ---------- oficina (plano E) ----------
const office = grp(scene, [100, 0, 0]);
const wallMat = pbr({ map: plT.map, normalMap: plT.normalMap });
mesh(new THREE.PlaneGeometry(8, 5), wallMat, office, [0, 2.5, -1.2], { cast: false });
mesh(new THREE.PlaneGeometry(8, 8), pbr({ map: wdT.map, normalMap: wdT.normalMap, color: '#9a7a5e', roughness: 0.7 }), office, [0, 0, 0], { rot: [-Math.PI / 2, 0, 0], cast: false });
mesh(new THREE.PlaneGeometry(5, 5), wallMat, office, [-2.2, 2.5, 0], { rot: [0, Math.PI / 2, 0], cast: false });
// ventana
const win = grp(office, [0.9, 1.75, -1.19]);
mesh(new THREE.PlaneGeometry(1.0, 1.1), new THREE.MeshBasicMaterial({ color: 0xcfe6f0 }), win, [0, 0, 0], { cast: false });
const frameMat = clay('#f4efe2');
for (const [x, y, w, h] of [[0, 0.57, 1.1, 0.06], [0, -0.57, 1.1, 0.06], [0.53, 0, 0.06, 1.2], [-0.53, 0, 0.06, 1.2], [0, 0, 0.04, 1.1], [0, 0, 1.0, 0.04]]) mesh(new THREE.BoxGeometry(w, h, 0.05), frameMat, win, [x, y, 0.02]);
// reloj de pared
const clock = grp(office, [-0.75, 2.05, -1.17]);
mesh(new THREE.CylinderGeometry(0.2, 0.2, 0.04, 28), clay('#fbf8ef'), clock, [0, 0, 0], { rot: [Math.PI / 2, 0, 0] });
mesh(new THREE.TorusGeometry(0.2, 0.02, 8, 28), clay('#3b3b3b'), clock, [0, 0, 0.01]);
const hourH = grp(clock, [0, 0, 0.03]); mesh(new THREE.BoxGeometry(0.022, 0.1, 0.01), clay('#222'), hourH, [0, 0.05, 0]);
const minH = grp(clock, [0, 0, 0.035]); mesh(new THREE.BoxGeometry(0.014, 0.16, 0.01), clay('#222'), minH, [0, 0.08, 0]);
// mesa
const deskMat = pbr({ map: wdT.map, normalMap: wdT.normalMap, roughness: 0.6 });
mesh(new THREE.BoxGeometry(2.2, 0.07, 1.0), deskMat, office, [0, 0.76, -0.55]);
for (const [x, z] of [[-1, -0.1], [1, -0.1], [-1, -1], [1, -1]]) mesh(new THREE.BoxGeometry(0.07, 0.76, 0.07), deskMat, office, [x, 0.38, z]);
// teléfono de mesa
const deskPhoneMat = clay('#2f4a3a', { roughness: 0.55 });
const dphone = grp(office, [-0.25, 0.795, -0.5]);
mesh(new THREE.BoxGeometry(0.34, 0.09, 0.26), deskPhoneMat, dphone, [0, 0.045, 0], { rot: [0.12, 0, 0] });
const handset = mesh(new THREE.CapsuleGeometry(0.045, 0.26, 6, 12), deskPhoneMat, dphone, [0, 0.13, -0.02], { rot: [0, 0, Math.PI / 2] });
for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) mesh(new THREE.CylinderGeometry(0.018, 0.018, 0.012, 10), clay('#e9e4d6'), dphone, [-0.06 + i * 0.05, 0.1 - j * 0.012, 0.03 + j * 0.04], { rot: [0.12, 0, 0], cast: false });
// cable en espiral
const coil = new THREE.Group(); dphone.add(coil);
for (let i = 0; i < 10; i++) mesh(new THREE.TorusGeometry(0.018, 0.005, 6, 12), deskPhoneMat, coil, [0.2 + i * 0.022, 0.04, 0.05], { rot: [0, Math.PI / 2, 0], cast: false });
// presupuesto (sin texto legible)
const paperCv = document.createElement('canvas'); paperCv.width = 256; paperCv.height = 340;
const pg = paperCv.getContext('2d');
pg.fillStyle = '#ffffff'; pg.fillRect(0, 0, 256, 340);
pg.fillStyle = '#2f4a3a'; pg.fillRect(20, 22, 120, 18);
pg.fillStyle = '#9aa0a0'; for (let i = 0; i < 10; i++) pg.fillRect(20, 70 + i * 20, i % 3 === 2 ? 140 : 210, 6);
pg.fillStyle = '#c9a24a'; pg.fillRect(150, 286, 86, 26);
const paperTex = new THREE.CanvasTexture(paperCv); paperTex.colorSpace = THREE.SRGBColorSpace;
const paperMat = new THREE.MeshStandardMaterial({ map: paperTex, roughness: 0.95, color: 0xffffff });
mesh(new THREE.PlaneGeometry(0.3, 0.4), paperMat, office, [0.3, 0.797, -0.38], { rot: [-Math.PI / 2, 0, -0.22], cast: false });
// taza y bolígrafo
mesh(new THREE.CylinderGeometry(0.05, 0.045, 0.11, 16), clay('#c9d6c0'), office, [0.68, 0.85, -0.62]);
mesh(new THREE.TorusGeometry(0.03, 0.01, 6, 12), clay('#c9d6c0'), office, [0.73, 0.85, -0.62]);
mesh(new THREE.CylinderGeometry(0.008, 0.008, 0.16, 8), clay('#1f2f8a'), office, [0.52, 0.805, -0.3], { rot: [Math.PI / 2, 0, 0.9] });
// lámpara
mesh(new THREE.CylinderGeometry(0.08, 0.1, 0.03, 16), clay('#3b3b3b'), office, [-0.75, 0.81, -0.8]);
mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.45, 8), clay('#3b3b3b'), office, [-0.75, 1.03, -0.8]);
mesh(new THREE.ConeGeometry(0.13, 0.16, 18, 1, true), clay('#2f4a3a', { side: THREE.DoubleSide }), office, [-0.7, 1.24, -0.72], { rot: [0.5, 0, 0.4] });
// polvo: motas flotando y polvo posado
const dustGeo = new THREE.SphereGeometry(0.0025, 5, 4);
const ND = 160;
const dustFloat = new THREE.InstancedMesh(dustGeo, new THREE.MeshBasicMaterial({ color: 0xfff0d0, transparent: true, opacity: 0.45, fog: false }), ND);
office.add(dustFloat);
const ND2 = 420;
const dustSet = new THREE.InstancedMesh(new THREE.SphereGeometry(0.0045, 5, 4), clay('#a39b8a', { roughness: 1 }), ND2);
office.add(dustSet);
const dr = rng(77);
const dustA = [], dustB = [];
for (let i = 0; i < ND; i++) dustA.push([(dr() - 0.5) * 1.6, 0.85 + dr() * 1.3, -1 + dr() * 1.2, dr() * 6.28, 0.3 + dr()]);
for (let i = 0; i < ND2; i++) {
  // repartidas sobre teléfono, papel y mesa
  const r = dr(); let x, y, z;
  if (r < 0.35) { x = -0.25 + (dr() - 0.5) * 0.34; z = -0.5 + (dr() - 0.5) * 0.24; y = 0.892 + (z + 0.5) * -0.12; }
  else if (r < 0.65) { x = 0.3 + (dr() - 0.5) * 0.3; z = -0.38 + (dr() - 0.5) * 0.36; y = 0.8; }
  else { x = (dr() - 0.5) * 2; z = -0.55 + (dr() - 0.5) * 0.9; y = 0.797; }
  dustB.push([x, y, z, dr(), 0.6 + dr() * 0.8]);
}
// telaraña
const webPts = [];
const wc = V(-0.6, 1.05, -0.78);
for (let i = 0; i < 7; i++) { const a = -0.3 + i * 0.25; webPts.push(wc.x, wc.y, wc.z, wc.x + Math.cos(a) * 0.35, wc.y - Math.sin(a) * 0.3, wc.z + 0.05); }
for (let r = 1; r <= 3; r++) for (let i = 0; i < 6; i++) { const a = -0.3 + i * 0.25, b = a + 0.25, k = r * 0.1; webPts.push(wc.x + Math.cos(a) * k, wc.y - Math.sin(a) * k, wc.z + 0.015 * r, wc.x + Math.cos(b) * k, wc.y - Math.sin(b) * k, wc.z + 0.015 * r); }
const webGeo = new THREE.BufferGeometry(); webGeo.setAttribute('position', new THREE.Float32BufferAttribute(webPts, 3));
const webMat = new THREE.LineBasicMaterial({ color: 0xf2eee4, transparent: true, opacity: 0 });
office.add(new THREE.LineSegments(webGeo, webMat));
const officeLight = new THREE.PointLight(0xffe2b0, 0, 6, 1.5);
officeLight.position.set(0.9, 2.0, 0.4); office.add(officeLight);
const deskPhoneBase = deskPhoneMat.color.clone(), paperBase = col('#ffffff');
function updateOffice(t, lt, dur) {
  const k = clamp(lt / dur);
  for (let i = 0; i < ND; i++) {
    const [x, y, z, ph, sp] = dustA[i];
    _p.set(x + Math.sin(lt * 0.4 * sp + ph) * 0.08, y + Math.sin(lt * 0.3 + ph) * 0.06 - lt * 0.01 * sp, z + Math.cos(lt * 0.35 * sp + ph) * 0.06);
    _m.compose(_p, _q.identity(), _s.setScalar(1)); dustFloat.setMatrixAt(i, _m);
  }
  dustFloat.instanceMatrix.needsUpdate = true;
  for (let i = 0; i < ND2; i++) {
    const [x, y, z, th, sc] = dustB[i];
    const v = clamp((k * 1.25 - th * 0.9) * 4) * sc;
    _p.set(x, y, z); _m.compose(_p, _q.identity(), _s.set(v * 1.6, v * 0.5, v * 1.6)); dustSet.setMatrixAt(i, _m);
  }
  dustSet.instanceMatrix.needsUpdate = true;
  deskPhoneMat.color.copy(deskPhoneBase).lerp(col('#8f907f'), k * 0.55);
  paperMat.color.copy(paperBase).lerp(col('#d9bf86'), k * 0.75);
  webMat.opacity = ramp(lt, dur * 0.35, dur * 0.85) * 0.85;
  minH.rotation.z = -lt * 9; hourH.rotation.z = -lt * 0.75;
}


// ---------- planos fotográficos (fotos realistas animadas con código) ----------
const photoScene = new THREE.Scene();
const photoCam = new THREE.OrthographicCamera(-W / 2, W / 2, H / 2, -H / 2, -10, 10);
const PHOTO_LOADS = [], PHOTOS = {};
for (const [k, src] of [['P1', F1], ['P2', F2], ['P3', F3]]) {
  const img = new Image(); img.src = src;
  PHOTO_LOADS.push(img.decode().then(() => { const t = new THREE.Texture(img); t.colorSpace = THREE.SRGBColorSpace; t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; t.needsUpdate = true; PHOTOS[k] = t; }));
}
const photoMat = new THREE.ShaderMaterial({
  uniforms: { map: { value: null }, scale: { value: 1 }, center: { value: new THREE.Vector2(0.5, 0.5) }, t: { value: 0 }, warm: { value: 0 }, dim: { value: 0 }, sunPos: { value: new THREE.Vector2(0.1, 0.75) }, sun: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D map; uniform float scale, t, warm, dim, sun; uniform vec2 center, sunPos; varying vec2 vUv;
    float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898,78.233))) * 43758.5453); }
    void main(){
      vec2 uv = center + (vUv - 0.5) / scale;
      vec3 c = texture2D(map, uv).rgb;
      c = mix(c, c * vec3(1.08, 0.98, 0.86), warm);
      float d = distance(vUv * vec2(1.0, 1.7778), sunPos * vec2(1.0, 1.7778));
      c += vec3(1.0, 0.82, 0.55) * sun * 0.35 * exp(-d * d * 6.0);
      vec2 q = vUv - 0.5; c *= 1.0 - dim * 0.35 - 0.28 * dot(q, q) * 2.0;
      c += (h(vUv * vec2(1080.0, 1920.0) + floor(t * 24.0)) - 0.5) * 0.045;
      gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
    }`,
});
mesh(new THREE.PlaneGeometry(W, H), photoMat, photoScene, [0, 0, 0], { cast: false });
const pleaves = new THREE.InstancedMesh(new THREE.PlaneGeometry(26, 12), new THREE.MeshBasicMaterial({ color: 0xc8902e, side: THREE.DoubleSide, transparent: true, opacity: 0.9 }), 26);
photoScene.add(pleaves);
const pleafData = []; { const r = rng(77); for (let i = 0; i < 26; i++) pleafData.push({ x: (r() - 0.5) * W, y: r() * H, sp: 80 + r() * 110, ph: r() * 6.28, s: 0.6 + r() * 1.1, sw: 40 + r() * 60 }); }
function renderPhoto(id, lt, dur, t) {
  const k = smooth(lt / dur), hx = Math.sin(t * 1.3) * 0.002 + Math.sin(t * 2.9) * 0.001, hy = Math.sin(t * 1.7 + 2) * 0.0015;
  const U = photoMat.uniforms; U.map.value = PHOTOS[id.slice(0, 2)]; U.t.value = t; U.warm.value = 0; U.dim.value = 0; U.sun.value = 0;
  pleaves.visible = false;
  if (id === 'P1') { U.scale.value = lerp(1.0, 1.08, k); U.center.value.set(0.52 + hx, lerp(0.5, 0.532, k) + hy); U.sun.value = 0.6; U.sunPos.value.set(0.05, 0.82); }
  if (id === 'P1b') { U.scale.value = lerp(1.32, 1.42, k); U.center.value.set(0.5 + hx, lerp(0.6, 0.61, k) + hy); U.sun.value = 0.5; U.sunPos.value.set(0.05, 0.82); }
  if (id === 'P2') {
    U.scale.value = lerp(1.04, 1.16, k); U.center.value.set(0.5 + hx, lerp(0.52, 0.56, k) + hy); U.warm.value = 0.6; U.dim.value = lerp(0, 0.45, k);
    pleaves.visible = true;
    for (let i = 0; i < pleafData.length; i++) {
      const L = pleafData[i], y = H / 2 - ((L.y + lt * L.sp) % (H + 100)) + 50;
      _p.set(L.x + Math.sin(lt * 1.6 + L.ph) * L.sw, y, 1); _e.set(lt * 2 + L.ph, lt * 3 + L.ph, lt * 1.3); _q.setFromEuler(_e);
      _m.compose(_p, _q, _s.set(L.s, L.s, L.s)); pleaves.setMatrixAt(i, _m);
    }
    pleaves.instanceMatrix.needsUpdate = true;
  }
  if (id === 'P3') { U.scale.value = lerp(1.02, 1.14, k); U.center.value.set(lerp(0.5, 0.55, k) + hx, lerp(0.52, 0.555, k) + hy); U.sun.value = 0.35; U.sunPos.value.set(0.9, 0.85); }
  renderer.toneMapping = THREE.NoToneMapping;
  renderer.render(photoScene, photoCam);
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
}

// ---------- planos ----------

// ---------- planos ----------
const CUTS = [
  ['A1', 0], ['P1', 4.6], ['P1b', 8.8], ['C1', 13.0], ['P2', 15.5],
  ['D1', 18.0], ['P3', 21.3], ['E1', 23.7], ['F', 28.2], ['END', 36],
];
function cutAt(t) {
  for (let i = CUTS.length - 2; i >= 0; i--) if (t >= CUTS[i][1]) return { id: CUTS[i][0], lt: t - CUTS[i][1], dur: CUTS[i + 1][1] - CUTS[i][1] };
  return { id: 'A1', lt: t, dur: 2.5 };
}
const hand = (t, a) => [Math.sin(t * 1.3) * a + Math.sin(t * 2.9 + 1) * a * 0.5, Math.sin(t * 1.7 + 2) * a * 0.6, 0];
function setCam(pos, look, t = 0, shake = 0.004) {
  const h = hand(t, shake);
  camera.position.set(pos[0] + h[0], pos[1] + h[1], pos[2]);
  camera.lookAt(look[0], look[1], look[2]);
}
function camAround(P, dist, yawOff, dy, lookDy, t, side = 0) {
  const h = headWorld(P), a = P.root.rotation.y + yawOff;
  setCam([h.x + Math.sin(a) * dist + side, h.y + dy, h.z + Math.cos(a) * dist], [h.x, h.y + lookDy, h.z], t, 0.003);
}
const talk = (t, a = 1) => (0.25 + 0.75 * Math.abs(Math.sin(t * 11) * Math.sin(t * 4.3 + 1))) * a;
function farmOn(s, az, autumn, key) {
  farm.visible = true; office.visible = false;
  applySky(s, az, V(0, 1, 0), key || (s.el < -2 ? 'night' : s.el < 12 ? 'dawn' : 'day'));
  setAutumn(autumn);
}

function stateA(t) {
  farmOn(mixSky('dawn', 'dawn', 0), 0.5, 0); updateLeaves(t, false);
  comercial.root.visible = false;
  const lower = ramp(t, 2.9, 3.5);
  pose(antonio, {
    pos: [0, 0, 0], rotY: 0.15, screen: 'chat',
    handR: H_LOOK.clone().lerp(REST_R, lower), poleR: V(-0.6, -0.7, -0.4),
    headPitch: lerp(0.36, -0.05, ramp(t, 3.0, 3.6)), headYaw: lerp(0, -0.3, ramp(t, 3.2, 3.9)),
    sigh: Math.sin(clamp((t - 3.4) / 1.1) * Math.PI),
    face: { gx: lerp(0, -0.6, ramp(t, 3.2, 3.8)), gy: lerp(-0.8, 0.1, ramp(t, 3.0, 3.5)), lids: 0.35 + 0.25 * Math.sin(clamp((t - 3.5) / 0.9) * Math.PI), smile: -0.35, sad: lerp(0.35, 0.55, ramp(t, 3, 4)) },
  }, t);
}
const VALVE = V(1.2, 0.66, -0.9);
function stateB(t) {
  farmOn(mixSky('dawn', 'day', 0.65), 0.8, 0); updateLeaves(t, false);
  comercial.root.visible = false;
  if (t < 7.5) {
    const lt = t - 4.6, turn = lt * 1.6;
    valveWheel.rotation.z = turn * 0.5;
    const shake = t > 6.6 && t < 7.4 ? Math.sin((t - 6.6) * 14) * 0.25 * Math.sin(((t - 6.6) / 0.8) * Math.PI) : 0;
    pose(antonio, {
      pos: [1.2, 0, -1.45], rotY: 0.1, phone: false, world: true, crouch: 0.5, lean: 0.3,
      handL: V(VALVE.x + Math.cos(turn) * 0.09, VALVE.y + 0.02, VALVE.z + Math.sin(turn) * 0.05),
      handR: V(VALVE.x - Math.cos(turn) * 0.09, VALVE.y + 0.02, VALVE.z - Math.sin(turn) * 0.05),
      poleL: V(1, -0.6, -0.2), poleR: V(-1, -0.6, -0.2),
      headPitch: lerp(0.3, -0.12, ramp(t, 6.2, 6.6)), headYaw: shake,
      face: { gy: lerp(-0.7, 0.2, ramp(t, 6.2, 6.6)), smile: -0.45, frown: 0.4, lids: 0.25 },
    }, t);
    return;
  }
  valveWheel.rotation.z = 0;
  const look = ramp(t, 7.55, 7.8) * (1 - ramp(t, 8.0, 8.4));
  const ear = ramp(t, 8.0, 8.5) * (1 - ramp(t, 12.15, 12.55));
  const after = ramp(t, 12.4, 12.8);
  const nod = t > 11.1 && t < 12.0 ? Math.sin((t - 11.1) * Math.PI * 3.3) * 0.13 : 0;
  const talking = t > 8.5 && t < 10.5;
  const gest = t > 8.6 && t < 10.4 ? Math.sin(t * 2.6) : 0;
  const gOn = ramp(t, 8.6, 8.9) * (1 - ramp(t, 10.3, 10.7));
  let hr = REST_R.clone().lerp(H_LOOK, look).lerp(H_EAR, ear);
  if (after > 0) hr = hr.lerp(H_LOOK, after);
  pose(antonio, {
    pos: [0, 0, 0], rotY: -0.25, screen: t < 12.3 ? 'call' : 'chat',
    handR: hr, poleR: ear > 0.5 ? V(-0.5, -1, 0.35) : V(-0.6, -0.7, -0.3),
    phoneAim: ear > 0.5 ? V(0, 0, 0) : undefined,
    handL: V(0.33, 0.07, 0.07).lerp(V(0.36, 0.3 + gest * 0.07, 0.32 + gest * 0.05), gOn), poleL: V(0.8, -0.5, -0.3),
    handRotL: [gOn * -0.6, 0, gOn * 0.3],
    sway: Math.sin(t * 0.9) * 0.02,
    headYaw: 0.12 + gest * 0.06, headPitch: -0.04 + nod + after * 0.25, headRoll: ear * -0.12,
    face: {
      smile: lerp(0.35, 1, ramp(t, 10.9, 11.4)), open: talking ? talk(t, 0.85) : 0,
      lids: t > 11.0 && t < 12.2 ? 0.3 : 0.12, gx: after > 0.5 ? 0 : 0.3, gy: after > 0.5 ? -0.7 : 0.1,
    },
  }, t);
}
function stateC(t) {
  comercial.root.visible = false;
  const lt = t - 13;
  let s, look, sadness, scratch = 0, morning;
  if (lt < 2.5) {
    const cyc = 1.25, ci = Math.floor(lt / cyc), cl = (lt - ci * cyc) / cyc;
    if (cl < 0.3) s = mixSky('night', 'night', 0);
    else if (cl < 0.5) s = mixSky('night', 'dawn', smooth((cl - 0.3) / 0.2));
    else s = mixSky('dawn', 'day', smooth((cl - 0.5) / 0.5) * 0.8);
    farmOn(s, -0.6 + cl * 1.4, clamp(lt / 5));
    look = Math.sin(clamp((cl - 0.5) / 0.45) * Math.PI);
    sadness = (ci + cl) / 3.2;
    scratch = ci === 1 ? Math.sin(clamp((cl - 0.45) / 0.5) * Math.PI) : 0;
  } else {
    morning = clamp((lt - 2.5) / 2.5);
    farmOn(mixSky('dawn', 'day', 0.2 + morning * 0.5), 0.1 + morning * 0.4, clamp(lt / 5));
    look = 1 - ramp(lt, 4.3, 4.8);
    sadness = lerp(0.8, 1, morning);
  }
  updateLeaves(t, true);
  const shakeNo = lt > 4.3 ? Math.sin((lt - 4.3) * 9) * 0.18 * Math.sin(clamp((lt - 4.3) / 0.7) * Math.PI) : 0;
  pose(antonio, {
    pos: [0.1, 0, 0.3], rotY: 0.2, screen: 'chat',
    handR: REST_R.clone().lerp(H_LOOK, look), poleR: V(-0.6, -0.7, -0.4),
    handL: scratch > 0 ? V(0.33, 0.07, 0.07).lerp(V(0.14, 0.95, -0.12), scratch) : undefined, poleL: V(1, 0.2, 0.3),
    slump: sadness * 0.9, headPitch: 0.15 + look * 0.22 - scratch * 0.1, headYaw: shakeNo, headRoll: scratch * 0.15,
    face: { smile: lerp(-0.2, -0.95, sadness), sad: lerp(0.3, 1, sadness), lids: lerp(0.3, 0.55, sadness), gy: look > 0.5 ? -0.7 : -0.3, gx: 0 },
  }, t);
}
let MEET = V(0, 1.1, 0);
function stateD(t) {
  farmOn(mixSky('day', 'dawn', 0.3), 0.9, 1); updateLeaves(t, false);
  const lt = t - 18;
  const arrive = ramp(lt, 0, 2.1);
  const from = V(2.6, 0, -6.5), to = V(0.34, 0, 0.1);
  const cp = from.clone().lerp(to, arrive);
  const walking = lt < 2.1;
  const walkDir = Math.atan2(to.x - from.x, to.z - from.z);
  const notice = ramp(lt, 1.3, 1.8), sur = Math.sin(clamp((lt - 2.2) / 1.0) * Math.PI), happy = ramp(lt, 2.8, 3.2);
  const pocket = ramp(lt, 1.6, 2.1);
  const shakeOn = ramp(lt, 3.1, 3.45) * (1 - ramp(lt, 5.2, 5.6));
  const shake = Math.sin((lt - 3.45) * 11) * 0.04 * ramp(lt, 3.45, 3.6) * (1 - ramp(lt, 4.6, 4.9));
  MEET = V(-0.03, 1.13 + shake, 0.12);
  const aRot = lerp(0.3, 0.95, notice);
  antonio.root.position.set(-0.34, 0, 0); antonio.root.rotation.y = aRot; antonio.root.updateMatrixWorld(true);
  const aRest = antonio.root.localToWorld(V(-0.3, 0.95, 0.12));
  const aHand = pocket < 1 ? antonio.root.localToWorld(V(-0.06, 1.23, 0.38)).lerp(antonio.root.localToWorld(V(-0.3, 0.9, 0.05)), pocket) : aRest.clone().lerp(MEET, shakeOn);
  pose(antonio, {
    pos: [-0.34, 0, 0], rotY: aRot, world: true, phone: pocket < 0.95, screen: 'chat',
    handR: aHand, poleR: V(-0.6, -1, -0.2),
    slump: lerp(0.7, 0, notice), headPitch: lerp(0.3, 0, notice), headYaw: lerp(0, 0.15, notice),
    face: { smile: lerp(-0.7, 1, happy), sad: lerp(0.8, 0, notice), surprise: sur * (1 - happy), lids: lerp(0.45, 0.1, notice), gx: lerp(0, 0.7, notice), open: lt > 3.4 && lt < 4.6 ? talk(t, 0.5) : 0 },
  }, t);
  const cRot = walking ? walkDir : lerp(walkDir, -0.95, ramp(lt, 2.0, 2.5));
  comercial.root.position.copy(cp); comercial.root.rotation.y = cRot; comercial.root.updateMatrixWorld(true);
  pose(comercial, {
    pos: [cp.x, 0, cp.z], rotY: cRot, walk: walking, walkPh: lt * 7.5, world: true,
    handL: comercial.root.localToWorld(V(0.25, 0.98, 0.12)), poleL: V(1, -0.5, -0.3),
    handR: shakeOn > 0 ? comercial.root.localToWorld(V(-0.3, 0.95, 0.12)).lerp(MEET, shakeOn) : undefined, poleR: V(-0.6, -1, -0.2),
    headYaw: -0.1,
    face: { smile: 0.8, open: lt > 2.6 && lt < 3.3 || lt > 4.6 ? talk(t, 0.6) : 0, gx: -0.6, lids: 0.12 },
  }, t);
}
function stateE(t) {
  farm.visible = false; office.visible = true;
  antonio.root.visible = false; comercial.root.visible = false; fallLeaves.visible = false;
  applySky(mixSky('day', 'day', 0), 0.6, V(100, 0.8, -0.5), 'day'); sky.visible = false; scene.background = col('#e7dcc3');
  sun.position.set(100 + 3, 6, 6); sun.target.position.set(100, 0.8, -0.5); sun.intensity = 1.4; sun.color.set('#ffe6c2');
  hemi.intensity = 0.8; hemi.color.set('#f2e6cf'); hemi.groundColor.set('#5a4330');
  officeLight.intensity = 3.5;
  scene.fog.color.set('#e7dcc3');
  updateOffice(t, t - 23.7, 4.5);
}
function stateF(t) {
  farmOn(mixSky('sunset', 'sunset', 0), 0.05, 0.35, 'sunset'); updateLeaves(t, false);
  comercial.root.visible = false;
  const lt = t - 28.2;
  pose(antonio, {
    pos: [0, 0, 0], rotY: Math.PI + 0.12, phone: false,
    handL: H_HIP_L, handR: H_HIP_R, poleL: V(1, 0, 0), poleR: V(-1, 0, 0),
    headPitch: lerp(0.05, -0.18, ramp(lt, 0.5, 4)), headYaw: lerp(0.1, -0.05, ramp(lt, 1, 6)),
    face: {},
  }, t);
}

function camera_(id, lt, dur, t) {
  const k = smooth(lt / dur);
  switch (id) {
    case 'A1': return setCam([lerp(1.6, 1.0, k), lerp(3.2, 2.1, k), lerp(8.5, 5.0, k)], [0, lerp(1.3, 1.45, k), 0], t);
    case 'A2': return camAround(antonio, lerp(1.45, 1.3, k), 0.35, -0.08, 0.22, t);
    case 'B1': return setCam([lerp(1.75, 1.6, k), lerp(0.95, 0.9, k), lerp(-0.1, -0.3, k)], [1.2, 0.62, -0.95], t);
    case 'B2': return setCam([lerp(-1.45, -1.3, k), 1.58, lerp(1.05, 0.9, k)], [-0.05, 1.68, 0], t);
    case 'B3': return camAround(antonio, lerp(1.35, 1.2, k), -0.75, -0.05, 0.2, t);
    case 'C1': return setCam([-1.3, 1.9, lerp(5.6, 5.2, k)], [0.1, 1.75, 0], t, 0.002);
    case 'C2': {
      const h = headWorld(antonio), ph = new THREE.Vector3(); phone.getWorldPosition(ph);
      const back = V(Math.sin(antonio.root.rotation.y), 0, Math.cos(antonio.root.rotation.y)).multiplyScalar(-0.2);
      return setCam([h.x + back.x - 0.12, h.y + 0.12, h.z + back.z], [ph.x, ph.y, ph.z], t, 0.002);
    }
    case 'C3': return camAround(antonio, lerp(1.2, 1.05, k), 0.2, 0.12, 0.16, t);
    case 'D1': return setCam([-1.4, 1.5, lerp(2.9, 2.7, k)], [lerp(1.6, 0.6, k), 1.5, lerp(-3.5, -1.0, k)], t);
    case 'D2': return camAround(antonio, lerp(1.35, 1.2, k), 0.25, -0.06, 0.2, t);
    case 'D3': return setCam([MEET.x + lerp(0.08, 0.02, k), MEET.y + 0.2, MEET.z + lerp(0.85, 0.72, k)], [MEET.x, MEET.y + 0.12, MEET.z], t, 0.002);
    case 'D4': return setCam([lerp(0.25, 0.1, k), 1.5, lerp(3.0, 2.7, k)], [0.0, 1.78, 0], t);
    case 'E1': return setCam([100 + lerp(0.55, 0.3, k), lerp(1.55, 1.35, k), lerp(1.35, 0.85, k)], [100 - 0.05, 0.85, -0.5], t, 0.002);
    case 'E2': return setCam([100 + lerp(0.05, -0.05, k), lerp(1.02, 0.96, k), lerp(0.0, -0.12, k)], [100 - 0.27, 0.87, -0.52], t, 0.0015);
    case 'F': return setCam([lerp(0.12, 0.06, k), lerp(2.2, 2.15, k), lerp(2.9, 2.6, k)], [0.1, 1.55, -10], t, 0.002);
  }
}
function stateD2(t) {
  farmOn(mixSky('day', 'dawn', 0.3), 0.9, 1); updateLeaves(t, false); pipe.visible = false;
  antonio.root.visible = false;
  const lt = t - 18, k = clamp(lt / 3.3), walkDir = Math.PI - 0.03;
  const cp = V(lerp(0.1, 0.05, k), 0, lerp(-13, -6, k));
  comercial.root.position.copy(cp); comercial.root.rotation.y = 0.03; comercial.root.updateMatrixWorld(true);
  pose(comercial, {
    pos: [cp.x, 0, cp.z], rotY: 0.03, walk: true, walkPh: lt * 7.5, world: true,
    handL: comercial.root.localToWorld(V(0.25, 0.98, 0.12)), poleL: V(1, -0.5, -0.3),
    face: { smile: 0.7, gx: 0, lids: 0.12 },
  }, t);
}
window.renderAt = function (t) {
  const { id, lt, dur } = cutAt(t);
  if (id[0] === 'P') { renderPhoto(id, lt, dur, t); return; }
  if (id === 'D1') {
    fallLeaves.visible = true; scene.background = null; pipe.visible = true;
    stateD2(t); scene.updateMatrixWorld(true);
    setCam([lerp(-0.2, -0.1, smooth(lt / dur)), 1.62, 0.6], [0.45, 1.45, -8], t, 0.003);
    renderer.render(scene, camera); return;
  }
  fallLeaves.visible = true; scene.background = null; pipe.visible = true;
  const seg = id[0];
  ({ A: stateA, B: stateB, C: stateC, D: stateD, E: stateE, F: stateF })[seg](t);
  if (seg === 'A' || seg === 'C' || seg === 'F') antonio.root.visible = false;
  scene.updateMatrixWorld(true);
  camera_(id, lt, dur, t);
  renderer.render(scene, camera);
};
Promise.all(PHOTO_LOADS).then(() => { window.__ready = true; });
