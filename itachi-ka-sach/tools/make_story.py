"""Turn the scene script (story.json) + key art (art/sNN.png) into story_anime.json + art.js for the toon-story-shorts engine.
usage: python make_story.py PROJECT_DIR"""
import base64, io, json, os, sys
from PIL import Image

P = sys.argv[1]; src = json.load(open(f'{P}/story.json', encoding='utf8'))
# shots per scene: (image, spoken word the shot starts on or None, [zoom, centre x, centre y] start -> end)
SHOTS = {
 's01': [('s01', None, [1.6, .55, .25], [1.3, .5, .25])],
 's02': [('s02', None, [1.05, .5, .55], [1.22, .5, .42])],
 's03': [('s03a', None, [1.04, .5, .5], [1.16, .5, .42]), ('s03b', 'mere', [1.05, .5, .5], [1.18, .5, .5])],
 's04': [('s04a', None, [1.04, .5, .5], [1.2, .5, .42]), ('s04b', 'Kehta', [1.05, .5, .5], [1.16, .5, .4])],
 's05': [('s05', None, [1.05, .5, .5], [1.25, .5, .5])],
 's06': [('s06a', None, [1.05, .5, .5], [1.2, .5, .35]), ('s06b', 'sirf', [1.05, .5, .45], [1.25, .5, .4])],
 's07': [('s07', None, [1.04, .5, .5], [1.28, .5, .4])],
 's08': [('s08a', None, [1.05, .5, .5], [1.18, .5, .35]), ('s08b', 'nafrat', [1.22, .5, .45], [1.05, .5, .5])],
 's09': [('s09', None, [1.75, .32, .8], [1.42, .35, .85])],
 's10': [('s10b', None, [1.18, .45, .4], [1.18, .55, .4]), ('s10a', 'aamne', [1.05, .5, .45], [1.2, .5, .38])],
 's11': [('s11a', None, [1.05, .5, .5], [1.25, .5, .45]), ('s11b', 'haarne', [1.2, .5, .4], [1.06, .5, .45])],
 's12': [('s12a', None, [1.04, .5, .5], [1.2, .5, .42]), ('s12b', 'ungli', [1.05, .5, .45], [1.2, .5, .42])],
 's13': [('s13', None, [1.05, .5, .5], [1.28, .5, .36])],
 's14': [('s14', None, [1.22, .5, .3], [1.45, .5, .22])],
 's15': [('s15a', None, [1.18, .5, .5], [1.04, .5, .5]), ('s15b', 'hero', [1.04, .5, .5], [1.16, .5, .42])],
}
FX = {
 's02': [{'fx': 'speed', 'at': 'hoshiyar', 'out': 'ninja'}], 's03': ['petals'], 's04': ['petals'], 's05': ['embers'],
 's07': ['rain'], 's09': ['snow'], 's10': ['rain', {'fx': 'lightning', 'at': 'aamne'}], 's11': ['rain', {'fx': 'flash', 'at': 'haarne'}],
 's12': ['rain'], 's13': ['rain'], 's15': ['petals'],
}
TRANS = {'s02': 'rip', 's03': 'slide-left', 's04': 'cut', 's05': 'rip', 's06': 'slide-left', 's07': 'slide-down', 's08': 'slide-left', 's09': 'slide-left',
         's10': 'rip', 's11': 'flash', 's12': 'slide-left', 's13': 'cut', 's14': 'rip', 's15': 'slide-up'}
SFX = {'s05': [{'name': 'thunder', 'at': 'bagawat', 'gain': .7}], 's04': [{'name': 'tick', 'at': 'ungli'}], 's12': [{'name': 'heartbeat', 'at': 'ungli'}]}
HIT = {'s11': 'haarne'}

scenes = []
for s in src['scenes']:
    i = s['id']
    n = {k: s[k] for k in ('id', 'say', 'speak', 'silence', 'hold') if k in s}
    n.update(set='anime', time='day', camera='hold', noAmbient=True, fx=[{'fx': 'art', 'img': g, 'from': a, 'to': b, 'hit': i in HIT and j == 1, **({'at': w} if w else {})} for j, (g, w, a, b) in enumerate(SHOTS[i])] + FX.get(i, []))
    if i in TRANS: n['transition'] = TRANS[i]
    if i in SFX: n['sfx'] = SFX[i]
    scenes.append(n)
out = {'title': src['title'], 'world': 'shadow-village', 'music': 'dark', 'voice': {'dir': 'voice'}, 'grain': 0.04, 'customSetsFile': 'art.js', 'scenes': scenes}
json.dump(out, open(f'{P}/story_anime.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)

js = ["window.CUSTOM_SETS = { anime: { far(p) { p.rc(-300, -300, 1400, 2000, { fill: '#0d0d14', ink: false }); } } };", 'window.ART = {};']
for g in [q[0] for v in SHOTS.values() for q in v]:
    im = Image.open(f'{P}/art/{g}.png').convert('RGB'); buf = io.BytesIO(); im.save(buf, 'JPEG', quality=95, subsampling=0)
    js.append(f"(ART['{g}'] = new Image()).src = 'data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}';")
js.append('''T.FX.art = (p, _, f) => { const s = Player.tl.scenes.find(q => q.fx.some(z => z.img === f.img)), t = Player.now ?? 0, im = ART[f.img], x = p.c;
  const L = s.fx.filter(q => q.fx === 'art'), nx = L[L.findIndex(q => q.img === f.img) + 1], a0 = f.cued ? f.at : s.t0 - .4, a1 = nx ? nx.at : s.t1 + .4, u = T.ease.sine(T.clamp((t - a0) / (a1 - a0))), v = f.from.map((q, i) => T.lerp(q, f.to[i], u)), hit = s.fx.find(q => q.fx === 'flash'), d = f.hit && hit ? t - hit.at : -1, k = d >= 0 && d < .5 ? 1 - d / .5 : 0;
  const z = Math.max(T.W / im.width, T.H / im.height) * (v[0] + .12 * k), w = im.width * z, h = im.height * z;
  const X = T.clamp(T.W / 2 - v[1] * w + Math.sin(t * 71) * 9 * k, T.W - w, 0), Y = T.clamp(T.H / 2 - v[2] * h + Math.cos(t * 83) * 9 * k, T.H - h, 0);
  x.save(); x.imageSmoothingQuality = 'high'; x.drawImage(im, X, Y, w, h); x.restore(); };
(() => { const r = Player.render; Player.render = t => { Player.now = t; return r(t); }; const i = Player.init; Player.init = async (...a) => { await Promise.all(Object.values(ART).map(m => m.decode())); return i(...a); }; })();''')
open(f'{P}/art.js', 'w').write('\n'.join(js)); print('story_anime.json + art.js written')
