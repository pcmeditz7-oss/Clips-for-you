// Turns a story file into absolute times: words, caption chunks, scene spans, transitions, sound events.
// Shared by Node (scripts/build.js) and the browser player.
(function (root, factory) { const m = factory(); if (typeof module === 'object') module.exports = m; else root.Timeline = m; })(this, () => {
const RIP = { lead: .35, len: .95 }, SLIDE = { lead: .42, len: .74 }, WIPES = ['rip', 'slide-left', 'slide-right', 'slide-up', 'slide-down', 'flash', 'cut'];
const norm = s => s.toLowerCase().normalize('NFC').replace(/[^\p{L}\p{M}\p{N}]+/gu, '');
const syll = w => { const d = (w.match(/[\u0904-\u0939\u0958-\u0961]/g) || []).length - (w.match(/\u094D/g) || []).length; if (d > 0) return Math.max(1, d); const n = (w.toLowerCase().match(/[aeiouy]+/g) || []).length; return Math.max(1, n + (w.length > 7 ? .4 : 0)); };
const tokens = s => (s || '').replace(/\s+/g, ' ').trim().split(' ').filter(w => norm(w));
const pauseAfter = w => /[.!?।]["')]*$/.test(w) ? .34 : /[,;:—–-]$|…$|\.\.\.$/.test(w) ? .18 : 0;

// spread words over speech regions [[s,e],...] in proportion to their syllables
function spread(words, regions) {
  const total = regions.reduce((a, r) => a + r[1] - r[0], 0), W = words.map(syll), sum = W.reduce((a, b) => a + b, 0) || 1; let acc = 0;
  const at = (x, end) => { let left = x * total; for (let i = 0; i < regions.length; i++) { const L = regions[i][1] - regions[i][0]; if (left < L - 1e-6 || (end && left <= L + 1e-6) || i === regions.length - 1) return regions[i][0] + Math.min(left, L); left -= L; } };
  return words.map((w, i) => { const s = at(acc / sum); acc += W[i]; return { w, s, e: Math.max(s + .06, at(acc / sum, true)) }; });
}
// align script tokens with recogniser output ([{w,s,e}]) by edit distance; fill gaps by interpolation
function align(tok, heard) {
  if (tok.length === heard.length) return tok.map((w, i) => ({ w, s: heard[i].s, e: heard[i].e })); // also covers Roman captions over Devanagari speech
  const n = tok.length, m = heard.length, sim = (a, b) => { a = norm(a); b = norm(b); if (a === b) return 0; let k = 0; while (k < Math.min(a.length, b.length) && a[k] === b[k]) k++; return k >= 2 || a[0] === b[0] ? .6 : 1.3; };
  const D = Array.from({ length: n + 1 }, (_, i) => Array.from({ length: m + 1 }, (_, j) => i ? (j ? 0 : i) : j));
  for (let i = 1; i <= n; i++) for (let j = 1; j <= m; j++) D[i][j] = Math.min(D[i - 1][j - 1] + sim(tok[i - 1], heard[j - 1].w), D[i - 1][j] + 1, D[i][j - 1] + 1);
  const out = tok.map(w => ({ w, s: null, e: null })); let i = n, j = m;
  while (i > 0 && j > 0) { if (Math.abs(D[i][j] - D[i - 1][j - 1] - sim(tok[i - 1], heard[j - 1].w)) < 1e-9) { out[i - 1].s = heard[j - 1].s; out[i - 1].e = heard[j - 1].e; i--; j--; } else if (Math.abs(D[i][j] - D[i - 1][j] - 1) < 1e-9) i--; else j--; }
  for (let a = 0; a < n; a++) if (out[a].s == null) { let b = a; while (b < n && out[b].s == null) b++; const lo = a ? out[a - 1].e : (heard[0]?.s ?? 0), hi = b < n ? out[b].s : (heard[m - 1]?.e ?? lo + .3 * (b - a)); for (let k = a; k < b; k++) { out[k].s = lo + (hi - lo) * (k - a) / (b - a); out[k].e = lo + (hi - lo) * (k + 1 - a) / (b - a); } a = b; }
  return out;
}

function chunk(words, maxWords, maxChars) {
  const out = []; let cur = [], len = 0;
  const flush = () => { if (cur.length) out.push(cur); cur = []; len = 0; };
  words.forEach(w => { const L = norm(w.w).length; if (cur.length && (cur.length >= maxWords || len + L > maxChars)) flush(); cur.push(w); len += L + 1; if (pauseAfter(w.w)) flush(); }); flush();
  for (let i = 1; i < out.length; i++) { const a = out[i - 1], b = out[i]; if (b.length === 1 && a.length > 2 && !pauseAfter(a.at(-1).w) && norm(a.at(-1).w).length + norm(b[0].w).length < maxChars) b.unshift(a.pop()); } // no lonely last words
  return out;
}

// audio: { perScene: [{dur, regions}] } | { single: {dur, regions}, words? } | null
function resolve(story, audio) {
  const S = story.scenes, wps = story.wordsPerSecond || 2.75, gap = story.gap ?? .14, toks = S.map(s => tokens(s.say)); let t = story.leadIn ?? .1; const spans = [], problems = [];
  if (audio?.single) {
    const flat = toks.flat(), reg = audio.single.regions; const W = audio.words?.length ? align(flat, audio.words) : spread(flat, reg);
    let k = 0; S.forEach((s, i) => { const w = W.slice(k, k + toks[i].length); k += toks[i].length; spans.push({ words: w }); });
    spans.forEach((sp, i) => { const prev = spans[i - 1]; sp.t0 = i === 0 ? 0 : sp.words[0]?.s ?? (prev.words.at(-1)?.e ?? prev.t0) + .1; });
    if (!audio.words?.length) spans.forEach((sp, i) => { if (!i) return; const g = reg.slice(1).map(r => r[0]).reduce((a, b) => Math.abs(b - sp.t0) < Math.abs(a - sp.t0) ? b : a, 1e9); if (Math.abs(g - sp.t0) < .5 && sp.words[0]) sp.t0 = sp.words[0].s = g; });
    spans.forEach((sp, i) => sp.t1 = spans[i + 1]?.t0 ?? audio.single.dur + (story.tail ?? .5));
  } else S.forEach((s, i) => {
    const t0 = i ? t : 0; t += s.pause || 0; const A = audio?.perScene?.[i]; let w;
    if (A) { w = spread(toks[i], A.regions).map(q => ({ w: q.w, s: q.s + t, e: q.e + t })); spans.push({ t0, words: w, audioAt: t }); t += Math.max(A.dur, .6) + (s.hold || 0) + gap; }
    else { let x = t; w = toks[i].map(q => { const d = syll(q) * .52 / wps + .12, r = { w: q, s: x, e: x + d }; x += d + pauseAfter(q); return r; }); spans.push({ t0, words: w }); t = Math.max(x, t + (s.dur || 1.4)) + (s.hold || 0) + gap; }
  }), spans.forEach((sp, i) => sp.t1 = spans[i + 1]?.t0 ?? t + (story.tail ?? .5));
  const dur = spans.at(-1).t1;

  const at = (v, sp, where) => {
    if (v == null) return sp.t0; if (typeof v === 'number') return sp.t0 + v;
    const pc = /^([\d.]+)%$/.exec(v); if (pc) return sp.t0 + (sp.t1 - sp.t0) * pc[1] / 100;
    const [raw, nth] = String(v).split('#'), key = norm(raw), hits = sp.words.filter(w => norm(w.w) === key); const h = hits[(nth || 1) - 1];
    if (!h) { problems.push(`${where}: cue "${v}" is not a word in this scene's "say" text`); return sp.t0; } return h.s;
  };
  let slides = 0; const captions = [], events = [];
  const scenes = S.map((s, i) => {
    const sp = spans[i], id = s.id || 's' + (i + 1); let type = s.transition || (i === 0 ? 'cut' : s.set !== S[i - 1].set && (slides % 3 === 2 || s.time !== S[i - 1].time) ? 'rip' : 'slide-left'); if (!s.transition && i) slides++;
    if (type === 'slide') type = 'slide-left'; if (!WIPES.includes(type)) problems.push(`${id}: unknown transition "${type}" (use ${WIPES.join(', ')})`);
    const T = type === 'rip' ? RIP : type.startsWith('slide') ? SLIDE : type === 'flash' ? { lead: .06, len: .3 } : { lead: 0, len: 0 };
    const o = { ...s, id, i, t0: sp.t0, t1: sp.t1, words: sp.words, audioAt: sp.audioAt, trans: { type, s: Math.max(0, sp.t0 - T.lead), len: i ? T.len : 0 } };
    o.cast = (s.cast || []).map((c, j) => ({ ...c, beats: (c.beats || []).map((b, k) => ({ ...b, at: at(b.at, sp, `${id} cast[${j}] beats[${k}]`) })).sort((a, b) => a.at - b.at) }));
    o.props = (s.props || []).map((q, j) => ({ ...q, at: q.at == null ? -1 : at(q.at, sp, `${id} props[${j}]`), out: q.out == null ? 1e9 : at(q.out, sp, `${id} props[${j}].out`) }));
    o.fx = (s.fx || []).map(f => typeof f === 'string' ? { fx: f } : f).map((f, j) => ({ ...f, at: at(f.at, sp, `${id} fx[${j}]`), cued: f.at != null, out: f.out == null ? 1e9 : at(f.out, sp, `${id} fx[${j}].out`) }));
    o.shout = [].concat(s.shout || []).map((q, j) => ({ ...q, at: at(q.at, sp, `${id} shout`) }));
    if (o.insert) o.insert = { ...o.insert, from: at(o.insert.from ?? '10%', sp, `${id} insert.from`), to: at(o.insert.to ?? '70%', sp, `${id} insert.to`) };
    o.camera = typeof s.camera === 'string' ? { move: s.camera } : { ...(s.camera || {}) }; if (o.camera.at != null) o.camera.at = at(o.camera.at, sp, `${id} camera`);
    if (i && T.len) events.push({ t: o.trans.s, sfx: type === 'rip' ? 'rip' : 'slide' });
    o.fx.forEach(f => { const k = { impact: 'boom', lightning: 'thunder', smoke: 'puff', portal: 'magic', flash: 'boom', sparkles: 'chime' }[f.fx]; if (k && (f.cued || f.fx === 'lightning')) events.push({ t: f.at, sfx: k }); });
    o.shout.forEach(q => events.push({ t: q.at, sfx: 'pop' })); (s.sfx || []).forEach((q, j) => events.push({ t: at(q.at, sp, `${id} sfx[${j}]`), sfx: q.name, gain: q.gain }));
    o.props.forEach(q => { if (q.at > 0) events.push({ t: q.at, sfx: 'pop', gain: .7 }); }); if (o.insert && ['pencil', 'pen'].includes(o.insert.tool)) events.push({ t: o.insert.from, sfx: 'scribble', dur: o.insert.to - o.insert.from });
    if (o.camera.move === 'punch') events.push({ t: o.camera.at ?? sp.t0, sfx: 'whoosh' });
    o.cast.forEach(c => { if (c.enter === 'drop') events.push({ t: sp.t0 + .32, sfx: 'boom', gain: .7 }); if (c.enter === 'pop') events.push({ t: sp.t0 + .05, sfx: 'puff' }); });
    if (story.captions !== false) chunk(sp.words, story.captionWords || 3, story.captionChars || 17).forEach(w => captions.push({ s: w[0].s, words: w, seed: captions.length }));
    return o;
  });
  captions.forEach((c, i) => c.e = captions[i + 1]?.s ?? Math.min(dur, c.words.at(-1).e + .5));
  return { dur, scenes, captions, events: events.sort((a, b) => a.t - b.t), silences: scenes.filter(s => s.silence).map(s => [s.t0 - .1, s.t1 - .1]), problems };
}
return { resolve, tokens, norm, spread, align, chunk, WIPES };
});
