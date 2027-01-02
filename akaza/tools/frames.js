// node frames.js <scene.html> <outDir> <from> <to> [step]   renders frames as PNG in headless Chromium
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
(async () => {
  const [html, out, a, b, st = 1] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const br = await chromium.launch(), pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on('pageerror', e => { console.error('PAGE', e.message); process.exitCode = 1; });
  await pg.goto('file://' + path.resolve(html)); await pg.evaluate(() => window.ready);
  for (let f = +a; f < +b; f += +st) { await pg.evaluate(f => window.show(f), f); await pg.screenshot({ path: path.join(out, String(f).padStart(4, '0') + '.png') }); }
  await br.close();
})();
