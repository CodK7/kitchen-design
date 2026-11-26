// Screenshots of every <section> of a local HTML page in headless Edge: node viewer/shot_page.cjs file.html out_prefix W H [mobile]
const puppeteer = require('puppeteer-core');
const path = require('path');
const { pathToFileURL } = require('url');
(async () => {
  const [file, out, W = 1440, H = 900, mobile] = process.argv.slice(2);
  const browser = await puppeteer.launch({ executablePath: require('./browser_path.cjs'), headless: 'new' });
  const page = await browser.newPage();
  await page.setViewport({ width: +W, height: +H, deviceScaleFactor: 1, isMobile: !!mobile });
  page.on('pageerror', (e) => console.log('pageerror:', e.message));
  page.on('console', (m) => m.type() === 'error' && console.log('console error:', m.text()));
  await page.goto(pathToFileURL(path.resolve(file)).href + (process.env.QS || ''), { waitUntil: 'load', timeout: 120000 });   // QS='?lang=ar'
  await new Promise((r) => setTimeout(r, 1500));
  const n = await page.evaluate(() => document.querySelectorAll('section').length);
  const sw = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  console.log('sections', n, 'horizontal overflow px', sw);
  for (let i = 0; i < n; i++) {
    await page.evaluate((k) => document.querySelectorAll('section')[k].scrollIntoView({ behavior: 'instant' }), i);
    await new Promise((r) => setTimeout(r, 400));
    await page.screenshot({ path: `${out}-${String(i).padStart(2, '0')}.png` });
  }
  await browser.close();
})();
