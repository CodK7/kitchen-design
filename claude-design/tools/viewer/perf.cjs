// Measure viewer.html: load stages, lights, draw calls, idle drawing, frame rate during a real mouse drag,
// and the cost of one full-quality frame.   node viewer/perf.cjs [W H dpr]   (HTML=path to test another file)
const puppeteer = require('puppeteer-core');
const path = require('path');
(async () => {
  const W = +(process.argv[2] || 1440), H = +(process.argv[3] || 900), dpr = +(process.argv[4] || 1);
  const browser = await puppeteer.launch({
    executablePath: require('./browser_path.cjs'),
    headless: 'new', args: ['--use-angle=d3d11', '--enable-webgl', '--ignore-gpu-blocklist', '--enable-gpu-rasterization', `--window-size=${W},${H}`],
  });
  const page = await browser.newPage();
  await page.setViewport({ width: W, height: H, deviceScaleFactor: dpr });
  page.on('pageerror', (e) => console.log('pageerror:', e.message));
  page.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') console.log('console:', m.type(), m.text()); });
  const file = process.env.HTML || path.resolve(__dirname, '..', '..', 'viewer.html');
  const url = 'file:///' + file.replace(/\\/g, '/') + (process.env.QS || '');
  const t0 = Date.now();
  await page.goto(url, { waitUntil: 'load', timeout: 180000 });
  const tLoad = Date.now() - t0;
  await page.waitForSelector('#loading.done', { timeout: 180000 });
  const tReady = Date.now() - t0;
  // count every draw from here on
  await page.evaluate(() => {
    const { renderer } = window.__kd;
    window.__draws = [];
    const r = renderer.render.bind(renderer);
    renderer.render = (s, c) => { r(s, c); window.__draws.push([performance.now(), renderer.getPixelRatio()]); };
  });
  const stat = await page.evaluate(() => {
    const { renderer, scene } = window.__kd;
    const gl = renderer.getContext();
    const dbg = gl.getExtension('WEBGL_debug_renderer_info');
    const lights = {}; let meshes = 0, transmissive = 0;
    scene.traverse((o) => {
      if (o.isLight) lights[o.type] = (lights[o.type] || 0) + 1;
      if (o.isMesh) { meshes++; if (o.material.transmission > 0) transmissive++; }
    });
    const marks = Object.fromEntries(performance.getEntriesByType('mark').filter((m) => m.name.startsWith('kd-')).map((m) => [m.name, Math.round(m.startTime)]));
    return { gpu: dbg ? gl.getParameter(dbg.UNMASKED_RENDERER_WEBGL) : '?', marks, lights, meshes, transmissive,
      drawCalls: renderer.info.render.calls, triangles: renderer.info.render.triangles, programs: renderer.info.programs.length,
      quality: window.__kd.stats ? window.__kd.stats() : null };
  });
  // idle: nothing should be drawn
  await new Promise((r) => setTimeout(r, 1500));
  const idleDraws = await page.evaluate(() => window.__draws.length);
  stat.quality_after_idle = await page.evaluate(() => (window.__kd.stats ? window.__kd.stats() : null));
  // drag to orbit for ~3 s
  const cx = W / 2, cy = H / 2;
  await page.mouse.move(cx, cy);
  const dragStart = await page.evaluate(() => performance.now());
  await page.mouse.down();
  for (let i = 0; i < 180; i++) { await page.mouse.move(cx + Math.sin(i / 30) * 300, cy + Math.cos(i / 45) * 40); await new Promise((r) => setTimeout(r, 16)); }
  const dragEnd = await page.evaluate(() => performance.now());
  await page.mouse.up();
  await new Promise((r) => setTimeout(r, 2500));
  const drag = await page.evaluate((a, b) => {
    const d = window.__draws.filter(([t]) => t >= a && t <= b);
    const late = d.filter(([t]) => t >= a + 1000);   // after the first second (resolution has adapted)
    const gaps = []; for (let i = 1; i < late.length; i++) gaps.push(late[i][0] - late[i - 1][0]);
    gaps.sort((x, y) => x - y);
    const after = window.__draws.filter(([t]) => t > b);
    const last = window.__draws[window.__draws.length - 1];
    return {
      fps_whole_drag: +(d.length / ((b - a) / 1000)).toFixed(1),
      fps_after_1s: +(late.length / ((b - a - 1000) / 1000)).toFixed(1),
      frameMs_median: gaps.length ? +gaps[gaps.length >> 1].toFixed(1) : null,
      frameMs_p90: gaps.length ? +gaps[Math.floor(gaps.length * 0.9)].toFixed(1) : null,
      motionRatios: [...new Set(d.map(([, r]) => r))],
      drawsAfterRelease: after.length, settleMs: after.length ? Math.round(after[after.length - 1][0] - b) : 0,
      finalRatio: last ? last[1] : null,
    };
  }, dragStart, dragEnd);
  // one full-quality frame, timed
  const still = await page.evaluate(() => {
    const { renderer, scene, camera } = window.__kd;
    const gl = renderer.getContext(), px = new Uint8Array(4), t = [];
    for (let i = 0; i < 6; i++) { const a = performance.now(); renderer.render(scene, camera); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); t.push(performance.now() - a); }
    t.sort((a, b) => a - b); return { stillFrameMs: +t[3].toFixed(1), ratio: renderer.getPixelRatio(), calls: renderer.info.render.calls };
  });
  console.log(JSON.stringify({ html_load_ms: tLoad, ready_ms: tReady, ...stat, idleDrawsIn1500ms: idleDraws, drag, still }, null, 1));
  await browser.close();
})();
