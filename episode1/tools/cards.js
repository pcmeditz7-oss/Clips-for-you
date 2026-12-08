// usage: node cards.js cards.json outdir
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path');
const F = '/tmp/claude-0/s/489504999880/scratchpad/fonts';
const [,, spec, out] = process.argv;
const cards = JSON.parse(fs.readFileSync(spec, 'utf8'));
const b64 = f => 'data:font/ttf;base64,' + fs.readFileSync(F + '/' + f).toString('base64');
const css = `
@font-face{font-family:Hind;src:url(${b64('Hind-Bold.ttf')});font-weight:700}
@font-face{font-family:HindS;src:url(${b64('Hind-SemiBold.ttf')})}
@font-face{font-family:Anton;src:url(${b64('Anton-Regular.ttf')})}
html,body{margin:0;width:1920px;height:1080px;background:transparent;overflow:hidden}
.wrap{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}
.bg{background:radial-gradient(ellipse at center,rgba(0,0,0,.55),rgba(0,0,0,.85))}
.kicker{font-family:Anton;font-size:46px;letter-spacing:14px;color:#f5c542;text-shadow:0 4px 18px #000}
.title{font-family:Hind;font-weight:700;font-size:130px;color:#fff;line-height:1.15;text-shadow:0 6px 30px #000,0 0 2px #000}
.sub{font-family:HindS;font-size:52px;color:#e8e8e8;margin-top:18px;text-shadow:0 4px 16px #000}
.bar{width:220px;height:6px;background:#f5c542;margin:26px 0;border-radius:3px}
.lower{position:absolute;left:90px;bottom:110px;text-align:left}
.lower .k{font-family:Anton;font-size:34px;letter-spacing:8px;color:#f5c542;text-shadow:0 3px 12px #000}
.lower .t{font-family:Hind;font-weight:700;font-size:84px;color:#fff;text-shadow:0 5px 22px #000;line-height:1.1}
.lower .b{width:160px;height:5px;background:#f5c542;margin-top:12px}
.credit{position:absolute;right:60px;bottom:50px;font-family:HindS;font-size:30px;color:#fff;background:rgba(0,0,0,.55);padding:10px 22px;border-left:5px solid #f5c542;border-radius:4px}
`;
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const c of cards) {
    let body = '';
    if (c.type === 'full') body = `<div class="wrap ${c.bg ? 'bg' : ''}"><div class="kicker">${c.kicker||''}</div><div class="bar"></div><div class="title">${c.title}</div>${c.sub?`<div class="sub">${c.sub}</div>`:''}</div>`;
    if (c.type === 'lower') body = `<div class="lower"><div class="k">${c.kicker||''}</div><div class="t">${c.title}</div><div class="b"></div></div>`;
    if (c.type === 'credit') body = `<div class="credit">${c.title}</div>`;
    await p.setContent(`<html><head><style>${css}</style></head><body>${body}</body></html>`);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(out, c.name + '.png'), omitBackground: true });
  }
  await b.close();
})();
