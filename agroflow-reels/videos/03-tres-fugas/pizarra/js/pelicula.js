// La película como datos: qué se dibuja, cuándo, con qué cámara y cómo desaparece. Los tiempos vienen de tiempos.json.
import * as d from './dibujo.js';
import { clamp, eio, lerp, monotone, TAU } from './lib.js';
import T from '/tiempos.json' with { type: 'json' };
export { T };

// ───────── reparto del tiempo entre los trazos: los largos tardan más, y entre trazo y trazo hay un poco de aire
export function plan(ss, a, b) {
  const w = ss.map(k => Math.pow(k.len + 26, .62)), W = w.reduce((x, y) => x + y, 0); let t = a;
  ss.forEach((k, i) => { const q = (b - a) * w[i] / W; k.t0 = t; k.t1 = t + q * .88; t += q; }); return ss;
}
const ya = ss => { for (const k of ss) { k.t0 = -2; k.t1 = -1; } return ss; };                // ya estaba en la pizarra
const lineas = (ls, a, b) => { const n = ls.map(l => l.length), N = n.reduce((x, y) => x + y, 0); let t = a; ls.forEach((l, i) => { const q = (b - a) * n[i] / N; plan(l, t, t + q - .03); t += q; }); return ls.flat(); };

// ───────── grupos. capa 'tanque' = por encima del agua del depósito. quita = cómo se va. mov = pequeño balanceo a golpes de dibujo
export const G = [];
const pon = (id, ss, o = {}) => { G.push({ id, ss, capa: 'tiza', ...o }); return ss; };
const vaiven = (t1, amp, per, fase) => t => { const u = t - t1; return u < 0 ? [0, 0] : [0, -amp * Math.sin(TAU * u / per + fase) * clamp(u / .4) + amp * Math.sin(fase) * clamp(u / .4)]; };

const tk = d.partesDeposito();
pon('titulo', ya([...d.titulo(), ...d.subrayado(440, 1130, 420)]), { quita: { tipo: 'borrador' } });
pon('linea', ya(tk.linea));
pon('contorno', ya(tk.contorno), { capa: 'tanque' });
tk.sanas.forEach((s, i) => pon('sana' + i, ya(s), { capa: 'tanque', hasta: T.fugas[i] }));
tk.grietas.forEach((s, i) => pon('grieta' + i, plan(s, T.fugas[i] - .04, T.fugas[i] + .1), { capa: 'tanque' }));
pon('nombre', plan(d.nombre(), .14, .92), { capa: 'tanque' });
pon('ventas', plan(d.tusVentas(), ...T.ventas), { quita: { tipo: 'agua', n: 0 } });

const D1 = d.partesPregunta(), D2 = d.partesDispersas(), D3 = d.partesOlvidados();
[0, 1, 2].forEach(i => pon('texto' + i, lineas(d.lineasFuga(i), ...T['dibujo' + (i + 1)].texto)));
const q = n => ({ quita: { tipo: 'agua', n } });
for (const k of ['agricultor', 'bocadillo', 'telefono']) pon(k, plan(D1[k], ...T.dibujo1[k]), q(1));
{ const [a, b] = T.dibujo1.zetas; D1.zetas.forEach((z, k) => pon('z' + k, plan(z, lerp(a, b, k / 3), lerp(a, b, (k + .85) / 3)), { ...q(1), mov: vaiven(lerp(a, b, (k + 1) / 3), 7, 1.5, k * 1.1) })); }
for (const k of ['movil', 'sobre', 'libreta']) pon(k, plan(D2[k], ...T.dibujo2[k]), q(2));
{ const [a, b] = T.dibujo2.dudas; D2.dudas.forEach((z, k) => pon('duda' + k, plan(z, lerp(a, b, k / 3), lerp(a, b, (k + .85) / 3)), { ...q(2), mov: vaiven(lerp(a, b, (k + 1) / 3), 6, 1.1, k * 1.4) })); }
pon('pila', plan(D3.pila, ...T.dibujo3.pila), q(3)); pon('tela', plan(D3.tela, ...T.dibujo3.tela), q(3));
pon('arana', plan(D3.arana, ...T.dibujo3.arana), { ...q(3), mov: vaiven(T.dibujo3.arana[1], 6, .9, 0) });

const bo = { quita: { tipo: 'borrador' } };
pon('grifo', plan(d.grifo(), ...T.grifo.dibujo), bo); pon('publi', plan(d.masPublicidad(), ...T.grifo.texto), bo);
pon('tapa', [...plan(d.cabecera(['Tapa', 'las fugas']), ...T.tapa.texto), ...plan(d.subrayado(712, 1140, 470, 'yellow').slice(0, 1), ...T.tapa.raya)]);
T.tapones.forEach((toc, i) => {
  pon('tapon' + i, plan(d.tapon(i), toc - .3, toc - .02), { mov: t => [t < toc ? 11 : 11 * Math.max(0, 1 - (t - toc) / .07), 0], quieto: toc + .1 });
  pon('hecho' + i, plan(d.hecho(i), toc + .03, toc + .14)); pon('arreglo' + i, lineas(d.lineasArreglo(i), ...T.arreglos[i]));
});
// la otra pizarra, la de la firma
const F = d.firma(), nR = 2, nN = d.firmaNombre().length;
export const FIRMA = { listo: ya(F.slice(0, F.length - nR - nN)), vivo: [...plan(F.slice(F.length - nR - nN, F.length - nN), ...T.firma.raya), ...plan(F.slice(F.length - nN), ...T.firma.nombre)] };

// ───────── cámara: siempre de frente; los acercamientos giran sobre un punto fijo de la pizarra
const f = i => ({ cx: 884, cy: i === 1 ? 1256 : d.FILA[i] + 343, s: 1.5 });
export const CAM = { GEN: { cx: 645, cy: 968, s: .8 }, F0: f(0), F1: f(1), F2: f(2), L0: { cx: 852, cy: 1032, s: 1.24 }, LISTA: { cx: 828, cy: 1066, s: 1.18 }, CHU: { cx: 645, cy: 968, s: .7 }, FIN: { cx: 645, cy: 700, s: .7 } };
export function camara(t) {
  const K = T.camara; let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const A = CAM[K[i][1]], B = CAM[K[i + 1][1]]; if (A === B) return { ...A, quieta: K[i][1] };
  const e = eio((t - K[i][0]) / (K[i + 1][0] - K[i][0])), s = Math.exp(lerp(Math.log(A.s), Math.log(B.s), e)), w = Math.abs(A.s - B.s) < 1e-6 ? e : (1 / A.s - 1 / s) / (1 / A.s - 1 / B.s);
  return { cx: lerp(A.cx, B.cx, w), cy: lerp(A.cy, B.cy, w), s, quieta: null };
}
export const nivel = monotone(T.nivel);
export const sube = t => { const [a, b] = T.sube, u = clamp((t - a) / (b - a)); return 2680 * (u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2); };

// ───────── sucesos para el sonido
export function sucesos() {
  const ev = [];
  for (const g of G) for (const k of g.ss) if (k.t0 >= 0) ev.push({ tipo: 'tiza', t: k.t0, d: k.t1 - k.t0, len: k.len, color: k.color, x: k.pts[0][0], grupo: g.id });
  for (const k of FIRMA.vivo) ev.push({ tipo: 'tiza', t: k.t0, d: k.t1 - k.t0, len: k.len, color: k.color, x: k.pts[0][0], grupo: 'firma' });
  return ev.sort((a, b) => a.t - b.t);
}
