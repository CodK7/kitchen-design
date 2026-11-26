// Which font actually draws each element? node viewer/font_check.cjs file.html "?lang=ar" "h1,h2,p,.label"
const puppeteer = require('puppeteer-core');
const path = require('path');
const { pathToFileURL } = require('url');
(async () => {
  const [file, qs = '', sel = 'h1,h2,p'] = process.argv.slice(2);
  const browser = await puppeteer.launch({ executablePath: require('./browser_path.cjs'), headless: 'new' });
  const page = await browser.newPage();
  await page.goto(pathToFileURL(path.resolve(file)).href + qs, { waitUntil: 'load', timeout: 120000 });
  await page.evaluate(() => document.fonts.ready);
  const cdp = await page.target().createCDPSession();
  await cdp.send('DOM.enable'); await cdp.send('CSS.enable');
  const { root } = await cdp.send('DOM.getDocument', { depth: -1 });
  for (const s of sel.split(',')) {
    const { nodeIds } = await cdp.send('DOM.querySelectorAll', { nodeId: root.nodeId, selector: s.trim() });
    const seen = new Set();
    for (const id of nodeIds.slice(0, 40)) {
      try {
        const { fonts } = await cdp.send('CSS.getPlatformFontsForNode', { nodeId: id });
        const k = fonts.map((f) => `${f.familyName}${f.isCustomFont ? '*' : ''}:${f.glyphCount}`).join(' + ');
        if (k && !seen.has(k)) { seen.add(k); console.log(s.trim().padEnd(10), k); }
      } catch (e) { /* hidden node */ }
    }
  }
  const status = await page.evaluate(() => [...document.fonts].map((f) => `${f.family} ${f.weight} ${f.status}`));
  console.log('faces:', status.join(' | '));
  await browser.close();
})();
