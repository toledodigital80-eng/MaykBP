"""Antonio y el comercial: rasgos, ropa, gorra, bigote, gafas y objetos."""
import bpy, math, numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import persona as P
from persona import *
import ropa, cabeza as K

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

def mesh_obj(name, vs, fs, m, smooth=True, sub=0, solid=0):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs], [], fs); me.validate(); me.materials.append(m)
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if solid: q = o.modifiers.new('g', 'SOLIDIFY'); q.thickness = solid; q.offset = 1
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = 0; q.render_levels = sub
    return o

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

def antonio():
    T = {C + 'old': .62, C + 'young': .38, U + 'old-averagemuscle-averageweight': .24, U + 'old-averagemuscle-maxweight': .40, U + 'young-averagemuscle-averageweight': .14, U + 'young-averagemuscle-maxweight': .22,
         'head/head-age-incr': .45, 'head/head-square': .35, 'head/head-fat-incr': .2, 'head/head-round': .15, 'head/head-scale-vert-decr': .12, **{f'cheek/{d}-cheek-volume-incr': .3 for d in 'lr'}, 'neck/neck-scale-horiz-incr': .15, 'stomach/stomach-pregnant-incr': .22, 'nose/nose-hump-incr': .45, 'nose/nose-width3-incr': .35, 'nose/nose-volume-incr': .25, 'nose/nose-point-down': .3,
         'mouth/mouth-laugh-lines-in': .5, 'chin/chin-jaw-drop-incr': .2, 'chin/chin-prominent-incr': .25, 'cheek/l-cheek-bones-incr': .4, 'cheek/r-cheek-bones-incr': .4, 'neck/neck-double-incr': .25,
         'eyes/l-eye-bag-incr': .7, 'eyes/r-eye-bag-incr': .7, 'eyes/l-eye-eyefold-down': .3, 'eyes/r-eye-eyefold-down': .3, 'mouth/mouth-upperlip-volume-decr': .5, 'mouth/mouth-lowerlip-volume-decr': .3}
    p = Persona('antonio', T, 'skin_old_caucasian_male_bare.jpg', (.86, .66, .53), 'eyes_brown.png', EXPR); p.hairs = []; p.objs2 = []
    ropa.camisa_antonio(p); p.proxy('shoes_shoes04', tex_mat('botas', 'outfit_shoes04.jpg', 'outfit_shoes04_normal.jpg', rough=.7, val=.8), 1, shapes=False)
    p.eyes(); p.proxy('teeth_teeth_base', tex_mat('dientes', 'teeth_teeth_base.png', tint=(1, .93, .82), rough=.3, val=1.7), 0); p.proxy('eyelashes_eyelashes01', tex_mat('pest', 'eyelashes_eyelashes01.png', alpha=True), 0)
    p.skinmat = K.piel(p, p.skin[0], dict(tono=(.86, .765, .70), sat=.80, arrugas=.9, barba=((.50, .47, .45), .62), rojez=.6, manchas=60, ojera=.45, boca=(-57, -65.5, -73.5, -86, -101), brazo=(.80, .66, .58), seed=3))
    p.body(2); K.gorra(p); K.pelo_antonio(p, p.capline); K.cejas(p, [(p.canas[0][0], .42), (p.canas[2][0], .48), (p.canas[1][0], .10)], 1500, .0115, .000075, 14, 8, 4, 1.15); K.bigote(p); K.barba(p, [(p.canas[0][0], .55), (p.canas[2][0], .45)], 7000, .0016, .00004); return p

def comercial():
    T = {C + 'old': .16, C + 'young': .84, U + 'young-averagemuscle-averageweight': .84, U + 'old-averagemuscle-averageweight': .16, 'head/head-oval': .3, 'nose/nose-scale-depth-incr': .2, 'chin/chin-width-incr': .3, 'chin/chin-prominent-incr': .3, 'mouth/mouth-scale-horiz-incr': .15,
         'neck/neck-scale-horiz-decr': .1}
    p = Persona('comercial', T, 'skin_middleage_caucasian_male_bare.jpg', (.93, .78, .68), 'eyes_brown.png', EXPR); p.hairs = []; p.objs2 = []
    ropa.ropa_comercial(p); p.proxy('shoes_shoes01', tex_mat('zapatos', 'outfit_shoes01.jpg', 'outfit_shoes01_normal.jpg', rough=.4, val=.6), 1, shapes=False)
    p.eyes(); p.proxy('teeth_teeth_base', tex_mat('dientes', 'teeth_teeth_base.png', tint=(1, .95, .87), rough=.3, val=1.8), 0); p.proxy('eyelashes_eyelashes01', tex_mat('pest', 'eyelashes_eyelashes01.png', alpha=True), 0)
    p.skinmat = K.piel(p, p.skin[0], dict(tono=(.95, .87, .82), sat=.82, arrugas=.22, barba=((.20, .16, .145), .55), rojez=.45, manchas=12, ojera=.35, boca=(-54.5, -63.5, -72, -88, -102), brazo=(.96, .88, .84), seed=7))
    p.body(2); K.pelo_comercial(p); K.cejas(p, p.castano, 1700, .0095, .000075, 14.5, 8, 5, 1.05); K.barba(p, p.castano, 6500, .0012, .000045, 12); K.gafas(p); return p

def pose_apply(p, world=Matrix.Identity(4)): p.apply(world); update_hairs(p)
