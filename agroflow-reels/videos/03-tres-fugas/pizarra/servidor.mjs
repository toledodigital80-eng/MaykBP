// Servidor mínimo de esta carpeta + captura de fotogramas con el Chromium instalado.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { createRequire } from 'module'; import { fileURLToPath } from 'url';
const { chromium } = createRequire(import.meta.url)('playwright');
export const AQUI = path.dirname(fileURLToPath(import.meta.url));
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.svg': 'image/svg+xml', '.json': 'application/json', '.woff2': 'font/woff2', '.png': 'image/png', '.jpg': 'image/jpeg' };
export async function abrir(ruta, W, H) {
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/tiempos.json' ? path.join(AQUI, '..', 'tiempos.json') : path.join(AQUI, path.normalize(u).replace(/^(\.\.[/\\])+/, '')); fs.readFile(f, (e, d) => { if (e) { r.writeHead(404); r.end(); } else { r.writeHead(200, { 'content-type': MIME[path.extname(f)] || 'application/octet-stream' }); r.end(d); } }); });
  await new Promise(k => srv.listen(0, '127.0.0.1', k));
  const nav = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const pag = await nav.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  pag.on('console', m => { if (m.type() !== 'warning' || !/GL Driver|GPU stall/.test(m.text())) console.log('[pág]', m.text()); });
  pag.on('pageerror', e => console.log('[error]', e.message));
  await pag.goto(`http://127.0.0.1:${srv.address().port}/${ruta}`);
  return { pag, cerrar: async () => { await nav.close(); srv.close(); } };
}
