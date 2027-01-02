// Scene 1: "Akaza raakshas paida nahi hua tha. Wo ek chor tha."
const TOTAL = 165;                       // 5.5 s
const OFF = 6;                           // voice starts at frame 6 (0.2 s)
const T = s => Math.round(s * FPS) + OFF;
const HIT = T(.64), CRACK = 84, PART = 95, GONE = 113, CHOR = T(4.10);
const CAPS = [
  { from: T(.14), to: T(.60) + 1, words: [['AKAZA', 0]] },
  { from: T(.60) + 1, to: T(1.16), words: [['RAAKSHAS', 1]], size: 118 },
  { from: T(1.16), to: T(1.82), words: [['PAIDA', 0], ['NAHI', 1]] },
  { from: T(1.82), to: T(2.55), words: [['HUA', 0], ['THA', 0]] },
  { from: T(2.96), to: T(3.70), words: [['WO...', 0]] },
  { from: T(3.74), to: T(4.06), words: [['EK', 0]] },
  { from: T(4.06), to: 999, words: [['CHOR', 1], ['THA', 0]], size: 118, rot: -1.6 },
];

const flake = (r, sw) => { // snow-crystal compass behind the demon
  let d = '';
  for (let i = 0; i < 12; i++) {
    const a = i * Math.PI / 6, c = Math.cos(a), s = Math.sin(a), R = i % 2 ? r * .62 : r, p = (t, o) => `${(c * t - s * o).toFixed(1)},${(s * t + c * o).toFixed(1)}`;
    d += `M0,0 L${p(R, 0)} `;
    for (const k of i % 2 ? [.6] : [.45, .66, .85]) d += `M${p(R * k, 0)} L${p(R * (k + .13), R * .11)} M${p(R * k, 0)} L${p(R * (k + .13), -R * .11)} `;
  }
  for (const q of [.3, .55]) { d += 'M'; for (let i = 0; i <= 12; i++) { const a = i * Math.PI / 6; d += `${(Math.cos(a) * r * q).toFixed(1)},${(Math.sin(a) * r * q).toFixed(1)} ${i < 12 ? 'L' : ''}`; } }
  return `<path d="${d}" fill="none" stroke="#e6fbff" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round"/>`;
};
function pine(x, y, h, c) {
  let o = P(`M${x - 13},${y} L${x - 7},${y - h * .5} L${x + 7},${y - h * .5} L${x + 13},${y}Z`, '#150d20', 5);
  for (let i = 0; i < 5; i++) { const w = h * (.30 - i * .045), yy = y - h * (.18 + i * .17); o += P(`M${x - w},${yy} Q${x - w * .5},${yy + 16} ${x - w * .25},${yy - 4} Q${x},${yy + 20} ${x + w * .3},${yy - 4} Q${x + w * .6},${yy + 16} ${x + w},${yy} L${x + w * .12},${yy - h * .25} L${x - w * .12},${yy - h * .25}Z`, c, 5); }
  return o;
}
function snow(f, n, seed, sp, r0, r1, o) {
  let s = '';
  for (let i = 0; i < n; i++) {
    const y = ((rnd(seed + i) * 2100 + f * sp * (.6 + rnd(seed + i + 40) * .8)) % 2100) - 90, x = rnd(seed + i + 80) * 1180 - 50 + Math.sin(f / 26 + i * 1.7) * 30;
    s += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${lerp(r0, r1, rnd(seed + i + 120)).toFixed(1)}" fill="#f4f8ff" opacity="${o}"/>`;
  }
  return s;
}

function sceneA(f) {
  const q = step12(f), t = q / FPS;
  const wind = easeIO(prog(q, HIT - 9, HIT - 2)), punch = backOut(prog(q, HIT - 2, HIT + 4)), relax = easeIO(prog(q, HIT + 20, HIT + 34));
  const hit = clamp(punch - relax, 0, 1.2), shake = f >= HIT && f < HIT + 9 ? (1 - (f - HIT) / 9) : 0;
  const sx = shake * 20 * Math.sin(f * 2.9), sy = shake * 16 * Math.cos(f * 3.7);
  const z = lerp(1.0, 1.10, easeIO(prog(f, 0, 100))) + .05 * (f >= HIT ? Math.exp(-(f - HIT) / 7) : 0);
  const br = Math.sin(t * 4.2);
  const st = {
    bob: 34 + br * 5 + wind * 10 - hit * 10, head: Math.sin(t * 2.3) * 2.2 - hit * 3 + wind * 3,
    mouth: f >= HIT && f < HIT + 22 ? 'roar' : 'grin', blink: q >= 55 && q < 60, brow: f >= HIT && f < HIT + 22 ? 13 : 4 + br * 2,
    lx: -Math.sin(t * 1.5) * 3, ly: 0, pupil: lerp(1, .74, clamp(hit)),
    lUp: 34 + wind * 10 - hit * 20 + br * 1.5, lFore: 134 + wind * 8 + hit * 34, lScale: 1 + hit * .1, fist: 1.08 + hit * .5,
    rUp: 26 + br * 2 + hit * 10, rFore: -82 - br * 2 - hit * 12,
  };
  const cam = (k, c) => G(`translate(${540 + sx * k} ${900 + sy * k}) scale(${1 + (z - 1) * k}) translate(-540 -900)`, c);
  const rays = Array.from({ length: 26 }, (_, i) => { const a = i * Math.PI * 2 / 26 + rnd(i + Math.floor(q)) * .16, r0 = 560 + rnd(i * 3 + q) * 170, w = .012 + rnd(i + 9) * .02; return `M${540 + Math.cos(a - w) * 1500},${860 + Math.sin(a - w) * 1500} L${540 + Math.cos(a) * r0},${860 + Math.sin(a) * r0} L${540 + Math.cos(a + w) * 1500},${860 + Math.sin(a + w) * 1500}Z`; }).join(' ');
  return `<rect width="1080" height="1920" fill="url(#skyA)"/>`
    + cam(.4, G('', `<circle cx="540" cy="690" r="455" fill="#8fb4ff" opacity=".28" filter="url(#b22)"/>`
      + P('M540,300 C760,296 932,470 934,690 C936,910 762,1084 540,1086 C318,1084 146,910 148,690 C150,470 322,298 540,300Z', 'url(#moon)', 6)
      + S('M330,520 C380,470 450,500 440,560 C420,610 330,600 330,520Z M680,860 C760,830 820,880 780,940 C730,980 660,930 680,860Z M250,760 C290,740 330,780 300,820 C270,840 230,800 250,760Z', '#4a61b4', .5)
      + G(`translate(540 690) rotate(${q * .55})`, flake(470 + hit * 50, 9), `opacity="${.62 + hit * .35}" filter="url(#glow)"`)))
    + cam(.65, G('', P('M-60,1180 C120,1060 260,1120 380,1180 C520,1090 700,1070 830,1170 C950,1110 1060,1120 1160,1200 L1160,1700 L-60,1700Z', '#2b2350', 6) + S('M-60,1180 C120,1060 260,1120 380,1180 C340,1260 120,1230 -60,1290Z', '#6d6cb0', .35)
      + pine(70, 1500, 900, '#1e2a4c') + pine(1016, 1520, 980, '#1e2a4c') + pine(226, 1470, 560, '#2a3560') + pine(876, 1470, 520, '#2a3560')))
    + cam(.85, P('M-80,1480 C200,1420 420,1470 600,1452 C800,1430 980,1450 1180,1490 L1180,2040 L-80,2040Z', '#c9d4ee', 7) + S('M-80,1560 C260,1520 700,1560 1180,1530 L1180,2040 L-80,2040Z', '#5a64a4', .55))
    + cam(.9, snow(f, 34, 11, 5, 4, 8, .85))
    + (f >= HIT && f < HIT + 12 ? `<path d="${rays}" fill="#fff" opacity="${.85 * (1 - prog(f, HIT + 4, HIT + 12))}"/>` : '')
    + cam(1, G('', akaza(st), 'filter="url(#cut)"'))
    + S('M0,0 H1080 V1920 H0Z', '#4b5bd0', .1)
    + cam(1.5, G('', snow(f + 300, 12, 61, 11, 11, 20, .8), 'filter="url(#b3)"'))
    + (f >= HIT && f < HIT + 3 ? `<rect width="1080" height="1920" fill="#ff2b4a" opacity="${.42 - (f - HIT) * .13}"/>` : '')
    + `<rect width="1080" height="1920" fill="url(#vig)"/>`;
}

function house(x, w, top, base, c, cd, kind) {
  let o = P(`M${x},${top} H${x + w} V${base} H${x}Z`, c, 7) + S(`M${x},${top} H${x + w} V${top + 90} H${x}Z`, '#2a130b', .45);
  for (let i = 1; i < w / 74; i++) o += L(`M${x + i * 74},${top + 20} V${base}`, cd, 4, 'opacity=".6"');
  o += P(`M${x - 56},${top + 26} L${x + 18},${top - 120} H${x + w - 18} L${x + w + 56},${top + 26} C${x + w * .6},${top + 6} ${x + w * .4},${top + 6} ${x - 56},${top + 26}Z`, '#4b4f63', 7);
  for (let i = 0; i <= w / 52; i++) o += L(`M${x + 24 + i * 50 * (w - 48) / w},${top - 114} L${x - 40 + i * 52 * (w + 80) / w * .98},${top + 14}`, '#2c2e3e', 5);
  if (kind === 'noren') { const nx = x + w * .2, nw = w * .62, ny = top + 130; o += P(`M${nx},${ny} H${nx + nw} V${base} H${nx}Z`, '#2a1712', 6) + S(`M${nx},${ny} H${nx + nw} V${base} H${nx}Z`, '#f6a53b', .28); for (let i = 0; i < 3; i++) o += P(`M${nx + i * nw / 3 + 3},${ny} h${nw / 3 - 6} l-4,150 q-${nw / 7},14 -${nw / 3 - 14},0Z`, '#8d2f2a', 6) + `<circle cx="${nx + (i + .5) * nw / 3}" cy="${ny + 78}" r="20" fill="none" stroke="#f2dfc0" stroke-width="6"/>`; }
  else { const nx = x + w * .2, nw = w * .6, ny = top + 170; o += P(`M${nx},${ny} h${nw} v210 h-${nw}Z`, '#ffd98a', 7); for (let i = 1; i < 5; i++) o += L(`M${nx + i * nw / 5},${ny} v210`, '#3a1d12', 7); o += L(`M${nx},${ny + 105} h${nw}`, '#3a1d12', 7); }
  return o;
}
const lantern = (x, y, a) => G(`translate(${x} ${y}) rotate(${a})`, L('M0,-90 V-10', INK, 5) + `<ellipse cy="60" rx="120" ry="130" fill="#ffb54a" opacity=".4" filter="url(#b22)"/>` + P('M-46,0 C-78,40 -78,86 -46,124 H46 C78,86 78,40 46,0Z', '#f2603a', 7) + S('M-20,0 C-34,40 -34,86 -20,124 H20 C34,86 34,40 20,0Z', '#ffd27a', .75) + L('M-62,34 H62 M-68,62 H68 M-62,92 H62', '#8b2616', 4) + P('M-34,-12 H34 V4 H-34Z M-34,120 H34 V136 H-34Z', '#2a1712', 5));

function sceneB(f) {
  const q = step12(f), t = q / FPS, k = f - CHOR;
  const shake = k >= 0 && k < 8 ? 1 - k / 8 : 0, sx = shake * 18 * Math.sin(f * 2.9), sy = shake * 14 * Math.cos(f * 3.7);
  const zz = lerp(1.0, 1.05, prog(f, PART, CHOR)) + (k >= 0 ? .13 * easeOut(prog(k, 0, 5)) + .03 * prog(k, 5, 40) : 0);
  const cam = (m, c) => G(`translate(${540 + sx * m} ${960 + sy * m}) scale(${1 + (zz - 1) * m}) translate(-540 ${-960 + (k >= 0 ? 26 * easeOut(prog(k, 0, 5)) * m : 0)})`, c);
  const glance = q < PART + 14 ? -11 : q < CHOR - 7 ? 11 : 0, j = k >= 0 ? backOut(prog(step12(k), 0, 6)) : 0, br = Math.sin(t * 5);
  const st = {
    bob: br * 4 - j * 12, head: glance * .35 + br * .8, lx: glance, ly: 0, blink: q >= CHOR - 10 && q < CHOR - 7, wide: 1 + j * .16, brow: -j * 12, mouth: j > .1 ? 'gasp' : 'frown',
    sweat: k >= 4 ? clamp((k - 4) / 20) + .05 : 0, lUp: 25 + br, lFore: -137 - j * 5 - br, rUp: 25 - br, rFore: -129 - j * 5, lift: j * 14 + br * 2, swing: Math.sin(t * 7) * 3 + j * 5,
  };
  let coins = '';
  if (k >= 0) for (let i = 0; i < 6; i++) { const u = step12(k) / 30, x = 540 + (rnd(i + 5) - .5) * 60 + (i - 2.5) * 190 * u * 1.5, y = 1130 - (620 + rnd(i) * 300) * u + 1500 * u * u; coins += G(`translate(${x} ${y}) rotate(${k * 19 + i * 50}) scale(${.5 + .5 * Math.abs(Math.cos(k * .3 + i))} 1)`, `<circle r="27" fill="#f0c246" stroke="${INK}" stroke-width="6"/><rect x="-8" y="-8" width="16" height="16" fill="#7d4a16" stroke="${INK}" stroke-width="4"/>`); }
  const burst = k >= 0 && k < 14 ? Array.from({ length: 22 }, (_, i) => { const a = i * Math.PI * 2 / 22 + rnd(i) * .1, r0 = 590 + rnd(i * 3 + Math.floor(q)) * 150; return `M${540 + Math.cos(a - .02) * 1500},${900 + Math.sin(a - .02) * 1500} L${540 + Math.cos(a) * r0},${900 + Math.sin(a) * r0} L${540 + Math.cos(a + .02) * 1500},${900 + Math.sin(a + .02) * 1500}Z`; }).join(' ') : '';
  let leaves = ''; for (let i = 0; i < 9; i++) { const y = ((rnd(i + 200) * 2000 + f * 7) % 2000) - 40, x = ((rnd(i + 230) * 1200 + f * 5) % 1240) - 80; leaves += G(`translate(${x} ${y}) rotate(${f * 4 + i * 70}) scale(${.8 + rnd(i) * .6})`, P('M-20,0 C-8,-16 12,-14 24,0 C12,14 -8,14 -20,0Z', i % 2 ? '#d9532c' : '#f0a02e', 4)); }
  return `<rect width="1080" height="1920" fill="url(#skyB)"/>`
    + cam(.35, `<circle cx="560" cy="700" r="330" fill="#fff0b8" opacity=".55" filter="url(#b22)"/><circle cx="560" cy="700" r="150" fill="#fff3c9" stroke="#e9a14a" stroke-width="5"/>`
      + P('M-40,980 L120,860 L250,960 L410,820 L590,960 L760,850 L930,970 L1120,880 L1120,1300 L-40,1300Z', '#b56f4c', 6)
      + G('translate(700 560)', [0, 1, 2, 3].map(i => P(`M${-100 + i * 14},${330 - i * 92} L${-56 + i * 8},${270 - i * 92} H${56 - i * 8} L${100 - i * 14},${330 - i * 92}Z`, '#7a3f35', 5) + P(`M${-46 + i * 6},${330 - i * 92} h${92 - i * 12} v34 h-${92 - i * 12}Z`, '#9c5a42', 5)).join('') + L('M0,-10 V-80', INK, 7)))
    + G('', cam(.6, house(-110, 440, 880, 1560, '#8a5333', '#4a2818', 'win') + house(790, 440, 840, 1560, '#7c4a30', '#45251a', 'noren') + house(300, 210, 1040, 1500, '#a56a44', '#5d3524', 'win') + house(600, 200, 1060, 1500, '#9a6140', '#5d3524', 'win')), 'filter="url(#b2)"')
    + cam(.62, lantern(300, 1010, Math.sin(t * 2) * 4) + lantern(806, 990, Math.sin(t * 2 + 1) * 4))
    + cam(.8, P('M-100,1540 C200,1510 420,1540 600,1526 C800,1514 980,1530 1200,1546 L1200,2060 L-100,2060Z', '#c88f58', 7) + S('M-100,1700 C260,1660 800,1690 1200,1650 L1200,2060 L-100,2060Z', '#6d3a22', .5) + L('M60,1650 C180,1640 260,1656 360,1648 M700,1620 C800,1610 900,1624 1000,1614 M120,1800 C240,1790 300,1806 420,1796', '#8f5a34', 7))
    + `<path d="M300,-50 L560,-50 L260,1960 L-260,1960Z M700,-50 L800,-50 L700,1960 L460,1960Z" fill="#ffe9a8" opacity=".13"/>`
    + (burst ? `<path d="${burst}" fill="#d9141f" opacity="${.9 * (1 - prog(k, 7, 14))}"/>` : '')
    + cam(1, G('', hakuji(st), 'filter="url(#cut)"')) + cam(1.15, coins)
    + S('M0,0 H1080 V1920 H0Z', '#ff8a2a', .08) + leaves
    + `<rect width="1080" height="1920" fill="url(#vig)"/>`;
}

// jagged centre tear, top to bottom
const TEAR = []; for (let y = -40, i = 0; y < 1990; i++) { TEAR.push([540 + Math.sin(i * .31) * 26 + Math.sin(i * .83 + 1) * 15 + (rnd(i + 7) - .5) * 44, y]); y += 14 + rnd(i + 60) * 46; }
TEAR.push([536, 1990]);
function tearView(f, inner) {
  const grow = prog(f, CRACK, PART), part = easeIn(prog(f, PART, GONE)) * .75 + .25 * prog(f, PART, GONE), n = Math.max(2, Math.ceil(TEAR.length * easeIO(grow)));
  const line = TEAR.map(p => p.join(',')).join(' L');
  if (f < PART) {
    const v = TEAR.slice(0, n), w = i => 4 + 20 * (1 - i / n) * grow;
    const shape = 'M' + v.map((p, i) => `${p[0] - w(i)},${p[1]}`).join(' L') + ' L' + v.map((p, i) => `${p[0] + w(i)},${p[1]}`).reverse().join(' L') + 'Z';
    const core = 'M' + v.map((p, i) => `${p[0] - w(i) * .38},${p[1]}`).join(' L') + ' L' + v.map((p, i) => `${p[0] + w(i) * .38},${p[1]}`).reverse().join(' L') + 'Z';
    return `<g id="A">${inner}</g><path d="${shape}" fill="#fffaf0" filter="url(#strip)"/><path d="${core}" fill="#ffcf7a"/>`;
  }
  const half = s => {
    const clip = `M${s < 0 ? -80 : 1160},-40 L${line} L${s < 0 ? -80 : 1160},1960Z`;
    return `<clipPath id="h${s}"><path d="${clip}"/></clipPath><g transform="translate(${s * part * 760} ${part * 60}) rotate(${s * part * 15} ${540 + s * 300} 1900)" filter="url(#tearSh)">
      <g clip-path="url(#h${s})">${s < 0 ? `<g id="A">${inner}</g>` : '<use href="#A"/>'}</g>
      <path d="M${line}" fill="none" stroke="#fffaf0" stroke-width="30" stroke-linejoin="bevel"/><path d="M${TEAR.map((p, i) => `${p[0] - s * (9 + rnd(i) * 5)},${p[1] + 12}`).join(' L')}" fill="none" stroke="#d8cbb4" stroke-width="5"/></g>`;
  };
  return half(-1) + half(1);
}

function frame(f) {
  const seed = 1 + Math.floor(f / 5) % 4;
  let body = '';
  if (f >= PART) body += sceneB(f);
  if (f < GONE) body += f >= CRACK ? tearView(f, sceneA(f)) : sceneA(f);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${DEFS(seed)}
    <filter id="b2"><feGaussianBlur stdDeviation="2.2"/></filter><filter id="tearSh" x="-30%" y="-10%" width="160%" height="120%"><feDropShadow dx="0" dy="14" stdDeviation="18" flood-color="#000" flood-opacity=".65"/></filter>
    <linearGradient id="skyA" x2="0" y2="1"><stop offset="0" stop-color="#0b1038"/><stop offset=".45" stop-color="#262a72"/><stop offset=".72" stop-color="#6a3f86"/><stop offset="1" stop-color="#2a1a44"/></linearGradient>
    <radialGradient id="moon" cx=".4" cy=".36" r=".75"><stop offset="0" stop-color="#a9bff2"/><stop offset=".6" stop-color="#6c86d2"/><stop offset="1" stop-color="#3f54a6"/></radialGradient>
    <linearGradient id="skyB" x2="0" y2="1"><stop offset="0" stop-color="#d9683c"/><stop offset=".32" stop-color="#f5a850"/><stop offset=".6" stop-color="#ffd98c"/><stop offset="1" stop-color="#b56a3a"/></linearGradient>
    <radialGradient id="akSkin" cx=".56" cy=".4" r=".7"><stop offset="0" stop-color="#fdf7f6"/><stop offset=".7" stop-color="#ece0e8"/><stop offset="1" stop-color="#c9b8d2"/></radialGradient>
    <radialGradient id="boySkin" cx=".55" cy=".42" r=".72"><stop offset="0" stop-color="#ffdcb4"/><stop offset=".7" stop-color="#f2c496"/><stop offset="1" stop-color="#d69a6c"/></radialGradient>
    <radialGradient id="gold"><stop offset="0" stop-color="#ffe98a"/><stop offset="1" stop-color="#f0a81c"/></radialGradient>
    <linearGradient id="bannerShade" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".25"/><stop offset="1" stop-color="#b57a00" stop-opacity=".28"/></linearGradient>
    </defs>${body}${hookBanner(f, 'AKAZA CHOR KYUN BANA?', 80)}${caption(f, CAPS)}</svg>`;
}
