// Pinta una viñeta: aula, pizarra, agua, tiza, luz y acabado. ?v=1…7
import { bake, drawStroke } from './chalk.js';
import { installDeposit, grainTile } from './r2d.js';
import { Post } from './post.js';
import { cargarFuente } from './letra.js';
import { aula, pizarra, luz, PZ, PARED } from './aula.js';
import { V } from './vinetas.js';

const Q = new URLSearchParams(location.search), W = 1080, H = 1920, v = V[Q.get('v') || 1], T0 = performance.now();
const cv = document.getElementById('c'); cv.width = W; cv.height = H;
installDeposit(); await cargarFuente('fonts/EMSDelight.svg', 'base'); await document.fonts.load('900 80px Montserrat');
const { cx, cy, s } = v.cam, M = [s, 0, 0, s, W / 2 - cx * s, H / 2 - cy * s];
const vis = k => { const xs = k.pts.map(p => p[0]), ys = k.pts.map(p => p[1]), m = 60, a = cx - W / 2 / s - m, b = cx + W / 2 / s + m, c = cy - H / 2 / s - m, e = cy + H / 2 / s + m; return Math.max(...xs) > a && Math.min(...xs) < b && Math.max(...ys) > c && Math.min(...ys) < e; };
const prep = l => (l || []).filter(vis).map(k => { k.t0 = 0; k.t1 = .01; return bake(k, k.o.R || (s > 1 ? 2 : 1.6)); });
const AG = prep(v.agua && v.agua()), SO = prep(v.sobre && v.sobre()), TI = prep(v.tiza());
const lienzo = new OffscreenCanvas(W, H), x = lienzo.getContext('2d'); x.imageSmoothingQuality = 'high';
x.setTransform(...M); x.drawImage(aula(), PARED[0], PARED[1], PARED[2], PARED[3]); x.drawImage(pizarra(), PZ.x, PZ.y, PZ.w, PZ.h);
const capa = new OffscreenCanvas(W, H), l = capa.getContext('2d'); l.imageSmoothingQuality = 'high'; l.setTransform(...M);
for (const k of AG) drawStroke(l, k, 9);
l.globalCompositeOperation = 'destination-out'; l.filter = `blur(${5 * s}px)`; l.lineCap = l.lineJoin = 'round'; l.lineWidth = 25;   // hueco alrededor de las letras escritas sobre el agua
for (const k of SO) { l.beginPath(); k.pts.forEach(([a, b], i) => i ? l.lineTo(a, b) : l.moveTo(a, b)); l.stroke(); }
x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(capa, 0, 0); x.setTransform(...M);
for (const k of [...SO, ...TI]) drawStroke(x, k, 9);
if (s > .6) { const p = x.createPattern(grainTile(), 'repeat'); p.setTransform(new DOMMatrix([.25, 0, 0, .25, 0, 0])); x.save(); x.beginPath(); x.rect(PZ.x, PZ.y, PZ.w, PZ.h); x.clip(); x.globalCompositeOperation = 'soft-light'; x.globalAlpha = Math.min(.2, (s - .5) * .3); x.fillStyle = p; x.fillRect(PZ.x, PZ.y, PZ.w, PZ.h); x.restore(); }
luz(x, s);
new Post(cv, W, H).draw(lienzo, [1, 0, 0, 0, 1, 0, 0, 0, 1], 1, .2);
const u = document.getElementById('u');
if (v.sub) u.innerHTML = '<div class="g">' + v.sub.map(t => `<span class="w${t[0] === '*' ? ' k' : ''}">${t.replace('*', '')}</span>`).join(' ') + '</div>';
if (v.cta) u.innerHTML = '<div id="cta"><svg viewBox="0 0 24 24"><path d="M6 2h12a1 1 0 0 1 1 1v19l-7-5.2L5 22V3a1 1 0 0 1 1-1z"/></svg>Guarda el vídeo</div><div id="cta2">y revísalo con tu equipo</div>';
console.log('trazos', AG.length + SO.length + TI.length, 's', ((performance.now() - T0) / 1000).toFixed(1)); window.LISTO = true;
