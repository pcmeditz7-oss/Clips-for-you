"""The old shot list, played and filmed like the user's own video: their people, 30 pictures a second, hard cuts, everybody always a little in motion."""
import copy, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../cast'))
import importlib.util as U; _s = U.spec_from_file_location('newcast', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../cast/cast.py')); _m = U.module_from_spec(_s); _s.loader.exec_module(_m); CAST = _m.CAST
LAT = [.22, .30, .42]                                   # her creeping hair has the colour of her own
SET = {'haveli': (1.15, .64, .68), 'bluedoor': (1.12, 1.18, 1.30), 'bawarchi': (1.05, .66, .66), 'kamra': (1.06, .74, .76), 'galiyara': (1.0, .82, .82)}                         # hemi, key, face: these faces are lighter than the old ones
NEAR = ('comb',)                                           # somebody's hand is in somebody's hair: small movements only
def modern(F):
    F = copy.deepcopy(F); F.update(fps=30, grid=2, life=1, cast=CAST, gain={'s1': 1.05, 's3': 1.08, 's5': 1.22, 's6': 1.2})
    for b in F['beats']:
        for s in b['shots']:
            fx = s.get('fx') or {}; st = s.get('set') or b.get('set')
            for k in ('sin', 'sout', 'aberr'): fx.pop(k, None)
            if fx.get('fin') != 'flash': fx.pop('fin', None)
            fx.pop('fout', None)
            for k, q in (('shake', .6), ('flick', .6)):
                if k in fx: fx[k] = round(fx[k] * q, 2)
            if fx: s['fx'] = fx
            else: s.pop('fx', None)
            if st == 'galiyara' and any(c['who'] == 'khala_asli' for c in s['cast']): L = s.get('light') or {}; s['light'] = {**L, 'key': round(L.get('key', 1) * .86, 3), 'face': round(L.get('face', 1) * .82, 3)}
            if ((s.get('setOpts') or {}).get('subah') or (b.get('setOpts') or {}).get('subah')): L = s.get('light') or {}; s['light'] = {**L, 'key': round(L.get('key', 1) * .88, 3), 'face': round(L.get('face', 1) * .82, 3)}
            if b['id'] == 's6_20' and len(s['cast']) == 2 and any(c['who'] == 'khala_asli' for c in s['cast']): L = s.get('light') or {}; s['light'] = {k: round(L.get(k, 1) * 1.4, 3) for k in ('hemi', 'key', 'face')}   # the girl who hides must be seen
            if st in SET: L = s.get('light') or {}; h, k, f = SET[st]; W = {c['who'] for c in s['cast']}; k, f = (k * 1.14, f * 1.26) if W == {'khala'} and st in ('haveli', 'kamra') else (k * 1.06, f * 1.12) if 'khala' in W and st == 'kamra' else (k, f); s['light'] = {**L, 'hemi': round(L.get('hemi', 1) * h, 3), 'key': round(L.get('key', 1) * k, 3), 'face': round(L.get('face', 1) * f, 3)}
            if s['cam'].get('frame') == 'INSERT' and isinstance(s['cam'].get('on'), list) and s['cam']['on'][0] == .092: L = s['light']; L['key'] = round(L['key'] * 1.45, 3); L['face'] = round(L['face'] * 1.5, 3)   # the knots must be seen
            if st == 'bluedoor' and any(p['type'] == 'lat' for p in s.get('props') or []): L = s.get('light') or {}; s['light'] = {**L, 'hemi': round(L.get('hemi', 1) * 1.25, 3), 'key': round(L.get('key', 1) * 1.5, 3), 'face': round(L.get('face', 1) * 1.2, 3)}   # black hair on the dark blue door
            if b['id'] == 's3_00' and s['cam'].get('frame') == 'INSERT' and s is b['shots'][0]: L = s['light']; s['light'] = {**L, 'hemi': round(L['hemi'] * 1.7, 3), 'key': round(L['key'] * 1.8, 3), 'face': round(L['face'] * 2.6, 3)}   # her feet are turned round: this must be seen
            if b['id'] in ('s4_33', 's6_00') and not s['cast'] and st == 'haveli': L = s['light']; s['light'] = {k: round(v * 1.6, 3) for k, v in L.items()}   # the chain on the stairs
            for p in s.get('props') or []:
                if p['type'] == 'joote' and any(c.get('pose') == 'offer' for c in s['cast']) and isinstance(p.get('off'), list): p['off'] = [round(p['off'][0] - .034, 3), *p['off'][1:]]   # in the middle of both hands
            P = s.get('props') or []; comb = any(p['type'] in NEAR for p in P); table = any(p['type'] == 'dastarkhwan' for p in P)
            for p in P:
                if p['type'] == 'lat' and not p.get('pale'): p.setdefault('col', LAT)
            for c in s['cast']:
                if comb or (len(s['cast']) > 1 and isinstance(c.get('pose'), dict) and 'rpole' in c['pose']): c.setdefault('life', .45)
                if comb and c['who'] == 'zara': c.update(who='zara_khuli'); c['as'] = 'zara'
                ps = c.get('pose'); ps = ps if isinstance(ps, dict) else {}
                if ps.get('lean', 0) < -1: c['life'] = .35     # lies in bed
                if c.get('pose') == 'hang': c['life'] = .6
                if st == 'haveli' and -.5 < c['pos'][1] < -.25 and c['who'] != 'nani':   # around the cloth: these robes are wider
                    x, y, z = c['pos']
                    if abs(x) > 1.1 and z > -.2: d = [.10 * (1 if x > 0 else -1), 0]
                    elif -.75 < z < -.5: d = [.07 * x / .6, -.08]
                    else: d = None
                    if d:
                        for k in ('pos', 'pos2'):
                            if k in c and c[k][1] < -.25: c[k] = [round(c[k][0] + d[0], 3), c[k][1], round(c[k][2] + d[1], 3)]
    return F
