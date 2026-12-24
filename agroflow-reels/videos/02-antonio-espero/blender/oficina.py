"""La oficina de la primera distribuidora: teléfono callado, presupuesto sin enviar, «Llamar a Antonio» y polvo."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix
from persona import mat, mix, bump, TEX
from reparto import mesh_obj, box
from finca import noise_col, foto_tex, escala, normal_foto
V = []; FN = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
def nod(nt, op, a, b=None):
    m = nt.nodes.new('ShaderNodeMath'); m.operation = op; m.use_clamp = op == 'ADD'
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): m.inputs[i].default_value = x
        else: nt.links.new(x, m.inputs[i])
    return m.outputs[0]
def rango(nt, x, a, b, c=0., d=1.):
    r = nt.nodes.new('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'
    for i, v in enumerate((a, b, c, d)): r.inputs[i + 1].default_value = v
    nt.links.new(x, r.inputs[0]); return r.outputs[0]
def polvo(nt, b, base, mx=1.0):
    """Capa de polvo: motas sueltas al principio y película gris después, solo en lo que mira hacia arriba."""
    g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], sp.inputs[0]); up = rango(nt, sp.outputs[2], .25, .92)
    def ru(sc, det, lo, hi, a=0., z=1.): n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = .65; nt.links.new(g.outputs['Position'], n.inputs['Vector']); return rango(nt, n.outputs['Fac'], lo, hi, a, z)
    v = nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 0; V.append(v); k = v.outputs[0]
    film = nod(nt, 'MULTIPLY', nod(nt, 'MULTIPLY', ru(6, 9, .36, .64, .40), ru(150, 5, .3, .7, .60)), .66); mota = nod(nt, 'MULTIPLY', ru(900, 2, .56, .70), .55)
    f = nod(nt, 'MULTIPLY', nod(nt, 'MULTIPLY', nod(nt, 'ADD', nod(nt, 'MULTIPLY', film, k), nod(nt, 'MULTIPLY', mota, nod(nt, 'POWER', k, .5))), up), mx)
    nt.links.new(mix(nt, 'MIX', f, base, (.44, .405, .35)), b.inputs['Base Color'])
    for s, z in (('Roughness', 1.), ('Coat Weight', 0.), ('Specular IOR Level', .1)):
        c = b.inputs[s]; q = nt.nodes.new('ShaderNodeMapRange'); q.inputs[3].default_value = c.default_value; q.inputs[4].default_value = z; nt.links.new(f, q.inputs[0]); nt.links.new(q.outputs[0], c)
def M(name, col, rough=.5, dust=True, grano=0, mx=1.0, **k):
    m, nt, b = mat(name, Roughness=rough, **k)
    if dust: polvo(nt, b, col, mx)
    else: b.inputs['Base Color'].default_value = (*col, 1)
    if grano: bump(nt, b, grano, .35, .0004, 3, 'Object')
    return m
def put(o, loc, rot=(0, 0, 0), par=None): o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.parent = par; return o
def vacio(n, loc, rot=(0, 0, 0), par=None): o = bpy.data.objects.new(n, None); bpy.context.scene.collection.objects.link(o); return put(o, loc, rot, par)
def cyl(name, r, h, m, r2=None, seg=64, bev=.002):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'ANGLE'; return o
def toro(R, r, m, loc, rot, par=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=96, minor_segments=20); o = bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); return put(o, loc, rot, par)
def loft(name, secs, m, n=40, e=2.6):
    """Superficie por secciones superelípticas (y, z, semiancho, semialto) a lo largo de Y."""
    vs = []; f = lambda c: math.copysign(abs(c) ** (2 / e), c)
    for y, z, a, b in secs: vs += [(a * f(math.cos(i / n * 2 * math.pi)), y, z + b * f(math.sin(i / n * 2 * math.pi))) for i in range(n)]
    k = len(secs); fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(k - 1) for i in range(n)] + [tuple(range(n))[::-1], tuple(range((k - 1) * n, k * n))]
    return mesh_obj(name, vs, fs, m, True, 1)
def lamina(name, w, h, m, dz, nx=16, ny=22):
    """Hoja de papel con curva dz(u, v)."""
    vs = [((x / (nx - 1) - .5) * w, (y / (ny - 1) - .5) * h, dz(x / (nx - 1), y / (ny - 1))) for y in range(ny) for x in range(nx)]; o = mesh_obj(name, vs, [(y * nx + x, y * nx + x + 1, (y + 1) * nx + x + 1, (y + 1) * nx + x) for y in range(ny - 1) for x in range(nx - 1)], m)
    uv = o.data.uv_layers.new(name='uv'); [setattr(uv.data[l.index], 'uv', ((l.vertex_index % nx) / (nx - 1), (l.vertex_index // nx) / (ny - 1))) for l in o.data.loops]; return o
def m_foto(name, f, rough=.85, mx=.8):
    m, nt, b = mat(name, Roughness=rough, Specular_IOR_Level=.25); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv'; polvo(nt, b, foto_tex(nt, f, u.outputs[0]), mx); return m
def oficina():
    S = bpy.context.scene; rng = random.Random(4)
    # mesa de nogal con veta fotográfica y barniz
    m, nt, b = mat('madera', Roughness=.34, Coat_Weight=.25, Coat_Roughness=.18); v = escala(nt, 1.15); c = foto_tex(nt, 'madera.jpg', v, False, True); h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = 2.1; h.inputs['Saturation'].default_value = .92; nt.links.new(c, h.inputs['Color']); polvo(nt, b, h.outputs[0]); bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(c, bw.inputs[0]); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = .0012; bp.inputs['Strength'].default_value = .5; nt.links.new(bw.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    put(box('mesa', (2.6, 1.15, .04), m, .005), (0, -.02, -.02))
    # pared, estantería y archivadores
    wall = M('pared', (.235, .27, .225), .95, False); nt = wall.node_tree; bump(nt, nt.nodes['Principled BSDF'], 160, .5, .004, 6, 'Object'); put(box('pared', (6, .1, 4), wall, .001), (0, 1.62, .6)); est, nt, b = mat('balda', Roughness=.5); h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = 3.0; nt.links.new(foto_tex(nt, 'madera.jpg', escala(nt, 1.4), False, True), h.inputs['Color']); nt.links.new(h.outputs[0], b.inputs['Base Color'])
    for z in (-.38, .045, .47, .895): put(box('balda', (2.6, .30, .026), est, .003), (0, 1.40, z))
    for x in (-1.28, 1.28): put(box('lat', (.026, .30, 1.5), est, .003), (x, 1.40, .25))
    lom = M('lomo', (.80, .78, .70), .8, False); aro = M('aroarch', (.55, .55, .56), .3, False, Metallic=1.); col = [M(f'arch{i}', c, .55, False) for i, c in enumerate([(.30, .085, .045), (.09, .15, .06), (.42, .30, .14), (.055, .075, .10), (.20, .17, .13), (.12, .19, .13), (.36, .13, .06), (.035, .035, .04)])]
    for z, x, fin in ((-.367, -1.2, 1.2), (.058, -1.2, 1.2), (.483, -1.2, 1.2)):
        while x < fin:
            w = rng.choice((.075, .075, .052)); r = rng.random()
            if r < .12: x += rng.uniform(.10, .22); continue
            a = box('arch', (w, .26, .315), rng.choice(col), .003); lean = rng.uniform(4, 9) if r < .22 else 0; put(a, (x + w / 2, 1.385, z + .158), (0, lean, 0)); put(box('lomo', (w * .62, .002, .11), lom, .0005), (0, -.131, .055), (0, 0, 0), a); toro(.011, .0025, aro, (0, -.131, -.095), (90, 0, 0), a); x += w + .004 + lean * .004
    # planta seca en la balda central
    mac = M('maceta', (.36, .15, .08), .8, False); hj = M('hojaseca', (.20, .21, .07), .7, False); P0 = vacio('planta', (.42, 1.33, .058)); put(cyl('mac', .052, .10, mac, .068), (0, 0, .05), par=P0)
    for i in range(26):
        a = rng.random() * 6.28; L = rng.uniform(.10, .22); s = [(math.cos(a) * L * t * (.35 + .8 * t), math.sin(a) * L * t * (.35 + .8 * t), .09 + L * 1.15 * t - .16 * t ** 3 * rng.uniform(.4, 1.3)) for t in [j / 7 for j in range(8)]]; n = (-math.sin(a), math.cos(a)); vs = []
        for j, p in enumerate(s): ww = .010 * math.sin((j + .6) / 8 * math.pi); vs += [(p[0] - n[0] * ww, p[1] - n[1] * ww, p[2]), (p[0] + n[0] * ww, p[1] + n[1] * ww, p[2])]
        o = mesh_obj('hj', vs, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(7)], hj); o.parent = P0
    # teléfono de sobremesa
    neg = M('plastico', (.020, .021, .024), .40, grano=1400, mx=.92); gri = M('tecla', (.60, .60, .57), .5, mx=.9); neg2 = M('plastico2', (.045, .047, .052), .35, mx=.9); E = vacio('tel', (-.125, .04, 0), (0, 0, 14))
    prof = [(-.118, .0), (-.118, .020), (-.10, .027), (.03, .054), (.098, .070), (.118, .062), (.118, .0)]; vs = [(x, y, z) for x in (-.105, .100) for y, z in prof]; k = len(prof)
    o = mesh_obj('cuerpo', vs, [tuple(range(k)), tuple(range(k, 2 * k))[::-1]] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], neg, False); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .009; bv.segments = 6; bv.limit_method = 'ANGLE'; o.data.shade_smooth(); o.parent = E; sl = (.054 - .027) / .13; tilt = math.degrees(math.atan(sl)); zt = lambda y: .027 + (y + .10) * sl
    put(box('panel', (.098, .108, .003), neg2, .0014, 4), (.036, -.034, zt(-.034) + .0006), (tilt, 0, 0), E); tn = M('tinta', (.03, .03, .035), .7, mx=.6); F = bpy.data.fonts.load(FN) if os.path.exists(FN) else None
    for j, fila in enumerate(('*0#', '789', '456', '123')):
        for i, ch in enumerate(fila):
            y = -.074 + j * .0215; x = .008 + i * .028; put(box('t', (.0215, .0150, .006), gri, .0028, 5), (x, y, zt(y) + .0032), (tilt, 0, 0), E); f = bpy.data.curves.new('n', 'FONT'); f.body = ch; f.size = .0115; f.align_x = 'CENTER'; f.align_y = 'CENTER'; f.materials.append(tn)
            if F: f.font = F
            o = bpy.data.objects.new('n', f); S.collection.objects.link(o); put(o, (x, y, zt(y) + .00645), (tilt, 0, 0), E)
    put(box('marcov', (.098, .050, .006), neg2, .003, 4), (.036, .060, zt(.060) + .0035), (tilt + 6, 0, 0), E); put(box('visor', (.082, .032, .002), M('visor', (.13, .165, .115), .15, mx=.8), .0008), (.036, .060, zt(.060) + .0070), (tilt + 6, 0, 0), E)
    # auricular con extremos anchos
    zc = lambda y: .076 + y * .20 + .012 * (1 - (y / .105) ** 2); A_ = [(-.112, .010, .006), (-.108, .021, .0125), (-.100, .0275, .0170), (-.088, .0295, .0185), (-.072, .0285, .0180), (-.056, .0235, .0145), (-.036, .0195, .0120), (-.012, .0185, .0112), (.012, .0185, .0112), (.036, .0195, .0120), (.056, .0235, .0145), (.072, .0285, .0180), (.088, .0295, .0185), (.100, .0275, .0170), (.108, .021, .0125), (.112, .010, .006)]
    o = loft('auricular', [(y, zc(y), a, b) for y, a, b in A_], neg); put(o, (-.068, 0, .001), (0, 0, 0), E)
    for y in (-.082, .082): put(box('cuna', (.052, .046, .020), neg, .006, 4), (-.068, y, zc(y) - .021), (tilt, 0, 0), E)
    # cable rizado
    cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0019; cu.bevel_resolution = 3; cu.materials.append(neg); q = cu.splines.new('POLY'); N = 1500; q.points.add(N - 1); a, b1, c1, d1 = Vector((-.075, -.108, .040)), Vector((-.15, -.235, .0)), Vector((-.30, -.05, .0)), Vector((-.108, .085, .02))
    for i, pt in enumerate(q.points):
        t = i / (N - 1); c = a * (1 - t) ** 3 + b1 * 3 * t * (1 - t) ** 2 + c1 * 3 * t * t * (1 - t) + d1 * t ** 3; g = t * 62 * 2 * math.pi; T = ((b1 - a) * (1 - t) ** 2 + (c1 - b1) * 2 * t * (1 - t) + (d1 - c1) * t * t).normalized(); s = T.cross(Vector((0, 0, 1))).normalized(); c.z = max(c.z, 0) + .0088; pt.co = (*(c + s * math.cos(g) * .0066 + Vector((0, 0, 1)) * math.sin(g) * .0066), 1)
    o = bpy.data.objects.new('cable', cu); S.collection.objects.link(o); o.parent = E
    # telaraña entre el auricular y la mesa: aparece al final
    tela, nt, b = mat('tela', Roughness=.4); b.inputs['Base Color'].default_value = (.85, .85, .82, 1); tv = nt.nodes.new('ShaderNodeValue'); nt.links.new(tv.outputs[0], b.inputs['Alpha']); cu = bpy.data.curves.new('tela', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .00013; cu.materials.append(tela)
    def hilo(ps): s = cu.splines.new('POLY'); s.points.add(len(ps) - 1); [setattr(p, 'co', (*x, 1)) for p, x in zip(s.points, ps)]
    O_ = Vector((-.066, -.108, .062)); an = [Vector(x) for x in ((-.172, -.118, .002), (-.150, -.160, .002), (-.112, -.188, .002), (-.066, -.196, .002), (-.020, -.182, .002), (.004, -.150, .010), (.006, -.120, .024))]; [hilo([O_.lerp(p, t / 8) - Vector((0, 0, .004 * math.sin(t / 8 * math.pi))) for t in range(9)]) for p in an]
    for r in range(1, 9):
        t = r / 9.5
        for p0, p1 in zip(an, an[1:]): u0, u1 = O_.lerp(p0, t), O_.lerp(p1, t); hilo([u0.lerp(u1, s / 6).lerp(O_, .10 * math.sin(s / 6 * math.pi)) - Vector((0, 0, .003 * math.sin(s / 6 * math.pi))) for s in range(7)])
    o = bpy.data.objects.new('tela', cu); S.collection.objects.link(o); o.parent = E
    # presupuesto sin enviar, nota y bolígrafo
    pap = m_foto('papel', 'presupuesto.jpg'); lis = M('papel2', (.78, .76, .69), .9, mx=.8); P = vacio('pres', (.128, -.175, .0006), (0, 0, -7))
    for i in range(3): put(lamina('hoja', .21, .297, lis, lambda u, w, i=i: .0005 * i), (0, 0, 0), (0, 0, (5, -3.5, 1.5)[i]), P)
    put(lamina('hoja', .21, .297, pap, lambda u, w: .0018 + .055 * max(0, u - .70) ** 1.7 * max(0, .30 - w) / .30 + .020 * max(0, .16 - u) ** 1.6 * w), (0, 0, 0), (0, 0, 0), P); nota = m_foto('nota', 'nota.jpg', .9, .72); put(lamina('nota', .092, .092, nota, lambda u, w: .0012 + .013 * max(0, .75 - w) ** 1.9 * (.7 + .5 * u), 12, 12), (-.118, -.212, .0), (0, 0, 9))
    az = M('boli', (.016, .045, .17), .22, mx=.8); B_ = vacio('boli', (.262, -.20, .0056), (0, 0, 17)); put(cyl('cuerpo', .0050, .118, az, seg=28), (0, 0, 0), (90, 0, 0), B_); put(cyl('punta', .0048, .018, M('met', (.6, .6, .6), .25, mx=.7, Metallic=1.), .0009, 28, .0002), (0, -.068, 0), (90, 0, 0), B_); put(cyl('cap', .0056, .042, az, seg=28), (0, .062, 0), (90, 0, 0), B_); put(box('clip', (.003, .036, .0016), az, .0006), (0, .062, .0066), (0, 0, 0), B_)
    # taza y reloj
    cer = M('ceramica', (.62, .57, .47), .22, Coat_Weight=.4); T_ = vacio('taza', (.045, .235, 0), (0, 0, 35)); o = mesh_obj('taza', [(r * math.cos(i / 48 * 2 * math.pi), r * math.sin(i / 48 * 2 * math.pi), z) for r, z in ((.001, .004), (.030, .004), (.034, .0), (.0385, .006), (.0405, .05), (.041, .092), (.0395, .094), (.0375, .092), (.037, .05), (.034, .012), (.001, .010)) for i in range(48)], [(j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i) for j in range(10) for i in range(48)], cer, True, 1); o.parent = T_; put(cyl('cafe', .037, .001, M('cafe', (.035, .016, .007), .25)), (0, 0, .068), par=T_); toro(.024, .0055, cer, (.050, 0, .047), (90, 0, 0), T_)
    met = M('aro', (.50, .36, .16), .28, mx=.9, Metallic=1.); R = vacio('reloj', (.205, .13, .080), (-9, 0, -15)); toro(.070, .0085, met, (0, 0, 0), (90, 0, 0), R); put(cyl('fondo', .069, .028, neg2), (0, .014, 0), (90, 0, 0), R); esf, nt, b = mat('esfera', Roughness=.5, Coat_Weight=1., Coat_Roughness=.03); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv'; nt.links.new(foto_tex(nt, 'esfera.jpg', u.outputs[0]), b.inputs['Base Color'])
    o = mesh_obj('esfera', [(math.cos(i / 72 * 2 * math.pi) * .068, 0, math.sin(i / 72 * 2 * math.pi) * .068) for i in range(72)], [tuple(range(72))], esf, False); uv = o.data.uv_layers.new(name='uv'); [setattr(uv.data[l.index], 'uv', (.5 + .5 * math.cos(l.vertex_index / 72 * 2 * math.pi), .5 + .5 * math.sin(l.vertex_index / 72 * 2 * math.pi))) for l in o.data.loops]; put(o, (0, -.0025, 0), (0, 0, 0), R)
    for sg in (-1, 1): put(cyl('pata', .0045, .034, met, .003, 20), (sg * .042, .006, -.070), (0, sg * -24, 0), R); put(cyl('campana', .025, .017, met, .010, 40, .004), (sg * .036, .010, .074), (0, sg * 26, 0), R)
    put(cyl('asa', .003, .020, met, seg=16), (0, .010, .086), par=R); ink = M('aguja', (.02, .02, .025), .4, False); H = []
    for L, w in ((.036, .0055), (.054, .0036)): e = vacio('ag', (0, -.0045 - (L > .04) * .0014, 0), par=R); put(box('a', (w, .0010, L), ink, .0004), (0, 0, L / 2 - .008), par=e); H.append(e)
    put(cyl('eje', .0042, .003, ink, seg=24, bev=.0005), (0, -.0066, 0), (90, 0, 0), R)
    # ventana con persiana a la izquierda: la luz entra a rayas
    fr = M('marco', (.35, .34, .31), .8, False); W = vacio('vent', (-1.9, .1, 0))
    for y in (-3.4, 3.4): put(box('m', (.06, 4.0, 6), fr, .001), (0, y, .6), par=W)
    put(box('m', (.06, 2.9, 2), fr, .001), (0, 0, 2.62), par=W); put(box('m', (.06, 2.9, 2), fr, .001), (0, 0, -.62), par=W)
    for i in range(25): put(box('lama', (.037, 2.9, .0016), fr, .0004), (.03, 0, .42 + i * .050), (0, -13, 0), W)
    for y in (-.75, .75): put(box('m', (.05, .05, 1.4), fr, .001), (0, y, 1.0), par=W)
    w = S.world or bpy.data.worlds.new('w'); S.world = w
    if not w.node_tree: w.use_nodes = True
    bg = w.node_tree.nodes['Background']; l = bpy.data.lights.new('sol', 'SUN'); l.angle = .007; so = bpy.data.objects.new('sol', l); S.collection.objects.link(so); la = bpy.data.lights.new('claro', 'AREA'); la.shape = 'RECTANGLE'; la.size = 1.3; la.size_y = 2.8; ar = bpy.data.objects.new('claro', la); S.collection.objects.link(ar); ar.location = (-1.84, .1, 1.05); ar.rotation_euler = (0, math.radians(-90), 0); ar.visible_camera = False
    lr = bpy.data.lights.new('rell', 'AREA'); lr.size = 1.6; ro = bpy.data.objects.new('rell', lr); S.collection.objects.link(ro); ro.location = (.9, -1.6, 1.5); ro.rotation_euler = (Vector((.9, -1.6, 1.5)) - Vector((0, .3, .1))).to_track_quat('Z', 'Y').to_euler(); ro.visible_camera = False
    def estado(k, dia):
        """k 0..1: polvo acumulado; dia: días transcurridos (0..n); la parte entera es de día y el final de cada uno, noche."""
        for v in V: v.outputs[0].default_value = k
        tv.outputs[0].default_value = .85 * max(0, min((k - .35) / .5, 1)); f = dia % 1; d = min(f / .74, 1); q = math.sin(d * math.pi); az, el = math.radians(-34 + 62 * d), math.radians(24 + 8.5 * q); v = Vector((-math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); so.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        s = min(1, q * 2.4); n = math.sin(max(0, (f - .74) / .26) * math.pi)
        if f > .74: v = Vector((-math.cos(.30) * math.cos(.47), -math.sin(.30) * math.cos(.47), math.sin(.47))); so.rotation_euler = v.to_track_quat('Z', 'Y').to_euler()
        l.energy = 12.5 * s if f <= .74 else 1.5 * n; l.color = (1, .58 + .30 * q, .28 + .48 * q) if f <= .74 else (.42, .60, 1); la.energy = 9 + 19 * s; la.color = (.50 + .30 * s, .64 + .22 * s, 1); lr.energy = 4.0 + 4.5 * s; lr.color = (.62 + .38 * s, .74 + .18 * s, 1 - .18 * s); bg.inputs[0].default_value = (.24 + .16 * s, .32 + .10 * s, .50 - .06 * s, 1); bg.inputs[1].default_value = .24 + .04 * s
        H[1].rotation_euler[1] = dia * 5 * 2 * math.pi; H[0].rotation_euler[1] = dia * 5 * 2 * math.pi / 12 + 4
    estado.agujas = H; return estado
