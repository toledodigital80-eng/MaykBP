// node render.mjs --sheet=1,5,9 [--w=360] [--out=out/check.jpg]   -> hoja de fotogramas
// node render.mjs --video [--fps=24] [--workers=3] [--out=out/animacion.mp4] [--range=a:b]
import pw from '/opt/node22/lib/node_modules/playwright/index.js';
import {spawn, execFileSync} from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path';
const {chromium} = pw;
const arg = (k, d) => { const a = process.argv.find((x) => x.startsWith('--' + k)); if (!a) return d; const v = a.split('=')[1]; return v === undefined ? true : v; };
const DIR = path.dirname(new URL(import.meta.url).pathname);
const URL_ = 'file://' + path.join(DIR, 'index.html');
async function page(browser) {
  const p = await browser.newPage({viewport: {width: 1080, height: 1920}});
  p.on('pageerror', (e) => console.error('pageerror', e.message));
  p.on('console', (m) => { if (m.type() === 'error') console.error('console', m.text()); });
  await p.goto(URL_); await p.waitForFunction(() => window.__ready);
  return p;
}
const grab = (p, t) => p.evaluate((t) => { window.renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', 0.93).split(',')[1]; }, t);
const launch = () => chromium.launch({args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist']});
if (arg('sheet')) {
  const times = arg('sheet').split(',').map(Number);
  const b = await launch(); const p = await page(b);
  const tmp = path.join(DIR, 'out/sheet'); fs.rmSync(tmp, {recursive: true, force: true}); fs.mkdirSync(tmp, {recursive: true});
  const files = [];
  for (const [i, t] of times.entries()) { const t0 = Date.now(); fs.writeFileSync(path.join(tmp, `s${i}.jpg`), Buffer.from(await grab(p, t), 'base64')); files.push(path.join(tmp, `s${i}.jpg`)); console.log('t', t, Date.now() - t0, 'ms'); }
  await b.close();
  const out = arg('out', 'out/check.jpg');
  execFileSync('python3', [path.join(DIR, 'sheet.py'), tmp, path.join(DIR, out), String(arg('w', 360)), String(arg('cols', Math.min(times.length, 5)))]);
  console.log('ok', out);
} else if (arg('video')) {
  const fps = +arg('fps', 24), workers = +arg('workers', 3);
  const [a, bnd] = (arg('range', '0:36')).split(':').map(Number);
  const n0 = Math.round(a * fps), n1 = Math.round(bnd * fps);
  const fdir = path.join(DIR, 'out/frames'); fs.mkdirSync(fdir, {recursive: true});
  const todo = []; for (let n = n0; n < n1; n++) if (!fs.existsSync(path.join(fdir, `f${String(n).padStart(5, '0')}.jpg`))) todo.push(n);
  console.log('frames to render', todo.length);
  let next = 0, done = 0; const T0 = Date.now();
  await Promise.all(Array.from({length: workers}, async () => {
    const b = await launch(); const p = await page(b);
    while (next < todo.length) {
      const n = todo[next++];
      const f = path.join(fdir, `f${String(n).padStart(5, '0')}.jpg`);
      fs.writeFileSync(f + '.tmp', Buffer.from(await grab(p, n / fps), 'base64')); fs.renameSync(f + '.tmp', f);
      if (++done % 24 === 0) console.log(done, '/', todo.length, ((Date.now() - T0) / done / 1000).toFixed(2), 's/frame');
    }
    await b.close();
  }));
  const out = path.join(DIR, arg('out', 'out/animacion.mp4'));
  execFileSync('ffmpeg', ['-v', 'error', '-y', '-framerate', String(fps), '-start_number', String(n0), '-i', path.join(fdir, 'f%05d.jpg'), '-frames:v', String(n1 - n0), '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium', out]);
  console.log('ok', out);
}
