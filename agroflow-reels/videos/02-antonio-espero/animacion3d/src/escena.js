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
renderer.toneMappingExposure = 1.05;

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
  day: { top: '#4f8fd0', mid: '#cfe4f1', bot: '#dccfae', sun: '#fff4e0', si: 2.4, hs: '#d4e6ff', hg: '#6b5a3a', hi: 0.9, fog: '#d6e2e6', elev: 0.75, glow: 0.4, stars: 0 },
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
mesh(new THREE.CylinderGeometry(0.03, 0.03, 0.3, 10), clay('#6b6b62'), valve, [0, 0.15, 0]);
mesh(new THREE.TorusGeometry(0.1, 0.022, 8, 18), clay('#b23a2a', { roughness: 0.6 }), valve, [0, 0.3, 0], { rot: [Math.PI / 2, 0, 0] });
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
function makeLimb(parent, pos, a, b, rA, rB, mat, endMat, endR) {
  const root = grp(parent, pos);
  const upper = grp(root);
  mesh(new THREE.CapsuleGeometry(rA, a - rA, 6, 12), mat, upper, [0, -a / 2, 0]);
  const lower = grp(upper, [0, -a, 0]);
  mesh(new THREE.CapsuleGeometry(rB, b - rB, 6, 12), mat, lower, [0, -b / 2, 0]);
  const end = grp(lower, [0, -b, 0]);
  if (endMat) mesh(new THREE.SphereGeometry(endR, 14, 10), endMat, end, [0, -endR * 0.4, 0]);
  return { root, upper, lower, end, a, b };
}
const _v1 = new THREE.Vector3(), _v2 = new THREE.Vector3(), _v3 = new THREE.Vector3(), _qi = new THREE.Quaternion();
// IK de dos huesos; target y pole en coordenadas del padre de root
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
  const elbow = _v3.copy(u).multiplyScalar(x).addScaledVector(p, h); // relativo a S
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
  const bootMat = clay(o.boots, { roughness: 0.6 });
  P.legL = makeLimb(P.pelvis, [0.11, 0, 0], 0.41, 0.4, 0.095, 0.085, legMat);
  P.legR = makeLimb(P.pelvis, [-0.11, 0, 0], 0.41, 0.4, 0.095, 0.085, legMat);
  for (const L of [P.legL, P.legR]) mesh(new THREE.SphereGeometry(0.09, 14, 10), bootMat, L.end, [0, -0.02, 0.05], { scale: [1, 0.7, 1.6] });
  mesh(new THREE.SphereGeometry(0.2, 18, 12), legMat, P.pelvis, [0, 0.02, 0], { scale: [1.05, 0.55, 0.8] });
  P.torso = grp(P.pelvis, [0, 0.02, 0]);
  const shirt = o.shirtTex ? clay('#ffffff', { map: o.shirtTex }) : clay(o.shirt);
  P.shirtMat = shirt;
  const bw = o.belly ? 1 : 0.86;
  const prof = [[0.001, -0.04], [0.19, -0.035], [0.26 * bw, 0.05], [0.29 * bw, 0.17], [0.28 * bw, 0.3], [0.255, 0.42], [0.24, 0.5], [0.19, 0.58], [0.09, 0.635], [0.001, 0.645]].map(([r, y]) => new THREE.Vector2(r, y));
  P.chest = mesh(new THREE.LatheGeometry(prof, 28), shirt, P.torso, [0, 0, 0], { scale: [1, 1, 0.84] });
  if (o.collar) mesh(new THREE.CylinderGeometry(0.09, 0.12, 0.08, 14), clay(o.collar), P.torso, [0, 0.6, 0]);
  if (o.tie) mesh(new THREE.BoxGeometry(0.05, 0.22, 0.02), clay(o.tie), P.torso, [0, 0.47, 0.165], { rot: [-0.15, 0, 0] });
  const armMat = o.sleeve ? clay(o.sleeve) : shirt;
  const skin = clay(o.skin, { roughness: 0.7 });
  P.skin = skin;
  P.armL = makeLimb(P.torso, [0.27, 0.5, 0], 0.26, 0.25, 0.07, 0.062, armMat, skin, 0.065);
  P.armR = makeLimb(P.torso, [-0.27, 0.5, 0], 0.26, 0.25, 0.07, 0.062, armMat, skin, 0.065);
  // cabeza
  P.neck = grp(P.torso, [0, 0.6, 0]);
  mesh(new THREE.CylinderGeometry(0.06, 0.07, 0.1, 10), skin, P.neck, [0, 0.03, 0]);
  P.head = grp(P.neck, [0, 0.21, 0]); P.head.scale.setScalar(1.18);
  const HR = 0.19;
  mesh(new THREE.SphereGeometry(HR, 28, 20), skin, P.head, [0, 0, 0], { scale: [0.95, 1.02, 0.95] });
  mesh(new THREE.SphereGeometry(0.045, 12, 10), skin, P.head, [0, -0.01, HR * 0.95], { scale: [0.9, 1.1, 1] }); // nariz
  for (const s of [-1, 1]) {
    mesh(new THREE.SphereGeometry(0.04, 10, 8), skin, P.head, [s * HR * 0.93, -0.01, 0], { scale: [0.5, 1, 0.8] }); // orejas
    mesh(new THREE.SphereGeometry(0.035, 10, 8), clay('#e08a7a', { roughness: 0.9 }), P.head, [s * 0.1, -0.045, HR * 0.8], { scale: [1, 0.7, 0.4], cast: false }); // mejillas
  }
  // ojos
  P.eyes = [];
  for (const s of [-1, 1]) {
    const e = grp(P.head, [s * 0.068, 0.035, HR * 0.84]);
    mesh(new THREE.SphereGeometry(0.036, 16, 12), clay('#fbf7ef', { roughness: 0.35 }), e, [0, 0, 0], { cast: false });
    const pupil = mesh(new THREE.SphereGeometry(0.019, 12, 10), clay('#1d1a17', { roughness: 0.2 }), e, [0, 0, 0.026], { cast: false });
    const lid = mesh(new THREE.SphereGeometry(0.041, 16, 8, 0, Math.PI * 2, 0, Math.PI / 2), skin, e, [0, 0, 0], { cast: false });
    const brow = mesh(new THREE.CapsuleGeometry(0.012, 0.05, 4, 8), clay(o.brow), e, [0, 0.06, 0.01], { rot: [0, 0, Math.PI / 2], cast: false });
    P.eyes.push({ e, pupil, lid, brow, s });
  }
  // boca
  P.mouth = grp(P.head, [0, -0.085, HR * 0.86]);
  P.mouthArc = mesh(new THREE.TorusGeometry(0.04, 0.009, 6, 16, Math.PI), clay('#5a2a22'), P.mouth, [0, 0, 0], { cast: false });
  P.mouthHole = mesh(new THREE.SphereGeometry(0.03, 14, 10), clay('#3a1612', { roughness: 0.9 }), P.mouth, [0, 0, -0.008], { scale: [1, 0.2, 0.5], cast: false });
  if (o.moustache) {
    for (const s of [-1, 1]) mesh(new THREE.CapsuleGeometry(0.022, 0.06, 4, 10), clay(o.moustache), P.head, [s * 0.04, -0.055, HR * 0.93], { rot: [0, s * 0.35, Math.PI / 2 + s * 0.25], cast: false });
  }
  if (o.cap) {
    const capMat = clay(o.cap, { roughness: 0.75 });
    mesh(new THREE.SphereGeometry(HR * 1.04, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), capMat, P.head, [0, 0.075, 0], { scale: [1, 0.85, 1] });
    mesh(new THREE.CylinderGeometry(0.15, 0.17, 0.016, 20, 1, false, -0.95, 1.9), capMat, P.head, [0, 0.085, 0.06], { rot: [0.12, 0, 0], scale: [1, 1, 1.25] });
    mesh(new THREE.SphereGeometry(0.018, 8, 6), capMat, P.head, [0, 0.075 + HR * 0.88, 0]);
    // pelo canoso bajo la gorra
    const hair = clay(o.hair);
    mesh(new THREE.SphereGeometry(HR * 1.0, 24, 16), hair, P.head, [0, -0.015, -0.03], { scale: [1.02, 1, 1], cast: false });
    for (const s of [-1, 1]) mesh(new THREE.SphereGeometry(0.05, 10, 8), hair, P.head, [s * HR * 0.85, 0.02, -0.03], { scale: [0.5, 1, 1], cast: false });
  } else if (o.hair) {
    const hair = clay(o.hair, { roughness: 0.6 });
    mesh(new THREE.SphereGeometry(HR * 1.05, 24, 12, 0, Math.PI * 2, 0, Math.PI / 1.9), hair, P.head, [0, 0.02, -0.01], { scale: [1, 0.85, 1.02] });
    mesh(new THREE.SphereGeometry(0.07, 12, 8), hair, P.head, [0.06, 0.14, 0.1], { scale: [1.6, 0.6, 1] });
  }
  if (o.glasses) {
    const gm = clay('#222', { roughness: 0.4 });
    for (const s of [-1, 1]) mesh(new THREE.TorusGeometry(0.042, 0.007, 6, 18), gm, P.head, [s * 0.068, 0.035, HR * 0.97], { cast: false });
    mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.05, 6), gm, P.head, [0, 0.04, HR * 0.98], { rot: [0, 0, Math.PI / 2], cast: false });
  }
  return P;
}

const antonio = makePerson({
  skin: '#d79e78', trousers: '#70724c', boots: '#5a3b24', shirtTex: checkerTex('#b5483a', '#e8cf9e', '#3b1d18'),
  brow: '#d8d2c6', moustache: '#dcd6cb', cap: '#3d6b35', hair: '#aaa59c', belly: true,
});
// móvil
const phone = grp(antonio.armR.end, [0, -0.06, 0.02]);
mesh(new THREE.BoxGeometry(0.075, 0.15, 0.014), clay('#1f2326', { roughness: 0.35 }), phone, [0, 0, 0]);
const screen = mesh(new THREE.PlaneGeometry(0.064, 0.132), new THREE.MeshBasicMaterial({ color: 0x9fd0e8 }), phone, [0, 0, 0.0075], { cast: false });

const comercial = makePerson({
  skin: '#e2b08c', trousers: '#4a5a52', boots: '#2b211b', shirt: '#2f4a3a', sleeve: '#2f4a3a', collar: '#f2efe6', tie: '#b98a2e',
  brow: '#3b2a1e', hair: '#3b2a1e', glasses: true,
});
const folder = grp(comercial.armL.end, [0, -0.08, 0.02]);
mesh(new THREE.BoxGeometry(0.03, 0.3, 0.24), clay('#e2b04a', { roughness: 0.6 }), folder, [0, 0, 0]);

// ---------- pose ----------
const V = (x, y, z) => new THREE.Vector3(x, y, z);
function setFace(P, f, t) {
  const blink = (() => {
    // parpadeos deterministas cada ~2,7 s
    const ph = (t + (P === antonio ? 0 : 1.3)) % 2.7;
    return ph < 0.12 ? Math.sin((ph / 0.12) * Math.PI) : 0;
  })();
  const lids = clamp((f.lids ?? 0.15) + blink * (1 - (f.lids ?? 0.15)));
  for (const E of P.eyes) {
    E.pupil.position.set((f.gx ?? 0) * 0.012, (f.gy ?? 0) * 0.012, 0.026);
    E.lid.rotation.set(lerp(-1.25, 1.62, lids), 0, -E.s * (f.sad ?? 0) * 0.3);
    const sur = f.surprise ?? 0;
    E.brow.position.y = 0.06 + sur * 0.022 - (f.frown ?? 0) * 0.01;
    E.brow.rotation.z = Math.PI / 2 + E.s * (-(f.sad ?? 0) * 0.45 + (f.frown ?? 0) * 0.35);
    E.brow.position.y += (f.sad ?? 0) * 0.008;
    E.e.scale.setScalar(1 + sur * 0.15);
  }
  const smile = f.smile ?? 0, open = clamp((f.open ?? 0) + (f.surprise ?? 0) * 0.8);
  P.mouthArc.scale.set(1 - open * 0.3, Math.abs(smile) < 0.08 ? 0.08 : -smile, 1);
  P.mouthArc.position.y = smile > 0 ? 0.012 * smile : 0.02 * -smile * 0 - 0.012 * smile;
  P.mouthHole.scale.set(1 - (f.surprise ?? 0) * 0.3, 0.15 + open * 1.0, 0.5);
}
function walkFeet(P, phase, stride, side) {
  const s = Math.sin(phase), c = Math.cos(phase);
  return {
    L: V(0.12 * side + 0.01, -0.8 + Math.max(0, c) * 0.08 * (stride > 0 ? 1 : 0), s * stride),
    R: V(-0.12 * side - 0.01, -0.8 + Math.max(0, -c) * 0.08 * (stride > 0 ? 1 : 0), -s * stride),
  };
}
const _w = new THREE.Vector3();
function pose(P, p, t) {
  P.root.position.set(...p.pos);
  P.root.rotation.y = p.rotY ?? 0;
  const breathe = Math.sin(t * 1.9 + (P === antonio ? 0 : 1)) * 0.012;
  const bob = p.walk ? Math.abs(Math.sin(p.walkPh)) * 0.03 : 0;
  P.pelvis.position.y = 0.86 + bob - (p.slump ?? 0) * 0.03;
  P.torso.rotation.set((p.lean ?? 0) + (p.slump ?? 0) * 0.18, p.twist ?? 0, p.tilt ?? 0);
  P.torso.scale.set(1, 1 + breathe + (p.sigh ?? 0) * 0.05, 1);
  P.neck.rotation.set((p.headPitch ?? 0) + (p.slump ?? 0) * 0.25, p.headYaw ?? 0, p.headRoll ?? 0);
  // piernas
  const feet = p.walk ? walkFeet(P, p.walkPh, 0.18, 1) : { L: V(0.13, -0.8, 0.02), R: V(-0.13, -0.8, -0.02) };
  solveIK(P.legL, feet.L, V(0, 0, 1));
  solveIK(P.legR, feet.R, V(0, 0, 1));
  // brazos (objetivos en coordenadas del torso)
  P.root.updateMatrixWorld(true);
  const toTorso = (v) => (p.world ? P.torso.worldToLocal(_w.copy(v)).clone() : v);
  const swing = p.walk ? Math.sin(p.walkPh) * 0.16 : 0;
  const restL = V(0.33, 0.06, 0.06 + swing), restR = V(-0.33, 0.06, 0.06 - swing);
  solveIK(P.armL, p.handL ? toTorso(p.handL) : restL, p.poleL ?? V(0.5, -0.3, -1));
  solveIK(P.armR, p.handR ? toTorso(p.handR) : restR, p.poleR ?? V(-0.5, -0.3, -1));
  if (p.phoneRot) phone.rotation.set(...p.phoneRot);
  setFace(P, p.face ?? {}, t);
}
// puntos útiles (coordenadas del torso de Antonio)
const H_LOOK = V(-0.08, 0.36, 0.4);   // móvil delante del pecho, mirándolo
const H_EAR = V(-0.27, 0.78, 0.07);     // móvil en la oreja
const H_HIP_L = V(0.25, 0.12, 0.02), H_HIP_R = V(-0.25, 0.12, 0.02);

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
const SHOTS = [
  { id: 'A', start: 0 }, { id: 'B', start: 4.6 }, { id: 'C', start: 13.0 },
  { id: 'D', start: 18.0 }, { id: 'E', start: 23.7 }, { id: 'F', start: 28.2 }, { id: 'END', start: 36 },
];
function shotAt(t) {
  for (let i = SHOTS.length - 2; i >= 0; i--) if (t >= SHOTS[i].start) return { s: SHOTS[i], lt: t - SHOTS[i].start, dur: SHOTS[i + 1].start - SHOTS[i].start };
  return { s: SHOTS[0], lt: t, dur: 4.6 };
}
function setCam(pos, look) { camera.position.set(...pos); camera.lookAt(...look); }
const talk = (t, a = 1) => (0.25 + 0.75 * Math.abs(Math.sin(t * 11) * Math.sin(t * 4.3 + 1))) * a;

function frameA(t, lt) {
  farm.visible = true; office.visible = false;
  applySky(mixSky('dawn', 'dawn', 0), 0.5, V(0, 1, 0));
  setAutumn(0); updateLeaves(t, false);
  comercial.root.visible = false; antonio.root.visible = true;
  const lower = ramp(lt, 2.3, 3.0);
  pose(antonio, {
    pos: [0, 0, 0], rotY: 0.15,
    handR: H_LOOK.clone().lerp(V(-0.3, 0.1, 0.12), lower), poleR: V(-0.6, -0.6, -0.4),
    phoneRot: [-0.2, 0, 0],
    headPitch: lerp(0.38, -0.08, ramp(lt, 2.4, 3.1)), headYaw: lerp(0, -0.35, ramp(lt, 2.6, 3.4)),
    sigh: Math.sin(clamp((lt - 3.0) / 1.2) * Math.PI),
    face: { gx: lerp(0, -0.6, ramp(lt, 2.6, 3.2)), gy: lerp(-0.8, 0.1, ramp(lt, 2.4, 3.0)), lids: lerp(0.35, 0.3, ramp(lt, 2.5, 3)) + 0.25 * Math.sin(clamp((lt - 3.1) / 0.9) * Math.PI), smile: -0.35, sad: 0.35 },
  }, t);
  setCam([lerp(0.6, 0.25, smooth(lt / 4.6)), lerp(1.55, 1.6, lt / 4.6), lerp(5.2, 3.3, smooth(lt / 4.6))], [0, 1.3, 0]);
}
function frameB(t, lt) {
  farm.visible = true; office.visible = false;
  applySky(mixSky('dawn', 'day', 0.65), 0.8, V(0, 1, 0));
  setAutumn(0); updateLeaves(t, false);
  comercial.root.visible = false;
  const up = ramp(lt, 0.15, 0.7), down = ramp(lt, 7.6, 8.2);
  const ear = up * (1 - down);
  const nod = lt > 6.3 && lt < 7.3 ? Math.sin((lt - 6.3) * Math.PI * 3) * 0.12 : 0;
  const talking = lt > 0.6 && lt < 5.9;
  const gest = lt > 1.2 && lt < 5.6 ? Math.sin(lt * 2.6) : 0;
  pose(antonio, {
    pos: [0, 0, 0], rotY: -0.25,
    handR: V(-0.3, 0.06, 0.1).lerp(H_EAR, ear).add(V(0, 0, 0.18 * down)),
    poleR: V(-0.35, -1, 0.5),
    phoneRot: [0, lerp(0, 1.4, ear), 0],
    handL: lt > 1.2 && lt < 5.8 ? V(0.36, 0.28 + gest * 0.07, 0.3 + gest * 0.04).lerp(V(0.33, 0.04, 0.04), 1 - ramp(lt, 1.2, 1.7) * (1 - ramp(lt, 5.2, 5.8))) : undefined,
    poleL: V(0.8, -0.5, -0.3),
    headYaw: 0.15 + gest * 0.05, headPitch: -0.04 + nod, headRoll: ear * -0.12,
    face: {
      smile: lerp(0.35, 0.95, ramp(lt, 6.1, 6.6)), open: talking ? talk(t, 0.8) : 0,
      lids: lt > 6.2 && lt < 7.5 ? 0.35 : 0.12, gx: 0.3, gy: 0.1, surprise: 0,
    },
  }, t);
  setCam([lerp(0.75, 0.55, lt / 8.4), 1.62, lerp(2.5, 2.15, smooth(lt / 8.4))], [0.05, 1.72, 0]);
}
function frameC(t, lt) {
  farm.visible = true; office.visible = false;
  comercial.root.visible = false;
  const N = 3, cyc = 5 / N;
  const ci = Math.min(N - 1, Math.floor(lt / cyc)), cl = (lt - ci * cyc) / cyc;
  // noche -> amanecer -> día dentro de cada ciclo
  let s;
  if (cl < 0.25) s = mixSky('night', 'night', 0);
  else if (cl < 0.45) s = mixSky('night', 'dawn', smooth((cl - 0.25) / 0.2));
  else s = mixSky('dawn', 'day', smooth((cl - 0.45) / 0.55) * 0.8);
  applySky(s, -0.6 + cl * 1.4, V(0, 1, 0));
  setAutumn(clamp(lt / 5));
  updateLeaves(t, true);
  const sadness = (ci + cl) / N;
  const look = Math.sin(clamp((cl - 0.45) / 0.45) * Math.PI);
  pose(antonio, {
    pos: [0.1, 0, 0.3], rotY: 0.2,
    handR: V(-0.3, 0.06, 0.1).lerp(H_LOOK, look), poleR: V(-0.6, -0.6, -0.4), phoneRot: [-0.2, 0, 0],
    slump: sadness * 0.9, headPitch: 0.15 + look * 0.25,
    face: { smile: lerp(-0.2, -0.9, sadness), sad: lerp(0.3, 1, sadness), lids: lerp(0.3, 0.55, sadness), gy: -0.6, gx: 0 },
  }, t);
  setCam([-0.35, 1.5, 3.0], [0.1, 1.68, 0]);
}
function frameD(t, lt) {
  farm.visible = true; office.visible = false;
  applySky(mixSky('day', 'dawn', 0.3), 0.9, V(0, 1, 0));
  setAutumn(1); updateLeaves(t, false);
  comercial.root.visible = true;
  // el comercial llega andando
  const arrive = ramp(lt, 0, 2.0);
  const cx = lerp(3.2, 0.34, arrive);
  const walking = lt < 2.0;
  const notice = ramp(lt, 1.2, 1.7), sur = Math.sin(clamp((lt - 1.4) / 1.2) * Math.PI), happy = ramp(lt, 2.2, 2.7);
  const shakeOn = ramp(lt, 2.7, 3.2) * (1 - ramp(lt, 5.3, 5.7));
  const shake = Math.sin((lt - 3.1) * 11) * 0.035 * ramp(lt, 3.1, 3.3) * (1 - ramp(lt, 4.8, 5.2));
  const meet = V(-0.03, 1.13 + shake, 0.12);
  phone.visible = false;
  pose(antonio, {
    pos: [-0.34, 0, 0], rotY: lerp(0.3, 0.95, notice),
    world: true,
    handR: shakeOn > 0 ? antonio.root.localToWorld(V(-0.3, 1.0, 0.12)).lerp(meet, shakeOn) : undefined,
    poleR: V(-0.6, -1, -0.2),
    slump: lerp(0.7, 0, notice), headPitch: lerp(0.3, 0, notice), headYaw: lerp(0, 0.15, notice),
    face: { smile: lerp(-0.7, 0.9, happy), sad: lerp(0.8, 0, notice), surprise: sur * (1 - happy), lids: lerp(0.45, 0.1, notice), gx: lerp(0, 0.7, notice) },
  }, t);
  const cpos = [cx, 0, 0.1];
  comercial.root.position.set(...cpos); comercial.root.rotation.y = -1.0; comercial.root.updateMatrixWorld(true);
  pose(comercial, {
    pos: cpos, rotY: lerp(-1.45, -0.95, ramp(lt, 1.6, 2.2)), walk: walking, walkPh: lt * 7.5,
    world: true,
    handL: comercial.root.localToWorld(V(0.24, 0.98, 0.12)),
    poleL: V(1, -0.5, -0.3),
    handR: shakeOn > 0 ? comercial.root.localToWorld(V(-0.3, 1.0, 0.12)).lerp(meet, shakeOn) : undefined,
    poleR: V(-0.6, -1, -0.2),
    headYaw: -0.1,
    face: { smile: 0.75, open: lt > 2.4 && lt < 4.4 ? talk(t, 0.6) : 0, gx: -0.6, lids: 0.12 },
  }, t);
  setCam([lerp(0.4, 0.15, smooth(lt / 5.7)), 1.5, lerp(3.5, 3.0, smooth(lt / 5.7))], [0.05, 1.7, 0]);
}
function frameE(t, lt, dur) {
  farm.visible = false; office.visible = true;
  antonio.root.visible = false; comercial.root.visible = false; fallLeaves.visible = false;
  const s = mixSky('day', 'day', 0); applySky(s, 0.6, V(100, 0.8, -0.5));
  sunDisc.visible = false;
  sun.position.set(100 + 3, 6, 6); sun.target.position.set(100, 0.8, -0.5); sun.intensity = 1.4; sun.color.set('#ffe6c2');
  hemi.intensity = 0.8; hemi.color.set('#f2e6cf'); hemi.groundColor.set('#5a4330');
  officeLight.intensity = 3.5;
  scene.fog.color.set('#e7dcc3');
  updateOffice(t, lt, dur);
  const k = smooth(lt / dur);
  setCam([100 + lerp(0.5, 0.15, k), lerp(1.55, 1.25, k), lerp(1.3, 0.55, k)], [100 - 0.05, 0.82, -0.48]);
}
function frameF(t, lt) {
  farm.visible = true; office.visible = false; fallLeaves.visible = true;
  applySky(mixSky('sunset', 'sunset', 0), 0.05, V(0, 1, 0));
  setAutumn(0.35); updateLeaves(t, false);
  comercial.root.visible = false; antonio.root.visible = true;
  pose(antonio, {
    pos: [0, 0, 0], rotY: Math.PI + 0.12,
    handL: H_HIP_L, handR: H_HIP_R, poleL: V(1, 0, 0), poleR: V(-1, 0, 0),
    headPitch: lerp(0.05, -0.18, ramp(lt, 0.5, 4)), headYaw: lerp(0.1, -0.05, ramp(lt, 1, 6)),
    face: {},
  }, t);
  const k = smooth(lt / 7.8);
  setCam([lerp(0.12, 0.06, k), lerp(2.2, 2.15, k), lerp(2.9, 2.6, k)], [0.1, 1.55, -10]);
}

window.renderAt = function (t) {
  const { s, lt, dur } = shotAt(t);
  fallLeaves.visible = true;
  antonio.root.visible = true; phone.visible = true;
  ({ A: frameA, B: frameB, C: frameC, D: frameD, E: frameE, F: frameF })[s.id](t, lt, dur);
  renderer.render(scene, camera);
};
window.__ready = true;
