// Deterministic frame renderer: Player.render(t) paints the finished frame for time t.
(() => {
const T = window.T, K = T.K, W = T.W, H = T.H, LW = K.X1 - K.X0, LH = K.Y1 - K.Y0;
const GRADE = { day: ['#fff0d2', .35], sunset: ['#ffb98a', .6], dawn: ['#ffd0cf', .5], storm: ['#9aa6bd', .8], night: ['#6e6db4', .82] };
const CHAR = { night: 'rgba(38,34,110,.20)', storm: 'rgba(50,60,90,.16)', sunset: 'rgba(255,130,60,.12)', dawn: 'rgba(240,130,150,.10)' };
const P = window.Player = { cache: new Map() };

P.init = (story, tl, scale) => {
  Object.assign(P, { story, tl, S: scale, cw: Math.round(W * scale / 2) * 2, ch: Math.round(H * scale / 2) * 2 });
  const mk = () => { const c = T.canvas(P.cw, P.ch); c.x = c.getContext('2d'); return c; };
  P.out = document.getElementById('c'); P.out.width = P.cw; P.out.height = P.ch; P.out.x = P.out.getContext('2d', { alpha: false });
  P.A = mk(); P.B = mk(); P.chars = mk(); P.tmp = mk(); P.small = T.canvas(P.cw / 8, P.ch / 8); P.small.x = P.small.getContext('2d');
  P.paper = paperTexture(P.cw, P.ch, scale); P.vig = vignette(); return tl.dur;
};
function paperTexture(w, h, s) { // embossed watercolour-paper grain, lit from the top-left
  const r = T.rng('paper'), cell = [3.2 * s, 6.5 * s, 15 * s], amp = [1, .9, .5], hs = new Float32Array(w * h);
  cell.forEach((c, k) => { const gw = Math.ceil(w / c) + 2, gh = Math.ceil(h / c) + 2, g = Float32Array.from({ length: gw * gh }, () => r() - .5); for (let y = 0; y < h; y++) { const fy = y / c, iy = fy | 0, ty = fy - iy, sy = ty * ty * (3 - 2 * ty); for (let x = 0; x < w; x++) { const fx = x / c, ix = fx | 0, tx = fx - ix, sx = tx * tx * (3 - 2 * tx), a = g[iy * gw + ix], b = g[iy * gw + ix + 1], d = g[(iy + 1) * gw + ix], e = g[(iy + 1) * gw + ix + 1]; hs[y * w + x] += amp[k] * (a + (b - a) * sx + (d - a) * sy + (a - b - d + e) * sx * sy); } } });
  const c = T.canvas(w, h), x = c.getContext('2d'), im = x.createImageData(w, h), o = Math.max(1, Math.round(1.2 * s)); for (let Y = 0; Y < h; Y++) for (let X = 0; X < w; X++) { const i = Y * w + X, d = hs[i] - hs[Math.min(h - 1, Y + o) * w + Math.min(w - 1, X + o)], v = T.clamp(128 + d * 105, 40, 215); im.data[i * 4] = v + 3; im.data[i * 4 + 1] = v; im.data[i * 4 + 2] = v - 5; im.data[i * 4 + 3] = 255; } x.putImageData(im, 0, 0); return c;
}
function vignette() { const c = T.canvas(P.cw, P.ch), x = c.getContext('2d'); x.scale(P.S, P.S); x.save(); x.translate(360, 600); x.scale(1, 1.62); const g = x.createRadialGradient(0, 0, 215, 0, 0, 520); g.addColorStop(0, 'rgba(40,18,14,0)'); g.addColorStop(.55, 'rgba(40,18,14,.15)'); g.addColorStop(1, 'rgba(26,10,12,.64)'); x.fillStyle = g; x.fillRect(-900, -900, 1800, 1800); x.restore(); return c; }

const worldOf = s => T.worlds[s.world || P.story.world];
P.castOf = s => ({ ...(P.allCast ||= Object.assign({}, ...Object.values(T.worlds).map(w => w.cast))), ...worldOf(s).cast, ...(P.story.customCast || {}) }); // any character can appear in any world
function setLayers(s) {
  const w = worldOf(s), time = s.time || P.story.time || w.defaultTime || 'day', key = [w.id, s.set, time].join('|'); if (P.cache.has(key)) { const v = P.cache.get(key); P.cache.delete(key); P.cache.set(key, v); return v; }
  const def = T.STAGES[s.set] || w.sets[s.set] || (P.story.customSets || {})[s.set], e = { time, night: time === 'night', glows: [], world: w }, q = P.S * 1.1, out = { def, e };
  for (const L of ['far', 'main', 'front']) { if (!def[L]) continue; const a = T.canvas(LW * q, LH * q), x = a.getContext('2d'); x.scale(q, q); x.translate(-K.X0, -K.Y0); def[L](new T.Pen(x), e);
    if (L !== 'far' && !def.insert && GRADE[time]) { const m = T.canvas(a.width, a.height), mx = m.getContext('2d'); mx.drawImage(a, 0, 0); x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'multiply'; x.globalAlpha = GRADE[time][1]; x.fillStyle = GRADE[time][0]; x.fillRect(0, 0, a.width, a.height); x.globalAlpha = 1; x.globalCompositeOperation = 'destination-in'; x.drawImage(m, 0, 0); }
    const b = T.canvas(a.width, a.height), y = b.getContext('2d'); y.filter = L === 'front' ? `blur(${7 * q}px)` : 'url(#wobble)'; y.drawImage(a, 0, 0); out[L] = b; }
  P.cache.set(key, out); if (P.cache.size > 3) P.cache.delete(P.cache.keys().next().value); return out;
}

function camera(s, t) {
  const c = s.camera, len = Math.max(.4, s.t1 - s.t0), u = T.clamp((t - s.t0 + .4) / (len + .8)), focus = c.on != null ? s.cast.find(q => q.id === c.on) : s.cast[0]; // with several people and no `on`, frame the whole group and never zoom past its edges
  const group = c.on == null && c.x == null && c.move !== 'open' && s.cast.length > 1 ? s.cast.map(q => castState(s, q, t).x) : null, lo = group && Math.min(...group), hi = group && Math.max(...group), fit = group ? Math.max(1.05, W / (hi - lo + 250)) : 9;
  const fx0 = c.x != null ? c.x * W : group ? (lo + hi) / 2 : focus ? T.lerp(360, castState(s, focus, t).x, .8) : 360, fy0 = c.y != null ? c.y * H : 660, z1 = Math.min(c.zoom || 1.32, fit);
  let z = 1.02 + .035 * u, fx = 360, fy = 640, k; const go = (q, z0, z2) => { z = T.lerp(z0, z2, q); fx = T.lerp(360, fx0, T.clamp((z - 1) / .3)); fy = T.lerp(640, fy0, T.clamp((z - 1) / .3)); };
  switch (c.move) {
    case 'push': go(T.ease.sine(u), 1.0, z1); break;
    case 'pull': go(1 - T.ease.sine(u), 1.0, z1); break;
    case 'open': go(1 - T.ease.expo(T.clamp((t - s.t0) / 1.1)), 1.02, c.zoom || 1.6); break;
    case 'punch': k = T.ease.expo(T.clamp((t - (c.at ?? s.t0)) / .4)); go(k, 1.03, Math.min(c.zoom || 1.45, fit)); break;
    case 'close': go(1, 1, z1 + .02 * u); break;
    case 'pan-right': z = 1.12; fx = T.lerp(290, 430, T.ease.sine(u)); break;
    case 'pan-left': z = 1.12; fx = T.lerp(430, 290, T.ease.sine(u)); break;
    case 'tilt-up': z = 1.12; fy = T.lerp(760, 560, T.ease.sine(u)); break;
    case 'tilt-down': z = 1.12; fy = T.lerp(560, 740, T.ease.sine(u)); break;
  }
  let sh = c.shake ? 5 * (c.shake === true ? 1 : c.shake) : 0; for (const f of s.fx) if (f.fx === 'impact' || (f.fx === 'flash' && f.cued)) sh += 20 * Math.max(0, 1 - Math.abs(t - f.at - .12) / .4) * (t >= f.at ? 1 : 0); for (const q of s.cast) if (q.enter === 'drop') { const d = t - s.t0 - .32; if (d > 0 && d < .4) sh += 16 * (1 - d / .4); }
  if (sh) { fx += Math.sin(t * 71) * sh; fy += Math.cos(t * 83) * sh; } return { z, fx, fy };
}
const withCam = (x, cam, par, fn) => { x.save(); const z = 1 + (cam.z - 1) * par; x.translate(360, 640); x.scale(z, z); x.translate(-360 - (cam.fx - 360) * par, -640 - (cam.fy - 640) * par); fn(); x.restore(); };

const POSE = n => T.POSES[n] || T.POSES.stand;
function castState(s, c, t) {
  let cur = { x: (c.x ?? .5) * W, y: T.FEET + (c.y || 0) * H, s: c.scale || 1, pose: POSE(c.pose), poseName: c.pose || 'stand', face: c.face || 'neutral', facing: c.facing || ((c.x ?? .5) > .55 ? -1 : 1), hold: c.hold, holdArgs: c.holdArgs, holdScale: c.holdScale, talk: c.talk, look: c.look, lookY: c.lookY, aura: c.aura, squash: 0, rate: 0 };
  for (const b of c.beats) { if (t < b.at) break; const mv = b.x != null || b.y != null || b.scale != null, dur = b.dur || (mv ? .8 : .24), k = T.clamp((t - b.at) / dur), kp = T.clamp((t - b.at) / Math.min(dur, .24)), n = { ...cur, squash: 0 };
    if (b.pose) { n.pose = T.poseLerp(cur.pose, POSE(b.pose), T.ease.back(kp)); n.poseName = b.pose; n.squash = Math.sin(kp * Math.PI) * .05; } if (b.x != null) { n.x = T.lerp(cur.x, b.x * W, T.ease.sine(k)); if (b.facing == null && Math.abs(b.x * W - cur.x) > 20) n.facing = b.x * W > cur.x ? 1 : -1; } if (b.y != null) n.y = T.lerp(cur.y, T.FEET + b.y * H, T.ease.sine(k)); if (b.scale != null) n.s = T.lerp(cur.s, b.scale, T.ease.sine(k));
    if (b.then && k >= 1) { const kk = T.clamp((t - b.at - dur) / .24); n.pose = T.poseLerp(POSE(b.pose || cur.poseName), POSE(b.then), T.ease.back(kk)); n.poseName = b.then; }
    for (const q of ['face', 'facing', 'talk', 'look', 'lookY', 'aura', 'holdScale']) if (b[q] != null) n[q] = b[q]; if ('hold' in b) { n.hold = b.hold; n.holdArgs = b.holdArgs; } cur = n; }
  return cur;
}
const talking = (s, t) => s.words.some(w => t >= w.s - .02 && t <= w.e + .04);
function drawCast(p, s, t, only) {
  const cast = P.castOf(s);
  for (const c of s.cast) { const spec = cast[c.id]; if (!spec || (only && !only(c))) continue; const st = castState(s, c, t), ph = T.hash(c.id) % 100 / 16; let { x, y } = st, sc = 1.22 * st.s, alpha = 1, pose = st.pose; const e = t - s.t0 + .25;
    if (c.enter === 'left' || c.enter === 'right') { const k = T.clamp(e / .85), from = c.enter === 'left' ? -190 : W + 190; x = T.lerp(from, x, T.ease.sine(k)); if (k < 1) { pose = POSE('run'); st.facing = c.enter === 'left' ? 1 : -1; } } if (c.enter === 'drop') { const k = T.clamp((e - .25) / .32); y -= (1 - k * k) * 980; if (k < 1) pose = POSE('jump'); else st.squash = Math.max(st.squash, .14 * Math.max(0, 1 - (e - .57) / .22)); } if (c.enter === 'pop') sc *= Math.max(.01, T.ease.back(T.clamp((e - .15) / .3))); if (c.enter === 'fade') alpha = T.clamp(e / .6);
    if (c.exit) { const d = c.exitAt != null ? s.t0 + c.exitAt : s.t1 - .7, k = T.clamp((t - d) / .75); if (k > 0) { if (c.exit === 'fade') alpha *= 1 - k; else if (c.exit === 'pop') sc *= Math.max(.01, 1 - T.ease.in(k)); else if (c.exit === 'up') { y -= T.ease.in(k) * 1200; pose = POSE('fly'); } else { x = T.lerp(x, c.exit === 'left' ? -200 : W + 200, T.ease.in(k)); pose = POSE('run'); st.facing = c.exit === 'left' ? -1 : 1; } } }
    const an = T.animate(pose, t, ph), per = 2.6 + ph * .25, bl = (t + ph) % per, blink = bl < .13 ? Math.abs(bl - .065) / .065 : 1; const tk = st.talk && talking(s, t), mouth = tk ? (Math.sin(t * 23 + ph) + Math.sin(t * 37) > -.2 ? 1 : 0) : 0, m = T.metrics(spec), z = sc * (spec.size || 1);
    if (st.aura) T.aura(p, x, y, m.H * z, m.sh * z * 1.15 + 20, t, st.aura === true ? spec.aura || '#ffd24a' : st.aura);
    p.c.save(); p.c.translate(x, y); p.c.scale(1 + st.squash, 1 - st.squash); p.c.translate(-x, -y);
    T.drawChar(p, spec, { x, y, s: sc, facing: st.facing, pose: an, face: T.FACES[st.face] || T.FACES.neutral, t, ph, look: st.look, lookY: st.lookY, blink, mouthOpen: mouth, talking: tk, hold: st.hold, holdArgs: st.holdArgs, holdScale: st.holdScale, alpha, cast, noShadow: alpha < .5 });
    if (st.poseName === 'sleep' || st.face === 'asleep') for (let i = 0; i < 3; i++) { const k = (t * .45 + i / 3) % 1; p.tx('z', x - st.facing * m.H * z * .34 + k * 44, y - 90 * z - k * 110, { size: 22 + k * 22, font: 'Hand', fill: '#fff6e0', lw: 5, a: Math.sin(k * Math.PI) }); }
    p.c.restore(); }
}
function drawProp(p, q, s, t) { const pr = T.PROPS[q.id]; if (!pr || t < q.at || t > q.out + .2) return; const age = q.at < 0 ? 9 : t - q.at, k = q.at < 0 ? 1 : Math.max(.01, T.ease.back(T.clamp(age / .3))); let y = (q.y ?? .68) * H, rot = q.rot || 0; if (q.anim === 'float') { y += Math.sin(t * 2.2) * 12; rot += Math.sin(t * 1.3) * 5; } if (q.anim === 'fall') y -= (1 - Math.min(1, age / .45) ** 2) * 700; if (q.anim === 'spin') rot += t * 200;
  p.at((q.x ?? .5) * W, y, { s: (q.s || 1.4) * k, rot, a: 1 - T.clamp((t - q.out) / .2) }, () => pr.draw(p, q.args || {}, { t, k: T.clamp(age / 1.4), cast: P.castOf(s) })); if (pr.glow && q.glow !== false) glow(p.c, (q.x ?? .5) * W + pr.glow[2], y + pr.glow[3] * (q.s || 1.4), pr.glow[1] * (q.s || 1.4), pr.glow[0], .45); }
const glow = (x, gx, gy, r, c, a) => { x.save(); x.globalCompositeOperation = 'screen'; const g = x.createRadialGradient(gx, gy, 0, gx, gy, r); g.addColorStop(0, T.rgba(c, a)); g.addColorStop(.45, T.rgba(c, a * .38)); g.addColorStop(1, T.rgba(c, 0)); x.fillStyle = g; x.fillRect(gx - r, gy - r, r * 2, r * 2); x.restore(); };

function insert(p, s, t) { const q = s.insert, pr = T.PROPS[q.prop]; if (!pr) return; const k = T.clamp((t - q.from) / Math.max(.2, q.to - q.from)), z = pr.insert * 1.5 * (q.s || 1) * (1 + .03 * T.clamp((t - s.t0) / 3)), h = { paper: 136, letter: 128, phone: 126, photo: 112, sword: 158, staff: 10 }[q.prop] || 96, y = 575 + h / 2 * z, rot = Math.sin(t * .7) * 1.2;
  const inn = T.ease.back(T.clamp((t - s.trans.s - s.trans.len * .35) / .45)); if (s.set !== 'insert-sky') p.el(372, 648, h * z * .5, h * z * .56, { fill: p.rg(372, 648, h * z * .56, 'rgba(20,8,8,.55)', 'rgba(20,8,8,0)'), ink: false, sh: false }); p.at(360, y, { s: z * (.86 + .14 * inn), rot }, () => pr.draw(p, q.args || {}, { t, k, cast: P.castOf(s) }));
  if (pr.glow) glow(p.c, 360, y + pr.glow[3] * z, pr.glow[1] * z * .7, pr.glow[0], .5);
  if (q.tool && k > 0 && k < 1) { const u = k * 6 % 1, row = Math.floor(k * 6), X = 360 - 90 + u * 230, Y = y - h * z * .74 + row * h * z * .115; if (q.tool === 'eraser') p.at(X, Y, { rot: -18 + Math.sin(t * 26) * 9 }, () => { p.rc(-44, -22, 88, 44, { fill: '#f2a3ab', r: 9 }); p.rc(-44, -22, 34, 44, { fill: '#5f8fd0', r: 9 }); }); else p.at(X, Y, { rot: 32 + Math.sin(t * 24) * 4 }, () => { p.pl([[0, 0], [-11, -26], [11, -26]], { fill: '#f3dcb8', lw: 3 }); p.rc(-11, -176, 22, 150, { fill: q.tool === 'pen' ? '#c8413c' : '#f0c23f', lw: 4 }); p.rc(-11, -196, 22, 22, { fill: '#f2a3ab', lw: 4 }); }); }
}
function titleCard(p, s, t) {
  const st = P.story; if (s.i !== 0 || !st.title) return; const k = T.ease.back(T.clamp((t + .12) / .3)), sz = Math.min(66, 1050 / Math.max(8, st.title.length)); p.c.font = `${sz}px Anton, KhandDeva`; const w = Math.max(300, p.c.measureText(st.title.toUpperCase()).width + 64);
  p.at(360, 210, { rot: -1.6, s: k }, () => { p.pl(T.torn(-w / 2, -48, w, 96, 'title', 2.6, 20).map(q => [q[0], q[1] + 7]), { fill: 'rgba(40,15,10,.35)', ink: false, sh: false }); p.pl(T.torn(-w / 2, -48, w, 96, 'title', 2.6, 20), { fill: st.titleColor || '#f3cf3a', ink: false, sh: 6 }); p.tx(st.title.toUpperCase(), 0, 3, { size: sz, fill: '#4a2d12' }); });
  if (st.part) p.at(Math.min(630, 360 + w / 2 - 20), 122, { rot: 8 + Math.sin(t * 3) * 2, s: k }, () => { p.pl(T.starPts(0, 0, 16, 60, 51), { fill: '#d8322a', lw: 3, stroke: '#8a1f1c' }); const n = String(st.part); p.tx(/^\d+$/.test(n) ? 'PART' : '', 0, -19, { size: 19, fill: '#fff' }); p.tx(n, 0, /^\d+$/.test(n) ? 14 : 0, { size: n.length > 3 ? 22 : 42, fill: '#fff' }); });
}
function shout(p, s, t) { for (const q of s.shout) { const a = t - q.at, d = q.dur || 1; if (a < 0 || a > d) continue; const k = T.ease.back(T.clamp(a / .22)), size = Math.min(q.size || 88, 1100 / Math.max(5, q.text.length)); p.at((q.x ?? .42) * W - a * 14, (q.y ?? .30) * H - a * 12, { rot: q.rot ?? -4, s: .5 + .5 * k, a: Math.min(1, (d - a) / .28) }, () => { p.tx(q.text.toUpperCase(), 0, 6, { size, fill: '#2a1810', lw: 20, stroke: '#2a1810' }); p.tx(q.text.toUpperCase(), 0, 0, { size, fill: q.color || '#fbf0bf', lw: 15, stroke: '#3f3022' }); p.tx(q.text.toUpperCase(), 0, 0, { size, fill: q.color || '#fbf0bf' }); }); } }

function drawScene(cv, s, t) {
  const x = cv.x, L = setLayers(s), cam = camera(s, t), p = new T.Pen(x), time = L.e.time; x.setTransform(P.S, 0, 0, P.S, 0, 0); x.globalAlpha = 1; x.fillStyle = '#2a1a1a'; x.fillRect(0, 0, W, H);
  const put = (im, par) => im && withCam(x, cam, par, () => x.drawImage(im, K.X0, K.Y0, LW, LH)); put(L.far, .7); put(L.main, 1);
  const glows = (a, m = 1) => withCam(x, cam, 1, () => L.e.glows.forEach((g, i) => glow(x, g[0], g[1], g[2] * m, g[3], a * g[4] * (time === 'night' || L.def.insert ? 1 : .55) * (.94 + .06 * Math.sin(t * 7 + i * 2)))));
  glows(1);
  const cc = P.chars.x; cc.setTransform(1, 0, 0, 1, 0, 0); cc.clearRect(0, 0, P.cw, P.ch); cc.setTransform(P.S, 0, 0, P.S, 0, 0); const cp = new T.Pen(cc);
  withCam(cc, cam, 1, () => { s.props.filter(q => !q.front).forEach(q => drawProp(cp, q, s, t)); if (s.insert) insert(cp, s, t); drawCast(cp, s, t); s.props.filter(q => q.front).forEach(q => drawProp(cp, q, s, t)); });
  if (CHAR[time] && !L.def.insert) { cc.setTransform(1, 0, 0, 1, 0, 0); cc.globalCompositeOperation = 'source-atop'; cc.fillStyle = CHAR[time]; cc.fillRect(0, 0, P.cw, P.ch); cc.globalCompositeOperation = 'source-over'; }
  x.save(); x.setTransform(1, 0, 0, 1, 0, 0); x.drawImage(P.chars, 0, 0); x.restore();
  glows(L.def.insert ? .55 : .2); // a light spill over the cast, never enough to wash out a face
  put(L.front, 1.3);
  const base = (L.def.fx || []).filter(f => !(s.noAmbient)).map(f => ({ fx: f, at: 0, out: 1e9 })); for (const f of [...base, ...s.fx]) { const fn = T.FX[f.fx]; if (!fn || t > f.out || (f.cued && t < f.at)) continue; fn(p, t - (f.at || 0), { ...f, x: f.x != null ? f.x * W : undefined, y: f.y != null ? f.y * H : undefined }); }
  shout(p, s, t); titleCard(p, s, t);
}

// ---- transitions ----
function rip(x, A, B, s, k) { // k 0..1: crack appears, holds, then halves pull apart
  const r = T.rng('rip' + s.i), zig = [[360 + r.r(-14, 14), -20]]; let y = -20, d = 1; let dx = 0; while (y < 1300) { y += r.r(18, 74); dx = T.clamp(dx + r.r(-9, 9), -26, 26); zig.push([360 + dx + d * r.r(2, 21), y]); if (r() > .22) d = -d; } const fine = []; zig.forEach((q, i) => { if (i) { const a = zig[i - 1]; for (let j = 1; j <= 5; j++) fine.push([T.lerp(a[0], q[0], j / 5) + r.r(-1.8, 1.8), T.lerp(a[1], q[1], j / 5)]); } });
  const crack = T.clamp(k / .1), op = T.ease.io(T.clamp((k - .2) / .8)), off = 1.5 + op * 470, rot = op * 3.2; x.drawImage(B, 0, 0, W, H);
  const half = side => { x.save(); x.translate(side * off, 0); x.translate(360, 1280); x.rotate(T.rad(side * rot)); x.translate(-360, -1280); const n = Math.max(2, Math.ceil(fine.length * crack)), line = crack < 1 ? fine.slice(0, n) : fine, path = new Path2D(); path.moveTo(side < 0 ? -300 : 1020, -60); fine.forEach(q => path.lineTo(q[0], q[1])); path.lineTo(side < 0 ? -300 : 1020, 1340); path.closePath();
    if (op > .002) { for (const [lw, a] of [[46, .06], [30, .09], [16, .13]]) { x.lineWidth = lw; x.strokeStyle = `rgba(30,10,8,${a})`; const l = new Path2D(); fine.forEach((q, i) => i ? l.lineTo(q[0], q[1]) : l.moveTo(q[0], q[1])); x.stroke(l); } }
    x.save(); x.clip(path); x.drawImage(A, 0, 0, W, H); x.restore(); const l = new Path2D(); line.forEach((q, i) => i ? l.lineTo(q[0], q[1]) : l.moveTo(q[0], q[1])); x.lineJoin = 'miter'; x.lineWidth = 12; x.strokeStyle = 'rgba(80,60,50,.30)'; if (op > .002) x.stroke(l); x.lineWidth = op > .002 ? 8.5 : 3.6; x.strokeStyle = '#f6f1e6'; x.stroke(l); x.restore(); };
  if (op < 1) { half(-1); half(1); }
}
function slide(x, A, B, s, k, dir) {
  const e = T.ease.io(k), v = dir === 'slide-up' || dir === 'slide-down', sg = dir === 'slide-left' || dir === 'slide-up' ? -1 : 1, L = (v ? H : W) + 26, d = e * L; x.fillStyle = '#d9cdb8'; x.fillRect(0, 0, W, H);
  const edge = (im, pos, seed) => { x.save(); v ? x.translate(0, pos) : x.translate(pos, 0); x.drawImage(im, 0, 0, W, H); const r = T.rng(seed); for (const at of [0, v ? H : W]) { const q = new Path2D(), inn = at ? -1 : 1, n = v ? W : H, pts = []; for (let i = -10; i <= n + 10; i += 9) pts.push([at - inn * 11 + r.r(-2.5, 2.5), i]); for (let i = n + 10; i >= -10; i -= r.r(5, 11)) pts.push([at + inn * r.r(1, 9), i]); pts.forEach((a, i) => { const [m, b] = v ? [a[1], a[0]] : a; i ? q.lineTo(m, b) : q.moveTo(m, b); }); q.closePath(); x.save(); x.shadowColor = 'rgba(30,10,8,.55)'; x.shadowBlur = 9 * P.S; x.fillStyle = '#f6f1e6'; x.fill(q); x.restore(); } x.restore(); };
  edge(A, sg * d, 'sa' + s.i); edge(B, -sg * (L - d), 'sb' + s.i);
}

function captions(p, t) {
  const c = P.tl.captions.find(c => t >= c.s && t < c.e); if (!c) return; const x = p.c, a = t - c.s, up = w => w.replace(/^["'“‘(]+|[.,!?;:।…"'”’)]+$/g, m => /[!?]/.test(m) ? m.replace(/[^!?]/g, '') : '').toUpperCase(), ws = c.words.map(w => up(w.w)); let sz = 68; x.font = `${sz}px Anton, KhandDeva`; const gap = 17; let wd = ws.map(w => x.measureText(w).width), tot = wd.reduce((q, w) => q + w, 0) + gap * (ws.length - 1); if (tot > 600) { const k = 600 / tot; sz *= k; wd = wd.map(w => w * k); tot = 600; }
  const r = T.rng('cap' + c.seed), rot = r.r(-1.4, 1.4), f = a * 30, s = f < 1 ? .74 : f < 6 ? T.lerp(.86, 1, T.ease.back(T.clamp(f / 6))) : 1, al = f < 1 ? .5 : 1, bw = tot + 54, bh = sz * 1.42, strip = T.torn(-bw / 2, -bh / 2, bw, bh, 'strip' + c.seed, 3.6, 10);
  p.at(360, (P.story.captionY ?? .756) * H, { rot, s, a: al }, () => { p.pl(strip.map(q => [q[0] + 2, q[1] + 9]), { fill: 'rgba(30,12,8,.20)', ink: false, sh: false }); p.pl(strip.map(q => [q[0] + 1, q[1] + 5]), { fill: 'rgba(30,12,8,.38)', ink: false, sh: false }); p.pl(strip, { fill: '#f4f0e9', ink: false, sh: 4 }); let X = -tot / 2, cur = 0; c.words.forEach((w, i) => { if (t >= w.s) cur = i; }); const order = c.words.map((_, i) => i).filter(i => i !== cur).concat(cur), xs = wd.map(w => { const v = X + w / 2; X += w + gap; return v; }); order.forEach(i => { const on = i === cur, pop = on ? 1 + .12 * Math.max(0, 1 - (t - c.words[i].s) / .14) : 1; p.at(xs[i], 3, { s: pop }, () => p.tx(ws[i], 0, 0, { size: sz, fill: on ? (P.story.highlight || '#e0201c') : '#0d0b0b' })); }); });
}
function watermark(p, t, s) { const h = P.story.handle; if (!h) return; const r = T.rng('wm' + s.i), x = r.r(150, 570) + Math.sin(t * .5) * 14; p.tx(h.toUpperCase(), x, 850, { size: 32, fill: '#fffaf0', a: .30, lw: 1.5, stroke: 'rgba(60,30,20,.4)' }); }

P.render = t => {
  const S = P.tl.scenes, x = P.out.x, p = new T.Pen(x); let i = S.length - 1; while (i > 0 && t < S[i].trans.s) i--; const s = S[i], k = s.trans.len ? (t - s.trans.s) / s.trans.len : 1; x.setTransform(P.S, 0, 0, P.S, 0, 0); x.globalAlpha = 1;
  drawScene(P.B, s, t);
  if (i > 0 && k < 1) { drawScene(P.A, S[i - 1], t); if (s.trans.type === 'rip') rip(x, P.A, P.B, s, k); else if (s.trans.type === 'flash') { x.drawImage(k < .3 ? P.A : P.B, 0, 0, W, H); x.fillStyle = `rgba(255,253,240,${1 - Math.abs(k - .3) / .7})`; x.fillRect(0, 0, W, H); } else slide(x, P.A, P.B, s, k, s.trans.type); } else x.drawImage(P.B, 0, 0, W, H);
  P.small.x.filter = `blur(${2.2 * P.S}px) brightness(.95)`; P.small.x.drawImage(P.out, 0, 0, P.small.width, P.small.height); x.save(); x.globalCompositeOperation = 'soft-light'; x.globalAlpha = .55; x.drawImage(P.small, 0, 0, W, H); x.globalCompositeOperation = 'screen'; x.globalAlpha = .13; x.drawImage(P.small, 0, 0, W, H); x.restore(); // bloom
  watermark(p, t, s); x.save(); x.globalCompositeOperation = 'overlay'; x.globalAlpha = P.story.grain ?? .46; x.drawImage(P.paper, 0, 0, W, H); x.restore(); x.drawImage(P.vig, 0, 0, W, H); captions(p, t);
  if (P.story.fadeOut !== false) { const f = T.clamp((t - P.tl.dur + .3) / .3); if (f > 0) { x.fillStyle = `rgba(20,8,8,${f})`; x.fillRect(0, 0, W, H); } }
};
P.frame = async (t, q = .94) => { P.render(t); const b = await new Promise(r => P.out.toBlob(r, 'image/jpeg', q)); const u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); };

// Reference sheets, used by scripts/build.js --sheet
P.sheet = (kind, id) => {
  const w = T.worlds[id], c = document.getElementById('c'); let n = 0; const go = (W2, H2, k, fn) => { c.width = W2 * k; c.height = H2 * k; const x = c.getContext('2d'); x.setTransform(k, 0, 0, k, 0, 0); x.fillStyle = '#efe4cd'; x.fillRect(0, 0, W2, H2); fn(new T.Pen(x)); };
  const base = { t: .4, blink: 1, mouthOpen: 0 };
  if (kind === 'cast') { const L = Object.entries(w.cast); go(L.length * 300, 620, 1, p => { L.forEach(([k, s], i) => { const f = ['happy', 'determined', 'neutral', 'smug', 'grin'][i % 5]; T.drawChar(p, s, { ...base, x: 150 + i * 300, y: 520, s: 1.05, facing: 1, pose: T.POSES[['stand', 'explain', 'hips', 'guard', 'wave'][i % 5]], face: T.FACES[f] }); p.tx(k + ' · ' + s.name, 150 + i * 300, 585, { size: 24 }); }); }); }
  if (kind === 'poses') { const s = w.cast[Object.keys(w.cast)[0]], L = Object.keys(T.POSES); go(8 * 260, Math.ceil(L.length / 8) * 400, .8, p => L.forEach((k, i) => { const X = 130 + i % 8 * 260, Y = 340 + Math.floor(i / 8) * 400; T.drawChar(p, s, { ...base, x: X, y: Y, s: .8, facing: 1, pose: T.animate(T.POSES[k], .2), face: T.FACES.neutral }); p.tx(k, X, Y + 36, { size: 24 }); })); }
  if (kind === 'faces') { const L = Object.keys(T.FACES), C = [Object.values(w.cast)[0]]; go(8 * 220, Math.ceil(L.length / 8) * 330, 1, p => L.forEach((k, i) => { const X = 110 + i % 8 * 220, Y = 430 + Math.floor(i / 8) * 330; p.c.save(); p.c.beginPath(); p.c.rect(X - 108, Y - 420, 216, 290); p.c.clip(); T.drawChar(p, C[i % C.length], { ...base, x: X, y: Y - 215 + (T.metrics(C[i % C.length]).H - T.metrics(C[i % C.length]).h * .5) * 1.2 * (C[i % C.length].size || 1), s: 1.2, facing: 1, pose: T.POSES.stand, face: T.FACES[k], noShadow: 1 }); p.c.restore(); p.tx(k, X, Y - 112, { size: 24 }); })); }
  if (kind === 'props') { const L = Object.keys(T.PROPS); go(9 * 170, Math.ceil(L.length / 9) * 210, 1, p => L.forEach((k, i) => { const X = 85 + i % 9 * 170, Y = 160 + Math.floor(i / 9) * 210; p.at(X, Y, { s: k === 'staff' ? .55 : k === 'umbrella' ? .8 : 1 }, () => T.PROPS[k].draw(p, { mark: '9', title: 'TEST', lines: ['Hello', 'friend'], who: Object.keys(w.cast).slice(0, 2) }, { t: .3, k: 1, cast: w.cast })); p.tx(k, X, Y + 34, { size: 20 }); })); }
};
})();
