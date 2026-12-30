// Letra de tiza de un solo trazo a partir de fuentes SVG de línea única (familia EMS, licencia OFL).
// Devuelve trazos de tiza en orden de escritura. Adaptado de hand.js (Lemo-Opuscar, MIT).
import { clamp } from './lib.js';
import { Stroke, rng } from './chalk.js';

const F = {};
export async function cargarFuente(url, nombre) {
  const doc = new DOMParser().parseFromString(await (await fetch(url)).text(), 'image/svg+xml');
  const def = +doc.querySelector('font').getAttribute('horiz-adv-x') || 500, G = {};
  for (const g of doc.querySelectorAll('glyph')) {
    const u = g.getAttribute('unicode'); if (!u || [...u].length !== 1) continue;
    G[u] = { adv: +(g.getAttribute('horiz-adv-x') || def), t: aPuntos(g.getAttribute('d') || '') };
  }
  const H = G.H ? Math.max(...G.H.t.flat().map(p => p[1])) : 700;      // altura real de las mayúsculas
  F[nombre] = { G, H };
}
function aPuntos(d) {
  const tok = d.match(/[a-zA-Z]|-?\d*\.?\d+(?:e-?\d+)?/g) || [], out = []; let i = 0, cmd = '', x = 0, y = 0, cur = null, sx = 0, sy = 0;
  const num = () => +tok[i++];
  while (i < tok.length) {
    if (/[a-zA-Z]/.test(tok[i])) cmd = tok[i++];
    const rel = cmd === cmd.toLowerCase(), C = cmd.toUpperCase();
    if (C === 'M') { x = num() + (rel ? x : 0); y = num() + (rel ? y : 0); sx = x; sy = y; cur = [[x, y]]; out.push(cur); cmd = rel ? 'l' : 'L'; }
    else if (C === 'L') { x = num() + (rel ? x : 0); y = num() + (rel ? y : 0); cur.push([x, y]); }
    else if (C === 'H') { x = num() + (rel ? x : 0); cur.push([x, y]); }
    else if (C === 'V') { y = num() + (rel ? y : 0); cur.push([x, y]); }
    else if (C === 'C' || C === 'Q') {
      const n = C === 'C' ? 3 : 2, p = [], [X, Y] = [x, y]; for (let k = 0; k < n; k++) p.push([num() + (rel ? x : 0), num() + (rel ? y : 0)]);
      for (let k = 1; k <= 10; k++) {
        const t = k / 10, u = 1 - t;
        cur.push([0, 1].map(j => { const P0 = j ? Y : X; return n === 3 ? u * u * u * P0 + 3 * u * u * t * p[0][j] + 3 * u * t * t * p[1][j] + t * t * t * p[2][j] : u * u * P0 + 2 * u * t * p[0][j] + t * t * p[1][j]; }));
      }
      [x, y] = p[n - 1];
    } else if (C === 'Z') { cur && cur.push([sx, sy]); x = sx; y = sy; } else i++;
  }
  return out.filter(p => p.length > 1);
}
export const ancho = (txt, alto, o = {}) => { const f = F[o.fuente || 'base'], k = alto / f.H; return [...txt].reduce((a, c) => a + (f.G[c]?.adv ?? 300) * k * (o.junto ?? 1), 0); };

// x: borde izquierdo (o centro con centro:true) · y: línea base · alto: altura de las mayúsculas
export function escribir(txt, x, y, alto, o = {}) {
  const f = F[o.fuente || 'base'], k = alto / f.H, R = rng((o.seed ?? 5) * 17 + txt.length), out = [], inc = o.inclina ?? .05, g = alto * (o.grueso ?? .07);
  let X = o.centro ? x - ancho(txt, alto, o) / 2 : x, t = o.t0 ?? 0; const x0 = X;
  for (const ch of [...txt]) {
    const gl = f.G[ch]; if (!gl) { X += 300 * k; continue; }
    const dy = (R() - .5) * alto * (o.baile ?? .035), esc = 1 + (R() - .5) * .04;
    for (const pl of gl.t) {
      const P = pl.map(([px, py]) => [X + (px + py * inc) * k, y - py * esc * k + dy - (o.sube ?? 0) * (X - x0)]);
      const s = new Stroke(P, { kind: 'write', w: g, color: o.color || 'white', taper: .12, taperLen: .2, land: .6, wob: alto * .008, wav: alto * 1.4, skip: o.skip ?? .12, press: o.press ?? 1.12, endSpecks: true, specks: .5, seed: (o.seed ?? 5) * 13 + out.length * 3.1 });
      const d = clamp(.025 + s.len / (alto * (o.vel ?? 40)), .025, .25); s.t0 = t; s.t1 = t + d; t += d + .008; out.push(s);
    }
    X += gl.adv * k * (o.junto ?? 1);
  }
  out.fin = t; out.x0 = x0; out.x1 = X; out.caja = [x0, y - alto * 1.1, X, y + alto * .32];
  return out;
}
