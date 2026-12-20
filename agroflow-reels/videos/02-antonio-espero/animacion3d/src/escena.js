// Vídeo 2 · Antonio esperó tres semanas una llamada — versión 3D (Three.js, estilo plastilina)
// Determinista: cada fotograma es función de t (segundos). window.renderAt(t) dibuja ese instante.
import * as THREE from 'three';

const W = 1080, H = 1920;

// ---------- utilidades ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (x) => { x = clamp(x); return x * x * (3 - 2 * x); };
const ramp = (t, a, b) => smooth((t - a) / (b - a));
const lerp = (a, b, k) => a + (b - a) * k;
// keyframes [[t, v], ...] con interpolación suave
function kf(t, keys) {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [t0, v0] = keys[i], [t1, v1] = keys[i + 1];
    if (t <= t1) {
      const k = smooth((t - t0) / (t1 - t0));
      if (Array.isArray(v0)) return v0.map((x, j) => lerp(x, v1[j], k));
      return lerp(v0, v1, k);
    }
  }
  return keys[keys.length - 1][1];
}
function rng(seed) {
  let a = seed >>> 0;
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const col = (h) => new THREE.Color(h);
const mixC = (a, b, k) => col(a).lerp(col(b), k);

// ---------- renderer / escena ----------
const canvas = document.getElementById('c');
canvas.width = W; canvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(1);
renderer.setSize(W, H, false);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, W / H, 0.05, 900);
scene.fog = new THREE.Fog(0xe8d2b0, 18, 120);

const clay = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.82, metalness: 0, ...o });
const flat = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.9, metalness: 0, flatShading: true, ...o });
function mesh(geo, mat, parent, pos, opts = {}) {
  const m = new THREE.Mesh(geo, mat);
  if (pos) m.position.set(...pos);
  if (opts.rot) m.rotation.set(...opts.rot);
  if (opts.scale) m.scale.set(...opts.scale);
  m.castShadow = opts.cast !== false;
  m.receiveShadow = opts.receive !== false;
  if (parent) parent.add(m);
  return m;
}
const grp = (parent, pos) => { const g = new THREE.Group(); if (pos) g.position.set(...pos); if (parent) parent.add(g); return g; };

// ---------- luces ----------
const hemi = new THREE.HemisphereLight(0xcfe3ff, 0x6b5a3a, 0.9);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -6; sun.shadow.camera.right = 6;
sun.shadow.camera.top = 6; sun.shadow.camera.bottom = -6;
sun.shadow.camera.near = 0.5; sun.shadow.camera.far = 60;
sun.shadow.bias = -0.0004;
sun.shadow.normalBias = 0.02;
sun.shadow.radius = 4;
scene.add(sun); scene.add(sun.target);
const rim = new THREE.DirectionalLight(0xbfd8ff, 0.6);
scene.add(rim); scene.add(rim.target);

// ---------- cielo ----------
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  uniforms: {
    top: { value: col('#5b8fc9') }, mid: { value: col('#cfe3ee') }, bot: { value: col('#e9d6b4') },
    sunDir: { value: new THREE.Vector3(0, 0.2, -1).normalize() }, sunCol: { value: col('#fff2d0') }, glow: { value: 0.5 },
    stars: { value: 0 },
  },
  vertexShader: `varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader: `uniform vec3 top, mid, bot, sunCol, sunDir; uniform float glow, stars; varying vec3 vDir;
    float h(vec3 p){ return fract(sin(dot(p, vec3(12.9898,78.233,45.164)))*43758.5453); }
    void main(){ float y = vDir.y;
      vec3 c = y > 0.0 ? mix(mid, top, pow(clamp(y*1.6,0.0,1.0),0.7)) : mix(mid, bot, clamp(-y*4.0,0.0,1.0));
      float s = max(dot(normalize(vDir), normalize(sunDir)), 0.0);
      c += sunCol * (pow(s, 8.0)*0.35 + pow(s, 64.0)*0.6) * glow;
      vec3 q = floor(normalize(vDir)*220.0); float st = step(0.9975, h(q)) * smoothstep(0.05, 0.3, y);
      c += vec3(st) * stars;
      gl_FragColor = vec4(c, 1.0);
      #include <colorspace_fragment>
    }`,
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(500, 32, 16), skyMat);
scene.add(sky);
const sunDisc = new THREE.Mesh(new THREE.SphereGeometry(9, 24, 12), new THREE.MeshBasicMaterial({ color: 0xffe2a0, fog: false }));
scene.add(sunDisc);

// presets de luz/cielo
const SKY = {
  dawn: { top: '#7590b8', mid: '#f3c99a', bot: '#d9b68a', sun: '#ffc98a', si: 1.7, hs: '#f2d6bd', hg: '#5a4630', hi: 0.75, fog: '#ecc9a0', elev: 0.12, glow: 0.9, stars: 0 },
  day: { top: '#4f8fd0', mid: '#d6e6ef', bot: '#dccfae', sun: '#fff0d4', si: 2.4, hs: '#e3e8f0', hg: '#6b5a3a', hi: 0.9, fog: '#d6e2e6', elev: 0.75, glow: 0.4, stars: 0 },
  night: { top: '#0f1a3c', mid: '#34467a', bot: '#2a3150', sun: '#a9bdf2', si: 0.9, hs: '#6576b4', hg: '#33333f', hi: 0.85, fog: '#222b48', elev: 0.5, glow: 0.05, stars: 1 },
  sunset: { top: '#40527f', mid: '#f19a5b', bot: '#b9754a', sun: '#ffa260', si: 1.9, hs: '#f4b88e', hg: '#4d3526', hi: 0.7, fog: '#e8946a', elev: 0.15, glow: 1.2, stars: 0 },
};
function mixSky(a, b, k) {
  const A = SKY[a], B = SKY[b], o = {};
  for (const key in A) o[key] = typeof A[key] === 'string' ? mixC(A[key], B[key], k) : lerp(A[key], B[key], k);
  return o;
}
function applySky(s, azimuth = 0, focus = new THREE.Vector3()) {
  skyMat.uniforms.top.value.copy(s.top); skyMat.uniforms.mid.value.copy(s.mid); skyMat.uniforms.bot.value.copy(s.bot);
  skyMat.uniforms.sunCol.value.copy(s.sun); skyMat.uniforms.glow.value = s.glow; skyMat.uniforms.stars.value = s.stars;
  const dir = new THREE.Vector3(Math.sin(azimuth) * Math.cos(s.elev), Math.sin(s.elev), -Math.cos(azimuth) * Math.cos(s.elev)).normalize();
  skyMat.uniforms.sunDir.value.copy(dir);
  sunDisc.position.copy(dir).multiplyScalar(380);
  sunDisc.material.color.copy(s.sun).lerp(col('#ffffff'), 0.35);
  sunDisc.visible = s.stars < 0.5;
  sun.color.copy(s.sun); sun.intensity = s.si;
  sun.position.copy(focus).addScaledVector(dir, 25); sun.target.position.copy(focus);
  hemi.color.copy(s.hs); hemi.groundColor.copy(s.hg); hemi.intensity = s.hi;
  scene.fog.color.copy(s.fog);
  rim.position.copy(focus).add(new THREE.Vector3(-4, 3, -6)); rim.target.position.copy(focus);
}

// ---------- finca de almendros ----------
const farm = grp(scene);
const soilCol = '#a9774a';
mesh(new THREE.PlaneGeometry(400, 400, 1, 1), flat(soilCol), farm, [0, 0, 0], { rot: [-Math.PI / 2, 0, 0], cast: false });
// hileras de tierra
const ridgeMat = flat('#946541');
for (let x = -12; x <= 12; x += 3) mesh(new THREE.BoxGeometry(1.1, 0.06, 140), ridgeMat, farm, [x + 1.5, 0.03, -50], { cast: false });
// colinas
const hillMat = flat('#7f9a52');
const hr = rng(7);
for (let i = 0; i < 14; i++) {
  const s = 18 + hr() * 30;
  mesh(new THREE.IcosahedronGeometry(1, 1), i % 3 ? hillMat : flat('#9aa860'), farm, [(-1 + 2 * hr()) * 160, -s * 0.55, -110 - hr() * 120], { scale: [s * 1.8, s, s], cast: false });
}
// árboles
const trunkMat = flat('#6b4a30');
const leafMats = [flat('#5f8f3e'), flat('#6f9c45'), flat('#557f36')];
const trees = [];
function makeTree(x, z, r) {
  const g = grp(farm, [x, 0, z]);
  g.rotation.y = r() * 6.28;
  const lean = (r() - 0.5) * 0.15;
  mesh(new THREE.CylinderGeometry(0.09, 0.16, 1.3, 7), trunkMat, g, [0, 0.65, 0], { rot: [0, 0, lean] });
  mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.8, 6), trunkMat, g, [0.25, 1.4, 0], { rot: [0, 0, -0.7] });
  mesh(new THREE.CylinderGeometry(0.05, 0.08, 0.8, 6), trunkMat, g, [-0.22, 1.45, 0.05], { rot: [0.2, 0, 0.6] });
  const canopy = [];
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * 6.28 + r(), d = 0.35 + r() * 0.35;
    const s = 0.45 + r() * 0.3;
    canopy.push(mesh(new THREE.IcosahedronGeometry(s, 0), leafMats[i % 3], g, [Math.cos(a) * d, 1.85 + r() * 0.45, Math.sin(a) * d]));
  }
  canopy.push(mesh(new THREE.IcosahedronGeometry(0.6, 0), leafMats[0], g, [0, 2.3, 0]));
  trees.push({ g, canopy });
  return g;
}
const tr = rng(11);
for (let row = -4; row <= 4; row++) {
  for (let k = 0; k < 14; k++) {
    const x = row * 3 + 1.5 + (tr() - 0.5) * 0.3, z = -3 - k * 3.2 + (tr() - 0.5) * 0.4;
    if (Math.abs(x) < 1.6 && z > -5) continue;
    makeTree(x, z, tr);
  }
}
// otoño en la secuencia de días
const autumn = [col('#c9902f'), col('#b8742a'), col('#d1a13a')];
const leafBase = leafMats.map((m) => m.color.clone());
function setAutumn(k) { leafMats.forEach((m, i) => m.color.copy(leafBase[i]).lerp(autumn[i], k)); }

// tubería vieja de riego
const pipe = grp(farm, [0, 0, 0]);
const pipeMat = clay('#59605e', { roughness: 0.7 });
mesh(new THREE.CylinderGeometry(0.07, 0.07, 14, 14), pipeMat, pipe, [0, 0.08, 0], { rot: [0, 0, Math.PI / 2] });
const rustMat = clay('#9a4f2a', { roughness: 1 });
const rr = rng(21);
for (let i = 0; i < 18; i++) mesh(new THREE.SphereGeometry(0.035 + rr() * 0.03, 8, 6), rustMat, pipe, [-6 + rr() * 12, 0.11 + rr() * 0.04, 0.03 + rr() * 0.04], { scale: [1.6, 0.6, 1] });
for (let i = -3; i <= 3; i++) {
  mesh(new THREE.TorusGeometry(0.08, 0.015, 6, 14), clay('#3f4442'), pipe, [i * 1.8, 0.08, 0], { rot: [0, Math.PI / 2, 0] });
}
// válvula
const valve = grp(pipe, [1.2, 0.08, 0]);
mesh(new THREE.CylinderGeometry(0.035, 0.035, 0.74, 10), clay('#6b6b62'), valve, [0, 0.37, 0]);
mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.08, 12), clay('#6b6b62'), valve, [0, 0.68, 0]);
const valveWheel = mesh(new THREE.TorusGeometry(0.1, 0.022, 8, 18), clay('#b23a2a', { roughness: 0.6 }), valve, [0, 0.74, 0], { rot: [Math.PI / 2, 0, 0] });
for (let i = 0; i < 3; i++) mesh(new THREE.BoxGeometry(0.2, 0.015, 0.015), clay('#b23a2a'), valveWheel, [0, 0, 0], { rot: [0, 0, i * 1.05] });
pipe.position.set(0, 0, -0.9);

// hojas cayendo (secuencia C)
const leafGeo = new THREE.PlaneGeometry(0.09, 0.06);
const fallMat = new THREE.MeshStandardMaterial({ color: 0xc58a2c, side: THREE.DoubleSide, roughness: 0.9 });
const NLEAF = 70;
const fallLeaves = new THREE.InstancedMesh(leafGeo, fallMat, NLEAF);
fallLeaves.castShadow = true;
scene.add(fallLeaves);
const leafData = [];
const lr = rng(33);
for (let i = 0; i < NLEAF; i++) leafData.push({ x: -3 + lr() * 6, z: -4 + lr() * 4.5, y0: 2.2 + lr() * 1.5, t0: 13 + lr() * 4.2, sp: 0.5 + lr() * 0.5, ph: lr() * 6.28, rot: lr() * 6.28 });
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _s = new THREE.Vector3(), _p = new THREE.Vector3();
function updateLeaves(t, on) {
  for (let i = 0; i < NLEAF; i++) {
    const L = leafData[i];
    const dt = t - L.t0;
    let y = L.y0 - dt * L.sp, sc = 1;
    if (!on || dt < 0) sc = 0;
    if (y < 0.02) y = 0.02;
    const sway = y > 0.03 ? Math.sin(dt * 3 + L.ph) * 0.25 : 0;
    _p.set(L.x + sway, y, L.z + Math.cos(dt * 2 + L.ph) * 0.1);
    _e.set(y > 0.03 ? dt * 4 + L.rot : -Math.PI / 2, L.rot + dt, y > 0.03 ? Math.sin(dt * 5) : 0);
    _q.setFromEuler(_e); _s.set(sc, sc, sc);
    _m.compose(_p, _q, _s); fallLeaves.setMatrixAt(i, _m);
  }
  fallLeaves.instanceMatrix.needsUpdate = true;
}

// ---------- más finca: hierba, piedras, goteo, cortijo, tractor, nubes ----------
const gr = rng(55);
{
  const blade = new THREE.ConeGeometry(0.035, 0.16, 4);
  const N = 1400;
  const grass = new THREE.InstancedMesh(blade, flat('#7d9a45'), N);
  const grass2 = new THREE.InstancedMesh(blade, flat('#a3a64e'), N);
  grass.receiveShadow = grass2.receiveShadow = true;
  for (const [G, off] of [[grass, 0], [grass2, 1]]) {
    for (let i = 0; i < N; i++) {
      const x = (gr() - 0.5) * 22, z = 4 - gr() * 46;
      const s = 0.5 + gr() * 1.1;
      _e.set((gr() - 0.5) * 0.5, gr() * 6, (gr() - 0.5) * 0.5); _q.setFromEuler(_e);
      _m.compose(_p.set(x, 0.07 * s, z), _q, _s.set(s, s * (0.8 + gr() * 0.6), s)); G.setMatrixAt(i, _m);
    }
    farm.add(G);
  }
  const stones = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.06, 0), flat('#a59a88'), 260);
  stones.castShadow = stones.receiveShadow = true;
  for (let i = 0; i < 260; i++) {
    const s = 0.4 + gr() * 1.4;
    _e.set(gr() * 3, gr() * 3, gr() * 3); _q.setFromEuler(_e);
    _m.compose(_p.set((gr() - 0.5) * 20, 0.02, 4 - gr() * 40), _q, _s.set(s * 1.3, s * 0.7, s)); stones.setMatrixAt(i, _m);
  }
  farm.add(stones);
  // gomas de goteo a lo largo de las hileras
  const dripMat = clay('#26282a', { roughness: 0.5 });
  for (let x = -12; x <= 12; x += 3) mesh(new THREE.CylinderGeometry(0.012, 0.012, 60, 6), dripMat, farm, [x + 1.5, 0.08, -30], { rot: [Math.PI / 2, 0, 0], cast: false });
}
// cortijo
{
  const c = grp(farm, [-7.5, 0, -16]); c.rotation.y = 0.5;
  const white = flat('#f1ece0'), roof = flat('#b85c38');
  mesh(new THREE.BoxGeometry(4.2, 2.4, 2.6), white, c, [0, 1.2, 0]);
  mesh(new THREE.BoxGeometry(2.2, 1.9, 2.0), white, c, [3.0, 0.95, 0.2]);
  const r1 = mesh(new THREE.CylinderGeometry(1.6, 1.6, 4.5, 3), roof, c, [0, 2.75, 0], { rot: [0, 0, Math.PI / 2], scale: [0.55, 1, 1] });
  r1.rotation.set(Math.PI / 2, 0, Math.PI / 2); r1.rotation.order = 'ZXY';
  mesh(new THREE.BoxGeometry(4.5, 0.12, 2.9), roof, c, [0, 2.45, 0]);
  mesh(new THREE.BoxGeometry(2.4, 0.12, 2.3), roof, c, [3.0, 1.95, 0.2], { rot: [0, 0, 0.12] });
  mesh(new THREE.BoxGeometry(0.7, 1.3, 0.05), flat('#5b3a22'), c, [-0.6, 0.65, 1.31]);
  for (const x of [0.7, 1.6]) mesh(new THREE.BoxGeometry(0.5, 0.55, 0.05), flat('#3e5b6b'), c, [x, 1.5, 1.31]);
  mesh(new THREE.BoxGeometry(0.4, 0.8, 0.4), white, c, [1.3, 3.3, -0.4]);
}
// tractor
{
  const tc = grp(farm, [4.6, 0, -7.5]); tc.rotation.y = -0.7;
  const body = clay('#3f7a3a', { roughness: 0.5 }), rim = clay('#e2b04a', { roughness: 0.5 }), tyre = clay('#2a2a2a', { roughness: 0.9 });
  mesh(new THREE.BoxGeometry(0.9, 0.6, 1.7), body, tc, [0, 0.95, 0.2]);
  mesh(new THREE.BoxGeometry(0.8, 0.5, 0.9), body, tc, [0, 0.85, 1.25]);
  mesh(new THREE.BoxGeometry(1.0, 0.08, 1.0), body, tc, [0, 2.0, -0.35]);
  for (const [x, z] of [[-0.45, -0.75], [0.45, -0.75], [-0.45, 0.05], [0.45, 0.05]]) mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.75, 6), clay('#333'), tc, [x, 1.62, z]);
  mesh(new THREE.BoxGeometry(0.85, 0.05, 0.75), new THREE.MeshStandardMaterial({ color: 0xbfd8e0, transparent: true, opacity: 0.35, roughness: 0.2 }), tc, [0, 1.6, -0.35], { cast: false });
  mesh(new THREE.BoxGeometry(0.75, 0.25, 0.75), body, tc, [0, 1.3, -0.35]);
  for (const s of [-1, 1]) {
    mesh(new THREE.CylinderGeometry(0.72, 0.72, 0.42, 22), tyre, tc, [s * 0.7, 0.72, -0.45], { rot: [0, 0, Math.PI / 2] });
    mesh(new THREE.CylinderGeometry(0.42, 0.42, 0.44, 18), rim, tc, [s * 0.7, 0.72, -0.45], { rot: [0, 0, Math.PI / 2] });
    mesh(new THREE.CylinderGeometry(0.4, 0.4, 0.3, 18), tyre, tc, [s * 0.58, 0.4, 1.35], { rot: [0, 0, Math.PI / 2] });
    mesh(new THREE.CylinderGeometry(0.22, 0.22, 0.32, 14), rim, tc, [s * 0.58, 0.4, 1.35], { rot: [0, 0, Math.PI / 2] });
  }
  mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.7, 8), clay('#333'), tc, [0.25, 1.4, 1.35]);
}
// alberca
mesh(new THREE.CylinderGeometry(1.6, 1.7, 0.9, 24), flat('#b9b3a4'), farm, [6.5, 0.45, -15]);
// nubes
const clouds = grp(scene);
{
  const cm = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 1, flatShading: true, fog: false });
  const cr = rng(91);
  for (let i = 0; i < 9; i++) {
    const g = grp(clouds, [(cr() - 0.5) * 300, 45 + cr() * 40, -150 - cr() * 100]);
    for (let j = 0; j < 5; j++) mesh(new THREE.IcosahedronGeometry(7 + cr() * 6, 1), cm, g, [j * 8 - 16 + cr() * 4, cr() * 4, cr() * 5], { scale: [1.3, 0.7, 1], cast: false, receive: false });
  }
}
const cloudMat = clouds.children[0].children[0].material;

// ---------- personajes ----------
function checkerTex(a, b, c2) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  g.fillStyle = a; g.fillRect(0, 0, 128, 128);
  g.globalAlpha = 0.55; g.fillStyle = b;
  for (let i = 0; i < 4; i++) { g.fillRect(i * 32, 0, 14, 128); g.fillRect(0, i * 32, 128, 14); }
  g.globalAlpha = 0.5; g.fillStyle = c2;
  for (let i = 0; i < 4; i++) { g.fillRect(i * 32 + 20, 0, 3, 128); g.fillRect(0, i * 32 + 20, 128, 3); }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(6, 3); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
const UP = new THREE.Vector3(0, -1, 0);
function makeHand(parent, skin, s = 1) {
  const h = grp(parent, [0, 0, 0]);
  mesh(new THREE.SphereGeometry(0.052, 14, 10), skin, h, [0, -0.045, 0], { scale: [0.95, 1.05, 0.6] });
  for (let i = 0; i < 4; i++) {
    const f = grp(h, [-0.03 + i * 0.02, -0.085, 0.004]);
    f.rotation.x = 0.45 + i * 0.05;
    mesh(new THREE.CapsuleGeometry(0.0125, 0.04 - Math.abs(i - 1.5) * 0.006, 4, 8), skin, f, [0, -0.025, 0]);
  }
  const th = grp(h, [0.04 * s, -0.04, 0.02]);
  th.rotation.set(0.5, 0, -0.8 * s);
  mesh(new THREE.CapsuleGeometry(0.014, 0.035, 4, 8), skin, th, [0, -0.025, 0]);
  return h;
}
function makeLimb(parent, pos, a, b, rA, rB, matA, matB) {
  const root = grp(parent, pos);
  const upper = grp(root);
  mesh(new THREE.CapsuleGeometry(rA, a - rA, 6, 12), matA, upper, [0, -a / 2, 0]);
  const lower = grp(upper, [0, -a, 0]);
  mesh(new THREE.CapsuleGeometry(rB, b - rB, 6, 12), matB || matA, lower, [0, -b / 2, 0]);
  const end = grp(lower, [0, -b, 0]);
  return { root, upper, lower, end, a, b };
}
const _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _qi = new THREE.Quaternion();
function solveIK(L, target, pole) {
  const S = L.root.position;
  const d0 = _v1.copy(target).sub(S);
  let d = d0.length();
  const max = (L.a + L.b) * 0.999;
  if (d > max) { d0.multiplyScalar(max / d); d = max; }
  const u = d0.clone().normalize();
  const x = (L.a * L.a - L.b * L.b + d * d) / (2 * d);
  const h = Math.sqrt(Math.max(0, L.a * L.a - x * x));
  const p = _v2.copy(pole).addScaledVector(u, -pole.dot(u)).normalize();
  const elbow = _v3.copy(u).multiplyScalar(x).addScaledVector(p, h);
  L.upper.quaternion.setFromUnitVectors(UP, elbow.clone().normalize());
  const fore = d0.clone().sub(elbow).normalize();
  _qi.copy(L.upper.quaternion).invert();
  fore.applyQuaternion(_qi);
  L.lower.quaternion.setFromUnitVectors(UP, fore);
}
function makePerson(o) {
  const P = { o };
  P.root = grp(scene);
  P.pelvis = grp(P.root, [0, 0.86, 0]);
  const legMat = clay(o.trousers);
  const bootMat = clay(o.boots, { roughness: 0.55 });
  P.legL = makeLimb(P.pelvis, [0.11, 0, 0], 0.41, 0.4, 0.095, 0.088, legMat);
  P.legR = makeLimb(P.pelvis, [-0.11, 0, 0], 0.41, 0.4, 0.095, 0.088, legMat);
  for (const L of [P.legL, P.legR]) {
    mesh(new THREE.CylinderGeometry(0.1, 0.1, 0.05, 14), legMat, L.lower, [0, -0.37, 0]); // bajo del pantalón
    mesh(new THREE.SphereGeometry(0.1, 16, 10), bootMat, L.end, [0, -0.02, 0.06], { scale: [1, 0.72, 1.7] });
    mesh(new THREE.BoxGeometry(0.17, 0.025, 0.3), clay('#2b1d14'), L.end, [0, -0.07, 0.06]);
  }
  mesh(new THREE.SphereGeometry(0.2, 18, 12), legMat, P.pelvis, [0, 0.02, 0], { scale: [1.12, 0.55, 0.84] });
  P.torso = grp(P.pelvis, [0, 0.02, 0]);
  const shirt = o.shirtTex ? clay('#ffffff', { map: o.shirtTex }) : clay(o.shirt);
  const bw = o.belly ? 1 : 0.86;
  const prof = [[0.001, -0.04], [0.19, -0.035], [0.26 * bw, 0.05], [0.29 * bw, 0.17], [0.28 * bw, 0.3], [0.255, 0.42], [0.24, 0.5], [0.19, 0.58], [0.09, 0.635], [0.001, 0.645]];
  const rAt = (y) => { for (let i = 0; i < prof.length - 1; i++) if (y <= prof[i + 1][1]) return lerp(prof[i][0], prof[i + 1][0], (y - prof[i][1]) / (prof[i + 1][1] - prof[i][1])); return 0; };
  const surf = (ang, y, out = 0.006) => { const r = rAt(y) + out; return [Math.sin(ang) * r, y, Math.cos(ang) * r * 0.84]; };
  P.chest = mesh(new THREE.LatheGeometry(prof.map(([r, y]) => new THREE.Vector2(r, y)), 28), shirt, P.torso, [0, 0, 0], { scale: [1, 1, 0.84] });
  // cinturón
  mesh(new THREE.TorusGeometry(0.205 * (o.belly ? 1.25 : 1.1), 0.025, 8, 28), clay('#4a3020', { roughness: 0.5 }), P.torso, [0, 0.0, 0], { rot: [Math.PI / 2, 0, 0], scale: [1, 0.84, 1] });
  mesh(new THREE.BoxGeometry(0.07, 0.05, 0.02), clay('#c9a85a', { metalness: 0.4, roughness: 0.4 }), P.torso, [0, 0.0, (o.belly ? 0.256 : 0.225) * 0.84 + 0.02]);
  if (o.buttons) {
    const bm = clay(o.buttons, { roughness: 0.4 });
    for (const y of [0.1, 0.22, 0.34, 0.46]) mesh(new THREE.SphereGeometry(0.012, 8, 6), bm, P.torso, surf(0, y, 0.004), { scale: [1, 1, 0.5], cast: false });
    const pk = surf(0.5, 0.42, 0.004);
    mesh(new THREE.BoxGeometry(0.1, 0.1, 0.012), shirt, P.torso, pk, { rot: [-0.25, 0.5, 0] });
  }
  if (o.collarCol) {
    const cm = clay(o.collarCol);
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(0.09, 0.014, 0.075), cm, P.torso, [s * 0.055, 0.6, 0.1], { rot: [0.9, s * 0.35, s * 0.5] });
    mesh(new THREE.CylinderGeometry(0.085, 0.1, 0.05, 16, 1, true), cm, P.torso, [0, 0.615, -0.01]);
  }
  if (o.jacket) {
    // camisa blanca en V, corbata y solapas
    const w = clay('#f2efe6');
    mesh(new THREE.BoxGeometry(0.11, 0.2, 0.01), w, P.torso, [0, 0.5, 0.205], { rot: [-0.3, 0, 0] });
    mesh(new THREE.BoxGeometry(0.04, 0.2, 0.012), clay(o.tie), P.torso, [0, 0.47, 0.215], { rot: [-0.28, 0, 0] });
    for (const s of [-1, 1]) mesh(new THREE.BoxGeometry(0.06, 0.24, 0.015), clay(o.lapel), P.torso, [s * 0.075, 0.46, 0.21], { rot: [-0.28, 0, s * 0.3] });
    for (const y of [0.18, 0.3]) mesh(new THREE.SphereGeometry(0.012, 8, 6), clay('#1c1c1c'), P.torso, surf(0, y, 0.004), { scale: [1, 1, 0.5], cast: false });
    mesh(new THREE.CylinderGeometry(0.075, 0.09, 0.05, 16, 1, true), w, P.torso, [0, 0.615, -0.01]);
  }
  const skin = clay(o.skin, { roughness: 0.68 });
  P.skin = skin;
  const sleeve = o.sleeve ? clay(o.sleeve) : shirt;
  const fore = o.rolled ? skin : sleeve;
  P.armL = makeLimb(P.torso, [0.27, 0.5, 0], 0.26, 0.25, 0.072, 0.06, sleeve, fore);
  P.armR = makeLimb(P.torso, [-0.27, 0.5, 0], 0.26, 0.25, 0.072, 0.06, sleeve, fore);
  for (const L of [P.armL, P.armR]) {
    if (o.rolled) mesh(new THREE.TorusGeometry(0.068, 0.022, 8, 16), shirt, L.lower, [0, -0.035, 0], { rot: [Math.PI / 2, 0, 0] });
    else mesh(new THREE.CylinderGeometry(0.066, 0.068, 0.03, 14), clay('#f2efe6'), L.lower, [0, -0.235, 0]);
  }
  P.handL = makeHand(P.armL.end, skin, 1);
  P.handR = makeHand(P.armR.end, skin, -1);
  // cabeza
  P.neck = grp(P.torso, [0, 0.6, 0]);
  mesh(new THREE.CylinderGeometry(0.065, 0.075, 0.1, 12), skin, P.neck, [0, 0.03, 0]);
  P.head = grp(P.neck, [0, 0.21, 0]); P.head.scale.setScalar(1.18);
  const HR = 0.19;
  mesh(new THREE.SphereGeometry(HR, 32, 22), skin, P.head, [0, 0, 0], { scale: [0.95, 1.02, 0.95] });
  mesh(new THREE.SphereGeometry(HR * 0.8, 20, 12), skin, P.head, [0, -0.07, 0.03], { scale: [1.05, 0.8, 1], cast: false }); // mandíbula
  mesh(new THREE.SphereGeometry(o.nose || 0.045, 14, 10), skin, P.head, [0, -0.01, HR * 0.97], { scale: [0.9, 1.05, 1] });
  for (const s of [-1, 1]) {
    mesh(new THREE.SphereGeometry(0.048, 12, 10), skin, P.head, [s * HR * 0.93, -0.01, 0], { scale: [0.45, 1, 0.8] });
    mesh(new THREE.SphereGeometry(0.036, 10, 8), clay('#e08a7a', { roughness: 0.9 }), P.head, [s * 0.1, -0.045, HR * 0.8], { scale: [1, 0.7, 0.4], cast: false });
  }
  P.eyes = [];
  const white = clay('#fbf7ef', { roughness: 0.3 });
  for (const s of [-1, 1]) {
    const e = grp(P.head, [s * 0.068, 0.035, HR * 0.84]);
    mesh(new THREE.SphereGeometry(0.04, 18, 14), white, e, [0, 0, 0], { cast: false });
    const pupil = grp(e, [0, 0, 0.028]);
    mesh(new THREE.SphereGeometry(0.021, 14, 10), clay(o.iris || '#3b2a1c', { roughness: 0.25 }), pupil, [0, 0, 0], { cast: false });
    mesh(new THREE.SphereGeometry(0.011, 10, 8), clay('#0d0b0a', { roughness: 0.2 }), pupil, [0, 0, 0.012], { cast: false });
    mesh(new THREE.SphereGeometry(0.0055, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffffff }), pupil, [0.007, 0.008, 0.019], { cast: false });
    const lid = mesh(new THREE.SphereGeometry(0.045, 18, 8, 0, Math.PI * 2, 0, Math.PI / 2), skin, e, [0, 0, 0], { cast: false });
    const lowLid = mesh(new THREE.SphereGeometry(0.044, 18, 6, 0, Math.PI * 2, Math.PI * 0.78, Math.PI * 0.22), skin, e, [0, 0, 0], { cast: false });
    const brow = mesh(new THREE.CapsuleGeometry(o.browW || 0.014, 0.055, 4, 8), clay(o.brow), e, [0, 0.065, 0.012], { rot: [0, 0, Math.PI / 2], cast: false });
    P.eyes.push({ e, pupil, lid, lowLid, brow, s });
  }
  P.mouth = grp(P.head, [0, -0.088, HR * 0.86]);
  P.mouthArc = mesh(new THREE.TorusGeometry(0.042, 0.009, 6, 18, Math.PI), clay('#6b2c24'), P.mouth, [0, 0, 0], { cast: false });
  P.mouthHole = grp(P.mouth, [0, 0, -0.006]);
  mesh(new THREE.SphereGeometry(0.032, 16, 10), clay('#3a1612', { roughness: 0.9 }), P.mouthHole, [0, 0, 0], { cast: false });
  mesh(new THREE.SphereGeometry(0.022, 12, 8), clay('#fbf7ef', { roughness: 0.4 }), P.mouthHole, [0, 0.012, 0.012], { scale: [1.1, 0.35, 0.5], cast: false });
  mesh(new THREE.SphereGeometry(0.018, 10, 8), clay('#c55a55'), P.mouthHole, [0, -0.012, 0.01], { scale: [1.2, 0.5, 0.6], cast: false });
  if (o.moustache) for (const s of [-1, 1]) mesh(new THREE.CapsuleGeometry(0.024, 0.06, 4, 10), clay(o.moustache), P.head, [s * 0.042, -0.057, HR * 0.94], { rot: [0, s * 0.35, Math.PI / 2 + s * 0.28], cast: false });
  if (o.wrinkles) {
    const wm = clay('#b77f5c');
    for (const s of [-1, 1]) for (let k = 0; k < 2; k++) mesh(new THREE.TorusGeometry(0.02, 0.0025, 4, 8, 1.2), wm, P.head, [s * 0.118, 0.03 - k * 0.016, HR * 0.72], { rot: [0, s * 0.9, s > 0 ? -0.6 : Math.PI - 0.6], cast: false });
  }
  if (o.cap) {
    const capMat = clay(o.cap, { roughness: 0.75 });
    const hair = clay(o.hair, { roughness: 0.9 });
    mesh(new THREE.SphereGeometry(HR * 1.0, 24, 16), hair, P.head, [0, -0.015, -0.03], { scale: [1.02, 1, 1], cast: false });
    mesh(new THREE.SphereGeometry(HR * 1.04, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), capMat, P.head, [0, 0.075, 0], { scale: [1, 0.85, 1] });
    mesh(new THREE.CylinderGeometry(0.15, 0.17, 0.016, 22, 1, false, -0.95, 1.9), capMat, P.head, [0, 0.085, 0.06], { rot: [0.12, 0, 0], scale: [1, 1, 1.25] });
    mesh(new THREE.SphereGeometry(0.018, 8, 6), capMat, P.head, [0, 0.075 + HR * 0.88, 0]);
    mesh(new THREE.BoxGeometry(0.06, 0.035, 0.005), clay('#e2b04a'), P.head, [0, 0.13, HR * 0.97], { rot: [-0.35, 0, 0], cast: false });
    for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.05, 10, 8), hair, P.head, [s * HR * 0.86, 0.03, -0.03], { scale: [0.5, 1, 1], cast: false });
  } else if (o.hair) {
    const hair = clay(o.hair, { roughness: 0.6 });
    mesh(new THREE.SphereGeometry(HR * 1.05, 24, 12, 0, Math.PI * 2, 0, Math.PI / 1.9), hair, P.head, [0, 0.02, -0.01], { scale: [1, 0.85, 1.02] });
    mesh(new THREE.SphereGeometry(0.08, 12, 8), hair, P.head, [0.05, 0.15, 0.1], { scale: [1.7, 0.55, 1] });
    for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.05, 10, 8), hair, P.head, [s * HR * 0.88, 0.04, -0.02], { scale: [0.5, 1.1, 1], cast: false });
  }
  if (o.glasses) {
    const gm = clay('#222', { roughness: 0.4 });
    for (const s of [-1, 1]) {
      mesh(new THREE.TorusGeometry(0.046, 0.007, 6, 20), gm, P.head, [s * 0.068, 0.035, HR * 0.99], { cast: false });
      mesh(new THREE.CylinderGeometry(0.005, 0.005, 0.16, 6), gm, P.head, [s * 0.15, 0.04, HR * 0.6], { rot: [Math.PI / 2, 0, 0], cast: false });
    }
    mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.04, 6), gm, P.head, [0, 0.04, HR * 1.0], { rot: [0, 0, Math.PI / 2], cast: false });
  }
  return P;
}

const antonio = makePerson({
  skin: '#d99e76', trousers: '#6f6f4a', boots: '#6a4428', shirtTex: checkerTex('#b5483a', '#e8cf9e', '#3b1d18'),
  brow: '#e6e1d6', browW: 0.016, moustache: '#e3ded4', cap: '#3d6b35', hair: '#b7b2a8', belly: true, rolled: true,
  buttons: '#efe6cf', collarCol: '#9c3b30', nose: 0.055, wrinkles: true, iris: '#4a6a3a',
});
// móvil con pantalla (sin texto)
function screenTex(kind) {
  const cv = document.createElement('canvas'); cv.width = 160; cv.height = 320;
  const g = cv.getContext('2d');
  const rr = (x, y, w, h, r, c) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
  if (kind === 'call') {
    const gr2 = g.createLinearGradient(0, 0, 0, 320); gr2.addColorStop(0, '#2f5a3a'); gr2.addColorStop(1, '#173322'); g.fillStyle = gr2; g.fillRect(0, 0, 160, 320);
    g.fillStyle = '#c9d8c2'; g.beginPath(); g.arc(80, 95, 34, 0, 7); g.fill();
    g.fillStyle = '#8fa88a'; g.beginPath(); g.arc(80, 85, 13, 0, 7); g.fill(); g.beginPath(); g.ellipse(80, 118, 22, 14, 0, Math.PI, 0); g.fill();
    rr(40, 150, 80, 8, 4, '#e8efe4'); rr(55, 166, 50, 6, 3, '#9db59a');
    g.fillStyle = '#d64a3a'; g.beginPath(); g.arc(80, 270, 20, 0, 7); g.fill();
    g.fillStyle = '#fff'; g.fillRect(70, 267, 20, 6);
  } else {
    g.fillStyle = '#efe9df'; g.fillRect(0, 0, 160, 320);
    rr(0, 0, 160, 46, 0, '#2f5a3a');
    g.fillStyle = '#c9d8c2'; g.beginPath(); g.arc(26, 26, 13, 0, 7); g.fill();
    rr(46, 18, 60, 7, 3, '#e8efe4'); rr(46, 30, 36, 5, 3, '#9db59a');
    rr(48, 70, 100, 44, 10, '#d4ecc4'); rr(58, 82, 76, 6, 3, '#7c8f74'); rr(58, 96, 48, 6, 3, '#7c8f74');
    g.strokeStyle = '#9aa0a0'; g.lineWidth = 3; g.beginPath(); g.moveTo(126, 104); g.lineTo(131, 109); g.lineTo(140, 98); g.stroke();
    rr(12, 280, 136, 26, 13, '#ffffff');
  }
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}
const TEX = { call: screenTex('call'), chat: screenTex('chat') };
const phone = grp(antonio.handR, [0, -0.07, 0.035]);
const phoneBody = grp(phone);
mesh(new THREE.BoxGeometry(0.085, 0.17, 0.013), clay('#1f2326', { roughness: 0.3 }), phoneBody, [0, 0, 0]);
const screenMat = new THREE.MeshBasicMaterial({ map: TEX.chat });
mesh(new THREE.PlaneGeometry(0.076, 0.156), screenMat, phoneBody, [0, 0, 0.0068], { cast: false });

const comercial = makePerson({
  skin: '#e6b48f', trousers: '#3f4d46', boots: '#2b211b', shirt: '#2f4a3a', sleeve: '#2f4a3a', jacket: true, lapel: '#263d30', tie: '#b98a2e',
  brow: '#3b2a1e', hair: '#3b2a1e', glasses: true, iris: '#5a3a22',
});
const folder = grp(comercial.handL, [0, -0.09, 0.03]);
mesh(new THREE.BoxGeometry(0.03, 0.31, 0.25), clay('#e2b04a', { roughness: 0.6 }), folder, [0, 0, 0]);
mesh(new THREE.BoxGeometry(0.032, 0.05, 0.08), clay('#2f4a3a'), folder, [0, 0.07, 0]);

// ---------- pose ----------
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function setFace(P, f, t) {
  const ph = (t + (P === antonio ? 0 : 1.3)) % 2.9;
  const blink = ph < 0.13 ? Math.sin((ph / 0.13) * Math.PI) : 0;
  const l0 = f.lids ?? 0.15;
  const lids = clamp(l0 + blink * (1 - l0));
  const sur = f.surprise ?? 0, sad = f.sad ?? 0, smile = f.smile ?? 0;
  for (const E of P.eyes) {
    E.pupil.position.set((f.gx ?? 0) * 0.013, (f.gy ?? 0) * 0.013, 0.028);
    E.lid.rotation.set(lerp(-1.3, 1.62, lids * (1 - sur * 0.6)), 0, -E.s * sad * 0.3);
    E.lowLid.rotation.x = -Math.max(0, smile) * 0.35;
    E.brow.position.y = 0.065 + sur * 0.024 + sad * 0.006 - (f.frown ?? 0) * 0.01;
    E.brow.rotation.z = Math.PI / 2 + E.s * (-sad * 0.45 + (f.frown ?? 0) * 0.35);
    E.e.scale.setScalar(1 + sur * 0.15);
  }
  const open = clamp((f.open ?? 0) + sur * 0.8);
  P.mouthArc.scale.set(1 - open * 0.3, Math.abs(smile) < 0.08 ? 0.08 : -smile, 1);
  P.mouthArc.position.y = -0.012 * smile;
  P.mouthHole.scale.set(1 - sur * 0.3 + Math.max(0, smile) * 0.2, 0.12 + open * 0.95, 0.5);
}
function walkFeet(phase, stride) {
  const s = Math.sin(phase), c = Math.cos(phase);
  return { L: V(0.13, -0.8 + Math.max(0, c) * 0.09, s * stride), R: V(-0.13, -0.8 + Math.max(0, -c) * 0.09, -s * stride) };
}
const _w = new THREE.Vector3(), _hw = new THREE.Vector3();
function pose(P, p, t) {
  P.root.visible = true;
  P.root.position.set(...p.pos);
  P.root.rotation.y = p.rotY ?? 0;
  const breathe = Math.sin(t * 1.9 + (P === antonio ? 0 : 1)) * 0.012;
  const bob = p.walk ? Math.abs(Math.sin(p.walkPh)) * 0.03 : 0;
  const crouch = p.crouch ?? 0;
  P.pelvis.position.set(p.sway ?? 0, 0.86 + bob - (p.slump ?? 0) * 0.03 - crouch * 0.28, 0);
  P.pelvis.rotation.z = -(p.sway ?? 0) * 0.6;
  P.torso.rotation.set((p.lean ?? 0) + (p.slump ?? 0) * 0.18, p.twist ?? 0, (p.sway ?? 0) * 0.9);
  P.torso.scale.set(1, 1 + breathe + (p.sigh ?? 0) * 0.05, 1);
  P.neck.rotation.set((p.headPitch ?? 0) + (p.slump ?? 0) * 0.25, p.headYaw ?? 0, p.headRoll ?? 0);
  const feet = p.walk ? walkFeet(p.walkPh, 0.2) : { L: V(0.14 - (p.sway ?? 0), -0.8 + crouch * 0.28, 0.02 + crouch * 0.1), R: V(-0.14 - (p.sway ?? 0), -0.8 + crouch * 0.28, -0.04 - crouch * 0.1) };
  solveIK(P.legL, feet.L, V(0, 0, 1));
  solveIK(P.legR, feet.R, V(0, 0, 1));
  P.root.updateMatrixWorld(true);
  const toTorso = (v) => (p.world ? P.torso.worldToLocal(_w.copy(v)).clone() : v);
  const swing = p.walk ? Math.sin(p.walkPh) * 0.16 : 0;
  const restL = V(0.33, 0.07, 0.07 + swing), restR = V(-0.33, 0.07, 0.07 - swing);
  solveIK(P.armL, p.handL ? toTorso(p.handL) : restL, p.poleL ?? V(0.5, -0.3, -1));
  solveIK(P.armR, p.handR ? toTorso(p.handR) : restR, p.poleR ?? V(-0.5, -0.3, -1));
  P.handL.rotation.set(...(p.handRotL ?? [0, 0, 0]));
  P.handR.rotation.set(...(p.handRotR ?? [0, 0, 0]));
  setFace(P, p.face ?? {}, t);
  P.root.updateMatrixWorld(true);
  if (P === antonio) {
    phone.visible = p.phone !== false;
    screenMat.map = TEX[p.screen ?? 'chat'];
    // la pantalla mira a la cara (o a la sien en la oreja)
    P.head.getWorldPosition(_hw);
    if (p.phoneAim) _hw.add(p.phoneAim);
    phone.lookAt(_hw);
    phone.updateMatrixWorld(true);
  }
}
const headWorld = (P) => { P.head.getWorldPosition(_hw); return _hw.clone(); };
const H_LOOK = V(-0.06, 0.38, 0.38);
const H_EAR = V(-0.24, 0.79, 0.09);
const H_HIP_L = V(0.27, 0.12, 0.02), H_HIP_R = V(-0.27, 0.12, 0.02);

// ---------- oficina (plano E) ----------
const office = grp(scene, [100, 0, 0]);
const wallMat = flat('#e7dcc3');
mesh(new THREE.PlaneGeometry(8, 5), wallMat, office, [0, 2.5, -1.2], { cast: false });
mesh(new THREE.PlaneGeometry(8, 8), flat('#7a5a3e'), office, [0, 0, 0], { rot: [-Math.PI / 2, 0, 0], cast: false });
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
const deskMat = flat('#8a5d3b');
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

// ---------- planos ----------
const CUTS = [
  ['A1', 0], ['A2', 2.5], ['B1', 4.6], ['B2', 7.5], ['B3', 10.6], ['C1', 13.0], ['C2', 15.5], ['C3', 16.8],
  ['D1', 18.0], ['D2', 20.2], ['D3', 21.3], ['D4', 22.5], ['E1', 23.7], ['E2', 26.0], ['F', 28.2], ['END', 36],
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
function farmOn(s, az, autumn) {
  farm.visible = true; office.visible = false; clouds.visible = true;
  applySky(s, az, V(0, 1, 0));
  cloudMat.color.copy(s.mid).lerp(col('#ffffff'), 0.6 - s.stars * 0.5);
  cloudMat.emissive.copy(cloudMat.color).multiplyScalar(0.55 - s.stars * 0.35);
  setAutumn(autumn);
}
const REST_R = V(-0.33, 0.07, 0.1);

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
const VALVE = V(1.2, 0.82, -0.9);
function stateB(t) {
  farmOn(mixSky('dawn', 'day', 0.65), 0.8, 0); updateLeaves(t, false);
  comercial.root.visible = false;
  if (t < 7.5) {
    const lt = t - 4.6, turn = lt * 1.6;
    valveWheel.rotation.z = turn * 0.5;
    const shake = t > 6.6 && t < 7.4 ? Math.sin((t - 6.6) * 14) * 0.25 * Math.sin(((t - 6.6) / 0.8) * Math.PI) : 0;
    pose(antonio, {
      pos: [1.2, 0, -1.38], rotY: 0.1, phone: false, world: true, crouch: 0.35, lean: 0.4,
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
  pipe.visible = false;
  const lt = t - 18;
  const arrive = ramp(lt, 0, 2.1);
  const from = V(0.7, 0, -7.5), to = V(0.34, 0, 0.1);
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
  farm.visible = false; office.visible = true; clouds.visible = false;
  antonio.root.visible = false; comercial.root.visible = false; fallLeaves.visible = false;
  applySky(mixSky('day', 'day', 0), 0.6, V(100, 0.8, -0.5));
  sunDisc.visible = false;
  sun.position.set(100 + 3, 6, 6); sun.target.position.set(100, 0.8, -0.5); sun.intensity = 1.4; sun.color.set('#ffe6c2');
  hemi.intensity = 0.8; hemi.color.set('#f2e6cf'); hemi.groundColor.set('#5a4330');
  officeLight.intensity = 3.5;
  scene.fog.color.set('#e7dcc3');
  updateOffice(t, t - 23.7, 4.5);
}
function stateF(t) {
  farmOn(mixSky('sunset', 'sunset', 0), 0.05, 0.35); updateLeaves(t, false);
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
    case 'A1': return setCam([lerp(1.4, 0.7, k), lerp(3.4, 1.9, k), lerp(8, 5.2, k)], [0, lerp(1.4, 1.55, k), 0], t);
    case 'A2': return camAround(antonio, lerp(2.0, 1.8, k), 0.35, 0.02, 0.3, t);
    case 'B1': return setCam([lerp(2.4, 2.25, k), 1.35, lerp(1.5, 1.3, k)], [1.15, lerp(1.6, 1.65, k), -1.3], t);
    case 'B2': return setCam([lerp(-1.0, -0.9, k), 1.6, lerp(1.75, 1.6, k)], [-0.05, 1.78, 0], t);
    case 'B3': return camAround(antonio, lerp(1.9, 1.7, k), 0.45, 0.0, 0.3, t);
    case 'C1': return setCam([-1.3, 1.9, lerp(5.6, 5.2, k)], [0.1, 1.75, 0], t, 0.002);
    case 'C2': {
      const h = headWorld(antonio), ph = new THREE.Vector3(); phone.getWorldPosition(ph);
      const ry = antonio.root.rotation.y;
      const right = V(-Math.cos(ry), 0, Math.sin(ry)), back = V(-Math.sin(ry), 0, -Math.cos(ry));
      const c = h.clone().addScaledVector(right, lerp(0.42, 0.36, k)).addScaledVector(back, 0.18).add(V(0, 0.12, 0));
      return setCam([c.x, c.y, c.z], [ph.x, ph.y, ph.z], t, 0.002);
    }
    case 'C3': return camAround(antonio, lerp(1.8, 1.6, k), 0.2, -0.45, 0.05, t);
    case 'D1': return setCam([lerp(1.25, 1.1, k), 1.6, lerp(3.4, 3.15, k)], [lerp(0.15, 0.05, k), 1.7, lerp(-3.0, -1.0, k)], t);
    case 'D2': return camAround(antonio, lerp(2.1, 1.9, k), -0.35, 0.05, 0.32, t);
    case 'D3': return setCam([lerp(-0.55, -0.45, k), 1.35, lerp(2.0, 1.8, k)], [0.0, 1.62, 0], t);
    case 'D4': return setCam([lerp(0.25, 0.1, k), 1.5, lerp(3.0, 2.7, k)], [0.0, 1.78, 0], t);
    case 'E1': return setCam([100 + lerp(0.55, 0.3, k), lerp(1.55, 1.35, k), lerp(1.35, 0.85, k)], [100 - 0.05, 0.85, -0.5], t, 0.002);
    case 'E2': return setCam([100 + lerp(0.2, 0.08, k), lerp(1.12, 1.05, k), lerp(0.25, 0.1, k)], [100 - 0.2, 0.84, -0.5], t, 0.0015);
    case 'F': return setCam([lerp(0.12, 0.06, k), lerp(2.2, 2.15, k), lerp(2.9, 2.6, k)], [0.1, 1.55, -10], t, 0.002);
  }
}
window.renderAt = function (t) {
  const { id, lt, dur } = cutAt(t);
  fallLeaves.visible = true; pipe.visible = true;
  const seg = id[0];
  ({ A: stateA, B: stateB, C: stateC, D: stateD, E: stateE, F: stateF })[seg](t);
  scene.updateMatrixWorld(true);
  camera_(id, lt, dur, t);
  renderer.render(scene, camera);
};
window.__ready = true;
