// Lámina del storyboard: cada viñeta con su tiempo, lo que pasa y la voz. Uso: node hoja.mjs → ../storyboard.jpg
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const AQUI = path.dirname(fileURLToPath(import.meta.url)), b64 = f => fs.readFileSync(path.join(AQUI, f)).toString('base64');
const V = [
  ['1', '0–4 s', 'La tiza dibuja el depósito lleno. Se abren tres agujeros y el agua empieza a salir.', 'Tu distribuidora tiene tres fugas. Y no son de agua.'],
  ['2', '4–9 s', 'Primera fuga: el agricultor pregunta y el teléfono sigue dormido. Baja el nivel.', 'Una: nadie hace seguimiento. El agricultor pregunta y nadie le vuelve a llamar.'],
  ['3', '9–14 s', 'Segunda fuga: cada consulta está en un sitio. El agua sigue bajando.', 'Dos: consultas en sitios distintos. El móvil, el correo, una libreta.'],
  ['4', '14–18 s', 'Tercera fuga: una araña teje su tela junto a los presupuestos.', 'Tres: presupuestos olvidados. Nadie sabe en qué quedaron.'],
  ['5', '18–21 s', 'Se añade un grifo con más agua, pero se sale por los mismos agujeros.', 'Más publicidad es echar más agua. Se sale igual.'],
  ['6', '21–31 s', 'Se borra el grifo. Tres tapones, tres soluciones y el depósito se llena.', 'Primero tapa las fugas: una fecha para volver a llamar, una sola lista y un repaso cada lunes. Guarda el vídeo y revísalo con tu equipo.'],
  ['Cierre', '31–36 s', 'La pizarra sube y deja ver la firma.', ''],
];
const html = `<!doctype html><html lang="es"><meta charset="utf-8"><style>
@font-face{font-family:M;src:url(data:font/woff2;base64,${b64('fonts/Montserrat.woff2')}) format('woff2');font-weight:100 900}
*{box-sizing:border-box;margin:0}
body{width:2400px;background:#f0e7d5;color:#14291d;font:500 32px/1.34 M;padding:72px}
main{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:66px 46px}
img{width:100%;display:block;border-radius:8px}
figcaption{padding-top:22px}
.t{display:flex;justify-content:space-between;align-items:baseline;font-weight:800;font-size:40px;color:#7d4e14}
.t span+span{font-size:32px}
.q{margin-top:8px}
.v{margin-top:14px;font-weight:700}
h1{font-weight:900;font-size:74px;line-height:1.04;letter-spacing:-1.5px;margin:18px 0 34px;text-wrap:balance}
.info p{margin-bottom:28px}
.info .f{font-weight:800;color:#7d4e14;font-size:34px;margin:0}
.z{display:grid;grid-template-columns:74px 1fr;gap:18px 20px;align-items:center;margin:0 0 36px}
.z i{height:22px;border-radius:5px;box-shadow:0 2px 3px #0004}
</style><main>
<section class="info"><p class="f">Vídeo 3 · viernes 8 de enero</p><h1>Las 3 fugas de ventas de una distribuidora</h1>
<p>36 segundos en vertical. Todo se dibuja a tiza en una pizarra, mientras la voz lo explica.</p>
<div class="z"><i style="background:#f3efe4"></i><span>Blanca: tu distribuidora y lo que falla</span><i style="background:#5f9fdc"></i><span>Azul: el agua, que son tus ventas</span><i style="background:#efca4f"></i><span>Amarilla: lo que se hace para arreglarlo</span></div>
<p>Voz: la Voz AGROFLOW.</p><p>Música: guitarra, marimba y contrabajo, sin letra.</p><p>Subtítulos grandes arriba, palabra a palabra.</p></section>
${V.map(([n, t, q, v], i) => `<figure><img src="data:image/png;base64,${b64(`out/v${i + 1}.png`)}"><figcaption><div class="t"><span>${n}</span><span>${t}</span></div><p class="q">${q}</p><p class="v">${v ? '«' + v + '»' : 'Sin voz, solo música.'}</p></figcaption></figure>`).join('')}
</main></html>`;
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 2400, height: 1400 } });
await p.setContent(html, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
await p.screenshot({ path: path.join(AQUI, '../storyboard.jpg'), type: 'jpeg', quality: 90, fullPage: true });
await b.close();
const voz = V.map(x => x[3]).filter(Boolean).join(' ');
console.log(voz.length, 'caracteres,', voz.split(/\s+/).length, 'palabras,', (voz.length / 15.9).toFixed(1), 's de voz');
