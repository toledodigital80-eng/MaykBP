"""Personajes realistas para Blender a partir de los datos CC0 de MakeHuman (carpeta assets/)."""
import bpy, gzip, json, os, struct, math, random
import numpy as np
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(HERE, 'assets')
TEX = lambda n: os.path.join(A, 'textures', n)

def to_bl(a):  # MakeHuman (dm, Y arriba, Z al frente) -> Blender (m, Z arriba, -Y al frente)
    a = np.asarray(a); return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) * 0.1

# ---------- datos ----------
_base = None
def base():
    global _base
    if _base: return _base
    v, vt, faces, fuv, groups, g = [], [], [], [], {}, None
    for line in open(os.path.join(A, 'base.obj')):
        p = line.split()
        if not p: continue
        if p[0] == 'v': v.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': vt.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f':
            idx = [q.split('/') for q in p[1:]]; vi = [int(q[0]) - 1 for q in idx]
            groups.setdefault(g, set()).update(vi)
            if g == 'body': faces.append(vi); fuv.append([int(q[1]) - 1 for q in idx])
    _base = dict(v=np.array(v), vt=np.array(vt), faces=faces, fuv=fuv, groups={k: sorted(s) for k, s in groups.items()})
    return _base

def target(name):
    d = np.zeros((len(base()['v']), 3)); p = os.path.join(A, 'targets', name + '.target.gz')
    for line in gzip.open(p, 'rt'):
        q = line.split()
        if len(q) == 4 and q[0] != '#': d[int(q[0])] = [float(x) for x in q[1:]]
    return d

def pack(name):
    b = gzip.open(os.path.join(A, 'proxies', name + '.pack')).read()
    n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o = 8 + n
    o = (o + 3) // 4 * 4; T = dict(Uint32Array='<u4', Float32Array='<f4', Uint8Array='u1', Uint16Array='<u2')
    r = {a['name']: np.frombuffer(b, T[a['type']], a['length'], o + a['offset']) for a in h['arrays']}
    r['meta'] = h['meta']; return r

def fit(p, v):
    refs = p['refs'].reshape(-1, 3); w = p['weights'].reshape(-1, 3); off = p['offsets'].reshape(-1, 3)
    s = np.array([abs(v[a][i] - v[b][i]) / d for i, (a, b, d) in enumerate(p['meta']['scale'])])
    return (v[refs] * w[..., None]).sum(1) + off * s

# ---------- materiales ----------
def mat(name, **k):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m, nt, b
def img(nt, f, data=False):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(TEX(f), check_existing=True)
    if data: n.image.colorspace_settings.name = 'Non-Color'
    return n
def mix(nt, mode, fac, a, b):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode
    n.inputs[0].default_value = fac if not hasattr(fac, 'links') else 1
    if hasattr(fac, 'links'): nt.links.new(fac, n.inputs[0])
    for s, x in ((n.inputs[6], a), (n.inputs[7], b)):
        if hasattr(x, 'links'): nt.links.new(x, s)
        else: s.default_value = (*x, 1)
    return n.outputs[2]
def bump(nt, bsdf, scale, strength, dist=0.001, detail=4, coord='UV'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    nt.links.new(tc.outputs[coord], n.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    nt.links.new(n.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs[0], bsdf.inputs['Normal']); return b, n

def skin_mat(name, tex, tint, rough=0.5):
    m, nt, b = mat(name, Roughness=rough, Specular_IOR_Level=0.45, Subsurface_Weight=0.18, Subsurface_Scale=0.012)
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
    t = img(nt, tex); c = mix(nt, 'MULTIPLY', 1.0, t.outputs[0], tint)
    # manchas de sol y variación de tono
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 55; n.inputs['Detail'].default_value = 6
    nt.links.new(tc.outputs['UV'], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .48; r.inputs[2].default_value = .72; r.inputs[4].default_value = .4
    nt.links.new(n.outputs['Fac'], r.inputs[0]); c = mix(nt, 'MULTIPLY', r.outputs[0], c, (.80, .62, .52))
    nt.links.new(c, b.inputs['Base Color'])
    # relieve: la propia textura (arrugas) + poros
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(t.outputs[0], bw.inputs[0])
    b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .55; b1.inputs['Distance'].default_value = .004; nt.links.new(bw.outputs[0], b1.inputs['Height'])
    b2, _ = bump(nt, b, 900, .25, .0006); nt.links.new(b1.outputs[0], b2.inputs['Normal'])
    return m
def tex_mat(name, tex, normal=None, tint=None, rough=.85, alpha=False, sheen=0, nstr=1.0, sat=1.0, val=1.0):
    m, nt, b = mat(name, Roughness=rough, Specular_IOR_Level=.3); t = img(nt, tex); c = t.outputs[0]
    if sat != 1 or val != 1:
        h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; nt.links.new(c, h.inputs['Color']); c = h.outputs[0]
    if tint: c = mix(nt, 'MULTIPLY', 1.0, c, tint)
    nt.links.new(c, b.inputs['Base Color'])
    if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha'])
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    bp, n = bump(nt, b, 700, .35, .0008)   # tejido
    if normal:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstr; nt.links.new(img(nt, normal, True).outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], bp.inputs['Normal'])
    return m
def hair_mat(name, color, rough=.35):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial'); h = nt.nodes.new('ShaderNodeBsdfHairPrincipled'); h.inputs['Color'].default_value = (*color, 1); h.inputs['Roughness'].default_value = rough
    h.inputs['Random Roughness'].default_value = .2; nt.links.new(h.outputs[0], o.inputs[0]); return m

# ---------- persona ----------
def E(x=0, y=0, z=0):
    """Giro en grados, ejes del personaje: x cabecea (+ adelante), y ladea, z gira (+ a su izquierda)."""
    r = math.radians
    return Matrix.Rotation(r(z), 3, 'Z') @ Matrix.Rotation(r(y), 3, 'Y') @ Matrix.Rotation(r(x), 3, 'X')

class Persona:
    def __init__(s, name, targets, skin, tint, eyes, exprs):
        s.name = name; B = base(); v = B['v'].copy()
        for t, w in targets.items(): v += target(t) * w
        v[:, 1] -= v[B['groups']['body']][:, 1].min()
        s.v = v; s.ex = {e: sum(target(('expression/units/caucasian/' if '/' not in q else '') + q) * w for q, w in d.items()) for e, d in exprs.items()}
        s.objs = []; s.hide = set()
        s.uvname = 'uv'; s._rig(); s.skinmat = skin if hasattr(skin, 'node_tree') else None; s.skin = (skin, tint); s.eyetex = eyes
    # esqueleto
    def _rig(s):
        d = json.load(open(os.path.join(A, 'rig/rig.game_engine.json'))); d = d.get('bones', d); G = base()['groups']; bv = to_bl(s.v)
        cube = lambda n: Vector(bv[G[n]].mean(0))
        arm = bpy.data.armatures.new(s.name + '_rig'); s.rig = bpy.data.objects.new(s.name + '_rig', arm); bpy.context.scene.collection.objects.link(s.rig)
        bpy.context.view_layer.objects.active = s.rig; bpy.ops.object.mode_set(mode='EDIT')
        for k, b in d.items():
            e = arm.edit_bones.new(k)
            if k == 'Root': e.head = (0, 0, 0); e.tail = (0, 0, .2)
            else: e.head = cube(b['head']['cube_name']); e.tail = cube(b['tail']['cube_name']); e.roll = b.get('roll', 0)
        for k, b in d.items():
            if b['parent']: arm.edit_bones[k].parent = arm.edit_bones[b['parent']]
        for sd in 'lr':
            e = arm.edit_bones.new('eye_' + sd); e.head = cube(f'joint-{sd}-eye'); e.tail = e.head + Vector((0, -.03, 0)); e.parent = arm.edit_bones['head']
        bpy.ops.object.mode_set(mode='OBJECT')
        s.R = {b.name: b.matrix_local.copy() for b in arm.bones}; s.H = {b.name: b.head_local.copy() for b in arm.bones}; s.T = {b.name: b.tail_local.copy() for b in arm.bones}
        s.par = {b.name: b.parent.name if b.parent else None for b in arm.bones}; s.order = [b.name for b in arm.bones]
        s.order.sort(key=lambda n: s._depth(n))
        for pb in s.rig.pose.bones: pb.rotation_mode = 'QUATERNION'
        w = json.load(open(os.path.join(A, 'rig/weights.game_engine.json')))['weights']; n = len(s.v)
        s.W = {}
        for k, l in w.items():
            if l:
                a = np.zeros(n); ii = np.array([x[0] for x in l]); a[ii] = [x[1] for x in l]; s.W[k] = a
        s.rig.hide_render = True
    def _depth(s, n):
        d = 0
        while s.par[n]: n = s.par[n]; d += 1
        return d
    def _obj(s, name, co, faces, uvs, fuv, W, m, shapes=None, sub=1, smooth=True):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(c) for c in co], [], faces); 
        if uvs is not None:
            l = me.uv_layers.new(name='uv'); l.data.foreach_set('uv', np.asarray(uvs)[np.concatenate([np.asarray(f) for f in fuv])].ravel())
        me.validate(); me.materials.append(m); me.shade_smooth()
        o = bpy.data.objects.new(s.name + '_' + name, me); bpy.context.scene.collection.objects.link(o); o.parent = s.rig
        for k, a in W.items():
            ii = np.nonzero(a > 1e-4)[0]
            if len(ii):
                g = o.vertex_groups.new(name=k)
                for i in ii: g.add([int(i)], float(a[i]), 'REPLACE')
        if shapes:
            o.shape_key_add(name='Basis')
            for e, c in shapes.items():
                if np.abs(c - co).max() < 1e-5: continue
                sk = o.shape_key_add(name=e); sk.data.foreach_set('co', c.astype('f4').ravel())
        md = o.modifiers.new('a', 'ARMATURE'); md.object = s.rig
        if sub: sm = o.modifiers.new('s', 'SUBSURF'); sm.levels = 0; sm.render_levels = sub
        s.objs.append(o); return o
    def proxy(s, name, m, sub=1, bone=None, keep=None, grow=0, shapes=True, tweak=None):
        p = pack(name); c = fit(p, s.v); 
        if tweak is not None: c = tweak(c)
        co = to_bl(c); faces = []; fuv = []; o = 0
        for n in p['faceSizes'].tolist(): faces.append(p['faceVerts'][o:o + n].tolist()); fuv.append(p['faceUVs'][o:o + n].tolist()); o += n
        if keep is not None:
            ok = keep(co); k = [i for i, f in enumerate(faces) if all(ok[f])]; faces = [faces[i] for i in k]; fuv = [fuv[i] for i in k]
        refs = p['refs'].reshape(-1, 3); w = p['weights'].reshape(-1, 3)
        if bone: W = {bone: np.ones(len(co))} if isinstance(bone, str) else bone(co)
        else:
            W = {k: (a[refs] * w).sum(1) for k, a in s.W.items()}; t = np.maximum(sum(W.values()), 1e-6); W = {k: np.clip(a / t, 0, 1) for k, a in W.items()}
        s.hide.update(p['deleteVerts'].tolist()) if 'deleteVerts' in p else None
        sh = {e: to_bl(fit(p, s.v + d)) for e, d in s.ex.items()} if shapes and tweak is None else None
        return s._obj(name, co, faces, p['uvs'].reshape(-1, 2), fuv, W, m, sh, sub)
    def body(s, sub=1):
        s.skinmat = s.skinmat or skin_mat(s.name + '_piel', *s.skin)
        B = base(); co = to_bl(s.v); ez = s.H['neck_01'].z; vis = (np.abs(co[:, 0]) < .075) & (co[:, 1] < s.H['neck_01'].y - .02) & (co[:, 2] > ez - .20); k = [i for i, f in enumerate(B['faces']) if any(vis[x] or x not in s.hide for x in f)]
        n = max(B['groups']['body']) + 1
        s.bodyo = s._obj('cuerpo', co[:n], [B['faces'][i] for i in k], B['vt'], [B['fuv'][i] for i in k], {a: w[:n] for a, w in s.W.items()}, s.skinmat, {e: to_bl(s.v + d)[:n] for e, d in s.ex.items()}, sub)
        at = s.bodyo.data.attributes; at.new('reposo', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', co[:n].astype('f4').ravel()); br = np.clip(sum(a for k, a in s.W.items() if k.startswith(('lowerarm', 'hand', 'thumb', 'index', 'middle', 'ring', 'pinky')))[:n], 0, 1); at.new('brazo', 'FLOAT', 'POINT').data.foreach_set('value', br.astype('f4'))
        nud = np.zeros(n); punta = np.zeros(n)      # nudillos y yemas: más rojos
        for sd in 'lr':
            for f in ('thumb', 'index', 'middle', 'ring', 'pinky'):
                for j in (1, 2, 3): nud = np.maximum(nud, np.exp(-(np.linalg.norm(co[:n] - np.array(s.H[f'{f}_0{j}_{sd}']), axis=1) / (.013 if j > 1 else .016)) ** 2))
                punta = np.maximum(punta, np.exp(-(np.linalg.norm(co[:n] - np.array(s.T[f'{f}_03_{sd}']), axis=1) / .016) ** 2))
        at.new('nudillo', 'FLOAT', 'POINT').data.foreach_set('value', np.maximum(nud, punta * .8).astype('f4')); return s.bodyo
    def eyes(s):
        # globo con córnea: textura del iris y capa brillante
        m, nt, b = mat(s.name + '_ojo', Roughness=.12, Coat_Weight=.3, Coat_Roughness=.03, Specular_IOR_Level=.4); t = img(nt, s.eyetex); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        o = s.proxy('eyes_high-poly', m, 1, bone=lambda c: {'eye_l': (c[:, 0] > 0) * 1., 'eye_r': (c[:, 0] <= 0) * 1.}, shapes=False)
        # la córnea transparente del modelo tapa el iris: se queda con alfa de la textura
        g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .6; nt.links.new(t.outputs[1], g.inputs[0]); nt.links.new(g.outputs[0], b.inputs['Alpha']); return o
    # ---- pose ----
    def begin(s):
        s.Q = {}; s.face = {}; s.world = Matrix.Identity(4)
    def rot(s, b, *a):
        s.Q[b] = (E(*a) if len(a) != 1 else a[0]) @ s.Q.get(b, Matrix.Identity(3)); s._D = {k: m for k, m in getattr(s, '_D', {}).items() if not s._below(k, b)}      # lo que cuelga de este hueso se recalcula
    def D(s, b):
        """Transformación (espacio del personaje) del hueso b con la pose actual."""
        if b is None: return s.rootm
        if b in s._D: return s._D[b]
        h = s.H[b]; q = s.Q.get(b, Matrix.Identity(3)).to_4x4(); d = s.D(s.par[b]) @ Matrix.Translation(h) @ q @ Matrix.Translation(-h); s._D[b] = d; return d
    def solve(s, root=Matrix.Identity(4)): s.rootm = root; s._D = {}
    def limb(s, up, lo, end, tgt, pole):
        """IK de dos huesos: lleva la punta (cabeza de `end`) a tgt con el codo/rodilla hacia pole."""
        P = s.D(s.par[up]); P3 = P.to_3x3(); a = P @ s.H[up]; L1 = (s.H[lo] - s.H[up]).length; L2 = (s.H[end] - s.H[lo]).length
        t = Vector(tgt); d = t - a; L = min(d.length, (L1 + L2) * .999); d = d.normalized(); x = (L1 * L1 - L2 * L2 + L * L) / (2 * L); y = math.sqrt(max(L1 * L1 - x * x, 0))
        p = Vector(pole); p = (p - d * p.dot(d)).normalized(); el = a + d * x + p * y; w = a + d * L
        def frame(u, n): u = u.normalized(); n = (n - u * n.dot(u)).normalized(); return Matrix((u, n, u.cross(n))).transposed()
        u0 = s.H[lo] - s.H[up]; l0 = s.H[end] - s.H[lo]; n0 = u0.cross(l0)
        # el plano de flexión en reposo: el codo dobla hacia delante, la rodilla hacia delante
        ref = Vector((0, 1, 0)) if up.startswith('upperarm') else Vector((0, -1, 0)); n0 = ref - u0.normalized() * ref.dot(u0.normalized())
        r1 = frame(el - a, p) @ frame(u0, n0).transposed()
        n0b = ref - l0.normalized() * ref.dot(l0.normalized())
        r2 = frame(w - el, p) @ frame(l0, n0b).transposed()
        s.Q[up] = P3.transposed() @ r1; s.Q[lo] = r1.transposed() @ r2; s._D = {k: m for k, m in s._D.items() if not s._below(k, up)}
        return w
    def _below(s, k, b):
        while k:
            if k == b: return True
            k = s.par[k]
        return False
    def hand(s, sd, tgt, fingers, palm, pole=None, curl=(.15,) * 5, twist=.5, spread=0):
        """Lleva la muñeca a tgt con los dedos hacia `fingers` y la palma mirando a `palm` (espacio del personaje)."""
        sg = 1 if sd == 'l' else -1; pole = pole or (sg * .5, .6, -1)
        s.limb('upperarm_' + sd, 'lowerarm_' + sd, 'hand_' + sd, tgt, pole)
        H = s.H; f0 = (H['middle_01_' + sd] - H['hand_' + sd]).normalized(); side0 = (H['index_01_' + sd] - H['pinky_01_' + sd]); 
        p0 = f0.cross(side0) * -sg; p0 = (p0 - f0 * p0.dot(f0)).normalized()
        if p0.z > 0: p0 = -p0
        f1 = Vector(fingers).normalized(); p1 = Vector(palm); p1 = (p1 - f1 * p1.dot(f1)).normalized()
        F = lambda f, p: Matrix((f, p, f.cross(p))).transposed()
        want = F(f1, p1) @ F(f0, p0).transposed()
        lo = s.D('lowerarm_' + sd).to_3x3(); q = lo.transposed() @ want   # giro local de la mano
        ax = (H['hand_' + sd] - H['lowerarm_' + sd]).normalized(); qq = q.to_quaternion(); 
        if qq.w < 0: qq.negate()
        ang = 2 * math.atan2(Vector((qq.x, qq.y, qq.z)).dot(ax), qq.w); tw = Matrix.Rotation(ang * twist, 3, ax)
        s.Q['lowerarm_' + sd] = s.Q['lowerarm_' + sd] @ tw; s.Q['hand_' + sd] = tw.transposed() @ q
        c = side0.normalized()
        for i, fn in enumerate(['thumb', 'index', 'middle', 'ring', 'pinky']):
            for j in (1, 2, 3):
                b = f'{fn}_0{j}_{sd}'; q_ = curl[i]; a = q_[j - 1] if isinstance(q_, tuple) else q_ * (75 if fn != 'thumb' else 35)
                axis = c * -sg if fn != 'thumb' else f0
                if fn == 'thumb': a *= (.5 if j == 1 and not isinstance(q_, tuple) else 1); axis = (c * .2 * sg - f0 * -0.0 + p0 * 0 + f0 * sg * -.8).normalized() if j == 1 else (p0.cross(side0).normalized() * 0 + (H[f'thumb_03_{sd}'] - H[f'thumb_02_{sd}']).cross(p0)).normalized()
                s.Q[b] = Matrix.Rotation(math.radians(a), 3, axis)
        s._D = {k: m for k, m in s._D.items() if not s._below(k, 'lowerarm_' + sd)}
    def foot(s, sd, tgt, pitch=0, yaw=0):
        s.limb('thigh_' + sd, 'calf_' + sd, 'foot_' + sd, tgt, (math.sin(math.radians(yaw)), -1, 0)); s.Q['foot_' + sd] = s.D('calf_' + sd).to_3x3().transposed() @ E(pitch, 0, yaw); s._D = {k: m for k, m in s._D.items() if not s._below(k, 'foot_' + sd)}
    def look(s, x, y):
        for sd in 'lr': s.Q['eye_' + sd] = E(-y, 0, x)
    def apply(s, world=Matrix.Identity(4)):
        """Vuelca la pose al esqueleto de Blender."""
        for b in s.order:
            pb = s.rig.pose.bones[b]; R = s.R[b].to_3x3(); q = s.Q.get(b)
            pb.rotation_quaternion = (R.transposed() @ q @ R).to_quaternion() if q else (1, 0, 0, 0)
        s.rig.matrix_world = world @ s.rootm; s.world = world
        for o in s.objs:
            if o.data.shape_keys:
                for k in o.data.shape_keys.key_blocks[1:]: k.value = s.face.get(k.name, 0); k.slider_min = -1; k.slider_max = 2
    def show(s, on):
        for o in s.objs: o.hide_render = not on
    def attach(s, o, bone):
        """Pega un objeto modelado en pose de reposo (espacio del personaje) a un hueso, como malla con peso 1."""
        o.parent = s.rig; g = o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)), 1, 'REPLACE'); m = o.modifiers.new('a', 'ARMATURE'); m.object = s.rig
        o.modifiers.move(len(o.modifiers) - 1, 0); s.objs.append(o); return o
