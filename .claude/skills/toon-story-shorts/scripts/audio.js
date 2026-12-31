// Sound: synthesised paper/foley effects and a simple mood-based music bed, so no audio files are needed.
// Everything is generated here from oscillators and noise. mix() returns a 44.1 kHz stereo WAV buffer.
const SR = 44100;
const rng = seed => () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 2147483648 - 1; };
const buf = d => new Float32Array(Math.ceil(d * SR));
// state-variable filter with per-sample cutoff; mode: lp | bp | hp
const svf = (x, fc, q, mode) => { let l = 0, b = 0; const y = new Float32Array(x.length); for (let i = 0; i < x.length; i++) { const f = 2 * Math.sin(Math.PI * Math.min(9000, typeof fc === 'function' ? fc(i / SR) : fc) / SR); const h = x[i] - l - q * b; b += f * h; l += f * b; y[i] = mode === 'lp' ? l : mode === 'hp' ? h : b; } return y; };
const noise = (d, seed) => { const r = rng(seed), b = buf(d); for (let i = 0; i < b.length; i++) b[i] = r(); return b; };
const env = (b, f) => { for (let i = 0; i < b.length; i++) b[i] *= f(i / SR); return b; };
const add = (a, b, g = 1, at = 0) => { const o = Math.round(at * SR); for (let i = 0; i < b.length && i + o < a.length; i++) if (i + o >= 0) a[i + o] += b[i] * g; return a; };

const SFX = {
  rip(s) { const d = .72, r = rng(s + 5), n = svf(noise(d, s), t => 1700 + 3600 * t / d, .7, 'bp'); let g = 0, tgt = 0; for (let i = 0; i < n.length; i++) { if (i % 210 === 0) tgt = .25 + Math.abs(r()) * 1.1; g += (tgt - g) * .02; const t = i / SR; n[i] *= g * (t < .1 ? 1.3 : .35 + 1.0 * Math.min(1, (t - .1) * 3)) * Math.max(0, 1 - Math.max(0, t - .42) / .3); } return add(n, env(noise(.05, s + 1), t => Math.exp(-t * 90)), .6); },
  slide(s) { const d = .62; return env(svf(noise(d, s), t => 420 + 2300 * Math.sin(Math.PI * t / d), .55, 'bp'), t => Math.sin(Math.PI * Math.min(1, t / d)) ** 1.6 * .8); },
  whoosh(s) { const d = .45; return env(svf(noise(d, s), t => 300 + 3000 * (t / d) ** 2, .5, 'bp'), t => (t / d) ** 1.5 * (t > d * .85 ? (d - t) / (d * .15) : 1)); },
  pop() { const b = buf(.13); let p = 0; for (let i = 0; i < b.length; i++) { const t = i / SR; p += (240 + 620 * Math.exp(-t * 34)) / SR; b[i] = Math.sin(6.283 * p) * Math.exp(-t * 30) * .8; } return b; },
  tick() { return env(svf(noise(.03, 9), 3200, .8, 'bp'), t => Math.exp(-t * 190)); },
  boom(s) { const b = buf(.9); let p = 0; for (let i = 0; i < b.length; i++) { const t = i / SR; p += (42 + 90 * Math.exp(-t * 16)) / SR; b[i] = Math.sin(6.283 * p) * Math.exp(-t * 5); } return add(b, env(svf(noise(.4, s), 900, .7, 'lp'), t => Math.exp(-t * 13)), .8); },
  thunder(s) { return add(env(svf(noise(1.7, s), t => 130 + 900 * Math.exp(-t * 7), .7, 'lp'), t => Math.min(1, t * 60) * Math.exp(-t * 2.3) * 1.7), env(noise(.12, s + 2), t => Math.exp(-t * 34)), .45); },
  puff(s) { return env(svf(noise(.4, s), t => 1500 - 2600 * t, .8, 'lp'), t => Math.min(1, t * 50) * Math.exp(-t * 11) * 1.3); },
  chime() { const b = buf(1.5); [1318.5, 1568, 1975.5, 2637].forEach((f, k) => { for (let i = Math.round(k * .07 * SR); i < b.length; i++) { const t = i / SR - k * .07; b[i] += Math.sin(6.283 * f * t) * Math.exp(-t * 4.2) * .2; } }); return b; },
  magic(s) { const b = buf(1.1); for (let i = 0; i < b.length; i++) { const t = i / SR; b[i] = (Math.sin(6.283 * (380 + 520 * t) * t) + Math.sin(6.283 * (571 + 780 * t) * t)) * .22 * Math.sin(Math.PI * t / 1.1) * (1 + .5 * Math.sin(t * 70)); } return add(b, SFX.chime(), .5, .25); },
  scribble(s, dur = 1) { const n = svf(noise(dur, s), 2700, .5, 'bp'); return env(n, t => .5 * Math.abs(Math.sin(t * 19)) * (Math.sin(t * 5.3) > -.6 ? 1 : 0)); },
  heartbeat() { const b = buf(.55); [0, .2].forEach((o, k) => add(b, env(SFX.boom(4).slice(0, SR * .2), t => Math.exp(-t * 12)), k ? .7 : 1, o)); return b; },
  slap(s) { return env(noise(.12, s), t => Math.exp(-t * 46)); },
};
const SFX_GAIN = { rip: .42, slide: .34, whoosh: .4, pop: .32, tick: .2, boom: .6, thunder: .6, puff: .4, chime: .32, magic: .34, scribble: .22, heartbeat: .7, slap: .45 };

// mood: bpm, chord loop as [root MIDI, triad], lead instrument pattern, kick/hat density
const M = [0, 4, 7], m = [0, 3, 7];
const MOODS = {
  tender: { bpm: 74, prog: [[48, M], [45, m], [41, M], [43, M]], arp: [0, 2, 3, 2, 4, 2, 3, 2], kick: [], tone: 'soft', pad: .5 },
  heroic: { bpm: 112, prog: [[45, m], [41, M], [48, M], [43, M]], arp: [0, 0, 2, 0, 3, 2, 4, 3], kick: [0, 2], hat: 1, tone: 'pluck', pad: .6 },
  dark: { bpm: 78, prog: [[38, m], [38, m], [34, M], [33, m]], arp: [0, null, 2, null, 1, null, 2, null], kick: [0], tone: 'soft', pad: .9 },
  epic: { bpm: 128, prog: [[40, m], [36, M], [43, M], [38, M]], arp: [0, 2, 3, 2, 0, 2, 4, 3], kick: [0, 1.5, 2], hat: 1, tone: 'pluck', pad: .8 },
  comic: { bpm: 122, prog: [[48, M], [45, M], [50, m], [43, M]], arp: [0, null, 3, 2, null, 3, 4, null], kick: [0, 2], tone: 'pluck', pad: .15, stac: 1 },
  mystery: { bpm: 88, prog: [[45, m], [44, M], [45, m], [40, M]], arp: [0, 2, null, 3, null, 2, 1, null], kick: [0], tone: 'soft', pad: .7 },
};
function music(dur, mood) {
  const P = MOODS[mood] || MOODS.tender, beat = 60 / P.bpm, bar = beat * 4, out = buf(dur + 2), f = n => 440 * 2 ** ((n - 69) / 12);
  const note = (hz, len, soft) => { const b = buf(len); for (let i = 0; i < b.length; i++) { const t = i / SR, e = Math.min(1, t * (soft ? 90 : 400)) * Math.exp(-t * (soft ? 2.6 : 5.5)) * Math.min(1, (len - t) * 30); b[i] = e * (Math.sin(6.283 * hz * t) + .42 * Math.sin(12.566 * hz * t) * Math.exp(-t * 4) + .16 * Math.sin(18.85 * hz * t) * Math.exp(-t * 8)); } return b; };
  for (let b = 0, t = 0; t < dur; b++, t += bar) { const [root, ch] = P.prog[b % P.prog.length], tones = [0, ...ch.slice(1), 12, 12 + ch[1], 19];
    const pad = buf(Math.min(bar + .5, dur - t + 1)); ch.forEach((c, k) => { const hz = f(root + 12 + c); for (let i = 0; i < pad.length; i++) { const q = i / SR, e = Math.min(1, q * 2.2) * Math.min(1, Math.max(0, pad.length / SR - q) * 2); pad[i] += e * .10 * (Math.sin(6.283 * hz * q) + Math.sin(6.283 * hz * 1.004 * q) + .3 * Math.sin(12.566 * hz * q)); } }); add(out, pad, P.pad, t);
    add(out, note(f(root), Math.min(bar, 2.4), true), .5, t); P.arp.forEach((a, k) => { if (a != null) add(out, note(f(root + 24 + tones[a]), P.stac ? .2 : beat * 1.6, P.tone === 'soft'), .19, t + k * beat / 2); });
    P.kick.forEach(k => add(out, env(SFX.boom(3).slice(0, SR * .3), q => Math.exp(-q * 9)), .55, t + k * beat)); if (P.hat) for (let k = 0; k < 8; k++) add(out, SFX.tick(), k % 2 ? .16 : .08, t + k * beat / 2); }
  return out.slice(0, Math.ceil(dur * SR));
}

// voice: [{at, pcm: Float32Array}]; timeline from engine/timeline.js
function mix({ dur, voice, events, silences, mood, musicPcm, levels = {} }) {
  const N = Math.ceil(dur * SR), L = new Float32Array(N), R = new Float32Array(N), V = new Float32Array(N); voice.forEach(v => add(V, v.pcm, 1, v.at));
  let pk = 0; for (const v of V) pk = Math.max(pk, Math.abs(v)); if (pk) for (let i = 0; i < N; i++) V[i] *= .82 / pk;
  const lv = { music: .3, sfx: 1, ...levels };
  if (mood !== 'none' || musicPcm) { let bed = musicPcm || music(dur, mood); if (musicPcm && musicPcm.length < N) { const x = new Float32Array(N); for (let i = 0; i < N; i++) x[i] = musicPcm[i % musicPcm.length]; bed = x; }
    let e = 0, g = 1; for (let i = 0; i < N; i++) { const t = i / SR; e = Math.max(Math.abs(V[i]), e * .99985); const sil = silences.some(s => t >= s[0] && t < s[1]); g += ((sil ? 0 : 1 - .5 * Math.min(1, e * 3)) - g) * (sil ? .0012 : .0003); const v = (bed[i] || 0) * lv.music * g * Math.min(1, t * 4, (dur - t) * 1.6); const w = Math.sin(t * .8) * .06; L[i] += v * (1 + w); R[i] += v * (1 - w); } }
  events.forEach((ev, k) => { const fn = SFX[ev.sfx]; if (!fn) return; const b = fn(101 + k * 7, ev.dur), g = (SFX_GAIN[ev.sfx] || .4) * (ev.gain ?? 1) * lv.sfx, pan = (k % 3 - 1) * .12, o = Math.round(ev.t * SR); for (let i = 0; i < b.length && i + o < N; i++) if (i + o >= 0) { L[i + o] += b[i] * g * (1 - pan); R[i + o] += b[i] * g * (1 + pan); } });
  const out = Buffer.alloc(44 + N * 4); out.write('RIFF', 0); out.writeUInt32LE(36 + N * 4, 4); out.write('WAVEfmt ', 8); out.writeUInt32LE(16, 16); out.writeUInt16LE(1, 20); out.writeUInt16LE(2, 22); out.writeUInt32LE(SR, 24); out.writeUInt32LE(SR * 4, 28); out.writeUInt16LE(4, 32); out.writeUInt16LE(16, 34); out.write('data', 36); out.writeUInt32LE(N * 4, 40);
  for (let i = 0; i < N; i++) { out.writeInt16LE(Math.round(Math.tanh((L[i] + V[i]) * 1.05) * 32000), 44 + i * 4); out.writeInt16LE(Math.round(Math.tanh((R[i] + V[i]) * 1.05) * 32000), 46 + i * 4); } return out;
}
// speech regions by short-time energy: [[start,end],...]
function regions(pcm, minGap = .13) { const w = Math.round(SR * .02), E = []; let mx = 0; for (let i = 0; i + w <= pcm.length; i += w) { let s = 0; for (let j = 0; j < w; j++) s += pcm[i + j] ** 2; const r = Math.sqrt(s / w); E.push(r); mx = Math.max(mx, r); } const th = mx * .055, out = []; let on = -1, last = 0; E.forEach((r, k) => { const t = k * .02; if (r > th) { if (on < 0) on = t; last = t + .02; } else if (on >= 0 && t - last > minGap) { if (last - on > .05) out.push([on, last]); on = -1; } }); if (on >= 0) out.push([on, last]); return out.length ? out : [[0, pcm.length / SR]]; }
module.exports = { SR, SFX, MOODS, music, mix, regions };
