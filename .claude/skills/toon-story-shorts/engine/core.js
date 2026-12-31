// Core: constants, seeded randomness, easing, and the Pen (ink-outlined paper shapes).
// Everything is authored in a 720x1280 logical space; the player scales it to the output size.
(() => {
const T = window.T = { W: 720, H: 1280, INK: '#4a2d1b', worlds: {}, FLOOR: 760, FEET: 880 };

T.hash = s => { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
T.rng = seed => { let a = typeof seed === 'number' ? seed >>> 0 : T.hash(seed);
  const f = () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  f.r = (lo, hi) => lo + (hi - lo) * f(); f.pick = arr => arr[Math.floor(f() * arr.length)]; return f; };
T.clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
T.lerp = (a, b, k) => a + (b - a) * k;
T.rad = d => d * Math.PI / 180;
T.ease = {
  linear: k => k, out: k => 1 - Math.pow(1 - k, 3), in: k => k * k * k,
  io: k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2,
  sine: k => .5 - Math.cos(Math.PI * k) / 2,
  back: k => { const c = 1.9; return 1 + (c + 1) * Math.pow(k - 1, 3) + c * Math.pow(k - 1, 2); },
  expo: k => k >= 1 ? 1 : 1 - Math.pow(2, -9 * k),
};
const hex = c => { const m = /^#(.)(.)(.)$/.exec(c); if (m) c = '#' + m[1] + m[1] + m[2] + m[2] + m[3] + m[3]; return [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)); };
T.mix = (a, b, k) => { const A = hex(a), B = hex(b); return '#' + A.map((v, i) => Math.round(T.lerp(v, B[i], k)).toString(16).padStart(2, '0')).join(''); };
T.dark = (c, k = .25) => T.mix(c, '#2a1420', k);
T.light = (c, k = .3) => T.mix(c, '#fffbe8', k);
T.rgba = (c, a) => { const [r, g, b] = hex(c); return `rgba(${r},${g},${b},${a})`; };

T.canvas = (w, h) => { const c = document.createElement('canvas'); c.width = Math.ceil(w); c.height = Math.ceil(h); return c; };

class Pen {
  constructor(ctx) { this.c = ctx; ctx.lineJoin = ctx.lineCap = 'round'; }
  // o: fill, stroke (default ink), lw, ink:false = no outline, sh:false = no inner shade, a = alpha
  shape(path, o = {}) {
    const c = this.c; c.save(); if (o.a != null) c.globalAlpha *= o.a;
    if (o.fill) {
      c.fillStyle = o.fill; c.fill(path, o.rule || 'nonzero');
      if (o.sh !== false) {
        const k = o.sh || 9; c.save(); c.clip(path);
        c.lineWidth = k * 2; c.strokeStyle = 'rgba(70,25,30,.13)'; c.translate(-k * .7, -k * .7); c.stroke(path);
        c.translate(k * 1.5, k * 1.5); c.lineWidth = k * 1.1; c.strokeStyle = 'rgba(255,250,225,.20)'; c.stroke(path); c.restore();
      }
    }
    if (o.ink !== false) { c.strokeStyle = o.stroke || T.INK; c.lineWidth = o.lw || 4; c.stroke(path); }
    c.restore(); return this;
  }
  d(s, o) { return this.shape(new Path2D(s), o); }
  el(x, y, rx, ry, o = {}) { const q = new Path2D(); q.ellipse(x, y, Math.max(0, rx), Math.max(0, ry ?? rx), T.rad(o.rot || 0), 0, 7); return this.shape(q, o); }
  rc(x, y, w, h, o = {}) { const q = new Path2D(); q.roundRect(x, y, w, h, o.r ?? 3); return this.shape(q, o); }
  pl(pts, o = {}) { const q = new Path2D(); pts.forEach((v, i) => i ? q.lineTo(v[0], v[1]) : q.moveTo(v[0], v[1])); q.closePath(); return this.shape(q, o); }
  ln(pts, o = {}) { const q = new Path2D(); pts.forEach((v, i) => i ? q.lineTo(v[0], v[1]) : q.moveTo(v[0], v[1])); return this.shape(q, { ...o, fill: null }); }
  // smooth closed blob through points
  bl(pts, o = {}) { return this.shape(T.blob(pts, true), o); }
  cv(pts, o = {}) { return this.shape(T.blob(pts, false), { ...o, fill: null }); }
  tx(s, x, y, o = {}) {
    const c = this.c; c.save(); c.translate(x, y); if (o.rot) c.rotate(T.rad(o.rot)); if (o.a != null) c.globalAlpha *= o.a;
    c.font = `${o.size || 40}px ${o.font || 'Anton, KhandDeva'}`; c.textAlign = o.align || 'center'; c.textBaseline = o.base || 'middle';
    if (o.lw) { c.strokeStyle = o.stroke || T.INK; c.lineWidth = o.lw; c.strokeText(s, 0, 0); }
    c.fillStyle = o.fill || T.INK; c.fillText(s, 0, 0); c.restore(); return this;
  }
  lg(x0, y0, x1, y1, ...stops) { const g = this.c.createLinearGradient(x0, y0, x1, y1); stops.forEach((s, i) => Array.isArray(s) ? g.addColorStop(s[0], s[1]) : g.addColorStop(i / (stops.length - 1), s)); return g; }
  rg(x, y, r, ...stops) { const g = this.c.createRadialGradient(x, y, 0, x, y, r); stops.forEach((s, i) => g.addColorStop(i / (stops.length - 1), s)); return g; }
  at(x, y, o, fn) { const c = this.c; c.save(); c.translate(x, y); if (o.rot) c.rotate(T.rad(o.rot)); if (o.s) c.scale(o.s * (o.flip ? -1 : 1), o.s); else if (o.flip) c.scale(-1, 1); if (o.a != null) c.globalAlpha *= o.a; fn(this); c.restore(); return this; }
  clip(path, fn) { const c = this.c; c.save(); c.clip(path); fn(this); c.restore(); return this; }
}
T.Pen = Pen;
T.blob = (pts, closed) => {
  const q = new Path2D(), n = pts.length, g = i => closed ? pts[(i + n) % n] : pts[T.clamp(i, 0, n - 1)];
  q.moveTo(pts[0][0], pts[0][1]);
  for (let i = 0; i < (closed ? n : n - 1); i++) {
    const [a, b, c, d] = [g(i - 1), g(i), g(i + 1), g(i + 2)];
    q.bezierCurveTo(b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (d[0] - b[0]) / 6, c[1] - (d[1] - b[1]) / 6, c[0], c[1]);
  }
  if (closed) q.closePath(); return q;
};
T.starPts = (x, y, n, R, r, rot = 0) => Array.from({ length: n * 2 }, (_, i) => { const a = rot + i * Math.PI / n, k = i % 2 ? r : R; return [x + Math.sin(a) * k, y - Math.cos(a) * k]; });
// ragged polygon around a rectangle, used for every torn-paper edge
T.torn = (x, y, w, h, seed, amp = 5, step = 14) => {
  const r = T.rng(seed), pts = [], j = () => r.r(-amp, amp);
  for (let i = 0; i < w; i += step * r.r(.6, 1.3)) pts.push([x + i, y + j()]);
  for (let i = 0; i < h; i += step * r.r(.6, 1.3)) pts.push([x + w + j(), y + i]);
  for (let i = w; i > 0; i -= step * r.r(.6, 1.3)) pts.push([x + i, y + h + j()]);
  for (let i = h; i > 0; i -= step * r.r(.6, 1.3)) pts.push([x + j(), y + i]);
  return pts;
};
T.world = (id, def) => { T.worlds[id] = { id, ...def }; };
})();
