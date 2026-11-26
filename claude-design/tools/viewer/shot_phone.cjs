// Phone screenshots of viewer.html (412x891 CSS px, touch, dpr 2.5): node viewer/shot_phone.cjs out_prefix [forcedark]
// Steps: as opened, after tapping the panel arrow, after choosing a view and a scene. QS='?lang=ar' for Arabic, HTML=other file.
const puppeteer = require('puppeteer-core');
const path = require('path');
(async () => {
  const out = process.argv[2] || 'phone';
  const forceDark = process.argv[3] === 'forcedark';   // Chromium's automatic dark mode, as on many Android phones
  const browser = await puppeteer.launch({
    executablePath: require('./browser_path.cjs'), headless: 'new',
    args: ['--use-angle=d3d11', '--enable-webgl', '--ignore-gpu-blocklist', ...(forceDark ? ['--enable-features=WebContentsForceDark'] : [])],
  });
  const page = await browser.newPage();
  await page.setUserAgent('Mozilla/5.0 (Linux; Android 15; SM-S938B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36');
  await page.setViewport({ width: 412, height: 891, deviceScaleFactor: 2.5, isMobile: true, hasTouch: true });
  page.on('pageerror', (e) => console.log('pageerror:', e.message));
  const url = 'file:///' + (process.env.HTML || path.resolve(__dirname, '..', '..', 'viewer.html')).replace(/\\/g, '/') + (process.env.QS || '');
  await page.goto(url, { waitUntil: 'load', timeout: 120000 });
  await page.waitForSelector('#loading.done', { timeout: 120000 });
  await new Promise((r) => setTimeout(r, 1800));
  await page.screenshot({ path: `${out}-1-opened.png` });
  if (await page.$('#panels')) { await page.tap('#panels'); await new Promise((r) => setTimeout(r, 700)); }
  await page.screenshot({ path: `${out}-2-panels.png` });
  for (const sel of ['[data-view=island]', '[data-scene=day]']) {
    const el = await page.$(sel);
    if (el) { await el.evaluate((e) => e.scrollIntoView({ inline: 'center', block: 'nearest' })); await el.tap(); }
    await new Promise((r) => setTimeout(r, 400));
  }
  await new Promise((r) => setTimeout(r, 1500));
  await page.screenshot({ path: `${out}-3-chosen.png` });
  const info = await page.evaluate(() => {
    const vis = (s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.width), Math.round(r.height)]; };
    return { overflowX: document.documentElement.scrollWidth - innerWidth, title: vis('#title'), bar: vis('#bar'), panels: vis('#panels') };
  });
  console.log(JSON.stringify(info));
  await browser.close();
})();
