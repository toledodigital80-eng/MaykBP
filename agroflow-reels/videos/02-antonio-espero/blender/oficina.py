"""La oficina de la primera distribuidora: teléfono callado, presupuesto olvidado y polvo."""
import bpy, bmesh, math, random
from mathutils import Vector, Matrix
from persona import mat, mix, bump
from reparto import mesh_obj, box
from finca import noise_col
V = []
def polvo(nt, b, base):
    g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'], sp.inputs[0]); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .95; nt.links.new(sp.outputs[2], r.inputs[0])
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 12; n.inputs['Roughness'].default_value = .7; nt.links.new(g.outputs['Position'], n.inputs['Vector']); q = nt.nodes.new('ShaderNodeMapRange'); q.inputs[1].default_value = .30; q.inputs[2].default_value = .62; q.inputs[3].default_value = .35; nt.links.new(n.outputs['Fac'], q.inputs[0])
    v = nt.nodes.new('ShaderNodeValue'); v.outputs[0].default_value = 0; V.append(v); o = r.outputs[0]
    for x in (q.outputs[0], v.outputs[0]): m = nt.nodes.new('ShaderNodeMath'); m.operation = 'MULTIPLY'; nt.links.new(o, m.inputs[0]); nt.links.new(x, m.inputs[1]); o = m.outputs[0]
    nt.links.new(mix(nt, 'MIX', o, base, (.50, .46, .40)), b.inputs['Base Color']); rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs[3].default_value = b.inputs['Roughness'].default_value; rr.inputs[4].default_value = 1; nt.links.new(o, rr.inputs[0]); nt.links.new(rr.outputs[0], b.inputs['Roughness'])
def M(name, col, rough=.5, dust=True, **k):
    m, nt, b = mat(name, Roughness=rough, **k)
    if dust: polvo(nt, b, col)
    else: b.inputs['Base Color'].default_value = (*col, 1)
    return m
def put(o, loc, rot=(0, 0, 0), par=None): o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]; o.parent = par; return o
def cyl(name, r, h, m, r2=None, seg=48, bev=.002):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2 or r, depth=h); me = bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'ANGLE'; return o
def oficina():
    S = bpy.context.scene
    # mesa de madera
    m, nt, b = mat('madera', Roughness=.38); tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.2, 14, 1); nt.links.new(tc.outputs['Object'], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3; n.inputs['Detail'].default_value = 12; n.inputs['Distortion'].default_value = 1.2; nt.links.new(mp.outputs[0], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .32; r.inputs[2].default_value = .68; nt.links.new(n.outputs['Fac'], r.inputs[0]); polvo(nt, b, mix(nt, 'MIX', r.outputs[0], (.11, .045, .018), (.33, .17, .075)))
    put(box('mesa', (2.2, 1.1, .045), m, .006), (0, 0, -.0225))
    wall = M('pared', (.62, .58, .50), .95, False); nt = wall.node_tree; bump(nt, nt.nodes['Principled BSDF'], 160, .5, .004, 6, 'Object'); put(box('pared', (6, .1, 4), wall, .001), (0, 1.25, .6))
    put(box('zocalo', (2.2, .04, .75), m, .003), (0, -.5, -.42))
    # teléfono de sobremesa
    neg = M('plastico', (.022, .022, .025), .32); gri = M('tecla', (.42, .42, .42), .45); E = bpy.data.objects.new('tel', None); S.collection.objects.link(E); E.location = (-.17, .05, 0); E.rotation_euler = (0, 0, math.radians(17))
    prof = [(-.115, .0), (-.115, .022), (.02, .052), (.095, .068), (.115, .06), (.115, .0)]; vs = [(x, y, z) for x in (-.098, .098) for y, z in prof]; k = len(prof)
    o = mesh_obj('cuerpo', vs, [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)], neg, False); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .008; bv.segments = 5; o.data.shade_smooth(); o.parent = E
    tilt = math.degrees(math.atan2(.03, .135))
    for i in range(3):
        for j in range(4): y = -.082 + j * .023; put(box('t', (.0195, .0155, .007), gri, .0025), (.005 + i * .0265, y, .0255 + (y + .115) * .2222), (tilt, 0, 0), E)
    pn = M('visor', (.05, .075, .06), .12); put(box('v', (.078, .034, .003), pn, .001), (.0315, .035, .0575), (tilt, 0, 0), E)
    lz, nl, bl = mat('piloto', Roughness=.3); bl.inputs['Base Color'].default_value = (.10, .01, .008, 1); put(cyl('p', .004, .005, lz), (.082, .072, .066), (0, 0, 0), E)
    # auricular
    pts = [(-.062, -.098, .040), (-.062, -.09, .062), (-.062, -.055, .073), (-.062, 0, .080), (-.062, .055, .083), (-.062, .09, .082), (-.062, .1, .062)]
    cu = bpy.data.curves.new('aur', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0165; cu.bevel_resolution = 8; cu.use_fill_caps = True; cu.materials.append(neg); q = cu.splines.new('BEZIER'); q.bezier_points.add(len(pts) - 1)
    for bp, p, rr in zip(q.bezier_points, pts, (1.35, 1.3, .95, .85, .95, 1.3, 1.35)): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'; bp.radius = rr
    o = bpy.data.objects.new('aur', cu); S.collection.objects.link(o); o.parent = E
    # cable rizado
    cu = bpy.data.curves.new('cable', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0019; cu.materials.append(neg); q = cu.splines.new('POLY'); N = 900; q.points.add(N - 1)
    a, b1, c1, d1 = Vector((-.075, -.10, .03)), Vector((-.20, -.20, .0)), Vector((-.26, .02, .0)), Vector((-.10, .10, .02))
    for i, pt in enumerate(q.points):
        t = i / (N - 1); c = a * (1 - t) ** 3 + b1 * 3 * t * (1 - t) ** 2 + c1 * 3 * t * t * (1 - t) + d1 * t ** 3; g = t * 46 * 2 * math.pi; T = ((b1 - a) * (1 - t) ** 2 + (c1 - b1) * 2 * t * (1 - t) + (d1 - c1) * t * t).normalized(); s = T.cross(Vector((0, 0, 1))).normalized(); c.z = max(c.z, 0) + .009
        pt.co = (*(c + s * math.cos(g) * .0065 + Vector((0, 0, 1)) * math.sin(g) * .0065), 1)
    o = bpy.data.objects.new('cable', cu); S.collection.objects.link(o); o.parent = E
    # presupuesto
    pap, nt, b = mat('papel', Roughness=.9); polvo(nt, b, mix(nt, 'MIX', noise_col(nt, 6, 6, .4, .7, None), (.80, .77, .68), (.72, .66, .52))); ink = M('tinta', (.03, .035, .05), .9, False); lin = M('linea', (.28, .30, .33), .9, False); ver = M('verde', (.05, .17, .06), .8, False)
    P = bpy.data.objects.new('pres', None); S.collection.objects.link(P); P.location = (.16, -.13, .001); P.rotation_euler = (0, 0, math.radians(-9))
    for i in range(4):
        X, Y = 15, 20; vs = [((x / (X - 1) - .5) * .21, (y / (Y - 1) - .5) * .297, .0006 * i + (.0 if i < 3 else .016 * max(0, x / (X - 1) - .72) ** 1.6 * 8 * (max(0, .32 - y / (Y - 1)) / .32) ** 1.3)) for y in range(Y) for x in range(X)]
        o = mesh_obj('hoja', vs, [(y * X + x, y * X + x + 1, (y + 1) * X + x + 1, (y + 1) * X + x) for y in range(Y - 1) for x in range(X - 1)], pap); put(o, (0, 0, 0), (0, 0, [6, -4, 2, 0][i]), P)
    def bar(x, y, w, h, m): o = mesh_obj('l', [(x, y, .0024), (x + w, y, .0024), (x + w, y + h, .0024), (x, y + h, .0024)], [(0, 1, 2, 3)], m, False); o.parent = P
    bar(-.085, .118, .035, .012, ver); f = bpy.data.curves.new('tx', 'FONT'); f.body = 'PRESUPUESTO'; f.size = .021; f.materials.append(ink); o = bpy.data.objects.new('tx', f); S.collection.objects.link(o); put(o, (-.085, .088, .0025), (0, 0, 0), P)
    rng = random.Random(4)
    for i in range(4): bar(-.085, .070 - i * .0085, rng.uniform(.05, .1), .0022, lin)
    for i in range(8): y = .022 - i * .0125; bar(-.085, y, rng.uniform(.055, .1), .0024, lin); bar(.058, y, .024, .0024, lin); bar(-.085, y - .0045, .168, .0004, lin)
    # taza, bolígrafo, clip, carpetas, reloj
    cer = M('ceramica', (.55, .50, .42), .25, Coat_Weight=.4); t = put(cyl('taza', .038, .092, cer, .041), (.33, .20, .046)); put(cyl('cafe', .036, .002, M('cafe', (.03, .014, .006), .3)), (.33, .20, .0925)); bpy.ops.mesh.primitive_torus_add(major_radius=.024, minor_radius=.0055, location=(.376, .2, .047), rotation=(math.pi / 2, 0, 0)); a = bpy.context.object; a.data.materials.append(cer); a.data.shade_smooth()
    az = M('boli', (.02, .06, .22), .3); put(cyl('boli', .0045, .14, az, seg=20), (.31, -.10, .0052), (90, 0, 28)); put(cyl('punta', .001, .012, gri, .0045, 20), (.31 - math.sin(math.radians(-28)) * -.076 * -1, -.10 - .067, .0052), (90, 0, 28)).hide_render = True
    for i, c in enumerate([(.16, .20, .10), (.34, .22, .08), (.12, .14, .17)]): put(box('carp', (.24, .32, .016), M('carp%d' % i, c, .7), .003), (.60, .20, .0085 + i * .0165), (0, 0, rng.uniform(-7, 7)))
    # reloj de pared con agujas
    R = bpy.data.objects.new('reloj', None); S.collection.objects.link(R); put(R, (.05, 1.17, .92)); put(cyl('aro', .165, .035, M('aro', (.03, .03, .03), .4, False)), (0, 0, 0), (90, 0, 0), R); put(cyl('esf', .150, .037, M('esf', (.78, .76, .70), .5, False)), (0, -.001, 0), (90, 0, 0), R)
    H = []
    for k in range(12): a = k * math.pi / 6; put(box('h', (.006, .002, .022), ink, .0005), (math.sin(a) * .13, -.021, math.cos(a) * .13), (0, math.degrees(a), 0), R)
    for L, w in ((.075, .010), (.115, .006)): e = bpy.data.objects.new('ag', None); S.collection.objects.link(e); put(e, (0, -.023 - (L > .1) * .003, 0), (0, 0, 0), R); put(box('a', (w, .002, L), ink, .0005), (0, 0, L / 2 - .012), (0, 0, 0), e); H.append(e)
    # marco de ventana que recorta la luz
    fr = M('marco', (.3, .3, .3), .8, False); W = bpy.data.objects.new('vent', None); S.collection.objects.link(W); put(W, (-1.9, -.2, 1.0), (0, 0, 0))
    for y in (-3.2, 3.2): put(box('m', (.06, 5.0, 6), fr, .001), (0, y, 0), (0, 0, 0), W)
    put(box('m', (.06, 1.6, 3), fr, .001), (0, 0, 2.15), (0, 0, 0), W); put(box('m', (.06, 1.6, 3), fr, .001), (0, 0, -2.2), (0, 0, 0), W)
    for y in (0,): put(box('m', (.06, .05, 1.5), fr, .001), (0, y, 0), (0, 0, 0), W)
    put(box('m', (.06, 1.6, .05), fr, .001), (0, 0, .1), (0, 0, 0), W)
    w = S.world or bpy.data.worlds.new('w'); S.world = w
    if not w.node_tree: w.use_nodes = True
    bg = w.node_tree.nodes['Background']; l = bpy.data.lights.new('sol', 'SUN'); l.angle = .02; so = bpy.data.objects.new('sol', l); S.collection.objects.link(so)
    def estado(k, dia):
        """k 0..1: polvo acumulado; dia 0..1: posición del sol en el día (se repite)."""
        for v in V: v.outputs[0].default_value = .92 * k
        P_ = math.radians; az, el = P_(-38 + 62 * dia), P_(16 + 26 * math.sin(dia * math.pi)); d = Vector((-math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))); so.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        q = math.sin(max(min(dia, 1), 0) * math.pi); l.energy = 9 * min(1, q * 2.2); l.color = (1, .62 + .28 * q, .32 + .48 * q); bg.inputs[0].default_value = (.30 + .1 * q, .36 + .08 * q, .46, 1); bg.inputs[1].default_value = .16 + .34 * q
        H[1].rotation_euler[1] = dia * 9 * 2 * math.pi; H[0].rotation_euler[1] = dia * 9 * 2 * math.pi / 12 + 4
    return estado
