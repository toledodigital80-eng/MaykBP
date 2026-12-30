// El aula en vertical: pared, marco de madera, repisa con tizas y una pizarra verde.
// Unidades del mundo: la pizarra ocupa x 0…1290, y −420…1900. Adaptado de stage.js (Lemo-Opuscar, MIT).
import { clamp } from './lib.js';
import { rng, n1 } from './chalk.js';

export const PZ = { x: 0, y: -420, w: 1290, h: 2320 };
export const PARED = [-420, -1100, 2130, 4100];
const R = 1;
const css = (c, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

function ruido(w, h, seed, rgb, aMax) {                     // manchas muy suaves
  const o = new OffscreenCanvas(w, h), x = o.getContext('2d'), img = x.createImageData(w, h), r = rng(seed), g = Array.from({ length: (w + 2) * (h + 2) }, r);
  for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
    const v = (g[j * (w + 2) + i] + g[(j + 1) * (w + 2) + i + 1] + g[(j + 2) * (w + 2) + i + 2] + g[j * (w + 2) + i + 2]) / 4, q = 4 * (j * w + i);
    img.data[q] = rgb[0]; img.data[q + 1] = rgb[1]; img.data[q + 2] = rgb[2]; img.data[q + 3] = Math.round(clamp((v - .2) / .6) * aMax * 255);
  }
  x.putImageData(img, 0, 0); return o;
}
function madera(c, x, y, w, h, horiz, seed, base = '#6a4a2e') {
  const r = rng(seed); c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.fillStyle = base; c.fillRect(x, y, w, h);
  for (let i = 0; i < 70; i++) {
    const t = r(), a = .05 + r() * .12; c.strokeStyle = r() < .5 ? `rgba(40,22,10,${a})` : `rgba(168,124,78,${a})`; c.lineWidth = .6 + r() * 2.4; c.beginPath();
    if (horiz) { const yy = y + t * h; c.moveTo(x, yy); for (let k = 1; k <= 30; k++) c.lineTo(x + w * k / 30, yy + (n1(k * .7 + i, seed) - .5) * 5); }
    else { const xx = x + t * w; c.moveTo(xx, y); for (let k = 1; k <= 40; k++) c.lineTo(xx + (n1(k * .7 + i, seed) - .5) * 5, y + h * k / 40); }
    c.stroke();
  }
  const g = horiz ? c.createLinearGradient(0, y, 0, y + h) : c.createLinearGradient(x, 0, x + w, 0);
  g.addColorStop(0, 'rgba(255,225,180,.2)'); g.addColorStop(.45, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.32)'); c.fillStyle = g; c.fillRect(x, y, w, h); c.restore();
}
function tiza(c, x, y, len, r, col, ang = 0) {
  c.save(); c.translate(x, y); c.rotate(ang);
  c.save(); c.filter = 'blur(3px)'; c.fillStyle = 'rgba(0,0,0,.4)'; c.beginPath(); c.ellipse(4, r * .9, len / 2, r * .45, 0, 0, 6.29); c.fill(); c.restore();
  const g = c.createLinearGradient(0, -r, 0, r); g.addColorStop(0, css(col.map(v => Math.min(255, v + 20)))); g.addColorStop(.45, css(col)); g.addColorStop(1, css(col.map(v => v * .6)));
  c.fillStyle = g; c.beginPath(); c.roundRect(-len / 2, -r, len, 2 * r, r * .5); c.fill(); c.restore();
}
export function pizarra(seed = 61) {                         // una hoja de pizarra recién borrada, sin rastros
  const { w, h } = PZ, cv = new OffscreenCanvas(w * R, h * R), c = cv.getContext('2d'); c.scale(R, R); c.imageSmoothingQuality = 'high';
  c.fillStyle = '#12281c'; c.fillRect(0, 0, w, h);
  c.drawImage(ruido(7, 11, seed, [30, 56, 40], .55), 0, 0, w, h); c.drawImage(ruido(24, 42, seed + 1, [10, 22, 15], .34), 0, 0, w, h);
  for (const [x0, x1] of [[0, 34], [w, w - 34]]) { const g = c.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, 'rgba(0,0,0,.42)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(Math.min(x0, x1), 0, 34, h); }
  { const g = c.createLinearGradient(0, 0, 0, 46); g.addColorStop(0, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(0, 0, w, 46); }
  return cv;
}
export function aula() {
  const [X, Y, W, H] = PARED, cv = new OffscreenCanvas(W * R, H * R), c = cv.getContext('2d'); c.scale(R, R); c.translate(-X, -Y); c.imageSmoothingQuality = 'high';
  c.fillStyle = '#a9a28f'; c.fillRect(X, Y, W, H); c.drawImage(ruido(20, 40, 31, [196, 188, 168], .5), X, Y, W, H); c.drawImage(ruido(160, 300, 32, [128, 122, 106], .14), X, Y, W, H);
  const DY = 2180; c.fillStyle = '#4f6a56'; c.fillRect(X, DY, W, Y + H - DY); c.drawImage(ruido(20, 14, 33, [66, 90, 74], .45), X, DY, W, Y + H - DY); c.fillStyle = 'rgba(26,36,30,.55)'; c.fillRect(X, DY - 6, W, 10); c.fillStyle = 'rgba(255,255,240,.16)'; c.fillRect(X, DY + 4, W, 3);
  const { x, y, w, h } = PZ, F = 60;
  c.save(); c.filter = 'blur(34px)'; c.fillStyle = 'rgba(26,22,16,.55)'; c.fillRect(x - F + 10, y - F + 26, w + 2 * F + 30, h + 2 * F + 90); c.restore();
  madera(c, x - F, y - F, w + 2 * F, F, true, 1); madera(c, x - F, y + h, w + 2 * F, F, true, 2); madera(c, x - F, y, F, h, false, 3); madera(c, x + w, y, F, h, false, 4);
  c.strokeStyle = 'rgba(0,0,0,.6)'; c.lineWidth = 4; c.strokeRect(x - 2, y - 2, w + 4, h + 4);
  const T = y + h + F - 8; c.save(); c.filter = 'blur(12px)'; c.fillStyle = 'rgba(0,0,0,.5)'; c.fillRect(x - F - 20, T + 44, w + 2 * F + 40, 46); c.restore();
  madera(c, x - F - 24, T, w + 2 * F + 48, 36, true, 5, '#80603d'); madera(c, x - F - 24, T + 36, w + 2 * F + 48, 42, true, 6, '#5d4128'); c.fillStyle = 'rgba(255,236,200,.18)'; c.fillRect(x - F - 24, T + 36, w + 2 * F + 48, 3);
  const r = rng(19); for (let i = 0; i < 200; i++) { c.fillStyle = `rgba(230,228,220,${.06 + r() * .16})`; c.fillRect(x - F + r() * (w + 2 * F), T + 6 + r() * 26, 1 + r() * 4, .8 + r() * 1.6); }
  tiza(c, 330, T + 14, 96, 10, [238, 235, 224], -.04); tiza(c, 440, T + 16, 74, 10, [120, 176, 240], .03); tiza(c, 545, T + 15, 58, 10, [246, 214, 112], .08);
  c.save(); c.translate(930, T - 2); c.filter = 'blur(4px)'; c.fillStyle = 'rgba(0,0,0,.45)'; c.fillRect(-86, 10, 184, 14); c.filter = 'none'; madera(c, -90, -26, 180, 26, true, 8, '#8a6a45'); c.fillStyle = '#3a3b3a'; c.fillRect(-90, 0, 180, 18); c.fillStyle = 'rgba(225,228,222,.35)'; c.fillRect(-90, 12, 180, 6); c.restore();
  return cv;
}
// luz de la mañana desde la izquierda
export function luz(c, s) {
  const [X, Y, W, H] = PARED; c.save();
  const g = c.createLinearGradient(X, 0, X + W, 260); g.addColorStop(0, 'rgb(255,250,238)'); g.addColorStop(.5, 'rgb(238,238,232)'); g.addColorStop(1, 'rgb(212,215,215)');
  c.globalCompositeOperation = 'multiply'; c.fillStyle = g; c.fillRect(X, Y, W, H);
  c.globalCompositeOperation = 'screen'; c.filter = `blur(${Math.max(3, 34 * s)}px)`;
  for (let i = 0; i < 2; i++) for (let j = 0; j < 3; j++) { const w = 300, h = 330, x = -210 + i * 340, y = 980 + j * 365 + i * 95; c.fillStyle = `rgba(255,214,150,${.075 - i * .03})`; c.beginPath(); c.moveTo(x, y); c.lineTo(x + w, y + w * .28); c.lineTo(x + w, y + w * .28 + h); c.lineTo(x, y + h); c.closePath(); c.fill(); }
  c.restore();
}
