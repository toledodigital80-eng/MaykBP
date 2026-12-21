// Captura la landing completa (escritorio y móvil) para usarla como textura en Blender.
// Uso: npm run build && npx vite preview --port 4173 &  node blender/capturar_landing.cjs
const { chromium } = require('playwright');
const path = require('path');

const URL = process.env.LANDING_URL || 'http://localhost:4173/';
const OUT = path.join(__dirname, 'texturas');

async function capturar(browser, nombre, viewport, escala) {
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
  await page.screenshot({ path: path.join(OUT, `${nombre}.png`), fullPage: true });
  console.log(nombre, alto);
  await page.close();
}

(async () => {
  require('fs').mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  await capturar(browser, 'landing_escritorio', { width: 1440, height: 900 }, 1);
  await capturar(browser, 'landing_movil', { width: 390, height: 844 }, 2);
  await browser.close();
})();
