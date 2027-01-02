// "Akaza chor kyun bana?"  full film. Times are seconds in audio/narration.mp3; S(t) is the film frame.
const S = t => Math.round(t * FPS) + 6, FILM = S(61.1);
const at = (x, y, s, c, flip = 1, a = INKA) => G(`translate(${n1(x)} ${n1(y)}) scale(${(s * flip).toFixed(3)} ${n1(s * 1000) / 1000})`, c, a);
const walk = (ph, a = 46) => ({ fl: [-12 + Math.sin(ph) * a, -Math.max(0, Math.cos(ph)) * 24], fr: [14 - Math.sin(ph) * a, -Math.max(0, -Math.cos(ph)) * 24] });
const blinks = (q, s = 0) => (q + s) % 80 < 5;
const pulse = (q, a, n) => q >= a && q < a + n ? Math.sin(Math.PI * (q - a) / n) : 0;
const jolt = (f, f0, n, a) => f >= f0 && f < f0 + n ? [(1 - (f - f0) / n) * a * Math.sin(f * 2.9), (1 - (f - f0) / n) * a * .8 * Math.cos(f * 3.7)] : [0, 0];
const veil = (c, o) => o > 0 ? `<rect x="-60" y="-60" width="1200" height="2040" fill="${c}" opacity="${o.toFixed(3)}"/>` : '';
function stage(b, cam, chars, over = '', top = '') {
  const { z = 1, x = 0, y = 0, j = [0, 0], flat: fm } = cam;
  const c = (m, s, mm = m) => s ? G(`translate(${n1(540 - x * mm + j[0] * m)} ${n1(1000 - y * mm + j[1] * m)}) scale(${(1 + (z - 1) * m).toFixed(4)}) translate(-540 -1000)`, s) : '';
  return c(.15, b.sky) + c(.35, b.far) + c(fm ? 1 : .8, b.mid) + c(fm ? 1 : .92, b.ground) + c(1, chars) + (b.near || '') + over + (b.fore || '') + top;
}
const marksUp = (x, y, k, c = INK) => k > 0 ? G(`translate(${x} ${y}) scale(${k})`, line('M-62,10 L-84,-26 M0,-8 V-52 M62,10 L86,-24', 8, c), INKF) : '';
const note = (x, y, r, k, txt, col = '#0e0c0c', sz = 70) => k <= 0 ? '' : G(`translate(${x} ${y}) rotate(${r}) scale(${n1(k * 100) / 100})`, `<path d="${stripPath(txt.length * sz * .36 + 90, sz * 1.5, 21, 5)}" fill="#f6f2ec"/><text y="${n1(sz * .34)}" text-anchor="middle" font-family="Baloo" font-size="${sz}" fill="${col}">${txt}</text>`, 'filter="url(#strip)"');
const pop = (q, a, n = 6) => backOut(prog(q + 1, a, a + n));

// 2. a boy, a sick father, an empty purse
function s2(f) {
  const q = step12(f), t = q / FPS, b = room(q, { poor: 1, wx: 690 }), c = Math.max(pulse(q, S(7.26), 8), pulse(q, S(7.55), 8), pulse(q, S(7.9), 9));
  const toF = easeIO(prog(f, S(6.9), S(7.4))) * (1 - easeIO(prog(f, S(8.2), S(8.7)))), toB = easeIO(prog(f, S(8.3), S(8.9)));
  const flip = easeIO(prog(q, S(8.55), S(8.9))), br = Math.sin(t * 4);
  const dad = at(790, 1338, 1.02, father({ lower: 'sit', hip: [0, -104], lean: -4 + c * 10, tilt: 6 + c * 10, eyes: c > .2 ? 'blink' : 'tired', mouth: c > .2 ? 'cough' : 'sad', lx: -8, hl: [-64, -150], hr: c > .1 ? [34, -330] : [70, -150], armsFront: 1, noshadow: 1 }) + blanket([[-214, -138], [-120, -170], [0, -158], [130, -172], [226, -134], [300, -40], [318, 4, 'c'], [0, 16], [-286, 4, 'c'], [-270, -50]], '#8a6f86', '#4f3a54'));
  const puff = c > .2 ? G('translate(940 800)', line('M0,0 l46,-20 M6,26 l52,4 M0,52 l44,26', 7), INKF) : '';
  const moth = q > S(8.95) ? (() => { const u = (q - S(8.95)) / 30, w = Math.sin(q * 1.6) * .5 + .6; return G(`translate(${n1(130 + u * 420)} ${n1(1210 - Math.sin(u * 2.6) * 330 + Math.sin(u * 16) * 22)}) scale(2.3)`, cut([[0, 0], [-26 * w, -18], [-30 * w, 6], [-4, 10]], '#d9c7a0', '', 3) + cut([[0, 0], [26 * w, -18], [30 * w, 6], [4, 10]], '#d9c7a0', '', 3) + line('M0,-8 V14', 5), INKF); })() : '';
  const purse = G(`translate(${n1(-26 * flip)} ${n1(118 * flip)}) rotate(${n1(-8 + flip * 176 + Math.sin(t * 6) * 4)}) scale(.8)`, cut([[-22, 6], [-60, 50], [-66, 110], [-30, 140], [30, 140], [64, 108], [58, 48], [22, 6]], '#a9662e', soft(-40, 90, 40, 60, '#5b2d10', .9) + line('M-20,60 l30,20 M14,56 l-18,30', 4, '#5b2d10'), 6) + cut([[-28, 8], [-42, -18], [0, -10], [42, -18], [28, 8]], '#bd7a3c', '', 6) + line('M-28,6 Q0,16 28,6', 8, '#e3bd57'));
  const kid = at(290, 1396, 1, hakuji({ ...BOY.empty, head: 4 + br }, { wide: 1, lx: q > S(6.9) && q < S(8.3) ? 13 : flip > .3 ? -10 : 2, ly: flip > .3 ? 9 : 0, brow: flip * 6, mouth: 'sad', blink: blinks(q, 30), sweat: 0, swing: 0, nobag: 1 }) + G('translate(-172 -344)', purse) + boyHand([-176, -330], -150));
  const nm = q >= S(5.95) && q < S(7.1) ? note(300, 400, -5, pop(q, S(5.95)), 'हाकुजी', '#c81d22', 104) + line('M300,476 q14,22 2,42 M302,518 l-16,-10 M302,518 l12,-14', 7) : '';
  return stage(b, { z: 1.02 + .07 * toF + .07 * toB, x: 60 * toF - 50 * toB, j: [c * 3, 0] }, at(760, 1344, 1, futon(0, 0, 1), 1, INKF) + dad + puff + G('translate(1000 1420)', castShadow(0, 2, 40, 8, .5) + G('rotate(84)', cut([[-19, 0], [-23, -34], [-13, -56], [13, -56], [23, -34], [19, 0]], '#cfd9c8', soft(-14, -20, 14, 26, '#4f5a4c', .7), 4)), INKF) + kid + moth, nm);
}
// 3a. the pickpocket
function s3a(f) {
  const q = step12(f), t = q / FPS, B = bgB(q), b = { sky: B.sky, far: B.far, mid: B.shops + B.counter, ground: B.ground, fore: B.fore }, g = easeIO(prog(q, S(9.9), S(10.25))), k = backOut(prog(q, S(10.6), S(10.85))), hit = q >= S(10.8);
  const px = lerp(646, 420, k), py = lerp(1010, 960, k), bag = G(`translate(${n1(px)} ${n1(py - Math.sin(Math.PI * clamp(k)) * 90)}) rotate(${n1(Math.sin(t * 9) * 6 - k * 14)}) scale(.62)`, moneyBag, INKF);
  const p = mixPose(mixPose(BOY.sneak, BOY.tip, .5 - .5 * Math.cos(t * 8)), BOY.grab, g), man = at(790 + (q - S(9.7)) * .5, 1392, 1.44, townsman({ robe: '#7a5aa0', rd: '#3c2858', obi: '#e0b65a', mood: hit ? 'fear' : 'calm', look: hit ? -7 : 6, hat: 1, tilt: hit ? -8 : 3, t }));
  const sp = k > 0 && k < 1.2 && q < S(11) ? G('translate(646 1000)', line('M-40,-30 l-22,-18 M0,-46 v-30 M40,-30 l22,-18 M-46,14 h-30 M46,14 h30', 8, '#fff3c0'), INKF) : '';
  return stage(b, { z: 1.03 + .05 * easeIO(prog(f, S(9.7), S(11))) }, man + at(300 - k * 26, 1396, 1, hakuji({ ...p, hr: [lerp(p.hr[0], 180, clamp(k)), lerp(p.hr[1], -400, clamp(k))] }, { wide: 1, lx: 12, ly: 0, brow: 2, mouth: k > .4 ? 'smile' : 'sad', blink: false, sweat: 0, swing: 0, nobag: 1 })) + bag + sp + marksUp(810, 560, hit ? pop(q, S(10.8)) : 0));
}
// 3b. caught, and marked
function s3b(f) {
  const q = step12(f), t = q / FPS, hit = S(11.67), M = [13.11, 13.36, 13.6].map(S), m = M.filter(a => q >= a - 1).length, sl = backOut(prog(q, hit - 4, hit + 3)), up = backOut(prog(q, S(12.35), S(12.8)));
  const pole = s => G(`translate(${540 + s * 420} 1330) rotate(${n1(s * lerp(8, -38, sl))})`, line('M0,60 V-860', 24) + line('M0,60 V-860', 15, '#b98a58') + line('M-4,40 V-840', 3, '#e0b985') + cut([[-16, -850], [0, -920, 'c'], [16, -850]], '#8b93a4', '', 5), INKF);
  const guard = (x, s, i) => at(x, 1370, 1.42, townsman({ robe: '#39466e', rd: '#1a2344', obi: '#c9ccd6', mood: 'mad', look: 7, tilt: 4 + Math.sin(t * 5 + i) * 2, t }), s);
  const p = mixPose(BOY.shock, BOY.hands, up), ring = M.map((a, i) => { const u = prog(q, a - 1, a + 9); return u > 0 && u < 1 ? [-1, 1].map(s => `<circle cx="${540 + s * 186}" cy="${800 - i * 26}" r="${n1(30 + u * 90)}" fill="none" stroke="#4f6bd6" stroke-width="${n1(12 * (1 - u))}"/>`).join('') : ''; }).join('');
  const lastM = M.filter(a => f >= a).pop() || 0, j = f < hit + 9 ? jolt(f, hit, 9, 14) : jolt(f, lastM, 6, 9);
  return stage(yard(q, {}), { z: 1.02 + .05 * easeOut(prog(f, hit, hit + 5)) + .07 * easeIO(prog(f, S(12.4), S(13))) + m * .02, y: -30 * easeIO(prog(f, S(12.4), S(13))), j }, pole(-1) + pole(1) + guard(176, 1, 0) + guard(904, -1, 2)
    + at(540, 1396, 1, hakuji(p, { wide: 1 + (1 - up) * .2, lx: up > .5 ? (m % 2 ? 9 : -9) : 0, ly: up > .5 ? -8 : 0, brow: 8, mouth: up > .6 ? 'sad' : 'gasp', sweat: up < .6 ? (q / 24) % 1 + .01 : 0, swing: 0, nobag: 1, marks: m, tears: q > S(13.85) ? t : 0, blink: blinks(q, 8) })) + ring);
}
// 3c. close on the forearm: three bands, one for each theft
function s3c(f) {
  const q = step12(f), t = q / FPS, M = [13.11, 13.36, 13.6].map(S), mk = M.map(a => backOut(prog(q, a - 2, a + 3))), last = M.filter(a => f >= a).pop() || 0, x = lerp(60, 130, easeOut(prog(q, S(12.95), S(13.2))));
  const rays = Array.from({ length: 18 }, (_, i) => { const a = i / 18 * 6.283 + q * .003; return `<path d="M520,900 L${n1(520 + Math.cos(a) * 1700)},${n1(900 + Math.sin(a) * 1700)} L${n1(520 + Math.cos(a + .17) * 1700)},${n1(900 + Math.sin(a + .17) * 1700)}Z" fill="#8f9cc4" opacity=".3"/>`; }).join('');
  const ang = -9 * Math.PI / 180, pt = u => [x + 1.5 * ((10 + 292 * u) * Math.cos(ang)), 1010 + 1.5 * ((10 + 292 * u) * Math.sin(ang))];
  const ink = M.map((a, i) => { const u = prog(q, a - 1, a + 12), [px, py] = pt([.36, .54, .72][i]); return u > 0 && u < 1 ? Array.from({ length: 12 }, (_, k) => { const g = k / 12 * 6.283 + i, d = 110 + u * (90 + rnd(k + i * 12) * 130); return `<circle cx="${n1(px + Math.cos(g) * d * .7)}" cy="${n1(py + Math.sin(g) * d)}" r="${n1((1 - u) * (8 + rnd(k) * 12))}" fill="#2b3a78"/>`; }).join('') + `<ellipse cx="${n1(px)}" cy="${n1(py)}" rx="${n1(60 + u * 130)}" ry="${n1(150 + u * 90)}" fill="none" stroke="#dfe6ff" stroke-width="${n1(14 * (1 - u))}"/>` : ''; }).join('');
  const [jx, jy] = jolt(f, last, 7, 16);
  return sky('hc', [[0, '#232a4c'], [.45, '#5f6c9c'], [1, '#1c2040']]) + rays + soft(520, 900, 640, 560, '#dfe4f6', .7) + G(`translate(${n1(jx)} ${n1(jy)})`, G('', bigArm(x, mk), INKA) + G('', ink, INKF));
}
// 4. the father leaves
function s4(f) {
  const q = step12(f), t = q / FPS, fall = S(15.55), d = prog(q, fall - 7, fall), sq = q >= fall ? 1 : 0, gone = easeIO(prog(q, S(16.8), S(18))), off = q >= S(17.45), st = 1 - prog(q, S(16.6), S(17));
  const rock = d > 0 && st > 0 ? G(`translate(520 ${n1(lerp(-200, 640, easeIn(d)) + (sq ? Math.sin(t * 9) * 3 : 0))})`, cut([[-200, 60], [-216, -30], [-150, -120], [-30, -150], [110, -132], [204, -50], [210, 50], [120, 96], [-90, 100]], '#8b8794', soft(-150, 50, 140, 110, '#3f3c52', .95) + soft(40, -110, 120, 50, '#d9d8e4', .9) + line('M-120,-60 l40,30 l-10,40 M110,-80 l-20,40 l36,26', 5, '#4d4a60'), 7) + `<text y="26" text-anchor="middle" font-family="Baloo" font-size="120" fill="#2b2434">बोझ</text>`, `filter="url(#ink)" opacity="${n1(st)}"`) : '';
  const dust = sq && q < fall + 12 ? [-1, 1].map(s => soft(520 + s * (160 + (q - fall) * 14), 760, 90, 40, '#d9d4e8', .7 * (1 - (q - fall) / 12))).join('') : '';
  const dad = o => father({ lower: 'sit', hip: [0, -104 + sq * st * 12], lean: 3 + sq * st * 6, tilt: 10 + sq * st * 6 - gone * 14, eyes: gone > .2 ? 'blink' : blinks(q, 20) ? 'blink' : 'tired', mouth: gone > .3 ? 'smile' : 'sad', ly: 4, hl: [-52, -96], hr: [56, -96], armsFront: 1, noshadow: 1, ...o });
  const letter = G('translate(800 1610) rotate(-8) scale(1.2)', castShadow(0, 20, 110, 14, .5) + cut([[-86, 8, 'c'], [-60, -40, 'c'], [84, -36, 'c'], [66, 16, 'c']], '#f6efdc', line('M-52,-22 l96,4 M-58,-10 l104,4 M-64,0 l80,4', 3.4, '#7b6a55'), 4.5), INKF);
  const B = room(q, { night: 1, wx: 690 }); let sparks = ''; if (gone > 0) for (let i = 0; i < 18; i++) { const u = (rnd(i) + (q - S(16.8)) / 50) % 1; sparks += `<circle cx="${n1(520 + (rnd(i + 20) - .5) * 360 + Math.sin(u * 8 + i) * 20)}" cy="${n1(1240 - u * 800)}" r="${n1(4 + rnd(i) * 6)}" fill="#fff6d0" opacity="${n1(gone * (1 - u))}"/>`; }
  return stage(B, { z: 1.03 + .05 * prog(f, S(14.4), S(16.7)) + .04 * easeIO(prog(f, S(16.7), S(18.3))), y: -20 * gone, j: jolt(f, fall, 10, 20) },
    at(540, 1348, 1.04, futon(0, 0, 1), 1, INKF) + (gone > 0 ? soft(520, 1000 - gone * 180, 300, 420, '#fff3c8', .8 * gone * (1 - prog(q, S(17.8), S(18.4)) * .6)) : '')
    + G(`translate(0 ${n1(-gone * 210)})`, at(520, 1340, 1.1, dad({})), `opacity="${(1 - gone * .94).toFixed(3)}"`) + at(540, 1346, 1.06, blanket([[-214, -110 + gone * 52], [-120, -136 + gone * 70], [0, -128 + gone * 66], [130, -138 + gone * 72], [226, -106 + gone * 50], [300, -40], [318, 4, 'c'], [0, 16], [-286, 4, 'c'], [-270, -50]], '#6f6a92', '#3c3862'), 1, INKF)
    + rock + dust + candle(170, 1400, 1.25, off ? 0 : 1, q) + letter + sparks, veil('#0b0a24', .1 + (off ? .2 * prog(f, S(17.45), S(17.7)) : 0)));
}
// 5. the letter
const baloo = (t, s) => { _cv.font = `${s}px Baloo`; return _cv.measureText(t).width; };
function s5(f) {
  const q = step12(f), t = q / FPS, k = backOut(prog(q, S(18.66), S(19.0))), L = [[['बेटा,', 20.16]], [['सही', 20.82], ['रास्ते', 21.18]], [['पर', 21.55], ['जीना।', 21.75]]].flatMap((row, i) => { const sz = 104, g = 30, ws = row.map(w => baloo(w[0], sz)), tot = ws.reduce((a, b) => a + b + g, -g); let x = 540 - tot / 2; return row.map((w, k) => { const r = [w[0], w[1], x + ws[k] / 2, 250 + i * 122, sz]; x += ws[k] + g; return r; }); });
  const big = k > 0 ? G(`translate(540 ${n1(326 + (1 - k) * 520)}) rotate(${n1(-2 + Math.sin(t * 2) * .6)}) scale(${n1(Math.max(.02, k) * 100) / 100})`, cut(stripPath(760, 430, 33, 7), '#f4e8c8', soft(-380, 190, 240, 130, '#c9a86a', .7) + soft(380, -190, 240, 130, '#c9a86a', .6), 0) + line('M-370,-58 H370 M-370,64 H370 M-370,186 H370', 3, '#c4ab7c') + G('translate(-540 -322)', L.map(([w, a, x, y, s]) => { const u = prog(q, S(a) - 1, S(a) + 5); return u > 0 ? `<text x="${x}" y="${y}" text-anchor="middle" font-family="Baloo" font-size="${s}" fill="${w === 'सही' || w === 'रास्ते' ? '#c81d22' : '#2e2018'}" opacity="${n1(u)}">${w}</text>` : ''; }).join('')) + [[300, 130], [-250, 140]].map(([x, y]) => soft(x, y, 40, 26, '#a9b4b0', .7)).join(''), 'filter="url(#strip)"') : '';
  const paper = cut([[-58, -44, 'c'], [60, -48, 'c'], [64, 44, 'c'], [-56, 48, 'c']], '#f6efdc', line('M-40,-24 h80 M-40,-6 h84 M-40,12 h60', 4, '#7b6a55'), 4.5), sob = Math.max(0, Math.sin(t * 9)) * 4;
  return stage(graveHill(q, { rain: 1 }), { z: 1.02 + .06 * easeIO(prog(f, S(18.5), S(22.2))) }, at(330, 1400 + sob, .9, hakuji({ ...BOY.letter, head: 9 + Math.sin(t * 9) * 2 }, { wide: 1, lx: 4, ly: 10, brow: 8, mouth: 'sad', sweat: 0, swing: 0, nobag: 1, prop: paper, marks: 3, tears: t, blink: blinks(q, 50) })), big);
}
// 6. Master Keizo and Koyuki
function s6(f) {
  const q = step12(f), t = q / FPS, inn = easeIO(prog(q, S(23.1), S(24.1))), tap = backOut(prog(q, S(24.2), S(24.5))), pan = easeIO(prog(f, S(25.1), S(26.2))), go = easeIO(prog(q, S(25.15), S(26.3))), mv = go > 0 && go < 1, lift = easeIO(prog(q, S(24.5), S(24.9)));
  const hx = lerp(390, 930, go), kx = lerp(1180, 690, inn), c = Math.max(pulse(q, S(25.45), 8), pulse(q, S(25.75), 8)), see = q > S(26.3);
  const hak = at(hx, 1396, 1, teen({ robe: '#7e97a4', rd: '#3e5563', lc: '#5f7482', ld: '#34464f', under: '#d5dfe0', trim: '#b9cad0', hurt: 1, obi: '#86402f', lean: lerp(13, 1, lift), tilt: lerp(12, 0, lift), hip: [0, lerp(-376, -400, lift)], mouth: lift > .5 ? (see ? 'open' : 'sad') : 'sad', ly: lerp(9, 1, lift), lx: see ? 11 : lift > .5 ? 8 : 0, brow: lift * 4, blink: blinks(q, 14), ...(mv ? walk(q * .42, 60) : {}) }));
  const kz = at(kx, 1390, 1, keizo({ hr: [lerp(150, 226, tap), lerp(-380, -566, tap)], dr: tap > .3 ? -1 : 1, kr: 'open', hl: q > S(25.1) ? [-250, -480] : undefined, dl: q > S(25.1) ? -1 : 1, kl: q > S(25.1) ? 'open' : 'fist', tilt: Math.sin(t * 6) * 3, ...(inn > 0 && inn < 1 ? walk(q * .42, 60) : {}) }), -1);
  const ko = at(1320, 1236, .9, koyuki({ lower: 'sit', hip: [0, -112], eyes: c > .2 || (!see && q > S(25.2)) ? 'blink' : blinks(q, 40) ? 'blink' : 'flower', mouth: c > .2 ? 'cough' : see ? 'smile' : 'sad', lx: 6, lean: c * 8, tilt: c * 8 + Math.sin(t * 2) * 2, hl: [-40, -160], hr: see ? [70, -230] : [24, -330], armsFront: 1 }), -1);
  const b = dojo(q, {});
  return stage(b, { z: 1.03 + .03 * pan, x: 500 * pan, flat: 1, j: jolt(f, S(24.42), 5, 6) }, ko + (c > .2 ? G('translate(1150 820)', line('M0,0 l-46,-20 M-6,26 l-52,4 M0,52 l-44,26', 7), INKF) : '') + (go > 0 ? kz + hak : hak + kz) + marksUp(hx, 560, see ? pop(q, S(26.3)) * (1 - prog(q, S(27), S(27.3))) : 0), petals(q, 16, 3, '#f8b9ca', '#ffe3ea'));
}
// 7. the same hands
const bigArm = (x, mk, rot = -9) => {
  const sk = B.sk;
  return G(`translate(${n1(x)} 1010) rotate(${rot}) scale(1.5)`, cut([[-260, -190], [-60, -170], [30, -130, 'c'], [20, 110, 'c'], [-80, 160], [-260, 190]], B.k, soft(-100, 130, 200, 90, B.kd, .95) + line('M10,-126 Q34,0 2,106', 10, '#b9cad0') + line('M-160,-60 q60,30 130,10', 5, B.kd), 5) + limb([10, -6], [300, 20], [[0, 76, 72], [.4, 72, 66], [1, 54, 54]], sk, L => soft(L * .5, 46, L * .7, 46, B.sh, .95) + [.36, .54, .72].map((u, i) => mk === 1 || mk[i] > 0 ? line(`M${n1(L * u)},-90 Q${n1(L * u + 26)},0 ${n1(L * u)},90`, 24 * (mk === 1 ? 1 : 1 + (1 - Math.min(1, mk[i])) * 1.5), '#2b3a78') : '').join(''), 5)
    + cut([[286, -40], [340, -84], [430, -92], [500, -60], [520, -6], [506, 54], [440, 84], [350, 82], [290, 56]], sk, soft(330, 60, 100, 60, B.sh, .9), 5) + [[-62, 470], [-26, 492], [12, 492], [48, 470]].map(([y, xx]) => cut([[xx - 90, y - 17], [xx - 10, y - 19], [xx + 18, y], [xx - 10, y + 19], [xx - 90, y + 17]], sk, soft(xx - 30, y + 16, 60, 12, B.sh, .9), 4.5)).join('') + cut([[330, -60], [380, -120], [440, -128], [452, -100], [410, -74]], sk, '', 4.5));
};
function s7a(f) {
  const q = step12(f), t = q / FPS, k = backOut(prog(q, S(28.3), S(28.6))), x = lerp(-60, 120, easeOut(prog(q, S(27.7), S(28.25)))) - k * 90;
  const rays = Array.from({ length: 16 }, (_, i) => { const a = i / 16 * 6.283 + q * .003; return `<path d="M560,860 L${n1(560 + Math.cos(a) * 1700)},${n1(860 + Math.sin(a) * 1700)} L${n1(560 + Math.cos(a + .2) * 1700)},${n1(860 + Math.sin(a + .2) * 1700)}Z" fill="#d9a45e" opacity=".35"/>`; }).join('');
  const arm = bigArm(x, 1);
  const bag = G(`translate(${n1(x + 790)} ${n1(905 + Math.sin(t * 7) * 6)}) rotate(${n1(Math.sin(t * 7) * 5 - k * 8)}) scale(2.7)`, moneyBag);
  let coins = ''; if (k > 0) for (let i = 0; i < 8; i++) { const u = (q - S(28.35)) / 30; coins += G(`translate(${n1(700 + (i - 3) * 110 * u + i * 8)} ${n1(780 - 700 * u * (.6 + rnd(i) * .6) + 1500 * u * u)}) rotate(${i * 50 + q * 15}) scale(1.5)`, `<circle r="20" fill="#f2c548" stroke="${INK}" stroke-width="4"/><rect x="-6" y="-6" width="12" height="12" fill="#7d4a16" stroke="${INK}" stroke-width="3"/>`); }
  return sky('hb', [[0, '#5a2f22'], [.45, '#b8743c'], [1, '#4a2418']]) + rays + soft(560, 860, 620, 560, '#ffd58a', .75) + G('', G(`translate(0 ${n1(-k * 20)})`, bag + arm), INKA) + G('', coins, INKF);
}
function s7b(f) {
  const q = step12(f), t = q / FPS, put = easeIO(prog(q, S(29.5), S(29.95))), up = q > S(30.2), b = room(q, { cozy: 1, night: 1, wx: 720 });
  const hk = at(590, 1258, 1.06, teen({ lower: 'sit', hip: [0, -112], lean: -7, tilt: -6 + Math.sin(t * 2.4) * 2, mouth: 'smile', lx: -9, ly: 9, blink: blinks(q, 20), hl: [lerp(-60, -142, put), lerp(-230, -66, put)], dl: -1, hr: [70, -130], propL: q < S(29.95) ? cut([[-40, 0], [-34, 34], [0, 46], [36, 32], [40, -4], [0, -12]], '#f4f6f6', soft(-20, 30, 30, 16, '#a9bcc8', .9), 4) : '', armsFront: 1, noshadow: 1 }));
  const ky = G('translate(398 1300) rotate(-82) scale(.66)', koyukiFace({ eyes: up ? 'flower' : 'blink', mouth: 'smile', lx: 8, ly: -6 }) + (put > .95 ? cut([[-92, -128], [-20, -142], [70, -134], [96, -92], [84, -62], [0, -70], [-88, -60]], '#f4f6f6', soft(-60, -70, 70, 24, '#a9bcc8', .9) + line('M-70,-100 q60,-14 140,0', 4, '#a9bcc8'), 5) : ''), INKF);
  return stage(b, { z: 1.04 + .05 * prog(f, S(29.2), S(31)), x: -10 }, lampGlow(950, 1050, 330, '#ffb84e', .6) + hk + at(640, 1366, 1.06, futon(0, 0, 1), 1, INKF) + ky + at(740, 1362, 1.02, blanket([[-226, -44], [-214, -96], [-120, -126], [20, -132], [180, -120], [280, -84], [312, -8, 'c'], [40, 20], [-230, 8, 'c']], '#e58fa8', '#a04f70') + flowers('#fff1f4', '#f4c34e', [[-110, -70, 1.3], [0, -40, 1.3], [90, -86, 1.3], [200, -40, 1.3], [-30, -98, 1]])(0, 0), 1, INKF)
    + G('translate(950 1230)', box(-52, -210, 104, 190, '#ffe3a0', soft(0, -110, 60, 90, '#fff8dc', 1) + line('M-17,-210 v190 M17,-210 v190 M-52,-116 h104', 4, '#6d3f22'), 5) + box(-60, -222, 120, 16, '#6d3f22', '', 4) + box(-60, -26, 120, 18, '#6d3f22', '', 4) + line('M-50,-8 v22 M50,-8 v22', 9), INKF)
    + G('translate(176 1436)', castShadow(0, 4, 110, 14, .5) + cut([[-96, -50], [-80, 0], [80, 0], [96, -50], [0, -38]], '#a9713f', soft(-60, -10, 70, 30, '#553016', .9), 5) + cut([[-96, -50], [0, -66], [96, -50], [0, -36]], '#a9d6ea', line(`M-40,-50 q20,${n1(-6 + Math.sin(t * 5) * 3)} 40,0`, 3.4, '#ffffff'), 4.5), INKF)
    + (up ? [0, 1, 2].map(i => { const u = ((q - S(30.2)) / 34 + i * .3) % 1; return G(`translate(${n1(330 - i * 40 + Math.sin(u * 7 + i) * 16)} ${n1(1080 - u * 260)}) scale(${n1(.7 + i * .15)})`, heart, `opacity="${n1(1 - u)}"`); }).join('') : ''));
}
const heart = cut('M0,26 C-46,-8 -34,-44 -12,-40 C-4,-38 0,-30 0,-24 C0,-30 4,-38 12,-40 C34,-44 46,-8 0,26Z', '#e8405c', soft(-12, -18, 12, 12, '#ffb3c0', .9), 4.5);
// 8. fireworks and a promise
const FW = [[31.2, 300, 380, 230, '#ff8aa8', '#ffd774'], [31.55, 800, 320, 260, '#8ad8ff', '#ffffff'], [31.95, 540, 480, 200, '#ffd774', '#ff9a5a'], [32.7, 210, 560, 180, '#b79aff', '#ffd1f0'], [33.1, 860, 600, 190, '#7ef0c0', '#fff3b0'], [33.5, 480, 270, 240, '#ff8aa8', '#ffffff'], [34.3, 820, 300, 250, '#ffd774', '#ff7a5a'], [34.62, 260, 330, 270, '#8ad8ff', '#ffb3e0'], [34.95, 560, 420, 290, '#ff9ab8', '#fff0a8'], [35.3, 880, 540, 200, '#b79aff', '#ffffff']];
function s8(f) {
  const q = step12(f), t = q / FPS, fw = FW.map(([a, x, y, r, c, d]) => [x, y, r, prog(f, S(a), S(a) + 44), c, d]), j = backOut(prog(q, S(31.5), S(31.85))), say = q >= S(32.4) && q < S(33.2) || q >= S(33.5) && q < S(35.3), talk = say && Math.floor(q / 5) % 2, br = Math.sin(t * 3) * 3, cry = q > S(34.5);
  const hx = 356, kx = 728, mid = 546, hak = at(hx, 1396, 1.02, teen({ robe: '#3d5f92', rd: '#1c2f56', lc: '#3d5f92', ld: '#1c2f56', lower: 'kimono', obi: '#d9c38a', under: '#f2ede2', trim: '#8fb0dc', mouth: talk ? 'open' : 'smile', lx: 11, ly: 2, tilt: 3, blink: blinks(q, 66), hr: [lerp(110, (mid - hx) / 1.02, j), lerp(-360, -430 + br, j)], hl: [lerp(-112, 120, j), lerp(-360, -390 + br, j)], dl: 1, dr: 1, armsFront: 1 }));
  const ko = at(kx, 1396, .98, koyuki({ eyes: cry ? 'happy' : blinks(q, 30) ? 'blink' : 'flower', mouth: 'smile', tears: cry, lx: 9, ly: -4, tilt: -4, hr: [lerp(60, (kx - mid) / .98, j), lerp(-380, -442 - br, j)], hl: [lerp(-60, 110, j), lerp(-380, -400 - br, j)], dr: 1, drape: 74, armsFront: 1 }), -1);
  let hs = ''; for (let i = 0; i < 6; i++) { const u = (q - S(31.9)) / 60 - i * .34; if (u > 0 && u < 1) hs += G(`translate(${n1(546 + Math.sin(u * 6 + i * 2) * 60)} ${n1(900 - u * 420)}) scale(${n1(1 + .2 * i % 1)})`, heart, `opacity="${n1(Math.min(1, 2 - u * 2))}"`); }
  const glow = fw.reduce((a, x) => a + (x[3] > 0 && x[3] < .4 ? 1 - x[3] / .4 : 0), 0);
  return stage(river(q, fw), { z: 1.02 + .08 * easeIO(prog(f, S(33.2), S(35.4))), y: -30 * easeIO(prog(f, S(33.2), S(35.4))) }, ko + hak + hs, soft(540, 500, 900, 900, '#ffd0a8', Math.min(.3, glow * .2)));
}
// 9a. telling his father
function s9a(f) {
  const q = step12(f), t = q / FPS, bow = easeIO(prog(q, S(36.3), S(36.7))) * (1 - .6 * easeIO(prog(q, S(37), S(37.3)))), inn = easeOut(prog(q, S(35.5), S(36.2)));
  return stage(graveHill(q, { incense: 1 }), { z: 1.03 + .05 * prog(f, S(35.5), S(37.4)) }, at(lerp(150, 360, inn), 1400, 1, teen({ robe: '#3d5f92', rd: '#1c2f56', lc: '#3d5f92', ld: '#1c2f56', lower: 'kimono', obi: '#d9c38a', under: '#f2ede2', trim: '#8fb0dc', lean: bow * 9, tilt: bow * 9, mouth: 'smile', lx: 10, ly: 4, blink: bow > .5 || blinks(q, 0), hl: [lerp(-100, 66, bow), lerp(-360, -470, bow)], hr: [lerp(110, 92, bow), lerp(-360, -470, bow)], armsFront: 1, ...(inn < 1 ? walk(q * .42, 50) : {}) })), petals(q, 8, 40, '#e8913c', '#ffd27a', 4));
}
// 9b. he comes back too late
function s9b(f) {
  const q = step12(f), t = q / FPS, inn = easeOut(prog(q, S(37.4), S(38.2))), sh = backOut(prog(q, S(38.5), S(38.8))), u = easeIO(prog(q, S(38.9), S(39.85))), X = 420, gh = (x, s, c, fl) => G(`translate(0 ${n1(-u * 190)})`, soft(X + x, 1020, 190, 380, '#cfe4ff', .5 * (1 - u)) + at(X + x, 1330, s, c, fl), `opacity="${(.9 * (1 - u)).toFixed(3)}"`);
  const pf = prog(q, S(39.0), S(39.25)), pinn = G(`translate(${X + 560} ${n1(lerp(700, 1414, easeIn(pf)))}) rotate(${n1(pf * 260)})`, pinFlake(0, 0, 1.1) + line('M0,28 V74', 7, '#e8c65a') + line('M0,28 V74', 2), INKF);
  return stage(dojo(q, { mood: 'dusk' }), { z: 1.03 + .09 * easeIO(prog(f, S(38.4), S(39.7))), x: X, flat: 1, j: jolt(f, S(38.55), 6, 8) },
    (q > S(37.9) ? G('', gh(620, .9, keizo({ tilt: -4 }), -1) + gh(850, .88, koyuki({ hl: [-40, -360], hr: [50, -364], eyes: 'blink' }), -1), `opacity="${n1(prog(q, S(37.9), S(38.4)))}"`) : '') + (pf > 0 ? pinn : '')
    + at(X + lerp(-160, 300, inn), 1400, 1.02, teen({ robe: '#3d5f92', rd: '#1c2f56', lc: '#3d5f92', ld: '#1c2f56', lower: 'kimono', obi: '#d9c38a', under: '#f2ede2', trim: '#8fb0dc', wide: .94 + sh * .22, mouth: sh > .2 ? 'gasp' : 'smile', brow: sh * 12, lx: 10, ly: 0, lean: -sh * 5, tears: q > S(39.1) ? t : 0, hl: [-120, -370 - sh * 40], hr: [lerp(112, 216, clamp(u * 1.6)), lerp(-370, -540, clamp(u * 1.6))], kr: 'open', dr: 1, ...(inn < 1 ? walk(q * .46, 64) : {}) })),
    veil('#0d1038', .12 + .14 * u));
}
// 10. poison
function rivalFace(st) {
  const h = '#2b2420', sk = '#dcae80', sh = '#9a663c';
  return cut([[-30, -170], [-46, -230], [-8, -262], [36, -236], [34, -170]], h, '', 6) + cut([[-146, 40], [-156, -60], [-120, -146], [-50, -186], [40, -186], [110, -140], [136, -50], [130, 30]], h, '', 6) + ear(sk, sh) + faceBase(sk, sh, '#c9603f', .4) + eyes('tired', { ...st, sk, sh, lid: 6 }) + brows(h, 20, -28, 13) + nose + MOUTH.smirk + line([[-26, 150], [14, 164], [56, 146]], 8, h) + line('M12,166 V192', 10, h)
    + cut([[-146, -40, 'c'], [-148, -92, 'c'], [0, -122], [132, -94, 'c'], [132, -46, 'c'], [0, -76]], '#efe7d8', soft(-120, -60, 60, 30, '#a99c88', .9), 5) + cut([[-140, -84], [-110, -150], [-40, -186], [40, -186], [104, -146], [130, -90], [0, -120]], h, soft(0, -160, 90, 20, '#6e5f57', .9), 5) + line([[96, 62], [70, 104]], 5, '#a8503c');
}
function s10(f) {
  const q = step12(f), t = q / FPS, tip = easeIO(prog(q, S(41.0), S(41.35))), fx = prog(q, S(41.5), S(42)), wx = 360, P = '#9a3fd0';
  const well = G(`translate(${wx} 1400)`, castShadow(0, 6, 260, 30, .6) + box(-196, -640, 26, 440, '#6a4a5c', soft(-194, -400, 12, 220, '#2a1a30', .9), 5) + box(170, -640, 26, 440, '#6a4a5c', soft(172, -400, 12, 220, '#2a1a30', .9), 5) + box(-196, -560, 392, 24, '#5a3c50', '', 5) + roof(-196, 196, -630, 90, '#4a5080', '#20244e') + line('M-30,-536 V-300 M30,-536 V-470', 6, '#c9a86a') + cut([[-64, -310], [-52, -236], [-8, -236], [4, -310]], '#8a5a48', line('M-62,-290 H2', 5, '#3a2030'), 5)
    + `<ellipse cx="0" cy="-220" rx="206" ry="46" fill="#1a1236" stroke="${INK}" stroke-width="6"/>` + (fx > 0 ? soft(0, -222, 190, 40, P, fx) + Array.from({ length: 7 }, (_, i) => { const u = (t * 1.3 + rnd(i)) % 1; return `<circle cx="${n1((rnd(i + 5) - .5) * 300)}" cy="${n1(-222 - u * 50)}" r="${n1(7 + u * 13)}" fill="#c680ee" stroke="${INK}" stroke-width="3" opacity="${n1(fx * (1 - u * .5))}"/>`; }).join('') : '')
    + cut([[-210, -220], [-204, -20], [-150, 8], [0, 16], [150, 8], [204, -20], [210, -220], [120, -184], [0, -176], [-120, -184]], '#7f86b0', soft(-180, -80, 110, 160, '#2b2f5c', .95) + soft(60, -120, 110, 60, '#b9c0e4', .7) + line('M-206,-130 Q0,-90 206,-130 M-206,-56 Q0,-16 206,-56 M-120,-180 V-112 M0,-172 V-100 M120,-182 V-112 M-60,-100 V-30 M70,-102 V-32 M-150,-112 V-44 M150,-116 V-46', 4.5, '#2b2f5c'), 6), INKF);
  const skull = fx > 0 ? G(`translate(${wx + Math.sin(t * 3) * 10} ${n1(1010 - fx * 300 - Math.sin(t * 2.4) * 10)}) scale(${n1(.4 + fx * 1.1)})`, soft(0, 0, 190, 190, P, .65) + cut([[-70, 20], [-84, -40], [-50, -92], [0, -106], [50, -92], [84, -40], [70, 20], [40, 34], [38, 70, 'c'], [-38, 70, 'c'], [-40, 34]], '#e9d4f6', soft(-60, 0, 50, 70, '#a070c8', .9), 6) + cut([[-50, -16], [-34, -42], [-12, -26], [-16, 2], [-40, 6]], '#3a1450', '', 4) + cut([[50, -16], [34, -42], [12, -26], [16, 2], [40, 6]], '#3a1450', '', 4) + cut([[0, 8, 'c'], [-10, 26], [10, 26]], '#3a1450', '', 3) + line('M-18,44 V68 M0,46 V70 M18,44 V68', 5), `filter="url(#ink)" opacity="${n1(fx * .95)}"`) : '';
  const vx = 790, hxy = [wx + 110, 905], stream = tip > .7 && q < S(42.5) ? line([[hxy[0] - 46, hxy[1] + 6], [hxy[0] - 70, hxy[1] + 90], [hxy[0] - 74, 1180]], 20) + line([[hxy[0] - 46, hxy[1] + 6], [hxy[0] - 70, hxy[1] + 90], [hxy[0] - 74, 1180]], 12, '#b45ae6') : '';
  const vial = G(`rotate(${n1(-(-30 + tip * 130) - 20)}) scale(2)`, cut([[-16, 24], [-22, -10], [-9, -34], [-9, -56], [9, -56], [9, -34], [22, -10], [16, 24]], '#d9c8ee', soft(0, 8, 24, 26, P, 1), 4) + box(-12, -66, 24, 12, '#8a5a38', '', 3.4));
  const bad = at(vx, 1396, 1.04, person({ face: rivalFace({ lx: 8, ly: 8 }), robe: '#5b3a5e', rd: '#28162e', lc: '#33304e', ld: '#14122a', lower: 'hakama', obi: '#c9b68a', under: '#d9cfe0', sk: '#dcae80', sh: '#9a663c', w: 1.1, hs: .68, hip: [0, -400], ua: 150, fa: 146, trim: '#c9b68a', lean: 5, tilt: 4 + Math.sin(t * 8) * 2, hr: [(vx - hxy[0]) / 1.04, (hxy[1] - 1396) / 1.04], dr: 1, propR: vial }), -1);
  return stage(yard(q, { night: 1 }), { z: 1.03 + .06 * prog(f, S(39.8), S(42.6)), x: -20 * tip }, well + bad + G('', stream, INKF) + skull, veil('#2a0a4a', .1 + .12 * fx));
}
// 11a. sixty-seven
function s11a(f) {
  const q = step12(f), t = q / FPS, n = Math.round(lerp(1, 67, easeOut(prog(q, S(43.0), S(43.75))))), hit = S(43.75), br = Math.sin(t * 11) * 4, p = pop(q, S(42.95)), bump = f >= hit && f < hit + 6 ? 1.18 - (f - hit) * .03 : 1;
  const hak = at(540, 1400, 1.05, teen({ robe: '#3d5f92', rd: '#16203e', lc: '#33507c', ld: '#101c38', lower: 'hakama', obi: '#d9c38a', under: '#f2ede2', trim: '#8fb0dc', hip: [0, -362], mouth: 'rage', wide: 1, lx: 0, ly: 0, brow: -12, tears: t, lean: br * .3, tilt: br * .5, fl: [-130, 0], fr: [136, 0], hl: [-176, -330 + br], hr: [176, -330 - br], hurt: 1 }));
  const num = p > 0 ? G(`translate(540 340) rotate(-3) scale(${n1(p * bump * 100) / 100})`, `<path d="${stripPath(430, 260, 51, 8)}" fill="#f6f2ec"/><text y="84" text-anchor="middle" font-family="Anton" font-size="230" fill="#d3161c">${n}</text>`, 'filter="url(#strip)"') : '';
  let dust = ''; for (let i = 0; i < 20; i++) { const u = (rnd(i) + q / 70) % 1; dust += `<circle cx="${n1(rnd(i + 9) * 1080 + Math.sin(u * 9 + i) * 24)}" cy="${n1(1500 - u * 1300)}" r="${n1(3 + rnd(i + 3) * 5)}" fill="#ffd27a" opacity="${n1(.9 * (1 - u))}"/>`; }
  return stage(redField(q), { z: 1.03 + .09 * easeOut(prog(f, S(42.7), S(43.8))), j: jolt(f, hit, 10, 18) }, soft(540, 900, 330, 560, '#ffcf7a', .45) + hak, dust + num);
}
// 11b. Muzan
function s11b(f) {
  const q = step12(f), t = q / FPS, go = easeIO(prog(q, S(44.85), S(45.45))), FL = S(46.1), a = q >= FL, touch = prog(q, S(45.5), S(46.05)), s = backOut(prog(q, FL + 5, FL + 13));
  const mx = lerp(120, 300, go), hx = 676, mz = at(mx, 1396, 1.04, muzan({ hr: a ? [150, -360] : [lerp(130, (hx - 52 - mx) / 1.04, easeIO(prog(q, S(45.2), S(45.6)))), lerp(-380, -736, easeIO(prog(q, S(45.2), S(45.6))))], dr: 1, kr: 'open', mouth: 'smirk', lx: 8, tilt: Math.sin(t * 2) * 2, drape: 70, blink: false }));
  const who = a ? at(700, 1396, 1, akaza(mixPose(AKAZA.wind, AKAZA.stand, s), { look: -2, mouth: s > .5 ? 'grin' : 'roar', blink: q < FL + 4 }), 1)
    : at(hx, 1396, 1, teen({ robe: '#3d5f92', rd: '#16203e', lc: '#33507c', ld: '#101c38', obi: '#d9c38a', under: '#f2ede2', trim: '#8fb0dc', mouth: 'sad', lx: 4, ly: 4, lean: 4, tilt: 4 + touch * Math.sin(t * 30) * 3, blink: q < S(45.2), hurt: 1 }), -1);
  const g = touch > 0 && !a ? soft(hx - 50, 640, 160 + touch * 160, 160 + touch * 160, '#ff3b5c', .85 * touch) + soft(hx - 50, 640, 70, 70, '#fff', touch) : '', fl = f >= FL - 2 && f < FL + 9 ? 1 - Math.abs(f - FL) / 9 : 0;
  const rings = a ? [0, 6].map(d => { const u = prog(f, FL + d, FL + d + 22); return u > 0 && u < 1 ? `<ellipse cx="700" cy="1390" rx="${n1(120 + u * 560)}" ry="${n1(30 + u * 130)}" fill="none" stroke="#7fd4ff" stroke-width="${n1(18 * (1 - u))}"/>` : ''; }).join('') + G(`translate(700 1388) scale(.72 .2) rotate(${n1(q * .8)})`, line(flake(560), 30, '#58b9ff', 'opacity=".5" filter="url(#b12)"') + line(flake(560), 12, '#e9fbff')) : '';
  return stage(redField(q), { z: 1.04 + .05 * prog(f, S(44.7), S(46)) + .05 * easeOut(prog(f, FL, FL + 6)), j: jolt(f, FL, 12, 22) }, veil('#1a0630', .46) + soft(mx, 900, 330, 560, '#a02040', .5) + rings + (a ? mz + who : who + mz) + g, '', veil('#fff', fl * .95));
}
// 12. he forgets, but never hurts a woman
function s12(f) {
  const q = step12(f), t = q / FPS, B = bgA(q), b = { sky: B.sky, far: B.far, mid: B.mid, ground: B.ground, fore: B.fore }, burn = prog(q, S(47.85), S(48.65)), w = easeIO(prog(q, S(49.3), S(49.6))) * (1 - easeIO(prog(q, S(50.4), S(50.7)))), turn = easeIO(prog(q, S(50.5), S(50.8))), inn = backOut(prog(q, S(48.72), S(49.05)));
  const card = (x, y, r, face, i) => { const u = clamp(burn * 1.35 - i * .14), h = 300 * (1 - u), e = Array.from({ length: 13 }, (_, k) => [-130 + k * 260 / 12, -150 + h + (rnd(k + i * 20 + Math.floor(q / 5)) - .5) * 26]); return u >= 1 ? '' : G(`translate(${x} ${y}) rotate(${n1(r + Math.sin(t * 2 + i) * 2)})`, `<clipPath id="bc${i}"><path d="M-140,-170 H140 V${n1(e[12][1])} ${e.slice().reverse().map(p => 'L' + p.map(n1).join(',')).join(' ')} L-140,${n1(e[0][1])}Z"/></clipPath><g clip-path="url(#bc${i})"><path d="${stripPath(248, 300, 60 + i * 7, 4)}" fill="#f6efdc"/>` + box(-102, -130, 204, 210, ['#c9b48a', '#a9cfa0', '#f3c3d0'][i], soft(0, -20, 130, 120, '#fff8e0', .8) + G('translate(0 -14) scale(.5)', face), 4) + `</g>` + (u > 0 ? line(e.map((p, k) => (k ? 'L' : 'M') + p.map(n1).join(',')).join(' '), 16, '#ff8a2e') + line(e.map((p, k) => (k ? 'L' : 'M') + p.map(n1).join(',')).join(' '), 7, '#ffe79a') : ''), 'filter="url(#strip)"'); };
  let ash = ''; if (burn > 0) for (let i = 0; i < 26; i++) { const u = (q - S(47.9)) / 40 - rnd(i) * .7; if (u > 0 && u < 1) ash += `<circle cx="${n1(120 + rnd(i + 30) * 840 + Math.sin(u * 8 + i) * 30)}" cy="${n1(470 - u * 380)}" r="${n1(3 + rnd(i) * 6)}" fill="${i % 3 ? '#ffb04e' : '#3a3036'}" opacity="${n1(1 - u)}"/>`; }
  const ak = at(lerp(540, 330, inn) - 90 * turn, 1396, .93, akaza(mixPose(AKAZA.stand, AKAZA.wind, w), { look: turn > .5 ? 6 : burn > 0 && burn < 1 ? 0 : 6, mouth: w > .5 ? 'roar' : turn > .5 || burn > .2 && inn < .5 ? 'sad' : 'grin', blink: turn > 0 || blinks(q, 44) }), turn > .5 ? -1 : 1);
  const wm = inn > 0 ? at(lerp(1300, 800, inn), 1386, .98, woman({ tilt: -5 + Math.sin(t * 38) * 1.6 * (1 - turn), lx: 8, pr: turn > .5 ? 12 : 7, wide: 1.08, mouth: turn > .6 ? 'flat' : 'gasp', hl: [-44, -520], hr: [52, -524], dl: 1, dr: -1, armsFront: 1, brow: -20 }), -1) : '';
  return stage(b, { z: 1.03 + .05 * easeIO(prog(f, S(49.2), S(49.7))), j: w > .9 ? [Math.sin(f * 2.6) * 3, 0] : [0, 0] }, G('', B.lamp, INKF) + wm + (w > 0 ? soft(190, 850, 170, 170, '#7fd4ff', .8 * w) : '') + ak + marksUp(790, 560, w > .3 ? 1 : 0), snow(f, 28, 11, 5, 3, 6, .9) + (burn < 1 ? G('', line('M-20,200 Q540,300 1100,190', 6, '#8a6a4a'), INKF) + card(200, 372, -5, fatherFace({ mouth: 'smile', eyes: 'happy' }), 0) + card(540, 356, 2, keizoFace({}), 1) + card(880, 372, 5, koyukiFace({}), 2) : '') + ash);
}
// 13. the last fight
function s13(f) {
  const q = step12(f), t = q / FPS, see = backOut(prog(q, S(52.3), S(52.7))), calm = easeIO(prog(q, S(53.5), S(54.5))), b = castle(q, easeIO(prog(q, S(52.3), S(54.6)))), fight = q < S(52.3);
  const slash = (a, d, c, sx = 1) => { const u = prog(f, S(a), S(a) + 10), e = easeOut(Math.min(1, u * 1.8)); if (u <= 0 || u >= 1) return ''; const P = w => { const o = [], n = 16, A0 = -2.5, A1 = A0 + 3.4 * e; for (let i = 0; i <= n; i++) { const a = lerp(A0, A1, i / n); o.push([Math.cos(a) * 330, Math.sin(a) * 330]); } for (let i = n; i >= 0; i--) { const a = lerp(A0, A1, i / n), r = 330 - w * Math.sin(Math.PI * i / n); o.push([Math.cos(a) * r, Math.sin(a) * r]); } return 'M' + o.map(p => p.map(n1).join(',')).join('L') + 'Z'; }; return G(`translate(590 860) rotate(${d}) scale(${sx} 1)`, `<path d="${P(130)}" fill="${c}" opacity="${n1(.85 * (1 - u * u))}"/><path d="${P(54)}" fill="#ffffff" opacity="${n1(1 - u * u)}"/>` + line(P(130), 4, '#17406e', `opacity="${n1(1 - u)}"`), INKF); };
  const p = fight ? mixPose(AKAZA.wind, AKAZA.strike, .5 + .5 * Math.sin(t * 13)) : mixPose(AKAZA.strike, AKAZA.stand, calm), ak = at(366, 1396, 1, akaza({ ...p, head: p.head + calm * 9 }, { look: see > .2 ? 8 : 4, mouth: fight ? 'roar' : 'sad', tears: q > S(52.75) ? t : 0, blink: q > S(54.3) }));
  const hx = 366 + lerp(AKAZA.strike.hr[0], AKAZA.stand.hr[0], calm), hy = 1396 + lerp(AKAZA.strike.hr[1], AKAZA.stand.hr[1], calm), kx = lerp(800, 690, calm);
  const sw = Math.max(pulse(q, S(51.4), 8), pulse(q, S(51.78), 8), pulse(q, S(52.08), 8)), hit = Math.sin(t * 13), blade = G(`rotate(${n1(-38 + sw * 64)})`, cut([[-7, -40, 'c'], [-9, -330], [6, -372, 'c'], [10, -330], [8, -40, 'c']], '#39404e', soft(6, -200, 5, 170, '#b9d4ee', 1), 4) + box(-22, -46, 44, 10, '#d9a93e', '', 3.6) + box(-8, -38, 16, 90, '#2b2a35', line('M-8,-26 l16,10 M-8,-6 l16,10 M-8,14 l16,10', 3, '#e8e2d4'), 4));
  const foe = fight ? at(838 + sw * -26, 1396, .96, slayer({ lean: 6 + sw * 7, lx: 8, hip: [0, -350], fl: [-116, 0], fr: [126, 0], hl: [lerp(90, 150, sw), lerp(-500, -430, sw)], hr: [lerp(130, 190, sw), lerp(-520, -450, sw)], dr: 1, dl: 1, propR: blade, armsFront: 1 }), -1) : '';
  const ko = see > 0 ? G('', soft(kx, 980, 300, 520, '#fff2f6', .95) + at(kx, 1392, .98, koyuki({ eyes: blinks(q, 70) ? 'blink' : 'flower', mouth: 'smile', lx: 8, ly: -3, tears: q > S(53.6), tilt: -4, hr: [(kx - hx - 24) / .98, (hy + 20 - 1392) / .98], hl: [(kx - hx - 60) / .98, (hy + 60 - 1392) / .98], dr: 1, dl: 1, drape: 60, armsFront: 1, noshadow: 1 }), -1), `opacity="${n1(clamp(see) * 94) / 100}"`) : '';
  return stage(b, { z: 1.04 + .06 * easeIO(prog(f, S(52.3), S(53.6))), j: fight ? [Math.sin(f * 2.7) * 7, Math.cos(f * 3.3) * 5] : jolt(f, S(52.3), 8, 10) }, (calm < 1 ? G(`translate(366 1390) scale(.8 .22) rotate(${n1(q * .9)})`, line(flake(560), 30, '#58b9ff', `opacity="${n1(.5 * (1 - calm))}" filter="url(#b12)"`) + line(flake(560), 12, '#e9fbff', `opacity="${n1(1 - calm)}"`)) : '') + ak + foe + ko + slash(51.45, 0, '#4aa6f2', -1) + slash(51.8, 40, '#4aa6f2') + slash(52.08, -30, '#ff8a3e', -1), see > 0 ? petals(q, 14, 70, '#ffc3d2', '#fff0f4', 3) : '', veil('#fff', f >= S(52.3) && f < S(52.3) + 6 ? .7 * (1 - (f - S(52.3)) / 6) : 0));
}
// 14. home
function s14a(f) {
  const q = step12(f), t = q / FPS, look = easeIO(prog(q, S(55.3), S(55.6))), cr = prog(q, S(56.0), S(56.9)), ch = easeIO(prog(q, S(56.05), S(56.55))), b = castle(q, 1), arm = { ...AKAZA.stand, er: [lerp(168, 176, look), lerp(-572, -540, look)], hr: [lerp(126, 120, look), lerp(-470, -650, look)], ar: lerp(195, -14, look), head: look * 7 };
  const shards = cr > 0 ? Array.from({ length: 22 }, (_, i) => { const a = rnd(i) * 6.283, d = 90 + cr * (260 + rnd(i + 5) * 360); return G(`translate(${n1(540 + Math.cos(a) * d)} ${n1(930 + Math.sin(a) * d * 1.1 + cr * cr * 160)}) rotate(${n1(i * 40 + q * 8)}) scale(${n1(1 + rnd(i + 8))})`, cut([[-20, 8, 'c'], [-2, -24, 'c'], [20, -2, 'c'], [4, 22, 'c']], i % 2 ? '#bfe9ff' : A.pant, '', 4), `opacity="${n1(1 - cr)}"`); }).join('') : '';
  return stage(b, { z: 1.05 + .05 * prog(f, S(55.1), S(57.1)) }, soft(540, 940, 420, 620, '#fff6e0', .5 + ch * .5) + (cr < 1 ? G(`translate(540 1390) scale(${n1(.9 + cr * .3)} .24) rotate(${n1(q * .8)})`, line(flake(560), 12, '#e9fbff', `opacity="${n1(1 - cr)}"`)) : '') + (ch < 1 ? G('', at(540, 1396, 1, akaza(arm, { look: look > .5 ? 9 : 3, mouth: 'sad', tears: t, blink: blinks(q, 10) })), `opacity="${n1((1 - ch) * 100) / 100}"`) : '') + (ch > 0 ? G('', at(540, 1396, 1.02, teen({ mouth: 'smile', lx: 6, ly: 2, tears: t, hl: [-120, -370], hr: [lerp(116, 112, cr), lerp(-640, -370, easeIO(cr))], kr: 'open', dr: -1, marks: 3 })), `opacity="${n1(ch * 100) / 100}"`) : '') + shards, petals(q, 12, 90, '#ffc3d2', '#fff0f4', 3), veil('#fff8ea', easeIn(prog(f, S(56.85), S(57.15)))));
}
function s14b(f) {
  const q = step12(f), t = q / FPS, inn = easeOut(prog(q, S(57.2), S(58.5))), run = easeIO(prog(q, S(58.25), S(58.9))), hug = backOut(prog(q, S(58.85), S(59.2))), hx = lerp(-130, 372, inn), kx = lerp(806, 690, run), m = 532, wv = Math.sin(t * 9) * 16, br = Math.sin(t * 3) * 3;
  const dad = at(128, 1306, .82, father({ eyes: 'happy', mouth: 'smile', brow: -8, hl: [-60, -350], hr: [170, -640 + wv], dr: 1, kr: 'open', lx: 8, tilt: -3 + br * .6 })), kz = at(960, 1312, .84, keizo({ hr: [200, -700 + wv], dr: 1, kr: 'open', tilt: br }), -1);
  const ko = at(kx, 1386, .94, koyuki({ eyes: hug > .5 ? 'happy' : 'flower', mouth: hug > .5 ? 'grin' : 'smile', tears: hug > .5, lx: 9, tilt: -5 * hug, lean: -2 * hug, hr: [lerp(110, (kx - m) / .94, Math.max(run, hug)), lerp(-400, -450 + br, run)], hl: [lerp(20, 120, run), lerp(-400, -400 + br, run)], dr: 1, dl: 1, drape: 66, armsFront: 1, ...(run > 0 && run < 1 ? walk(q * .6, 40) : {}) }), -1);
  const hak = at(hx, 1396, 1, teen({ mouth: hug > .5 ? 'smile' : inn < 1 ? 'open' : 'smile', lx: 10, ly: 1, tears: q > S(58.3) ? t : 0, blink: hug > .8 && (q % 70 < 34), tilt: 4 * hug, lean: 2 * hug, hr: [lerp(130, m - hx, hug), lerp(-380, -440 + br, hug)], hl: [lerp(-112, 116, hug), lerp(-370, -400 + br, hug)], dr: 1, armsFront: 1, marks: 0, ...(inn < 1 ? walk(q * .5, 62) : {}) }));
  let hs = ''; for (let i = 0; i < 8; i++) { const u = (q - S(59.0)) / 56 - i * .2; if (u > 0 && u < 1) hs += G(`translate(${n1(m + Math.sin(u * 6 + i * 2) * 80)} ${n1(880 - u * 420)}) scale(${n1(.9 + (i % 3) * .2)})`, heart, `opacity="${n1(Math.min(1, 2 - u * 2))}"`); }
  return stage(heaven(q), { z: 1.02 + .09 * easeIO(prog(f, S(58.4), FILM)), x: -6 }, dad + kz + ko + hak + hs, petals(q, 22, 5, '#f8b9ca', '#ffffff', 4), veil('#fff8ea', 1 - prog(f, S(57.05), S(57.5))));
}
// ---------------- timeline ----------------
const sOne = f => (f >= PART ? sceneB(f) : '') + (f < GONE ? (f >= CRACK ? tearView(f, sceneA(f)) : sceneA(f)) : '');
const SHOTS = [[0, sOne], [4.92, s2, 'L'], [9.74, s3a, 'R'], [11.16, s3b], [13.0, s3c], [13.88, s3b], [14.4, s4, 'U'], [18.42, s5], [22.3, s6, 'L'], [27.65, s7a], [29.32, s7b, 'T'], [31.0, s8, 'U'], [35.55, s9a, 'R'], [37.4, s9b], [39.8, s10, 'L'], [42.68, s11a], [44.76, s11b], [47.2, s12, 'U'], [51.2, s13, 'R'], [55.15, s14a], [57.1, s14b]].map(([a, fn, tr]) => ({ a: a ? S(a) : 0, fn, tr }));
function slide(f, c, dir, oldFn, newFn) { // a fresh sheet of paper, torn on its leading edge, slides over the old one
  const u = easeIO(prog(f, c - 5, c + 6)), w = 1080, h = 1920, e = []; const n = dir === 'U' ? 40 : 70;
  for (let i = 0; i <= n; i++) e.push(rnd(i + c) * 30 + Math.sin(i * .5) * 12);
  const ed = dir === 'U' ? 'M-20,0 ' + e.map((v, i) => `L${n1(i / n * 1120 - 20)},${n1(-v - 14)}`).join(' ') + ' L1100,20 L-20,20Z' : dir === 'L' ? 'M0,-20 ' + e.map((v, i) => `L${n1(-v - 14)},${n1(i / n * 1960 - 20)}`).join(' ') + ' L20,1940 L20,-20Z' : 'M1080,-20 ' + e.map((v, i) => `L${n1(1080 + v + 14)},${n1(i / n * 1960 - 20)}`).join(' ') + ' L1060,1940 L1060,-20Z';
  const tx = dir === 'L' ? (1 - u) * (w + 60) : dir === 'R' ? -(1 - u) * (w + 60) : 0, ty = dir === 'U' ? (1 - u) * (h + 60) : 0;
  return oldFn(f) + G(`translate(${n1(tx)} ${n1(ty)}) rotate(${n1((1 - u) * (dir === 'R' ? -3 : 3))})`, `<path d="${ed}" fill="#f8f3e8" filter="url(#tearSh)"/><svg x="0" y="0" width="1080" height="1920" overflow="hidden">${newFn(f)}</svg>`);
}
function film(f) {
  begin(); const seed = 1 + Math.floor(f / 5) % 3; let i = SHOTS.findLastIndex(s => f >= s.a); const cur = SHOTS[i], nx = SHOTS[i + 1]; let body;
  if (nx && nx.tr && nx.tr !== 'T' && f >= nx.a - 5) body = slide(f, nx.a, nx.tr, cur.fn, nx.fn);
  else if (cur.tr && cur.tr !== 'T' && f < cur.a + 6) body = slide(f, cur.a, cur.tr, SHOTS[i - 1].fn, cur.fn);
  else if (nx && nx.tr === 'T' && f >= nx.a - 8) body = tearView(f, cur.fn(f), nx.a - 8, nx.a, nx.a + 12);
  else if (cur.tr === 'T' && f < cur.a + 12) body = cur.fn(f) + tearView(f, SHOTS[i - 1].fn(f), cur.a - 8, cur.a, cur.a + 12);
  else body = cur.fn(f);
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${FILTERS(seed)}${gradDefs()}${lgDefs()}
  <filter id="inkA" x="-6%" y="-4%" width="112%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="3" seed="${seed}"/><feDisplacementMap in="SourceGraphic" scale="6" xChannelSelector="R" yChannelSelector="G" result="d"/><feDropShadow in="d" dx="7" dy="8" stdDeviation="7" flood-color="#120810" flood-opacity=".34"/></filter>
  <filter id="tearSh" x="-30%" y="-10%" width="160%" height="120%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#000" flood-opacity=".6"/></filter>
  <linearGradient id="skyA" x2="0" y2="1"><stop offset="0" stop-color="#131d4c"/><stop offset=".3" stop-color="#27397f"/><stop offset=".6" stop-color="#5a6cb8"/><stop offset="1" stop-color="#3a4687"/></linearGradient>
  <linearGradient id="skyB" x2="0" y2="1"><stop offset="0" stop-color="#8fbdd0"/><stop offset=".3" stop-color="#cfe0d4"/><stop offset=".6" stop-color="#fbe7b4"/></linearGradient></defs>${body}</svg>`;
}
// captions: start, end, words (* = red)
const FC = `0 .62 AKAZA|.62 1.12 *RAAKSHAS|1.12 1.86 PAIDA *NAHI|1.86 2.6 HUA THA|2.94 3.6 WO|3.78 4.03 EK|4.03 4.85 *CHOR THA
5.15 5.95 NAAM THA|5.98 7.05 *HAKUJI|7.22 8.25 PITA *BIMAAR|8.32 8.83 AUR DAWAI|8.83 9.72 KE PAISE *NAHI
9.93 10.58 USNE *JEBEIN|10.58 11.15 *KAATI|11.33 12.1 *PAKDA GAYA|12.25 13.08 AUR HAATHON PAR|13.08 13.86 *CHOR KE NISHAAN|13.86 14.35 BANE
14.58 15.04 PITA NE|15.04 15.48 KHUD KO|15.48 16.5 *BOJH SAMJHA|16.74 17.38 AUR *HAMESHA|17.38 17.68 KE LIYE|17.68 18.38 *CHALE GAYE
18.62 19.12 *CHITTHI MEIN|19.12 19.95 LIKHA THA|20.12 20.75 *BETA|20.78 21.55 *SAHI RAASTE|21.55 22.25 PAR JEENA
22.46 23.32 TOOTE HAKUJI KO|23.32 24.36 MASTER *KEIZO NE|24.36 25.05 *SAMBHALA|25.17 26.16 AUR BIMAAR BETI|26.16 26.76 *KOYUKI KI|26.76 27.6 *ZIMMEDARI DI
27.8 28.35 JO HAATH|28.35 29.3 *CHORI KARTE THE|29.42 29.85 AB USKA|29.85 30.95 *KHAYAL RAKHTE THE
31.17 31.53 RISHTA|31.53 32.3 *PAKKA HUA|32.42 33.3 HAKUJI BOLA|33.47 34.25 MAIN *HAMESHA|34.25 34.9 TUMHARI *RAKSHA|34.9 35.5 KARUNGA
35.72 36.38 WO PITA KI|36.38 37.3 *KABR PAR GAYA|37.58 38.4 LAUTA...|38.48 38.9 TOH DONO|38.9 39.75 *JA CHUKE THE
39.95 40.45 *DUSHMAN|40.45 41.06 DOJO NE|41.06 41.55 KUEN MEIN|41.55 42.65 *ZEHER MILAYA THA
42.77 43.1 USNE|43.1 44 *67 LOG|44 44.72 *KHATM KIYE|44.84 45.68 PHIR *MUZAN NE|45.68 46.05 USE|46.05 47.15 *AKAZA BANA DIYA
47.36 47.82 WO SAB|47.82 48.6 *BHOOL GAYA|48.68 49.35 PHIR BHI|49.37 50.04 KABHI KISI|50.04 50.44 *AURAT KO|50.44 51.15 *NAHI MAARA
51.36 52.32 AAKHRI LADAI MEIN|52.32 53.5 *KOYUKI YAAD AAYI|53.57 54 AUR USNE|54 55.1 LADNA *CHHOD DIYA
55.28 55.94 USE *TAAQAT|55.94 56.95 NAHI CHAHIYE THI|57.2 58.05 USE BAS...|58.2 99 *GHAR JAANA THA`.split(/[|\n]/).map(l => { const [a, b, ...w] = l.trim().split(' '); return { from: +a ? S(+a) : 0, to: S(+b), words: w.map(x => x[0] === '*' ? [x.slice(1), 1] : [x, 0]), size: w.length === 1 && w[0][0] === '*' ? 104 : 92, rot: w[0][0] === '*' ? -1 : .7 }; });
const filmUI = f => { begin(); return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920"><defs>${FILTERS(1)}</defs>${hookBanner(f, 'AKAZA CHOR KYUN BANA?', 80)}${caption(f, FC)}</svg>`; };
