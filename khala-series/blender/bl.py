# Builds one shot of the film in Blender and renders it with Cycles.
# python bl.py DATA OUT --shot 2 [--frames 47,60 | --range a:b] [--res .5] [--spp 32]
import bpy, json, math, os, sys, time, argparse
import numpy as np
from mathutils import Matrix, Vector
A = argparse.ArgumentParser(); A.add_argument('data'); A.add_argument('out'); A.add_argument('--shot', type=int, required=True); A.add_argument('--frames'); A.add_argument('--range')
A.add_argument('--res', type=float, default=.5); A.add_argument('--spp', type=int, default=32); A.add_argument('--threads', type=int, default=0); A.add_argument('--size', default='1920x1080'); A.add_argument('--save'); A.add_argument('--quick', action='store_true'); A = A.parse_args()
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # the film's y-up world -> Blender's z-up world
Cn = np.array(C)
F = json.load(open(f'{A.data}/film.json')); S = json.load(open(f'{A.data}/s{A.shot:02d}.json'))
for _m in F['mats']:
    for _k in ('color','rough','metal','emis','emisK','opacity','transparent','alphaTest','side','vc','spec','sheen','sheenColor','coat','coatRough','add','map','normal','nscale','bump','bscale','emap','tag'): _m.setdefault(_k, None)
    if _m['metal'] == 1 and _m['rough'] == 1:  # scanned things keep metal and gloss in a picture that is not exported: brass stays metal, wood is wood
        _b = any(w in (_m.get('name') or '').lower() for w in ('brass', 'chandelier', 'lantern', 'iron', 'chain')); _m['metal'], _m['rough'] = (.85, .42) if _b else (0., .55)
    if (_m.get('name') or '').endswith('_flame'): _m['add'], _m['transparent'], _m['alphaTest'], _m['opacity'] = True, True, 0, 6.  # the flame picture has a black ground: only its light is added
    if (_m.get('name') or '').endswith('_glass'): _m['transparent'], _m['alphaTest'], _m['metal'], _m['rough'], _m['opacity'], _m['map'] = True, 0, 0., .06, .10 if 'frame' in _m['name'] else .22, None
for _o in F['objs']:
    if _o['icol']:
        for _q in _o['mats']: F['mats'][_q]['vc'] = True; F['mats'][_q]['color'] = [.55 * _c for _c in F['mats'][_q]['color']]
BIN = {}
def raw(shot):
    if shot not in BIN: BIN[shot] = np.memmap(f'{A.data}/s{shot:02d}.bin', np.uint8, 'r')
    return BIN[shot]
def arr(shot, off, n, t=np.float32): return np.frombuffer(raw(shot)[off:off + n * 4].tobytes(), t)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sc = bpy.context.scene; COL = sc.collection
TREE = lambda m: m.node_tree
# ------------------------------------------------------------------ pictures and materials
IM = {}
def image(i, srgb):
    k = (i, srgb)
    if k not in IM:
        im = bpy.data.images.load(f'{A.data}/t{i}.png', check_existing=False); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; IM[k] = im
    return IM[k]
class N:  # tiny helper to write node trees in one line each
    def __init__(s, nt): s.t = nt
    def __call__(s, kind, _out=0, **k):
        n = s.t.nodes.new(kind); sock = {}
        for a, v in k.items():
            if a.startswith('_'): sock[a[1:]] = v
            else: setattr(n, a, v)
        for a, v in sock.items():
            q = n.inputs[int(a)] if a.isdigit() else next(i for i in n.inputs if i.name.replace(' ', '') == a and i.enabled)
            s.set(q, v)
        return n
    def set(s, q, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, q)
        elif isinstance(v, bpy.types.Node): s.t.links.new(v.outputs[0], q)
        else: q.default_value = v
def tex(n, ref, srgb=None, uvn='UVMap'):
    e = ref['m']; uv = n('ShaderNodeUVMap', uv_map=uvn).outputs[0]
    sx, sy, r, ox, oy = e[0], e[4], e[1], e[6], e[7]
    if abs(r) > 1e-6 or abs(e[3]) > 1e-6:  # turned picture: full 2x2
        x = n('ShaderNodeVectorMath', operation='DOT_PRODUCT', _0=uv, _1=(e[0], e[3], 0)).outputs['Value']; y = n('ShaderNodeVectorMath', operation='DOT_PRODUCT', _0=uv, _1=(e[1], e[4], 0)).outputs['Value']
        uv = n('ShaderNodeCombineXYZ', _X=x, _Y=y).outputs[0]; sx = sy = 1
    s, o = (sx, sy, 1), (ox, oy, 0)
    if not ref['flip']: s, o = (sx, -sy, 1), (ox, 1 - oy, 0)
    m = n('ShaderNodeVectorMath', operation='MULTIPLY_ADD', _0=uv, _1=s, _2=o)
    return n('ShaderNodeTexImage', image=image(ref['i'], ref['srgb'] if srgb is None else srgb), extension='REPEAT' if ref['wrap'] else 'EXTEND', _Vector=m.outputs[0])
MT = {}; DIS = {}; TIME = []; DK = {}
def dark(ref):  # black cloth keeps very little of the dusty sheen, or it turns grey-brown under the lamps
    if not ref: return 1.
    i = ref['i']
    if i not in DK: import cv2; q = cv2.imread(f'{A.data}/t{i}.png', -1); DK[i] = float(np.clip(((q[::16, ::16, :3] / 255.) ** 2.2).mean() * 14, .12, 1))
    return DK[i]
WET = 'wet' in S['id']  # her hem and feet are dripping, that is how the film gives her away
is_drop = lambda d: d['type'] == 'MeshStandardMaterial' and d['transparent'] and (d['rough'] or 1) < .1 and not d['map'] and not is_water(d)
is_water = lambda d: d['type'] == 'MeshStandardMaterial' and d['transparent'] and (d['rough'] or 1) < .1 and not d['map'] and (d['metal'] or 0) > .3 and max(d['color']) < .1
def material(i, dis=-1):
    k = (i, dis)
    if k in MT: return MT[k]
    d = F['mats'][i]; m = bpy.data.materials.new(f'm{i}' + (f'_d{dis}' if dis >= 0 else '')); nt = m.node_tree; nt.nodes.clear(); n = N(nt); out = n('ShaderNodeOutputMaterial'); col = d['color'] or [1, 1, 1]; tag = d['tag']
    t = tex(n, d['map']) if d['map'] else None; c = None
    if t:
        c = t.outputs['Color']
        if min(col) < .999 or max(col) > 1.001: c = n('ShaderNodeVectorMath', operation='MULTIPLY', _0=c, _1=col).outputs[0]
    else: c = n('ShaderNodeRGB'); c.outputs[0].default_value = (*col, 1); c = c.outputs[0]
    if d['vc']: c = n('ShaderNodeVectorMath', operation='MULTIPLY', _0=c, _1=n('ShaderNodeAttribute', attribute_name='Col').outputs['Vector']).outputs[0]
    alpha = None
    if d['alphaTest'] and t: alpha = n('ShaderNodeMath', operation='GREATER_THAN', _0=t.outputs['Alpha'], _1=d['alphaTest']).outputs[0]
    elif d['transparent']: alpha = n('ShaderNodeMath', operation='MULTIPLY', _0=t.outputs['Alpha'] if t else 1., _1=d['opacity']).outputs[0]
    if d['transparent'] and not d['add'] and t and d['map'].get('wrap') and d['type'] == 'MeshBasicMaterial':  # drifting mist: its two ends melt away instead of stopping at a line
        gx = n('ShaderNodeSeparateXYZ', _0=n('ShaderNodeTexCoord').outputs['Generated']).outputs['X']; ed = n('ShaderNodeMath', operation='ABSOLUTE', _0=n('ShaderNodeMath', operation='SUBTRACT', _0=gx, _1=.5).outputs[0]).outputs[0]
        alpha = n('ShaderNodeMath', operation='MULTIPLY', _0=alpha, _1=n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', _0=ed, _1=.5, _2=.22, _3=0., _4=1.).outputs[0]).outputs[0]
    def clear(sh, a): return n('ShaderNodeMixShader', _0=a, _1=n('ShaderNodeBsdfTransparent'), _2=sh).outputs[0]
    if d['add']:  # a glow painted on air
        e = n('ShaderNodeEmission', _Color=c, _Strength=n('ShaderNodeMath', operation='MULTIPLY', _0=t.outputs['Alpha'] if t else 1., _1=d['opacity'] * .55)); sh = n('ShaderNodeAddShader', _0=n('ShaderNodeBsdfTransparent'), _1=e).outputs[0]
    elif is_water(d):
        p = n('ShaderNodeTexCoord').outputs['Object']; q = n('ShaderNodeVectorMath', operation='LENGTH', _0=n('ShaderNodeVectorMath', operation='SUBTRACT', _0=p, _1=(.05, -.03, 0)).outputs[0]).outputs['Value']; tm = n('ShaderNodeValue'); TIME.append(tm)
        ph = n('ShaderNodeMath', operation='SUBTRACT', _0=n('ShaderNodeMath', operation='MULTIPLY', _0=q, _1=85.).outputs[0], _1=n('ShaderNodeMath', operation='MULTIPLY', _0=tm.outputs[0], _1=9.).outputs[0]).outputs[0]
        hh = n('ShaderNodeMath', operation='MULTIPLY', _0=n('ShaderNodeMath', operation='SINE', _0=ph).outputs[0], _1=n('ShaderNodeMapRange', _0=q, _1=.0, _2=.46, _3=1., _4=.15).outputs[0]).outputs[0]
        z = n('ShaderNodeTexNoise', noise_dimensions='4D', _Vector=p, _Scale=9., _Detail=2., _W=n('ShaderNodeMath', operation='MULTIPLY', _0=tm.outputs[0], _1=.5).outputs[0]).outputs[0]; hh = n('ShaderNodeMath', operation='MULTIPLY_ADD', _0=z, _1=2.2, _2=hh).outputs[0]
        nn = n('ShaderNodeBump', _Strength=1., _Distance=.0032, _Height=hh).outputs[0]
        sh = n('ShaderNodeMixShader', _0=n('ShaderNodeMath', operation='MULTIPLY_ADD', use_clamp=True, _0=n('ShaderNodeFresnel', _IOR=1.33, _Normal=nn).outputs[0], _1=1.5, _2=.05).outputs[0], _1=n('ShaderNodeBsdfRefraction', _Color=(.50, .72, .70, 1), _Roughness=0., _IOR=1.30, _Normal=nn), _2=n('ShaderNodeBsdfAnisotropic', _Color=(.9, .95, 1, 1), _Roughness=.03, _Normal=nn)).outputs[0]
    elif is_drop(d) and d['rough'] < .03:  # tears: a thin wet line that catches the lamps
        sh = n('ShaderNodeMixShader', _0=.07, _1=n('ShaderNodeBsdfTransparent'), _2=n('ShaderNodeBsdfDiffuse', _Color=(.95, .86, .80, 1))).outputs[0]; sh = n('ShaderNodeMixShader', _0=n('ShaderNodeMath', operation='MULTIPLY_ADD', use_clamp=True, _0=n('ShaderNodeFresnel', _IOR=1.45).outputs[0], _1=1.6, _2=.05).outputs[0], _1=sh, _2=n('ShaderNodeBsdfAnisotropic', _Roughness=.12)).outputs[0]
    elif is_drop(d): sh = n('ShaderNodeMixShader', _0=.45, _1=n('ShaderNodeBsdfTransparent'), _2=n('ShaderNodeBsdfGlass', _Color=(.95, .98, 1, 1), _Roughness=.02, _IOR=1.33)).outputs[0]  # falling drops and tears
    elif d['type'] == 'MeshBasicMaterial':
        if max(col) < .05: sh = n('ShaderNodeBsdfDiffuse', _Color=c).outputs[0]
        else: sh = n('ShaderNodeEmission', _Color=c, _Strength=1.0).outputs[0]
        if alpha: sh = clear(sh, alpha)
    else:
        rough = d['rough'] if d['rough'] is not None else .8
        b = n('ShaderNodeBsdfPrincipled', _Roughness=rough, _Metallic=d['metal'] or 0.); n.set(b.inputs['Base Color'], c); I = b.inputs
        nor = None
        if d['normal']:
            q = tex(n, d['normal'], False); nor = n('ShaderNodeNormalMap', _Strength=min(1.6, (d['nscale'] or [1])[0]), _Color=q.outputs['Color'], uv_map='UVMap').outputs[0]
        if d['bump']:
            q = tex(n, d['bump'], False); k1 = dict(_Strength=min(1., .35 * (d['bscale'] or 1)), _Distance=.0012, _Height=q.outputs['Color'])
            if nor: k1['_Normal'] = nor
            nor = n('ShaderNodeBump', **k1).outputs[0]
        if tag == 'skin':
            I['Subsurface Weight'].default_value = .30; I['Subsurface Radius'].default_value = (1., .32, .16); I['Subsurface Scale'].default_value = .010; I['Roughness'].default_value = max(.42, rough * .78); I['Specular IOR Level'].default_value = .42
            z = n('ShaderNodeTexNoise', _Scale=900., _Detail=2., _Vector=n('ShaderNodeTexCoord').outputs['Object']); k1 = dict(_Strength=.10, _Distance=.0006, _Height=z.outputs[0])
            if nor: k1['_Normal'] = nor
            nor = n('ShaderNodeBump', **k1).outputs[0]
        if tag in ('cloth', 'veil') or (d['sheen'] and tag != 'skin'):
            I['Roughness'].default_value = .82; I['Sheen Weight'].default_value = .45 * dark(d['map']); I['Sheen Roughness'].default_value = .38; n.set(I['Sheen Tint'], n('ShaderNodeMix', data_type='RGBA', _0=.45, _6=c, _7=(1, 1, 1, 1)).outputs[2]); I['Specular IOR Level'].default_value = .25
            if d['map'] and dark(d['map']) <= .1201: I['Specular IOR Level'].default_value = .13; I['Specular Tint'].default_value = (.62, .76, 1, 1); I['Sheen Weight'].default_value = .035  # black stays black in the lamp light
        if d['spec'] is not None and tag != 'skin': I['Specular IOR Level'].default_value = min(I['Specular IOR Level'].default_value, .5 * d['spec'])
        if tag == 'eye': I['Roughness'].default_value = .22; I['Coat Weight'].default_value = 1.; I['Coat Roughness'].default_value = .02
        if WET and tag in ('cloth', 'skin'):
            hz = n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP', _0=n('ShaderNodeMath', operation='MULTIPLY_ADD', _0=n('ShaderNodeTexNoise', _Scale=14., _Vector=n('ShaderNodeNewGeometry').outputs['Position']).outputs[0], _1=.16, _2=n('ShaderNodeSeparateXYZ', _0=n('ShaderNodeNewGeometry').outputs['Position']).outputs['Z']).outputs[0], _1=.22, _2=.52, _3=1., _4=0.).outputs[0]
            n.set(I['Coat Weight'], n('ShaderNodeMath', operation='MULTIPLY', _0=hz, _1=.85).outputs[0]); I['Coat Roughness'].default_value = .16
            if tag == 'cloth': n.set(I['Base Color'], n('ShaderNodeMix', data_type='RGBA', _0=hz, _6=c, _7=n('ShaderNodeVectorMath', operation='MULTIPLY', _0=c, _1=(.42, .44, .48)).outputs[0]).outputs[2])
        if d['coat']: I['Coat Weight'].default_value = d['coat']; I['Coat Roughness'].default_value = d['coatRough']
        if nor: n.set(I['Normal'], nor)
        if d['emisK'] and max(d['emis'] or [0]) > 0:
            e = d['emis']; q = n('ShaderNodeVectorMath', operation='MULTIPLY', _0=tex(n, d['emap']).outputs['Color'], _1=e).outputs[0] if d['emap'] else None
            if q: n.set(I['Emission Color'], q)
            else: I['Emission Color'].default_value = (*e, 1)
            I['Emission Strength'].default_value = d['emisK'] * (1.0 if tag != 'eye' else 1.3)
        if alpha: n.set(I['Alpha'], alpha)
        sh = b.outputs[0]
        if tag == 'veil': sh = n('ShaderNodeMixShader', _0=.30, _1=sh, _2=n('ShaderNodeBsdfTranslucent', _Color=c)).outputs[0]  # thin cloth lets the lamps shine through
    if d['side'] == 1: sh = n('ShaderNodeMixShader', _0=n('ShaderNodeNewGeometry').outputs['Backfacing'], _1=n('ShaderNodeBsdfTransparent'), _2=sh).outputs[0]
    if dis >= 0: sh = dissolve(n, sh, dis)
    n.set(out.inputs[0], sh); MT[k] = m; return m
def dis_nodes(j):  # one empty per body gives the shader that body's own space
    if j not in DIS:
        e = bpy.data.objects.new(f'body{j}', None); COL.objects.link(e); DIS[j] = {'root': e, 'val': []}
    return DIS[j]
def dissolve(n, sh, j):
    D = dis_nodes(j); p = n('ShaderNodeTexCoord', object=D['root']).outputs['Object']  # Blender axes: x, -z, y
    v = n('ShaderNodeVectorMath', operation='SUBTRACT', _0=p, _1=(0, -.08, 1.52)).outputs[0]; v = n('ShaderNodeVectorMath', operation='MULTIPLY', _0=v, _1=(1, 1, .8)).outputs[0]
    L = n('ShaderNodeMath', operation='MULTIPLY', _0=n('ShaderNodeVectorMath', operation='LENGTH', _0=v).outputs['Value'], _1=.62).outputs[0]
    for sc_, w in ((9., .50), (24., .32), (70., .18)):
        z = n('ShaderNodeTexNoise', _Scale=sc_, _Detail=0., _Vector=p).outputs[0]; z = n('ShaderNodeMapRange', _0=z, _1=.22, _2=.78, _3=0., _4=1.).outputs[0]; L = n('ShaderNodeMath', operation='MULTIPLY_ADD', _0=z, _1=w * .42, _2=L).outputs[0]
    k = n('ShaderNodeValue'); s = n('ShaderNodeValue'); ed = n('ShaderNodeRGB'); D['val'].append((k, s, ed))
    dE = n('ShaderNodeMath', operation='MULTIPLY', _0=n('ShaderNodeMath', operation='SUBTRACT', _0=L, _1=k.outputs[0]).outputs[0], _1=s.outputs[0]).outputs[0]
    rim = n('ShaderNodeMapRange', _0=dE, _1=0., _2=.030, _3=1., _4=0.).outputs[0]; rim = n('ShaderNodeMath', operation='POWER', _0=rim, _1=2.).outputs[0]
    hot = n('ShaderNodeAddShader', _0=n('ShaderNodeMixShader', _0=rim, _1=sh, _2=n('ShaderNodeBsdfDiffuse', _Color=(.01, .008, .008, 1))).outputs[0], _1=n('ShaderNodeEmission', _Color=ed.outputs[0], _Strength=n('ShaderNodeMath', operation='MULTIPLY', _0=rim, _1=7.).outputs[0])).outputs[0]
    return n('ShaderNodeMixShader', _0=n('ShaderNodeMath', operation='GREATER_THAN', _0=dE, _1=0.).outputs[0], _1=n('ShaderNodeBsdfTransparent'), _2=hot).outputs[0]
def hair_mat(i, dis=-1):
    k = ('hair', i, dis)
    if k in MT: return MT[k]
    m = bpy.data.materials.new(f'hair{i}'); nt = m.node_tree; nt.nodes.clear(); n = N(nt); out = n('ShaderNodeOutputMaterial')
    a = n('ShaderNodeAttribute', attribute_name='tone').outputs['Color']
    b = n('ShaderNodeBsdfHairPrincipled', model='CHIANG', parametrization='COLOR', _Color=a, _Roughness=.34, _RadialRoughness=.50, _Coat=.0, _IOR=1.5 if not F['mats'][i]['map'] or dark(F['mats'][i]['map']) > .1201 else 1.36); sh = b.outputs[0]
    if dis >= 0: sh = dissolve(n, sh, dis)
    n.set(out.inputs[0], sh); MT[k] = m; return m
def rain_mat():
    if 'rain' not in MT:
        m = bpy.data.materials.new('rain'); nt = m.node_tree; nt.nodes.clear(); n = N(nt); out = n('ShaderNodeOutputMaterial')
        n.set(out.inputs[0], n('ShaderNodeMixShader', _0=.30, _1=n('ShaderNodeBsdfTransparent'), _2=n('ShaderNodeEmission', _Color=(.40, .55, .82, 1), _Strength=.95)).outputs[0]); MT['rain'] = m
    return MT['rain']

# ------------------------------------------------------------------ geometry
def is_hair(mi, g=None):
    d = F['mats'][mi]
    if d['type'] == 'MeshPhysicalMaterial' and d['alphaTest'] and d['vc'] and abs(d['alphaTest'] - .42) < .001 and d['map']: return True
    if g and d['type'] == 'MeshStandardMaterial' and d['vc'] and not d['map'] and d['side'] == 2 and g['ni'] > 3000: return arr(g['shot'], g['ix'], 6, np.uint32).tolist() == [0, 2, 1, 1, 2, 3]
    return False
def HS():  # far away a hair is much thinner than a pixel and only makes noise: draw fewer and thicker ones there
    fr = S['F'][0]; c0 = np.array(fr['cam'])[12:15]; hd = [np.linalg.norm(np.array(a[0]) - c0) for a in fr['an'].values()]
    if not hd: return 1.
    px = 2 * min(hd) * math.tan(math.radians(fr['fov']) / 2) / (int(A.size.split('x')[1]) * A.res); return float(np.clip(px * .30 / .00023, 1, 4.))
class Obj:
    def __init__(s, oid, gid, dis, mats):
        s.id, s.o, s.g, s.gid = oid, F['objs'][oid], F['geos'][gid], gid; o, g = s.o, s.g; s.hair = s.line = s.water = None; sh = g['shot']; s.pos0 = arr(sh, g['pos'], g['n'] * 3).reshape(-1, 3)
        if g.get('line'): s.make_line(); return
        if is_hair(mats[0], g): s.make_hair(mats[0], dis); return
        ix = arr(sh, g['ix'], g['ni'], np.uint32) if g['ni'] else np.arange(g['n'], dtype=np.uint32); a, c = g['range']
        if c >= 0: ix = ix[a:a + c]
        nrm = arr(sh, g['nrm'], g['n'] * 3).reshape(-1, 3) if g['nrm'] >= 0 else None; uv = arr(sh, g['uv'], g['n'] * 2).reshape(-1, 2) if g['uv'] >= 0 else None; col = arr(sh, g['col'], g['n'] * g['colN']).reshape(-1, g['colN'])[:, :3] if g['col'] >= 0 else None; P = s.pos0; K = max(1, o['count'])
        if o['count']:  # many small copies become one mesh
            ix = (ix[None] + (np.arange(K) * g['n'])[:, None]).ravel(); P = np.tile(P, (K, 1)); nrm = np.tile(nrm, (K, 1)); uv = np.tile(uv, (K, 1)) if uv is not None else None; col = np.repeat(np.array(o['icol'], np.float32).reshape(-1, 3), g['n'], 0) if o['icol'] else None
        T = len(ix) // 3; me = bpy.data.meshes.new(f'g{gid}'); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(T * 3); me.loops.foreach_set('vertex_index', ix[:T * 3].astype(np.int32)); me.polygons.add(T); me.polygons.foreach_set('loop_start', np.arange(T, dtype=np.int32) * 3)
        if uv is not None: u = me.uv_layers.new(name='UVMap'); u.uv.foreach_set('vector', uv[ix[:T * 3]].astype(np.float32).ravel())
        if col is not None: q = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q.data.foreach_set('color', np.c_[col, np.ones(len(col))].astype(np.float32).ravel())
        for m in mats: me.materials.append(material(m, dis))
        if g['groups'] and len(mats) > 1:
            mi = np.zeros(T, np.int32)
            for q in g['groups']: mi[q['start'] // 3:(q['start'] + q['count']) // 3] = q['materialIndex']
            me.polygons.foreach_set('material_index', mi)
        me.update(calc_edges=True); s.me = me; s.nat = me.attributes.new('custom_normal', 'FLOAT_VECTOR', 'POINT') if nrm is not None else None
        if s.nat: s.nat.data.foreach_set('vector', nrm.astype(np.float32).ravel())
        s.ob = bpy.data.objects.new(o['who'] + o['name'] + f'_{oid}', me); COL.objects.link(s.ob); s.ob.visible_shadow = bool(o['cast']); s.mats = mats; s.dis = dis
        if is_drop(F['mats'][mats[0]]): s.ob.visible_shadow = False
        if is_water(F['mats'][mats[0]]): s.ob.visible_shadow = False; s.water = True
        if F['mats'][mats[0]]['add']: s.ob.visible_shadow = s.ob.visible_diffuse = s.ob.visible_glossy = False
    def make_line(s):
        n = s.g['n'] // 2; h = bpy.data.hair_curves.new('rain'); h.add_curves([2] * n); s.h = h; s.line = True; h.attributes.new('radius', 'FLOAT', 'POINT').data.foreach_set('value', np.full(n * 2, .0007, np.float32)); h.materials.append(rain_mat()); s.ob = bpy.data.objects.new('rain', h); COL.objects.link(s.ob); s.ob.visible_shadow = False; s.set(s.pos0, None)
    def make_hair(s, mi, dis):
        """Flat strips of painted hair become real strands: each strip is a small lock of STR hairs that bend with it."""
        g = s.g; ix = arr(g['shot'], g['ix'], g['ni'], np.uint32).reshape(-1, 3); n = g['n']; link = np.zeros(n // 2, bool); link[np.unique(ix.min(1) // 2)] = True  # row r is joined to row r+1
        rows = n // 2; starts = [0] + [r + 1 for r in range(rows - 1) if not link[r]]; ends = starts[1:] + [rows]; pal = F['mats'][mi]['color']; vc = arr(g['shot'], g['col'], n * g['colN']).reshape(n, -1)[:, :3]
        R = np.random.default_rng(7); P = s.pos0; wid = np.array([np.linalg.norm(P[2 * a] - P[2 * a + 1]) for a in starts]); L, U, D, cnt, tone = [], [], [], [], []
        fine = not F['mats'][mi]['map']; hs = HS()
        if not fine:
            im = image(F['mats'][mi]['map']['i'], True); px = np.array(im.pixels[:], np.float32).reshape(im.size[1], im.size[0], 4); px = px[px[..., 3] > .5][:, :3]; base = px[R.integers(0, len(px), 4096)]
            base = np.where(base <= .04045, base / 12.92, ((base + .055) / 1.055) ** 2.4)
        for a, b, w in zip(starts, ends, wid):
            m = b - a
            if m < 2: continue
            k = 2 if fine else int(np.clip(round(w / (.00062 * hs)), 2, 26)); lk = .55 + 1.1 * R.random() ** 1.6
            for q in range(k):
                u0 = (q + R.random()) / k * 1.24 - .12; u1 = u0 + (R.random() - .5) * .35; e = m - (int(R.integers(0, max(1, m // 4))) if R.random() < .5 else 0); e = max(2, e); t = np.linspace(0, 1, m)[:e]; r = np.arange(a, a + e); L.append(r); U.append(u0 + (u1 - u0) * t); D.append(np.sin(t * (4 + 5 * R.random()) + R.random() * 6) * t * w * (.16 if R.random() > .05 else .9) + (R.random() - .5) * w * .22); cnt.append(e); tone.append(np.clip(vc[2 * (a + m // 2)] * (.8 + .5 * R.random()), .002, .9) if fine else np.clip(base[R.integers(0, 4096)] * vc[2 * a].mean() * np.array(pal) * lk, .0025, .9))
        s.L = np.concatenate(L); s.U = np.concatenate(U).astype(np.float32)[:, None]; s.D = np.concatenate(D).astype(np.float32)[:, None]; h = bpy.data.hair_curves.new(f'hair{s.id}'); h.add_curves(cnt); s.h = h; s.hair = True
        tip = np.concatenate([1 - .75 * np.linspace(0, 1, c) ** 3 for c in cnt]); h.attributes.new('radius', 'FLOAT', 'POINT').data.foreach_set('value', (tip * .000115 * hs ** 1.15).astype(np.float32)); q = h.attributes.new('tone', 'FLOAT_COLOR', 'CURVE'); q.data.foreach_set('color', np.c_[np.array(tone), np.ones(len(tone))].astype(np.float32).ravel())
        h.materials.append(hair_mat(mi, dis)); s.ob = bpy.data.objects.new(f'hair{s.id}', h); COL.objects.link(s.ob); s.set(s.pos0, None); print(f'  hair {s.id}: {len(cnt)} strands')
    def set(s, P, Q):
        if s.line: s.h.position_data.foreach_set('vector', np.ascontiguousarray(P, np.float32).ravel()); s.h.update_tag()
        elif s.hair:
            a, b = P[2 * s.L], P[2 * s.L + 1]; d = b - a; t = np.gradient((a + b) / 2, axis=0); z = np.cross(d, t); z /= np.maximum(np.linalg.norm(z, axis=1, keepdims=True), 1e-9)
            s.h.position_data.foreach_set('vector', (a + d * s.U + z * s.D).astype(np.float32).ravel()); s.h.update_tag()
        else:
            s.me.vertices.foreach_set('co', np.ascontiguousarray(P, np.float32).ravel())
            if s.nat: s.me.attributes['custom_normal'].data.foreach_set('vector', np.ascontiguousarray(Q, np.float32).ravel())
            s.me.update()

# ------------------------------------------------------------------ lamps, air, camera
LA = {}
def lamp(key, kind, **k):
    if key not in LA:
        l = bpy.data.lights.new(key, kind); o = bpy.data.objects.new(key, l); COL.objects.link(o); LA[key] = o
        for a, v in k.items(): setattr(l, a, v)
    return LA[key]
def aim(o, p, to): o.matrix_world = Matrix.Translation(p) @ (Vector(p) - Vector(to)).to_track_quat('Z', 'Y').to_matrix().to_4x4()
b3 = lambda p: (p[0], -p[2], p[1])
w = bpy.data.worlds.new('air'); sc.world = w; wt = w.node_tree; wt.nodes.clear(); wn = N(wt); wo = wn('ShaderNodeOutputWorld'); lp = wn('ShaderNodeLightPath')
up = wn('ShaderNodeSeparateXYZ', _0=wn('ShaderNodeNewGeometry').outputs['Incoming']); mixf = wn('ShaderNodeMapRange', _0=up.outputs['Z'], _1=1., _2=-1., _3=0., _4=1.); sky = wn('ShaderNodeMix', data_type='RGBA', _0=mixf.outputs[0]); amb = wn('ShaderNodeBackground', _Color=sky.outputs[2])
# metal and eyes mirror a small warm room, like a lamp-lit courtyard
gl = wn('ShaderNodeBackground', _Color=wn('ShaderNodeMix', data_type='RGBA', _0=mixf.outputs[0], _6=(.05, .025, .012, 1), _7=(.20, .16, .22, 1)).outputs[2], _Strength=1.2); bgc = wn('ShaderNodeBackground')
wn.set(wo.inputs[0], wn('ShaderNodeMixShader', _0=lp.outputs['Is Camera Ray'], _1=wn('ShaderNodeMixShader', _0=lp.outputs['Is Glossy Ray'], _1=amb, _2=gl).outputs[0], _2=bgc).outputs[0])
cam = bpy.data.cameras.new('cam'); co = bpy.data.objects.new('cam', cam); COL.objects.link(co); sc.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
K = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'look.json')))
K = {**K['all'], **K.get(S['set'], {}), **K.get(S['id'], {})}
def lights(L, tint):
    pt = 0
    for l in L:
        c, k, p = l['c'], l['k'], b3(l['p'])
        if l['id'] == 'hemi':
            sky.inputs[6].default_value = (*l['g'], 1); sky.inputs[7].default_value = (*c, 1); amb.inputs[1].default_value = k * K['hemi']
        elif l['id'] == 'key':
            o = lamp('key', 'SPOT', spot_size=1.5, spot_blend=.75, shadow_soft_size=K['key_r']); o.data.color = c; o.data.energy = k * 12.57 * 1.5 * K['key']; aim(o, p, b3(l['to']))
        elif l['id'] == 'rim': o = lamp('rim', 'POINT', shadow_soft_size=.22); o.data.color = c; o.data.energy = k * 12.57 * 1.5 * K['rim']; o.location = p
        elif l['id'] == 'face': o = lamp('face', 'POINT', shadow_soft_size=.30); o.visible_glossy = False; o.data.color = c; o.data.energy = k * 12.57 * K['face']; o.location = p
        elif l['t'] == 'PointLight': o = lamp(f'pt{pt}', 'POINT', shadow_soft_size=.045); pt += 1; o.data.color = c; o.data.energy = k * 12.57 * K['pt']; o.location = p
        elif l['t'] == 'DirectionalLight': o = lamp('sun', 'SUN', angle=.02); o.data.color = c; o.data.energy = k * K['sun']; aim(o, p, b3(l['to']))

# ------------------------------------------------------------------ render settings
r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; _w, _h = map(int, A.size.split('x')); r.resolution_x = round(_w * A.res / 2) * 2; r.resolution_y = round(_h * A.res / 2) * 2; r.resolution_percentage = 100; r.film_transparent = False; r.use_persistent_data = True
cy.samples = A.spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.adaptive_min_samples = 8; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = 'FAST'; cy.denoising_quality = 'BALANCED'
cy.max_bounces = 5; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 3; cy.transparent_max_bounces = 12; cy.volume_bounces = 0; cy.sample_clamp_indirect = 2.; cy.sample_clamp_direct = 0; cy.caustics_reflective = cy.caustics_refractive = False; cy.blur_glossy = 1.; cy.use_light_tree = False; cy.sampling_pattern = 'TABULATED_SOBOL'
if A.quick: cy.use_fast_gi = True; cy.fast_gi_method = 'REPLACE'; cy.ao_bounces_render = 1  # after the first bounce a shortcut: 15 % faster, hardly visible
sc.cycles_curves.shape = 'RIBBONS'; sc.cycles_curves.subdivisions = 2; r.hair_type = 'STRIP' if hasattr(r, 'hair_type') else None
if A.threads: r.threads_mode = 'FIXED'; r.threads = A.threads
vl = sc.view_layers[0]; vl.use_pass_z = True; im = r.image_settings; im.media_type = 'MULTI_LAYER_IMAGE' if 'media_type' in im.bl_rna.properties else None; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; im.exr_codec = 'DWAA'

OB = {}
def sharp(fr):
    """how far away the picture has to be sharp: at the one the camera looks at, else at the one who speaks, else at the head nearest to the point it looks at"""
    m = np.array(fr['cam']).reshape(4, 4); c0, fwd, on = m[3, :3], -m[2, :3], (S['cam'] or {}).get('on'); an = fr['an']; t = math.tan(math.radians(fr['fov']) / 2)
    P = ['head', 'chest', 'body', 'feet', 'handL', 'handR']; far = lambda p: float(np.dot(np.array(p) - c0, fwd))
    def seen(p): d = np.array(p) - c0; z = np.dot(d, fwd); return z > .1 and abs(np.dot(d, m[0, :3])) < z * t * 16 / 9 * 1.05 and abs(np.dot(d, m[1, :3])) < z * t * 1.15
    def named(x): w, _, k = x.partition('.'); return an[w][P.index(k) if k in P else 0] if w in an else None
    if isinstance(on, str): on = [on]
    if on and all(isinstance(x, str) for x in on): H = [far(p) for p in map(named, on) if p is not None]
    else:
        H = {w: a[0] for w, a in an.items() if seen(a[0])}; sp = [w for w in S.get('say') or [] if w in H]; pt = np.array(on, float) if on and len(on) == 3 and all(isinstance(x, (int, float)) for x in on) else None
        if sp: H = [far(H[w]) for w in sp]
        elif H and pt is not None: H = [far(min(H.values(), key=lambda p: np.linalg.norm(np.array(p) - pt)))]
        elif H: H = [far(p) for p in H.values()]
        else: H = []  # nobody there: everything stays sharp
    return [h for h in H if h > .1]
def frame(fr):
    M = arr(A.shot, fr['mt'], len(fr['obs']) * 16).reshape(-1, 4, 4); seen = set(); df = {d[0]: d for d in fr['df']}
    for (oid, gid, dis, mats), m in zip(fr['obs'], M):
        if any(F['mats'][q]['type'] == 'MeshBasicMaterial' and F['mats'][q]['transparent'] and not F['mats'][q]['map'] and not F['mats'][q]['add'] for q in mats): continue  # painted sparkle in the eyes, painted rings on the water: Blender makes the real ones
        k = (oid, gid); o = OB.get(k)
        if not o:
            o = OB[k] = Obj(oid, gid, dis, mats); o.ver = None; o.fix = None
            if o.pos0.shape[0] == 24 and np.allclose(np.ptp(o.pos0, 0), (.225, .135, .13), atol=.002): j = (oid * .618) % 1; o.fix = Matrix.Diagonal((1.0 + .012 * j, 1.0 + .10 * j, 1.0 + .03 * ((oid * .37) % 1), 1))  # stones of the well: no two alike, no shared surfaces
        seen.add(k); o.ob.hide_render = o.ob.hide_viewport = False; W = Matrix(Cn @ m.T)
        if o.fix: W = W @ o.fix
        if WET and (o.water or is_drop(F['mats'][mats[0]]) and not F['objs'][oid]['who']): W = Matrix.Translation((-.07, .27, 0)) @ W @ (Matrix.Diagonal((1.45, 1.35, 1, 1)) if o.water else Matrix())  # she stands in it
        o.ob.matrix_world = W
        if o.water and S['set'] == 'courtyard' and 'mortar' not in LA:  # the joints between the stones of the well
            seg = 72; prof = [(.418, -.36), (.418, .186), (.522, .186), (.522, -.36)]; vs = [(r_ * math.cos(a), r_ * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, seg, endpoint=False) for r_, z in prof]; fs = [(i * 4 + j, ((i + 1) % seg) * 4 + j, ((i + 1) % seg) * 4 + j + 1, i * 4 + j + 1) for i in range(seg) for j in range(3)]
            me = bpy.data.meshes.new('mortar'); me.from_pydata(vs, [], fs); mm = bpy.data.materials.new('mortar'); q = N(mm.node_tree); pb = next(x for x in mm.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); nz = q('ShaderNodeTexNoise', _Scale=60., _Detail=6., _Vector=q('ShaderNodeTexCoord').outputs['Object']).outputs[0]
            q.set(pb.inputs['Base Color'], q('ShaderNodeMix', data_type='RGBA', _0=nz, _6=(.030, .026, .022, 1), _7=(.13, .115, .10, 1)).outputs[2]); pb.inputs['Roughness'].default_value = .95; q.set(pb.inputs['Normal'], q('ShaderNodeBump', _Strength=.8, _Distance=.006, _Height=nz).outputs[0]); me.materials.append(mm); LA['mortar'] = bpy.data.objects.new('mortar', me); COL.objects.link(LA['mortar']); LA['mortar'].location = W.translation
        d = df.get(oid)
        if d and d[1] != o.ver: o.set(arr(A.shot, d[1], d[3] * 3).reshape(-1, 3), arr(A.shot, d[2], d[3] * 3).reshape(-1, 3)); o.ver = d[1]
        if o.hair is None and o.line is None and o.mats != mats:
            for i, q in enumerate(mats): o.me.materials[i] = material(q, dis)
            o.mats = mats
    for k, o in OB.items():
        if k not in seen: o.ob.hide_render = True
    for j, d in enumerate(fr['dis']):
        if j in DIS:
            DIS[j]['root'].matrix_world = C @ Matrix(np.array(d['root']).reshape(4, 4).T).inverted() @ C.inverted()
            for a, b, e in DIS[j]['val']: a.outputs[0].default_value = d['k']; b.outputs[0].default_value = d['s']; e.outputs[0].default_value = (*d['edge'], 1)
    for t_ in TIME: t_.outputs[0].default_value = fr['f'] / F['fps']
    lights(fr['L'], None); co.matrix_world = Matrix(Cn @ np.array(fr['cam']).reshape(4, 4).T); cam.angle_y = math.radians(fr['fov']); cam.clip_start = .02
    fm = (S['cam'] or {}).get('frame') or 'MCU'; fst = K['fstop'].get((S['cam'] or {}).get('frame2') or fm)
    if fr['an'] and fst:
        hs = sharp(fr)
        cam.dof.use_dof = bool(hs)
        if hs: cam.dof.focus_distance = min(hs) - .03; cam.dof.aperture_fstop = fst
    else: cam.dof.use_dof = False
    if WET:  # something bright for the puddle to mirror; it lights nothing else
        o = lamp('wet', 'AREA', shape='RECTANGLE', size=1.7, size_y=.55); o.data.color = (.55, .74, 1.); o.data.energy = K.get('wet', 1.1); aim(o, (.1, 1.25, .42), (.15, -1., .30)); o.visible_diffuse = o.visible_camera = o.visible_transmission = False
    bgc.inputs[0].default_value = (*K['bg'], 1)
want = [int(x) for x in A.frames.split(',')] if A.frames else list(range(*[int(x) for x in A.range.split(':')])) if A.range else list(range(S['a'], S['b']))
os.makedirs(A.out, exist_ok=True); T0 = time.time()
for f in want:
    p = f'{A.out}/f{f:05d}.exr'
    if not S['a'] <= f < S['b'] or (not A.frames and os.path.exists(p)): continue
    t = time.time(); frame(S['F'][f - S['a']]); bpy.context.view_layer.update(); t1 = time.time(); r.filepath = p[:-4] + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(p[:-4] + '.tmp.exr', p); print(f'frame {f} set {t1 - t:.1f}s render {time.time() - t1:.1f}s', flush=True)
if A.save: bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=A.save, compress=True)
