// Monta cada viñeta: el fotograma del mapa más sus rótulos. Uso: node vinetas.mjs <carpeta con v_TT.TT.png/json> [nombres] → out/v*.png
import { createRequire } from 'node:module'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath, pathToFileURL } from 'node:url';
const { chromium } = createRequire(import.meta.url)('playwright');
const AQUI = path.dirname(fileURLToPath(import.meta.url)), DE = process.argv[2], SOLO = process.argv[3]?.split(',');
export const V = {
  '1a': { t: '00.95', sub: [['dibuja', 'un', '*círculo'], 2], rotulos: [{ t: 'Tu almacén', x: 132, y: 852, s: 76, guia: [292, 940, 336, 1014] }] },
  '1b': { t: '03.60', sub: [['de', 'tu', '*almacén'], 2], rotulos: [{ t: '50 km', x: 262, y: 492, s: 116 }] },
  '2': { t: '05.90', nota: 1, sub: [['ya', 'te', '*compran'], 2] },
  '3': { t: '09.30', nota: 1, sub: [['y', 'se', '*enfriaron'], 2] },
  '4': { t: '12.70', nota: 1, sub: [['*quién', 'las', 'lleva'], 0] },
  '5a': { t: '15.40', nota: 1, sub: [['te', 'falta', 'la', '*lista'], 3], lista: { abre: [1, .58, 0, 0, 0, 0], llena: [0, 0, 0], cab: [0, 0, 0], hueco: 1 }, vuelo: [1, 1, .86, .34, .62, .13], sale: [2, 12, 71, 18, 68, 20] },
  '5b': { t: '20.50', nota: 1, sub: [['por', '*última', 'vez'], 1], lista: {} },
  '6': { t: '24.30', nota: 1, sub: [['*pidieron', 'precio'], 1] },
  'c': { t: '31.00', cierre: 1 },
};
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const b = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  await Promise.all(Object.entries(V).filter(([n, v]) => (!SOLO || SOLO.includes(n)) && fs.existsSync(path.join(DE, `v_${v.t}.png`))).map(async ([n, v]) => {
    const p = await b.newPage({ viewport: { width: 1080, height: 1920 } }); p.on('pageerror', e => console.log(n, e.message));
    await p.goto(pathToFileURL(path.join(AQUI, 'rotulos.html')).href);
    await p.evaluate(v => window.monta(v), { ...v, mapa: pathToFileURL(path.resolve(DE, `v_${v.t}.png`)).href, datos: JSON.parse(fs.readFileSync(path.join(DE, `v_${v.t}.json`))) });
    // nada de texto fuera de la zona segura (269-1248 de alto, 50-1030 de ancho)
    const mal = await p.evaluate(() => [...document.querySelectorAll('.w,.rot,.nota,.cab,.c,#q,#pastilla,#firma')].map(e => { const r = document.createRange(); r.selectNodeContents(e); const q = e.id || e.className.includes('w') ? e.getBoundingClientRect() : r.getBoundingClientRect(); return [e.textContent.slice(0, 24), Math.round(q.left), Math.round(q.top), Math.round(q.right), Math.round(q.bottom)]; }).filter(q => q[1] < 50 || q[3] > 1030 || q[2] < 264 || q[4] > (q[0].startsWith('Ejemplo') ? 1540 : 1250)));
    await p.screenshot({ path: path.join(AQUI, 'out', `v${n}.png`) }); console.log(n, mal.length ? 'FUERA ' + JSON.stringify(mal) : 'bien'); await p.close();
  }));
  await b.close();
}
