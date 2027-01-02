// Scene 1: "Akaza raakshas paida nahi hua tha. Wo ek chor tha."
const TOTAL = 165, OFF = 6, T = s => Math.round(s * FPS) + OFF;   // voice starts at 0.2 s
const HIT = T(.64), CRACK = 84, PART = 94, GONE = 112, CHOR = T(4.10);
const CAPS = [
  { from: 0, to: T(.60) + 1, words: [['AKAZA', 0]] },
  { from: T(.60) + 1, to: T(1.16), words: [['RAAKSHAS', 1]], size: 104, rot: -1 },
  { from: T(1.16), to: T(1.82), words: [['PAIDA', 0], ['NAHI', 1]] },
  { from: T(1.82), to: T(2.60), words: [['HUA', 0], ['THA', 0]] },
  { from: T(2.96), to: T(3.70), words: [['WO', 0]] },
  { from: T(3.74), to: T(4.06), words: [['EK', 0]] },
  { from: T(4.06), to: 999, words: [['CHOR', 1], ['THA', 0]], size: 104, rot: -1 },
];
const tuft = (x, y, s, c) => G(`translate(${x} ${y}) scale(${s})`, line('M0,0 Q-10,-18 -20,-26 M0,0 Q-3,-24 -4,-36 M0,0 Q8,-20 18,-28 M0,0 Q14,-10 26,-14', 5, c));
const stone = (x, y, s, c, d) => G(`translate(${x} ${y}) scale(${s})`, cut([[-26, 6], [-22, -10], [0, -18], [22, -10], [28, 6], [0, 12]], c, soft(-10, 10, 30, 12, d, .9), 4));
function snow(f, n, seed, sp, r0, r1, o) {
  let s = ''; for (let i = 0; i < n; i++) { const y = ((rnd(seed + i) * 2100 + f * sp * (.6 + rnd(seed + i + 40) * .8)) % 2100) - 90, x = rnd(seed + i + 80) * 1180 - 50 + Math.sin(f / 26 + i * 1.7) * 30; s += `<circle cx="${n1(x)}" cy="${n1(y)}" r="${n1(lerp(r0, r1, rnd(seed + i + 120)))}" fill="#eef3ff" opacity="${n1(o * (.5 + rnd(i + seed) * .5))}"/>`; } return s;
}
function flake(r) {
  let d = ''; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, c = Math.cos(a), s = Math.sin(a), R = i % 2 ? r * .6 : r, p = (t, o) => `${n1(c * t - s * o)},${n1(s * t + c * o)}`; d += `M${p(r * .16, 0)} L${p(R, 0)} `; for (const k of i % 2 ? [.6] : [.42, .64, .84]) d += `M${p(R * (k + .13), R * .11)} L${p(R * k, 0)} L${p(R * (k + .13), -R * .11)} `; }
  for (const q of [.3, .56]) { d += 'M'; for (let i = 0; i <= 12; i++) { const a = i * Math.PI / 6; d += `${n1(Math.cos(a) * r * q)},${n1(Math.sin(a) * r * q)} ${i < 12 ? 'L' : ''}`; } } return d;
}
// ---------------- A: snowy shrine at night ----------------
function pagoda(x, y, s) {
  let o = ''; const W = '#54508f', R = '#2f3470';
  [[150, 130], [122, 112], [96, 98]].reduce((yy, [w, h], i) => {
    o += cut([[-w, yy, 'c'], [-w, yy - h, 'c'], [w, yy - h, 'c'], [w, yy, 'c']], W, soft(-w, yy - h / 2, w, h, '#2c2a5c', .9) + soft(w * .4, yy - h * .4, 70, 60, '#8d7cc0', .5), 4)
      + [-.55, 0, .55].map((k, n) => cut(`M${k * w - 20},${yy - 14} V${yy - h + 38} Q${k * w},${yy - h + 20} ${k * w + 20},${yy - h + 38} V${yy - 14}Z`, n === 1 && i < 2 ? '#ffd25e' : '#25244e', '', 3.5)).join('')
      + cut([[-w - 62, yy - h + 16, 'c'], [-w - 20, yy - h - 10], [-w * .6, yy - h - 52, 'c'], [w * .6, yy - h - 52, 'c'], [w + 20, yy - h - 10], [w + 62, yy - h + 16, 'c'], [0, yy - h + 4]], R, soft(0, yy - h - 50, w * 1.1, 26, '#dfe7fb', .95) + soft(-w, yy - h, 80, 30, '#191b45', .8), 4);
    return yy - h - 46;
  }, 0);
  return G(`translate(${x} ${y}) scale(${s})`, o + line('M0,-470 V-560 M-12,-500 H12 M-9,-520 H9 M-6,-540 H6', 6));
}
const pineTree = (x, y, s, c, d) => G(`translate(${x} ${y}) scale(${s})`, cut([[-16, 0], [-12, -120], [12, -120], [18, 0]], '#4a342c', soft(-10, -50, 16, 80, '#22140f', .9), 4)
  + [[0, 150, 120], [1, 124, 112], [2, 96, 104], [3, 64, 100]].map(([i, w, h]) => { const b = -70 - i * 84; return cut([[-w, b, 'c'], [-w * .62, b + 16], [-w * .35, b + 2], [0, b + 20], [w * .35, b + 2], [w * .66, b + 14], [w, b - 2, 'c'], [w * .4, b - h * .6], [0, b - h - 20, 'c'], [-w * .45, b - h * .55]], c, soft(-w * .5, b, w * .8, 60, d, .95) + soft(w * .15, b - h * .7, w * .7, 34, '#e6eefc', .9) + soft(w * .6, b - 10, 50, 14, '#e6eefc', .9), 4.5); }).join(''));
function stoneLamp(x, y, s, fl) {
  return G(`translate(${x} ${y}) scale(${s})`, castShadow(0, 2, 90, 14, .5) + soft(0, -206, 230 + fl * 20, 220 + fl * 20, '#ffb648', .75)
    + cut([[-54, 2, 'c'], [-48, -30, 'c'], [48, -30, 'c'], [54, 2, 'c']], '#7f86a6', soft(-40, -10, 50, 30, '#3c4266', .9), 4.5) + cut([[-20, -30, 'c'], [-16, -140, 'c'], [16, -140, 'c'], [20, -30, 'c']], '#8d94b2', soft(-16, -80, 18, 80, '#3c4266', .9), 4.5) + cut([[-50, -140, 'c'], [-40, -164, 'c'], [40, -164, 'c'], [50, -140, 'c']], '#7f86a6', '', 4.5)
    + cut([[-36, -164, 'c'], [-34, -234, 'c'], [34, -234, 'c'], [36, -164, 'c']], '#6d7395', '', 4.5) + cut([[-20, -172, 'c'], [-20, -224, 'c'], [20, -224, 'c'], [20, -172, 'c']], '#ffe07a', soft(0, -190, 20, 26, '#fff7cf', 1), 4)
    + cut([[-78, -226, 'c'], [-40, -252], [-14, -290], [14, -290], [40, -252], [78, -226, 'c'], [0, -234]], '#7f86a6', soft(6, -288, 70, 36, '#f2f6ff', 1) + soft(-50, -232, 50, 16, '#3c4266', .8), 4.5) + cut([[-9, -288], [0, -312], [9, -288]], '#e8eefb', '', 4));
}
function bgA(f) {
  const fl = Math.sin(f * .9) * .5 + Math.sin(f * 1.7) * .5; let stars = '';
  for (let i = 0; i < 46; i++) stars += `<circle cx="${n1(rnd(i + 1) * 1080)}" cy="${n1(rnd(i + 51) * 860)}" r="${n1(1.6 + rnd(i + 90) * 2.6)}" fill="#fff" opacity="${n1(.35 + .6 * Math.abs(Math.sin(f / 14 + i)))}"/>`;
  return {
    sky: `<rect x="-60" y="-60" width="1200" height="2040" fill="url(#skyA)"/>` + soft(300, 300, 500, 260, '#4560b8', .5) + soft(900, 820, 420, 240, '#6f6cc0', .55) + soft(100, 760, 380, 200, '#16214f', .6) + stars
      + soft(842, 585, 330, 330, '#b9c8f5', .55) + G('', cut([[842, 488], [912, 518], [938, 588], [908, 656], [840, 682], [772, 654], [744, 586], [774, 516]], '#f3ecd0', soft(800, 620, 80, 60, '#c9bd94', .7) + soft(872, 550, 30, 22, '#cfc49d', .7), 4)
      + cut([[690, 668], [720, 638], [760, 646], [792, 620], [838, 642], [880, 634], [904, 664], [860, 684], [760, 686]], '#4a5b9c', soft(790, 640, 110, 18, '#8fa0d6', .8), 4) + cut([[846, 560], [880, 538], [914, 548], [956, 530], [990, 556], [940, 574], [880, 576]], '#4a5b9c', soft(930, 546, 70, 14, '#8fa0d6', .8), 4), 'filter="url(#inkBg)"'),
    far: G('', cut([[-80, 1180, 'c'], [-60, 980], [80, 880, 'c'], [190, 960], [330, 820, 'c'], [460, 960], [560, 900, 'c'], [700, 990], [850, 860, 'c'], [1000, 980], [1160, 900], [1160, 1200, 'c']], '#3c4688', soft(330, 850, 110, 70, '#dbe4fa', .9) + soft(850, 890, 100, 60, '#dbe4fa', .85) + soft(80, 910, 90, 50, '#dbe4fa', .8) + soft(540, 1130, 700, 120, '#7d86c6', .7), 4), 'filter="url(#far)"'),
    mid: G('', pineTree(470, 1190, .62, '#2c4a63', '#172a42') + pineTree(620, 1186, .5, '#2c4a63', '#172a42') + pagoda(212, 1196, .98)
      + G('translate(820 1200)', cut([[-118, 0, 'c'], [-104, -330, 'c'], [-76, -330, 'c'], [-84, 0, 'c']], '#a33b3a', soft(-106, -150, 20, 200, '#4f1420', .9), 4.5) + cut([[84, 0, 'c'], [76, -330, 'c'], [104, -330, 'c'], [118, 0, 'c']], '#a33b3a', soft(86, -150, 20, 200, '#4f1420', .9), 4.5) + cut([[-140, -250, 'c'], [140, -250, 'c'], [140, -224, 'c'], [-140, -224, 'c']], '#a33b3a', '', 4.5) + cut([[-176, -372, 'c'], [-90, -352], [0, -346], [90, -352], [176, -372, 'c'], [166, -322, 'c'], [0, -306], [-166, -322, 'c']], '#8e2f35', soft(0, -362, 190, 20, '#e9effc', 1), 4.5) + cut([[-16, -308, 'c'], [16, -308, 'c'], [16, -250, 'c'], [-16, -250, 'c']], '#d9b04a', '', 4))
      + pineTree(1046, 1230, 1.08, '#2a5264', '#142c40') + pineTree(20, 1236, .9, '#2a5264', '#142c40'), 'filter="url(#inkBg)"'),
    ground: G('', cut([[-80, 1182, 'c'], [180, 1168], [420, 1184], [700, 1170], [900, 1186], [1160, 1172, 'c'], [1160, 2000, 'c'], [-80, 2000, 'c']], '#8c9ccb', soft(560, 1330, 560, 170, '#dbe5fb', .95) + soft(120, 1270, 300, 70, '#c3d0f2', .8) + soft(100, 1640, 460, 260, '#3d4c88', .9) + soft(980, 1660, 460, 260, '#3d4c88', .9) + soft(540, 1900, 800, 260, '#232c5c', 1) + soft(905, 1290, 260, 90, '#ffc36a', .55)
      + soft(620, 1560, 260, 120, '#a9b7de', .5), 4.5)
      + [[90, 1420, 1], [300, 1500, .8], [780, 1470, 1.1], [1000, 1560, 1.2], [180, 1640, 1.3], [660, 1690, 1], [430, 1240, .7], [700, 1236, .6]].map(a => stone(...a, '#9aa3c6', '#4a5180')).join('') + [[60, 1330, 1.1], [250, 1400, 1], [360, 1560, 1.2], [830, 1560, 1.2], [960, 1420, 1.1], [140, 1540, 1], [560, 1600, 1], [1030, 1340, 1], [720, 1380, .8]].map(a => tuft(...a, '#5d7a6e')).join(''), 'filter="url(#inkBg)"'),
    lamp: stoneLamp(1014, 1338, 1.02, fl),
    fore: G('', Array.from({ length: 26 }, (_, i) => { const x = i * 46 - 30 + rnd(i) * 20, h = 90 + rnd(i + 20) * 120; return flat(`M${x - 13},1960 Q${x - 6},${1950 - h * .6} ${x + (rnd(i + 5) - .5) * 60},${1940 - h} Q${x + 8},${1950 - h * .5} ${x + 15},1960Z`, i % 3 ? '#2d4a55' : '#46657a', .85); }).join(''), 'filter="url(#b4)"'),
  };
}
function sceneA(f) {
  const q = step12(f), t = q / FPS, w = easeIO(prog(q, HIT - 10, HIT - 2)), s = backOut(prog(q, HIT - 2.5, HIT + 4)), back = easeIO(prog(q, HIT + 27, HIT + 42));
  const k = clamp(s - back, 0, 1.15), br = Math.sin(t * 4.4);
  let p = mixPose(mixPose(AKAZA.stand, AKAZA.wind, w * (s > 0 ? 0 : 1)), AKAZA.strike, k); if (s > 0 && s < 1) p = mixPose(AKAZA.wind, AKAZA.strike, s);
  p = { ...p, el: [p.el[0] - br * 3, p.el[1] + br * 2], er: [p.er[0] + br * 3, p.er[1] + br * 2], lean: p.lean + br * .8, head: p.head + Math.sin(t * 2.1) * 2, hip: [p.hip[0], p.hip[1] + br * 3] };
  const roar = f >= HIT && f < HIT + 27, sh = f >= HIT && f < HIT + 9 ? 1 - (f - HIT) / 9 : 0, sx = sh * 15 * Math.sin(f * 2.9), sy = sh * 12 * Math.cos(f * 3.7);
  const z = 1 + .05 * easeIO(prog(f, 0, 90)) + .07 * easeOut(prog(f, HIT, HIT + 5)) * (1 - easeIO(prog(f, HIT + 24, HIT + 44)));
  const cam = (m, c, x = '') => G(`translate(${n1(540 + sx * m)} ${n1(1000 + sy * m)}) scale(${(1 + (z - 1) * m).toFixed(4)}) translate(-540 -1000)`, c, x);
  const b = bgA(q), g = clamp(s), gl = g * (1 - prog(f, HIT + 30, HIT + 46) * .55);
  const scared = clamp(s) ;
  const folk = G('translate(806 1286) scale(.86)', townsman({ robe: '#4f7f62', rd: '#1f3d2c', mood: 'fear', look: -6, hat: 1, t, tilt: -4 - scared * 6 }), 'filter="url(#ink)"') + G(`translate(${938 + scared * 8} 1300) scale(.84)`, townsman({ robe: '#a4633f', rd: '#4b2413', mood: 'fear', look: -7, t: t + .05, tilt: 5, skin: '#dcab80' }), 'filter="url(#ink)"');
  const marks = roar ? G('translate(806 850)', line('M-46,-6 L-60,-34 M0,-20 V-52 M46,-6 L62,-32', 6, '#2a1a22')) : '';
  let puff = ''; if (f >= HIT && f < HIT + 16) { const u = easeOut(prog(q, HIT, HIT + 15)); for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2; puff += soft(540 + Math.cos(a) * (200 + u * 260), 1380 + Math.sin(a) * (30 + u * 46) - u * 30, 90 * (1 - u * .3), 46, '#f4f8ff', .9 * (1 - u)); } }
  return cam(.15, b.sky) + cam(.3, b.far) + cam(.55, b.mid) + cam(.85, b.ground)
    + cam(.9, folk + G('', b.lamp, 'filter="url(#ink)"') + marks)
    + cam(.95, snow(f, 30, 11, 5, 3, 6, .9))
    + (g > 0 ? cam(1, G(`translate(540 1384) scale(${n1(.35 + g * .65)} ${(.27 * (.35 + g * .65)).toFixed(3)}) rotate(${n1(q * .8)})`, line(flake(560), 30, '#58b9ff', `opacity="${.45 * gl}" filter="url(#b12)"`) + line(flake(560), 11, '#e9fbff', `opacity="${gl}"`))) : '')
    + cam(1, soft(540, 1384, 330, 70, '#9fdcff', .5 * gl) + G('translate(540 1380)', akaza(p, { look: lerp(0, 5, k), mouth: roar ? 'roar' : 'grin', blink: q >= 70 && q < 73 }), 'filter="url(#inkA)"') + puff)
    + b.fore.replace('<g transform=""', `<g transform="translate(${n1(Math.sin(f / 20) * 5 + sx)} 0)"`) + G('', snow(f + 300, 9, 61, 10, 9, 17, .8), 'filter="url(#b4)"')
    + (f >= HIT && f < HIT + 2 ? '<rect width="1080" height="1920" fill="#dff3ff" opacity=".45"/>' : '');
}
// ---------------- B: the medicine shop ----------------
const cloud = (x, y, s) => G(`translate(${x} ${y}) scale(${s})`, soft(0, 0, 190, 54, '#ffffff', 1) + soft(-60, -26, 90, 50, '#ffffff', 1) + soft(50, -36, 110, 60, '#ffffff', 1));
function roof(x0, x1, y, h, c, d) {
  let o = cut([[x0 - 46, y + 20, 'c'], [x0 + 10, y - h * .5], [x0 + 46, y - h, 'c'], [x1 - 46, y - h, 'c'], [x1 - 10, y - h * .5], [x1 + 46, y + 20, 'c'], [(x0 + x1) / 2, y + 8]], c, soft((x0 + x1) / 2, y - h, (x1 - x0) * .6, 50, '#a9b0c4', .7) + soft(x0, y, 130, 90, d, .9) + soft(x1, y, 130, 70, d, .7)
    + Array.from({ length: Math.round((x1 - x0) / 34) + 2 }, (_, i, a) => { const u = i / (Math.round((x1 - x0) / 34) + 1); return line([[lerp(x0 + 50, x1 - 50, u), y - h], [lerp(x0 - 20, x1 + 20, u), y + 18]], 3.4, d); }).join('') + line(`M${x0 - 20},${y - h * .34} H${x1 + 20} M${x0},${y - h * .67} H${x1}`, 3, d), 5);
  return o;
}
function bgB(f) {
  const wood = (x, y, w, h, c, d) => cut([[x, y, 'c'], [x + w, y, 'c'], [x + w, y + h, 'c'], [x, y + h, 'c']], c, Array.from({ length: Math.round(w / 46) }, (_, i) => line(`M${x + (i + 1) * 46},${y} V${y + h}`, 3, d)).join('') + soft(x, y + h * .5, w * .4, h * .7, d, .8) + soft(x + w * .5, y, w * .7, 60, d, .9) + soft(x + w * .6, y + h * .6, w * .4, h * .4, '#e3b27c', .5), 5);
  const jar = (x, y, c, h = 54) => cut([[x - 19, y], [x - 23, y - h * .6], [x - 13, y - h], [x + 13, y - h], [x + 23, y - h * .6], [x + 19, y]], c, soft(x - 14, y - h * .4, 14, h * .5, '#2a1a12', .5) + soft(x + 8, y - h * .6, 8, 14, '#fff', .7), 4) + cut([[x - 14, y - h], [x - 11, y - h - 13], [x + 11, y - h - 13], [x + 14, y - h]], '#efe0c0', '', 3.5);
  const shop = wood(-60, 700, 560, 520, '#b57a48', '#6f4322') + cut([[-10, 842, 'c'], [430, 842, 'c'], [430, 1210, 'c'], [-10, 1210, 'c']], '#4b2c1c', soft(210, 980, 260, 190, '#e59a48', .75) + [930, 1030].map((y, r) => cut([[-10, y, 'c'], [430, y, 'c'], [430, y + 13, 'c'], [-10, y + 13, 'c']], '#8b5a32', '', 4) + Array.from({ length: 8 }, (_, i) => jar(20 + i * 56, y, ['#7fa08c', '#c8694a', '#6c86b4', '#d8a746', '#8d6a9c'][(i * 3 + r) % 5], 44 + rnd(i + r * 9) * 18)).join('')).join(''), 5)
    + [0, 1, 2, 3].map(i => { const sw = Math.sin(f / 9 + i) * 4; return cut([[-12 + i * 111, 842, 'c'], [95 + i * 111, 842, 'c'], [92 + i * 111 + sw, 918], [90 + i * 111 + sw, 926, 'c'], [42 + i * 111 + sw, 934], [-8 + i * 111 + sw, 926, 'c']], '#2f6a73', soft(-8 + i * 111, 890, 30, 60, '#123940', .8) + `<circle cx="${41 + i * 111 + sw * .6}" cy="886" r="17" fill="none" stroke="#efe6cf" stroke-width="5"/>`, 4); }).join('')
    + cut([[46, 716, 'c'], [392, 708, 'c'], [396, 816, 'c'], [48, 822, 'c']], '#8a2f27', soft(60, 770, 90, 70, '#4c130f', .9) + soft(260, 740, 120, 40, '#c9583f', .6), 5) + cut([[60, 729, 'c'], [380, 721, 'c'], [383, 804, 'c'], [62, 809, 'c']], 'none', '', 3.5, '#e7c271') + `<text x="221" y="788" text-anchor="middle" font-family="Baloo" font-size="66" fill="#fff1cf" transform="rotate(-1.2 221 770)">दवाखाना</text>`
    + roof(-80, 486, 706, 150, '#6d7690', '#3a4058');
  const shop2 = wood(760, 790, 420, 430, '#a06a44', '#5c3620') + cut([[812, 900, 'c'], [1010, 900, 'c'], [1010, 1100, 'c'], [812, 1100, 'c']], '#ffe2a0', soft(910, 1000, 120, 110, '#fff6d8', .9) + line('M862,900 V1100 M911,900 V1100 M960,900 V1100 M812,966 H1010 M812,1034 H1010', 5, '#5c3620'), 5) + roof(740, 1180, 800, 130, '#7c6a72', '#43353c');
  return {
    sky: `<rect x="-60" y="-60" width="1200" height="2040" fill="url(#skyB)"/>` + soft(620, 640, 460, 320, '#fff6d6', .95) + cloud(220, 300, 1.3) + cloud(820, 420, 1.1) + cloud(560, 180, .9) + G('', line('M120,470 q14,-14 26,0 q12,-14 26,0 M214,430 q11,-11 20,0 q10,-11 20,0 M176,530 q9,-9 17,0 q8,-9 17,0', 4.5, '#5d4a42'), 'filter="url(#ink)"'),
    far: G('', cut([[330, 1120, 'c'], [470, 880], [590, 720, 'c'], [650, 716, 'c'], [780, 880], [940, 1120, 'c']], '#8ba3b8', soft(620, 720, 110, 90, '#ffffff', 1) + soft(480, 1000, 120, 160, '#5f7a92', .6), 4) + cut([[-80, 1210, 'c'], [60, 1080], [300, 1030], [520, 1070], [760, 1010], [960, 1060], [1160, 1020], [1160, 1260, 'c'], [-80, 1260, 'c']], '#8fb35c', soft(600, 1040, 240, 60, '#d3e184', .9) + soft(300, 1120, 260, 90, '#55803c', .8), 4)
      + [[520, 1100, 54], [600, 1086, 66], [690, 1098, 50]].map(([x, y, r]) => line(`M${x},${y + 70} V${y}`, 13, '#6a4a30') + cut([[x - r, y + 6], [x - r * .8, y - r * .8], [x, y - r * 1.3], [x + r * .9, y - r * .7], [x + r, y + 10], [x, y + r * .5]], '#e39a3c', soft(x - r * .4, y, r, r * .8, '#a85a1e', .8) + soft(x + r * .3, y - r * .7, r * .7, r * .5, '#ffd777', .9), 4)).join(''), 'filter="url(#far)"'),
    shops: G('', shop2 + shop, 'filter="url(#inkBg)"'),
    counter: G('', cut([[-60, 1090, 'c'], [452, 1090, 'c'], [452, 1122, 'c'], [-60, 1122, 'c']], '#cf9a5c', '', 5) + cut([[-60, 1122, 'c'], [436, 1122, 'c'], [436, 1254, 'c'], [-60, 1254, 'c']], '#a56b3c', line('M60,1122 V1254 M184,1122 V1254 M308,1122 V1254', 4, '#6f4322') + soft(0, 1240, 300, 60, '#54301a', .9), 5) + jar(400, 1090, '#c8694a', 50) + jar(40, 1090, '#6c86b4', 56) + cut([[330, 1090], [338, 1066], [372, 1066], [380, 1090]], '#efe3c8', '', 4)
      + G('translate(1012 1270)', castShadow(0, 2, 90, 14, .5) + cut([[-62, 0], [-72, -60], [-62, -120, 'c'], [62, -120, 'c'], [72, -60], [62, 0]], '#a9713f', soft(-60, -50, 40, 80, '#553016', .9) + line('M-36,-118 Q-44,-60 -36,0 M0,-120 V2 M36,-118 Q44,-60 36,0', 3.4, '#6f4322'), 5) + line([[-70, -88], [0, -80], [70, -88]], 9, '#59616e') + line([[-70, -32], [0, -24], [70, -32]], 9, '#59616e') + cut([[-62, -120], [0, -134], [62, -120], [0, -108]], '#8cc0cf', '', 4.5))
      + G(`translate(790 862) rotate(${n1(Math.sin(f / 13) * 3)})`, line('M0,-40 V0', 4) + soft(0, 46, 90, 90, '#ffd37a', .6) + cut([[-28, 0], [-42, 46], [-28, 92], [28, 92], [42, 46], [28, 0]], '#e2573a', soft(6, 46, 24, 44, '#ffc46a', .9) + line('M-40,26 H40 M-42,48 H42 M-40,70 H40', 3, '#8a2616'), 4.5) + cut([[-20, -8, 'c'], [20, -8, 'c'], [20, 2, 'c'], [-20, 2, 'c']], '#3b2418', '', 3.5) + cut([[-20, 90, 'c'], [20, 90, 'c'], [20, 100, 'c'], [-20, 100, 'c']], '#3b2418', '', 3.5)), 'filter="url(#inkBg)"'),
    ground: G('', cut([[-80, 1216, 'c'], [300, 1206], [640, 1214], [1160, 1204, 'c'], [1160, 2000, 'c'], [-80, 2000, 'c']], '#d9b57a', soft(600, 1360, 520, 150, '#f6e0ac', 1) + soft(100, 1560, 360, 200, '#a97b45', .8) + soft(1010, 1560, 360, 220, '#a97b45', .8) + soft(540, 1900, 820, 300, '#6b4523', 1) + soft(240, 1262, 320, 40, '#8a5d30', .8) + soft(820, 1480, 190, 60, '#a9b866', .55) + soft(170, 1420, 190, 50, '#a9b866', .5)
      + line('M-60,1470 Q400,1430 1140,1490 M-60,1510 Q420,1466 1140,1530', 6, '#b98c50', 'opacity=".7"'), 4.5)
      + [[120, 1370, .8], [330, 1440, 1], [860, 1400, .9], [990, 1500, 1.2], [210, 1590, 1.3], [700, 1660, 1.1], [420, 1700, .9], [480, 1290, .6], [740, 1270, .6]].map(a => stone(...a, '#c3ab84', '#77583a')).join('') + [[70, 1450, 1.2], [270, 1380, .9], [930, 1380, 1], [820, 1560, 1.2], [140, 1680, 1.3], [1020, 1420, 1.1], [560, 1640, 1], [640, 1262, .7]].map(a => tuft(...a, '#7f9a3e')).join(''), 'filter="url(#inkBg)"'),
    fore: G('', Array.from({ length: 24 }, (_, i) => { const x = i * 50 - 30 + rnd(i) * 20, h = 80 + rnd(i + 20) * 120; return flat(`M${x - 13},1960 Q${x - 6},${1950 - h * .6} ${x + (rnd(i + 5) - .5) * 60},${1940 - h} Q${x + 8},${1950 - h * .5} ${x + 15},1960Z`, i % 3 ? '#7d8f35' : '#a9b24a', .8); }).join(''), 'filter="url(#b4)"'),
  };
}
function sceneB(f) {
  const q = step12(f), t = q / FPS, k = f - CHOR, kq = q - CHOR, j = k >= 0 ? backOut(prog(Math.max(kq, 0) + 1.5, 0, 6)) : 0, br = Math.sin(t * 5);
  const sh = k >= 0 && k < 8 ? 1 - k / 8 : 0, sx = sh * 13 * Math.sin(f * 2.9), sy = sh * 10 * Math.cos(f * 3.7), z = 1 + .04 * prog(f, PART, CHOR) + (k >= 0 ? .075 * easeOut(prog(k, 0, 5)) + .02 * prog(k, 5, 40) : 0);
  const cam = (m, c, x = '') => G(`translate(${n1(540 + sx * m)} ${n1(1020 + sy * m)}) scale(${(1 + (z - 1) * m).toFixed(4)}) translate(-540 -1020)`, c, x);
  const tip = .5 - .5 * Math.cos(t * 7.5), p = j > 0 ? mixPose(mixPose(BOY.sneak, BOY.tip, 1), BOY.shock, j) : mixPose(BOY.sneak, BOY.tip, tip), walk = (Math.min(q, CHOR) - PART) * .9;
  const look = q < PART + 16 ? 11 : q < CHOR - 6 ? -12 : -12, x = 636 + walk * .8, hop = k >= 0 && k < 9 ? -46 * Math.sin(Math.PI * clamp((kq + 2) / 9)) : 0;
  const st = { wide: 1 + j * .2, lx: look, ly: 0, brow: j * 12, blink: q >= PART + 13 && q < PART + 16, mouth: j > .1 ? 'gasp' : 'sad', sweat: k > 1 ? (k / 24) % 1 + .01 : 0, swing: Math.sin(t * 7.5) * 4 + j * 8 };
  let coins = ''; if (k >= 0) for (let i = 0; i < 7; i++) { const u = Math.max(0, kq + 1) / 30, land = 1372 + rnd(i) * 40, cx = x + 10 + (i - 3) * 150 * Math.min(u, .62), cy = Math.min(land, 950 - (420 + rnd(i) * 220) * u + 1500 * u * u); coins += G(`translate(${n1(cx)} ${n1(cy)}) rotate(${i * 50 + (cy < land ? kq * 17 : 0)}) scale(${cy < land ? n1(.45 + .55 * Math.abs(Math.cos(kq * .35 + i))) : 1} ${cy < land ? 1 : .55})`, `<circle r="20" fill="#f2c548" stroke="${INK}" stroke-width="4.5"/><rect x="-6" y="-6" width="12" height="12" fill="#7d4a16" stroke="${INK}" stroke-width="3"/>`); }
  const b = bgB(q), marks = j > .2 ? line(`M${x - 84},392 L${x - 104},350 M${x + 4},372 V326 M${x + 92},392 L${x + 114},352`, 7) : '';
  let leaves = ''; for (let i = 0; i < 9; i++) { const y = ((rnd(i + 200) * 1900 + f * 6) % 1900) - 40, lx = ((rnd(i + 230) * 1200 + f * 5) % 1240) - 80; leaves += G(`translate(${n1(lx)} ${n1(y)}) rotate(${n1(f * 4 + i * 70)}) scale(${n1(.7 + rnd(i) * .6)})`, cut([[-20, 0, 'c'], [-2, -11], [22, 0, 'c'], [0, 10]], i % 2 ? '#d9672c' : '#eeb03a', line('M-16,0 H16', 2.5), 3.6)); }
  const shout = j > .2 ? G(`translate(262 888)`, line('M62,-20 L96,-44 M74,10 L116,6 M62,40 L98,62', 8, '#c8221d')) : '';
  return cam(.15, b.sky) + cam(.35, b.far) + cam(.65, b.shops)
    + cam(.7, G(`translate(176 ${1344 - j * 24}) scale(.94)`, townsman({ robe: '#4f63a6', rd: '#232d5c', mood: j > .1 ? 'mad' : 'calm', look: j > .1 ? 7 : -4, apron: 1, point: j, tilt: j > .1 ? 5 : -5, t }), 'filter="url(#ink)"') + G(`translate(968 1262) scale(.86)`, townsman({ robe: '#b6577a', rd: '#5b2038', obi: '#e0b65a', mood: 'calm', look: j > .1 ? -7 : 5, tilt: j > .1 ? -6 : 3, t, skin: '#f0cba4' }), 'filter="url(#ink)"') + shout)
    + cam(.72, b.counter) + cam(.85, b.ground)
    + cam(1, G(`translate(${n1(x)} ${n1(1384 + hop)}) scale(1.02)`, hakuji(p, st), 'filter="url(#inkA)"') + coins + G('', marks, 'filter="url(#ink)"'))
    + leaves + b.fore + `<path d="M420,-40 L640,-40 L300,1960 L-120,1960Z M760,-40 L850,-40 L760,1960 L560,1960Z" fill="#fff1bd" opacity=".12"/>`;
}
// ---------------- centre tear ----------------
const TEAR = []; for (let y = -40, i = 0; y < 1990; i++) { TEAR.push([540 + Math.sin(i * .21) * 24 + Math.sin(i * .6 + 1) * 13 + (rnd(i + 7) - .5) * 26, y]); y += 9 + rnd(i + 60) * 24; } TEAR.push([536, 1990]);
function tearView(f, inner, CRACK = 84, PART = 94, GONE = 112) {
  const grow = prog(f, CRACK, PART), part = easeIn(prog(f, PART, GONE)) * .7 + .3 * prog(f, PART, GONE), n = Math.max(2, Math.ceil(TEAR.length * easeIO(grow))), str = TEAR.map(p => p.map(n1).join(',')).join(' L');
  const ribbon = (v, a, b) => 'M' + v.map((p, i) => `${n1(p[0] - a(i))},${n1(p[1])}`).join(' L') + ' L' + v.map((p, i) => `${n1(p[0] + b(i))},${n1(p[1])}`).reverse().join(' L') + 'Z';
  if (f < PART) { const v = TEAR.slice(0, n), w = i => (3 + 15 * (1 - i / n) * grow) * (.7 + rnd(i + 3) * .6); return `<g id="A">${inner}</g><path d="${ribbon(v, w, w)}" fill="#f8f3e8" filter="url(#strip)"/><path d="${ribbon(v, i => w(i) * .3, i => w(i) * .3)}" fill="#c99a55"/>`; }
  const half = s => {
    const edge = ribbon(TEAR, i => s < 0 ? 3 : 10 + rnd(i + 31) * 15, i => s < 0 ? 10 + rnd(i + 77) * 15 : 3);
    return `<clipPath id="h${s}"><path d="M${s < 0 ? -80 : 1160},-40 L${str} L${s < 0 ? -80 : 1160},1990Z"/></clipPath><g transform="translate(${n1(s * part * 760)} ${n1(part * 50)}) rotate(${n1(s * part * 13)} ${540 + s * 300} 1900)" filter="url(#tearSh)"><path d="${edge}" fill="#f8f3e8"/><g clip-path="url(#h${s})">${s < 0 ? `<g id="A">${inner}</g>` : '<use href="#A"/>'}</g></g>`;
  };
  return half(-1) + half(1);
}
function frame(f) {
  begin(); const seed = 1 + Math.floor(f / 5) % 3; let body = '';
  if (f >= PART) body += sceneB(f);
  if (f < GONE) body += f >= CRACK ? tearView(f, sceneA(f)) : sceneA(f);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${FILTERS(seed)}${gradDefs()}
  <filter id="inkA" x="-6%" y="-4%" width="112%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="3" seed="${seed}"/><feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G" result="d"/><feDropShadow in="d" dx="7" dy="8" stdDeviation="7" flood-color="#120810" flood-opacity=".34"/></filter>
  <filter id="tearSh" x="-30%" y="-10%" width="160%" height="120%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000" flood-opacity=".6"/></filter>
  <linearGradient id="skyA" x2="0" y2="1"><stop offset="0" stop-color="#131d4c"/><stop offset=".3" stop-color="#27397f"/><stop offset=".6" stop-color="#5a6cb8"/><stop offset="1" stop-color="#3a4687"/></linearGradient>
  <linearGradient id="skyB" x2="0" y2="1"><stop offset="0" stop-color="#8fbdd0"/><stop offset=".3" stop-color="#cfe0d4"/><stop offset=".6" stop-color="#fbe7b4"/></linearGradient></defs>${body}</svg>`;
}
const ui = f => { begin(); return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${FILTERS(1)}</defs>${hookBanner(f, 'AKAZA CHOR KYUN BANA?', 80)}${caption(f, CAPS)}</svg>`; };
