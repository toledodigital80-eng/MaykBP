import {
  BoxGeometry,
  BufferGeometry,
  CircleGeometry,
  CylinderGeometry,
  DoubleSide,
  ExtrudeGeometry,
  Group,
  LatheGeometry,
  Material,
  Mesh,
  MeshBasicMaterial,
  MeshStandardMaterial,
  CanvasTexture,
  Shape,
  TorusGeometry,
  Vector2,
} from 'three';
import { RoundedBoxGeometry } from 'three/examples/jsm/geometries/RoundedBoxGeometry.js';

export interface Tractor {
  root: Group;
  wheels: { group: Group; radius: number }[];
}

// Colores de la marca (ver @theme en index.css), algo más claros para que se lean sobre fondo oscuro
const COLORS = {
  body: 0x7c9761,
  bodyDark: 0x4b5f37,
  cream: 0xf3efe4,
  tan: 0xc2a48c,
  rubber: 0x24261f,
  metal: 0x3a3d34,
};

function wheel(radius: number, width: number, lugs: number, rubber: Material, hub: Material, hubInner: Material) {
  const g = new Group();
  const w = width / 2;
  const inner = radius * 0.56;
  // Perfil del neumático, girado alrededor del eje de la rueda
  const profile = [
    [inner, -w * 0.8], [radius * 0.8, -w], [radius * 0.93, -w * 0.9], [radius * 0.96, -w * 0.5],
    [radius * 0.96, w * 0.5], [radius * 0.93, w * 0.9], [radius * 0.8, w], [inner, w * 0.8],
  ].map(([x, y]) => new Vector2(x, y));
  const tyre = new Mesh(new LatheGeometry(profile, 40), rubber);
  tyre.rotation.x = Math.PI / 2;
  g.add(tyre);

  const lugGeometry = new BoxGeometry(radius * 0.09, radius * 0.1, width * 0.46);
  for (let i = 0; i < lugs; i++) {
    const side = i % 2 ? 1 : -1;
    const lug = new Mesh(lugGeometry, rubber);
    const a = (i / lugs) * Math.PI * 2;
    lug.position.set(Math.cos(a) * radius * 0.94, Math.sin(a) * radius * 0.94, side * width * 0.2);
    lug.rotation.set(0, side * 0.45, a, 'ZYX');
    g.add(lug);
  }

  const rim = new Mesh(new CylinderGeometry(inner, inner, width * 0.62, 32), hub);
  rim.rotation.x = Math.PI / 2;
  g.add(rim);
  for (const s of [1, -1]) {
    const ring = new Mesh(new TorusGeometry(inner * 0.94, radius * 0.045, 8, 32), hub);
    ring.position.z = s * width * 0.36;
    g.add(ring);
    const cap = new Mesh(new CylinderGeometry(inner * 0.36, inner * 0.44, width * 0.14, 20), hubInner);
    cap.rotation.x = (Math.PI / 2) * s;
    cap.position.z = s * width * 0.36;
    g.add(cap);
    for (let i = 0; i < 6; i++) {
      const a = (i / 6) * Math.PI * 2;
      const bolt = new Mesh(new CylinderGeometry(inner * 0.07, inner * 0.07, width * 0.08, 8), hubInner);
      bolt.rotation.x = Math.PI / 2;
      bolt.position.set(Math.cos(a) * inner * 0.66, Math.sin(a) * inner * 0.66, s * width * 0.34);
      g.add(bolt);
    }
  }
  return g;
}

function fender(inner: number, thickness: number, width: number, from: number, to: number, material: Material) {
  const shape = new Shape();
  shape.absarc(0, 0, inner + thickness, from, to, false);
  shape.absarc(0, 0, inner, to, from, true);
  const geometry = new ExtrudeGeometry(shape, { depth: width, bevelEnabled: true, bevelSize: 0.02, bevelThickness: 0.02, bevelSegments: 2, curveSegments: 24 });
  geometry.translate(0, 0, -width / 2);
  return new Mesh(geometry, material);
}

function shadowTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const ctx = c.getContext('2d')!;
  const gradient = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  gradient.addColorStop(0, 'rgba(0,0,0,0.55)');
  gradient.addColorStop(0.5, 'rgba(0,0,0,0.28)');
  gradient.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 128, 128);
  return new CanvasTexture(c);
}

/** Tractor hecho por código (sin modelos externos). Mira hacia +X y apoya en y = 0. */
export function buildTractor(): Tractor {
  const root = new Group();
  const std = (color: number, roughness: number, metalness = 0) => new MeshStandardMaterial({ color, roughness, metalness });
  const body = std(COLORS.body, 0.42, 0.1);
  const bodyDark = std(COLORS.bodyDark, 0.5, 0.1);
  const cream = std(COLORS.cream, 0.55);
  const tan = std(COLORS.tan, 0.5, 0.1);
  const rubber = std(COLORS.rubber, 0.95);
  const metal = std(COLORS.metal, 0.5, 0.5);
  const glass = new MeshStandardMaterial({ color: 0xcfe0d8, roughness: 0.1, transparent: true, opacity: 0.28, side: DoubleSide, depthWrite: false });
  const light = new MeshStandardMaterial({ color: 0xfff3cf, emissive: 0xffe3a0, emissiveIntensity: 0.9 });
  const amber = new MeshStandardMaterial({ color: 0xe59a3c, emissive: 0xd9822b, emissiveIntensity: 0.6 });

  const add = (geometry: BufferGeometry, material: Material, x: number, y: number, z = 0) => {
    const mesh = new Mesh(geometry, material);
    mesh.position.set(x, y, z);
    root.add(mesh);
    return mesh;
  };

  // Chasis y ejes
  add(new RoundedBoxGeometry(3, 0.34, 0.62, 3, 0.06), metal, 0.25, 0.82);
  const axle = (x: number, y: number, length: number) => {
    add(new CylinderGeometry(0.1, 0.1, length, 14), metal, x, y).rotation.x = Math.PI / 2;
  };
  axle(-0.95, 0.98, 1.9);
  axle(1.35, 0.6, 1.6);

  // Capó, parrilla y faros
  add(new RoundedBoxGeometry(1.95, 0.74, 0.86, 5, 0.16), body, 1.02, 1.36);
  add(new RoundedBoxGeometry(1.7, 0.1, 0.5, 3, 0.05), bodyDark, 1, 1.73);
  add(new RoundedBoxGeometry(0.08, 0.5, 0.62, 3, 0.04), metal, 1.98, 1.33);
  for (let i = 0; i < 4; i++) add(new BoxGeometry(0.04, 0.03, 0.5), bodyDark, 2.03, 1.2 + i * 0.08);
  for (const s of [1, -1]) {
    add(new CylinderGeometry(0.085, 0.085, 0.06, 18), light, 2.02, 1.55, s * 0.23).rotation.z = Math.PI / 2;
    add(new RoundedBoxGeometry(1.25, 0.09, 0.03, 2, 0.012), cream, 1.05, 1.4, s * 0.435);
    for (let i = 0; i < 4; i++) add(new BoxGeometry(0.05, 0.2, 0.03), bodyDark, 1.35 + i * 0.12, 1.18, s * 0.43);
  }
  add(new RoundedBoxGeometry(0.4, 0.36, 0.7, 3, 0.05), metal, 2.02, 0.84);

  // Escape
  add(new CylinderGeometry(0.055, 0.055, 0.9, 14), metal, 0.72, 2.1, 0.3);
  add(new CylinderGeometry(0.085, 0.085, 0.42, 14), metal, 0.72, 2.02, 0.3);

  // Cabina
  add(new RoundedBoxGeometry(1.3, 0.72, 1.12, 4, 0.1), body, -0.62, 1.3);
  const pillar = (x: number, z: number, lean: number) => {
    add(new BoxGeometry(0.075, 1.16, 0.075), bodyDark, x, 2.16, z).rotation.z = lean;
  };
  for (const s of [1, -1]) {
    pillar(-0.04, s * 0.53, 0.07);
    pillar(-1.2, s * 0.53, -0.05);
    add(new BoxGeometry(1.1, 0.98, 0.015), glass, -0.62, 2.16, s * 0.53);
  }
  add(new BoxGeometry(0.015, 0.98, 1), glass, -0.04, 2.16).rotation.z = 0.07;
  add(new BoxGeometry(0.015, 0.98, 1), glass, -1.2, 2.16).rotation.z = -0.05;
  add(new RoundedBoxGeometry(1.55, 0.18, 1.34, 5, 0.08), cream, -0.63, 2.79);
  add(new RoundedBoxGeometry(0.42, 0.14, 0.46, 3, 0.05), tan, -0.78, 1.76);
  add(new RoundedBoxGeometry(0.12, 0.56, 0.46, 3, 0.05), tan, -0.99, 2.04);
  const steering = add(new TorusGeometry(0.17, 0.025, 8, 24), metal, -0.3, 2, 0);
  steering.rotation.set(0, Math.PI / 2, 0);
  steering.rotateX(-0.5);
  add(new CylinderGeometry(0.07, 0.08, 0.13, 16), amber, -1.1, 2.94, 0.42);
  for (const s of [1, -1]) {
    add(new CylinderGeometry(0.05, 0.05, 0.06, 14), light, 0.14, 2.77, s * 0.42).rotation.z = Math.PI / 2;
    add(new BoxGeometry(0.03, 0.03, 0.32), metal, 0.02, 2.42, s * 0.72);
    add(new RoundedBoxGeometry(0.05, 0.3, 0.18, 2, 0.02), metal, 0.02, 2.32, s * 0.9);
    // Peldaños
    add(new BoxGeometry(0.34, 0.04, 0.24), metal, 0.18, 0.62, s * 0.52);
    add(new BoxGeometry(0.34, 0.04, 0.24), metal, 0.18, 0.92, s * 0.55);
  }

  // Ruedas y guardabarros
  const wheels: Tractor['wheels'] = [];
  const addWheel = (x: number, z: number, radius: number, width: number, lugs: number) => {
    const group = wheel(radius, width, lugs, rubber, tan, cream);
    group.position.set(x, radius, z);
    root.add(group);
    wheels.push({ group, radius });
  };
  for (const s of [1, -1]) {
    addWheel(-0.95, s * 0.92, 0.98, 0.5, 26);
    addWheel(1.35, s * 0.78, 0.6, 0.36, 22);
    const rear = fender(1.07, 0.06, 0.56, 0.35, Math.PI * 0.86, body);
    rear.position.set(-0.95, 0.98, s * 0.9);
    root.add(rear);
    const front = fender(0.67, 0.04, 0.34, 0.6, Math.PI * 0.8, bodyDark);
    front.position.set(1.35, 0.6, s * 0.78);
    root.add(front);
  }

  root.traverse((o) => {
    if (o instanceof Mesh) {
      o.castShadow = o.material !== glass;
      o.receiveShadow = o.material !== glass;
    }
  });

  // Sombra de contacto
  const shadow = new Mesh(new CircleGeometry(1, 40), new MeshBasicMaterial({ map: shadowTexture(), transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2;
  shadow.scale.set(2.9, 1.9, 1);
  shadow.position.set(0.2, 0.005, 0);
  root.add(shadow);

  return { root, wheels };
}
