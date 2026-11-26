// Screenshot viewer.html in headless Edge: node viewer/shot.cjs out_prefix [w h]
// Each step: [label, js-to-run-in-page]
const puppeteer = require('puppeteer-core');
const path = require('path');
(async () => {
  const out = process.argv[2] || 'shot';
  const W = +(process.argv[3] || 1440), H = +(process.argv[4] || 900);
  const browser = await puppeteer.launch({
    executablePath: require('./browser_path.cjs'),
    headless: 'new', args: ['--use-angle=d3d11', '--enable-webgl', '--ignore-gpu-blocklist', `--window-size=${W},${H}`],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  page.on('console', (m) => console.log('console:', m.type(), m.text()));
  page.on('pageerror', (e) => console.log('pageerror:', e.message));
  const url = 'file:///' + (process.env.HTML || path.resolve(__dirname, '..', '..', 'viewer.html')).replace(/\\/g, '/');   // HTML=other file
  const qs = process.env.QS || '';   // QS='?lang=ar'
  await page.goto(url + qs, { waitUntil: 'load', timeout: 120000 });
  await page.waitForSelector('#loading.done', { timeout: 120000 });
  const steps = JSON.parse(process.argv[5] || '[["oblique-evening", ""]]');
  for (const [label, js] of steps) {
    if (js) await page.evaluate(js);
    await new Promise((r) => setTimeout(r, 2200));
    await page.screenshot({ path: `${out}-${label}.png` });
    console.log('shot', label);
  }
  await browser.close();
})();
