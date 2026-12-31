// Guarda cuándo suena cada trazo, cada chorro y cada gota: node sucesos.mjs → ../sucesos.json (lo lee sonido/efectos.py)
import fs from 'fs'; import { abrir } from './servidor.mjs';
const { pag, cerrar } = await abrir('cine.html?e=.25', 270, 480); await pag.waitForFunction('window.LISTO', null, { timeout: 60000 });
const s = await pag.evaluate(() => window.SUCESOS); fs.writeFileSync(new URL('../sucesos.json', import.meta.url), JSON.stringify(s, (k, v) => typeof v === 'number' ? Math.round(v * 1e4) / 1e4 : v));
console.log('trazos', s.tiza.length, '· chorros', JSON.stringify(s.corre), '· gotas', JSON.stringify(s.gotas)); await cerrar();
