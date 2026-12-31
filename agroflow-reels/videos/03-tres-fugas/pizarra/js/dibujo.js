// Lo que se dibuja en la pizarra. Tres tizas: blanca = la distribuidora y la lección, azul = el agua (las ventas), amarilla = tu mano.
// Unidades del mundo (ver aula.js). Cada función devuelve trazos de tiza en orden.
import { Stroke, line, curve, poly, arc, catmull, rng, n1 } from './chalk.js';
import { escribir, ancho } from './letra.js';
import { TAU } from './lib.js';

export const D = { x0: 110, x1: 600, borde: 600, fondo: 1622, cx: 355, rx: 245, ry: 34, suelo: 1658 };
export const FILA = [640, 930, 1220];                         // borde superior de cada fila de texto
export const HOYO = FILA.map(y => y + 95);
const TX = 705;                                               // margen izquierdo de los textos
const B = (o = {}) => ({ w: 5, wob: 1.6, taper: .15, press: 1.22, ...o });
const AZ = (o = {}) => ({ color: 'blue', w: 3.8, wob: 2, taper: .3, press: 1.15, ...o });
const AM = (o = {}) => ({ color: 'yellow', w: 5, wob: 1.4, taper: .15, press: 1.22, ...o });
const elipse = (cx, cy, rx, ry, a0, a1, o) => arc(cx, cy, rx, a0, a1, { ry, rwob: .012, ...o });

// ───────── el depósito: la pared derecha tiene tres grietas
export function partesDeposito() {
  const { x0, x1, borde, fondo, cx, rx, ry, suelo } = D, g = 17, contorno = [];
  contorno.push(elipse(cx, borde, rx, ry, -.35, TAU - .2, B({ w: 5.2 })));
  contorno.push(line(x0, borde + 2, x0 + 1, fondo, B({ w: 5.4 })));
  let y = borde + 2; for (const h of HOYO) { contorno.push(line(x1, y, x1 - 1, h - g, B({ w: 5.4, taper: .05 }))); y = h + g; }
  contorno.push(line(x1 - 1, y, x1 - 1, fondo, B({ w: 5.4 })));
  contorno.push(elipse(cx, fondo, rx, ry + 4, Math.PI - .02, .02, B({ w: 5.4 })));
  const grietas = HOYO.map((h, i) => [[[-3, -16], [-25, -24], [-31, -45], [-52, -55]], [[-3, 15], [-19, 27], [-38, 28], [-47, 47]], [[-34, -26], [-55, -19]]].map(q => poly(q.map(([x, y]) => [x1 + x * (1 + i * .08), h + y]), B({ w: 2.7, taper: .6, wob: .8 }))));
  const sanas = HOYO.map(h => [line(x1, h - g - 5, x1 - 1, h + g + 5, B({ w: 5.4, taper: .02, land: 0 }))]);         // la pared antes de agrietarse
  const linea = [line(60, suelo + 8, 1232, suelo + 4, B({ w: 3.4, press: .9 }))];
  const aros = [840, 1420].map(yy => elipse(cx, yy, rx - 4, ry, Math.PI - .12, Math.PI * .74, B({ w: 2.4, press: .7, specks: .3 })));
  return { contorno, grietas, sanas, linea, aros };
}
export const deposito = () => { const p = partesDeposito(); return [...p.contorno, ...p.grietas.flat(), ...p.linea, ...p.aros]; };
export const nombre = (y = 862) => [...escribir('Tu', D.cx, y, 60, { centro: true, seed: 3, grueso: .1, press: 1.35 }), ...escribir('distribuidora', D.cx, y + 78, 53, { centro: true, seed: 4, grueso: .1, press: 1.35 })];

// ───────── el agua
export function agua(nivel) {
  const { x0, x1, fondo, cx, rx, ry } = D, r = rng(41), s = [];
  for (let y = nivel + 34; y < fondo + 12; y += 40) {
    const hundido = Math.max(0, y - fondo + 26) * 2.2, a = x0 + 15 + hundido + r() * 10, b = x1 - 15 - hundido - r() * 10, k = (r() - .5) * 12;
    s.push(new Stroke(catmull([[a, y + k], [cx, y + 8 - k * .4], [b, y - k]], 10), { kind: 'side', color: 'blue', w: 27, wob: 3, press: 1.02, sideLo: .8, specks: .3, R: 1.5 }));
  }
  for (let y = nivel + 74, i = 0; y < fondo - 20; y += 78, i++) for (let j = 0; j < 2; j++) {
    const L = 70 + r() * 60, x = x0 + 40 + j * 235 + r() * (190 - L), p = []; for (let q = 0; q <= 8; q++) p.push([x + L * q / 8, y + (j ? 26 : 0) + Math.sin(q * 1.55 + i) * 5]);
    s.push(new Stroke(catmull(p, 5), AZ({ w: 3.4, press: 1.3 })));
  }
  s.push(elipse(cx, nivel, rx - 7, ry - 5, Math.PI, TAU, AZ({ w: 2.6, press: .75 })));
  const p = []; for (let q = 0; q <= 26; q++) { const a = Math.PI - Math.PI * q / 26; p.push([cx + Math.cos(a) * (rx - 7), nivel + Math.sin(a) * (ry - 5) + Math.sin(q * 1.3) * 2.6]); }
  s.push(new Stroke(catmull(p, 4), AZ({ w: 5.6, press: 1.35, taper: .1 })));
  return s;
}
// chorros que salen con fuerza (parábolas) hasta el suelo
export function arcos(alcance = [235, 520, 430]) {
  const s = [], r = rng(77);
  HOYO.forEach((h, i) => {
    const H = D.suelo - 6 - h, n = i === 0 ? 3 : 4;
    for (let k = 0; k < n; k++) {
      const off = (k - (n - 1) / 2), R = alcance[i] * (1 + off * .055), p = [[D.x1 - 16, h + off * 6 - 2]];
      for (let q = 0; q <= 22; q++) { const u = q / 22; p.push([D.x1 + 4 + R * u, h + off * 6 + H * u * u]); }
      s.push(new Stroke(catmull(p, 4), AZ({ w: k === 1 ? 4.6 : 3.2, press: k === 1 ? 1.1 : .92, skip: .5, skipWav: 34, wob: 2.4, taper: .2 })));
    }
    for (let k = 0; k < 9; k++) { const u = .35 + r() * .62, x = D.x1 + alcance[i] * u + (r() - .3) * 34, y = h + H * u * u - 12 - r() * 26; s.push(poly([[x, y], [x + 4 + r() * 5, y + 9 + r() * 9]], AZ({ w: 2.4, wob: 0, specks: .2 }))); }
  });
  return s;
}
// chorros flojos que caen pegados al depósito (cuando ya hay texto a la derecha)
export function hilos(activos, goteo = []) {
  const s = [], sep = [74, 52, 31];
  HOYO.forEach((h, i) => {
    if (activos.includes(i)) for (let k = 0; k < 3; k++) {
      const a = sep[i] - k * 8, p = [[D.x1 - 14, h - 5 + k * 5]]; for (let y = 0; y <= D.suelo - 8 - h; y += 14) p.push([D.x1 + 2 + a * (1 - Math.exp(-y / 34)), h - 4 + k * 4 + y]);
      s.push(new Stroke(catmull(p, 3), AZ({ w: k === 1 ? 4.4 : 3, press: k === 1 ? 1.1 : .9, skip: .45, skipWav: 40, wob: 2, taper: .1 })));
    }
    if (goteo.includes(i)) for (const [dx, dy, L] of [[6, 8, 16], [16, 52, 20], [20, 112, 22]]) s.push(poly([[D.x1 + dx, h + dy], [D.x1 + dx + 2, h + dy + L]], AZ({ w: 3.4, wob: 0 })));
  });
  return s;
}
export function charco(xs, ancho = 1) {
  const s = [], y = D.suelo; for (const [x, w] of xs) { s.push(elipse(x, y, w * ancho, 13, -.1, Math.PI + .2, AZ({ w: 3.8 }))); s.push(elipse(x + 6, y - 2, w * .62 * ancho, 7, Math.PI * 1.05, TAU * .96, AZ({ w: 2.6, press: .8 }))); for (const [a, L] of [[-2.2, 26], [-1.6, 32], [-.95, 25]]) s.push(poly([[x + Math.cos(a) * 14, y - 12], [x + Math.cos(a) * (14 + L), y - 12 + Math.sin(a) * L]], AZ({ w: 2.8, taper: .7, wob: .5 }))); }
  return s;
}

// ───────── textos
export function titulo(t = 'Las 3 fugas de ventas', y = 386, alto = 84, color = 'white') {
  const s = escribir(t, 645, y, alto, { centro: true, seed: 9, color, grueso: .115, press: 1.4, junto: .98 });
  return s;
}
export const cabecera = (ls, y = 350, alto = 76) => ls.flatMap((t, k) => escribir(t, TX - 3, y + k * 90, alto, { seed: 9 + k, color: 'yellow', grueso: .115, press: 1.4, junto: .98 }));   // encabeza la lista: mismo margen
export const subrayado = (x0, x1, y, color = 'white') => [curve([[x0, y + 3], [(x0 + x1) / 2, y - 5], [x1, y]], { color, w: 5.2, taper: .4, wob: 2 }), curve([[x0 + 60, y + 17], [(x0 + x1) / 2 + 20, y + 10], [x1 - 70, y + 14]], { color, w: 3.6, taper: .5, wob: 2, press: .9 })];
const FUGAS = [['Nadie hace', 'seguimiento'], ['Consultas en', 'sitios distintos'], ['Presupuestos', 'olvidados']];
const ARREGLO = [['Una fecha para', 'volver a llamar'], ['Una sola lista', ''], ['Un repaso', 'cada lunes']];
export const lineasFuga = i => FUGAS[i].map((t, k) => escribir(t, TX, FILA[i] + 45 + k * 62, 47, { seed: 21 + i * 7 + k, grueso: .115, press: 1.4 }));
export const fuga = i => lineasFuga(i).flat();
export const lineasArreglo = i => ARREGLO[i].filter(Boolean).map((t, k) => escribir(t, TX, FILA[i] + 175 + k * 61, 47, { seed: 61 + i * 7 + k, grueso: .115, press: 1.4, color: 'yellow' }));
export const arreglo = i => lineasArreglo(i).flat();
export const tusVentas = () => [...escribir('tus ventas', 838, 760, 62, { color: 'blue', seed: 14, grueso: .1, press: 1.3 }),
  curve([[930, 792], [880, 846], [768, 868]], AZ({ w: 4.8 })), poly([[800, 838], [764, 869], [806, 890]], AZ({ w: 4.8, wob: .4 }))];

// ───────── dibujos de cada fuga: piezas alrededor de su propio centro, que luego se colocan con mover()
const mover = (ss, k, dx, dy) => { for (const s of ss) { s.pts = s.pts.map(([x, y]) => [x * k + dx, y * k + dy]); s.cum = s.cum.map(v => v * k); s.len *= k; } return ss; };
const redondo = (x, y, w, h, r, o) => { const p = [], q = (cx, cy, a) => { for (let k = 0; k <= 5; k++) p.push([cx + Math.cos(a + k * Math.PI / 10) * r, cy + Math.sin(a + k * Math.PI / 10) * r]); }; q(x + r, y + r, Math.PI); q(x + w - r, y + r, -Math.PI / 2); q(x + w - r, y + h - r, 0); q(x + r, y + h - r, Math.PI / 2); p.push(p[0].slice()); return poly(p, B(o)); };
const agricultor = () => [
  curve([[-66, -26], [-34, -36], [0, -38], [36, -36], [66, -25], [30, -18], [0, -16], [-34, -18], [-66, -26]], B()),
  curve([[-38, -36], [-33, -66], [-12, -79], [14, -79], [34, -65], [39, -36]], B()), curve([[-36, -47], [0, -53], [37, -47]], B({ w: 3.6 })),
  arc(0, -6, 39, -.12, Math.PI + .12, B({ ry: 43 })), curve([[-41, -8], [-48, -2], [-46, 8], [-38, 10]], B({ w: 3.6 })), curve([[41, -8], [48, -2], [46, 8], [38, 10]], B({ w: 3.6 })),
  ...[-15, 15].flatMap(x => [poly([[x, -8], [x, 3]], B({ w: 6.4, wob: 0, press: 1.8 })), poly([[x + .8, -6], [x + .8, 2]], B({ w: 5, wob: 0, press: 1.8 }))]), curve([[1, -2], [5, 7], [-1, 9]], B({ w: 2.8 })),
  curve([[-21, 21], [-12, 14], [0, 17], [12, 14], [21, 21]], B({ w: 7 })), curve([[-7, 27], [0, 29], [8, 27]], B({ w: 2.8 })),
  curve([[-86, 112], [-74, 66], [-34, 46], [0, 54], [34, 46], [74, 66], [86, 112]], B()), poly([[-40, 50], [-36, 110]], B({ w: 3.8 })), poly([[40, 50], [36, 110]], B({ w: 3.8 }))];
const bocadillo = () => [arc(0, 0, 66, 2.35, 2.35 + TAU - .42, B({ ry: 50 })), curve([[-52, 32], [-72, 66], [-28, 45]], B()), ...escribir('?', -19, 29, 62, { seed: 8, grueso: .11, press: 1.3 })];
const telefono = () => [
  curve([[-70, 54], [-60, 6], [-36, -14], [36, -14], [60, 6], [70, 54]], B()), line(-72, 55, 72, 54, B()), arc(0, 21, 23, 0, TAU, B({ w: 4 })), arc(0, 21, 7, 0, TAU, B({ w: 3.4 })),
  curve([[-78, -14], [-84, -38], [-56, -50], [0, -55], [56, -50], [84, -38], [78, -14], [48, -13], [42, -31], [0, -35], [-42, -31], [-48, -13], [-78, -14]], B())];
export const partesPregunta = (y0 = FILA[0]) => ({             // el agricultor pregunta y el teléfono duerme
  agricultor: mover(agricultor(), 1.4, 822, y0 + 276), bocadillo: mover(bocadillo(), 1.08, 1022, y0 + 206), telefono: mover(telefono(), 1.14, 1092, y0 + 440),
  zetas: [[1058, 0, 34], [1106, -34, 45], [1162, -76, 58]].map(([x, y, h], k) => escribir('z', x + 4, y0 + 362 + y, h, { seed: 31 + k, grueso: .1, press: 1.3 })),
});
export const pregunta = y0 => Object.values(partesPregunta(y0)).flat(2);
const movil = () => [redondo(-52, -98, 104, 196, 18, {}), line(-18, -83, 18, -83, B({ w: 3.4 })), redondo(-38, -64, 76, 126, 5, { w: 3.2 }), arc(0, 80, 7, 0, TAU, B({ w: 3.2 })), redondo(-30, -48, 46, 28, 8, { w: 3.2 }), redondo(-16, -4, 46, 28, 8, { w: 3.2 })];
const sobre = () => [poly([[-76, -52], [76, -56], [78, 54], [-74, 57], [-76, -52]], B()), curve([[-74, -49], [-32, -12], [0, 10], [36, -14], [75, -52]], B()), line(-71, 54, -20, 4, B({ w: 3.4 })), line(75, 50, 24, 3, B({ w: 3.4 }))];
const libreta = () => [redondo(-62, -88, 124, 178, 8, {}), ...Array.from({ length: 7 }, (_, k) => arc(-61, -68 + k * 23, 12, .5, 5.6, B({ w: 3.2, ry: 6, specks: .2 }))), ...Array.from({ length: 4 }, (_, k) => line(-34, -50 + k * 30, 42 - (k === 3 ? 34 : 0), -52 + k * 30, B({ w: 3.2 })))];
export const partesDispersas = (y0 = FILA[1]) => ({            // un móvil, un correo y una libreta, cada uno por su lado
  movil: mover(movil(), 1.24, 784, y0 + 282), sobre: mover(sobre(), 1.2, 1094, y0 + 222), libreta: mover(libreta(), 1.16, 1000, y0 + 432),
  dudas: [[886, 236, 62], [1126, 420, 54], [796, 500, 50]].map(([x, y, h], k) => escribir('?', x, y0 + y, h, { seed: 12 + k, grueso: .11, press: 1.3 })),
});
export const dispersas = y0 => Object.values(partesDispersas(y0)).flat(2);
export function partesOlvidados(y0 = FILA[2]) {               // una pila de presupuestos con telaraña
  const pila = [], tela = [], arana = []; let s = pila; const x = 710, h = y0 + 282, w = 318;
  s.push(poly([[x, h], [x + w * .49, h - 50], [x + w, h - 5], [x + w * .5, h + 52], [x, h]], B()));
  for (let k = 1; k <= 8; k++) { const e = k * 15, j = (n1(k * 1.7, 3) - .5) * 16; s.push(poly([[x + j, h + e - 1], [x + w * .5 + j * .5, h + 52 + e], [x + w + j, h - 5 + e]], B({ w: 3.2 }))); }
  s.push(line(x, h, x - 1, h + 120, B({ w: 3.4 })), line(x + w, h - 5, x + w + 1, h + 115, B({ w: 3.4 })));
  for (let k = 0; k < 3; k++) s.push(line(x + 92 + k * 33, h - 11 + k * 10, x + 178 + k * 25, h - 30 + k * 11, B({ w: 3 })));
  s = tela; const cx = 1216, cy = y0 + 142, R = [70, 124, 180, 236], A = [Math.PI * .5, Math.PI * .62, Math.PI * .74, Math.PI * .87, Math.PI];
  for (const a of A) s.push(line(cx, cy, cx + Math.cos(a) * 250, cy + Math.sin(a) * 250 * .9, B({ w: 2.5 })));
  for (const q of R) for (let k = 0; k < A.length - 1; k++) { const a = A[k], b = A[k + 1], m = (a + b) / 2, P = (t, z) => [cx + Math.cos(t) * q * z, cy + Math.sin(t) * q * z * .9]; s.push(curve([P(a, 1), P(m, .88), P(b, 1)], B({ w: 2.3, press: 1.1, specks: .2 }))); }
  s = arana; const ax = 1106, ay = y0 + 420; s.push(line(ax + 4, y0 + 256, ax, ay - 14, B({ w: 2.2 })), arc(ax, ay, 15, 0, TAU * 1.05, B({ w: 6.4 })), arc(ax, ay + 1, 6, 0, TAU, B({ w: 6 })));
  for (const d of [-1, 1]) for (let k = 0; k < 4; k++) { const a = -.75 + k * .5; s.push(curve([[ax + d * 13, ay + a * 10], [ax + d * 32, ay + a * 26 - 10], [ax + d * 43, ay + a * 35 + 8]], B({ w: 2.6, specks: .2 }))); }
  return { pila, tela, arana };
}
export const olvidados = y0 => Object.values(partesOlvidados(y0)).flat();

// ───────── la mano amarilla: primero se equivoca, luego acierta
export const CANO = 150;                                      // x del caño
export const grifo = () => [                                  // un grifo nuevo que echa más agua al depósito
  curve([[6, 470], [52, 469], [96, 471], [146, 487], [170, 527], [172, 566]], AM({ w: 5.4 })), curve([[6, 510], [48, 509], [86, 511], [115, 524], [128, 546], [129, 566]], AM({ w: 5.4 })),
  poly([[117, 568], [184, 567]], AM({ w: 6.4 })), poly([[24, 460], [25, 520]], AM({ w: 4.4 })), poly([[39, 460], [40, 520]], AM({ w: 4.4 })), poly([[76, 468], [76, 442]], AM({ w: 5.4 })), curve([[34, 437], [76, 433], [119, 437]], AM({ w: 8.6 }))];
export function chorroGrifo(nivel) {
  const s = []; for (let k = 0; k < 6; k++) { const p = []; for (let y = 580; y <= nivel - 4; y += 24) p.push([CANO - 17 + k * 7 + Math.sin(y / 60 + k) * 3, y]); s.push(new Stroke(catmull(p, 4), AZ({ w: k % 2 ? 5 : 3.6, press: 1.2, skip: .4, skipWav: 40, taper: .08 }))); }
  const c = CANO; for (const [a, L] of [[-2.6, 48], [-2.1, 38], [-1, 38], [-.5, 50]]) s.push(curve([[c + Math.cos(a) * 34, nivel - 6], [c + Math.cos(a) * (34 + L * .6), nivel - 8 + Math.sin(a) * L], [c + Math.cos(a) * (42 + L), nivel - 6 + Math.sin(a) * L * .6]], AZ({ w: 3.8, taper: .6 }))); return s;
}
export const masPublicidad = () => escribir('¡Más publicidad!', 372, 541, 64, { color: 'yellow', seed: 17, grueso: .115, press: 1.4 });
export function tapon(i) {
  const y = HOYO[i], x = D.x1, s = [];
  for (let k = -3; k <= 3; k++) s.push(line(x - 12 + Math.abs(k), y + k * 7.2, x + 66, y + k * 9.4, AM({ w: 5.6, press: 1.3, wob: .8, taper: .05, bow: 0, specks: .3 })));
  s.push(poly([[x - 18, y - 22], [x + 70, y - 34], [x + 72, y + 33], [x - 18, y + 22], [x - 18, y - 22]], AM({ w: 5.4 })));
  return s;
}
export const hecho = i => [curve([[655, FILA[i] + 158], [667, FILA[i] + 173], [692, FILA[i] + 134]], AM({ w: 5.6, taper: .3 }))];

// ───────── cierre: otra hoja de pizarra con la firma
const FO = { centro: true, grueso: .105, press: 1.4 };
export const firmaNombre = () => escribir('Maykel Espinosa', 645, 860, 88, { ...FO, seed: 11, color: 'yellow' });
export const firma = () => [...escribir('Diagnóstico', 645, 210, 122, { ...FO, seed: 5 }), ...escribir('Comercial Agro', 645, 396, 118, { ...FO, seed: 6, junto: .96 }), ...escribir('Gratuito', 645, 582, 122, { ...FO, seed: 7 }),
  ...subrayado(330, 960, 640, 'yellow'), ...firmaNombre()];
