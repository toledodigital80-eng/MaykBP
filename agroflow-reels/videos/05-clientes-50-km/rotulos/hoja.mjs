// Lámina del storyboard: cada viñeta con su tiempo, lo que pasa y la voz. Uso: node hoja.mjs → ../storyboard.jpg
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const AQUI = path.dirname(fileURLToPath(import.meta.url)), b64 = f => fs.readFileSync(path.join(AQUI, f)).toString('base64');
const V = [
  ['1', '0–4,5 s', ['1a', '1b'], 'Es de noche y solo hay una luz: tu almacén. De él sale una línea que llega a 50 km y gira como un compás hasta cerrar el círculo.', 'Dibuja un círculo de cincuenta kilómetros alrededor de tu almacén.'],
  ['2', '4,5–6,7 s', ['2'], 'Se encienden en dorado las fincas que ya compran.', 'Dentro hay fincas que ya te compran.'],
  ['3', '6,7–9,6 s', ['3'], 'Otras se encienden y se van enfriando, una a una, hasta quedarse azules.', 'Otras te pidieron precio y se enfriaron.'],
  ['4', '9,6–13 s', ['4'], 'La cámara sube y salen las demás, por toda la comarca, sin luz.', 'De las demás no sabes ni quién las lleva.'],
  ['5', '13–21,7 s', ['5a', '5b'], 'Las fincas se despegan del mapa y caen en una lista vacía. Las columnas se rellenan según las nombra la voz.', 'Quizá no te faltan clientes. Te falta la lista. Apunta quién lleva cada finca, qué cultiva y cuándo hablasteis por última vez.'],
  ['6', '21,7–25 s', ['6'], 'Amanece. Del almacén sale una ruta hacia cada finca que pidió precio y, al llegar, se enciende.', 'Y empieza por las que ya te pidieron precio.'],
  ['Cierre', '25–34 s', ['c'], 'El almacén del principio, ya de día. Botón y firma.', '¿Lo vemos en tu zona? Escríbeme por privado.'],
];
const html = `<!doctype html><html lang="es"><meta charset="utf-8"><style>
@font-face{font-family:M;src:url(data:font/woff2;base64,${b64('fonts/Montserrat.woff2')}) format('woff2');font-weight:100 900}
*{box-sizing:border-box;margin:0}
body{width:3000px;background:#f0e7d5;color:#14291d;font:500 36px/1.32 M;padding:80px}
main{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:76px 44px}
figure.dos{grid-column:span 2}
.i{display:grid;grid-template-columns:1fr;gap:44px}.dos .i{grid-template-columns:1fr 1fr}
img{width:100%;display:block;border-radius:10px}
figcaption{padding-top:24px}
.t{display:flex;justify-content:space-between;align-items:baseline;font-weight:800;font-size:46px;color:#7d4e14}
.t span+span{font-size:36px}
.q{margin-top:8px}
.v{margin-top:16px;font-weight:700}
h1{font-weight:900;font-size:78px;line-height:1.04;letter-spacing:-1.5px;margin:20px 0 38px}
.info p{margin-bottom:30px}
.info .f{font-weight:800;color:#7d4e14;font-size:32px;margin:0;white-space:nowrap}
.z{display:grid;grid-template-columns:52px 1fr;gap:22px 22px;align-items:center;margin:0 0 42px}
.z i{width:44px;height:44px;border-radius:50%;box-shadow:0 0 0 5px #14291d}
</style><main>
<section class="info"><p class="f">Vídeo 5 · miércoles 13 de enero</p><h1>Tus clientes potenciales en 50 km</h1>
<p>34 segundos en vertical. Un mapa en 3D que empieza de noche y termina de día.</p>
<div class="z"><i style="background:radial-gradient(#fff 14%,#ffe2ab 38%,#8c7a55 100%)"></i><span>Blanca: tu almacén y lo que sale de él</span><i style="background:radial-gradient(#fff6e0 10%,#f5bb5c 42%,#8a5e1e 100%)"></i><span>Dorada: ya te compra</span><i style="background:radial-gradient(#eef4ff 10%,#4f86ff 42%,#1f3f8c 100%)"></i><span>Azul: te pidió precio y se enfrió</span><i style="background:radial-gradient(#14291d 46%,#f3efe4 50%,#f3efe4 60%,#14291d 66%)"></i><span>Aro: no sabes quién la lleva</span></div>
<p>Voz: la Voz AGROFLOW o la tuya.</p><p>Música: piano, arpa y cuerdas, sin letra.</p><p>Subtítulos grandes arriba, palabra a palabra.</p></section>
${V.map(([n, t, im, q, v]) => `<figure class="${im.length > 1 ? 'dos' : ''}"><div class="i">${im.map(i => `<img src="data:image/png;base64,${b64(`out/v${i}.png`)}">`).join('')}</div><figcaption><div class="t"><span>${n}</span><span>${t}</span></div><p class="q">${q}</p><p class="v">«${v}»</p></figcaption></figure>`).join('')}
</main></html>`;
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 3000, height: 1400 } });
await p.setContent(html, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready);
await p.screenshot({ path: path.join(AQUI, '../storyboard.jpg'), type: 'jpeg', quality: 90, fullPage: true });
await b.close();
const voz = V.map(x => x[4]).join(' ');
console.log(voz.length, 'caracteres,', voz.split(/\s+/).length, 'palabras,', (voz.length / 15.2).toFixed(1), 's de voz');
