"""El mundo 3D de «Presupuestos al viento»: materiales, terreno, olivos, cortijo, papeles y furgoneta."""
import math, os
import bpy, numpy as np
from mathutils import Vector, Matrix, noise
D = bpy.data
rng = np.random.default_rng(7)

# ------------------------------------------------------------------ utilidades
def coll(name):
    c = D.collections.get(name)
    if not c: c = D.collections.new(name); bpy.context.scene.collection.children.link(c)
    return c
def obj(name, data, c, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), parent=None):
    o = D.objects.new(name, data); coll(c).objects.link(o)
    o.location, o.rotation_euler, o.scale = loc, rot, sc
    if parent: o.parent = parent
    return o
def mesh(name, V, F, mat=None, smooth=False, uv=None, attr=None):
    m = D.meshes.new(name); m.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); m.update()
    if uv is not None:
        l = m.uv_layers.new(name="UV"); vi = np.empty(len(m.loops), int); m.loops.foreach_get("vertex_index", vi)
        l.data.foreach_set("uv", np.asarray(uv, float)[vi].ravel())
    if attr is not None:
        a = m.attributes.new("rnd", "FLOAT", "POINT"); a.data.foreach_set("value", np.asarray(attr, float))
    if smooth: m.polygons.foreach_set("use_smooth", [True] * len(m.polygons))
    if mat: m.materials.append(mat)
    return m
def box(x0, x1, y0, y1, z0, z1):
    V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def boxobj(name, dims, mat, c, bevel=0, parent=None, **k):
    o = obj(name, mesh(name, *box(*dims), mat), c, parent=parent, **k)
    if bevel: b = o.modifiers.new("b", "BEVEL"); b.width = bevel; b.segments = 3
    return o
class Bag:
    """acumula muchas piezas en una sola malla"""
    def __init__(s): s.V, s.F, s.A, s.n = [], [], [], 0
    def add(s, V, F, a=0.0):
        V = np.asarray(V, float); s.V.append(V); s.F += [tuple(i + s.n for i in f) for f in F]; s.A += [a] * len(V); s.n += len(V)
    def mesh(s, name, mat, smooth=False): return mesh(name, np.concatenate(s.V), s.F, mat, smooth, attr=s.A)
def tube(P, R, n=8):
    P = [Vector(p) for p in P]; V, F = [], []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); a = t.orthogonal().normalized(); b = t.cross(a)
        for k in range(n): q = k / n * math.tau; V.append(p + (a * math.cos(q) + b * math.sin(q)) * R[i])
    for i in range(len(P) - 1):
        for k in range(n): F.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    F.append(tuple(range(n))[::-1]); F.append(tuple(range(len(V) - n, len(V))))
    return V, F

# ------------------------------------------------------------------ materiales
def lin(h): return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))) + (1,)
HAZE = {}
class Mat:
    def __init__(s, name, haze=True):
        s.m = D.materials.new(name)
        if not s.m.node_tree: s.m.use_nodes = True
        s.t = s.m.node_tree; s.t.nodes.clear(); s.haze = haze
    def n(s, kind, inp=None, **props):
        x = s.t.nodes.new("ShaderNode" + kind)
        for k, v in props.items(): setattr(x, k, v)
        for k, v in (inp or {}).items():
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, x.inputs[k])
            else: x.inputs[k].default_value = v
        return x
    def math(s, op, a, b=0.0, clamp=False): return s.n("Math", {0: a, 1: b}, operation=op, use_clamp=clamp).outputs[0]
    def mix(s, f, a, b, mode="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=mode); I = [i for i in x.inputs if i.enabled]
        for sock, v in zip(I, (f, a, b)):
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
            else: sock.default_value = v
        return [o for o in x.outputs if o.enabled][0]
    def noise(s, scale, detail=4, vec=None, rough=.55):
        x = s.n("TexNoise", {"Scale": scale, "Detail": detail, "Roughness": rough})
        if vec: s.t.links.new(vec, x.inputs["Vector"])
        return x.outputs[0]
    def ramp(s, f, stops):
        x = s.n("ValToRGB", {0: f}); e = x.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for i, (p, c) in enumerate(stops): e[i].position = p; e[i].color = c if len(c) == 4 else (*c, 1)
        return x.outputs[0]
    def bump(s, h, strength=.4, dist=.05): return s.n("Bump", {"Height": h, "Strength": strength, "Distance": dist}).outputs[0]
    def out(s, sh):
        if s.haze:
            cam = s.n("CameraData").outputs["View Distance"]
            dens = s.n("Value"); col = s.n("RGB"); HAZE[s.m.name] = (dens, col)
            f = s.math("SUBTRACT", 1.0, s.math("EXPONENT", s.math("MULTIPLY", s.math("MULTIPLY", cam, dens.outputs[0]), -1.0)))
            f = s.math("MULTIPLY", f, s.n("LightPath").outputs["Is Camera Ray"])
            e = s.n("Emission", {"Color": col.outputs[0]}).outputs[0]
            x = s.n("MixShader", {0: f}); s.t.links.new(sh, x.inputs[1]); s.t.links.new(e, x.inputs[2]); sh = x.outputs[0]
        s.t.links.new(sh, s.n("OutputMaterial").inputs[0]); return s.m
    def bsdf(s, col, rough=.85, normal=None, **k):
        i = {"Base Color": col, "Roughness": rough, **k}
        if normal: i["Normal"] = normal
        return s.n("BsdfPrincipled", i).outputs[0]
def set_haze(density, hexcol, gain=1.0):
    c = lin(hexcol)
    for d, col in HAZE.values(): d.outputs[0].default_value = density; col.outputs[0].default_value = tuple(x * gain for x in c[:3]) + (1,)

M, EMIT = {}, {}
def simple(name, hexcol, rough=.8, var=.25, scale=6, bump=.25, **k):
    m = Mat(name); c = lin(hexcol); g = m.n("NewGeometry").outputs["Position"]
    n = m.noise(scale, 5, g)
    col = m.mix(n, tuple(x * (1 - var) for x in c[:3]) + (1,), tuple(min(1, x * (1 + var)) for x in c[:3]) + (1,))
    M[name] = m.out(m.bsdf(col, rough, m.bump(n, bump, .03), **k)); return M[name]
def emissive(name, hexcol, strength):
    m = Mat(name); e = m.n("Emission", {"Color": lin(hexcol), "Strength": strength}); EMIT[name] = e.inputs["Strength"]; M[name] = m.out(e.outputs[0]); return M[name]

def materials(tex):
    # cal: blanco roto con manchas de humedad en la base
    m = Mat("cal"); p = m.n("NewGeometry").outputs["Position"]; z = m.n("SeparateXYZ", {0: p}).outputs[2]
    n = m.noise(1.3, 8, p, .65); fine = m.noise(14, 6, p, .6)
    col = m.mix(n, lin("#D8CCB6"), lin("#F8F2E4"))
    damp = m.ramp(m.math("ADD", m.math("MULTIPLY", z, .5), m.math("MULTIPLY", n, .9)), [(.35, (1, 1, 1, 1)), (.85, (0, 0, 0, 1))])
    col = m.mix(m.math("MULTIPLY", damp, .75), col, lin("#A58A68"))
    M["cal"] = m.out(m.bsdf(col, .9, m.bump(m.math("ADD", fine, m.math("MULTIPLY", n, 2.0)), .45, .04)))
    m = Mat("teja"); r = m.n("Attribute", attribute_name="rnd").outputs["Fac"]; n = m.noise(5, 6, m.n("NewGeometry").outputs["Position"])
    col = m.ramp(r, [(0, lin("#8C452C")), (.4, lin("#B9643E")), (.75, lin("#CC8258")), (1, lin("#C9A27A"))])
    M["teja"] = m.out(m.bsdf(m.mix(m.ramp(n, [(.45, (0, 0, 0, 1)), (.75, (.8, .8, .8, 1))]), col, lin("#6B5B40")), .85, m.bump(n, .4, .02)))
    simple("madera", "#6B4428", .65, .35, 9); simple("verde", "#33614F", .55, .22, 7); simple("barro", "#A9573A", .8)
    simple("corteza", "#6E5F50", .95, .45, 12, .9); simple("piedra", "#A89478", .95, .3, 5, .7)
    simple("chapa", "#D9DAD6", .3, .06, 2, .03); simple("goma", "#17171A", .8, .1); simple("cristal", "#1A2430", .08, .05, 2, 0)
    simple("negro", "#2A2622", .7); simple("cipres", "#2F4428", .8, .4, 3)
    # hojas de olivo: haz verde, envés plateado, algo translúcidas
    def leaf(name, front, back, tr=.3):
        m = Mat(name); r = m.n("Attribute", attribute_name="rnd").outputs["Fac"]; bf = m.n("NewGeometry").outputs["Backfacing"]
        oi = m.n("ObjectInfo").outputs["Random"]
        a = m.mix(r, lin(front[0]), lin(front[1])); col = m.mix(m.math("MULTIPLY", bf, .75), a, lin(back))
        col = m.mix(m.math("MULTIPLY", oi, .35), col, lin(front[2]))
        d = m.bsdf(col, .5); t = m.n("BsdfTranslucent", {"Color": m.mix(.5, col, lin("#C6CF5C"))}).outputs[0]
        x = m.n("MixShader", {0: tr}); m.t.links.new(d, x.inputs[1]); m.t.links.new(t, x.inputs[2]); M[name] = m.out(x.outputs[0])
    leaf("hoja", ("#4B5E2E", "#8A9A5C", "#77803F"), "#B9C3A2"); leaf("hierba", ("#7E7A3C", "#C9AE66", "#8F9A48"), "#C9B070", .4)
    leaf("flor", ("#C21F63", "#E85A97", "#D13A5A"), "#F08AB6", .45); leaf("geranio", ("#C9202E", "#EA4A44", "#B8172C"), "#E8605A", .35)
    # suelo: tierra calma ocre, surcos entre hileras, pasto seco
    m = Mat("suelo"); p = m.n("NewGeometry").outputs["Position"]; big = m.noise(.05, 5, p); mid = m.noise(.7, 7, p, .65); fine = m.noise(9, 6, p, .7)
    earth = m.mix(mid, lin("#6F4A2D"), lin("#C2935C")); grass = m.mix(fine, lin("#6F7434"), lin("#B4A052"))
    g = m.ramp(m.math("ADD", m.math("MULTIPLY", big, .75), m.math("MULTIPLY", mid, .4)), [(.5, (0, 0, 0, 1)), (.68, (.85, .85, .85, 1))])
    col = m.mix(g, earth, grass)
    rd = m.n("Attribute", attribute_name="rnd").outputs["Fac"]; col = m.mix(rd, col, m.mix(mid, lin("#A98659"), lin("#DDBE8C")))
    M["suelo"] = m.out(m.bsdf(col, .97, m.bump(m.math("ADD", m.math("MULTIPLY", mid, 1.6), fine), .7, .12)))
    m = Mat("sierra"); p = m.n("NewGeometry").outputs["Position"]; n = m.noise(.012, 9, p, .65)
    M["sierra"] = m.out(m.bsdf(m.mix(n, lin("#4F5A40"), lin("#A08B66")), 1))
    # papel: impreso por las dos caras (el dorso, tenue); «frío» lo apaga por la noche
    m = Mat("papel"); im = m.n("TexImage"); im.image = D.images.load(tex); bf = m.n("NewGeometry").outputs["Backfacing"]
    col = m.mix(m.math("MULTIPLY", bf, .85), im.outputs[0], lin("#FAF3E0"))
    oi = m.n("ObjectInfo"); cold = oi.outputs["Color"]; col = m.mix(1.0, col, cold, "MULTIPLY")
    d = m.bsdf(col, .75, **{"Emission Color": col, "Emission Strength": oi.outputs["Alpha"]}); t = m.n("BsdfTranslucent", {"Color": col}).outputs[0]
    x = m.n("MixShader", {0: .35}); m.t.links.new(d, x.inputs[1]); m.t.links.new(t, x.inputs[2]); M["papel"] = m.out(x.outputs[0])
    emissive("lampara", "#FFB45A", 0); emissive("piloto", "#FF2A18", 14); emissive("luna", "#F4EFDC", 5); emissive("faro", "#FFE6B8", 30)
    for i in range(3): emissive(f"casa{i}", "#FFB050", 0)

# ------------------------------------------------------------------ terreno
def road(y): return 34 + 7 * np.sin(np.asarray(y) / 38.0) 
def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    h = 2.6 * np.sin(x / 43 + 1) * np.sin(y / 57 + .4) + 1.1 * np.sin(x / 19 + y / 31) + 3.5 * (np.clip((y - 190) / 200, 0, 1)) ** 2 * 6
    near = np.exp(-((x / 17) ** 2 + ((y + 2) / 20) ** 2) ** 1.5); h = h * (1 - near)
    r = np.exp(-((x - road(y)) / 5.0) ** 4)
    return h * (1 - .25 * r) - .12 * r
def grid(x, y, mat, name, c, rough=0):
    X, Y = np.meshgrid(x, y); Z = height(X, Y)
    if rough:
        N = np.array([noise.fractal(Vector((a * 2.2, b * 2.2, 0)), .9, 2.1, 5) for a, b in zip(X.ravel(), Y.ravel())]).reshape(X.shape); Z = Z + rough * N + .035
    nx = len(x); ny = len(y); i = np.arange((nx - 1) * (ny - 1)); r, q = i // (nx - 1), i % (nx - 1); a = r * nx + q
    rd = np.clip(1.25 - np.abs(X - road(Y)) / 2.6, 0, 1); rd *= .75 + .25 * np.cos((X - road(Y)) * 3.6)
    me = mesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([a, a + 1, a + nx + 1, a + nx], 1), mat, True, attr=rd.ravel())
    return obj(name, me, c)
def terrain():
    grid(np.linspace(-260, 260, 261), np.linspace(-70, 420, 246), M["suelo"], "terreno", "mundo")
    for k, (y0, amp, seed) in enumerate(((900, 120, 3.1), (1700, 260, 9.7), (2800, 430, 21.3))):
        x = np.linspace(-2600, 2600, 260); V = []; rows = 14
        for j in range(rows):
            for a in x:
                u = j / (rows - 1); r = .5 + .5 * noise.fractal(Vector((a / 620 + seed, seed, 0)), 1, 2, 6) + .12 * noise.fractal(Vector((a / 130, u * 2 + seed, 1)), 1, 2, 5)
                V.append((a, y0 + (u - .5) * 500, -20 + amp * max(0, r) * math.sin(u * math.pi) ** .8))
        F = [(j * 260 + i, j * 260 + i + 1, (j + 1) * 260 + i + 1, (j + 1) * 260 + i) for j in range(rows - 1) for i in range(259)]
        obj(f"sierra{k}", mesh(f"sierra{k}", V, F, M["sierra"], True), "mundo")
    obj("llano", mesh("llano", [(-4000, 400, 14), (4000, 400, 14), (4000, 4000, -10), (-4000, 4000, -10)], [(0, 1, 2, 3)], M["sierra"]), "mundo")

def leafcards(P, Dn, L, W, r=rng):
    """tarjetas de hoja: posiciones P, direcciones Dn"""
    n = len(P); Dn = Dn / np.linalg.norm(Dn, axis=1, keepdims=True); s = np.cross(Dn, r.normal(size=(n, 3))); s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
    L = L * r.uniform(.7, 1.3, (n, 1)); m = P + Dn * L * .5
    V = np.stack([P, m + s * W, P + Dn * L, m - s * W], 1).reshape(-1, 3); F = np.arange(4 * n).reshape(-1, 4)
    return V, F, np.repeat(r.random(n), 4)
def olive(seed, dens=1.0):
    r = np.random.default_rng(seed); b = Bag(); tips = []
    def limb(p, d, L, R, lvl):
        P, d = [Vector(p)], Vector(d).normalized()
        for i in range(5): d = (d + Vector(r.normal(0, .24, 3)) + Vector((0, 0, .06))).normalized(); P.append(P[-1] + d * L / 5)
        b.add(*tube(P, [R * (1 - .5 * i / 5) * (1 + .18 * r.normal()) for i in range(6)], 9 if lvl == 0 else 6))
        if lvl == 2: tips.append(P[-1]); tips.append(P[3]); return
        for k in range(3 if lvl == 0 else 4):
            a = k / (3 if lvl == 0 else 4) * math.tau + r.uniform(-.4, .4); limb(P[-1] if k % 2 == 0 or lvl == 0 else P[3], (math.cos(a), math.sin(a), r.uniform(.45, 1.1)), L * (.95 if lvl == 0 else .62), R * .5, lvl + 1)
    limb((0, 0, -.15), (r.normal(0, .25), r.normal(0, .25), 1), 1.25, .3, 0)
    trunk = b.mesh(f"tronco{seed}", M["corteza"], True)
    P, Q = [], []
    for t in tips:
        k = int(330 * dens); c = np.array(t); o = r.normal(size=(k, 3)); o /= np.linalg.norm(o, axis=1, keepdims=True); rad = .75 * r.uniform(.25, 1, (k, 1)) ** .6
        P.append(c + o * rad * (1, 1, .72)); Q.append(o + r.normal(0, .55, (k, 3)) + (0, 0, -.15))
    V, F, a = leafcards(np.concatenate(P), np.concatenate(Q), .17 / dens ** .4, .021 / dens ** .5, r)
    leaves = mesh(f"copa{seed}", V, F, M["hoja"], attr=a)
    return trunk, leaves
def tuft(seed, n=70, h=.42, mat="hierba"):
    r = np.random.default_rng(seed); P = np.c_[r.normal(0, .13, (n, 2)), np.zeros(n)]; Dn = np.c_[P[:, :2] * 2.2 + r.normal(0, .22, (n, 2)), np.ones(n)]
    V, F, a = leafcards(P, Dn, h, .009, r); return mesh(f"mata{seed}", V, F, M[mat], attr=a)
HOUSES = [(-9.5, 124, .15), (2.0, 146, -.05), (11.5, 118, -.25)]
def grove(y1=330):
    T = [olive(s) for s in (11, 12, 13, 14)]; far = [olive(s, .28) for s in (21, 22)]; n = 0
    for iy, y in enumerate(np.arange(-46, y1, 7.0)):
        for x in np.arange(-150, 151, 7.0):
            X, Y = x + rng.normal(0, .45), y + rng.normal(0, .45); q = rng.random(4)
            if abs(X) > 45 + abs(Y) * .55: continue
            if (abs(X) < 14 and -40 < Y < 12) or abs(X - float(road(Y))) < 4.6: continue
            if any(math.hypot(X - h[0], Y - h[1] + 3) < 9.5 for h in HOUSES): continue
            tr, lv = (T[int(q[0] * 4)] if Y < 75 else far[int(q[0] * 2)]); s = .92 + q[1] * .42; z = float(height(X, Y))
            for m in (tr, lv): obj("olivo", m, "olivar", (X, Y, z), (0, 0, q[2] * 6.28), (s, s, s * (.92 + q[3] * .2)))
            n += 1
    print("olivos", n)
    return T
def scatter(name, cx, cy, rx, ry, n, meshes, c, smin=.6, smax=1.3, avoid=None):
    for i in range(n):
        x, y = cx + rng.uniform(-rx, rx), cy + rng.uniform(-ry, ry)
        if avoid and avoid(x, y): continue
        s = rng.uniform(smin, smax); obj(name, meshes[i % len(meshes)], c, (x, y, float(height(x, y))), (0, 0, rng.uniform(0, 6.28)), (s, s, s * rng.uniform(.7, 1.2)))
def stones():
    out = []
    for s in range(3):
        me = D.meshes.new(f"piedra{s}"); import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.09)
        for v in bm.verts: v.co *= 1 + .5 * noise.noise(v.co * 14 + Vector((s * 5, 0, 0))); v.co.z *= .6
        bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(M["piedra"]); out.append(me)
    return out

# ------------------------------------------------------------------ casas
def roof(name, w, d, z, rise, c, parent, over=.35):
    b = Bag(); sl = math.hypot(d / 2 + over, rise * (1 + 2 * over / d)); ang = math.atan2(rise, d / 2); stepx, stepl = .235, .4
    K = 7; q = [i / (K - 1) * math.pi for i in range(K)]
    for side in (-1, 1):
        for i in range(int((w + 2 * over) / stepx) + 1):
            for j in range(int(sl / stepl) + 1):
                for up in (1, 0):   # cobija y canal
                    x = -w / 2 - over + (i + (0 if up else .5)) * stepx; l0 = j * stepl - .05; l1 = l0 + .47; V = []
                    jx, jr = rng.normal(0, .008), rng.normal(0, .008)
                    for l, r_ in ((l0, .118), (l1, .098)):
                        for a in q:
                            h = math.sin(a) * r_ * (1 if up else -1) + (.075 if up else .1) + (.02 if l == l0 else 0) + jr; ox = math.cos(a) * r_
                            y = (d / 2 + over) - l * math.cos(ang); zz = z - over * rise / (d / 2) + l * math.sin(ang)
                            V.append((x + ox + jx, side * (y + h * math.sin(ang)), zz + h * math.cos(ang)))
                    b.add(V, [(a, a + 1, a + 1 + K, a + K) for a in range(K - 1)], float(np.clip(rng.normal(.45, .25), 0, 1)))
    ridge = z + rise
    for i in range(int((w + 2 * over) / .42) + 1):
        x = -w / 2 - over + i * .42; V = [(x + dx, math.cos(a) * r_, ridge + .07 + math.sin(a) * r_) for dx, r_ in ((0, .17), (.47, .15)) for a in q]
        b.add(V, [(a, a + 1, a + 1 + K, a + K) for a in range(K - 1)], rng.random())
    obj(name + "_tejas", b.mesh(name + "_tejas", M["teja"], True), c, parent=parent)
    # hastiales
    V = []; F = []
    for sx in (-1, 1):
        k = len(V); V += [(sx * (w / 2 - .01), -d / 2, z), (sx * (w / 2 - .01), d / 2, z), (sx * (w / 2 - .01), 0, z + rise - .02)]; F.append((k, k + 1, k + 2))
    V += [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, 0, z + rise - .03), (-w / 2, 0, z + rise - .03), (-w / 2, d / 2, z), (w / 2, d / 2, z)]
    F += [(6, 7, 8, 9), (10, 11, 8, 9)]
    obj(name + "_hastial", mesh(name + "_hastial", V, F, M["cal"]), c, parent=parent)
def walls(name, w, d, h, holes, c, parent):
    """muro con huecos reales; holes: (x, z, ancho, alto, arco, fondo) en la fachada -Y"""
    o = boxobj(name, (-w / 2, w / 2, -d / 2, d / 2, -1, h), M["cal"], c, parent=parent)
    for i, (x, z, ww, hh, arch, dep) in enumerate(holes):
        P = [(x - ww / 2, z), (x + ww / 2, z)]
        P += [(x + ww / 2 * math.cos(a), z + hh + ww / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)] if arch else [(x + ww / 2, z + hh), (x - ww / 2, z + hh)]
        n = len(P); V = [(a, -d / 2 - .3, b) for a, b in P] + [(a, -d / 2 + dep, b) for a, b in P]
        F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]
        cut = obj(f"{name}_hueco{i}", mesh("cut", V, F), "cortes", parent=parent); cut.hide_render = True; cut.hide_viewport = False; cut.display_type = "WIRE"
        b = o.modifiers.new(f"h{i}", "BOOLEAN"); b.object = cut; b.operation = "DIFFERENCE"; b.solver = "EXACT"
    bv = o.modifiers.new("bisel", "BEVEL"); bv.width = .05; bv.segments = 3; bv.angle_limit = .6
    return o
def shutter(name, x, z, w, h, side, c, parent):
    """hoja con bisagra; el origen es la bisagra"""
    b = Bag(); s = side
    for (a0, a1, z0, z1) in ((0, .07, 0, h), (w - .07, w, 0, h), (0, w, 0, .08), (0, w, h - .08, h), (0, w, h / 2 - .04, h / 2 + .04)):
        xs = sorted((s * a0, s * a1)); b.add(*box(xs[0], xs[1], -.05, 0, z0, z1))
    for k in range(int(h / .075)):
        zz = .08 + k * .075
        if zz < h - .1: xs = sorted((s * .06, s * (w - .06))); V, F = box(xs[0], xs[1], -.035, -.02, zz, zz + .06); V = [(p[0], p[1] - (.02 if p[2] == zz else 0), p[2]) for p in V]; b.add(V, F)
    return obj(name, b.mesh(name, M["verde"]), c, (x, 0, z), parent=parent)
def pot(x, y, z, c, parent, s=1.0, flower="geranio", seed=0):
    n = 16; V = []; prof = ((.1, 0), (.15, .24), (.17, .24), (.17, .29), (.14, .29), (.13, .22))
    for r, h in prof: V += [(r * math.cos(k / n * math.tau), r * math.sin(k / n * math.tau), h) for k in range(n)]
    F = [(j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(prof) - 1) for k in range(n)] + [tuple(range(len(V) - n, len(V)))]
    obj("maceta", mesh("maceta", V, F, M["barro"], True), c, (x, y, z), sc=(s,) * 3, parent=parent)
    r = np.random.default_rng(seed)
    for mat, k, R, zc, L, W in (("hoja", 260, .2, .42, .1, .035), (flower, 170, .22, .52, .06, .028)):
        o = r.normal(size=(k, 3)); o /= np.linalg.norm(o, axis=1, keepdims=True); P = o * R * r.uniform(.5, 1, (k, 1)) * (1, 1, .75) + (0, 0, zc)
        Vv, Ff, a = leafcards(P, o + r.normal(0, .5, (k, 3)), L, W, r); obj("planta", mesh("planta", Vv, Ff, M[mat], attr=a), c, (x, y, z), sc=(s,) * 3, parent=parent)
WIN = Vector((1.75, -3.0, 3.35)); WW, WH = 1.15, 1.45
def cortijo():
    c = "cortijo"; e = obj("cortijo", None, c); w, d, h = 9.0, 6.0, 5.3
    walls("muro", w, d, h, [(WIN.x, WIN.z, WW, WH, False, 1.6), (-1.7, 3.35, .95, 1.25, False, .35), (-1.6, .05, 1.35, 1.75, True, .32), (2.3, 1.0, .85, 1.05, False, .3)], c, e)
    roof("tejado", w, d, h, 1.75, c, e)
    # interior cálido de la ventana principal
    obj("interior", mesh("interior", [(WIN.x - .56, -1.45, WIN.z), (WIN.x + .56, -1.45, WIN.z), (WIN.x + .56, -1.45, WIN.z + WH), (WIN.x - .56, -1.45, WIN.z + WH)], [(0, 1, 2, 3)], M["lampara"]), c, parent=e)
    li = D.lights.new("luz_int", "POINT"); li.color = (1, .62, .28); li.shadow_soft_size = .25; obj("luz_int", li, c, (WIN.x, -2.5, WIN.z + .9), parent=e)
    S = {}
    for nm, x, z, ww, hh in (("P", WIN.x, WIN.z, WW, WH), ("Q", -1.7, 3.35, .95, 1.25), ("R", 2.3, 1.0, .85, 1.05)):
        for sd in (1, -1):
            o = shutter(f"hoja_{nm}{sd}", x - sd * ww / 2, z, ww / 2, hh, sd, c, e); o.location.y = -3.02; S[nm, sd] = o
            o.rotation_euler.z = -sd * (2.9 if nm != "P" else .0)
        boxobj("alfeizar", (x - ww / 2 - .12, x + ww / 2 + .12, -3.24, -2.55, z - .09, z + .018), M["barro"], c, .02, e)
        if nm != "P": boxobj("fondo", (x - ww / 2, x + ww / 2, -2.72, -2.70, z, z + hh), M["cristal"], c, parent=e); boxobj("cruz", (x - .025, x + .025, -2.76, -2.7, z, z + hh), M["madera"], c, parent=e); boxobj("cruz2", (x - ww / 2, x + ww / 2, -2.76, -2.7, z + hh * .55, z + hh * .55 + .05), M["madera"], c, parent=e)
    # puerta de cuarterones
    b = Bag()
    for i in range(6): x0 = -1.6 - .67 + i * .225; b.add(*box(x0, x0 + .215, -2.74, -2.68, 0, 2.5), i / 6)
    for z in (.5, 1.5, 2.05): b.add(*box(-2.27, -.93, -2.78, -2.7, z, z + .1))
    obj("puerta", b.mesh("puerta", M["madera"]), c, parent=e); boxobj("umbral", (-2.5, -.7, -3.5, -2.8, -.2, .1), M["piedra"], c, .03, e)
    # anejo, chimenea
    a = obj("anejo", None, c, (-6.9, .5, 0), parent=e); walls("muro_a", 5, 4.6, 2.9, [(.3, 0.05, 1.7, 1.9, False, .3)], c, a); roof("tejado_a", 5, 4.6, 2.9, 1.15, c, a)
    boxobj("porton", (-.55, 1.15, -2.04, -1.98, 0, 1.95), M["verde"], c, parent=a)
    boxobj("chimenea", (2.6, 3.4, .6, 1.4, 5.5, 8.0), M["cal"], c, .04, e); boxobj("chimenea2", (2.5, 3.5, .5, 1.5, 8.0, 8.12), M["barro"], c, .02, e)
    # buganvilla trepando junto a la puerta
    r = np.random.default_rng(5); P = []; Q = []
    st = [Vector((-3.5, -3.15, 0)), Vector((-3.4, -3.12, 1.2)), Vector((-3.55, -3.12, 2.4)), Vector((-3.1, -3.15, 3.2)), Vector((-2.4, -3.2, 3.0))]
    obj("tallo", mesh("tallo", *tube(st, [.06, .05, .045, .035, .02]), M["corteza"], True), c, parent=e)
    for i in range(34):
        t = r.uniform(.25, 1); k = min(3, int(t * 4)); p = st[k].lerp(st[k + 1], t * 4 - k); k = 190; o = r.normal(size=(k, 3)); o /= np.linalg.norm(o, axis=1, keepdims=True); o[:, 1] = -abs(o[:, 1])
        P.append(np.array(p) + r.normal(0, .26, 3) * (1, .15, 1) + o * r.uniform(.1, .36, (k, 1)) * (1, .7, 1)); Q.append(o + r.normal(0, .5, (k, 3)))
    P, Q = np.concatenate(P), np.concatenate(Q); s = r.random(len(P)) < .62
    for mk, m, L, W in ((s, "flor", .085, .035), (~s, "hoja", .1, .035)): V, F, at = leafcards(P[mk], Q[mk], L, W, r); obj("buganvilla", mesh("buga", V, F, M[m], attr=at), c, parent=e)
    for i, (x, y, s) in enumerate(((-.55, -3.45, 1.35), (.05, -3.4, 1.0), (3.6, -3.5, 1.5), (4.1, -3.35, 1.1))): pot(x, y, 0, c, e, s, "geranio" if i % 2 else "flor", i)
    pot(WIN.x + .42, -3.1, WIN.z, c, e, .62, "geranio", 9)
    # cipreses
    for i, (x, y, H) in enumerate(((6.6, 2.5, 9.5), (8.2, 3.6, 8), (-10.8, 3.4, 8.6))):
        k = 15000; t = r.random(k) ** .8; a = r.uniform(0, 6.283, k); R = 1.0 * np.sin(np.clip(t * .93 + .07, 0, 1) * math.pi) ** .55 * (1 - t * .45) * r.uniform(.7, 1.05, k)
        P = np.c_[R * np.cos(a), R * np.sin(a), .3 + t * H]; Q = np.c_[np.cos(a) * .4, np.sin(a) * .4, np.ones(k)] + r.normal(0, .25, (k, 3))
        V, F, at = leafcards(P, Q, .3, .04, r); obj("cipres", mesh("cipres", V, F, M["cipres"], attr=at), c, (x, y, 0)); obj("cipres_t", mesh("ct", *tube([(0, 0, -.2), (0, 0, H * .9)], [.18, .03]), M["corteza"]), c, (x, y, 0))
    return e, S, li
def fincas():
    L = []
    for i, (x, y, rz) in enumerate(HOUSES):
        c = "fincas"; e = obj(f"finca{i}", None, c, (x, y, float(height(x, y)) - .1), (0, 0, rz)); w, h = (7.5, 6.5, 8)[i], (3.4, 3.2, 3.6)[i]
        walls(f"fm{i}", w, 5, h, [(-1.7, 1, 1.2, 1.3, False, .35), (1.9, 1, 1.2, 1.3, False, .35), (0, 0, 1.2, 1.9, False, .35)], c, e); roof(f"ft{i}", w, 5, h, 1.5, c, e)
        for wx in (-1.7, 1.9): boxobj("fv", (wx - .6, wx + .6, -2.2, -2.18, 1, 2.3), M[f"casa{i}"], c, parent=e); boxobj("fx", (wx - .03, wx + .03, -2.24, -2.18, 1, 2.3), M["madera"], c, parent=e)
        boxobj("fp", (-.6, .6, -2.2, -2.18, 0, 1.9), M["madera"], c, parent=e); boxobj("fch", (w / 2 - 1.6, w / 2 - 1, .4, 1, h, h + 2.3), M["cal"], c, parent=e)
        li = D.lights.new(f"fl{i}", "POINT"); li.color = (1, .6, .25); li.energy = 0; li.shadow_soft_size = .4; obj(f"fl{i}", li, c, (0, -4.2, 2.2), parent=e); L.append(li)
    return L

# ------------------------------------------------------------------ papel: hoja que se pliega en avión
PH = .62; PW = PH * .72
def paper_mesh(bend, seed):
    nu, nv = 25, 17; r = np.random.default_rng(seed); ph = r.uniform(0, 6.28, 3); U, S = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv)); u, v = U.ravel(), S.ravel()
    z = bend * (.10 * u ** 2 + .05 * np.sin(v * 2.4 + ph[0]) + .03 * u * v + .012 * np.sin(u * 5 + v * 3 + ph[1]))
    flat = np.c_[u * PW / 2, v * PH / 2, z]
    F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
    m = mesh("papel", flat, F, M["papel"], False, uv=np.c_[u * .5 + .5, v * .5 + .5]); m.polygons.foreach_set("use_smooth", [bend > 0] * len(m.polygons)); return m, u, v
def paper(name, c, bend=1.0, seed=0, fold=False):
    m, u, v = paper_mesh(bend, seed); o = obj(name, m, c); o.rotation_mode = "QUATERNION"; o.shape_key_add(name="Basis")
    if fold:
        # avión: la quilla (|u|<.28) baja; el resto son las alas; el ancho se cierra hacia el morro (+y)
        a = np.abs(u); s = np.sign(u); t = (v + 1) / 2; k = .28
        half = np.where(a < k, 0, (a - k) / (1 - k)); span = PW * .62 * (1 - t) ** .9 + .004
        keel = np.where(a < k, a / k, 1.0); depth = .10 * (1 - t * .75)
        P = np.c_[s * (half * span + .03 * keel), (v * .62) * PH, -depth * (1 - keel) + half * span * .16]
        sk = o.shape_key_add(name="avion"); sk.data.foreach_set("co", P.ravel())
        # paso intermedio: las esquinas delanteras se doblan hacia el centro
        lim = np.clip(1.05 - np.clip(v, 0, 1) * 1.0, .02, 1); fo = np.where(a > lim, 2 * lim - a, a); up = np.where(a > lim, .02 + .02 * (a - lim), 0)
        sk2 = o.shape_key_add(name="esquinas"); sk2.data.foreach_set("co", np.c_[s * np.maximum(fo, 0) * PW / 2, v * PH / 2, up].ravel())
    return o

# ------------------------------------------------------------------ furgoneta
def van():
    c = "furgon"; e = obj("furgon", None, c); e.rotation_mode = "XYZ"
    # perfil lateral (y hacia delante, z arriba) extruido, con las paredes algo inclinadas
    prof = [(-2.4, .45), (-2.42, 1.2), (-2.3, 2.15), (-2.1, 2.3), (.9, 2.3), (1.25, 2.15), (1.85, 1.35), (2.6, 1.12), (2.7, .8), (2.68, .45)]
    n = len(prof); V = [(sx * (.98 - .1 * max(0, z - 1.1)), y, z) for sx in (-1, 1) for y, z in prof]; F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]
    b = obj("caja", mesh("caja", V, F, M["chapa"]), c, parent=e); bv = b.modifiers.new("b", "BEVEL"); bv.width = .09; bv.segments = 4; bv.angle_limit = .5
    P = lambda nm, d, m, be=.01: boxobj(nm, d, M[m], c, be, e)
    for s in (-1, 1):
        x = sorted((s * .1, s * .74)); P("luneta", (x[0], x[1], -2.40, -2.33, 1.35, 1.95), "cristal", .03)
        x = sorted((s * .82, s * .96)); P("piloto", (x[0], x[1], -2.47, -2.36, .95, 1.4), "piloto"); x = sorted((s * .5, s * .85)); P("faro", (x[0], x[1], 2.62, 2.72, .8, 1.0), "faro")
        x = sorted((s * .9, s * .97)); P("ventlat", (x[0], x[1], .5, 1.35, 1.4, 1.95), "cristal", .02); P("retro", tuple(sorted((s * 1.0, s * 1.2))) + (1.1, 1.2, 1.35, 1.6), "negro", .03)
        for y in (-1.45, 1.75):
            k = 24; V = [(s * (.74 + dx), y + .36 * math.cos(a / k * math.tau) * rr, .36 + .36 * math.sin(a / k * math.tau) * rr) for dx, rr in ((0, 1), (.26, 1), (.28, .6)) for a in range(k)]
            F = [(j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i) for j in range(2) for i in range(k)] + [tuple(range(2 * k, 3 * k))]; obj("rueda", mesh("rueda", V, F, M["goma"]), c, parent=e)
    P("junta", (-.012, .012, -2.43, -2.38, .6, 2.1), "negro", 0); P("parach", (-.98, .98, -2.56, -2.38, .42, .66), "negro", .04); P("matric", (-.26, .26, -2.58, -2.55, .47, .59), "chapa", 0)
    for s in (-1, 1):
        l = D.lights.new("faro", "SPOT"); l.energy = 2600; l.spot_size = 1.0; l.spot_blend = .8; l.color = (1, .86, .62); l.shadow_soft_size = .1; obj("faro", l, c, (s * .68, 2.8, .9), (math.radians(84), 0, 0), parent=e)
        l = D.lights.new("rojo", "POINT"); l.energy = 1.6; l.color = (1, .06, .03); l.shadow_soft_size = .15; obj("rojo", l, c, (s * .88, -2.8, 1.15), parent=e)
    return e

# ------------------------------------------------------------------ cielo y sol
def sky(top, mid, low, glow, sun_dir, glow_k=1.0, cloud=("#FFD9B0", "#8B7AA0", .5), stars=0.0, strength=1.0, seed=0.0, glow_pow=9):
    w = D.worlds.new("cielo"); bpy.context.scene.world = w
    if not w.node_tree: w.use_nodes = True
    m = Mat.__new__(Mat); m.t = w.node_tree; m.t.nodes.clear(); m.haze = False
    g = m.n("TexCoord").outputs["Generated"]; dn = m.n("VectorMath", {0: g}, operation="NORMALIZE").outputs[0]; z = m.n("SeparateXYZ", {0: dn}).outputs[2]
    base = m.ramp(z, [(0, lin(low)), (.16, lin(mid)), (.55, lin(top)), (1, lin(top))])
    sd = Vector(sun_dir).normalized(); dot = m.n("VectorMath", {0: dn, 1: sd}, operation="DOT_PRODUCT").outputs["Value"]; dp = m.math("MAXIMUM", dot, 0.0)
    G = m.math("MULTIPLY", m.math("POWER", dp, float(glow_pow)), glow_k * .55); col = m.mix(m.math("MINIMUM", G, .95), base, lin(glow))
    # nubes: ruido proyectado en un plano
    zz = m.math("ADD", m.math("MAXIMUM", z, 0.0), .13); s = m.n("SeparateXYZ", {0: dn}); v = m.n("CombineXYZ", {0: m.math("DIVIDE", s.outputs[0], zz), 1: m.math("DIVIDE", s.outputs[1], zz), 2: seed}).outputs[0]
    off = m.n("Value"); off.name = "deriva"; v = m.n("VectorMath", {0: v, 1: m.n("CombineXYZ", {0: off.outputs[0]}).outputs[0]}, operation="ADD").outputs[0]
    v = m.n("VectorMath", {0: v, 1: (.55, 1.25, 1)}, operation="MULTIPLY").outputs[0]
    n1 = m.noise(1.25, 9, v, .58); n2 = m.noise(1.25, 9, m.n("VectorMath", {0: v, 1: tuple(sd * .16)}, operation="ADD").outputs[0], .58)
    k = cloud[2]; mask = m.ramp(n1, [(.62 - .2 * k, (0, 0, 0, 1)), (.78 - .2 * k, (1, 1, 1, 1))]); lit = m.ramp(m.math("ADD", m.math("MULTIPLY", m.math("SUBTRACT", n1, n2), 3.5), .5), [(.2, (0, 0, 0, 1)), (.8, (1, 1, 1, 1))])
    ccol = m.mix(lit, lin(cloud[1]), lin(cloud[0])); fade = m.ramp(z, [(0, (0, 0, 0, 1)), (.09, (1, 1, 1, 1))])
    col = m.mix(m.math("MULTIPLY", m.math("MULTIPLY", mask, fade), .9), col, ccol)
    if stars:
        vo = m.n("TexVoronoi", {"Vector": dn, "Scale": 95.0}); dist = vo.outputs["Distance"]; rc = m.n("SeparateColor", {0: vo.outputs["Color"]}).outputs[0]
        st = m.math("MULTIPLY", m.math("LESS_THAN", dist, .085), m.math("POWER", rc, 5.0)); st = m.math("MULTIPLY", st, m.math("SUBTRACT", 1.0, mask)); col = m.mix(1.0, col, m.mix(m.math("MULTIPLY", st, stars, True), (0, 0, 0, 1), (1.6, 1.6, 1.9, 1)), "ADD")
    bg = m.n("Background", {"Color": col, "Strength": strength}); m.t.links.new(bg.outputs[0], m.n("OutputWorld").inputs[0]); return off
def sun(direction, col, energy, angle=1.2):
    l = D.lights.new("sol", "SUN"); l.energy = energy; l.color = lin(col)[:3]; l.angle = math.radians(angle); o = obj("sol", l, "mundo"); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(direction).to_track_quat("Z", "Y"); return o
