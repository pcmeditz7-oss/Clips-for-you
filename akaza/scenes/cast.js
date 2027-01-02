// The rest of the cast. One articulated body (two-bone arms, stepping legs) and a head for each character.
// Origin = ground between the feet, up is negative, faces look slightly to screen right.
function ik(S, H, a, b, dir) {
  const dx = H[0] - S[0], dy = H[1] - S[1], d = clamp(Math.hypot(dx, dy), Math.abs(a - b) + 1, a + b - 1), A0 = Math.atan2(dy, dx), k = Math.acos(clamp((a * a + d * d - b * b) / (2 * a * d), -1, 1));
  return { E: [S[0] + Math.cos(A0 + dir * k) * a, S[1] + Math.sin(A0 + dir * k) * a], H: [S[0] + Math.cos(A0) * d, S[1] + Math.sin(A0) * d] };
}
function hand(p, ang, sk, sh, kind) {
  const c = kind === 'open' ? cut([[-20, 6], [-27, -16], [-42, -30], [-38, -42], [-22, -34], [-21, -62], [-13, -68], [-6, -60], [-3, -40], [0, -70], [8, -74], [13, -66], [12, -40], [20, -62], [28, -62], [29, -50], [26, -14], [18, 8], [0, 12]], sk, soft(-16, -6, 30, 40, sh, .7), 4.2)
    : cut([[-20, 4], [-28, -20], [-22, -44], [2, -52], [24, -42], [28, -16], [20, 6], [0, 10]], sk, soft(-18, -8, 30, 36, sh, .7), 4.5) + line('M-10,-28 L-12,-48 M4,-28 L4,-51 M16,-26 L18,-46', 3.2);
  return G(`translate(${n1(p[0])} ${n1(p[1])}) rotate(${n1(ang)})`, c);
}
function person(o) {
  const sk = o.sk || '#f3cda3', sh = o.sh || '#c98b5c', hip = o.hip || [0, -392], H = -hip[1], W = o.w || 1, r = (o.lean || 0) * Math.PI / 180;
  const T = (x, y) => [hip[0] + x * Math.cos(r) - y * Math.sin(r), hip[1] + x * Math.sin(r) + y * Math.cos(r)];
  const c = o.robe, d = o.rd, lc = o.lc || c, ld = o.ld || d, fl = o.fl || [-46, 0], fr = o.fr || [52, 0];
  const foot = F => G(`translate(${n1(F[0])} ${n1(F[1])})`, cut([[-26, -34], [14, -36], [44, -12], [46, 2], [-26, 2]], o.sock || '#f3efe6', soft(-14, -6, 30, 20, '#a59c92', .8), 4.2) + cut([[-32, 2, 'c'], [52, 0, 'c'], [50, 13, 'c'], [-30, 14, 'c']], '#9c6f3c', '', 4) + line('M12,-30 L28,2 M12,-30 L4,0', 5, '#7a2530'));
  let low = '';
  if (o.lower === 'sit') low = cut([[-88, -H - 30], [-150, -H + 46], [-176, -24], [-168, 2, 'c'], [0, 10], [172, 2, 'c'], [176, -28], [146, -H + 40], [88, -H - 30]], lc, soft(-150, -30, 110, 90, ld, 1) + soft(60, -H + 30, 110, 40, ld, .5) + (o.pat ? o.pat(0, -40) : '') + line(`M-30,${-H + 30} Q-60,-40 -150,-22 M36,${-H + 30} Q60,-40 150,-20 M0,${-H + 40} Q4,-30 -8,2`, 3.4, ld), 5);
  else if (o.lower === 'hakama') {
    const leg = (F, s) => cut([[hip[0] + s * 4, -H - 20, 'c'], [hip[0] + s * 84 * W, -H - 20, 'c'], [(hip[0] + F[0]) / 2 + s * 92 * W, -H * .55], [F[0] + s * 70, F[1] - 40, 'c'], [F[0], F[1] - 28], [F[0] - s * 52, F[1] - 40, 'c'], [(hip[0] + F[0]) / 2 - s * 24, -H * .55]], lc, soft(F[0] - s * 30, -H * .4, 50, H * .6, ld, .95) + [.2, .48, .76].map(u => line([[hip[0] + s * 84 * W * u, -H - 10], [(hip[0] + F[0]) / 2 + s * 88 * W * u, -H * .5], [F[0] + s * 66 * u, F[1] - 36]], 3.4, ld)).join(''), 5);
    low = foot(fl) + foot(fr) + leg(fl, -1) + leg(fr, 1);
  } else low = foot(fl) + foot(fr) + cut([[hip[0] - 82 * W, -H - 20], [hip[0] - 96 * W, -H * .72], [Math.min(fl[0], fr[0]) - 44, -46, 'c'], [0, -34], [Math.max(fl[0], fr[0]) + 42, -48, 'c'], [hip[0] + 98 * W, -H * .72], [hip[0] + 82 * W, -H - 20]], lc, soft(-96, -H * .4, 60, H * .6, ld, 1) + soft(50, -H * .5, 50, 120, o.rl || '#ffffff', .25) + (o.pat ? o.pat(0, -H * .45) : '') + line([[hip[0] + 30, -H], [44, -H * .5], [30, -40]], 4, ld) + line([[hip[0] - 20, -H], [-26, -H * .5], [-34, -50]], 3, ld), 5);
  const arm = (S, tgt, dir, kind, ang, prop) => {
    const a = o.ua || 124, b = o.fa || 118, q = ik(S, tgt, a, b, dir), A = Math.atan2(q.H[1] - q.E[1], q.H[0] - q.E[0]) * 180 / Math.PI + 90 + (ang || 0);
    const fore = o.long ? cut((() => { const L = Math.hypot(q.H[0] - q.E[0], q.H[1] - q.E[1]), u = [(q.H[0] - q.E[0]) / L, (q.H[1] - q.E[1]) / L], n = [-u[1], u[0]], P = (t, w) => [q.E[0] + u[0] * L * t + n[0] * w, q.E[1] + u[1] * L * t + n[1] * w], dr = o.drape ?? 84; return [P(-.16, -30), P(.5, -34), [...P(.9, -30), 'c'], [...P(.9, 26).map((v, i) => v + (i ? dr * .55 : 0)), 'c'], [q.E[0] * .5 + q.H[0] * .5, (q.E[1] + q.H[1]) / 2 + dr + 18], [q.E[0] + u[0] * 8, q.E[1] + dr * .5 + 20], P(-.2, 28)]; })(), c, soft(q.E[0], q.E[1] + 50, 80, 50, d, .9) + (o.pat ? o.pat(q.H[0], q.H[1] + 30) : ''), 5)
      : limb(q.E, q.H, [[0, 20, 20], [.35, 22, 20], [1, 14, 14]], sk, L => soft(L * .5, 14, L, 14, sh, .9) + [.5, .68, .86].slice(0, Math.ceil(o.marks || 0)).map(u => band(L * u, 24, '#2b3a78', 8)).join(''));
    return (prop ? G(`translate(${n1(q.H[0])} ${n1(q.H[1])})`, prop) : '') + (o.long ? hand(q.H, A, sk, sh, kind) + fore : fore + hand(q.H, A, sk, sh, kind))
      + limb(S, q.E, [[0, 36 * W, 36 * W], [.5, 42, 44], [1, o.long ? 36 : 48, o.long ? 36 : 52]], c, L => soft(L * .6, 34, L * .8, 32, d, .95) + (o.long ? '' : line(`M${L * .94},-60 Q${L * 1.06},0 ${L * .94},64`, 6, o.trim || '#e9e2d4')) + (o.patS ? o.patS(L * .6, 0) : '') + line(`M${L * .3},8 Q${L * .6},20 ${L * .9},10`, 3, d));
  };
  const SL = T(-82 * W, -178), SR = T(80 * W, -178), hl = o.hl || T(-112 * W, 10), hr = o.hr || T(112 * W, 10), nk = T(0, -232);
  const AL = arm(SL, hl, o.dl ?? 1, o.kl, o.al, o.propL), AR = arm(SR, hr, o.dr ?? -1, o.kr, o.ar, o.propR);
  const head = G(`translate(${n1(nk[0])} ${n1(nk[1])}) rotate(${n1((o.lean || 0) * .5 + (o.tilt || 0))}) translate(0 ${-144 * (o.hs || .68)}) scale(${o.hs || .68})`, o.face);
  return (o.noshadow ? '' : castShadow(6, 4, o.lower === 'sit' ? 220 : 180, 24, .55)) + (o.back || '') + (o.armBack ? AL : '') + low
    + G(`translate(${n1(hip[0])} ${n1(hip[1])}) rotate(${n1(o.lean || 0)})`,
      cut([[-26, -262], [-30, -204], [0, -190], [30, -204], [26, -262]], sk, soft(0, -250, 46, 36, sh, 1), 5)
      + cut([[-34, -216], [-96 * W, -196], [-94 * W, -110], [-84 * W, -20], [-86 * W, 22, 'c'], [0, 32], [86 * W, 22, 'c'], [82 * W, -30], [92 * W, -110], [94 * W, -196], [34, -216]], c, soft(-96 * W, -60, 56, 160, d, 1) + soft(44, -110, 60, 70, o.rl || '#ffffff', .3) + (o.pat ? o.pat(20, -110) : ''), 5)
      + flat([[-26, -210, 'c'], [0, -126, 'c'], [28, -210, 'c'], [0, -190]], sk) + cut([[-40, -218], [16, -70, 'c'], [36, -78, 'c'], [-14, -202]], o.under || '#f2ede2', '', 4) + cut([[38, -218], [-38, -56, 'c'], [-12, -54, 'c'], [50, -190]], o.under || '#f2ede2', soft(-20, -70, 30, 30, '#a79d92', .6), 4)
      + cut([[-88 * W, -58, 'c'], [0, -46], [86 * W, -58, 'c'], [88 * W, o.wide ? 24 : -8, 'c'], [0, o.wide ? 36 : 4], [-90 * W, o.wide ? 24 : -8, 'c']], o.obi || '#4b2c20', soft(-76 * W, -20, 50, 50, '#1a0d10', .7) + (o.wide ? line(`M-90,-14 Q0,0 90,-14`, 8, o.cord || '#f0d27a') : line('M-90,-34 Q0,-20 90,-34', 3, '#00000055')), 5) + (o.front || ''))
    + (o.armsFront ? head + (o.armBack ? '' : AL) + AR : (o.armBack ? '' : AL) + AR + head) + (o.over || '');
}
// ---------- heads ----------  drawn about 340 tall
const FACE = [[-136, -60], [-142, 30], [-122, 104], [-72, 160], [-6, 186], [54, 168], [104, 112], [124, 34], [120, -60], [64, -146], [-64, -150]];
const ear = (sk, sh) => cut([[-132, 16], [-164, 8], [-172, 42], [-154, 78], [-130, 78]], sk, soft(-148, 46, 22, 32, sh, 1), 5) + line('M-158,38 Q-144,34 -142,50', 3.5);
function eyes(k, o = {}) {
  const lx = o.lx || 0, ly = o.ly || 0, E = [[-48, 38], [68, 33]];
  if (k === 'blink') return E.map(([x, r]) => line([[x - r, 26], [x, 42], [x + r, 24]], 7)).join('');
  if (k === 'happy') return E.map(([x, r]) => line([[x - r, 38], [x, 10], [x + r, 36]], 8)).join('');
  if (k === 'round') return E.map(([x, r]) => `<circle cx="${x}" cy="24" r="${r * (o.wide || 1)}" fill="#fffdf6" stroke="${INK}" stroke-width="5"/><circle cx="${x + lx}" cy="${25 + ly}" r="${o.pr || 13}" fill="${o.iris || '#2a1c18'}"/><circle cx="${x + lx - 4}" cy="${20 + ly}" r="4" fill="#fff"/>`).join('');
  if (k === 'tired') return E.map(([x, r]) => cut(`M${x - r},24 a${r},${r * .8} 0 1 1 ${2 * r},0 a${r},${r * .8} 0 1 1 ${-2 * r},0Z`, '#fffaf0', `<circle cx="${x + lx}" cy="${30 + ly}" r="13" fill="#3b2a24"/><rect x="${x - r - 4}" y="-30" width="${2 * r + 8}" height="${44 + (o.lid || 0)}" fill="${o.sk}"/>` + line(`M${x - r},${14 + (o.lid || 0)} H${x + r}`, 5), 5) + line(`M${x - r + 4},64 Q${x},74 ${x + r - 6},62`, 4, o.sh)).join('');
  if (k === 'cat') return E.map(([x, r], i) => { const s = i ? 1 : -1; return cut([[x - r * 1.05, 30, 'c'], [x - r * .2, 2], [x + r * 1.05, 16 - (i ? 6 : -14), 'c'], [x + r * .2, 44]], '#fbeef0', `<circle cx="${x + lx}" cy="24" r="21" fill="#d4182c" stroke="#5a0610" stroke-width="5"/>` + line(`M${x + lx},10 V38`, 7, '#22040a') + soft(x, 4, r, 12, '#3a1420', .7), 5) + line([[x - r * 1.1, 30], [x, -2], [x + r * 1.2, 10]], 8, '#1a1016'); }).join('');
  if (k === 'flower') return E.map(([x, r]) => cut(`M${x - r},26 a${r},${r * 1.12} 0 1 1 ${2 * r},0 a${r},${r * 1.02} 0 1 1 ${-2 * r},0Z`, '#fffdf8', soft(x, -4, r * 1.2, 20, '#b6a0b4', .7) + `<circle cx="${x + lx}" cy="${28 + ly}" r="28" fill="#e07f9f" stroke="#8a3a58" stroke-width="5"/>` + [0, 1, 2, 3, 4, 5].map(i => `<circle cx="${n1(x + lx + Math.cos(i * 1.047) * 10)}" cy="${n1(28 + ly + Math.sin(i * 1.047) * 10)}" r="5" fill="#fff3f6"/>`).join('') + `<circle cx="${x + lx}" cy="${28 + ly}" r="4" fill="#8a3a58"/><circle cx="${x + lx - 11}" cy="${14 + ly}" r="6" fill="#fff"/>`, 4) + line([[x - r - 1, 12], [x - r * .5, -14], [x + r * .5, -14], [x + r + 1, 12]], 7.5, '#2a1a26') + (x > 0 ? line(`M${x + r + 2},10 L${x + r + 15},2 M${x + r - 6},-4 L${x + r + 5},-14`, 5, '#2a1a26') : line(`M${x - r - 2},14 L${x - r - 13},6 M${x - r + 5},-2 L${x - r - 6},-12`, 5, '#2a1a26'))).join('');
  return '';
}
const brows = (c, a = 0, y = -42, w = 7) => G(`translate(-50 ${y}) rotate(${a})`, line([[-32, 6], [0, -6], [32, 0]], w, c)) + G(`translate(70 ${y}) rotate(${-a})`, line([[-30, 0], [0, -6], [30, 6]], w, c));
const MOUTH = {
  smile: line([[-24, 112], [14, 132], [54, 108]], 6), sad: line([[-22, 128], [14, 114], [46, 126]], 6), flat: line([[-16, 120], [14, 118], [44, 120]], 6),
  grin: cut([[-46, 96, 'c'], [12, 108], [72, 92, 'c'], [56, 134], [12, 150], [-32, 134]], '#6a1f25', flat('M-46,94 L-36,116 Q12,126 62,112 L74,90 L12,104Z', '#fffaf0') + soft(14, 146, 30, 14, '#e0727a', 1), 5),
  gasp: cut([[-4, 106], [24, 104], [38, 126], [22, 150], [0, 148], [-14, 126]], '#571a22', soft(14, 146, 22, 14, '#d9636c', 1), 5),
  smirk: line([[-26, 120], [20, 124], [62, 100]], 6) + line('M60,94 Q68,98 66,106', 4), cough: cut([[-2, 112], [16, 108], [30, 120], [18, 134], [2, 132]], '#571a22', '', 5),
};
const nose = line([[22, 48], [38, 80], [16, 86]], 5);
const faceBase = (sk, sh, bl, o = .5) => cut(FACE, sk, soft(-132, 90, 84, 150, sh, .9) + soft(0, -104, 190, 84, sh, .9) + soft(50, 50, 90, 90, '#fff3dc', .7) + soft(-80, 92, 46, 32, bl, o) + soft(98, 88, 36, 28, bl, o), 6);
const pinFlake = (x, y, s) => G(`translate(${x} ${y}) scale(${s})`, `<circle r="26" fill="#eef7ff" stroke="${INK}" stroke-width="5"/>` + line([0, 1, 2].map(i => { const a = i * 1.047, c = Math.cos(a) * 19, q = Math.sin(a) * 19; return `M${n1(-c)},${n1(-q)} L${n1(c)},${n1(q)}`; }).join(' '), 5, '#6fa9dc') + '<circle r="6" fill="#6fa9dc"/>');
function koyukiFace(st) {
  const h = '#35283c', hd = '#17101c', hi = '#7d6788', sk = '#fbe3d2', sh = '#d79a86';
  const bun = cut([[-70, -150], [-120, -196], [-112, -262], [-44, -290], [28, -266], [44, -206], [10, -152]], h, soft(-100, -190, 60, 60, hd, 1) + soft(-20, -250, 60, 24, hi, .9), 6) + line([[-84, -206], [-40, -240], [20, -222]], 4, hi);
  const back = [[-150, -60], [-162, 40], [-170, 130], [-150, 196, 'c'], [-110, 150], [-90, 60], [90, 60], [112, 150], [142, 190, 'c'], [158, 110], [150, 10], [140, -80], [90, -166], [0, -196], [-90, -166]];
  const fr = [[-146, 60, 'c'], [-162, -40], [-130, -130], [-60, -184], [30, -190], [110, -146], [146, -50], [138, 62, 'c'], [122, -6], [92, -62], [40, -110], [14, -134, 'c'], [-6, -84], [-60, -40], [-110, -6]];
  return bun + cut(back, h, soft(-150, 100, 50, 110, hd, 1) + soft(140, 90, 40, 100, hd, .9), 6) + ear(sk, sh) + faceBase(sk, sh, '#ef7f86', .75)
    + eyes(st.eyes || 'flower', st) + brows('#4a3646', st.brow ?? -8, -46, 5.5) + line([[26, 56], [34, 78], [20, 82]], 4) + MOUTH[st.mouth || 'smile'] + (st.tears ? [[-54, 66], [72, 62]].map(([x, y]) => cut(`M${x},${y} q-12,22 0,34 q14,-12 0,-34Z`, '#bfe6f5', '', 3.4, '#4d8fb0')).join('') : '')
    + cut(fr, h, soft(-60, -60, 90, 40, hd, .8) + soft(90, -60, 60, 50, hd, .7) + soft(-50, -140, 80, 26, hi, .95) + soft(70, -140, 50, 20, hi, .8) + line([[14, -134], [-50, -100], [-120, -40]], 4, hi) + line([[14, -134], [80, -100], [126, -20]], 4, hi), 6)
    + cut([[-146, 20], [-164, 90], [-152, 160, 'c'], [-130, 100], [-124, 30]], h, '', 5) + pinFlake(-112, -128, 1) + pinFlake(-66, -172, .8) + `<circle cx="-142" cy="-92" r="13" fill="#e8607e" stroke="${INK}" stroke-width="4"/>` + line('M-146,-78 V-34 M-138,-78 V-44', 4, '#e8607e');
}
function keizoFace(st) {
  const h = '#3a3038', hd = '#1b151b', sk = '#edbd8c', sh = '#b9774a';
  return cut([[-60, -170], [-106, -214, 'c'], [-70, -222], [-84, -268, 'c'], [-36, -242], [-14, -284, 'c'], [6, -236], [44, -256, 'c'], [30, -180]], h, soft(-60, -200, 60, 50, hd, 1), 6)
    + cut([[-146, 30], [-158, -50], [-130, -136], [-60, -184], [34, -188], [108, -144], [138, -60], [130, 20]], h, '', 6) + ear(sk, sh) + faceBase(sk, sh, '#e2603f', .45)
    + soft(10, 150, 90, 40, '#6b5048', .55) + line('M-50,140 v8 M-34,154 v8 M-16,162 v8 M6,166 v8 M28,162 v8 M48,152 v8 M66,138 v8 M-62,126 v7 M78,122 v7', 3.4, '#5b443e')
    + eyes(st.eyes || 'happy', st) + brows('#2a2026', st.brow ?? -4, -38, 11) + nose + MOUTH[st.mouth || 'grin']
    + cut([[-146, 46, 'c'], [-160, -50], [-130, -138], [-60, -186], [34, -190], [110, -146], [142, -56], [132, 34, 'c'], [116, -40], [96, -84], [70, -66, 'c'], [60, -96], [20, -114], [-30, -108], [-60, -78, 'c'], [-74, -98], [-112, -66], [-126, 0]], h, soft(-40, -150, 90, 26, '#7b6873', .9) + soft(20, -90, 120, 20, hd, .7) + line('M-40,-182 Q-60,-140 -74,-100 M10,-188 Q14,-150 20,-116 M60,-172 Q84,-136 92,-92', 4, '#6f5d68'), 6);
}
function fatherFace(st) {
  const h = '#6d6262', hd = '#3c3333', sk = '#ecd2a8', sh = '#b08a5c';
  return cut([[-36, -176], [-46, -226], [-14, -252], [30, -240], [40, -180]], h, soft(-20, -210, 40, 40, hd, .9), 5) + cut([[-146, 60], [-158, -50], [-130, -136], [-60, -182], [34, -186], [108, -142], [138, -60], [130, 40]], h, '', 6) + ear(sk, sh) + faceBase(sk, sh, '#c98a5a', .4)
    + soft(-84, 110, 30, 50, '#8d6a48', .7) + soft(92, 104, 24, 44, '#8d6a48', .6) + soft(-48, 64, 44, 18, '#8a6a78', .7) + soft(68, 62, 38, 16, '#8a6a78', .7)
    + line('M-44,146 v8 M-26,158 v8 M-4,164 v9 M18,163 v8 M40,154 v8 M58,142 v7 M-10,104 h22', 3.4, '#6f5f55') + eyes(st.eyes || 'tired', { ...st, sk, sh }) + brows('#5a4d4c', st.brow ?? -16, -34, 8) + nose + line('M-20,-82 Q14,-90 46,-82 M-10,-66 Q14,-72 38,-66', 3.4, sh) + MOUTH[st.mouth || 'sad']
    + cut([[-146, 50, 'c'], [-160, -50], [-130, -138], [-60, -184], [34, -188], [110, -144], [140, -56], [128, 30, 'c'], [114, -50], [60, -112], [6, -128], [-50, -116], [-112, -56], [-126, 10]], h, soft(-40, -156, 90, 22, '#a89c9a', .9) + line('M-30,-180 Q-60,-150 -84,-90 M30,-186 Q60,-150 92,-84', 4, '#a89c9a'), 6) + line('M-60,-112 Q-78,-60 -70,-20 M66,-108 Q92,-70 92,-34', 5, h);
}
function muzanFace(st) {
  const h = '#1f1a24', hi = '#5d5570', sk = '#f2e7e6', sh = '#ab95ae', curl = [[-150, 110], [-186, 76], [-160, 30], [-198, -14], [-166, -62], [-186, -118], [-134, -144], [-124, -200], [-62, -196], [-20, -232], [26, -200], [86, -214], [108, -160], [162, -136], [148, -82], [180, -36], [146, 4], [170, 52], [134, 92], [90, 30], [-90, 30]];
  return cut(curl, h, soft(-60, -190, 100, 30, hi, .9) + soft(130, -120, 40, 50, hi, .6), 6) + ear(sk, sh) + faceBase(sk, sh, '#c98aa0', .25) + eyes(st.eyes || 'cat', st) + brows('#1f1a24', 14, -34, 6) + nose + MOUTH[st.mouth || 'smirk']
    + cut([[-146, 50, 'c'], [-172, -20], [-150, -110], [-80, -182], [20, -198], [112, -150], [150, -60], [134, 40, 'c'], [140, -10], [108, -28], [112, -70], [74, -64], [66, -106], [26, -82], [0, -112], [-22, -66], [-62, -88], [-70, -36], [-108, -50], [-112, 4], [-140, 0]], h, soft(-50, -146, 90, 26, hi, .9) + line('M-100,-70 q20,-34 44,-18 M-20,-96 q20,-34 46,-16 M60,-90 q24,-24 42,0 M-130,-20 q10,-26 30,-22', 4, hi), 6);
}
function womanFace(st) {
  const h = '#5b3a2a', hd = '#2f1b12', sk = '#f3cfa8', sh = '#c08a5e';
  return cut([[-60, -160], [-92, -214], [-60, -262], [10, -268], [54, -226], [36, -166]], h, soft(-60, -210, 50, 50, hd, 1), 6) + cut([[-146, 60], [-162, -50], [-130, -138], [-50, -186], [40, -186], [112, -140], [144, -50], [132, 60]], h, '', 6) + ear(sk, sh) + faceBase(sk, sh, '#e2603f', .5)
    + eyes(st.eyes || 'round', st) + brows('#3f281c', st.brow ?? -18, -46, 6) + nose + MOUTH[st.mouth || 'gasp']
    + cut([[-146, 56, 'c'], [-162, -50], [-130, -140], [-50, -188], [40, -190], [114, -142], [148, -48], [134, 56, 'c'], [122, -20], [86, -84], [30, -120], [-30, -100], [-92, -50], [-124, 0]], h, soft(-30, -150, 100, 22, '#a5775c', .9), 6) + `<circle cx="-96" cy="-176" r="17" fill="#f0c24a" stroke="${INK}" stroke-width="5"/>`;
}
// ---------- costumes ----------
const flowers = (c, c2, seeds) => (x, y) => seeds.map(([a, b, s]) => G(`translate(${n1(x + a)} ${n1(y + b)}) scale(${s})`, [0, 1, 2, 3, 4].map(i => `<circle cx="${n1(Math.cos(i * 1.257 - 1.57) * 10)}" cy="${n1(Math.sin(i * 1.257 - 1.57) * 10)}" r="8" fill="${c}"/>`).join('') + `<circle r="5" fill="${c2}"/>`)).join('');
const koyuki = o => person({ face: koyukiFace(o), robe: '#ee9db4', rd: '#a94d72', rl: '#ffe0e6', sk: '#fbe3d2', sh: '#d79a86', under: '#fff6ee', obi: '#8c5aa8', cord: '#f4d782', wide: 1, long: 1, hs: .64, w: .84, hip: [0, -370], pat: flowers('#fff1f4', '#f4c34e', [[-60, 10, 1], [30, 50, .9], [-20, -60, .8], [60, -30, 1], [-50, 110, 1], [44, 130, .8], [0, 20, .7]]), ...o });
const keizo = o => person({ face: keizoFace(o), robe: '#e9e2d0', rd: '#a3937a', lc: '#4a5a7c', ld: '#252f4b', lower: 'hakama', obi: '#2b2a35', under: '#4a5a7c', sk: '#edbd8c', sh: '#b9774a', w: 1.2, hs: .7, hip: [0, -410], ua: 136, fa: 128, trim: '#4a5a7c', ...o });
const father = o => person({ face: fatherFace(o), robe: '#b9b09a', rd: '#756c5a', obi: '#6a5a4a', under: '#e6dcc6', sk: '#ecd2a8', sh: '#b08a5c', w: .84, hs: .66, hip: [0, -380], trim: '#d8ceb6', ...o });
const teen = o => person({ face: boyFace({ old: 1, noband: !o.hurt, wide: .94, lx: 6, ly: 2, brow: 0, sweat: 0, ...o }), robe: '#f0ebe0', rd: '#a59cae', lc: '#39466e', ld: '#1b2444', lower: 'hakama', obi: '#20222f', under: '#39466e', marks: 3, hs: .7, hip: [0, -400], trim: '#39466e', ...o });
const muzan = o => person({ face: muzanFace(o), robe: '#2c2433', rd: '#100b15', rl: '#6b4a78', obi: '#8d1f33', under: '#a82a40', sk: '#f2e7e6', sh: '#ab95ae', long: 1, hs: .66, hip: [0, -430], ua: 136, fa: 130, pat: flowers('#a5304a', '#e7b04e', [[-50, 30, 1], [40, 90, 1.1], [-30, 150, .9], [56, -20, .8]]), ...o });
const woman = o => person({ face: womanFace(o), robe: '#6fa38f', rd: '#2f5a4c', rl: '#cfe6d6', obi: '#d9a24e', under: '#fff3df', sk: '#f3cfa8', sh: '#c08a5e', wide: 1, cord: '#8a3a2a', w: .84, hs: .64, hip: [0, -360], ...o });
function slayerFace(st) { // young swordsman in a checked haori
  const h = '#5a1f28', hd = '#2c0c14', hi = '#a84a4c', sk = '#f3c9a0', sh = '#bf7f54';
  const back = mane([[-126, 70], [-166, 84], [-150, 20], [-204, 10], [-158, -50], [-206, -110], [-136, -120], [-150, -200], [-74, -172], [-40, -244], [6, -190], [70, -236], [80, -170], [150, -184], [130, -100], [186, -72], [144, -20], [168, 50], [126, 60]]);
  return cut(back, h, soft(-150, 30, 70, 110, hd, 1) + soft(-30, -190, 110, 40, hi, .9), 6) + ear(sk, sh) + faceBase(sk, sh, '#e2603f', .5) + eyes('round', { ...st, iris: '#7a2030', pr: 18 }) + line('M-88,6 Q-48,-24 -8,4 M36,4 Q68,-22 102,6', 8, hd) + brows(hd, 20, -40, 10) + nose
    + cut([[-32, 112, 'c'], [10, 102], [56, 108, 'c'], [50, 140], [8, 148], [-28, 138]], '#fff8ec', line('M-14,106 V144 M4,104 V147 M22,104 V146 M39,106 V142 M-32,125 H54', 3.4), 5)
    + cut([[-96, -100], [-60, -120], [-30, -86], [-44, -56], [-84, -62]], '#a8383c', soft(-60, -70, 30, 20, '#6e1c24', .8), 3)
    + cut([[-144, 40, 'c'], [-158, -50], [-126, -140], [-50, -186], [40, -186], [110, -140], [142, -50], [130, 30, 'c'], [122, -50], [96, -104], [40, -128], [-20, -128], [-84, -124], [-122, -60]], h, soft(-20, -156, 110, 22, hi, .9) + line('M-20,-184 Q-40,-160 -50,-128 M30,-186 Q40,-160 60,-124 M-90,-166 Q-104,-130 -112,-90', 4, hi), 6)
    + G('translate(-156 84)', box2(-22, 0, 44, 58) + `<circle cx="0" cy="20" r="11" fill="#d3262c"/>` + line('M0,-8 V2', 4));
}
const box2 = (x, y, w, h) => cut([[x, y, 'c'], [x + w, y, 'c'], [x + w, y + h, 'c'], [x, y + h, 'c']], '#f6f0e0', '', 4);
const checks = (x, y) => { let d = ''; for (let i = -5; i < 6; i++) for (let j = -6; j < 7; j++) if ((i + j) & 1) d += `M${n1(x + i * 42)},${n1(y + j * 42)}h42v42h-42Z`; return flat(d, '#1d2a28'); };
const slayer = o => person({ face: slayerFace(o), robe: '#2f9a7c', rd: '#124a3c', lc: '#2c2a38', ld: '#12111c', lower: 'hakama', obi: '#f0eadc', under: '#2c2a38', sk: '#f3c9a0', sh: '#bf7f54', w: 1, hs: .68, hip: [0, -380], trim: '#1d2a28', pat: checks, patS: checks, ...o });
