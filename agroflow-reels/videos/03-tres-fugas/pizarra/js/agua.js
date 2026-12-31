// El agua en movimiento: chorros, gotas, charcos, ola, chorro del grifo y cortina que limpia la pizarra.
// Todo es función del tiempo (sin azar ni estado). Se dibuja con líneas y después se "muerde" con el grano de la pizarra, para que parezca la misma tiza.
import { COLORS, n1, h1 } from './chalk.js';
import { GRAIN } from './r2d.js';
import { clamp, lerp, TAU } from './lib.js';
import { D, HOYO, CANO } from './dibujo.js';

const sst = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const RGB = Object.fromEntries(['blue', 'yellow', 'white'].map(k => [k, COLORS[k].map(v => Math.round(v * 255)).join(',')]));

// ───────── el grano: huecos donde la tiza no agarra (misma ley que los trazos fijos), a 2 y a 1 muestras por unidad
const TS = 1024, tejas = {};
function teja(a, n) {
  const id = a + '/' + n; if (tejas[id]) return tejas[id];
  const L = 256 * n, f = 4 / n, thr = .5 + (.55 - a) * 1.15, cv = new OffscreenCanvas(L, L), c = cv.getContext('2d'), im = c.createImageData(L, L), k = .62 + .36 * Math.min(1, a * 1.4);
  for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) {
    let q = 0; for (let j = 0; j < f; j++) for (let i = 0; i < f; i++) q += sst(thr - .07, thr + .07, GRAIN[((y * f + j) % TS) * TS + (x * f + i) % TS]);
    im.data[4 * (y * L + x) + 3] = Math.round(255 * (1 - q / (f * f) * k));
  }
  c.putImageData(im, 0, 0); return tejas[id] = cv;
}
export function morder(c, M, a) {                               // borra del lienzo lo que cae en los huecos del grano
  const n = M[0] > 1 ? 2 : 1, p = c.createPattern(teja(a, n), 'repeat'), k = M[0] / n;
  p.setTransform(new DOMMatrix([k, 0, 0, k, M[4], M[5]]));
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'destination-out'; c.fillStyle = p; c.fillRect(0, 0, c.canvas.width, c.canvas.height); c.restore();
}

// ───────── lista de segmentos [x0, y0, x1, y1, grosor, presión, color]. Dos pasadas, como una barra de tiza: el ancho entero roza y el centro aprieta
const linea = (L, p, w, a = .95, col = 'blue') => { for (let i = 1; i < p.length; i++) L.push([p[i - 1][0], p[i - 1][1], p[i][0], p[i][1], w, a, col]); };
function pasada(c, L, M, gordo, desde) {
  c.setTransform(...M); c.lineCap = 'round'; let ant = '';
  for (const [x0, y0, x1, y1, w, a, col] of L) { if (a < desde) continue; const st = `rgb(${RGB[col]})`; if (st !== ant) c.strokeStyle = ant = st; c.lineWidth = w * gordo; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke(); }
}
export function tizar(dst, tmp, L, M) {
  for (const [gordo, desde, cob] of [[1.12, 0, .4], [.72, .5, .74]]) {
    tmp.setTransform(1, 0, 0, 1, 0, 0); tmp.globalCompositeOperation = 'source-over'; tmp.clearRect(0, 0, tmp.canvas.width, tmp.canvas.height);
    pasada(tmp, L, M, gordo, desde); morder(tmp, M, cob); dst.save(); dst.setTransform(1, 0, 0, 1, 0, 0); dst.drawImage(tmp.canvas, 0, 0); dst.restore();
  }
}

const CAE = H => .46 * Math.sqrt(H / 917);                      // segundos que tarda en caer H unidades
export const caida = i => CAE(D.suelo - 4 - HOYO[i]);

// un chorro. R: alcance en el suelo cuando sale con fuerza · sep: separación cuando cae pegado · k: 0 = arco, 1 = pegado
export function chorro(L, i, t, { R, sep, k, abre, cierra = null, f = 1, n = 3 }) {
  const h = HOYO[i], H = D.suelo - 4 - h, Tf = CAE(H); let fin = null;
  for (let m = 0; m < n; m++) {
    const off = m - (n - 1) / 2, sd = 100 + i * 17 + m * 5.3, centro = m === 1;
    const u1 = clamp((t - abre) / Tf - Math.abs(off) * .03), u0 = cierra == null ? 0 : clamp((t - cierra) / Tf); if (u1 <= u0) continue;
    const P = u => { const y = h + off * 5.2 * (1 - .3 * k) + H * u * u, xa = R * (1 + off * .055) * u, xb = (sep + off * 9) * (1 - Math.exp(-(H * u * u + 60 * u) / 34)); return [D.x1 + 2 + lerp(xa, xb, k) + (n1(u * 7 - t * 4, sd + 2) - .5) * 7 * u, y]; };
    if (u0 === 0) linea(L, [[D.x1 - 15, h + off * 3.6], P(0)], (centro ? 8.6 : 6) * f);
    const N = 30; let a = P(u0);
    for (let q = 1; q <= N; q++) {
      const u = lerp(u0, u1, q / N), b = P(u), I = n1((u * Tf - t) * 10 + sd * 3.1, sd);
      if (I > .2 || u < .12) L.push([a[0], a[1], b[0], b[1], (centro ? 8.4 : 5.8) * f * (.62 + .5 * I), u < .12 ? .9 : I * 1.05, 'blue']);
      a = b;
    }
    if (m === 1 && u1 >= 1 && u0 < 1) fin = P(1);
  }
  if (fin) salpica(L, fin[0], D.suelo - 4, t, .72 + .5 * f, i * 11, f > 1.3 ? 11 : 7);
  return fin;
}
export function salpica(L, x, y, t, f, sd, n = 7) {              // gotitas que rebotan
  for (let j = 0; j < n; j++) {
    const P = .34, z = t / P + j / n + sd * .37, c = Math.floor(z), g = (z - c) * .3, vx = lerp(-210, 230, h1(c * 3 + j, sd)) * f, vy = lerp(170, 330, h1(c * 5 + j, sd + 4)) * f;
    const Q = a => [x + vx * a, y - vy * a + 1150 * a * a]; if (Q(g)[1] < y + 4) linea(L, [Q(g), Q(g + .024)], 5.2);
  }
}
export function charco(L, x, w, t, sd = 0) {                      // charco con una onda que se abre
  if (w < 18) return; const y = D.suelo, q = Math.floor(t * 7.5), e = (rx, ry, a0, a1, g) => { const p = []; for (let i = 0; i <= 18; i++) { const a = lerp(a0, a1, i / 18); p.push([x + Math.cos(a) * rx * (1 + .05 * (n1(i * .5 + q * 3.3, sd) - .5)), y + Math.sin(a) * ry + (n1(i * .8 + q * 2.1, sd + 1) - .5) * 2.4]); } linea(L, p, g); };
  e(w, 13, -.15, Math.PI + .22, 7.4); const u = (t * 1.35 + sd * .29) % 1; e(w * (.25 + .62 * u), 3 + 7 * u, Math.PI * 1.04, TAU * .97, 5.2 * (1.05 - u * .7));
}
// una gota suelta cada tanto: `toca` es el instante en que llega al suelo
export function gota(L, i, t, toca) {
  const h = HOYO[i], H = D.suelo - 4 - h, Tf = CAE(H), u = (t - toca + Tf) / Tf, x = D.x1 + 9;
  if (u > -.7 && u < 0) { const g = 1 + u / .7; linea(L, [[x - 4, h + 6], [x - 2, h + 10 + 13 * g]], 7 + 3 * g); }
  else if (u >= 0 && u < 1) { const y = h + 14 + (H - 14) * u * u; linea(L, [[x + 2 * u, y - 12 - 34 * u], [x + 2 * u, y]], 8.4); }
  else if (u >= 1 && t - toca < .2) { const g = t - toca; for (const [vx, vy] of [[-150, 190], [-60, 250], [80, 240], [160, 180]]) { const Q = a => [x + vx * a, D.suelo - 6 - vy * a + 1150 * a * a]; linea(L, [Q(g), Q(g + .024)], 5); } }
}

// ───────── dentro del depósito
export const curva = (niv, t, ag = 0) => { const p = []; for (let q = 0; q <= 30; q++) { const a = Math.PI - Math.PI * q / 30, x = D.cx + Math.cos(a) * (D.rx - 7); p.push([x, niv + Math.sin(a) * (D.ry - 5) + (Math.sin(q * 1.25 + t * 6.2) * 2.6 + Math.sin(q * .55 - t * 4.1) * 1.8) * (1 + ag)]); } return p; };
export function superficie(L, niv, t, ag = 0) {
  linea(L, curva(niv, t, ag), 11.5); const p = [], q = Math.floor(t * 7.5);
  for (let i = 0; i <= 24; i++) { const a = Math.PI + Math.PI * i / 24; p.push([D.cx + Math.cos(a) * (D.rx - 7), niv + Math.sin(a) * (D.ry - 5) + (n1(i * .7 + q * 3.1, 5) - .5) * 3]); } linea(L, p, 5.2, .8);
}
export function olitas(L, niv, t) {                              // marcas de agua que se mecen
  const q = Math.floor(t * 7.5) / 7.5;
  for (let y = 722, i = 0; y < D.fondo - 14; y += 78, i++) for (let j = 0; j < 2; j++) {
    if (y + (j ? 26 : 0) < niv + 52) continue; const w = 70 + 60 * h1(i * 3 + j, 9), x = D.x0 + 44 + j * 235 + h1(i * 5 + j, 3) * (186 - w) + Math.sin(q * 1.3 + i * 1.9 + j) * 9, p = [];
    for (let k = 0; k <= 16; k++) p.push([x + w * k / 16, y + (j ? 26 : 0) + Math.sin(k * .78 + i + q * 3) * 5]); linea(L, p, 7, .8);
  }
}
export function columna(L, t, abre, cierra, niv) {              // el chorro del grifo
  const cae = a => a <= 0 ? 0 : 760 * a + 1700 * a * a, y0 = 574, top = y0 + cae(t - cierra), fin = Math.min(niv + 8, y0 + cae(t - abre)); if (t < abre || top >= fin) return;
  for (let m = 0; m < 6; m++) { const sd = 300 + m * 7, x = CANO - 17 + m * 7; for (let y = top; y < fin; y += 30) { const I = n1((y / 1500 - t) * 11 + sd, sd); if (I > .16) L.push([x + (n1(y / 90 - t * 5, sd) - .5) * 4, y, x + (n1((y + 30) / 90 - t * 5, sd) - .5) * 4, Math.min(fin, y + 30), (m % 2 ? 8 : 5.6) * (.6 + .5 * I), I * 1.05, 'blue']); } }
  if (fin >= niv) { salpica(L, CANO, niv + 2, t, .72, 41, 9); }
}

// ───────── la cortina de agua que se lleva un dibujo. zona: { x0, x1, y0, y1 }
const VY = a => a <= 0 ? 0 : 520 * a + 1500 * a * a;
export const ZONAS = [
  { x0: 740, x1: 1240, y0: 676, y1: 930 },                      // «tus ventas»
  ...[0, 1, 2].map(i => ({ x0: 632, x1: 1262, y0: 640 + i * 290 + 126, y1: 640 + i * 290 + (i === 2 ? 436 : 606) })),
];
const tarda = (z, x) => .02 + (x - z.x0) / 2700 + .05 * n1(x / 46, z.y0);
export const frente = (z, x, t, t0) => z.y0 + VY(t - t0 - tarda(z, x)) + (n1(x / 30, z.y0 + 3) - .5) * 40;
export const LAVA = .95;                                        // lo que dura un lavado
export function cortina(L, z, t, t0) {
  for (let x = z.x0 + 8, m = 0; x < z.x1; x += 19 + 9 * h1(m, 77), m++) {
    const sd = 500 + m * 3.7, a = t - t0 - tarda(z, x), y1 = Math.min(z.y1, frente(z, x, t, t0) + 12), y0 = z.y0 + VY(a - .2 - .16 * h1(m, 78)); if (a <= 0 || y0 >= y1) continue;
    for (let y = y0; y < y1; y += 26) { const I = n1((y / 1300 - t) * 11 + sd, sd); if (I > .24) L.push([x + (n1(y / 80, sd) - .5) * 13, y, x + (n1((y + 26) / 80, sd) - .5) * 13, Math.min(y1, y + 26), (6 + 5 * h1(m, 79)) * (.55 + .6 * I), I * 1.08, m % 6 === 3 ? 'white' : 'blue']); }
  }
}
export function mancha(c, z, t, t0) {                             // lo mojado que queda en la pizarra: bordes irregulares
  c.beginPath(); const X = z.x1 - z.x0, N = 28;
  for (let i = 0; i <= N; i++) { const x = z.x0 + X * i / N, y = z.y0 - 6 + 46 * n1(i * .7, z.y0 + 9) + 40 * Math.pow(Math.abs(i / N - .5) * 2, 3); i ? c.lineTo(x, y) : c.moveTo(x, y); }
  for (let i = N; i >= 0; i--) { const x = z.x0 + X * i / N, yf = Math.min(frente(z, x, t, t0), z.y1 - 90 * n1(i * .8, z.y0 + 5) - 60 * Math.pow(Math.abs(i / N - .5) * 2, 3)); c.lineTo(x, Math.max(z.y0, yf)); }
  c.closePath();
}
export function contorno(c, z, t, t0, sube = 0) {                 // la zona que ya ha barrido el agua, para borrar el dibujo
  c.beginPath(); c.moveTo(z.x0 - 40, z.y0 - 60 - sube);
  for (let x = z.x0 - 40; x <= z.x1 + 40; x += 14) { const y = t - t0 - tarda(z, Math.max(z.x0, x)) <= 0 ? z.y0 - 60 : Math.min(z.y1 + 40, frente(z, Math.max(z.x0, x), t, t0)); c.lineTo(x, y); }
  c.lineTo(z.x1 + 40, z.y0 - 60 - sube); c.closePath();
}

// ───────── golpecitos amarillos cuando entra un tapón
export function golpe(L, i, t, toc) {
  const g = (t - toc) / .24; if (g < 0 || g >= 1) return; const x = D.x1 + 24, y = HOYO[i], e = 1 - (1 - g) * (1 - g);
  for (const a of [-2.35, -1.8, -1.25, -.75, .75, 1.25, 1.8, 2.35]) linea(L, [0, .5, 1].map(q => { const r = 48 + 34 * e + q * 26 * (1 - g * .6); return [x + Math.cos(a) * r * 1.05, y + Math.sin(a) * r * .92]; }), 8 * (1 - g * .5), .95, 'yellow');
}
