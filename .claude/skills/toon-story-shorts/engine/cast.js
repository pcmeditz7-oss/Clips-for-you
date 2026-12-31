// Character rig. A character is pure data (see references/characters.md); drawChar() turns it into art.
(() => {
const T = window.T, INK = T.INK;
//            head w,h  neck torso shoulder hip leg  upper fore armW legW
const BUILD = {
  tiny:  [128, 106, 0,  58, 58, 58, 36, 30, 26, 19, 26], kid:   [126, 114, 3,  84, 70, 62, 92, 44, 42, 20, 25],
  teen:  [106, 104, 8, 112, 86, 62, 142, 58, 54, 21, 27], adult: [100, 100, 10, 128, 98, 74, 156, 66, 60, 23, 31],
  hero:  [90, 94, 12, 138, 128, 68, 172, 72, 66, 31, 36], big:   [112, 104, 0, 152, 164, 150, 100, 72, 62, 37, 46],
  slim:  [86, 104, 14, 138, 84, 56, 190, 74, 70, 18, 23], elder: [106, 100, 2, 100, 84, 74, 88, 50, 46, 21, 26], giant: [118, 96, 0, 190, 226, 130, 150, 96, 92, 52, 58],
};
T.BUILD = BUILD;
const limb = (p, pts, w, col) => { const q = new Path2D(); q.moveTo(...pts[0]); q.quadraticCurveTo(pts[1][0] + (pts[1][0] - (pts[0][0] + pts[2][0]) / 2) * .6, pts[1][1] + (pts[1][1] - (pts[0][1] + pts[2][1]) / 2) * .6, ...pts[2]);
  const c = p.c; c.save(); c.lineCap = 'round'; c.strokeStyle = INK; c.lineWidth = w + 7; c.stroke(q); c.strokeStyle = col; c.lineWidth = w; c.stroke(q);
  c.strokeStyle = 'rgba(70,25,30,.12)'; c.lineWidth = w * .34; c.translate(w * .26, w * .2); c.stroke(q); c.restore(); };
const joint = (x, y, side, ang, bend, u, f) => { const a = T.rad(ang), b = T.rad(ang + bend); const e = [x + side * Math.sin(a) * u, y + Math.cos(a) * u]; return [[x, y], e, [e[0] + side * Math.sin(b) * f, e[1] + Math.cos(b) * f], side * (ang + bend)]; };

function hand(p, x, y, dir, kind, r, col, side) {
  p.at(x, y, { rot: -dir }, () => { // local +y = along the forearm
    const o = { fill: col, lw: 3.5, sh: 4 };
    if (kind === 'open') { const F = [[-30, 1.2], [-4, 1.36], [22, 1.24]]; F.forEach(q => p.at(0, r * .55, { rot: -q[0] }, () => p.rc(-r * .3, 0, r * .6, r * q[1], { ...o, r: r * .3, sh: false }))); p.at(0, r * .45, { rot: side * 74 }, () => p.rc(-r * .28, 0, r * .56, r * 1.18, { ...o, r: r * .28, sh: false })); p.el(0, r * .55, r * .98, r * .92, { ...o, sh: false }); p.el(0, r * .62, r * .74, r * .8, { ...o, ink: false, sh: false }); F.forEach(q => p.at(0, r * .55, { rot: -q[0] }, () => p.rc(-r * .2, r * .3, r * .4, r * .6, { fill: col, ink: false, sh: false }))); }
    else if (kind === 'point') { p.rc(-r * .25, r * .4, r * .5, r * 1.6, { ...o, r: r * .25 }); p.el(0, r * .5, r * .92, r * .88, o); }
    else if (kind === 'fist') { p.el(0, r * .55, r * 1.02, r * .96, o); p.ln([[-r * .3, r * .9], [-r * .3, r * 1.25]], { lw: 2.5 }); p.ln([[r * .15, r * .95], [r * .15, r * 1.3]], { lw: 2.5 }); }
    else { p.el(0, r * .6, r * .84, r * 1.02, o); p.ln([[-r * .12, r * 1.1], [-r * .12, r * 1.5]], { lw: 2.5 }); p.ln([[r * .3, r * 1.02], [r * .3, r * 1.4]], { lw: 2.5 }); }
  });
}

// ---- hair. (0,0) = head centre, w,h = head size ----
const HAIR = {
  bowl: { f(p, w, h, o) { p.d(`M${-w * .53} ${-h * .02} C${-w * .6} ${-h * .72} ${w * .6} ${-h * .72} ${w * .53} ${-h * .02} C${w * .3} ${-h * .24} ${-w * .2} ${-h * .3} ${-w * .53} ${-h * .02}Z`, o); } },
  curly: { f(p, w, h, o) { const pts = []; for (let i = 0; i <= 10; i++) { const a = Math.PI * (1.06 - i / 10 * 1.12); pts.push([Math.cos(a) * w * .5, -Math.sin(a) * h * .52 - 6]); } pts.forEach(q => p.el(q[0], q[1], w * .14, w * .14, o)); p.el(0, -h * .42, w * .42, h * .15, { ...o, ink: false, sh: false }); [-.27, 0, .27].forEach(k => p.el(w * k, -h * (.4 - Math.abs(k) * .2), w * .12, h * .1, { ...o, lw: 2.5 })); } },
  spiky: { f(p, w, h, o) { p.pl([[-.52, .04], [-.68, -.22], [-.5, -.26], [-.62, -.58], [-.34, -.5], [-.3, -.84], [-.04, -.58], [.16, -.86], [.28, -.54], [.56, -.66], [.5, -.32], [.68, -.2], [.52, .02], [.36, -.22], [.2, -.1], [.04, -.26], [-.14, -.1], [-.3, -.24]].map(q => [q[0] * w, q[1] * h]), o); } },
  swept: { f(p, w, h, o) { p.d(`M${-w * .52} ${h * .06} C${-w * .66} ${-h * .5} ${-w * .3} ${-h * .78} ${w * .1} ${-h * .66} C${w * .34} ${-h * .82} ${w * .72} ${-h * .66} ${w * .8} ${-h * .46} C${w * .66} ${-h * .5} ${w * .58} ${-h * .4} ${w * .54} ${-h * .1} C${w * .4} ${-h * .3} ${w * .1} ${-h * .22} ${-w * .2} ${-h * .3} C${-w * .36} ${-h * .2} ${-w * .44} ${-h * .1} ${-w * .52} ${h * .06}Z`, o); } },
  messy: { f(p, w, h, o) { p.pl([[-.54, .1], [-.62, -.2], [-.54, -.46], [-.3, -.6], [-.22, -.72], [-.04, -.6], [.14, -.7], [.24, -.58], [.46, -.54], [.6, -.24], [.54, .08], [.44, -.12], [.34, -.02], [.24, -.18], [.08, -.04], [-.06, -.2], [-.22, -.02], [-.34, -.18], [-.44, 0]].map(q => [q[0] * w, q[1] * h]), o); } },
  slick: { f(p, w, h, o) { p.d(`M${-w * .52} ${h * .02} C${-w * .6} ${-h * .66} ${w * .56} ${-h * .74} ${w * .52} ${-h * .04} C${w * .44} ${-h * .3} ${w * .2} ${-h * .4} 0 ${-h * .3} C${-w * .2} ${-h * .4} ${-w * .44} ${-h * .28} ${-w * .52} ${h * .02}Z`, o); p.cv([[-w * .2, -h * .56], [-w * .1, -h * .42], [0, -h * .32]], { lw: 2.5 }); } },
  bob: { b(p, w, h, o) { p.d(`M${-w * .58} ${h * .4} C${-w * .74} ${-h * .7} ${w * .74} ${-h * .7} ${w * .58} ${h * .4} C${w * .3} ${h * .5} ${-w * .3} ${h * .5} ${-w * .58} ${h * .4}Z`, o); }, f(p, w, h, o) { p.d(`M${-w * .54} ${h * .3} C${-w * .68} ${-h * .74} ${w * .68} ${-h * .74} ${w * .54} ${h * .3} C${w * .48} ${h * .04} ${w * .42} ${-h * .14} ${w * .3} ${-h * .24} C${0} ${-h * .1} ${-w * .3} ${-h * .1} ${-w * .4} ${-h * .16} C${-w * .46} ${0} ${-w * .5} ${h * .1} ${-w * .54} ${h * .3}Z`, o); } },
  long: { b(p, w, h, o, s) { p.d(`M${-w * .56} ${-h * .1} C${-w * .72} ${h * .6} ${-w * .6 + s} ${h * 1.2} ${-w * .5 + s} ${h * 1.5} C${-w * .2 + s} ${h * 1.36} ${w * .2 + s} ${h * 1.36} ${w * .5 + s} ${h * 1.5} C${w * .62 + s} ${h * 1.1} ${w * .72} ${h * .6} ${w * .56} ${-h * .1}Z`, o); }, f(p, w, h, o) { HAIR.slick.f(p, w * 1.05, h * 1.04, o); } },
  bun: { b(p, w, h, o) { p.el(-w * .1, -h * .66, w * .25, h * .22, o); }, f(p, w, h, o) { HAIR.slick.f(p, w * 1.02, h, o); } },
  topknot: { b(p, w, h, o) { p.d(`M${-w * .1} ${-h * .5} C${-w * .34} ${-h * .8} ${-w * .2} ${-h * 1.02} ${w * .12} ${-h * .98} C${0} ${-h * .84} ${w * .1} ${-h * .66} ${w * .1} ${-h * .5}Z`, o); }, f(p, w, h, o) { HAIR.slick.f(p, w, h, o); } },
  pony: { b(p, w, h, o, s) { p.d(`M${-w * .3} ${-h * .4} C${-w * .9} ${-h * .6} ${-w * 1.0 + s} ${h * .3} ${-w * .74 + s * 1.6} ${h * .8} C${-w * .66 + s} ${h * .4} ${-w * .5} ${h * .1} ${-w * .34} ${-h * .1}Z`, o); }, f(p, w, h, o) { HAIR.swept.f(p, w * .96, h * .96, o); } },
  twin: { b(p, w, h, o, s) { [-1, 1].forEach(k => p.d(`M${k * w * .44} ${-h * .3} C${k * w * .98} ${-h * .4} ${k * w * .96 + s} ${h * .4} ${k * w * .74 + s} ${h * .72} C${k * w * .66 + s} ${h * .4} ${k * w * .5} ${h * .1} ${k * w * .44} ${-h * .3}Z`, o)); }, f(p, w, h, o) { HAIR.bob.f(p, w * 1.02, h * 1.02, o); } },
  braid: { b(p, w, h, o, s) { for (let i = 0; i < 6; i++) p.el(-w * .5 + s * i * .25, h * (.18 + i * .2), w * (.15 - i * .008), h * .13, o); p.el(-w * .5 + s * 1.6, h * 1.36, w * .07, h * .1, { ...o, fill: '#e0455a' }); }, f(p, w, h, o) { HAIR.slick.f(p, w * 1.03, h * 1.02, o); } },
  braids: { b(p, w, h, o, s) { [-1, 1].forEach(k => { for (let i = 0; i < 5; i++) p.el(k * w * .56 + s * i * .25, h * (.14 + i * .19), w * .13, h * .12, o); }); }, f(p, w, h, o) { HAIR.bob.f(p, w * 1.02, h * 1.02, o); } },
  mohawk: { f(p, w, h, o) { p.pl([[-.36, -.36], [-.44, -.76], [-.2, -.66], [-.14, -.98], [.06, -.72], [.22, -.94], [.28, -.62], [.42, -.62], [.34, -.32], [0, -.42]].map(q => [q[0] * w, q[1] * h]), o); } },
  afro: { b(p, w, h, o) { p.el(0, -h * .22, w * .82, h * .74, o); }, f(p, w, h, o) { p.d(`M${-w * .5} ${-h * .1} C${-w * .4} ${-h * .5} ${w * .4} ${-h * .5} ${w * .5} ${-h * .1} C${w * .2} ${-h * .3} ${-w * .2} ${-h * .3} ${-w * .5} ${-h * .1}Z`, { ...o, sh: false }); } },
  tuft: { f(p, w, h, o) { p.d(`M${-w * .12} ${-h * .46} C${-w * .2} ${-h * .8} ${w * .1} ${-h * .86} ${w * .2} ${-h * .74} C${w * .06} ${-h * .7} ${w * .1} ${-h * .56} ${w * .12} ${-h * .46}Z`, o); } },
  sides: { f(p, w, h, o) { [-1, 1].forEach(k => p.bl([[k * w * .42, -h * .22], [k * w * .62, -h * .16], [k * w * .64, h * .08], [k * w * .5, h * .16]], o)); } },
  wild: { b(p, w, h, o) { p.pl(T.starPts(0, -h * .1, 11, w * .92, w * .6).map(q => [q[0], q[1] * .98]), o); }, f(p, w, h, o) { HAIR.messy.f(p, w, h, o); } },
};
T.HAIR = HAIR;

// ---- non-human heads. Return face anchors to override the defaults. ----
const ear = (p, x, y, w, h, rot, a, b) => p.at(x, y, { rot }, () => { p.d(`M${-w} 0 C${-w} ${-h * .8} ${-w * .3} ${-h * 1.1} 0 ${-h * 1.1} C${w * .3} ${-h * 1.1} ${w} ${-h * .8} ${w} 0Z`, { fill: a }); p.d(`M${-w * .5} 0 C${-w * .5} ${-h * .5} ${-w * .1} ${-h * .8} 0 ${-h * .8} C${w * .1} ${-h * .8} ${w * .5} ${-h * .5} ${w * .5} 0Z`, { fill: b, ink: false, sh: false }); });
const HEADS = {
  human(p, w, h, s) { [-1, 1].forEach(k => p.el(k * w * .5, h * .06, w * .09, h * .12, { fill: s.skin })); p.d(`M${-w * .5} ${-h * .08} C${-w * .52} ${-h * .66} ${w * .52} ${-h * .66} ${w * .5} ${-h * .08} C${w * .5} ${h * .36} ${w * .26} ${h * .52} 0 ${h * .52} C${-w * .26} ${h * .52} ${-w * .5} ${h * .36} ${-w * .5} ${-h * .08}Z`, { fill: s.skin }); return { nose: s.nose ?? 'dot' }; },
  kettle(p, w, h, s, st) { // steam-kettle automaton
    p.d(`M${w * .46} ${h * .16} C${w * .8} ${h * .1} ${w * .7} ${-h * .26} ${w * .92} ${-h * .3} L${w * .98} ${-h * .14} C${w * .86} ${-h * .02} ${w * .86} ${h * .34} ${w * .44} ${h * .38}Z`, { fill: T.dark(s.skin, .12) });
    p.shape(T.blob([[-w * .44, -h * .1], [-w * .86, -h * .3], [-w * .84, h * .3], [-w * .44, h * .28]]), { lw: 17, stroke: INK }); p.shape(T.blob([[-w * .44, -h * .1], [-w * .86, -h * .3], [-w * .84, h * .3], [-w * .44, h * .28]]), { lw: 9, stroke: s.trim });
    p.d(`M${-w * .4} ${-h * .3} L${w * .4} ${-h * .3} C${w * .66} ${h * .1} ${w * .6} ${h * .5} ${w * .42} ${h * .52} L${-w * .42} ${h * .52} C${-w * .6} ${h * .5} ${-w * .66} ${h * .1} ${-w * .4} ${-h * .3}Z`, { fill: s.skin, sh: 13 });
    const hop = Math.max(0, Math.sin(st.t * 5)) * 3; p.d(`M${-w * .42} ${-h * .3 - hop} C${-w * .3} ${-h * .56 - hop} ${w * .3} ${-h * .56 - hop} ${w * .42} ${-h * .3 - hop}Z`, { fill: s.trim }); p.el(0, -h * .56 - hop, w * .08, h * .08, { fill: '#d8503c' });
    for (let i = 0; i < 3; i++) { const k = (st.t * .6 + i / 3) % 1; p.el(w * (.98 + k * .1 + Math.sin(k * 6 + i) * .05), -h * (.32 + k * .6), w * .07 * (1 + k), h * .07 * (1 + k), { fill: '#fff', ink: false, sh: false, a: .7 * (1 - k) }); }
    return { eyeY: .02, mouthY: .33 }; },
  box(p, w, h, s) { p.ln([[0, -h * .5], [0, -h * .74]], { lw: 5 }); p.el(0, -h * .8, 9, 9, { fill: s.trim }); [-1, 1].forEach(k => p.rc(k * w * .52 - 9, -h * .1, 18, h * .3, { fill: s.trim, r: 5 })); p.rc(-w * .52, -h * .5, w * 1.04, h, { fill: s.skin, r: s.round ?? 20, sh: 12 }); p.rc(-w * .4, -h * .32, w * .8, h * .64, { fill: s.screen || '#20384a', r: 16, sh: 5 }); return { screen: 1, eyeY: -.04, mouthY: .18 }; },
  mech(p, w, h, s) { [-1, 1].forEach(k => p.pl([[k * w * .36, -h * .4], [k * w * .84, -h * .86], [k * w * .54, -h * .1]], { fill: s.trim })); p.pl([[-w * .5, -h * .34], [-w * .28, -h * .56], [w * .28, -h * .56], [w * .5, -h * .34], [w * .48, h * .26], [w * .24, h * .54], [-w * .24, h * .54], [-w * .48, h * .26]], { fill: s.skin, sh: 12 }); p.pl([[-w * .4, -h * .16], [w * .4, -h * .16], [w * .32, h * .12], [-w * .32, h * .12]], { fill: '#1d2434' }); [-.12, 0, .12].forEach(k => p.ln([[w * k, h * .28], [w * k, h * .44]], { lw: 4 })); return { slit: 1, eyeY: -.02, noMouth: 1 }; },
  cat(p, w, h, s) { [-1, 1].forEach(k => ear(p, k * w * .32, -h * .32, w * .17, h * .36, k * 14, s.skin, s.inner || '#f0a7a0')); p.el(0, 0, w * .55, h * .48, { fill: s.skin }); p.el(0, h * .24, w * .28, h * .19, { fill: s.muzzle || '#fff3df', ink: false, sh: false }); [-1, 1].forEach(k => [0, 1].forEach(i => p.ln([[k * w * .3, h * (.18 + i * .1)], [k * w * .6, h * (.12 + i * .16)]], { lw: 2.5 }))); return { nose: 'tri', eyeY: -.04, mouthY: .28 }; },
  fox(p, w, h, s) { [-1, 1].forEach(k => ear(p, k * w * .34, -h * .26, w * .18, h * .58, k * 20, s.skin, s.inner || '#f6d7a8')); p.d(`M${-w * .56} ${-h * .16} C${-w * .4} ${-h * .6} ${w * .4} ${-h * .6} ${w * .56} ${-h * .16} C${w * .5} ${h * .3} ${w * .16} ${h * .56} 0 ${h * .56} C${-w * .16} ${h * .56} ${-w * .5} ${h * .3} ${-w * .56} ${-h * .16}Z`, { fill: s.skin }); p.d(`M${-w * .5} ${h * .06} C${-w * .2} ${h * .06} ${-w * .12} ${h * .2} 0 ${h * .2} C${w * .12} ${h * .2} ${w * .2} ${h * .06} ${w * .5} ${h * .06} C${w * .4} ${h * .36} ${w * .14} ${h * .54} 0 ${h * .54} C${-w * .14} ${h * .54} ${-w * .4} ${h * .36} ${-w * .5} ${h * .06}Z`, { fill: s.muzzle || '#fff3df', ink: false, sh: false }); return { nose: 'tri', eyeY: -.06, mouthY: .36, noseY: .24 }; },
  bear(p, w, h, s) { [-1, 1].forEach(k => { p.el(k * w * .4, -h * .38, w * .16, h * .16, { fill: s.skin }); p.el(k * w * .4, -h * .38, w * .08, h * .08, { fill: s.inner || '#d99a80', ink: false }); }); p.el(0, 0, w * .56, h * .5, { fill: s.skin }); p.el(0, h * .2, w * .26, h * .2, { fill: s.muzzle || '#f7e3c4', lw: 3 }); return { nose: 'big', noseY: .1, eyeY: -.1, mouthY: .28 }; },
  raccoon(p, w, h, s) { [-1, 1].forEach(k => ear(p, k * w * .38, -h * .3, w * .15, h * .28, k * 22, s.skin, '#3d3a44')); p.el(0, 0, w * .56, h * .47, { fill: s.skin }); [-1, 1].forEach(k => p.el(k * w * .26, -h * .02, w * .23, h * .2, { fill: '#3d3a44', ink: false, rot: k * 18 })); p.el(0, h * .24, w * .22, h * .18, { fill: '#fbf1e2', ink: false }); return { nose: 'big', noseY: .15, eyeY: -.03, mouthY: .3 }; },
  hedgehog(p, w, h, s) { p.pl(T.starPts(0, -h * .06, 13, w * .78, w * .54), { fill: s.trim }); p.el(w * .03, h * .06, w * .45, h * .42, { fill: s.skin }); return { nose: 'big', noseY: .16, eyeY: -.02, mouthY: .3 }; },
  owl(p, w, h, s) { [-1, 1].forEach(k => p.pl([[k * w * .2, -h * .4], [k * w * .5, -h * .78], [k * w * .52, -h * .2]], { fill: s.skin })); p.el(0, 0, w * .57, h * .52, { fill: s.skin }); [-1, 1].forEach(k => p.el(k * w * .22, -h * .04, w * .26, h * .28, { fill: s.muzzle || '#f7e6c6', ink: false })); return { nose: 'beak', noseY: .14, eyeY: -.04, noMouth: 1, beak: 1 }; },
  goose(p, w, h, s, st) { p.el(0, -h * .04, w * .46, h * .46, { fill: s.skin }); const o = st.mouthOpen * h * .12; p.d(`M${w * .1} ${h * .04} C${w * .5} ${-h * .04} ${w * .86} ${h * .1} ${w * .84} ${h * .18} L${w * .1} ${h * .2}Z`, { fill: '#f29a2e' }); p.d(`M${w * .1} ${h * .2} L${w * .76} ${h * .2 + o * .3} C${w * .66} ${h * .3 + o} ${w * .3} ${h * .32 + o} ${w * .1} ${h * .28}Z`, { fill: '#dd7d1f' }); return { eyeY: -.14, noMouth: 1, dx: .1 }; },
  parrot(p, w, h, s) { p.bl([[-w * .1, -h * .44], [-w * .5, -h * .92], [-w * .02, -h * .66], [w * .02, -h * .98], [w * .18, -h * .44]], { fill: s.trim }); p.el(0, 0, w * .5, h * .5, { fill: s.skin }); p.d(`M${w * .06} ${-h * .02} C${w * .56} ${-h * .2} ${w * .74} ${h * .2} ${w * .4} ${h * .42} C${w * .44} ${h * .22} ${w * .26} ${h * .2} ${w * .06} ${h * .24}Z`, { fill: '#f1c24b' }); return { eyeY: -.12, noMouth: 1, dx: -.04 }; },
  tortoise(p, w, h, s, st) { p.el(0, 0, w * .53, h * .47, { fill: s.skin }); const g = Math.sin(st.t * 2) * 5; p.ln([[0, -h * .46], [0, -h * .72]], { lw: 8, stroke: '#4d7a35' }); [-1, 1].forEach(k => p.at(0, -h * .7, { rot: k * 52 + g }, () => p.d(`M0 0 C${-w * .14} ${-h * .16} ${-w * .06} ${-h * .34} 0 ${-h * .42} C${w * .06} ${-h * .34} ${w * .14} ${-h * .16} 0 0Z`, { fill: s.trim }))); [-1, 1].forEach(k => p.el(k * w * .38, h * .12, w * .09, h * .06, { fill: s.inner || '#f0a07c', ink: false, a: .7 })); return { eyeY: -.04, mouthY: .22, nose: 'none' }; },
  puffer(p, w, h, s) { p.pl(T.starPts(0, 0, 15, w * .74, w * .58), { fill: s.trim }); [-1, 1].forEach(k => p.bl([[k * w * .5, h * .04], [k * w * .92, -h * .16], [k * w * .86, h * .26]], { fill: s.trim })); p.el(0, 0, w * .58, h * .56, { fill: s.skin }); p.d(`M${-w * .5} ${h * .14} C${-w * .3} ${h * .6} ${w * .3} ${h * .6} ${w * .5} ${h * .14} C${w * .2} ${h * .28} ${-w * .2} ${h * .28} ${-w * .5} ${h * .14}Z`, { fill: s.muzzle || '#fff1d6', ink: false, sh: false }); return { eyeY: -.1, mouthY: .3, nose: 'none' }; },
  turtle(p, w, h, s) { p.d(`M${-w * .46} ${h * .1} C${-w * .56} ${-h * .5} ${w * .5} ${-h * .62} ${w * .56} ${-h * .04} C${w * .64} ${h * .4} ${w * .2} ${h * .48} 0 ${h * .48} C${-w * .3} ${h * .48} ${-w * .42} ${h * .4} ${-w * .46} ${h * .1}Z`, { fill: s.skin }); [[-.2, -.34], [.1, -.4], [.3, -.28]].forEach(q => p.el(q[0] * w, q[1] * h, w * .07, h * .05, { fill: s.trim, ink: false })); return { eyeY: -.06, mouthY: .24, nose: 'none' }; },
  angler(p, w, h, s, st) { p.cv([[0, -h * .4], [w * .1, -h * .9], [w * .5, -h * .9], [w * .62, -h * .66]], { lw: 6 }); p.el(w * .62, -h * .56, 14, 14, { fill: '#fff3a0' }); p.bl([[-w * .6, 0], [-w * .4, -h * .44], [w * .2, -h * .54], [w * .62, -h * .06], [w * .56, h * .46], [-w * .3, h * .52]], { fill: s.skin }); const g = h * (.12 + st.mouthOpen * .16); p.d(`M${-w * .3} ${h * .16} C0 ${h * .3} ${w * .3} ${h * .26} ${w * .56} ${h * .06} L${w * .5} ${h * .2 + g} C${w * .2} ${h * .44 + g * .4} ${-w * .1} ${h * .44} ${-w * .3} ${h * .16}Z`, { fill: '#5a1f35' }); [-.12, .06, .24, .4].forEach(k => p.pl([[w * k, h * (.23 - Math.abs(k - .1) * .18)], [w * (k + .1), h * (.21 - Math.abs(k) * .15)], [w * (k + .05), h * .34]], { fill: '#fffbe8', lw: 2 })); return { eyeY: -.18, noMouth: 1, nose: 'none' }; },
  ogre(p, w, h, s) { [-1, 1].forEach(k => p.d(`M${k * w * .22} ${-h * .4} C${k * w * .3} ${-h * .9} ${k * w * .6} ${-h * .84} ${k * w * .7} ${-h * 1.0} C${k * w * .78} ${-h * .6} ${k * w * .6} ${-h * .3} ${k * w * .46} ${-h * .22}Z`, { fill: s.trim })); p.d(`M${-w * .5} ${-h * .1} C${-w * .5} ${-h * .6} ${w * .5} ${-h * .6} ${w * .5} ${-h * .1} C${w * .66} ${h * .3} ${w * .4} ${h * .56} 0 ${h * .56} C${-w * .4} ${h * .56} ${-w * .66} ${h * .3} ${-w * .5} ${-h * .1}Z`, { fill: s.skin }); return { nose: 'wide', eyeY: -.08, mouthY: .28, tusks: 1 }; },
  ember(p, w, h, s, st) { // coal-skinned night spirit, single curled horn
    for (let i = 0; i < 7; i++) { const a = (i - 3) * .145, f = Math.sin(st.t * 9 + i * 2) * .05; p.d(`M${w * (a - .12)} ${-h * .3} Q${w * (a - .1 + f)} ${-h * (.7 + f)} ${w * (a + f)} ${-h * (.88 - Math.abs(a) * .3)} Q${w * (a + .14)} ${-h * .6} ${w * (a + .12)} ${-h * .3}Z`, { fill: i % 2 ? '#f2832f' : '#ffc24d', ink: false, sh: false }); }
    p.d(`M${w * .16} ${-h * .4} C${w * .2} ${-h * .9} ${w * .7} ${-h * .9} ${w * .62} ${-h * .56} C${w * .54} ${-h * .7} ${w * .38} ${-h * .62} ${w * .38} ${-h * .3}Z`, { fill: s.trim }); HEADS.human(p, w, h, { ...s, nose: 'none' }); p.ln([[-w * .3, -h * .44], [-w * .18, -h * .3], [-w * .26, -h * .22]], { stroke: '#ff9a3d', lw: 4 }); p.ln([[w * .4, h * .2], [w * .28, h * .3], [w * .3, h * .42]], { stroke: '#ff9a3d', lw: 4 }); return { nose: 'none', fangs: 1 }; },
  alien(p, w, h, s, st) { [-.3, 0, .3].forEach((k, i) => { const g = Math.sin(st.t * 3 + i) * 6; p.cv([[w * k, -h * .4], [w * k * 1.3 + g, -h * .66], [w * k * 1.8 + g, -h * .8]], { lw: 5 }); p.el(w * k * 1.8 + g, -h * .84, 9, 9, { fill: s.trim }); }); p.bl([[-w * .54, 0], [-w * .34, -h * .48], [w * .34, -h * .48], [w * .54, 0], [w * .4, h * .46], [-w * .4, h * .46]], { fill: s.skin }); return { nose: 'none', eyes3: 1 }; },
  dragon(p, w, h, s) { [-1, 1].forEach(k => { p.d(`M${k * w * .18} ${-h * .4} C${k * w * .2} ${-h * .74} ${k * w * .36} ${-h * .86} ${k * w * .5} ${-h * .84} C${k * w * .44} ${-h * .66} ${k * w * .46} ${-h * .46} ${k * w * .42} ${-h * .3}Z`, { fill: s.trim }); p.bl([[k * w * .48, -h * .12], [k * w * .84, -h * .3], [k * w * .78, 0], [k * w * .5, h * .14]], { fill: s.inner || '#f1b26e' }); }); p.el(0, -h * .04, w * .52, h * .46, { fill: s.skin }); p.el(0, h * .22, w * .42, h * .26, { fill: T.light(s.skin, .25) }); [-1, 1].forEach(k => p.el(k * w * .13, h * .1, 4, 5, { fill: INK, ink: false })); return { nose: 'none', eyeY: -.14, mouthY: .28 }; },
  bird(p, w, h, s) { return HEADS.goose(p, w, h, s, { mouthOpen: 0 }); },
  basket(p, w, h, s) { p.d(`M${-w * .5} ${h * .5} C${-w * .62} ${-h * .5} ${-w * .3} ${-h * .8} 0 ${-h * .8} C${w * .3} ${-h * .8} ${w * .62} ${-h * .5} ${w * .5} ${h * .5}Z`, { fill: s.skin, sh: 12 }); for (let i = 0; i < 6; i++) p.cv([[-w * .5, h * (.36 - i * .2)], [0, h * (.44 - i * .2)], [w * .5, h * (.36 - i * .2)]], { lw: 2.5, a: .55 }); p.rc(-w * .34, -h * .1, w * .68, h * .17, { fill: '#241a1c', r: 6 }); return { slit: 1, eyeY: -.02, noMouth: 1, nose: 'none' }; },
};
T.HEADS = HEADS;

const mouthPath = {
  flat: (p, r) => p.cv([[-r * .5, 0], [0, 2], [r * .5, 0]], { lw: 4 }), smile: (p, r) => p.cv([[-r * .8, -r * .12], [0, r * .3], [r * .8, -r * .12]], { lw: 4 }),
  frown: (p, r) => p.cv([[-r * .62, r * .2], [0, -r * .12], [r * .62, r * .2]], { lw: 4 }), smirk: (p, r) => p.cv([[-r * .5, r * .1], [r * .2, r * .14], [r * .74, -r * .24]], { lw: 4 }),
  wobble: (p, r) => p.cv([[-r * .7, r * .12], [-r * .35, -r * .08], [0, r * .14], [r * .35, -r * .08], [r * .7, r * .12]], { lw: 4 }),
  o: (p, r) => p.el(0, r * .1, r * .34, r * .5, { fill: '#7c2430', sh: 3 }), smallo: (p, r) => p.el(0, 0, r * .17, r * .2, { fill: '#7c2430', sh: false }),
  grin: (p, r) => mo(p, r * .82, r * .72, 0), laugh: (p, r) => mo(p, r * 1.0, r * 1.0, 1), talk: (p, r) => mo(p, r * .55, r * .52, 0),
  cry: (p, r) => { const q = new Path2D(`M${-r * .8} ${r * .5} C${-r * .7} ${-r * .5} ${r * .7} ${-r * .5} ${r * .8} ${r * .5} C${r * .3} ${r * .26} ${-r * .3} ${r * .26} ${-r * .8} ${r * .5}Z`); p.shape(q, { fill: '#7c2430' }); },
  teeth: (p, r) => { p.rc(-r * .7, -r * .22, r * 1.4, r * .52, { fill: '#fffbef', r: r * .18, sh: false }); p.ln([[-r * .7, r * .04], [r * .7, r * .04]], { lw: 2.5 }); [-.35, 0, .35].forEach(k => p.ln([[r * k, -r * .22], [r * k, r * .3]], { lw: 2.5 })); },
  evil: (p, r) => { p.d(`M${-r * .9} ${-r * .3} C${-r * .4} ${r * .1} ${r * .4} ${r * .1} ${r * .9} ${-r * .3} C${r * .6} ${r * .66} ${-r * .6} ${r * .66} ${-r * .9} ${-r * .3}Z`, { fill: '#fffbef', sh: false }); [-.45, -.15, .15, .45].forEach(k => p.ln([[r * k, -r * .04], [r * k * .9, r * .36]], { lw: 2.5 })); },
};
const mo = (p, a, b, teeth) => { const q = new Path2D(`M${-a} ${-b * .3} C${-a * .4} ${-b * .12} ${a * .4} ${-b * .12} ${a} ${-b * .3} C${a * .9} ${b * .9} ${-a * .9} ${b * .9} ${-a} ${-b * .3}Z`); p.shape(q, { fill: '#7c2430', sh: false, ink: false }); p.clip(q, () => { p.el(0, b * .66, a * .6, b * .4, { fill: '#f07a78', ink: false }); if (teeth) p.rc(-a, -b * .5, a * 2, b * .42, { fill: '#fffbef', ink: false, sh: false }); }); p.shape(q, {}); };

function face(p, w, h, s, st, an) {
  const e = st.face, look = (st.look ?? .5), dx = (look * .10 + (an.dx || 0)) * w, eyeY = (an.eyeY ?? .02) * h + (st.lookY || 0) * h * .05, style = s.eyes?.style || 'round';
  const ew = w * ({ round: .115, tall: .098, sharp: .12, dot: .05, big: .15, soft: .11 }[style] ?? .11), eh = h * ({ round: .15, tall: .185, sharp: .125, dot: .07, big: .19, soft: .13 }[style] ?? .15), gap = w * (style === 'big' ? .185 : .19);
  const col = s.eyes?.color || '#4a2d1b', blink = st.blink, my = (an.mouthY ?? .3) * h, open = e.open < 0 ? e.open : Math.min(e.open, blink);
  if (e.blush && !an.screen && !an.slit) [-1, 1].forEach(k => p.el(dx + k * w * .29, eyeY + h * .2, w * .075, h * .045, { fill: '#f0705f', ink: false, sh: false, a: .38 * e.blush }));
  const glowEye = an.screen || an.slit || s.mask === 'cowl';
  (an.eyes3 ? [-1, 0, 1] : [-1, 1]).forEach(k => {
    const x = dx + k * (an.eyes3 ? gap * 1.35 : gap) * (1 - .06 * k * look), y = eyeY - (an.eyes3 && !k ? h * .1 : 0);
    if (glowEye) { const c = s.eyes?.color || '#9ff3ff';
      if (open === -1) p.cv([[x - ew, y + 5], [x, y - eh * .5], [x + ew, y + 5]], { stroke: c, lw: 6 }); else if (open <= .1) p.ln([[x - ew, y], [x + ew, y]], { stroke: c, lw: 6 });
      else if (an.screen) p.el(x, y, ew * .72 * (e.pupil < 1 ? 1.15 : 1), eh * .8 * Math.max(.2, open), { fill: c, ink: false, sh: false });
      else { const sl = e.slant * -.012 * k; p.pl([[x - ew, y - eh * (.4 - sl * 14 * .1) * open], [x + ew, y - eh * (.4 + sl * 14 * .1) * open], [x + ew * .7, y + eh * .34 * open], [x - ew * .7, y + eh * .34 * open]], { fill: c, ink: false, sh: false }); }
      return; }
    if (open === -1) p.cv([[x - ew, y + eh * .25], [x, y - eh * .45], [x + ew, y + eh * .25]], { lw: 5 });
    else if (open === -2) p.ln([[x - k * ew * .8, y - eh * .5], [x + k * ew * .6, y], [x - k * ew * .8, y + eh * .5]].map(q => [q[0], q[1]]), { lw: 5 });
    else if (open <= .12) p.cv([[x - ew, y + 1], [x, y + eh * .3], [x + ew, y + 1]], { lw: 5 });
    else if (style === 'dot') p.el(x, y, ew * 1.05, eh * open * 1.05, { fill: '#2a1a16', ink: false, sh: false });
    else {
      const q = new Path2D(); const hh = eh * Math.min(1.2, open);
      if (style === 'sharp') { q.moveTo(x - ew * 1.05, y - hh * (k < 0 ? .92 : .5)); q.lineTo(x + ew * 1.05, y - hh * (k < 0 ? .5 : .92)); q.quadraticCurveTo(x + ew, y + hh, x, y + hh); q.quadraticCurveTo(x - ew, y + hh, x - ew * 1.05, y - hh * (k < 0 ? .92 : .5)); } else q.ellipse(x, y, ew, hh, 0, 0, 7);
      p.shape(q, { fill: '#fffdf6', sh: false, lw: 3.5 });
      p.clip(q, () => { const px = x + ew * .3 * look + (st.eyeX || 0) * ew * .4, py = y + (st.lookY || 0) * eh * .4 + eh * .06, R = ew * .62 * e.pupil; p.el(px, py, R, R * 1.24, { fill: col, ink: false, sh: false }); p.el(px, py, R * .58, R * .74, { fill: '#1d1216', ink: false, sh: false }); p.el(px - R * .3, py - R * .45, R * .3, R * .34, { fill: '#fff', ink: false, sh: false }); });
      const lid = new Path2D(); if (style === 'sharp') { lid.moveTo(x - ew * 1.12, y - hh * (k < 0 ? .98 : .42)); lid.lineTo(x + ew * 1.12, y - hh * (k < 0 ? .42 : .98)); } else lid.ellipse(x, y, ew, hh, 0, Math.PI * 1.1, Math.PI * 1.9); p.shape(lid, { lw: 6 });
      if (s.lashes) p.ln([[x + k * ew, y - hh * .3], [x + k * ew * 1.35, y - hh * .62]], { lw: 4 });
    }
    if (s.brows !== false && !an.beak) an.brows.push(() => { const by = y - eh * 1.36 - e.lift * h * .1, a = e.slant * k; p.at(x, by, { rot: a }, () => p.ln([[-ew * .95, 0], [ew * .95, 0]], { lw: s.brows === 'thick' ? 11 : 6, stroke: s.browColor || T.dark(s.hair?.color || '#3a2620', .15) })); });
  });
  const ny = (an.noseY ?? .15) * h, nx = dx * 1.5;
  switch (an.nose) {
    case 'dot': p.cv([[nx - 2, ny - 5], [nx + 6, ny + 1], [nx - 1, ny + 4]], { lw: 3.5 }); break;
    case 'long': p.d(`M${nx - 4} ${ny - 16} C${nx + 24} ${ny - 4} ${nx + 26} ${ny + 14} ${nx - 4} ${ny + 8}`, { fill: s.skin }); break;
    case 'round': p.el(nx + 2, ny, w * .085, h * .075, { fill: T.mix(s.skin, '#e8745c', .35), lw: 3 }); break;
    case 'wide': p.el(nx, ny + 4, w * .13, h * .08, { fill: T.dark(s.skin, .12), lw: 3 }); break;
    case 'tri': p.pl([[nx - 8, ny - 4], [nx + 8, ny - 4], [nx, ny + 6]], { fill: '#d4605c', lw: 3, sh: false }); break;
    case 'big': p.el(nx, ny, w * .08, h * .06, { fill: '#33222a', lw: 3 }); break;
    case 'beak': p.pl([[nx - 13, ny - 8], [nx + 13, ny - 8], [nx + 2, ny + 22 + st.mouthOpen * 6]], { fill: '#f2a53a', lw: 3 }); break;
  }
  if (s.face?.freckles) [-1, 1].forEach(k => [[0, 0], [9, 5], [-8, 6]].forEach(q => p.el(dx + k * w * .27 + q[0], h * .19 + q[1], 2.4, 2.4, { fill: T.dark(s.skin, .4), ink: false, sh: false })));
  if (s.face?.wrinkles) [-1, 1].forEach(k => p.cv([[dx + k * w * .14, h * .18], [dx + k * w * .24, h * .25], [dx + k * w * .25, h * .32]], { lw: 2.5, a: .6 }));
  if (s.face?.scar) { p.ln([[dx + w * .22, h * .16], [dx + w * .34, h * .3]], { lw: 4, stroke: '#b5564b' }); p.ln([[dx + w * .24, h * .27], [dx + w * .32, h * .19]], { lw: 3, stroke: '#b5564b' }); }
  if (!an.noMouth && s.mask !== 'lower') {
    let m = e.mouth; if (st.mouthOpen > .5) m = m === 'laugh' || m === 'cry' ? m : 'talk'; else if (st.talking && ['grin', 'o', 'talk'].includes(m)) m = m === 'grin' ? 'smile' : 'smallo';
    p.at(dx * 1.15, my, { s: an.screen ? .8 : 1 }, () => { if (an.screen) { const c = s.eyes?.color || '#9ff3ff'; const r = w * .15; if (['talk', 'o', 'laugh', 'grin', 'cry'].includes(m)) p.rc(-r * .7, -r * .3, r * 1.4, r * .8, { fill: c, ink: false, r: 8, sh: false }); else p.cv(m === 'frown' || m === 'wobble' ? [[-r, r * .3], [0, -r * .1], [r, r * .3]] : m === 'flat' ? [[-r, 0], [0, 0], [r, 0]] : [[-r, -r * .1], [0, r * .4], [r, -r * .1]], { stroke: c, lw: 6 }); } else (mouthPath[m] || mouthPath.flat)(p, w * .15); });
    if (an.tusks) [-1, 1].forEach(k => p.pl([[dx + k * w * .2 - 7, my + 6], [dx + k * w * .2 + 7, my + 6], [dx + k * w * .22, my - 18]], { fill: '#fff6dc', lw: 3 })); if (an.fangs) [-1, 1].forEach(k => p.pl([[dx + k * w * .08 - 4, my], [dx + k * w * .08 + 4, my], [dx + k * w * .08, my + 11]], { fill: '#fff6dc', lw: 2 }));
  }
  const hc = s.hair?.color || '#4b3428';
  if (s.beard === 'long') p.d(`M${-w * .42} ${h * .14} C${-w * .3} ${h * .34} ${dx - w * .1} ${h * .22} ${dx} ${h * .24} C${dx + w * .1} ${h * .22} ${w * .3} ${h * .34} ${w * .44} ${h * .14} C${w * .5} ${h * .7} ${w * .16} ${h * 1.12} ${dx} ${h * 1.18} C${-w * .16} ${h * 1.12} ${-w * .48} ${h * .7} ${-w * .42} ${h * .14}Z`, { fill: s.beardColor || hc });
  if (s.beard === 'full') p.d(`M${-w * .5} ${-h * .02} C${-w * .36} ${h * .2} ${dx - w * .18} ${h * .14} ${dx} ${h * .2} C${dx + w * .18} ${h * .14} ${w * .4} ${h * .2} ${w * .5} ${-h * .02} C${w * .56} ${h * .5} ${w * .26} ${h * .72} 0 ${h * .7} C${-w * .26} ${h * .72} ${-w * .56} ${h * .5} ${-w * .5} ${-h * .02}Z`, { fill: s.beardColor || hc });
  if (s.beard === 'goatee') p.pl([[dx - 12, h * .42], [dx + 12, h * .42], [dx + 2, h * .66]], { fill: s.beardColor || hc });
  if (s.beard) p.at(dx * 1.1, my + 4, {}, () => { if (st.mouthOpen > .5 && s.beard !== 'goatee') mouthPath.talk(p, w * .13); });
  if (s.beard === 'moustache' || s.moustache) [-1, 1].forEach(k => p.d(`M${dx} ${h * .22} C${dx + k * w * .1} ${h * .14} ${dx + k * w * .26} ${h * .2} ${dx + k * w * .38} ${h * .1} C${dx + k * w * .36} ${h * .3} ${dx + k * w * .12} ${h * .34} ${dx} ${h * .25}Z`, { fill: s.beardColor || hc, lw: 3 }));
  if (e.tears) [-1, 1].forEach(k => { const x = dx + k * gap, y0 = eyeY + eh * .7, L = h * .34 * Math.min(1.2, e.tears); p.c.save(); p.rc(x - 6 * e.tears, y0, 12 * e.tears, L, { fill: 'rgba(150,215,255,.85)', r: 7, stroke: '#5aa7d6', lw: 2.5, sh: false }); const f = (st.t * 1.3 + (k > 0 ? .5 : 0)) % 1; p.el(x + k * 3, y0 + L + f * h * .3, 6, 9, { fill: '#a9defc', stroke: '#5aa7d6', lw: 2.5, sh: false, a: 1 - f }); p.c.restore(); });
  if (e.sweat) p.d(`M${w * .42} ${-h * .34} c-10 16 -10 24 0 26 c10 -2 10 -10 0 -26Z`, { fill: '#a9defc', stroke: '#5aa7d6', lw: 2.5 });
}
const MASK = {
  domino: (p, w, h, s, dx, y) => p.d(`M${dx - w * .42} ${y - h * .14} C${dx - w * .2} ${y - h * .24} ${dx + w * .2} ${y - h * .24} ${dx + w * .42} ${y - h * .14} C${dx + w * .4} ${y + h * .2} ${dx + w * .12} ${y + h * .18} ${dx} ${y + h * .06} C${dx - w * .12} ${y + h * .18} ${dx - w * .4} ${y + h * .2} ${dx - w * .42} ${y - h * .14}Z`, { fill: s.maskColor }),
  lower: (p, w, h, s) => p.d(`M${-w * .5} ${h * .08} C${-w * .2} ${h * .2} ${w * .2} ${h * .2} ${w * .5} ${h * .08} C${w * .48} ${h * .4} ${w * .24} ${h * .54} 0 ${h * .54} C${-w * .24} ${h * .54} ${-w * .48} ${h * .4} ${-w * .5} ${h * .08}Z`, { fill: s.maskColor }),
  cowl: (p, w, h, s) => p.d(`M${-w * .54} ${h * .2} C${-w * .6} ${-h * .76} ${w * .6} ${-h * .76} ${w * .54} ${h * .2} C${w * .3} ${h * .1} ${-w * .3} ${h * .1} ${-w * .54} ${h * .2}Z`, { fill: s.maskColor }),
};
const HAT = {
  cap: (p, w, h, c, t) => { p.d(`M${-w * .54} ${-h * .18} C${-w * .56} ${-h * .82} ${w * .56} ${-h * .82} ${w * .54} ${-h * .18}Z`, { fill: c }); p.d(`M${-w * .1} ${-h * .2} C${w * .3} ${-h * .34} ${w * .8} ${-h * .24} ${w * .92} ${-h * .1} C${w * .6} ${-h * .1} ${w * .3} ${-h * .06} ${-w * .1} ${-h * .12}Z`, { fill: t }); },
  capBack: (p, w, h, c, t) => { p.d(`M${-w * .5} ${-h * .22} C${-w * .8} ${-h * .22} ${-w * .9} ${-h * .1} ${-w * .88} ${-h * .04} L${-w * .4} ${-h * .1}Z`, { fill: t }); p.d(`M${-w * .54} ${-h * .16} C${-w * .56} ${-h * .82} ${w * .56} ${-h * .82} ${w * .54} ${-h * .16}Z`, { fill: c }); },
  bandana: (p, w, h, c, t) => { p.d(`M${-w * .54} ${-h * .12} C${-w * .58} ${-h * .78} ${w * .58} ${-h * .78} ${w * .54} ${-h * .12} C${w * .3} ${-h * .24} ${-w * .3} ${-h * .24} ${-w * .54} ${-h * .12}Z`, { fill: c }); [[-.3, -.4], [0, -.48], [.3, -.38], [-.1, -.28], [.16, -.3]].forEach(q => p.el(q[0] * w, q[1] * h, 6, 6, { fill: t, ink: false })); p.bl([[-w * .5, -h * .16], [-w * .84, -h * .02], [-w * .74, h * .14], [-w * .5, -h * .06]], { fill: c }); },
  headcloth: (p, w, h, c, t) => { p.d(`M${-w * .54} ${-h * .3} C${-w * .2} ${-h * .4} ${w * .2} ${-h * .4} ${w * .54} ${-h * .3} L${w * .54} ${-h * .12} C${w * .2} ${-h * .22} ${-w * .2} ${-h * .22} ${-w * .54} ${-h * .12}Z`, { fill: c }); p.bl([[-w * .52, -h * .22], [-w * .92, -h * .34], [-w * .86, -h * .14]], { fill: c }); p.bl([[-w * .52, -h * .18], [-w * .86, h * .02], [-w * .72, h * .1]], { fill: t }); },
  turban: (p, w, h, c, t) => { p.d(`M${-w * .58} ${-h * .1} C${-w * .76} ${-h * .6} ${-w * .3} ${-h * .92} ${w * .06} ${-h * .88} C${w * .6} ${-h * .86} ${w * .74} ${-h * .4} ${w * .56} ${-h * .1} C${w * .3} ${-h * .26} ${-w * .3} ${-h * .26} ${-w * .58} ${-h * .1}Z`, { fill: c }); p.cv([[-w * .58, -h * .3], [-w * .1, -h * .6], [w * .3, -h * .84]], { lw: 3 }); p.cv([[-w * .4, -h * .2], [w * .16, -h * .46], [w * .56, -h * .6]], { lw: 3 }); p.cv([[w * .58, -h * .26], [w * .2, -h * .4], [-w * .2, -h * .72]], { lw: 3 }); if (t) p.el(0, -h * .44, 10, 12, { fill: t }); },
  straw: (p, w, h, c) => { p.el(0, -h * .3, w * .98, h * .16, { fill: c }); p.d(`M${-w * .5} ${-h * .32} C${-w * .3} ${-h * .84} ${w * .3} ${-h * .84} ${w * .5} ${-h * .32}Z`, { fill: c }); p.cv([[-w * .42, -h * .46], [0, -h * .4], [w * .42, -h * .46]], { lw: 8, stroke: '#a2503a' }); },
  cone: (p, w, h, c) => { p.d(`M${-w * .96} ${-h * .1} L0 ${-h * .92} L${w * .96} ${-h * .1} C${w * .4} ${h * .02} ${-w * .4} ${h * .02} ${-w * .96} ${-h * .1}Z`, { fill: c }); [-.5, -.2, .2, .5].forEach(k => p.ln([[w * k, -h * .06], [0, -h * .9]], { lw: 2, a: .5 })); },
  witch: (p, w, h, c, t) => { p.d(`M${-w * .4} ${-h * .4} C${-w * .3} ${-h * .8} ${-w * .3} ${-h * 1.2} ${-w * .6} ${-h * 1.34} C${-w * .1} ${-h * 1.4} ${w * .3} ${-h * .9} ${w * .44} ${-h * .4}Z`, { fill: c }); p.el(0, -h * .36, w * .84, h * .13, { fill: c, rot: -3 }); p.cv([[-w * .4, -h * .48], [0, -h * .42], [w * .42, -h * .5]], { lw: 11, stroke: t }); },
  top: (p, w, h, c, t) => { p.rc(-w * .36, -h * 1.12, w * .72, h * .74, { fill: c, r: 6 }); p.rc(-w * .36, -h * .58, w * .72, h * .14, { fill: t, r: 2 }); p.el(0, -h * .38, w * .68, h * .08, { fill: c }); },
  crown: (p, w, h, c, t) => { p.pl([[-.4, -.36], [-.48, -.8], [-.24, -.6], [0, -.94], [.24, -.6], [.48, -.8], [.4, -.36]].map(q => [q[0] * w, q[1] * h]), { fill: c }); p.el(0, -h * .5, 8, 9, { fill: t }); },
  captain: (p, w, h, c, t) => { p.d(`M${-w * .82} ${-h * .22} C${-w * .8} ${-h * .7} ${-w * .3} ${-h * .98} 0 ${-h * .8} C${w * .3} ${-h * .98} ${w * .8} ${-h * .7} ${w * .82} ${-h * .22} C${w * .4} ${-h * .4} ${-w * .4} ${-h * .4} ${-w * .82} ${-h * .22}Z`, { fill: c }); p.cv([[-w * .8, -h * .24], [0, -h * .4], [w * .8, -h * .24]], { lw: 8, stroke: t }); p.pl(T.starPts(0, -h * .6, 5, 15, 7), { fill: t, lw: 3 }); },
  peaked: (p, w, h, c, t) => { p.d(`M${-w * .5} ${-h * .3} C${-w * .8} ${-h * .8} ${w * .8} ${-h * .8} ${w * .5} ${-h * .3}Z`, { fill: c }); p.rc(-w * .5, -h * .38, w, h * .15, { fill: t, r: 4 }); p.d(`M${-w * .2} ${-h * .22} C${w * .2} ${-h * .26} ${w * .6} ${-h * .22} ${w * .66} ${-h * .1} C${w * .3} ${-h * .1} ${0} ${-h * .1} ${-w * .2} ${-h * .22}Z`, { fill: '#2d2430' }); p.el(w * .06, -h * .54, 9, 9, { fill: '#f1c24b' }); },
  helmet: (p, w, h, c, t) => { p.d(`M${-w * .6} ${h * .1} C${-w * .72} ${-h * .86} ${w * .72} ${-h * .86} ${w * .6} ${h * .1} L${w * .48} ${h * .06} C${w * .5} ${-h * .3} ${-w * .5} ${-h * .3} ${-w * .48} ${h * .06}Z`, { fill: c }); p.rc(-8, -h * .7, 16, h * .42, { fill: t, r: 6 }); },
  bubble: (p, w, h, c) => { p.el(0, 0, w * .76, h * .74, { fill: 'rgba(190,235,255,.20)', stroke: '#6b8fa6', lw: 5, sh: false }); p.shape(T.blob([[-w * .54, -h * .2], [-w * .42, -h * .46], [-w * .2, -h * .58]]), { stroke: 'rgba(255,255,255,.85)', lw: 9 }); p.rc(-w * .5, h * .56, w, h * .18, { fill: c, r: 10 }); },
  hood: (p, w, h, c) => { const q = new Path2D(`M${-w * .64} ${h * .5} C${-w * .82} ${-h * .5} ${-w * .3} ${-h * .84} ${w * .1} ${-h * .8} C${w * .7} ${-h * .74} ${w * .74} ${0} ${w * .6} ${h * .5} L${w * .44} ${h * .44} C${w * .6} ${-h * .1} ${w * .4} ${-h * .42} ${w * .02} ${-h * .42} C${-w * .4} ${-h * .42} ${-w * .56} ${-h * .1} ${-w * .42} ${h * .44}Z`); p.shape(q, { fill: c }); },
  flower: (p, w, h, c, t) => p.at(w * .36, -h * .38, {}, () => { for (let i = 0; i < 5; i++) p.at(0, 0, { rot: i * 72 }, () => p.el(0, -13, 9, 13, { fill: c, lw: 3 })); p.el(0, 0, 7, 7, { fill: t, lw: 2 }); }),
  phones: (p, w, h, c) => { p.shape(T.blob([[-w * .54, 0], [-w * .4, -h * .56], [w * .4, -h * .56], [w * .54, 0]]), { lw: 11 }); [-1, 1].forEach(k => p.rc(k * w * .56 - 11, -h * .14, 22, h * .34, { fill: c, r: 10 })); },
  leaf: (p, w, h, c, t) => { p.d(`M${-w * .7} ${-h * .14} C${-w * .5} ${-h * .8} ${w * .3} ${-h * .96} ${w * .84} ${-h * .4} C${w * .5} ${-h * .3} ${0} ${-h * .2} ${-w * .7} ${-h * .14}Z`, { fill: c }); p.cv([[-w * .6, -h * .2], [0, -h * .5], [w * .7, -h * .42]], { lw: 3, stroke: t }); },
};
T.HAT = HAT;

function torso(p, s, m, tp, bt, mirrored) {
  const { sh, hp, th } = m, a = sh / 2, b = hp / 2, T0 = -th, sty = tp.style || 'tee', c = tp.color, t = tp.trim || '#fff6e6', long = ['robe', 'coat', 'dress', 'kurta', 'gown'].includes(sty), ext = long ? m.leg * ({ gown: .92, robe: .62, coat: .58, dress: .3, kurta: .34 }[sty]) : 0, fl = long ? b * ({ gown: .9, robe: .3, coat: .34, dress: .5, kurta: .16 }[sty]) : 0;
  const q = new Path2D(`M${-a * .52} ${T0 - 3} C${-a * .9} ${T0} ${-a * 1.02} ${T0 + th * .1} ${-a} ${T0 + th * .3} C${-a * .96} ${T0 + th * .6} ${-b * 1.05} ${-th * .3} ${-b - fl * .3} 0 L${-b - fl} ${ext + 4} Q0 ${ext + (long ? 14 : 8)} ${b + fl} ${ext + 4} L${b + fl * .3} 0 C${b * 1.05} ${-th * .3} ${a * .96} ${T0 + th * .6} ${a} ${T0 + th * .3} C${a * 1.02} ${T0 + th * .1} ${a * .9} ${T0} ${a * .52} ${T0 - 3} Q0 ${T0 + 6} ${-a * .52} ${T0 - 3}Z`);
  p.shape(q, { fill: c, sh: 11 });
  p.clip(q, () => {
    const inkless = { ink: false, sh: false };
    if (tp.stripes) for (let i = 1; i < 7; i++) p.rc(-a - 20, T0 + i * th / 5 - 5, a * 2 + 40, 10, { fill: tp.stripes, ...inkless });
    if (tp.plate) p.pl([[-a, T0 + th * .06], [a, T0 + th * .06], [a * .82, T0 + th * .52], [0, T0 + th * .66], [-a * .82, T0 + th * .52]], { fill: tp.plate, lw: 3.5 });
    if (tp.panel) p.pl([[-a * .42, T0 - 6], [a * .42, T0 - 6], [b * .5, 10], [-b * .5, 10]], { fill: tp.panel, lw: 3 });
    if (tp.belly) p.el(4, -th * .38, b * .82, th * .44, { fill: tp.belly, lw: 3, sh: 5 });
    if (sty === 'robe' || sty === 'gi') { p.ln([[-a * .5, T0 - 4], [a * .3, -th * .16]], { lw: 15, stroke: INK }); p.ln([[-a * .5, T0 - 4], [a * .3, -th * .16]], { lw: 9, stroke: t }); p.ln([[a * .5, T0 - 4], [-a * .02, T0 + th * .46]], { lw: 15, stroke: INK }); p.ln([[a * .5, T0 - 4], [-a * .02, T0 + th * .46]], { lw: 9, stroke: t }); }
    if (['coat', 'jacket', 'shirt', 'uniform'].includes(sty)) { if (tp.inner) p.pl([[-a * .36, T0 - 8], [a * .36, T0 - 8], [0, T0 + th * .62]], { fill: tp.inner, lw: 3 }); p.ln([[0, T0 + th * (tp.inner ? .6 : .1)], [0, ext + 10]], { lw: 3 }); for (let i = 0; i < 3; i++) p.el(9, T0 + th * (.5 + i * .2), 3.5, 3.5, { fill: t, lw: 2, sh: false }); }
    if (sty === 'kurta') { p.ln([[0, T0], [0, T0 + th * .5]], { lw: 10, stroke: t }); p.rc(-b * 2, ext - 8, b * 4, 14, { fill: t, ...inkless }); }
    if (sty === 'dungaree') { p.rc(-a * .52, T0 + th * .42, a * 1.04, th, { fill: t, r: 8, lw: 3.5 }); [-1, 1].forEach(k => p.ln([[k * a * .42, T0 - 4], [k * a * .42, T0 + th * .46]], { lw: 11, stroke: t })); }
    if (sty === 'apron') p.rc(-b * .78, T0 + th * .34, b * 1.56, th, { fill: t, r: 14, lw: 3.5 });
    if (tp.sash) { p.pl([[-a, T0 - 4], [-a * .55, T0 - 8], [b * 1.1, -th * .1], [b * .8, 6]], { fill: tp.sash, lw: 3 }); }
  });
  if (['shirt', 'dress', 'dungaree', 'uniform'].includes(sty) && tp.collar !== false) [-1, 1].forEach(k => p.pl([[0, T0 + 4], [k * a * .5, T0 - 6], [k * a * .52, T0 + 14], [k * a * .2, T0 + 24]], { fill: tp.collar || '#fffaf0', lw: 3.5 }));
  if (sty === 'hoodie') { p.d(`M${-a * .66} ${T0 + 4} C${-a * .4} ${T0 + 26} ${a * .4} ${T0 + 26} ${a * .66} ${T0 + 4} C${a * .4} ${T0 - 12} ${-a * .4} ${T0 - 12} ${-a * .66} ${T0 + 4}Z`, { fill: T.dark(c, .12) }); p.d(`M${-b * .6} ${-th * .1} L${-b * .42} ${-th * .36} L${b * .42} ${-th * .36} L${b * .6} ${-th * .1}Z`, { fill: T.dark(c, .06), lw: 3 }); }
  if (tp.belt) { p.rc(-b * 1.08, -14, b * 2.16, 17, { fill: tp.belt, r: 4, lw: 3.5 }); if (tp.buckle) p.rc(-9, -16, 18, 21, { fill: tp.buckle, r: 4, lw: 3 }); }
  if (tp.belt && (sty === 'gi' || sty === 'robe')) { p.pl([[b * .3, 0], [b * .52, 0], [b * .62, 40], [b * .36, 38]], { fill: tp.belt, lw: 3 }); }
  if (tp.emblem) p.at(4, T0 + th * .36, { s: sh / 92, flip: mirrored }, () => T.emblem(p, tp.emblem, tp.emblemColor || t));
  if (tp.shell) { const g = new Path2D(); g.ellipse(4, -th * .42, b * .74, th * .42, 0, 0, 7); p.shape(g, { fill: tp.shell, lw: 3 }); [.22, .42, .62].forEach(k => p.ln([[-b * .6, -th * k], [b * .7, -th * k]], { lw: 2.5, a: .5 })); }
}
T.emblem = (p, k, c) => { const o = { fill: c, lw: 3, sh: 3 }; ({
  kite: () => { p.pl([[0, -24], [18, -2], [0, 24], [-18, -2]], o); p.ln([[0, -24], [0, 24]], { lw: 2.5 }); p.ln([[-18, -2], [18, -2]], { lw: 2.5 }); }, drop: () => p.d('M0 -24 C16 -2 18 8 12 16 C6 24 -6 24 -12 16 C-18 8 -16 -2 0 -24Z', o),
  zig: () => p.pl([[-20, -8], [-7, -20], [-2, -4], [9, -16], [20, 6], [8, 0], [3, 18], [-6, 4], [-13, 10]], o), mountain: () => p.pl([[-26, 16], [-8, -16], [2, 0], [10, -10], [26, 16]], o),
  sun: () => { p.pl(T.starPts(0, 0, 10, 24, 15), o); p.el(0, 0, 9, 9, { fill: '#fff6dc', lw: 2 }); }, flower: () => { for (let i = 0; i < 5; i++) p.at(0, 0, { rot: i * 72 }, () => p.el(0, -13, 7, 12, o)); p.el(0, 0, 6, 6, { fill: '#f1c24b', lw: 2 }); },
  star: () => p.pl(T.starPts(0, 0, 5, 23, 10), o), moon: () => p.d('M6 -22 A22 22 0 1 0 20 12 A18 18 0 0 1 6 -22Z', o), lamp: () => { p.rc(-11, -14, 22, 28, { ...o, r: 9 }); p.ln([[0, -14], [0, -24]], { lw: 4 }); }, gear: () => { p.pl(T.starPts(0, 0, 9, 24, 17), o); p.el(0, 0, 8, 8, { fill: '#3b3038', lw: 2 }); },
  dial: () => { p.el(0, 0, 21, 21, { fill: '#fffaf0', lw: 3.5 }); p.ln([[0, 0], [9, -11]], { lw: 4, stroke: '#d8503c' }); [0, 60, 120, 180, 240, 300].forEach(a => p.at(0, 0, { rot: a }, () => p.ln([[0, -17], [0, -13]], { lw: 2.5 }))); }, leaf: () => p.d('M-18 14 C-22 -12 0 -24 20 -20 C22 4 6 22 -18 14Z', o), swirl: () => { const q = []; for (let i = 0; i < 30; i++) q.push([Math.cos(i * .5) * i * .75, Math.sin(i * .5) * i * .75]); p.cv(q, { lw: 6, stroke: c }); },
  heart: () => p.d('M0 18 C-32 -4 -16 -26 0 -10 C16 -26 32 -4 0 18Z', o), num9: () => p.tx('9', 0, 0, { size: 44, fill: c, lw: 6 }), key: () => { p.el(-8, 0, 10, 10, o); p.ln([[2, 0], [22, 0], [22, 9]], { lw: 5 }); }, feather: () => { p.d('M-14 20 C-20 -8 4 -26 18 -24 C18 -4 4 14 -14 20Z', o); p.ln([[-16, 24], [12, -16]], { lw: 2.5 }); },
}[k] || (() => {}))(); };

// Draw one character. st: {x,y,s,facing,pose,face,t,look,lookY,blink,mouthOpen,talking,hold,holdArgs,alpha}
T.metrics = s => { const b = BUILD[s.build || 'kid'], k = s.prop || {}; const m = { w: b[0], h: b[1], nk: b[2], th: b[3], sh: b[4], hp: b[5], leg: b[6], u: b[7], f: b[8], aw: b[9], lw: b[10] }; for (const q in k) m[q] = m[q] * k[q]; m.H = m.leg + m.th + m.nk + m.h; return m; };
T.drawChar = (p, s, st) => {
  const m = T.metrics(s), ps = st.pose, c = p.c, top = s.top || { color: '#ccc' }, bot = s.bottom || { style: 'pants', color: '#446' }, skin = s.skin || '#f3c9a0', limbSkin = s.limb || skin, sway = Math.sin(st.t * 2.1 + (st.ph || 0)) * 6, sc = (st.s || 1) * (s.size || 1);
  const lying = T.clamp((Math.abs(ps.rot) - 60) / 24), lifted = T.lerp(ps.dy * m.leg, m.leg - Math.max(m.sh * .5, m.w * .4), lying);
  // contact shadow
  if (!st.noShadow) p.el(st.x, st.y + 4, m.hp * .95 * sc * (ps.rot ? 1.5 : 1) * (lifted < 0 ? .7 : 1), 13 * sc, { fill: 'rgba(60,30,20,.28)', ink: false, sh: false });
  c.save(); c.translate(st.x + ps.dx * m.H * .3 * (st.facing || 1), st.y); c.scale(sc * (st.facing || 1), sc); if (st.alpha != null) c.globalAlpha *= st.alpha;
  c.translate(lying * (m.H * .5 - m.leg) * -Math.sign(ps.rot), -m.leg + lifted); if (ps.rot) c.rotate(T.rad(ps.rot)); // origin = hip
  if (ps.anim === 'sleep' && lying > .9) p.rc(-m.w * .5, -m.th - m.nk - m.h * 1.02, m.w * .5, m.h * 1.14, { fill: '#fffaf0', r: 22 });
  const hipR = [m.hp * .27, 0], hipL = [-m.hp * .27, 0];
  const lean = T.rad(ps.lean), toW = (x, y) => [x * Math.cos(lean) - y * Math.sin(lean), x * Math.sin(lean) + y * Math.cos(lean)];
  const br = 1 + (ps.breath || 0), shY = (-m.th + m.th * .15) * br;
  if (s.cape || s.wings || s.tail || s.pack || s.shellBack) { c.save(); c.rotate(lean);
    if (s.wings) [-1, 1].forEach(k => p.at(k * m.sh * .2, -m.th * .7, { rot: k * (Math.sin(st.t * (s.wings.flap || 3)) * 9 - 8) }, () => s.wings.style === 'kite' ? (p.pl([[0, -20], [k * 190, -96], [k * 146, 26], [k * 30, 70]], { fill: s.wings.color }), p.ln([[0, -8], [k * 150, 6]], { lw: 4 }), p.pl([[k * 60, -44], [k * 190, -96], [k * 146, 26]], { fill: s.wings.trim, lw: 3.5 })) : p.d(`M0 0 C${k * 40} -90 ${k * 130} -110 ${k * 160} -90 C${k * 130} -60 ${k * 150} -30 ${k * 120} 0 C${k * 90} -16 ${k * 90} 20 ${k * 60} 26 C${k * 50} 6 ${k * 20} 16 0 30Z`, { fill: s.wings.color })));
    if (s.tail) p.at(-m.hp * .3, -10, {}, () => { const q = [[0, 0], [-40, 20], [-86, -6 + sway], [-100, -58 + sway * 1.6]]; if (s.tail.style === 'bushy') p.bl([[0, 6], [-50, 22], [-104, -10 + sway], [-112, -72 + sway], [-84, -92 + sway], [-62, -40 + sway], [-20, -16]], { fill: s.tail.color }); else { p.cv(q, { lw: (s.tail.w || 16) + 7 }); p.cv(q, { lw: s.tail.w || 16, stroke: s.tail.color }); } if (s.tail.rings) [.45, .7].forEach(k => p.el(-104 * k, -34 * k + sway * k, 11, 16, { fill: '#3d3a44', ink: false, rot: 40 })); });
    if (s.cape) { const L = m.th + m.leg * (s.cape.len || .7), a = m.sh * .5; p.d(`M${-a * .8} ${-m.th} C${-a * 1.5} ${-m.th * .4} ${-a * 1.7 + sway} ${L * .1} ${-a * 1.9 + sway * 2.4} ${L - m.th} Q${-a * .9 + sway * 2} ${L - m.th - 16} ${sway * 1.4} ${L - m.th + 6} Q${a * .7 + sway} ${L - m.th - 14} ${a * 1.45 + sway * 1.4} ${L - m.th} C${a * 1.4} ${L * .1} ${a * 1.3} ${-m.th * .4} ${a * .8} ${-m.th}Z`, { fill: s.cape.color, sh: 14 }); if (s.cape.tear) p.pl([[-a * 1.2 + sway * 2, L - m.th + 10], [-a * .8 + sway * 2, L - m.th - 50], [-a * .5 + sway * 2, L - m.th + 10]], { fill: 'rgba(40,20,30,.4)', ink: false }); }
    if (s.shellBack) p.el(-m.hp * .14, -m.th * .46, m.hp * .84, m.th * .66, { fill: s.shellBack, sh: 12 });
    if (s.pack) { p.rc(-m.sh * .78, -m.th * .92, m.sh * .9, m.th * .84, { fill: s.pack, r: 16 }); }
    c.restore(); }
  // hair behind the head is drawn before the body
  const nk = toW(0, -m.th * br), tilt = lean * .5 + T.rad(ps.tilt), headAt = fn => { c.save(); c.translate(nk[0], nk[1]); c.rotate(tilt); c.translate(0, -m.nk - m.h * .46); fn(); c.restore(); };
  const hair = s.hair && HAIR[s.hair.style], hairO = s.hair && { fill: s.hair.color, sh: 8 };
  if (hair?.b) headAt(() => hair.b(p, m.w, m.h, hairO, sway));
  // legs
  const shoe = s.shoes || '#5a3a2c', legCol = ['pants', 'baggy', 'suit'].includes(bot.style) ? bot.color : (s.socks || limbSkin), baggy = bot.style === 'baggy' ? 1.35 : 1;
  const gk = { gown: .25, robe: .6, coat: .8 }[top.style] ?? 1;
  const leg = (hip, side, a0) => { const ang = ps.rot ? a0 : a0.map(v => v * gk), j = joint(hip[0], hip[1], side, ang[0], ang[1], m.leg * .48, m.leg * .44); limb(p, j, m.lw * baggy, legCol); if (bot.style === 'baggy') limb(p, [j[1], [(j[1][0] + j[2][0]) / 2, (j[1][1] + j[2][1]) / 2], j[2]], m.lw * .7, legCol);
    if (bot.style === 'shorts') { const k = [hip, [(hip[0] + j[1][0]) / 2, (hip[1] + j[1][1]) / 2], [T.lerp(hip[0], j[1][0], .8), T.lerp(hip[1], j[1][1], .8)]]; limb(p, k, m.lw * 1.36, bot.color); }
    if (s.boots) limb(p, [[T.lerp(j[1][0], j[2][0], .35), T.lerp(j[1][1], j[2][1], .35)], [T.lerp(j[1][0], j[2][0], .6), T.lerp(j[1][1], j[2][1], .6)], j[2]], m.lw * 1.16, s.boots);
    const fr = ps.rot ? 0 : T.clamp(-j[3] * .35, -40, 40); p.at(j[2][0], j[2][1], { rot: side * 0 + fr }, () => s.feet === 'claw' ? [-14, 0, 14].forEach(k => p.el(k * m.lw / 32 + 4, m.lw * .24, m.lw * .28, m.lw * .32, { fill: shoe })) : p.d(`M${-m.lw * .72} ${m.lw * .46} C${-m.lw * .84} ${-m.lw * .34} ${m.lw * .3} ${-m.lw * .5} ${m.lw * .8} ${-m.lw * .06} C${m.lw * 1.3} ${m.lw * .06} ${m.lw * 1.34} ${m.lw * .46} ${m.lw * 1.1} ${m.lw * .46}Z`, { fill: s.boots || shoe, sh: 5 })); };
  leg(hipL, -1, ps.lL); leg(hipR, 1, ps.lR);
  // hips
  if (['shorts', 'pants', 'baggy', 'suit'].includes(bot.style)) p.d(`M${-m.hp * .5} -16 L${m.hp * .5} -16 L${m.hp * .52} ${m.lw * .5} Q0 ${m.lw * .9} ${-m.hp * .52} ${m.lw * .5}Z`, { fill: bot.color });
  if (bot.style === 'skirt') p.d(`M${-m.hp * .5} -14 L${m.hp * .5} -14 L${m.hp * .86} ${m.leg * .42} Q0 ${m.leg * .5} ${-m.hp * .86} ${m.leg * .42}Z`, { fill: bot.color });
  const arm = (side, ang, hk, z) => { const sx = side * (m.sh * .5 - m.aw * .22), S = toW(sx, shY), extra = side * ps.lean; const up = T.clamp((ang[0] - 95) / 45), toFace = T.clamp((-ang[1] - 125) / 35), big = T.clamp(m.w / m.sh - .75, 0, 1.1), k = 1 + big * .75 * up; const j = joint(S[0], S[1], side, ang[0] - extra * .5 - up * big * 16, ang[1], m.u * k, m.f * (k + toFace * (.5 + big * .3))); const sl = top.sleeve ?? 'long', sc2 = top.sleeveColor || top.color;
    if (sl === 'none') limb(p, j, m.aw, limbSkin); else if (sl === 'short') { limb(p, j, m.aw * .94, limbSkin); limb(p, [j[0], [T.lerp(j[0][0], j[1][0], .4), T.lerp(j[0][1], j[1][1], .4)], [T.lerp(j[0][0], j[1][0], .74), T.lerp(j[0][1], j[1][1], .74)]], m.aw * 1.24, sc2); } else limb(p, j, m.aw * (sl === 'wide' ? 1.5 : 1.12), sc2);
    if (s.gloves || s.cuff) limb(p, [[T.lerp(j[1][0], j[2][0], .5), T.lerp(j[1][1], j[2][1], .5)], [T.lerp(j[1][0], j[2][0], .7), T.lerp(j[1][1], j[2][1], .7)], [T.lerp(j[1][0], j[2][0], .92), T.lerp(j[1][1], j[2][1], .92)]], m.aw * 1.2, s.cuff || s.gloves);
    const dir = j[3], isHold = side > 0 && st.hold; const hx = j[2][0], hy = j[2][1];
    if (isHold) { const pr = T.PROPS[st.hold]; if (pr) p.at(hx + Math.sin(T.rad(dir)) * m.aw * .5, hy + Math.cos(T.rad(dir)) * m.aw * .5, { s: (st.holdScale || 1) * m.aw / 21, flip: (st.facing || 1) < 0 && pr.noflip }, () => pr.draw(p, st.holdArgs || {}, st)); }
    hand(p, hx, hy, dir, isHold ? 'fist' : hk, m.aw * .62, s.gloves || limbSkin, side); return j; };
  const behind = ps.anim === 'walk' || ps.anim === 'run'; if (behind) arm(-1, ps.aL, ps.hL);
  const deep = side => { const a = side < 0 ? ps.aL : ps.aR; return a[1] < -60 || a[1] > 80 || a[0] > 100; };
  if (!behind && !deep(-1)) arm(-1, ps.aL, ps.hL);
  if (!deep(1) && !st.hold) arm(1, ps.aR, ps.hR);
  c.save(); c.rotate(lean); c.scale(1, br); if (m.nk > 2) p.rc(-m.w * .11, -m.th - m.nk - 14, m.w * .22, m.nk + 26, { fill: skin, r: 6 }); torso(p, s, m, top, bot, (st.facing || 1) < 0); if (s.pack) [-1, 1].forEach(k => p.ln([[k * m.sh * .3, -m.th], [k * m.sh * .36, -m.th * .3]], { lw: 9, stroke: T.dark(s.pack, .2) }));
  if (s.scarf) { p.bl([[-m.sh * .3, -m.th + 6], [-m.sh * .9, -m.th + 24 + sway], [-m.sh * 1.36 + sway, -m.th + 62 + sway * 2], [-m.sh * 1.1, -m.th + 80 + sway], [-m.sh * .66, -m.th + 48], [-m.sh * .16, -m.th + 24]], { fill: s.scarf }); } c.restore();
  if (s.pauldrons) [-1, 1].forEach(k => { const q = toW(k * m.sh * .5, shY - 4); p.el(q[0], q[1], m.aw * 1.05, m.aw * .85, { fill: s.pauldrons }); });
  // head
  headAt(() => { const an = (HEADS[s.head || 'human'])(p, m.w, m.h, { ...s, skin, trim: s.trim || '#c9a24a' }, st) || {}; an.brows = []; const dx = (st.look ?? .5) * .1 * m.w;
    if (s.mask && MASK[s.mask]) MASK[s.mask](p, m.w, m.h, s, dx, (an.eyeY ?? .02) * m.h);
    face(p, m.w, m.h, { ...s, skin }, st, an);
    if (s.glasses) { const g = m.w * .19, R = m.w * .145, y = (an.eyeY ?? .02) * m.h; [-1, 1].forEach(k => s.glasses.style === 'square' ? p.rc(dx + k * g - R, y - R * .9, R * 2, R * 1.8, { stroke: s.glasses.color, lw: 5, r: 7 }) : p.el(dx + k * g, y, R, R * 1.08, { stroke: s.glasses.color, lw: 5 })); p.ln([[dx - g + R, y], [dx + g - R, y]], { stroke: s.glasses.color, lw: 5 }); if (s.glasses.tint) [-1, 1].forEach(k => p.el(dx + k * g, y, R, R * 1.08, { fill: s.glasses.tint, ink: false, sh: false, a: .5 })); }
    if (s.monocle) { const y = (an.eyeY ?? .02) * m.h; p.el(dx + m.w * .19, y, m.w * .15, m.w * .16, { stroke: s.monocle, lw: 5 }); p.cv([[dx + m.w * .3, y + 14], [m.w * .46, m.h * .3], [m.w * .36, m.h * .52]], { stroke: s.monocle, lw: 3 }); }
    if (s.patch) { const y = (an.eyeY ?? .02) * m.h; p.ln([[-m.w * .5, y - 26], [m.w * .5, y - 4]], { lw: 5 }); p.el(dx - m.w * .19, y, m.w * .15, m.h * .15, { fill: '#2d2430' }); }
    if (hair?.f) hair.f(p, m.w, m.h, hairO, sway); if (s.hat?.style !== 'hood') an.brows.forEach(f => f());
    if (s.hat && HAT[s.hat.style]) HAT[s.hat.style](p, m.w, m.h, s.hat.color, s.hat.trim || '#fff3d8');
    if (s.goggles) { const y = -m.h * .34; p.ln([[-m.w * .54, y + 8], [m.w * .54, y + 8]], { lw: 11, stroke: '#4a3640' }); [-1, 1].forEach(k => p.el(dx + k * m.w * .18, y, m.w * .16, m.w * .15, { fill: s.goggles })); }
    if (s.jewel) p.el(dx, -m.h * .28, 7, 8, { fill: s.jewel, lw: 3 }); });
  if (s.scarf) p.at(nk[0], nk[1], { rot: ps.lean }, () => p.d(`M${-m.sh * .4} ${-6} C${-m.sh * .2} ${-20} ${m.sh * .2} ${-20} ${m.sh * .4} ${-6} C${m.sh * .46} ${18} ${-m.sh * .46} ${18} ${-m.sh * .4} ${-6}Z`, { fill: s.scarf }));
  if (!behind && deep(-1)) arm(-1, ps.aL, ps.hL);
  if (deep(1) || st.hold) arm(1, ps.aR, ps.hR);
  if (ps.anim === 'sleep' && lying > .9) { const w = m.sh * .62; p.d(`M${-w} ${-m.th * .62} C${-w * .3} ${-m.th * .7} ${w * .4} ${-m.th * .54} ${w} ${-m.th * .62} L${w * 1.04} ${m.leg * .98} Q0 ${m.leg * 1.1} ${-w * 1.04} ${m.leg * .98}Z`, { fill: st.blanket || '#7fa8d6', sh: 13 }); p.rc(-w * 1.02, -m.th * .64, w * 2.04, m.th * .2, { fill: '#fff6e6', r: 8 }); }
  c.restore(); return m;
};
})();
