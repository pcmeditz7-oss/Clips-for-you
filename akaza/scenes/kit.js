// Paper-cutout storybook kit, matched to the reference frames of the
// paper-cutout-video-engine skill (Powered by Tech Unlocked): thin brown ink,
// gouache fills with soft airbrushed patches, organic wobbly shapes.
const INK = '#3b2114', FPS = 30;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
const prog = (f, a, b) => clamp((f - a) / (b - a));
const easeOut = t => 1 - Math.pow(1 - t, 3), easeIn = t => t * t * t, easeIO = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const backOut = t => t <= 0 ? 0 : t >= 1 ? 1 : 1 + 2.7 * Math.pow(t - 1, 3) + 1.7 * Math.pow(t - 1, 2);
const step12 = f => Math.floor(f / 2.5) * 2.5;
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const mixPose = (a, b, t) => Object.fromEntries(Object.keys(a).map(k => [k, Array.isArray(a[k]) ? a[k].map((v, i) => lerp(v, b[k][i], t)) : lerp(a[k], b[k], t)]));

let uid = 0, grads = {};
const begin = () => { uid = 0; grads = {}; };
const n1 = v => (+v).toFixed(1);
function soft(x, y, rx, ry, c, o = .5, rot = 0) { // airbrushed patch
  const id = 'g' + c.replace('#', ''); grads[id] = c;
  return `<ellipse cx="0" cy="0" rx="${n1(rx)}" ry="${n1(ry)}" fill="url(#${id})" opacity="${o}" transform="translate(${n1(x)} ${n1(y)}) rotate(${rot})"/>`;
}
const gradDefs = () => Object.entries(grads).map(([id, c]) => `<radialGradient id="${id}"><stop offset="0" stop-color="${c}"/><stop offset=".45" stop-color="${c}" stop-opacity=".62"/><stop offset="1" stop-color="${c}" stop-opacity="0"/></radialGradient>`).join('');

// smooth hand-cut outline; points marked 'c' stay sharp corners
function sm(pts, closed = true, k = .17) {
  const n = pts.length, at = i => closed ? pts[(i + n) % n] : pts[clamp(i, 0, n - 1)];
  let d = `M${n1(pts[0][0])},${n1(pts[0][1])}`;
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const a = at(i - 1), b = at(i), c = at(i + 1), e = at(i + 2);
    const c1 = b[2] ? [b[0] + (c[0] - b[0]) / 3, b[1] + (c[1] - b[1]) / 3] : [b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k];
    const c2 = c[2] ? [c[0] - (c[0] - b[0]) / 3, c[1] - (c[1] - b[1]) / 3] : [c[0] - (e[0] - b[0]) * k, c[1] - (e[1] - b[1]) * k];
    d += ` C${n1(c1[0])},${n1(c1[1])} ${n1(c2[0])},${n1(c2[1])} ${n1(c[0])},${n1(c[1])}`;
  }
  return d + (closed ? 'Z' : '');
}
// swept hair: [valley, tip, valley, tip, ... valley]
function mane(v, b = .2) {
  let d = `M${v[0]}`;
  for (let i = 1; i < v.length; i++) { const [x0, y0] = v[i - 1], [x1, y1] = v[i], k = i % 2 ? b : b * .55; d += ` Q${n1((x0 + x1) / 2 - (y1 - y0) * k)},${n1((y0 + y1) / 2 + (x1 - x0) * k)} ${x1},${y1}`; }
  return d + 'Z';
}
const line = (d, sw = 5, c = INK, x = '') => `<path d="${Array.isArray(d) ? sm(d, false) : d}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" ${x}/>`;
const flat = (d, c, o = 1) => `<path d="${Array.isArray(d) ? sm(d) : d}" fill="${c}" opacity="${o}"/>`;
// filled cutout: colour, clipped shading, then the ink line on top
function cut(d, fill, shade = '', sw = 5, ink = INK) {
  const p = Array.isArray(d) ? sm(d) : d, id = 'c' + (++uid);
  return `<path d="${p}" fill="${fill}"/>` + (shade ? `<clipPath id="${id}"><path d="${p}"/></clipPath><g clip-path="url(#${id})">${shade}</g>` : '') + (sw ? line(p, sw, ink) : '');
}
const G = (t, c, x = '') => `<g transform="${t}" ${x}>${c}</g>`;
// limb between two joints. prof = [t, halfWidthA, halfWidthB]
function limb(a, b, prof, fill, shade = () => '', sw = 5) {
  const L = Math.hypot(b[0] - a[0], b[1] - a[1]), ang = Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI;
  const up = prof.map(p => [p[0] * L, -p[1]]), dn = prof.map(p => [p[0] * L, p[2] ?? p[1]]).reverse();
  const f = prof[0], e = prof[prof.length - 1];
  const pts = [[f[0] * L - f[1] * .8, 0], ...up, [e[0] * L + e[1] * .7, 0], ...dn];
  return G(`translate(${n1(a[0])} ${n1(a[1])}) rotate(${n1(ang)})`, cut(pts, fill, shade(L), sw));
}
const band = (x, w, c, sw) => line(`M${n1(x)},${-w} Q${n1(x + w * .32)},0 ${n1(x)},${w}`, sw, c);
const pin = (p, c = '#00000022') => `<circle cx="${n1(p[0])}" cy="${n1(p[1])}" r="5.5" fill="#caa46a" stroke="${INK}" stroke-width="2.5"/>`;
const castShadow = (x, y, rx, ry, o = .45) => soft(x, y, rx, ry, '#140a10', o);

const FILTERS = seed => `
<filter id="ink" x="-4%" y="-4%" width="108%" height="108%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="3" seed="${seed}"/><feDisplacementMap in="SourceGraphic" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="inkBg" x="-2%" y="-2%" width="104%" height="104%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="3" seed="7"/><feDisplacementMap in="SourceGraphic" scale="12" xChannelSelector="R" yChannelSelector="G" result="d"/><feGaussianBlur in="d" stdDeviation="1.1"/></filter>
<filter id="far" x="-2%" y="-2%" width="104%" height="104%"><feTurbulence type="fractalNoise" baseFrequency=".014" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="14" xChannelSelector="R" yChannelSelector="G" result="d"/><feGaussianBlur in="d" stdDeviation="3.4"/></filter>
<filter id="drop" x="-20%" y="-10%" width="140%" height="125%"><feDropShadow dx="7" dy="9" stdDeviation="7" flood-color="#120810" flood-opacity=".38"/></filter>
<filter id="strip" x="-10%" y="-30%" width="120%" height="180%"><feDropShadow dx="2" dy="11" stdDeviation="8" flood-color="#000" flood-opacity=".55"/></filter>
<filter id="b4" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="4"/></filter><filter id="b12" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="12"/></filter>`;

function stripPath(w, h, seed, rough = 6, cell = 17) {
  const n = Math.round(w / cell), m = Math.max(3, Math.round(h / cell)), p = [], j = s => (rnd(s) - .5) * rough * 2;
  for (let i = 0; i <= n; i++) p.push([-w / 2 + w * i / n + j(seed + i + 300) * .4, -h / 2 + j(seed + i)]);
  for (let i = 1; i < m; i++) p.push([w / 2 + j(seed + 150 + i), -h / 2 + h * i / m]);
  for (let i = n; i >= 0; i--) p.push([-w / 2 + w * i / n + j(seed + i + 420) * .4, h / 2 + j(seed + 190 + i)]);
  for (let i = m - 1; i > 0; i--) p.push([-w / 2 + j(seed + 240 + i), -h / 2 + h * i / m]);
  return 'M' + p.map(q => q.map(n1).join(',')).join('L') + 'Z';
}
const _cv = document.createElement('canvas').getContext('2d');
const textW = (t, s) => { _cv.font = `${s}px Anton`; return _cv.measureText(t).width; };
function hookBanner(f, text, end) {
  if (f > end + 4) return '';
  const size = 92, w = textW(text, size) + 84, s = f < 6 ? lerp(1.12, 1, backOut(prog(f, 0, 6))) : 1;
  return `<g transform="translate(540 330) rotate(-2.4) scale(${s})" opacity="${1 - prog(f, end, end + 4)}" filter="url(#strip)"><path d="${stripPath(w, 166, 3, 3.5)}" fill="#f6dc2a"/><path d="M${-w / 2},40 H${w / 2} V90 H${-w / 2}Z" fill="#e2bd12" opacity=".35"/><text y="36" text-anchor="middle" font-family="Anton" font-size="${size}" fill="#2a2208">${text}</text></g>`;
}
function caption(f, groups) {
  const g = groups.find(g => f >= g.from && f < g.to); if (!g) return '';
  const size = g.size || 92, gap = 20, ws = g.words.map(w => textW(w[0], size)), tot = ws.reduce((a, b) => a + b, 0) + gap * (ws.length - 1);
  const k = Math.floor(f - g.from), s = [.86, 1.05, 1.02][k] ?? 1; let x = -tot / 2, t = '';
  g.words.forEach((w, i) => { t += `<text x="${n1(x)}" y="34" font-family="Anton" font-size="${size}" fill="${w[1] ? '#e01a1f' : '#0e0c0c'}">${w[0]}</text>`; x += ws[i] + gap; });
  return `<g transform="translate(540 1456) rotate(${g.rot ?? .7}) scale(${s})" filter="url(#strip)"><path d="${stripPath(tot + 76, 140, g.from + 7, 6)}" fill="#f6f2ec"/>${t}</g>`;
}
