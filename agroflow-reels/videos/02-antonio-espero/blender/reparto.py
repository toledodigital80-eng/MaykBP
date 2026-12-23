"""Antonio y el comercial: rasgos, ropa, gorra, bigote, gafas y objetos."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import persona as P
from persona import *

U = 'macrodetails/universal-male-'; C = 'macrodetails/caucasian-male-'
def both(n, w): return {n.replace('*', x): w for x in 'lr'}
E2 = lambda n, w: {n.replace('*', 'left'): w, n.replace('*', 'right'): w}
EXPR = {
  'sonrisa': {'mouth-corner-puller': 1.0, 'mouth-elevation': .15, **E2('eye-*-slit', .22), 'mouth-part-later': .1},
  'triste': {'mouth-depression': .8, **E2('eyebrows-*-inner-up', .9), **E2('eye-*-slit', .15)},
  'cenio': {**E2('eyebrows-*-down', .8), 'nose-compression': .2},
  'sorpresa': {**E2('eyebrows-*-up', 1.0), **E2('eye-*-opened-up', .7)},
  'abre': {'mouth-open': .7},
  'o': {'mouth-pursing': .8, 'mouth-open': .15},
  'e': {'mouth-retraction': .6, 'mouth-open': .2},
  'aprieta': {'mouth-compression': .8},
  'parpado': {**E2('eye-*-closure', 1.0)},
}

def hairs(p, name, roots, dirs, lens, m, r0, r1=None, seg=5, curl=None, vidx=None):
    n = len(roots); cu = bpy.data.hair_curves.new(p.name + name); cu.add_curves([seg] * n); t = np.linspace(0, 1, seg)
    pts = np.zeros((n, seg, 3))
    for k in range(seg): pts[:, k] = roots + dirs * (lens * t[k])[:, None] + (curl * ((t[k] ** 2) * lens)[:, None] if curl is not None else 0)
    rad = np.tile(np.linspace(r0, r1 if r1 is not None else r0 * .3, seg), n)
    a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', rad.astype('f4'))
    cu.materials.append(m); o = bpy.data.objects.new(p.name + '_' + name, cu); bpy.context.scene.collection.objects.link(o)
    o['bone'] = 'head'; p.hairs.append((o, pts, vidx)); p.objs2.append(o); cu.position_data.foreach_set('vector', pts.astype('f4').ravel()); return o

def update_hairs(p):
    if not p.hairs: return
    d = {k: v for k, v in p.face.items() if abs(v) > .005 and k in p.ex}
    dl = sum(to_bl(p.ex[k]) * v for k, v in d.items()) if d else None
    for o, pts, vi in p.hairs:
        q = pts if dl is None or vi is None else pts + dl[vi][:, None]
        o.data.position_data.foreach_set('vector', np.asarray(q, 'f4').ravel()); o.data.update_tag()
    for o in p.objs2: o.matrix_world = p.world @ p.D(o['bone'])

def surf(p):
    co = to_bl(p.v); B = base(); n = max(B['groups']['body']) + 1; return co, BVHTree.FromPolygons([Vector(c) for c in co[:n]], B['faces']), n

def face_hair(p, name, m, count, region, length, r0, direction, jitter=.25, seg=5, curl=None, seed=1, density=None):
    """Pelos sobre la cara: región = función(x, z) con el rostro visto de frente."""
    rng = np.random.default_rng(seed); co, bvh, n = surf(p); eyez = p.H['eye_l'].z; R = []; Dd = []
    while len(R) < count:
        x, z = rng.uniform(-.085, .085), eyez + rng.uniform(-.16, .1)
        w = region(x, z - eyez)
        if w <= 0 or rng.random() > w: continue
        # rayo radial hacia el eje de la cabeza
        ang = x / .085 * 1.35; o = Vector((math.sin(ang) * .3, -math.cos(ang) * .3 + p.H['head'].y - .02, z)); d = Vector((-math.sin(ang), math.cos(ang), 0))
        h, nr, i, _ = bvh.ray_cast(o, d)
        if h is None: continue
        R.append(h); q = Vector(direction(h.x, z - eyez)) + nr * .35 + Vector(rng.normal(0, jitter, 3)); Dd.append(q.normalized())
    R = np.array(R); Dd = np.array(Dd); vi = np.array([np.argmin(((co[:n] - r) ** 2).sum(1)) for r in R])
    L = length * rng.uniform(.6, 1.1, count)
    return hairs(p, name, R - Dd * .0008, Dd, L, m, r0, seg=seg, curl=np.tile(np.array(curl, float), (count, 1)) if curl else None, vidx=vi)

def mesh_obj(name, vs, fs, m, smooth=True, sub=0, solid=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.validate(); me.materials.append(m)
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if solid: q = o.modifiers.new('g', 'SOLIDIFY'); q.thickness = solid; q.offset = 1
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = 0; q.render_levels = sub
    return o

def gorra(p):
    co, bvh, n = surf(p); ez = p.H['eye_l'].z; hc = Vector((0, p.H['head'].y - .012, ez + .029)); tilt = Matrix.Rotation(math.radians(-9), 3, 'X')
    m, nt, b = mat('gorra', Roughness=.95, Sheen_Weight=.3)
    b.inputs['Base Color'].default_value = (.105, .135, .06, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); no = nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 14; no.inputs['Detail'].default_value = 8; nt.links.new(tc.outputs['Object'], no.inputs['Vector'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs[1].default_value = .35; rr.inputs[2].default_value = .7; nt.links.new(no.outputs['Fac'], rr.inputs[0])
    nt.links.new(mix(nt, 'MIX', rr.outputs[0], (.085, .11, .05), (.19, .215, .115)), b.inputs['Base Color'])
    wv = nt.nodes.new('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value = 1500; nt.links.new(tc.outputs['Object'], wv.inputs['Vector']); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .4; bp.inputs['Distance'].default_value = .0006; nt.links.new(wv.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    NA, NP = 72, 16; vs = []; R = np.zeros((NP, NA))
    for i in range(NP):
        ph = i / (NP - 1) * math.pi / 2
        for j in range(NA):
            a = j / NA * 2 * math.pi; d = tilt @ Vector((math.sin(a) * math.cos(ph), -math.cos(a) * math.cos(ph), math.sin(ph)))
            h = bvh.ray_cast(hc + d * .3, -d)[0]; R[i, j] = (h - hc).length if h else .1
    R[0:2] = np.maximum(R[0:2], R[2:3] * .985)
    for _ in range(6): R = (R + np.roll(R, 1, 1) + np.roll(R, -1, 1)) / 3; R[1:-1] = (R[1:-1] * 2 + R[:-2] + R[2:]) / 4
    for i in range(NP):
        ph = i / (NP - 1) * math.pi / 2
        for j in range(NA):
            a = j / NA * 2 * math.pi; d = tilt @ Vector((math.sin(a) * math.cos(ph), -math.cos(a) * math.cos(ph), math.sin(ph)))
            seam = max(0, 1 - abs(((j / NA * 6) + .5) % 1 - .5) * 14) if i > 1 else 0     # costuras de los gajos
            front = max(0, math.cos(a)) ** 2 * math.sin(ph * 2) * .016                       # frente alto
            vs.append(hc + d * (R[i, j] + .009 + front - seam * .0012 + (.0015 if i < 2 else 0)))
    fs = [(i * NA + j, i * NA + (j + 1) % NA, (i + 1) * NA + (j + 1) % NA, (i + 1) * NA + j) for i in range(NP - 1) for j in range(NA)]
    o = mesh_obj('gorra', vs, fs, m, solid=.0025, sub=1); p.attach(o, 'head')
    # visera
    V = []; K = 25; Q = 8
    for q in range(Q):
        for k in range(K):
            a = (k / (K - 1) - .5) * math.radians(128); j = (a / (2 * math.pi) * NA) % NA; j0 = int(j); f = j - j0; e = vs[j0] * (1 - f) + vs[(j0 + 1) % NA] * f
            t = q / (Q - 1); out = .078 * max(math.cos(a / math.radians(64.2) * math.pi / 2), 0) ** .55 * t - .006 * (1 - t); c = Vector((0, -out, -out * .20 - .010 * t * t)); x = e.x * (1 + .04 * t)
            V.append(Vector((x * (.97 + .03 * t), e.y, e.z + .004)) + c + Vector((0, 0, -.017 * (abs(x) / .08) ** 2 * t)))
    F = [(q * K + k, q * K + k + 1, (q + 1) * K + k + 1, (q + 1) * K + k) for q in range(Q - 1) for k in range(K - 1)]
    o = mesh_obj('visera', V, F, m, solid=.003, sub=1); p.attach(o, 'head')
    # parche liso y botón
    m2, _, b2 = mat('parche', Roughness=.8); b2.inputs['Base Color'].default_value = (.36, .23, .10, 1)
    PV = []; 
    for i in range(7):
        for j in range(9):
            a = (j / 8 - .5) * .62; ph = .20 + i / 6 * .36; J = (a / (2 * math.pi) * NA) % NA; I = ph / (math.pi / 2) * (NP - 1); i0, j0 = int(I), int(J); fi, fj = I - i0, J - j0
            g = lambda y, x: vs[y * NA + x % NA]
            PV.append((g(i0, j0) * (1 - fj) + g(i0, j0 + 1) * fj) * (1 - fi) + (g(i0 + 1, j0) * (1 - fj) + g(i0 + 1, j0 + 1) * fj) * fi + Vector((0, -.0035, .001)))
    o = mesh_obj('parche', PV, [(i * 9 + j, i * 9 + j + 1, i * 9 + j + 10, i * 9 + j + 9) for i in range(6) for j in range(8)], m2, solid=.0015, sub=1); p.attach(o, 'head')
    p.capline = lambda c: ((c - np.array(hc)) @ np.array(tilt))[:, 2]    # >0: por encima del borde

def box(name, size, m, bev=.002, seg=3):
    x, y, z = [s / 2 for s in size]; o = mesh_obj(name, [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, smooth=False)
    b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = seg; o.data.shade_smooth(); return o

def movil(name='movil'):
    """Móvil: X ancho, Z alto, pantalla hacia -Y. Devuelve (objeto, material de pantalla)."""
    m, nt, b = mat(name + '_c', Roughness=.35, Metallic=.6); b.inputs['Base Color'].default_value = (.02, .022, .025, 1)
    o = box(name, (.074, .0085, .155), m, .0035, 4)
    s, nt, b = mat(name + '_p', Roughness=.08, Coat_Weight=1); b.inputs['Base Color'].default_value = (.01, .012, .015, 1)
    p = mesh_obj(name + '_pant', [(-.034, -.0046, -.073), (.034, -.0046, -.073), (.034, -.0046, .073), (-.034, -.0046, .073)], [(0, 1, 2, 3)], s, False); p.parent = o
    p.data.uv_layers.new().data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); return o, p, b, nt

def gafas(p):
    m, nt, b = mat('montura', Roughness=.3, Metallic=1.); b.inputs['Base Color'].default_value = (.05, .045, .04, 1)
    co, bvh, n = surf(p)
    for sd in 'lr':
        e = p.H['eye_' + sd]; sg = 1 if sd == 'l' else -1; cu = bpy.data.curves.new('gf', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0009; cu.materials.append(m)
        def spl(pts, cyc=False):
            q = cu.splines.new('POLY'); q.points.add(len(pts) - 1); q.use_cyclic_u = cyc
            for a, c in zip(q.points, pts): a.co = (*c, 1)
        c = Vector((e.x + sg * .001, e.y - .031, e.z - .004)); ring = []
        for k in range(48):
            a = k / 48 * 2 * math.pi; r = 1 / (abs(math.cos(a)) ** 3.2 + abs(math.sin(a)) ** 3.2) ** (1 / 3.2); x = math.cos(a) * .0245 * r; ring.append(c + Vector((x, abs(x + sg * .0) * .0 + max(0, x * sg) ** 2 * 6, math.sin(a) * .0175 * r)))
        spl(ring, True); out = c + Vector((sg * .0245, .0036, .008)); ear = Vector((sg * .078, p.H['head'].y + .012, e.z + .006)); spl([out, Vector((sg * .073, e.y - .012, e.z + .006)), ear, ear + Vector((0, .018, -.02))])
        spl([Vector((sg * (abs(e.x) - .0235), c.y, e.z)), Vector((0, c.y - .003, e.z + .004))])
        o = bpy.data.objects.new('gafas', cu); bpy.context.scene.collection.objects.link(o); o['bone'] = 'head'; p.objs2.append(o)

def antonio():
    T = {C + 'old': .62, C + 'young': .38, U + 'old-averagemuscle-averageweight': .30, U + 'old-averagemuscle-maxweight': .32, U + 'young-averagemuscle-averageweight': .20, U + 'young-averagemuscle-maxweight': .18,
         'head/head-age-incr': .45, 'head/head-square': .35, 'head/head-fat-incr': .1, 'nose/nose-hump-incr': .45, 'nose/nose-width3-incr': .35, 'nose/nose-volume-incr': .25, 'nose/nose-point-down': .3,
         'mouth/mouth-laugh-lines-in': .5, 'chin/chin-jaw-drop-incr': .2, 'chin/chin-prominent-incr': .25, 'cheek/l-cheek-bones-incr': .4, 'cheek/r-cheek-bones-incr': .4, 'neck/neck-double-incr': .25,
         'eyes/l-eye-bag-incr': .7, 'eyes/r-eye-bag-incr': .7, 'eyes/l-eye-eyefold-down': .3, 'eyes/r-eye-eyefold-down': .3, 'mouth/mouth-upperlip-volume-decr': .5, 'mouth/mouth-lowerlip-volume-decr': .3}
    p = Persona('antonio', T, 'skin_old_caucasian_male_bare.jpg', (.86, .66, .53), 'eyes_brown.png', EXPR); p.hairs = []; p.objs2 = []
    ropa = tex_mat('camisa', 'outfit_male_casualsuit03.jpg', 'outfit_male_casualsuit03_normal.jpg', rough=.9, sheen=.25, sat=.9, val=.95)
    p.proxy('outfit_male_casualsuit03', ropa, 1, shapes=False)
    p.proxy('shoes_shoes04', tex_mat('botas', 'outfit_shoes04.jpg', rough=.7, val=.8), 1, shapes=False)
    p.eyes(); p.proxy('teeth_teeth_base', tex_mat('dientes', 'teeth_teeth_base.png', rough=.3, val=1.9), 0); p.proxy('eyelashes_eyelashes01', tex_mat('pest', 'eyelashes_eyelashes01.png', alpha=True), 0)
    p.body(1); gorra(p)
    gris = tex_mat('pelo_a', 'hair_short04.png', alpha=True, rough=.5, sat=.0, val=1.7)
    p.proxy('hair_short04', gris, 0, bone='head', keep=lambda c: p.capline(c) < .022)
    hg = hair_mat('canas', (.42, .39, .36)); ho = hair_mat('canas_osc', (.035, .025, .02)); 
    big = lambda x, z: (1 if abs(x) < .034 and -.058 + abs(x) * -.28 < z < -.0465 - abs(x) * .32 else 0)
    p.mz = None
    face_hair(p, 'cejas', ho, 900, lambda x, z: 1 if .013 < abs(x) < .052 and abs(z - (.0165 + .006 * math.sin((abs(x) - .013) / .039 * 2.6))) < .0042 else 0, .011, .00011, lambda x, z: (math.copysign(1, x), 0, .2), .18, 4, seed=4)
    p.bigote = big; return p

def bigote(p, dz=0):
    hg = hair_mat('canas', (.36, .33, .30)); ho = hair_mat('canas_osc', (.06, .045, .035)); zt = lambda x: dz + .002 - abs(x) * .22
    reg = lambda x, z: 1 if abs(x) < .033 and zt(x) - .013 < z < zt(x) else 0
    for nm, m, c, sd in (('big1', hg, 2600, 1), ('big2', ho, 1700, 2)):
        face_hair(p, nm, m, c, reg, .0135, .00010, lambda x, z: (x * 24, -.05, -1), .13, 6, curl=(0, .3, -.1), seed=sd)
    barba = lambda x, z: (.9 if (dz - .062 < z < dz - .02 or abs(x) > .045 and z < -.02) and z > dz - .075 and not (abs(x) < .030 and dz - .034 < z) else 0)
    face_hair(p, 'barba1', hg, 5200, lambda x, z: barba(x, z), .0022, .00005, lambda x, z: (0, 0, -1), .35, 3, seed=3)

def traje():
    m, nt, b = mat('traje', Roughness=.85, Sheen_Weight=.2, Specular_IOR_Level=.3); t = img(nt, 'outfit_male_elegantsuit01.jpg'); bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(t.outputs[0], bw.inputs[0])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .10; r.inputs[2].default_value = .05; nt.links.new(bw.outputs[0], r.inputs[0])
    nt.links.new(mix(nt, 'MULTIPLY', r.outputs[0], t.outputs[0], (1.0, 1.75, 1.2)), b.inputs['Base Color']); bump(nt, b, 700, .35, .0008); return m

def comercial():
    T = {C + 'old': .16, C + 'young': .84, U + 'young-averagemuscle-averageweight': .84, U + 'old-averagemuscle-averageweight': .16, 'head/head-oval': .3, 'nose/nose-scale-depth-incr': .2, 'chin/chin-width-incr': .3, 'chin/chin-prominent-incr': .3, 'mouth/mouth-scale-horiz-incr': .15,
         'neck/neck-scale-horiz-decr': .1}
    p = Persona('comercial', T, 'skin_middleage_caucasian_male_bare.jpg', (.93, .78, .68), 'eyes_brownlight.png', EXPR); p.hairs = []; p.objs2 = []
    p.proxy('outfit_male_elegantsuit01', traje(), 1, shapes=False)
    p.proxy('shoes_shoes01', tex_mat('zapatos', 'outfit_shoes01.jpg', rough=.4, val=.6), 1, shapes=False)
    p.eyes(); p.proxy('teeth_teeth_base', tex_mat('dientes', 'teeth_teeth_base.png', rough=.3, val=2.0), 0); p.proxy('eyelashes_eyelashes01', tex_mat('pest', 'eyelashes_eyelashes01.png', alpha=True), 0)
    p.body(1); p.proxy('hair_short01', tex_mat('pelo_c', 'hair_short01.png', alpha=True, rough=.75, sat=.7, val=.5), 0, bone='head')
    ho = mat('castano', Roughness=.6)[0]; ho.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.018, .011, .007, 1)
    face_hair(p, 'cejas', ho, 900, lambda x, z: 1 if .012 < abs(x) < .050 and abs(z - (.0175 + .005 * math.sin((abs(x) - .012) / .038 * 2.6))) < .0036 else 0, .009, .00009, lambda x, z: (math.copysign(1, x), 0, .25), .15, 4, seed=5)
    gafas(p); return p

def pose_apply(p, world=Matrix.Identity(4)): p.apply(world); update_hairs(p)
