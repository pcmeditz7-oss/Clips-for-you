// Shared paper-cutout drawing kit for the Akaza short.
// Paper look and torn-strip shapes follow the paper-cutout-video-engine skill (Powered by Tech Unlocked).
const INK = '#1b1320';
const FPS = 30;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
const lerp = (a, b, t) => a + (b - a) * t;
const prog = (f, a, b) => clamp((f - a) / (b - a));
const easeOut = t => 1 - Math.pow(1 - t, 3);
const easeIn = t => t * t * t;
const easeIO = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const backOut = t => 1 + 2.7 * Math.pow(t - 1, 3) + 1.7 * Math.pow(t - 1, 2);
const step12 = f => Math.floor(f / 2.5) * 2.5;            // puppets move at 12fps
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };

const P = (d, fill, sw = 7, x = '') =>
  `<path d="${d}" fill="${fill}" stroke="${INK}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
const L = (d, c = INK, sw = 6, x = '') =>
  `<path d="${d}" fill="none" stroke="${c}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${x}/>`;
const S = (d, fill, o = .3, x = '') => `<path d="${d}" fill="${fill}" opacity="${o}" ${x}/>`;
const G = (t, c, x = '') => `<g transform="${t}" ${x}>${c}</g>`;
const clipTo = (id, d, c) => `<clipPath id="${id}"><path d="${d}"/></clipPath><g clip-path="url(#${id})">${c}</g>`;

// curved spiky outline through alternating valley/tip points
function spiky(pts, bend = .16) {
  let d = `M${pts[0][0]},${pts[0][1]}`;
  for (let i = 1; i < pts.length; i++) {
    const [x0, y0] = pts[i - 1], [x1, y1] = pts[i];
    const mx = (x0 + x1) / 2, my = (y0 + y1) / 2, s = i % 2 ? 1 : 1;
    d += ` Q${(mx - (y1 - y0) * bend * s).toFixed(1)},${(my + (x1 - x0) * bend * s).toFixed(1)} ${x1},${y1}`;
  }
  return d;
}
const pin = (x, y) => `<circle cx="${x}" cy="${y}" r="9" fill="#cdbfae" stroke="${INK}" stroke-width="3.5"/><circle cx="${x - 2}" cy="${y - 3}" r="2.6" fill="#fff" opacity=".8"/>`;

const DEFS = (seed) => `
<filter id="wob" x="-3%" y="-3%" width="106%" height="106%"><feTurbulence type="fractalNoise" baseFrequency=".022" numOctaves="2" seed="${seed}"/><feDisplacementMap in="SourceGraphic" scale="5" xChannelSelector="R" yChannelSelector="G"/></filter>
<filter id="cut" x="-15%" y="-10%" width="130%" height="125%" color-interpolation-filters="sRGB">
  <feComponentTransfer in="SourceAlpha" result="hard"><feFuncA type="linear" slope="6" intercept="-4.4"/></feComponentTransfer><feMorphology in="hard" operator="dilate" radius="6" result="d"/><feFlood flood-color="#efe4d2"/><feComposite in2="d" operator="in" result="edge"/>
  <feMerge result="m"><feMergeNode in="edge"/><feMergeNode in="SourceGraphic"/></feMerge>
  <feDropShadow in="m" dx="12" dy="18" stdDeviation="11" flood-color="#0c0710" flood-opacity=".5"/></filter>
<filter id="limb" x="-30%" y="-20%" width="160%" height="150%"><feDropShadow dx="5" dy="8" stdDeviation="5" flood-color="#0c0710" flood-opacity=".42"/></filter>
<filter id="strip" x="-10%" y="-30%" width="120%" height="180%"><feDropShadow dx="4" dy="13" stdDeviation="9" flood-color="#000" flood-opacity=".5"/></filter>
<filter id="b3"><feGaussianBlur stdDeviation="3"/></filter><filter id="b8" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="8"/></filter>
<filter id="b22" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="22"/></filter>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="9" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="vig" cx=".5" cy=".46" r=".78"><stop offset=".55" stop-color="#0a0510" stop-opacity="0"/><stop offset="1" stop-color="#0a0510" stop-opacity=".72"/></radialGradient>
`;

// jagged strip sized to its text
function stripPath(w, h, seed, rough = 7) {
  const n = Math.round(w / 26), m = Math.max(3, Math.round(h / 26)), p = [];
  for (let i = 0; i <= n; i++) p.push([-w / 2 + w * i / n, -h / 2 + (rnd(seed + i) - .5) * rough * 2]);
  for (let i = 1; i < m; i++) p.push([w / 2 + (rnd(seed + 50 + i) - .5) * rough * 2, -h / 2 + h * i / m]);
  for (let i = n; i >= 0; i--) p.push([-w / 2 + w * i / n, h / 2 + (rnd(seed + 90 + i) - .5) * rough * 2]);
  for (let i = m - 1; i > 0; i--) p.push([-w / 2 + (rnd(seed + 140 + i) - .5) * rough * 2, -h / 2 + h * i / m]);
  return 'M' + p.map(q => q.map(v => v.toFixed(1)).join(',')).join('L') + 'Z';
}
const _cv = document.createElement('canvas').getContext('2d');
const textW = (t, size) => { _cv.font = `${size}px Anton`; return _cv.measureText(t).width; };

function hookBanner(f, text, end = 84) {
  if (f > end + 5) return '';
  const s = f < 7 ? lerp(1.16, 1, backOut(prog(f, 0, 7))) : 1, o = 1 - prog(f, end, end + 5);   // full on frame 0: it can become the cover
  const size = 88, w = textW(text, size) + 110;
  return `<g transform="translate(540 268) rotate(-2.6) scale(${s})" opacity="${o}" filter="url(#strip)">
    <path d="${stripPath(w, 168, 3, 5)}" fill="#fff6c8"/><path d="${stripPath(w - 12, 154, 9, 5)}" fill="#f7d51d"/>
    <path d="${stripPath(w - 12, 154, 9, 5)}" fill="url(#bannerShade)"/>
    <text x="0" y="33" text-anchor="middle" font-family="Anton" font-size="${size}" fill="#17110c" letter-spacing="1">${text}</text></g>`;
}
function caption(f, groups) {
  const g = groups.find(g => f >= g.from && f < g.to); if (!g) return '';
  const size = g.size || 96, gap = 24, ws = g.words.map(w => textW(w[0], size)), tot = ws.reduce((a, b) => a + b, 0) + gap * (ws.length - 1);
  const k = f - g.from, s = k < 4 ? [.8, 1.07, 1.03, 1][Math.floor(k)] : 1;
  let x = -tot / 2, t = '';
  g.words.forEach((w, i) => { t += `<text x="${x}" y="35" font-family="Anton" font-size="${size}" fill="${w[1] ? '#e3151c' : '#131013'}">${w[0]}</text>`; x += ws[i] + gap; });
  return `<g transform="translate(540 1508) rotate(${g.rot || -.8}) scale(${s})" filter="url(#strip)"><path d="${stripPath(tot + 92, 152, g.from + 7, 7)}" fill="#fbf7ef"/>${t}</g>`;
}
