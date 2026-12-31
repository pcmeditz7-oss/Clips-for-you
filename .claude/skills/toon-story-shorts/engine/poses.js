// Poses are joint angles in degrees. Arm/leg angle 0 = hanging straight down, + = outward from the body.
// Second number bends the elbow/knee: + swings the forearm further out/up, - folds it in across the body.
// Characters face screen-right; facing:-1 mirrors them, so "aR" is always the arm on the side they face.
(() => {
const T = window.T;
const B = { aL: [9, 5], aR: [9, 5], lL: [4, 0], lR: [4, 0], lean: 0, tilt: 0, dy: 0, dx: 0, rot: 0, hL: 'rest', hR: 'rest' };
const P = o => ({ ...B, ...o });
T.POSES = {
  stand: P({}),
  explain: P({ aR: [58, 38], hR: 'open' }), present: P({ aR: [82, 12], aL: [12, 8], hR: 'open', lean: -2 }),
  point: P({ aR: [88, 4], hR: 'point', lean: 3 }), pointUp: P({ aR: [150, 20], hR: 'point' }),
  wave: P({ aR: [132, 34], hR: 'open', anim: 'wave' }), call: P({ aR: [160, 8], aL: [30, -150], hR: 'open', hL: 'open', tilt: -5, anim: 'bounce' }),
  cheer: P({ aL: [148, 12], aR: [148, 12], hL: 'fist', hR: 'fist', tilt: -6, anim: 'jump' }),
  shrug: P({ aL: [34, 78], aR: [34, 78], hL: 'open', hR: 'open', tilt: 6 }),
  cross: P({ aL: [26, -112], aR: [26, -118], hL: 'fist', hR: 'fist' }), hips: P({ aL: [48, -98], aR: [48, -98], hL: 'fist', hR: 'fist', lean: -1 }),
  think: P({ aL: [26, -112], aR: [24, -168], hL: 'fist', hR: 'point', tilt: 7 }),
  gasp: P({ aR: [30, -166], hR: 'open', lean: -4 }), sob: P({ aL: [32, -164], aR: [32, -164], hL: 'fist', hR: 'fist', tilt: 9, lean: 4, anim: 'shiver' }),
  hold: P({ aR: [44, 46], hR: 'fist' }), show: P({ aR: [92, 8], hR: 'fist' }), read: P({ aL: [20, -70], aR: [30, -92], hL: 'fist', hR: 'fist', tilt: 9 }),
  carry: P({ aL: [22, -78], aR: [22, -78], hL: 'fist', hR: 'fist', lean: -4 }), raise: P({ aR: [158, 6], hR: 'fist', tilt: -6 }),
  slump: P({ aL: [3, 0], aR: [3, 0], lean: 7, tilt: 15 }), bow: P({ lean: 34, tilt: 14, aL: [8, 0], aR: [8, 0] }),
  sit: P({ lR: [82, -146], lL: [82, -146], dy: .68, aL: [34, -44], aR: [34, -44] }), sitSad: P({ lR: [76, -132], lL: [76, -132], dy: .58, aL: [34, -80], aR: [40, -70], lean: 6, tilt: 18 }),
  lie: P({ rot: -88, dx: 0, aL: [10, 0], aR: [10, 0] }), sleep: P({ rot: -90, dx: 0, aL: [6, 0], aR: [6, 0], anim: 'sleep' }),
  kneel: P({ lR: [58, -96], lL: [-8, -80], dy: .46, aR: [30, -60], lean: 8, tilt: 8 }), crouch: P({ lR: [48, -96], lL: [48, -96], dy: .42, aL: [30, -20], aR: [30, -20], lean: 14 }),
  walk: P({ anim: 'walk' }), run: P({ lean: 12, anim: 'run', hL: 'fist', hR: 'fist' }), sneak: P({ lean: 16, tilt: 4, anim: 'sneak', aL: [40, -120], aR: [50, -100] }),
  jump: P({ aL: [118, 24], aR: [118, 24], lL: [22, -60], lR: [30, -74], dy: -.5, hL: 'open', hR: 'open' }),
  fly: P({ rot: 58, dy: -.62, aR: [170, 4], aL: [14, 0], hR: 'fist', hL: 'fist', lL: [2, 0], lR: [6, -14], tilt: -34, anim: 'hover' }),
  hover: P({ dy: -.42, aL: [30, 18], aR: [30, 18], lL: [2, 0], lR: [14, -44], hL: 'open', hR: 'open', anim: 'hover' }),
  land: P({ lR: [56, -100], lL: [-6, -84], dy: .5, aR: [22, -14], aL: [104, 24], hR: 'fist', hL: 'fist', lean: 16, tilt: -14 }),
  guard: P({ aL: [30, -136], aR: [48, 88], lL: [22, -8], lR: [24, -12], dy: .05, hL: 'fist', hR: 'fist', lean: 4 }),
  punch: P({ aR: [90, 0], aL: [46, -120], lL: [32, -6], lR: [26, -20], dy: .07, lean: 15, hL: 'fist', hR: 'fist' }), kick: P({ lR: [92, 0], lL: [4, 0], aL: [62, 40], aR: [38, -100], lean: -18, hL: 'fist', hR: 'fist' }),
  power: P({ aL: [54, -66], aR: [54, -66], lL: [24, -8], lR: [24, -8], dy: .06, hL: 'fist', hR: 'fist', tilt: -8, anim: 'shiver' }),
  cast: P({ aR: [98, 6], aL: [84, 60], hR: 'open', hL: 'open', lean: 6, lL: [18, -6], lR: [18, -10] }),
  block: P({ aL: [36, -150], aR: [40, -152], hL: 'fist', hR: 'fist', lean: -8, lL: [20, 0], lR: [14, -10] }),
  scared: P({ aL: [30, -158], aR: [30, -158], hL: 'open', hR: 'open', lean: -9, anim: 'shiver' }),
  hurt: P({ aL: [36, -96], aR: [14, 4], lean: 18, tilt: 14, lR: [20, -34] }), facepalm: P({ aR: [36, -172], hR: 'open', tilt: 12, lean: 4 }),
  laugh: P({ aL: [30, -106], aR: [30, -112], hL: 'open', hR: 'open', tilt: -10, anim: 'giggle' }), hug: P({ aL: [58, -84], aR: [70, -20], hL: 'open', hR: 'open', lean: 4 }),
  reach: P({ aR: [116, 6], hR: 'open', lean: 7, tilt: -5 }), write: P({ aR: [40, -76], aL: [24, -70], hR: 'fist', hL: 'rest', tilt: 14, lean: 6, anim: 'write' }),
  dance: P({ aL: [120, 40], aR: [60, -90], anim: 'dance', hL: 'open', hR: 'fist' }),
};
// Expression: eye openness, brow slant (+ = worried, - = angry), brow lift, mouth shape and extras.
const F = (open, slant, lift, mouth, x = {}) => ({ open, slant, lift, mouth, tears: 0, blush: 0, sweat: 0, pupil: 1, ...x });
T.FACES = {
  neutral: F(1, 0, 0, 'flat'), happy: F(1, 0, .15, 'smile', { blush: .5 }), grin: F(1, 0, .2, 'grin', { blush: .5 }), laugh: F(-1, 0, .3, 'laugh', { blush: .8 }),
  sad: F(.82, 16, .1, 'frown'), cry: F(.8, 20, .2, 'wobble', { tears: 1 }), wail: F(-2, 22, .2, 'cry', { tears: 1.6 }), tearsmile: F(.9, 14, .25, 'smile', { tears: .8, blush: .7 }),
  angry: F(.86, -20, -.2, 'frown'), rage: F(1.05, -26, -.25, 'teeth', { pupil: .7 }), shock: F(1.22, 6, .55, 'o', { pupil: .6 }), scared: F(1.18, 20, .4, 'wobble', { pupil: .55, sweat: 1 }),
  worried: F(1, 16, .2, 'flat', { sweat: 1 }), smug: F(.62, -6, .2, 'smirk'), determined: F(.86, -14, -.12, 'flat'), sleepy: F(.42, 6, 0, 'flat'), asleep: F(0, 4, 0, 'smallo'),
  calm: F(0, 0, .1, 'smile'), evil: F(.76, -22, -.1, 'evil'), love: F(1.05, 6, .3, 'smile', { blush: 1.2, pupil: 1.25 }), hurt: F(-2, -10, 0, 'teeth'), dead: F(.5, 10, 0, 'flat', { pupil: .4 }),
};
T.poseLerp = (a, b, k) => {
  const o = { ...b }; for (const key of ['aL', 'aR', 'lL', 'lR']) o[key] = [0, 1].map(i => T.lerp(a[key][i], b[key][i], k));
  for (const key of ['lean', 'tilt', 'dy', 'dx', 'rot']) o[key] = T.lerp(a[key], b[key], k); return o;
};
// Procedural motion layered on a pose. Returns a new pose.
T.animate = (ps, t, ph = 0) => {
  const o = { ...ps, aL: [...ps.aL], aR: [...ps.aR], lL: [...ps.lL], lR: [...ps.lR] }, s = (f, a = 1) => Math.sin(t * f * 6.283 + ph) * a;
  o.aL[0] += s(.35, 1.6); o.aR[0] += s(.35, 1.6); o.tilt += s(.22, 1.1); o.breath = s(.42, .010);
  const cyc = (f, legs, knee, arms, bob) => { const w = Math.sin(t * f * 6.283 + ph), c = Math.cos(t * f * 6.283 + ph);
    o.lR = [w * legs, -Math.max(0, -c) * knee]; o.lL = [w * legs, Math.max(0, c) * knee]; o.aR = [-w * arms, 22]; o.aL = [-w * arms, -26]; o.dy += -Math.abs(c) * bob; };
  switch (ps.anim) {
    case 'wave': o.aR[1] += s(2.2, 20); break;
    case 'bounce': o.dy -= Math.abs(s(1.6, .03)); break;
    case 'jump': o.dy -= Math.abs(s(1.25, .12)); break;
    case 'shiver': o.dx += Math.sin(t * 58) * .008; break;
    case 'giggle': o.dy -= Math.abs(s(2.6, .022)); o.tilt += s(2.6, 3); break;
    case 'hover': o.dy += s(.45, .045); break;
    case 'walk': cyc(1.35, 24, 34, 24, .02); break;
    case 'run': cyc(2.3, 46, 74, 52, .06); o.aR[1] = 70; o.aL[1] = -70; break;
    case 'sneak': cyc(.9, 20, 40, 0, .02); o.aL = [...ps.aL]; o.aR = [...ps.aR]; break;
    case 'write': o.aR[0] += Math.sin(t * 21) * 3; o.aR[1] += Math.sin(t * 13) * 4; break;
    case 'dance': o.lean += s(1, 7); o.aL[0] += s(1, 26); o.aR[0] += s(1, 26); o.dy -= Math.abs(s(1, .04)); break;
  }
  return o;
};
})();
