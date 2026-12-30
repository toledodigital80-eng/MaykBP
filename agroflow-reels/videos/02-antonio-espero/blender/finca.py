"""La finca de almendros: suelo labrado, árboles, colinas, cortijo, riego y cielo físico."""
import bpy, bmesh, cv2, math, os, random, numpy as np
from mathutils import Vector, Matrix, noise
from persona import mat, mix, bump, TEX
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

_G = None
def _relieve():
    """Relieve del terreno en rejilla (m): ondas, caballón de la hilera y surcos del cultivador."""
    global _G
    if _G is None:
        rng = np.random.default_rng(21); X, Y = np.arange(-14, 14, .05), np.arange(-34, 40, .05); w, h = len(X), len(Y); f = lambda px, py, a: cv2.resize(rng.normal(0, 1, (max(int(h * .05 / py), 3), max(int(w * .05 / px), 3))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC) * a
        side = np.abs((X % 6) - 3); z = f(3, 8, .035) + f(.9, 1.6, .012) + .09 * np.exp(-(side / .7) ** 2)[None] + (f(.3, 1.2, .010) + .011 * np.sin(X * 2 * math.pi / .37 + f(1.5, 5, .5))) * np.clip((side - .7) / .5, 0, 1)[None]; _G = (X, Y, z.astype('f4'))
    return _G
def ground_h(x, y):
    X, Y, z = _relieve(); i, j = (x - X[0]) / .05, (y - Y[0]) / .05
    if not (0 <= i < len(X) - 1 and 0 <= j < len(Y) - 1): return .09 * math.exp(-(abs((x % 6) - 3) / .7) ** 2) + noise.noise((x * .35, y * .12, 0)) * .05
    a, b = int(i), int(j); u, v = i - a, j - b; return float((z[b, a] * (1 - u) + z[b, a + 1] * u) * (1 - v) + (z[b + 1, a] * (1 - u) + z[b + 1, a + 1] * u) * v)

def malla(name, V, F, m, uv=None, liso=True, attr=None):
    """Malla grande desde matrices de numpy (caras de 3 o 4 vértices)."""
    me = bpy.data.meshes.new(name); V = np.asarray(V, 'f4'); Fs = [np.asarray(f, 'i4') for f in (F if isinstance(F, list) else [F])]; me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); nl = sum(f.size for f in Fs); nf = sum(len(f) for f in Fs); me.loops.add(nl); me.polygons.add(nf)
    me.loops.foreach_set('vertex_index', np.concatenate([f.ravel() for f in Fs])); tot = np.concatenate([np.full(len(f), f.shape[1]) for f in Fs]); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(tot)[:-1]]).astype('i4')); me.polygons.foreach_set('use_smooth', np.full(nf, liso))
    if uv is not None: me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv, 'f4').ravel())
    me.update(calc_edges=True); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def foto_tex(nt, f, vec, data=False, caja=False):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(TEX(f), check_existing=True)
    if data: n.image.colorspace_settings.name = 'Non-Color'
    if caja: n.projection = 'BOX'; n.projection_blend = .3
    nt.links.new(vec, n.inputs[0]); return n.outputs[0]
def escala(nt, k, coord='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; v.inputs[3].default_value = k; nt.links.new(tc.outputs[coord], v.inputs[0]); return v.outputs[0]
def normal_foto(nt, c, k): n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = k; nt.links.new(c, n.inputs['Color']); return n.outputs[0]

SECA, HUM = (.42, .205, .105), (.215, .082, .040)
def m_tierra(name, esc, por_isla=False):
    """Tierra roja labrada: tono seco y húmedo, grano fotográfico y relieve fino."""
    m, nt, b = mat(name, Roughness=.97, Specular_IOR_Level=.12); c = mix(nt, 'MIX', noise_col(nt, 1.3, 9, .36, .66, None), HUM, SECA) if not por_isla else None
    if por_isla: oi = nt.nodes.new('ShaderNodeObjectInfo'); c = mix(nt, 'MIX', oi.outputs['Random'], tuple(x * .85 for x in HUM), tuple(x * 1.1 for x in SECA))
    v = escala(nt, esc); f = foto_tex(nt, 'tierra.jpg', v, True, True); bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(f, bw.inputs[0]); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .22; r.inputs[2].default_value = .62; r.inputs[3].default_value = .62; r.inputs[4].default_value = 1.30; nt.links.new(bw.outputs[0], r.inputs[0]); g = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(r.outputs[0], g.inputs[i]) for i in range(3)]; c = mix(nt, 'MULTIPLY', 1.0, c, g.outputs[0])
    if not por_isla: c = mix(nt, 'MIX', noise_col(nt, .45, 6, .60, .78, None), c, (.30, .22, .10))
    nt.links.new(c, b.inputs['Base Color']); b1, _ = bump(nt, b, 11 if not por_isla else 3, .9, .035 if not por_isla else .12, 12, 'Object'); b2, _ = bump(nt, b, 70 if not por_isla else 14, .8, .010 if not por_isla else .05, 8, 'Object'); nt.links.new(b1.outputs[0], b2.inputs['Normal']); haze(nt, m); return m

def suelo():
    m = m_tierra('tierra', .9); X, Y, z = _relieve(); w, h = len(X), len(Y); rng = np.random.default_rng(4); t = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype('f4'), (0, 0), 1.1); t /= t.std(); side = np.abs((X % 6) - 3); z2 = z + np.clip(t, 0, 3) * .010 * np.clip((side - .5) / .6, .25, 1)[None]
    xx, yy = np.meshgrid(X, Y); i = np.arange((h - 1) * w).reshape(h - 1, w)[:, :-1].ravel(); malla('suelo_cerca', np.stack([xx.ravel(), yy.ravel(), z2.ravel()], 1), np.stack([i, i + 1, i + w + 1, i + w], 1), m)
    g = np.linspace(-1, 1, 360); g = np.sign(g) * np.abs(g) ** 2.6 * 260; xx, yy = np.meshgrid(g, g); d = np.minimum(np.minimum(xx - X[0], X[-1] - xx), np.minimum(yy - Y[0], Y[-1] - yy)); zz = .09 * np.exp(-(np.abs((xx % 6) - 3) / .7) ** 2) - np.clip(d * 2, 0, .5); n = len(g); i = np.arange((n - 1) * n).reshape(n - 1, n)[:, :-1].ravel()
    lejos = malla('suelo', np.stack([xx.ravel(), yy.ravel(), zz.ravel()], 1), np.stack([i, i + 1, i + n + 1, i + n], 1), m); return bpy.data.objects['suelo_cerca'], lejos

def tronco(G_, seed):
    """Funde tronco y ramas principales en una sola pieza: cruz redondeada, base con raíces, nudos y corteza agrietada."""
    V, Q, T = [], [], []; N = 20
    for t, (pts, rs) in enumerate(G_):
        pts, rs = list(pts), list(rs); d = (pts[1] - pts[0]).normalized()
        if t == 0: e = (pts[-1] - pts[-2]).normalized(); r = rs[-1]; pts += [pts[-1] + e * r * k for k in (.35, .65, .88)]; rs += [r * .94, r * .74, r * .42]
        else: pts = [pts[0] - d * .10, pts[0] - d * .02, pts[0] + d * .08, *pts[1:]]; rs = [rs[0] * .95, rs[0] * 1.38, rs[0] * 1.20, *rs[1:]]
        b0 = len(V); m = len(pts)
        for i, (p, r) in enumerate(zip(pts, rs)):
            e = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized(); u = Vector((1, .01, 0)); u = (u - e * u.dot(e)).normalized(); w = e.cross(u)
            for k in range(N): a = k / N * 2 * math.pi; q = r * (1 + (.55 * math.exp(-max(p.z, 0) / .10) * max(0, math.cos(a * 2.5 + seed)) ** 2 if t == 0 else 0)); V.append(p + (u * math.cos(a) + w * math.sin(a)) * q)
        V += [pts[0], pts[-1]]; c0, c1 = len(V) - 2, len(V) - 1
        for k in range(N):
            j = (k + 1) % N; T += [(c0, b0 + j, b0 + k), (c1, b0 + (m - 1) * N + k, b0 + (m - 1) * N + j)]; Q += [(b0 + i * N + k, b0 + i * N + j, b0 + (i + 1) * N + j, b0 + (i + 1) * N + k) for i in range(m - 1)]
    o = malla('tr', V, [np.array(Q), np.array(T)], ON['tronco']); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .0095; k = o.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = 16
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh(); n = len(me.vertices); co, no = np.empty(n * 3, 'f4'), np.empty(n * 3, 'f4'); me.vertices.foreach_get('co', co); me.vertices.foreach_get('normal', no); f = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', f); f = f.reshape(-1, 4); ev.to_mesh_clear(); old = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(old)
    co, no = co.reshape(-1, 3), no.reshape(-1, 3); z = np.clip(co[:, 2], 0, 2); g = np.clip(1.15 - z * .55, .35, 1); s = seed * 3.1
    b = np.array([noise.noise((x * 7 + s, y * 7, c * 5)) + .5 * noise.noise((x * 17, y * 17 + s, c * 9)) for x, y, c in co]); r1 = np.array([abs(noise.noise((x * 34 + .8 * noise.noise((x * 9, y * 9, c * 9)), y * 34 + s, c * 5.5))) for x, y, c in co]); r2 = np.array([abs(noise.noise((x * 75, y * 75 + s, c * 13))) for x, y, c in co])
    return co + no * ((b * .013 + np.clip(r1, 0, .28) * .030 - .004 + np.clip(r2, 0, .25) * .010) * g)[:, None], f

def almendro(seed, h=4.2):
    """Almendro en vaso: cruz baja, ramas principales abiertas, brotes largos y hojas en espiral."""
    rng = random.Random(seed); V, F, UV, S_, G_ = [], [], [], [], []
    def tube(pts, rs, n, v0):
        b0 = len(V); L = v0; per = max(1, round(rs[0] * 2 * math.pi / .16))
        ls = [v0]
        for i in range(1, len(pts)): L += (pts[i] - pts[i - 1]).length; ls.append(L)
        for i, (p, r) in enumerate(zip(pts, rs)):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); u = Vector((1, .01, 0)); u = (u - d * u.dot(d)).normalized(); w = d.cross(u)
            for k in range(n): a = k / n * 2 * math.pi; rr = r * (1 + (.20 * noise.noise((math.cos(a) * 1.6, math.sin(a) * 1.6, p.z * 2.2 + seed)) if n > 6 else 0)); V.append(p + (u * math.cos(a) + w * math.sin(a)) * rr)
        for i in range(len(pts) - 1):
            for k in range(n): F.append((b0 + i * n + k, b0 + i * n + (k + 1) % n, b0 + (i + 1) * n + (k + 1) % n, b0 + (i + 1) * n + k)); UV.extend([(k / n * per, ls[i] / .5), ((k + 1) / n * per, ls[i] / .5), ((k + 1) / n * per, ls[i + 1] / .5), (k / n * per, ls[i + 1] / .5)])
    def grow(p, d, ln, r, lvl):
        n = [5, 7, 6, 6, 7][lvl]; pts, rs = [p], [r]; cur = Vector((rng.gauss(0, 1), rng.gauss(0, 1), 0)) * [.05, .07, .09, .10, .07][lvl]; up = [.0, .06, .05, .05, .075][lvl]
        for i in range(n): d = (d + cur / 2 + Vector((rng.gauss(0, .05), rng.gauss(0, .05), rng.gauss(0, .04) + up))).normalized(); p = p + d * ln / n; pts.append(p); rs.append(r * (1 - [.22, .45, .5, .55, .75][lvl] * (i + 1) / n))
        if lvl == 0: rs[0] *= 1.45; rs[1] *= 1.12
        v0 = rng.random() * 3; G_.append((pts, rs)) if lvl < 2 else tube(pts, rs, [16, 10, 8, 5, 3][lvl], v0)
        if lvl >= 2: S_.append((pts, lvl))
        if lvl == 4: return
        k = [4, 5, 5, 6][lvl]
        for j in range(k):
            q = 1.0 if lvl == 0 or j == 0 else rng.uniform(.28, .98); i = min(int(q * n), n - 1); f = q * n - i; t = pts[i].lerp(pts[i + 1], f); az = (j + rng.random() * .7) / k * 2 * math.pi; dd = (pts[i + 1] - pts[i]).normalized(); o = dd.orthogonal().normalized(); sp = [.95, .75, .80, .75][lvl] * (rng.uniform(.8, 1.15) if j or lvl == 0 else .35); nd = (dd + (Matrix.Rotation(az, 3, dd) @ o) * sp).normalized()
            if nd.z < -.15: nd.z *= .3
            grow(t, nd.normalized(), [1.15, .80, .56, .52][lvl] * rng.uniform(.75, 1.2) * h / 4.2, rs[i] * [.62, .52, .48, .42][lvl], lvl + 1)
    grow(Vector((0, 0, -.12)), Vector((rng.gauss(0, .09), rng.gauss(0, .09), 1)), .95, .105, 0); VT, FT = tronco(G_, seed); nf = len(F); me = malla(f'almendro{seed}', np.concatenate([np.array(V, 'f4'), VT]), np.concatenate([np.array(F), FT + len(V)]), ON['corteza'], UV + [(0, 0)] * (len(FT) * 4)); me.data.materials.append(ON['tronco']); me.data.polygons.foreach_set('material_index', np.repeat([0, 1], [nf, len(FT)]).astype('i4'))
    # hojas lanceoladas, dobladas por el nervio, en espiral a lo largo de cada brote
    g = np.random.default_rng(seed); B, D, T = [], [], []
    for pts, lvl in S_:
        q = np.array(pts); seg = np.linalg.norm(np.diff(q, axis=0), axis=1); L = np.concatenate([[0], np.cumsum(seg)]); paso = {2: .030, 3: .015, 4: .0098}[lvl]; u = np.arange(L[-1] * {2: .35, 3: .12, 4: .04}[lvl], L[-1], paso); u = u + g.normal(0, paso * .35, len(u)); u = np.clip(u, 0, L[-1] - 1e-4); i = np.searchsorted(L, u, 'right') - 1; B.append(q[i] + (q[i + 1] - q[i]) * ((u - L[i]) / seg[i])[:, None]); D.append((q[i + 1] - q[i]) / seg[i][:, None]); T.append(u / L[-1])
    B, D, T = np.concatenate(B), np.concatenate(D), np.concatenate(T); n = len(B); nr = lambda a: a / np.maximum(np.linalg.norm(a, axis=1), 1e-9)[:, None]; az = np.arange(n) * 2.399 + g.normal(0, .35, n); o1 = nr(np.cross(D, np.array((.31, .17, .93)))); o2 = np.cross(D, o1); th = np.radians(g.normal(58, 13, n) * (1 - .45 * T ** 3)); rad = o1 * np.cos(az)[:, None] + o2 * np.sin(az)[:, None]; a = nr(D * np.cos(th)[:, None] + rad * np.sin(th)[:, None] + np.array((0, 0, -.22)) + g.normal(0, .12, (n, 3)))
    sd = nr(np.cross(a, np.array((0, 0, 1.0)) + g.normal(0, .55, (n, 3)))); nn = np.cross(sd, a); l = g.uniform(.052, .094, n)[:, None] * (1 - .25 * T[:, None] ** 4); w = l * g.uniform(.125, .16, n)[:, None]; cu = l * g.uniform(-.02, .22, n)[:, None]; f = w * .55; B = B + rad * .003
    P_ = [B, B + a * l * .32 + sd * w * .92 + nn * (f - cu * .18), B + a * l * .68 + sd * w * .80 + nn * (f * .8 - cu * .5), B + a * l - nn * cu, B + a * l * .68 - sd * w * .80 + nn * (f * .8 - cu * .5), B + a * l * .32 - sd * w * .92 + nn * (f - cu * .18), B + a * l * .32 - nn * cu * .18, B + a * l * .68 - nn * cu * .5]
    LV = np.stack(P_, 1).reshape(-1, 3); k = np.arange(n)[:, None] * 8; tri = np.concatenate([k + np.array(x) for x in ((0, 1, 6), (0, 6, 5), (2, 3, 7), (7, 3, 4))]); qd = np.concatenate([k + np.array(x) for x in ((1, 2, 7, 6), (6, 7, 4, 5))]); lv = malla(f'hojas{seed}', LV, [tri, qd], ON['hoja'], None, False)
    return me, lv, n

def mats():
    m, nt, b = mat('corteza', Roughness=.95, Specular_IOR_Level=.15); tc = nt.nodes.new('ShaderNodeUVMap'); tc.uv_map = 'uv'; f = foto_tex(nt, 'corteza.jpg', tc.outputs[0]); h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .30; h.inputs['Value'].default_value = .62; nt.links.new(f, h.inputs['Color']); c = mix(nt, 'MULTIPLY', 1.0, h.outputs[0], (.95, .78, .66)); c = mix(nt, 'MULTIPLY', noise_col(nt, 5, 6, .42, .66, None), c, (.45, .42, .42)); nt.links.new(c, b.inputs['Base Color']); nt.links.new(normal_foto(nt, foto_tex(nt, 'corteza_normal.jpg', tc.outputs[0], True), 1.6), b.inputs['Normal']); haze(nt, m); ON['corteza'] = m
    m, nt, b = mat('tronco', Roughness=.96, Specular_IOR_Level=.12); v = escala(nt, 1.9); f = foto_tex(nt, 'corteza.jpg', v, False, True); h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .30; h.inputs['Value'].default_value = .72; nt.links.new(f, h.inputs['Color']); c = mix(nt, 'MULTIPLY', 1.0, h.outputs[0], (.96, .80, .68)); c = mix(nt, 'MULTIPLY', noise_col(nt, 5, 6, .42, .66, None), c, (.50, .46, .45)); g = nt.nodes.new('ShaderNodeNewGeometry'); r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .44; r.inputs[2].default_value = .52; r.inputs[3].default_value = 1; r.inputs[4].default_value = 0; nt.links.new(g.outputs['Pointiness'], r.inputs[0]); c = mix(nt, 'MULTIPLY', r.outputs[0], c, (.30, .26, .25)); nt.links.new(c, b.inputs['Base Color'])
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(foto_tex(nt, 'corteza.jpg', v, False, True), bw.inputs[0]); bu = nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .8; bu.inputs['Distance'].default_value = .012; nt.links.new(bw.outputs[0], bu.inputs['Height']); nt.links.new(bu.outputs[0], b.inputs['Normal']); haze(nt, m); ON['tronco'] = m
    m, nt, b = mat('hoja', Roughness=.42, Specular_IOR_Level=.45); g = nt.nodes.new('ShaderNodeNewGeometry')
    c = mix(nt, 'MIX', g.outputs['Random Per Island'], (.060, .108, .024), (.165, .215, .060)); c = mix(nt, 'MIX', noise_col(nt, 1.1, 3, .45, .70, None), c, (.20, .225, .055)); y = nt.nodes.new('ShaderNodeValue'); y.outputs[0].default_value = 0; ON['otono'] = y
    # amarillean hoja a hoja según el valor OTOÑO
    r = nt.nodes.new('ShaderNodeMath'); r.operation = 'MULTIPLY'; r.inputs[1].default_value = 7.13; nt.links.new(g.outputs['Random Per Island'], r.inputs[0]); fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(r.outputs[0], fr.inputs[0]); r2 = nt.nodes.new('ShaderNodeMath'); r2.operation = 'MULTIPLY'; r2.inputs[1].default_value = 31.7; nt.links.new(g.outputs['Random Per Island'], r2.inputs[0]); f2 = nt.nodes.new('ShaderNodeMath'); f2.operation = 'FRACT'; nt.links.new(r2.outputs[0], f2.inputs[0])
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; nt.links.new(fr.outputs[0], lt.inputs[0]); nt.links.new(y.outputs[0], lt.inputs[1])
    c = mix(nt, 'MIX', lt.outputs[0], c, mix(nt, 'MIX', f2.outputs[0], (.56, .33, .045), (.38, .17, .030))); nt.links.new(c, b.inputs['Base Color'])
    tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); nt.links.new(mix(nt, 'MULTIPLY', 1.0, c, (1.7, 1.9, .8)), tr.inputs[0]); ms = nt.nodes.new('ShaderNodeMixShader'); ms.inputs[0].default_value = .42; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs[0]); haze(nt, m); ON['hoja'] = m
    m, nt, b = mat('hojasca', Roughness=.8); oi = nt.nodes.new('ShaderNodeObjectInfo'); nt.links.new(mix(nt, 'MIX', oi.outputs['Random'], (.42, .20, .055), (.17, .085, .040)), b.inputs['Base Color']); ON['hojasca'] = m
    m, nt, b = mat('hierba', Roughness=.65); g = nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(mix(nt, 'MIX', g.outputs['Random Per Island'], (.085, .15, .030), (.30, .30, .10)), b.inputs['Base Color']); haze(nt, m); ON['hierba'] = m
    m, nt, b = mat('piedra', Roughness=.9); oi = nt.nodes.new('ShaderNodeObjectInfo'); c = mix(nt, 'MIX', oi.outputs['Random'], (.30, .20, .135), (.56, .48, .38)); nt.links.new(mix(nt, 'MULTIPLY', noise_col(nt, 4, 8, .4, .65, None), c, (.6, .55, .5)), b.inputs['Base Color']); bump(nt, b, 9, .8, .05, 8, 'Object'); ON['piedra'] = m; ON['terron'] = m_tierra('terron', .35, True)

def siembra_inst(name, hijos, P, S_, col, vert=False, seed=1):
    """Reparte copias de `hijos` con posición P y tamaño S_ usando las caras de una malla auxiliar (ligero para el render)."""
    g = np.random.default_rng(seed); k = g.integers(0, len(hijos), len(P)); out = []
    for i, h in enumerate(hijos):
        q, s = P[k == i], S_[k == i]; n = len(q); yaw = g.uniform(0, 2 * math.pi, n); N = np.tile((0., 0., 1.), (n, 1)) if vert else (lambda a: a / np.linalg.norm(a, axis=1)[:, None])(g.normal(0, 1, (n, 3)) * (1, 1, .6)); r = np.stack([np.cos(yaw), np.sin(yaw), yaw * 0], 1); u = r - N * (r * N).sum(1)[:, None]; u /= np.maximum(np.linalg.norm(u, axis=1), 1e-6)[:, None]; w = np.cross(N, u); e = (s / 2)[:, None]
        o = malla(f'{name}{i}', np.stack([q - u * e - w * e, q + u * e - w * e, q + u * e + w * e, q - u * e + w * e], 1).reshape(-1, 3), np.arange(n * 4).reshape(-1, 4), ON['piedra']); o.instance_type = 'FACES'; o.use_instance_faces_scale = True; o.show_instancer_for_render = False; o.show_instancer_for_viewport = False; h.parent = o; h.location = (0, 0, 0)
        for x in (o, h):
            for c in list(x.users_collection): c.objects.unlink(x)
            col.objects.link(x)
        out.append(h)
    return out

def inst(src, loc, rz, sc, col):
    o = bpy.data.objects.new(src.name, src.data); o.location = loc; o.rotation_euler = (0, 0, rz); o.scale = (sc,) * 3; col.objects.link(o); return o

def finca(seed=3):
    mats(); rng = random.Random(seed); W = {}; sc = bpy.context.scene.collection
    arb = bpy.data.collections.new('arboles'); sc.children.link(arb); det = bpy.data.collections.new('detalle'); sc.children.link(det)
    W['suelo'], W['lejos'] = suelo(); src = [almendro(s) for s in (11, 12, 13, 14, 15)]
    for a, b, n in src: a.location.z = b.location.z = -50
    W['trees'] = []
    for ix in range(-9, 10):
        for iy in range(-20, 24):
            x = ix * 6 + 3 + rng.gauss(0, .12); y = iy * 5 + 2.4 + rng.gauss(0, .2)
            a, b, _ = rng.choice(src); r = rng.random() * 6.28; s = rng.uniform(.88, 1.12); l = (x, y, ground_h(x, y))
            W['trees'].append((ix, iy, inst(a, l, r, s, arb), inst(b, l, r, s, arb)))
    # matas, piedras, terrones y hojarasca
    g = np.random.default_rng(seed); H = np.vectorize(ground_h); hij = []
    for q in range(3):
        GV, GF = [], []
        for _ in range(34):
            a = rng.random() * 6.28; r = rng.random() * .06; l = rng.uniform(.05, .22) * (1 if q else .7); d = Vector((math.cos(a), math.sin(a), 0)) * l * rng.uniform(.15, .75); s = Vector((-math.sin(a), math.cos(a), 0)) * rng.uniform(.0014, .0030); i = len(GV); p = Vector((math.cos(a) * r, math.sin(a) * r, -.01)); z = Vector((0, 0, l)); GV += [p - s, p + s, p + d * .22 + z * .45 + s, p + d * .22 + z * .45 - s, p + d * .62 + z * .82 + s * .6, p + d * .62 + z * .82 - s * .6, p + d + z * .92]; GF += [(i, i + 1, i + 2, i + 3), (i + 3, i + 2, i + 4, i + 5), (i + 5, i + 4, i + 6)]
        hij.append(mesh_obj(f'mata{q}', GV, GF, ON['hierba'], False))
    n = 9000; y = g.triangular(-24, 2, 38, n); x = g.uniform(-13.5, 13.5, n); side = np.abs((x % 6) - 3); ok = (side < 1.3) | (g.random(n) < .05); x, y = x[ok], y[ok]; siembra_inst('matas', hij, np.stack([x, y, H(x, y)], 1), g.uniform(.45, 1.35, len(x)), det, True, 2)
    def roca(q, m, k1, k2, pl):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=.5)
        for v in bm.verts: c = v.co * 2; v.co *= 1 + k1 * noise.noise(c * 1.1 + Vector((q * 9, 0, 0))) + k2 * abs(noise.noise(c * 2.6 + Vector((0, q * 7, 0)))) - k2 * .5 + .10 * noise.noise(c * 6.5); v.co.z *= pl
        me = bpy.data.meshes.new(f'roca{q}'); bm.to_mesh(me); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(f'roca{q}', me); sc.objects.link(o); return o
    n = 2600; x, y = g.uniform(-11, 11, n), g.triangular(-20, 1, 28, n); siembra_inst('piedras', [roca(q, ON['piedra'], .5, .3, .62) for q in range(3)], np.stack([x, y, H(x, y) + .003], 1), np.exp(g.normal(math.log(.030), .55, n)).clip(.012, .16), det, True, 3)
    n = 46000; x, y = g.uniform(-11, 11, n), g.triangular(-20, 0, 26, n); side = np.abs((x % 6) - 3); z = np.sin(x * 1.7 + np.cos(y * .9)) * np.cos(y * 1.3 + x * .6); ok = g.random(n) < np.clip((side - .35) / .8, .12, 1) * (.62 + .38 * z); x, y = x[ok], y[ok]; S_ = np.exp(g.normal(math.log(.024), .58, len(x))).clip(.008, .13); siembra_inst('terrones', [roca(q + 5, ON['terron'], .9, .7, .85) for q in range(4)], np.stack([x, y, H(x, y) + S_ * .12], 1), S_, det, False, 4)
    hs = []
    for q in range(2): e = .5; k = .16 + .05 * q; hs.append(mesh_obj(f'caida{q}', [(-e, 0, .02), (-.18, k, .10), (.2, k * .9, .12), (e, 0, .04 + .1 * q), (.2, -k * .9, .10), (-.18, -k, .12), (0, 0, .0)], [(0, 6, 1), (1, 6, 2), (2, 6, 3), (3, 6, 4), (4, 6, 5), (5, 6, 0)], ON['hojasca'], False))
    n = 15000; x, y = g.uniform(-12, 12, n), g.triangular(-20, 1, 28, n); side = np.abs((x % 6) - 3); ok = g.random(n) < np.exp(-(side / 1.7) ** 2) + .10; x, y = x[ok], y[ok]; W['caidas'] = siembra_inst('caidas', hs, np.stack([x, y, H(x, y) + .006], 1), g.uniform(.045, .085, len(x)), det, True, 5)
    # goteros
    g, nt, b = mat('goma', Roughness=.8, Specular_IOR_Level=.2); b.inputs['Base Color'].default_value = (.015, .015, .016, 1)
    for ix in range(-2, 3):
        cu = bpy.data.curves.new('goteo', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .009; cu.materials.append(g); q = cu.splines.new('POLY'); q.points.add(160); X = ix * 6 + 3
        for i, pt in enumerate(q.points): y = -40 + i * .6; x = X + .42 + noise.noise((y * .3, ix, 0)) * .12; pt.co = (x, y, ground_h(x, y) + .02, 1)
        det.objects.link(bpy.data.objects.new('goteo', cu))
    # colinas
    m, nt, b = mat('colina', Roughness=1); c = mix(nt, 'MIX', noise_col(nt, .012, 8, .42, .60, None), (.30, .20, .10), (.050, .072, .030)); c = mix(nt, 'MULTIPLY', noise_col(nt, .16, 4, .50, .56, None), c, (.38, .46, .40)); nt.links.new(c, b.inputs['Base Color']); haze(nt, m, .50)
    vs = []; NA, NR = 2600, 44
    for r in range(NR):
        R = 230 + r * 27.6
        for a in range(NA + 1):
            t = a / NA * 2 * math.pi; x, y = math.cos(t) * R, math.sin(t) * R; k = r / (NR - 1); vs.append((x, y, -4 + 74 * k ** 1.15 * (.55 + .95 * noise.fractal((x * .0030, y * .0030, 1), .9, 2.1, 5) + .2) + k * (1.5 * noise.noise((x * .10, y * .10, 3)) + 1.0 * max(0, noise.noise((x * .33, y * .33, 7))))))      # perfil con matorral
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

def cielo(elev, az, sun=1.0, strength=.12, dust=1.0, hz=(.75, .72, .68), hs=.55, foto=None):
    """Cielo físico; az = grados, 0 = sol detrás de la cámara que mira a +Y (sol en -Y).
    foto = (panorámica HDR, giro en grados, intensidad, color del sol): la luz sale de la misma foto que se ve en el plano."""
    S = bpy.context.scene; w = S.world or bpy.data.worlds.new('cielo'); S.world = w
    if not w.node_tree: w.use_nodes = True
    nt = w.node_tree; sk = nt.nodes.get('SKY'); bg = nt.nodes.get('LUZ') or next(n for n in nt.nodes if n.type == 'BACKGROUND')
    if not sk:
        # la cámara ve un color liso (el cielo fotográfico se pone al componer); la luz viene del cielo físico
        bg.name = 'LUZ'; fo = nt.nodes.new('ShaderNodeBackground'); fo.name = 'FONDO'; lp = nt.nodes.new('ShaderNodeLightPath'); ms = nt.nodes.new('ShaderNodeMixShader'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD'); nt.links.new(lp.outputs['Is Camera Ray'], ms.inputs[0]); nt.links.new(bg.outputs[0], ms.inputs[1]); nt.links.new(fo.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs[0]); ON['fondo'] = fo
        sk = nt.nodes.new('ShaderNodeTexSky'); sk.name = 'SKY'; sk.sun_disc = False
        # nubes altas
        tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = .04; nt.links.new(sp.outputs[2], mx.inputs[0])
        cv = nt.nodes.new('ShaderNodeCombineXYZ')
        for i in (0, 1): d = nt.nodes.new('ShaderNodeMath'); d.operation = 'DIVIDE'; nt.links.new(sp.outputs[i], d.inputs[0]); ad = nt.nodes.new('ShaderNodeMath'); ad.inputs[1].default_value = .12; nt.links.new(mx.outputs[0], ad.inputs[0]); nt.links.new(ad.outputs[0], d.inputs[1]); nt.links.new(d.outputs[0], cv.inputs[i])
        mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'NUBE'; mp.inputs['Scale'].default_value = (.55, 1.0, 1); nt.links.new(cv.outputs[0], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 9; n.inputs['Distortion'].default_value = .4; nt.links.new(mp.outputs[0], n.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = .53; r.inputs[2].default_value = .78; r.inputs[4].default_value = .75; nt.links.new(n.outputs['Fac'], r.inputs[0])
        cl = nt.nodes.new('ShaderNodeRGB'); cl.name = 'COLNUBE'; ON['cielo'] = mix(nt, 'MIX', r.outputs[0], sk.outputs[0], cl.outputs[0])
        l = bpy.data.lights.new('sol', 'SUN'); o = bpy.data.objects.new('sol', l); S.collection.objects.link(o); ON['sol'] = o
    sk.sun_elevation = math.radians(max(elev, .5)); sk.sun_rotation = math.radians(180 - az)
    for a, v in (('air_density', 1.0), ('aerosol_density', dust), ('dust_density', dust)):
        if hasattr(sk, a): setattr(sk, a, v)
    bg.inputs[1].default_value = strength
    o = ON['sol']; e = math.radians(elev); a = math.radians(az); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.data.angle = .012
    k = min(max(elev / 35, 0), 1) ** .6; o.data.color = (1, .50 + .42 * k, .22 + .62 * k); o.data.energy = sun * 4.2 * (.35 + .65 * k)
    nt.nodes['COLNUBE'].outputs[0].default_value = (hz[0] * 5, hz[1] * 5, hz[2] * 5, 1)
    if foto:
        f, giro, fuerza, o.data.color = foto; e = nt.nodes.get('FOTO')
        if not e: e = nt.nodes.new('ShaderNodeTexEnvironment'); e.name = 'FOTO'; tc = nt.nodes.new('ShaderNodeTexCoord'); g = nt.nodes.new('ShaderNodeMapping'); g.name = 'GIRO'; nt.links.new(tc.outputs['Generated'], g.inputs[0]); nt.links.new(g.outputs[0], e.inputs[0])
        e.image = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/cielos', f), check_existing=True); nt.nodes['GIRO'].inputs['Rotation'].default_value = (0, 0, math.radians(giro)); bg.inputs[1].default_value = fuerza
    nt.links.new(e.outputs[0] if foto else ON['cielo'], bg.inputs[0])
    for em in ON['haze']: em.inputs[0].default_value = (*hz, 1); em.inputs[1].default_value = hs
