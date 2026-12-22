// Captura la landing (escritorio y móvil) para usarla como textura en Blender.
// La cabecera se captura aparte porque en la web es fija ("sticky") y no se desplaza con el scroll.
// Uso: npm run build && npx vite preview --port 4173 &  node blender/capturar_landing.cjs
const { chromium } = require('playwright');
const path = require('path');

const URL = process.env.LANDING_URL || 'http://localhost:4173/';
const OUT = path.join(__dirname, 'texturas');

async function capturar(browser, nombre, viewport, escala, altoMax) {
  const page = await browser.newPage({ viewport, deviceScaleFactor: escala });
  await page.goto(URL, { waitUntil: 'networkidle' });
  // Recorre la página para disparar las animaciones "al entrar en pantalla"
  const alto = await page.evaluate(() => document.body.scrollHeight);
  for (let y = 0; y < alto; y += viewport.height / 2) {
    await page.evaluate((yy) => window.scrollTo(0, yy), y);
    await page.waitForTimeout(120);
  }
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.waitForTimeout(800);
  // Oculta elementos flotantes (botón de WhatsApp, avisos) que se repetirían en la captura
  await page.addStyleTag({ content: '.fixed{display:none!important}' });
  const cab = page.locator('header').first();
  await cab.screenshot({ path: path.join(OUT, `${nombre}_cabecera.png`) });
  const caja = await cab.boundingBox();
  await page.addStyleTag({ content: 'header.sticky{visibility:hidden!important}' });
  await page.screenshot({
    path: path.join(OUT, `${nombre}.png`), fullPage: true,
    clip: { x: 0, y: 0, width: viewport.width, height: altoMax },
  });
  const secciones = await page.evaluate(() => [...document.querySelectorAll('h1,h2')]
    .map((h) => `${Math.round(h.getBoundingClientRect().top + scrollY)}: ${h.textContent.slice(0, 50)}`));
  console.log(nombre, 'cabecera', caja, secciones);
  await page.close();
}

(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  await Promise.all([
    capturar(browser, 'landing_escritorio', { width: 1440, height: 900 }, 2, 5000),
    capturar(browser, 'landing_movil', { width: 390, height: 844 }, 3, 3600),
  ]);
  await browser.close();
})();
