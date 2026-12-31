// Película completa: reparte los fotogramas entre varios navegadores y los guarda en JPEG; después ffmpeg los une.
// node render.mjs [--e=1] [--de=0] [--a=1140] [--paso=1] [--n=4] [--dir=salida] [--mp4=ruta] [--crf=11]
import fs from 'fs'; import path from 'path'; import { spawnSync } from 'child_process'; import { fileURLToPath } from 'url'; import { abrir } from './servidor.mjs';
const o = Object.fromEntries(process.argv.slice(2).map(a => a.replace(/^--/, '').split('='))), AQUI = path.dirname(fileURLToPath(import.meta.url));
const T = JSON.parse(fs.readFileSync(path.join(AQUI, '..', 'tiempos.json'))), e = +(o.e || 1), de = +(o.de || 0), a = +(o.a || Math.round(T.dur * T.fps)), paso = +(o.paso || 1), N = +(o.n || 4), dir = o.dir || path.join(AQUI, 'salida');
fs.mkdirSync(dir, { recursive: true }); const nom = n => path.join(dir, `f_${String(n).padStart(4, '0')}.jpg`), t0 = Date.now();
const cola = [], L = Math.max(paso * 8, 60); for (let i = de; i < a; i += L) cola.push([i, Math.min(a, i + L)]); let hechos = 0; const total = Math.ceil((a - de) / paso);
async function obrero() {
  const { pag, cerrar } = await abrir('cine.html?e=' + e, Math.round(1080 * e), Math.round(1920 * e)); await pag.waitForFunction('window.LISTO', null, { timeout: 90000 });
  for (let c; (c = cola.shift());) for (let n = c[0]; n < c[1]; n++) { if ((n - de) % paso) continue; const b = await pag.evaluate(k => window.foto(k), n); fs.writeFileSync(nom(n), Buffer.from(b, 'base64')); if (++hechos % 100 === 0) console.log(`${hechos}/${total} · ${((Date.now() - t0) / 1000).toFixed(0)} s`); }
  await cerrar();
}
await Promise.all(Array.from({ length: N }, obrero)); console.log(`fotogramas: ${hechos} en ${((Date.now() - t0) / 1000).toFixed(0)} s`);
if (o.mp4) {
  const r = spawnSync('ffmpeg', ['-y', '-v', 'error', '-framerate', String(T.fps / paso), '-start_number', String(de), ...(paso > 1 ? ['-pattern_type', 'glob', '-i', path.join(dir, 'f_*.jpg')] : ['-i', path.join(dir, 'f_%04d.jpg')]),
    '-vf', 'scale=in_color_matrix=bt601:in_range=full:out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', o.crf || '11', '-g', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', o.mp4], { stdio: 'inherit' });
  console.log(r.status === 0 ? `mp4: ${o.mp4} ${(fs.statSync(o.mp4).size / 1e6).toFixed(1)} MB` : 'ffmpeg falló', `· ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
process.exit(0);
