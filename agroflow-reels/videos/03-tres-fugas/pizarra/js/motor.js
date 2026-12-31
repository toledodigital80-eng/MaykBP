// Compone un fotograma de la película: aula, pizarra, agua, tiza, borrados, luz y acabado. window.pinta(t) · window.foto(n)
import { bake, drawStroke } from './chalk.js';
import { installDeposit, grainTile } from './r2d.js';
import { Post } from './post.js';
import { cargarFuente } from './letra.js';
import { aula, pizarra, luz, PZ, PARED } from './aula.js';
import { clamp, lerp, ss, seg, eio } from './lib.js';
import * as A from './agua.js';
import * as d from './dibujo.js';

const Q = new URLSearchParams(location.search), E = +(Q.get('e') || 1), W = Math.round(1080 * E), H = Math.round(1920 * E), RS = E > .7 ? 2 : 1;
const cv = document.getElementById('c'); cv.width = W; cv.height = H;
installDeposit(); await cargarFuente('fonts/EMSDelight.svg', 'base');
const { G, T, FIRMA, camara, nivel, sube, sucesos } = await import('./pelicula.js');
const capa = (w = W, h = H) => { const o = new OffscreenCanvas(w, h), c = o.getContext('2d'); c.imageSmoothingQuality = 'high'; return c; };
const limpia = (c, M) => { c.setTransform(1, 0, 0, 1, 0, 0); c.globalCompositeOperation = 'source-over'; c.globalAlpha = 1; c.filter = 'none'; c.clearRect(0, 0, c.canvas.width, c.canvas.height); if (M) c.setTransform(...M); return c; };
const pega = (x, c) => { x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(c.canvas, 0, 0); };
const matriz = c => { const k = c.s * E; return [k, 0, 0, k, W / 2 - c.cx * k, H / 2 - c.cy * k]; };
const traza = (c, k, t) => { if (t <= k.t0) return; if (!k.sprite) bake(k, k.o.R || RS); drawStroke(c, k, t); };

const AULA = aula(), PIZ = pizarra(), PIZ2 = pizarra(83), GR = grainTile(), post = new Post(cv, W, H);
const lienzo = capa(), base = capa(), tanque = capa(), l1 = capa(), l2 = capa(), l3 = capa(), l4 = capa(), l5 = capa();

// ───────── estado de cada grupo en el instante t
const [bA, bB] = T.borrador;
function estado(g, t) {
  if (g.hasta != null && t >= g.hasta) return 'ido';
  if (g.quita) { const [a, b] = g.quita.tipo === 'agua' ? [T.lavados[g.quita.n], T.lavados[g.quita.n] + A.LAVA + .25] : [bA, bB]; if (t >= b) return 'ido'; if (t >= a) return 'borrando'; }
  return g.mov && !(g.quieto != null && t >= g.quieto) ? 'movil' : 'fijo';
}
// ───────── cuándo corre cada agujero y cuándo gotea (sale del nivel del agua y de los tapones)
export const CORRE = d.HOYO.map((h, i) => { const r = []; let a = null; for (let t = 0; t < T.dur; t += 1 / 120) { const v = t >= T.fugas[i] && t < T.tapones[i] && nivel(t) < h - 5; if (v && a == null) a = t; if (!v && a != null) { r.push([a, t]); a = null; } } if (a != null) r.push([a, T.dur]); return r; });
export const GOTAS = [0, 1].map(i => { const r = [], Tf = A.caida(i); for (let k = 0; ; k++) { const t = k * 1.25 + i * .625; if (t > T.tapones[i]) return r; const s = t - Tf; if (s > T.fugas[i] && CORRE[i].every(([a, b]) => s < a - .5 || s > b + .3) && CORRE[i].some(([, b]) => b < s) && t < T.tapones[i] - .02) r.push(t); } });

// ───────── luz: la cámara quieta la lleva ya puesta; lo que se mueve encima se oscurece igual
function sombrea(c, M) {
  c.save(); c.setTransform(...M); c.globalCompositeOperation = 'source-atop'; const [X, Y, w, h] = PARED, g = c.createLinearGradient(X, 0, X + w, 260);
  g.addColorStop(0, 'rgba(0,0,0,.015)'); g.addColorStop(.5, 'rgba(0,0,0,.07)'); g.addColorStop(1, 'rgba(0,0,0,.16)'); c.fillStyle = g; c.fillRect(X, Y, w, h); c.restore();
}
function acaba(x, M, s) {                                        // grano de la pizarra en los planos cortos y luz del aula
  x.setTransform(...M);
  if (s > .6) { const p = x.createPattern(GR, 'repeat'); p.setTransform(new DOMMatrix([.25, 0, 0, .25, 0, 0])); x.save(); x.beginPath(); x.rect(PZ.x, PZ.y, PZ.w, PZ.h); x.clip(); x.globalCompositeOperation = 'soft-light'; x.globalAlpha = Math.min(.2, (s - .5) * .3); x.fillStyle = p; x.fillRect(PZ.x, PZ.y, PZ.w, PZ.h); x.restore(); }
  luz(x, s * E);
}

// ───────── el agua quieta del depósito, en unidades del mundo
const CM = [96, 606, 524, 1076], masa = capa(CM[2] * RS, CM[3] * RS), hueco = capa(400 * RS, 220 * RS), RELL = d.agua(640).filter(k => k.kind === 'side').reverse();
{ let t = .02; const q = .93 / RELL.length; for (const k of RELL) { k.t0 = t; k.t1 = t + q * 1.7; t += q; } }
const NOM = G.find(g => g.id === 'nombre').ss;
{ const c = hueco; c.setTransform(RS, 0, 0, RS, -160 * RS, -770 * RS); c.filter = `blur(${5 * RS}px)`; c.lineCap = c.lineJoin = 'round'; c.lineWidth = 25; for (const k of NOM) { c.beginPath(); k.pts.forEach(([a, b], i) => i ? c.lineTo(a, b) : c.moveTo(a, b)); c.stroke(); } }
let masaLista = false;
function cuerpo(c, M, t, tq) {                                    // cuerpo de agua + ola, con el hueco del rótulo
  const niv = nivel(t), ag = t > T.grifo.abre + .25 && t < T.grifo.cierra + .4 ? 1.3 : t > 28.5 && t < 31 ? .9 : 0; limpia(c, M);
  if (t < 1.1) for (const k of RELL) traza(c, k, t);
  else {
    if (!masaLista) { masa.setTransform(RS, 0, 0, RS, -CM[0] * RS, -CM[1] * RS); for (const k of RELL) traza(masa, k, 9); masaLista = true; }
    c.save(); const p = A.curva(niv, tq, ag); c.beginPath(); p.forEach(([a, b], i) => i ? c.lineTo(a, b) : c.moveTo(a, b)); c.lineTo(618, niv); c.lineTo(618, 1690); c.lineTo(90, 1690); c.lineTo(90, niv); c.closePath(); c.clip(); c.drawImage(masa.canvas, ...CM); c.restore();
  }
  const L = []; if (t > .75) { A.olitas(L, niv, t); A.superficie(L, niv, tq, ag); } 
  if (L.length) { c.save(); if (t < 1.15) { c.setTransform(...M); c.beginPath(); c.rect(0, 0, lerp(100, 620, seg(t, .75, 1.12)), 1700); c.clip(); } A.tizar(c, l5, L, M); c.restore(); c.setTransform(...M); }
  c.save(); c.globalCompositeOperation = 'destination-out'; c.drawImage(hueco.canvas, 160, 770, 400, 220); c.restore(); sombrea(c, M);
}

// ───────── el agua que corre
const ALC = [235, 520, 430], SEP = [74, 52, 31], XA = [834, 1120, 1030], WA = [60, 72, 74];
function corriente(c, M, t) {
  const L = [], k = ss(seg(t, 3.35, 4.15)), niv = nivel(t), surge = t > T.grifo.abre && t < bB ? 1.55 : 1;
  CORRE.forEach((iv, i) => { for (const [a, b] of iv) if (t >= a && t < b + .6) A.chorro(L, i, t, { R: ALC[i], sep: SEP[i], k, abre: a, cierra: b < T.dur ? b : null, f: surge * lerp(.72, 1.08, clamp((d.HOYO[i] - nivel(Math.min(t, b - .02))) / 80)) }); });
  GOTAS.forEach((r, i) => { for (const z of r) if (Math.abs(t - z) < 1.1) A.gota(L, i, t, z); });
  [0, 1, 2].forEach(i => { const n = T.fugas[i] + A.caida(i); if (t > n && k < 1) A.charco(L, XA[i], WA[i] * ss(seg(t, n, n + 1)) * (1 - k), t, i); });
  if (k > .3) A.charco(L, 668, lerp(20, 62, ss(seg(t, 3.7, 5))) * lerp(1, 1.35, seg(t, 18, 22.5)) * (1 - ss(seg(t, T.tapones[2] + .4, T.tapones[2] + 2.2))), t, 7);
  A.columna(L, t, T.grifo.abre, T.grifo.cierra, niv);
  T.lavados.forEach((t0, n) => { if (t >= t0 && t < t0 + A.LAVA + .3) A.cortina(L, A.ZONAS[n], t, t0); });
  T.tapones.forEach((toc, i) => A.golpe(L, i, t, toc));
  limpia(c); if (!L.length) return false;
  A.tizar(c, l5, L, M); sombrea(c, M); return true;
}

// ───────── pizarra mojada: se oscurece y se seca sola
function mojado(x, M, t) {
  x.save(); x.setTransform(...M);
  T.lavados.forEach((t0, n) => { const u = t - t0, a = .34 * ss(seg(u, 0, .12)) * (1 - ss(seg(u, .75, 2.5))); if (a < .01) return; x.filter = `blur(${34 * M[0]}px)`; x.fillStyle = `rgba(2,9,6,${a})`; A.mancha(x, A.ZONAS[n], t, t0); x.fill(); });
  x.filter = 'none'; const y1 = nivel(t), y0 = Math.min(y1, ...[.3, .6, .9, 1.2].map(q => nivel(Math.max(1.3, t - q))));
  if (t > 1.4 && y1 - y0 > 24) {                                 // pared recién descubierta: mojada, y se seca de arriba abajo
    const k = clamp((y1 - y0 - 24) / 60), g = x.createLinearGradient(0, y0, 0, y1); g.addColorStop(0, 'rgba(2,9,6,0)'); g.addColorStop(1, `rgba(2,9,6,${.3 * k})`); x.fillStyle = g;
    x.beginPath(); x.moveTo(d.D.x0 + 8, y0); x.lineTo(d.D.x1 - 8, y0); x.lineTo(d.D.x1 - 8, y1); x.ellipse(d.D.cx, y1, d.D.rx - 8, d.D.ry - 5, 0, 0, Math.PI, true); x.closePath(); x.fill();
  }
  x.restore();
}
// ───────── el borrador: una sola pasada, del título al grifo
const RUTA = (() => { const p = []; const q = [[1236, 366], [980, 356], [660, 364], [340, 356], [110, 372], [22, 442], [44, 508], [220, 524], [480, 516], [760, 524], [1010, 516]]; for (let i = 0; i < q.length - 1; i++) { const a = q[Math.max(0, i - 1)], b = q[i], c = q[i + 1], e = q[Math.min(q.length - 1, i + 2)]; for (let k = 0; k < 12; k++) { const t = k / 12; p.push([0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t * t * t))); } } p.push(q[q.length - 1]); return p; })();
const pasada = (c, u) => { const n = Math.max(2, Math.round(u * RUTA.length)); c.beginPath(); for (let i = 0; i < n; i++) i ? c.lineTo(...RUTA[i]) : c.moveTo(...RUTA[i]); c.stroke(); };
const avance = t => { const u = clamp((t - bA) / (bB - bA - .04)); return u * u * (3 - 2 * u); };
function velo(c, u) { c.save(); c.lineCap = c.lineJoin = 'round'; c.lineWidth = 140; c.filter = `blur(${26 * E}px)`; c.strokeStyle = 'rgba(214,226,214,.028)'; pasada(c, u); c.restore(); }

// ───────── lo que no cambia mientras la cámara está quieta se guarda
let B = null;
function prepara(t, cam, M) {
  const fijos = G.filter(g => estado(g, t) === 'fijo'), clave = cam.quieta ? cam.quieta + '|' + fijos.map(g => g.id).join() : null;
  if (clave && B && B.clave === clave && t >= B.t) {
    const nuevos = { tiza: [], tanque: [] }; for (const g of fijos) for (const k of g.ss) if (k.t1 <= t && !B.hechos.has(k)) { nuevos[g.capa].push(k); B.hechos.add(k); }
    for (const [n, dst] of [['tiza', base], ['tanque', tanque]]) if (nuevos[n].length) { limpia(l5, M); for (const k of nuevos[n]) traza(l5, k, t); sombrea(l5, M); pega(dst, l5); }
    B.t = t; return;
  }
  B = { clave, t, hechos: new Set() }; const x = limpia(base, M);
  x.drawImage(AULA, ...PARED); x.drawImage(PIZ, PZ.x, PZ.y, PZ.w, PZ.h); if (t >= bB) velo(x, 1);
  limpia(tanque, M); for (const g of fijos) for (const k of g.ss) if (k.t1 <= t) { traza(g.capa === 'tanque' ? tanque : x, k, t); B.hechos.add(k); }
  acaba(x, M, cam.s); sombrea(tanque, M);
}
function vivos(c, M, t, tq) {                                     // trazos a medias, piezas que se balancean y lo que se está borrando
  limpia(c, M); const borr = { agua: {}, borrador: [] };
  const pieza = (dst, g) => { const m = g.mov ? g.mov(g.quieto ? t : tq) : [0, 0]; dst.save(); dst.translate(...m); for (const k of g.ss) traza(dst, k, t); dst.restore(); };
  for (const g of G) { const e = estado(g, t); if (e === 'fijo') { for (const k of g.ss) if (t > k.t0 && t < k.t1) traza(c, k, t); } else if (e === 'movil') { if (g.ss.some(k => t > k.t0)) pieza(c, g); } else if (e === 'borrando') { if (g.quita.tipo === 'agua') (borr.agua[g.quita.n] ??= []).push(g); else borr.borrador.push(g); } }
  for (const [n, gs] of Object.entries(borr.agua)) { limpia(l4, M); for (const g of gs) pieza(l4, g); l4.globalCompositeOperation = 'destination-out'; l4.filter = `blur(${7 * M[0]}px)`; A.contorno(l4, A.ZONAS[n], t, T.lavados[n]); l4.fill(); pega(c, l4); c.setTransform(...M); }
  if (borr.borrador.length) { limpia(l4, M); for (const g of borr.borrador) pieza(l4, g); l4.globalCompositeOperation = 'destination-out'; l4.lineCap = l4.lineJoin = 'round'; l4.lineWidth = 196; l4.filter = `blur(${7 * M[0]}px)`; pasada(l4, avance(t)); velo(c, avance(t)); pega(c, l4); c.setTransform(...M); }
  sombrea(c, M);
}

// ───────── cierre: la pizarra sube y deja ver la de la firma
let frontal = null, atras = null;
function cierre(t) {
  const cam = camara(t), M = matriz(cam), x = limpia(lienzo, M), Y = sube(t);
  const F = c => { for (const k of [...FIRMA.listo, ...FIRMA.vivo]) traza(c, k, t); };
  const quieta = Y > 2600 && cam.quieta;
  if (quieta && atras) { pega(x, atras); limpia(l3, M); for (const k of FIRMA.vivo) traza(l3, k, t); sombrea(l3, M); pega(x, l3); return cam; }
  x.drawImage(AULA, ...PARED); x.drawImage(PIZ2, PZ.x, PZ.y, PZ.w, PZ.h);
  if (quieta) { for (const k of FIRMA.listo) traza(x, k, t); acaba(x, M, cam.s); atras = capa(); pega(atras, x); return cierre(t); }
  F(x);
  if (Y < 2650) {
    if (!frontal) {                                             // la pizarra de delante, con todo lo escrito, a 1:1
      const R = Math.min(1, E * 1.2), P = [R, 0, 0, R, -PZ.x * R, -PZ.y * R], tt = T.sube[0] - .001; frontal = capa(Math.round(PZ.w * R), Math.round(PZ.h * R)); const f = frontal; f.setTransform(...P); f.drawImage(PIZ, PZ.x, PZ.y, PZ.w, PZ.h); velo(f, 1);
      const g1 = capa(f.canvas.width, f.canvas.height); f.save(); f.beginPath(); A.curva(nivel(tt), 0).forEach(([a, b], i) => i ? f.lineTo(a, b) : f.moveTo(a, b)); f.lineTo(618, 1690); f.lineTo(90, 1690); f.closePath(); f.clip(); masa.canvas && f.drawImage(masa.canvas, ...CM); f.restore();
      const L = []; A.olitas(L, nivel(tt), tt); A.superficie(L, nivel(tt), Math.floor(tt * 15) / 15); A.tizar(f, g1, L, P); f.setTransform(...P);
      for (const cap of ['tanque', 'tiza']) for (const g of G) if (g.capa === cap && estado(g, tt) !== 'ido') for (const k of g.ss) traza(f, k, tt);
      f.fillStyle = '#5d4128'; f.fillRect(PZ.x, PZ.y + PZ.h - 16, PZ.w, 16); f.fillStyle = 'rgba(255,230,190,.25)'; f.fillRect(PZ.x, PZ.y + PZ.h - 16, PZ.w, 2.5);
    }
    const v = Y - sube(t - 1 / 60), n = v > 3 ? 18 : 1;          // estela de movimiento: varias pasadas dentro del mismo fotograma
    for (let i = 0; i < n; i++) { x.globalAlpha = 1 / (i + 1); const y = PZ.y - Y + v * i / n; x.drawImage(frontal.canvas, PZ.x, y, PZ.w, PZ.h); }
    x.globalAlpha = 1; const yb = PZ.y - Y + PZ.h; if (yb < PZ.y + PZ.h - 1) { const g = x.createLinearGradient(0, yb, 0, yb + 70); g.addColorStop(0, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.save(); x.beginPath(); x.rect(PZ.x, PZ.y, PZ.w, PZ.h); x.clip(); x.fillStyle = g; x.fillRect(PZ.x, yb, PZ.w, 70); x.restore(); }
  }
  acaba(x, M, cam.s); return cam;
}

const I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];
let aguaQ = null;
export function pinta(t) {
  let cam; const tq = Math.floor(t * 15 + 1e-4) / 15;
  if (t >= T.sube[0]) cam = cierre(t);
  else {
    cam = camara(t); const M = matriz(cam), x = lienzo; prepara(t, cam, M);
    limpia(x); pega(x, base); mojado(x, M, t); cuerpo(l1, M, t, tq); pega(x, l1); pega(x, tanque);
    const cl = cam.quieta && cam.quieta + tq; if (!cl || aguaQ?.cl !== cl) aguaQ = { cl, hay: corriente(l2, M, cam.quieta ? tq : t) }; if (aguaQ.hay) pega(x, l2);
    vivos(l3, M, t, tq); pega(x, l3);
  }
  let bl = I3; if (!cam.quieta) { const c0 = camara(t - 1 / 60), a = c0.s / cam.s; bl = [a, 0, 0, 0, a, 0, W / 2 + (cam.cx - c0.cx) * c0.s * E - W / 2 * a, H / 2 + (cam.cy - c0.cy) * c0.s * E - H / 2 * a, 1]; }
  post.draw(lienzo.canvas, bl, 1, .2);
}
window.pinta = pinta;
window.foto = async (n, q = .97) => { pinta((n + .001) / T.fps); const b = await new Promise(r => cv.toBlob(r, 'image/jpeg', q)); return await new Promise(r => { const f = new FileReader(); f.onload = () => r(f.result.slice(f.result.indexOf(',') + 1)); f.readAsDataURL(b); }); };
window.SUCESOS = { ...{ tiza: sucesos(), corre: CORRE, gotas: GOTAS, caida: [0, 1, 2].map(A.caida) } };
window.LISTO = true;
