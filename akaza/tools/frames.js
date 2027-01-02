// node frames.js <scene.html> <outDir> <from> <to> [step]   scene as NNNN.jpg, banner and captions as uNNNN.png (linked when unchanged)
const { chromium } = require('playwright'); const path = require('path'), fs = require('fs');
(async () => {
  const [html, out, a, b, st = 1] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const br = await chromium.launch(), pg = await br.newPage({ viewport: { width: 1080, height: 1920 } });
  pg.on('pageerror', e => { console.error('PAGE', e.message); process.exitCode = 1; });
  await pg.goto('file://' + path.resolve(html)); await pg.evaluate(() => window.ready); let last = '', lastP = '';
  for (let f = +a; f < +b; f += +st) {
    const n = String(f).padStart(4, '0'), u = path.join(out, `u${n}.png`);
    await pg.evaluate(f => { window.show(f, 0); }, f); await pg.screenshot({ path: path.join(out, n + '.jpg'), type: 'jpeg', quality: 97 });
    const h = await pg.evaluate(f => typeof filmUI === 'function' ? filmUI(f) : ui(f), f); fs.rmSync(u, { force: true });
    if (h === last) fs.linkSync(lastP, u); else { await pg.evaluate(f => { window.show(f, 1); }, f); await pg.screenshot({ path: u, omitBackground: true }); last = h; lastP = u; }
  }
  await br.close();
})();
