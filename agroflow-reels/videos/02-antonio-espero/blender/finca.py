"""La finca de almendros: suelo labrado, árboles, colinas, cortijo, riego y cielo físico."""
import bpy, math, random, numpy as np
from mathutils import Vector, Matrix, noise
from persona import mat, mix, bump
from reparto import mesh_obj, box
ON = {}   # nodos compartidos

def haze(nt, m, k=1.0):
    """Bruma por distancia: mezcla la superficie con el color del horizonte."""
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); sh = out.inputs[0].links[0].from_socket
    cd = nt.nodes.new('ShaderNodeCameraData'); mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = -.0022 * k; nt.links.new(cd.outputs['View Distance'], mt.inputs[0])
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; nt.links.new(mt.outputs[0], ex.inputs[0]); iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; nt.links.new(ex.outputs[0], iv.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.name = 'BRUMA'; ms = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(iv.outputs[0], ms.inputs[0]); nt.links.new(sh, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs[0]); ON.setdefault('haze', []).append(em)

def noise_col(nt, scale, detail, lo, hi, cols, coord='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; nt.links.new(tc.outputs[coord], n.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; nt.links.new(n.outputs['Fac'], r.inputs[0]); return r.outputs[0]

def ground_h(x, y):
    row = abs(((x + 3) % 6) - 3)     # 0 en la hilera... 3 en el centro de la calle
    a = noise.noise((x * .35, y * .12, 0)) * .10 + noise.noise((x * 1.3, y * .8, 3)) * .035
    side = abs(((x) % 6) - 3)        # 0 bajo los árboles
    a += .10 * math.exp(-(side / .7) ** 2)          # caballón
    k = min(max((abs(((x + 3) % 6) - 3) - .55) / .5, 0), 1)
    return a

def suelo():
    m, nt, b = mat('tierra', Roughness=.95, Specular_IOR_Level=.2)
    c = mix(nt, 'MIX', noise_col(nt, 1.1, 10, .35, .68, None), (.20, .085, .042), (.36, .19, .105)); c = mix(nt, 'MULTIPLY', noise_col(nt, 26, 6, .45, .7, None), c, (.62, .55, .5)); c = mix(nt, 'MIX', noise_col(nt, .5, 5, .55, .75, None), c, (.33, .25, .12)); nt.links.new(c, b.inputs['Base Color'])
    b2, n = bump(nt, b, 9, .9, .05, 12, 'Object'); b3, n3 = bump(nt, b, 60, .8, .012, 8, 'Object'); nt.links.new(b2.outputs[0], b3.inputs['Normal']); haze(nt, m)
    def patch(name, xs, ys, clods):
        X, Y = len(xs), len(ys); vs = []
        for y in ys:
            for x in xs:
                z = ground_h(x, y)
                if clods: z += max(0, noise.noise((x * 7, y * 7, 9))) ** 1.5 * .055 + noise.noise((x * 22, y * 22, 4)) * .008
                vs.append((x, y, z))
        return mesh_obj(name, vs, [(j * X + i, j * X + i + 1, (j + 1) * X + i + 1, (j + 1) * X + i) for j in range(Y - 1) for i in range(X - 1)], m)
    # rejilla con más detalle cerca del origen
    g = lambda a, n, p: [math.copysign(abs(t) ** p * a, t) for t in np.linspace(-1, 1, n)]
    return patch('suelo', g(260, 520, 3.2), g(260, 520, 3.2), True)

def almendro(seed, h=3.6):
    rng = random.Random(seed); V = []; F = []; L = []
    def tube(pts, rs, n):
        b0 = len(V)
        for i, (p, r) in enumerate(zip(pts, rs)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = d.orthogonal().normalized(); w = d.cross(u)
            for k in range(n):
                a = k / n * 2 * math.pi; rr = r * (1 + .16 * noise.noise((p.x * 9 + k, p.y * 9, p.z * 7 + seed))); V.append(p + (u * math.cos(a) + w * math.sin(a)) * rr)
        for i in range(len(pts) - 1):
            for k in range(n): F.append((b0 + i * n + k, b0 + i * n + (k + 1) % n, b0 + (i + 1) * n + (k + 1) % n, b0 + (i + 1) * n + k))
    def grow(p, d, ln, r, lvl):
        pts = [p]; rs = [r]; n = 6 if lvl < 2 else 4
        for i in range(n):
            d = (d + Vector((rng.gauss(0, .16), rng.gauss(0, .16), rng.gauss(.05, .10)))).normalized(); p = p + d * ln / n; pts.append(p); rs.append(r * (1 - .55 * (i + 1) / n))
            if lvl >= 2:
                for _ in range(5 if lvl == 2 else 9): L.append((p + Vector((rng.gauss(0, .07), rng.gauss(0, .07), rng.gauss(0, .07))), d))
        tube(pts, rs, 10 if lvl == 0 else 7 if lvl == 1 else 4)
        if lvl == 4: return
        k = [4, 4, 4, 3][lvl]
        for j in range(k):
            t = pts[-1] if lvl == 0 or j == 0 else pts[rng.randint(3 if lvl < 2 else 1, n)]
            az = (j + rng.random() * .6) / k * 2 * math.pi; sp = [.85, .75, .8, .9][lvl]
            o = d.orthogonal().normalized(); nd = (d + (Matrix.Rotation(az, 3, d) @ o) * sp).normalized(); grow(t, nd, ln * [.95, .72, .62, .6][lvl] * rng.uniform(.8, 1.15), r * [.62, .55, .5, .5][lvl], lvl + 1)
    grow(Vector((0, 0, -.1)), Vector((rng.gauss(0, .1), rng.gauss(0, .1), 1)), h * .30, .115, 0)
    me = mesh_obj(f'almendro{seed}', V, F, ON['corteza'])
    # hojas lanceoladas dobladas por el nervio
    LV = []; LF = []
    for p, d in L:
        for _ in range(3):
            a = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(-.35, .7))).normalized(); s = a.orthogonal().normalized(); s = Matrix.Rotation(rng.random() * 6.28, 3, a) @ s; n = a.cross(s); l = rng.uniform(.055, .095); w = l * .16; q = p + Vector((rng.gauss(0, .045), rng.gauss(0, .045), rng.gauss(0, .045))); i = len(LV)
            LV += [q, q + a * l * .5 + s * w + n * w * .5, q + a * l - n * l * .1, q + a * l * .5 - s * w + n * w * .5, q + a * l * .5]; LF += [(i, i + 1, i + 4), (i + 1, i + 2, i + 4), (i + 2, i + 3, i + 4), (i + 3, i, i + 4)]
    lv = mesh_obj(f'hojas{seed}', LV, LF, ON['hoja'], smooth=False); return me, lv, len(LF)

def mats():
    m, nt, b = mat('corteza', Roughness=.95); c = mix(nt, 'MIX', noise_col(nt, 9, 10, .35, .7, None), (.045, .032, .024), (.20, .155, .12)); nt.links.new(c, b.inputs['Base Color']); bump(nt, b, 28, 1, .03, 8, 'Object'); haze(nt, m); ON['corteza'] = m
    m, nt, b = mat('hoja', Roughness=.45, Specular_IOR_Level=.4); g = nt.nodes.new('ShaderNodeNewGeometry'); oi = nt.nodes.new('ShaderNodeObjectInfo')
    c = mix(nt, 'MIX', g.outputs['Random Per Island'], (.050, .095, .022), (.135, .185, .050)); y = nt.nodes.new('ShaderNodeValue'); y.outputs[0].default_value = 0; ON['otono'] = y
    # amarillean hoja a hoja según el valor OTOÑO
    r = nt.nodes.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = 7.13; nt.links.new(g.outputs['Random Per Island'], r.inputs[0]); fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(r.outputs[0], fr.inputs[0])
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; nt.links.new(fr.outputs[0], lt.inputs[0]); nt.links.new(y.outputs[0], lt.inputs[1])
    c = mix(nt, 'MIX', lt.outputs[0], c, (.50, .27, .035)); nt.links.new(c, b.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(mix(nt, 'MULTIPLY', 1.0, c, (1.7, 1.9, .8)), tr.inputs[0]); ms = nt.nodes.new('ShaderNodeMixShader'); ms.inputs[0].default_value = .38; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs[0]); haze(nt, m); ON['hoja'] = m
    m, nt, b = mat('hierba', Roughness=.7); g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(mix(nt, 'MIX', g.outputs['Random Per Island'], (.12, .17, .04), (.46, .36, .15)), b.inputs['Base Color']); haze(nt, m); ON['hierba'] = m
    m, nt, b = mat('piedra', Roughness=.9); nt.links.new(mix(nt, 'MIX', noise_col(nt, 5, 8, .4, .65, None), (.24, .17, .12), (.50, .42, .33)), b.inputs['Base Color']); bump(nt, b, 14, .8, .03, 8, 'Object'); ON['piedra'] = m

def inst(src, loc, rz, sc, col):
    o = bpy.data.objects.new(src.name, src.data); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (sc,) * 3; col.objects.link(o); return o

def finca(seed=3):
    mats(); rng = random.Random(seed); W = {}; sc = bpy.context.scene.collection
    arb = bpy.data.collections.new('arboles'); sc.children.link(arb); det = bpy.data.collections.new('detalle'); sc.children.link(det)
    W['suelo'] = suelo(); src = [almendro(s) for s in (11, 12, 13, 14)]
    for a, b, n in src: a.location.z = b.location.z = -50
    W['trees'] = []
    for ix in range(-9, 10):
        for iy in range(-20, 24):
            x = ix * 6 + 3 + rng.gauss(0, .12); y = iy * 5 + 2.4 + rng.gauss(0, .2)
            a, b, _ = rng.choice(src); r = rng.random() * 6.28; s = rng.uniform(.88, 1.12); l = (x, y, ground_h(x, y))
            W['trees'].append((ix, iy, inst(a, l, r, s, arb), inst(b, l, r, s, arb)))
    # matas de hierba y piedras cerca
    GV = []; GF = []
    for _ in range(26):
        a = rng.random() * 6.28; r = rng.random() * .05; l = rng.uniform(.06, .2); bx, by = math.cos(a) * r, math.sin(a) * r; d = Vector((math.cos(a), math.sin(a), 0)) * l * rng.uniform(.2, .7); s = Vector((-math.sin(a), math.cos(a), 0)) * .0022; i = len(GV); p = Vector((bx, by, -.01))
        GV += [p - s, p + s, p + d * .4 + Vector((0, 0, l * .65)) + s * .8, p + d * .4 + Vector((0, 0, l * .65)) - s * .8, p + d + Vector((0, 0, l * .9))]; GF += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4)]
    h = mesh_obj('mata', GV, GF, ON['hierba'], False); h.location.z = -50
    bm = []; import bmesh; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3, radius=1)
    for v in b.verts: v.co *= 1 + .35 * noise.noise(v.co * 1.3); v.co.z *= .6
    me = bpy.data.meshes.new('piedra'); b.to_mesh(me); me.materials.append(ON['piedra']); me.shade_smooth(); st = bpy.data.objects.new('piedra', me); sc.objects.link(st); st.location.z = -50
    for _ in range(5200):
        y = rng.triangular(-28, 34, 2); x = rng.uniform(-13, 13); side = abs((x % 6) - 3)
        if side > 1.5 and rng.random() < .86: continue
        inst(h, (x, y, ground_h(x, y)), rng.random() * 6.28, rng.uniform(.6, 1.7), det)
    for _ in range(2600):
        x, y = rng.uniform(-10, 10), rng.triangular(-22, 26, 1); inst(st, (x, y, ground_h(x, y) + .005), rng.random() * 6, rng.uniform(.008, .035) * (1 if rng.random() < .96 else 2.6), det)
    # goteros
    g, nt, b = mat('goma', Roughness=.5); b.inputs['Base Color'].default_value = (.015, .015, .016, 1)
    for ix in range(-2, 3):
        cu = bpy.data.curves.new('goteo', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009; cu.materials.append(g); q = cu.splines.new('POLY'); q.points.add(160); X = ix * 6 + 3
        for i, pt in enumerate(q.points): y = -40 + i * .6; x = X + .42 + noise.noise((y * .3, ix, 0)) * .12; pt.co = (x, y, ground_h(x, y) + .02, 1)
        det.objects.link(bpy.data.objects.new('goteo', cu))
    # colinas
    m, nt, b = mat('colina', Roughness=1); c = mix(nt, 'MIX', noise_col(nt, .03, 8, .4, .62, None), (.20, .15, .075), (.055, .075, .032)); nt.links.new(c, b.inputs['Base Color']); haze(nt, m, .55)
    vs = []; NA, NR = 260, 26
    for r in range(NR):
        R = 230 + r * 45
        for a in range(NA + 1):
            t = a / NA * 2 * math.pi; x, y = math.cos(t) * R, math.sin(t) * R; k = r / (NR - 1); vs.append((x, y, -4 + 120 * k ** 1.2 * (.45 + .75 * noise.fractal((x * .0022, y * .0022, 1), 1, 2, 5) + .3)))
    W['colinas'] = mesh_obj('colinas', vs, [(r * (NA + 1) + a, r * (NA + 1) + a + 1, (r + 1) * (NA + 1) + a + 1, (r + 1) * (NA + 1) + a) for r in range(NR - 1) for a in range(NA)], m)
    W['det'] = det; W['arb'] = arb; return W

def toma(loc=(0, 0)):
    """Tubería vieja de riego con válvula de volante."""
    m, nt, b = mat('hierro', Roughness=.8, Metallic=.5); c = mix(nt, 'MIX', noise_col(nt, 13, 10, .42, .60, None), (.11, .15, .13), (.24, .085, .03)); nt.links.new(c, b.inputs['Base Color']); bump(nt, b, 60, .8, .006, 8, 'Object')
    r, nr, br = mat('volante', Roughness=.55, Metallic=.2); nr.links.new(mix(nr, 'MIX', noise_col(nr, 30, 8, .5, .62, None), (.33, .028, .02), (.18, .07, .03)), br.inputs['Base Color'])
    import bmesh; O = []; E = bpy.data.objects.new('toma', None); bpy.context.scene.collection.objects.link(E); E.location = (*loc, ground_h(*loc))
    def cyl(p, q, rad, mt, seg=28):
        p, q = Vector(p), Vector(q); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=rad, radius2=rad, depth=(q - p).length); me = bpy.data.meshes.new('c'); bm.to_mesh(me); me.materials.append(mt); me.shade_smooth(); o = bpy.data.objects.new('c', me); bpy.context.scene.collection.objects.link(o)
        o.matrix_local = Matrix.Translation((p + q) / 2) @ (q - p).to_track_quat('Z', 'Y').to_matrix().to_4x4(); o.parent = E; bv = o.modifiers.new('b', 'BEVEL'); bv.width = .004; bv.limit_method = 'ANGLE'; O.append(o); return o
    cyl((0, 0, -.2), (0, 0, .80), .055, m); cyl((-.0, 0, .55), (.42, 0, .55), .05, m); cyl((.42, 0, .62), (.42, 0, -.2), .05, m)
    for a, c in (((0, 0, .78), (0, 0, .81)), ((0, 0, .815), (0, 0, .845)), ((.18, 0, .55), (.21, 0, .55)), ((0, 0, .2), (0, 0, .23))): cyl(a, c, .095, m)
    for k in range(6): cyl((.077 * math.cos(k * 1.047), .077 * math.sin(k * 1.047), .765), (.077 * math.cos(k * 1.047), .077 * math.sin(k * 1.047), .86), .009, m, 6)
    cyl((0, 0, .845), (0, 0, .97), .045, m); cyl((0, 0, .97), (0, 0, 1.03), .014, m)
    v = bpy.data.objects.new('vol', None); bpy.context.scene.collection.objects.link(v); v.parent = E; v.location = (0, 0, 1.03)
    bpy.ops.mesh.primitive_torus_add(major_radius=.115, minor_radius=.011, major_segments=48, minor_segments=12); t = bpy.context.object; t.data.materials.append(r); t.data.shade_smooth(); t.parent = v; O.append(t)
    for k in range(4): o = cyl((0, 0, 0), (.112 * math.cos(k * math.pi / 2), .112 * math.sin(k * math.pi / 2), 0), .008, r, 10); o.parent = v
    cyl((0, 0, -.015), (0, 0, .02), .022, r).parent = v
    return E, v, O

def cielo(elev, az, sun=1.0, strength=.12, dust=1.0, hz=(.75, .72, .68), hs=.55):
    """Cielo físico; az = grados, 0 = sol detrás de la cámara que mira a +Y (sol en -Y)."""
    S = bpy.context.scene; w = S.world or bpy.data.worlds.new('cielo'); S.world = w
    if not w.node_tree: w.use_nodes = True
    nt = w.node_tree; sk = nt.nodes.get('SKY'); bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    if not sk:
        sk = nt.nodes.new('ShaderNodeTexSky'); sk.name = 'SKY'; sk.sun_disc = False
        # nubes altas
        tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = .04; nt.links.new(sp.outputs[2], mx.inputs[0])
        cv = nt.nodes.new('ShaderNodeCombineXYZ')
        for i in (0, 1): d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; nt.links.new(sp.outputs[i], d.inputs[0]); ad = nt.nodes.new('ShaderNodeMath'); ad.inputs[1].default_value = .12; nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(ad.outputs[0], d.inputs[1]); nt.links.new(d.outputs[0], cv.inputs[i])
        mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'NUBE'; mp.inputs['Scale'].default_value = (.55, 1.0, 1); nt.links.new(cv.outputs[0], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 9; n.inputs['Distortion'].default_value = .4; nt.links.new(mp.outputs[0], n.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .53; r.inputs[2].default_value = .78; r.inputs[4].default_value = .75; nt.links.new(n.outputs['Fac'], r.inputs[0])
        cl = nt.nodes.new('ShaderNodeRGB'); cl.name = 'COLNUBE'; nt.links.new(mix(nt, 'MIX', r.outputs[0], sk.outputs[0], cl.outputs[0]), bg.inputs[0])
        l = bpy.data.lights.new('sol', 'SUN'); o = bpy.data.objects.new('sol', l); S.collection.objects.link(o); ON['sol'] = o
    sk.sun_elevation = math.radians(max(elev, .5)); sk.sun_rotation = math.radians(180 - az)
    for a, v in (('air_density', 1.0), ('aerosol_density', dust), ('dust_density', dust)):
        if hasattr(sk, a): setattr(sk, a, v)
    bg.inputs[1].default_value = strength
    o = ON['sol']; e = math.radians(elev); a = math.radians(az); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.angle = .012
    k = min(max(elev / 35, 0), 1) ** .6; o.data.color = (1, .50 + .42 * k, .22 + .62 * k); o.data.energy = sun * 4.2 * (.35 + .65 * k)
    nt.nodes['COLNUBE'].outputs[0].default_value = (hz[0] * 5, hz[1] * 5, hz[2] * 5, 1)
    for em in ON['haze']: em.inputs[0].default_value = (*hz, 1); em.inputs[1].default_value = hs
