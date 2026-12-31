// Fotogramas sueltos: node cine.mjs <escala> <carpeta> t1 t2 …  → carpeta/f_<t>.jpg (y tiempos por fotograma)
import fs from 'fs'; import path from 'path'; import { abrir } from './servidor.mjs';
const [e, dir, ...ts] = process.argv.slice(2), n0 = Date.now(); fs.mkdirSync(dir, { recursive: true });
const { pag, cerrar } = await abrir('cine.html?e=' + e, Math.round(1080 * e), Math.round(1920 * e));
await pag.waitForFunction('window.LISTO', null, { timeout: 60000 }); const l = [`listo ${((Date.now() - n0) / 1000).toFixed(1)}s`];
for (const t of ts) { const a = Date.now(), b = await pag.evaluate(n => window.foto(n), Math.round(t * 30)); fs.writeFileSync(path.join(dir, `f_${(+t).toFixed(2).padStart(5, '0')}.jpg`), Buffer.from(b, 'base64')); l.push(`${t}:${Date.now() - a}ms`); }
console.log(l.join(' ')); await cerrar();
