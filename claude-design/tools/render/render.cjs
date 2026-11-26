// Headless three.js renderer for the kitchen views.
// usage: node render.cjs job.json        (job.json = {project_root, jobs:[{..., out}]})
// node modules (three, puppeteer-core) are looked up in $KD_NODE_MODULES, then ./node_modules.
const fs = require('fs');
const path = require('path');
const http = require('http');

const NM = process.env.KD_NODE_MODULES || path.join(__dirname, 'node_modules');
const puppeteer = require(path.join(NM, 'puppeteer-core'));
const EDGE = process.env.KD_BROWSER || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';

const spec = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const ROOT = spec.project_root;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.glb': 'model/gltf-binary', '.json': 'application/json' };

function serve() {
  const srv = http.createServer((req, res) => {
    const u = decodeURIComponent(req.url.split('?')[0]);
    let file = null;
    if (u === '/' || u === '/page.html') file = path.join(__dirname, 'page.html');
    else if (u.startsWith('/three/')) file = path.join(NM, 'three', u.slice(7));
    else if (u.startsWith('/site/')) file = path.join(ROOT, u.slice(6));
    if (!file || !fs.existsSync(file)) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream' });
    fs.createReadStream(file).pipe(res);
  });
  return new Promise((ok) => srv.listen(0, '127.0.0.1', () => ok(srv)));
}

(async () => {
  const srv = await serve();
  const port = srv.address().port;
  const browser = await puppeteer.launch({
    executablePath: EDGE, headless: true,
    args: ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', '--no-first-run'],
  });
  try {
    for (const job of spec.jobs) {
      const page = await browser.newPage();
      page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log('  [page]', m.text()); });
      page.on('pageerror', (e) => console.log('  [pageerror]', e.message));
      await page.setViewport({ width: job.width, height: job.height });
      await page.goto(`http://127.0.0.1:${port}/page.html`);
      await page.waitForFunction('window.__ready === true', { timeout: 30000 });
      const t0 = Date.now();
      const url = await page.evaluate((j) => window.renderJob(j), job);
      fs.writeFileSync(job.out, Buffer.from(url.split(',')[1], 'base64'));
      console.log('wrote', job.out, `${Date.now() - t0} ms`);
      await page.close();
    }
  } finally {
    await browser.close();
    srv.close();
  }
})().catch((e) => { console.error(e); process.exit(1); });
