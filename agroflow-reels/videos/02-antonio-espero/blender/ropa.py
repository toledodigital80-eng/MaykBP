"""Ropa: tela de cuadros tejida por código, camisa remangada de Antonio y chaqueta de campo del comercial."""
import bpy, bmesh, math, os, numpy as np
from mathutils import Vector, Matrix, noise
import persona as P
from persona import mat, img, mix, bump, base, to_bl, pack, fit

lin = lambda h: tuple(((c / 12.92) if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))

# ---------- telas ----------
def imagen(name, a, data=False):
    """Crea una imagen de Blender a partir de una matriz alto x ancho x 3 (sRGB o datos, 0..1; fila 0 arriba)."""
    h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=False, is_data=data); b = np.ones((h, w, 4), 'f4'); b[..., :3] = a[::-1] if a.ndim == 3 else a[::-1][..., None]; i.pixels.foreach_set(b.ravel()); i.pack(); return i

def cuadros():
    """Franela de cuadros: urdimbre y trama con el mismo dibujo, ligamento de sarga 2/2 e hilo irregular. Devuelve color y relieve (una repetición)."""
    R, N, K, C = (146, 52, 54), (36, 39, 52), (27, 28, 35), (190, 172, 154); sett = [(R, 26), (C, 2), (R, 10), (N, 14), (R, 4), (K, 14), (R, 4), (N, 14), (R, 10), (C, 2), (R, 26), (N, 3)]
    th = np.array([c for c, n in sett for _ in range(n)], float) / 255; n = len(th); px = 8; S = n * px; rng = np.random.default_rng(5); th = th * rng.normal(1, .07, (n, 1))
    y, x = np.mgrid[0:S, 0:S]; i, j = x // px, y // px; u, v = (x % px + .5) / px - .5, (y % px + .5) / px - .5; arriba = ((i + j) // 2 % 2).astype(bool)
    hu, hv = np.sqrt(np.clip(1 - (2 * u) ** 2, 0, 1)), np.sqrt(np.clip(1 - (2 * v) ** 2, 0, 1)); f = rng.normal(0, 1, (S, S)); import cv2; f = cv2.GaussianBlur(f, (0, 0), 1.2); f /= f.std()
    c = np.where(arriba[..., None], th[i], th[j]); h = np.where(arriba, .45 + .55 * hu, .45 + .55 * hv); c = c * (.62 + .38 * h[..., None]) * (1 + .05 * f[..., None]); return np.clip(c, 0, 1), np.clip(h * .85 + .06 * f + .05, 0, 1), n
def sarga(col, n=64, var=.10, seed=2, d=8):
    """Tela lisa de sarga (loneta, vaquero...) con hilos desiguales."""
    rng = np.random.default_rng(seed); S = n * d; y, x = np.mgrid[0:S, 0:S]; i, j = x // d, y // d; u, v = (x % d + .5) / d - .5, (y % d + .5) / d - .5; ar = (i + j) % 3 != 0; a, b = rng.normal(1, var, n), rng.normal(1, var, n)
    h = np.where(ar, np.sqrt(np.clip(1 - 4 * u * u, 0, 1)), np.sqrt(np.clip(1 - 4 * v * v, 0, 1)) * .8); return np.array(col)[None, None] * (np.where(ar, a[i], b[j]) * (.7 + .3 * h))[..., None], h

# ---------- prendas ----------
def leer(name):
    p = pack(name); fs, fu, o = [], [], 0
    for n in p['faceSizes'].tolist(): fs.append(p['faceVerts'][o:o + n].tolist()); fu.append(p['faceUVs'][o:o + n].tolist()); o += n
    uv = p['uvs'].reshape(-1, 2); par = list(range(len(uv)))
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for q in fu:
        for x in q[1:]: par[f(x)] = f(q[0])
    g = {}
    for i, q in enumerate(fu): g.setdefault(f(q[0]), []).append(i)
    isl = np.zeros(len(fs), int)
    for k, r in enumerate(sorted(g, key=lambda r: -len(g[r]))): isl[g[r]] = k
    return p, fs, fu, uv, isl

def al_hilo(X, caras, campo, ref):
    """Desenrolla un trozo de tela casi sin deformarlo: busca u,v cuyo gradiente siga la trama y la urdimbre pedidas (mínimos cuadrados). Metros."""
    ids = sorted({v for f in caras for v in f}); ix = {v: i for i, v in enumerate(ids)}; n = len(ids); X = X[ids]; T = np.array([[ix[f[0]], ix[f[k]], ix[f[k + 1]]] for f in caras for k in range(1, len(f) - 1)])
    p0, p1, p2 = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]; N = np.cross(p1 - p0, p2 - p0); A2 = np.maximum(np.linalg.norm(N, axis=1), 1e-12); N /= A2[:, None]; C = (p0 + p1 + p2) / 3
    V = campo(C); V = V - N * (V * N).sum(1)[:, None]; V /= np.maximum(np.linalg.norm(V, axis=1), 1e-9)[:, None]; H = np.cross(V, N); G = np.stack([np.cross(N, p2 - p1), np.cross(N, p0 - p2), np.cross(N, p1 - p0)], 1) / A2[:, None, None]
    L = np.eye(n) * 1e-9; bu, bv = np.zeros(n), np.zeros(n)
    for i in range(3):
        np.add.at(bu, T[:, i], (G[:, i] * H).sum(1) * A2); np.add.at(bv, T[:, i], (G[:, i] * V).sum(1) * A2)
        for j in range(3): np.add.at(L, (T[:, i], T[:, j]), (G[:, i] * G[:, j]).sum(1) * A2)
    uv = np.linalg.solve(L, np.stack([bu, bv], 1)); r = ref(X); c = np.arange(n)      # cada trozo suelto se ancla por separado
    while True:
        q = c.copy(); m = c[T].min(1); [np.minimum.at(q, T[:, i], m) for i in range(3)]
        if (q == c).all(): break
        c = q
    for k in np.unique(c): uv[c == k] += np.median(r[c == k] - uv[c == k], 0)
    return {v: uv[i] for v, i in ix.items()}

def segunda_uv(o, co, fs, fu, nuv, grupos):
    """UV «tela»: el hilo de cada pieza cae a plomo y a escala real (en metros). Los cortes son los del patrón original."""
    l = o.data.uv_layers.new(name='tela'); out = np.zeros((sum(map(len, fs)), 2)); st = np.cumsum([0] + [len(f) for f in fs]); X = np.zeros((nuv, 3))
    for a, b in zip(fs, fu): X[b] = co[a]
    for ii, campo, ref in grupos:
        if not len(ii): continue
        m = al_hilo(X, [fu[i] for i in ii], campo, ref)
        for i in ii: out[st[i]:st[i + 1]] = [m[v] for v in fu[i]]
    l.data.foreach_set('uv', out.ravel())

def nodo_uv(nt, name): n = nt.nodes.new('ShaderNodeUVMap'); n.uv_map = name; return n.outputs[0]
def tex(nt, im, vec=None, ext='REPEAT'):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = ext
    if vec is not None: nt.links.new(vec, n.inputs[0])
    return n
def math_(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for s, x in zip(n.inputs, (a, b)):
        if x is None: continue
        if hasattr(x, 'links'): nt.links.new(x, s)
        else: s.default_value = x
    return n.outputs[0]
def rampa(nt, x, a, b, c=0, d=1, suave=False):
    n = nt.nodes.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP' if suave else 'LINEAR'; nt.links.new(x, n.inputs[0]); [setattr(n.inputs[i], 'default_value', v) for i, v in zip((1, 2, 3, 4), (a, b, c, d))]; return n.outputs[0]
def ruido(nt, escala, det=4, coord='Object', rug=.5):
    tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = escala; n.inputs['Detail'].default_value = det; n.inputs['Roughness'].default_value = rug; nt.links.new(tc.outputs[coord], n.inputs['Vector']); return n.outputs['Fac']
def relieve(nt, b, hilo=None, kh=.5, dist=.0004, normal=None, kn=1.0, extra=None, uvn=None, costura=None):
    """Normal de los pliegues + trama del tejido + arrugas finas."""
    last = None
    if normal:
        t = tex(nt, bpy.data.images.load(P.TEX(normal), check_existing=True), uvn); t.image.colorspace_settings.name = 'Non-Color'; nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = kn; nt.links.new(t.outputs[0], nm.inputs['Color']); last = nm.outputs[0]
        if uvn is not None: nm.uv_map = 'uv'
    for h, k, d in ((extra, .6, .004), (costura, 1.0, .005), (hilo, kh, dist)):
        if h is None: continue
        q = nt.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = k; q.inputs['Distance'].default_value = d; nt.links.new(h, q.inputs['Height'])
        if last is not None: nt.links.new(last, q.inputs['Normal'])
        last = q.outputs[0]
    nt.links.new(last, b.inputs['Normal'])

def camiseria(nt, b, zs, boton, bolsillo=True, paso=.088, z0=None):
    """Tapeta con botones, pespuntes y bolsillo, dibujados en coordenadas de reposo. Devuelve (altura en mm, sombra 0..1, máscara de botón, hilo, dentro del bolsillo)."""
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'reposo'; se = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(at.outputs['Vector'], se.inputs[0]); x, y, z = se.outputs; M = lambda op, a, b=None: math_(nt, op, a, b); fr = M('LESS_THAN', y, -.045); ax = M('ABSOLUTE', x); z0 = z0 or zs - .055
    d = M('SUBTRACT', .0165, ax); dentro = M('MULTIPLY', rampa(nt, d, -.0004, .0006), fr); h = M('MULTIPLY', dentro, .9); som = M('MULTIPLY', rampa(nt, M('ABSOLUTE', M('ADD', d, .0004)), 0, .0014, .55, 0), fr)
    trazo = lambda dist, lo: M('MULTIPLY', M('LESS_THAN', M('ABSOLUTE', dist), .00045), M('LESS_THAN', M('FRACT', M('MULTIPLY', lo, 290)), .66)); hi = M('MULTIPLY', trazo(M('SUBTRACT', d, .0032), z), fr); bol = None
    if bolsillo:
        px, pz = M('SUBTRACT', .052, M('ABSOLUTE', M('SUBTRACT', x, .088))), M('SUBTRACT', .058, M('ABSOLUTE', M('SUBTRACT', z, zs - .118))); pd = M('MINIMUM', px, pz); bol = M('MULTIPLY', rampa(nt, pd, -.0004, .0006), fr); h = M('ADD', h, M('MULTIPLY', bol, 1.0)); som = M('MAXIMUM', som, M('MULTIPLY', rampa(nt, M('ABSOLUTE', pd), 0, .0015, .6, 0), fr)); lo = M('ADD', x, z)
        hi = M('MAXIMUM', hi, M('MULTIPLY', trazo(M('SUBTRACT', pd, .003), lo), fr)); hi = M('MAXIMUM', hi, M('MULTIPLY', M('MULTIPLY', trazo(M('SUBTRACT', pz, .024), x), M('LESS_THAN', z, 9)), M('MULTIPLY', M('GREATER_THAN', pd, .003), M('GREATER_THAN', z, zs - .118))))
    k = M('SUBTRACT', M('FRACT', M('DIVIDE', M('SUBTRACT', z0, z), paso)), .5); bz = M('MULTIPLY', k, paso); r = M('SQRT', M('ADD', M('MULTIPLY', x, x), M('MULTIPLY', bz, bz))); mb = M('MULTIPLY', M('LESS_THAN', r, .0058), fr); a4 = M('SQRT', M('ADD', M('POWER', M('SUBTRACT', ax, .0013), 2), M('POWER', M('SUBTRACT', M('ABSOLUTE', bz), .0013), 2))); ag = M('MULTIPLY', M('LESS_THAN', a4, .00065), mb)
    hb = M('MULTIPLY', mb, M('ADD', 1.7, M('MULTIPLY', M('GREATER_THAN', r, .0043), .7))); h = M('SUBTRACT', M('ADD', M('ADD', h, hb), M('MULTIPLY', hi, .25)), M('MULTIPLY', ag, 1.2)); som = M('MAXIMUM', som, M('MULTIPLY', rampa(nt, M('ABSOLUTE', M('SUBTRACT', r, .0062)), 0, .0016, .6, 0), fr)); return h, som, mb, hi, bol, ag

def pinta_camiseria(nt, b, col, q, boton, hilo):
    """Aplica al color de la tela sombras de costura, hilo y botones."""
    h, som, mb, hi, bol, ag = q; col = mix(nt, 'MIX', som, col, (.015, .012, .012)); col = mix(nt, 'MIX', math_(nt, 'MULTIPLY', hi, .6), col, hilo); bc = mix(nt, 'MIX', ag, boton, (.01, .01, .01)); return mix(nt, 'MIX', mb, col, bc), math_(nt, 'MULTIPLY', h, .2)

def m_cuadros(normal, dye, zs=1.4):
    """Camisa de franela gastada."""
    c, h, n = cuadros(); m, nt, b = mat('franela', Roughness=.92, Specular_IOR_Level=.18, Sheen_Weight=.22, Sheen_Roughness=.45); b.inputs['Sheen Tint'].default_value = (1, .82, .78, 1)
    sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = 1 / (n * .00062); nt.links.new(nodo_uv(nt, 'tela'), sc.inputs[0]); v = sc.outputs[0]; uv = nodo_uv(nt, 'uv')
    q = camiseria(nt, b, zs, None); dv = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(math_(nt, 'MULTIPLY', q[4], .37), dv.inputs[0]); nt.links.new(math_(nt, 'MULTIPLY', q[4], .21), dv.inputs[1]); sm = nt.nodes.new('ShaderNodeVectorMath'); nt.links.new(v, sm.inputs[0]); nt.links.new(dv.outputs[0], sm.inputs[1]); v = sm.outputs[0]      # el bolsillo no casa el dibujo
    t = tex(nt, imagen('cuadros', c), v); hi = tex(nt, imagen('cuadros_h', h, True), v); d = tex(nt, bpy.data.images.load(P.TEX(dye), check_existing=True), uv); d.image.colorspace_settings.name = 'Non-Color'
    k = rampa(nt, d.outputs[0], .52, .86, .35, 1.08); gr = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(k, gr.inputs[i]) for i in range(3)]; col = mix(nt, 'MULTIPLY', 1.0, t.outputs[0], gr.outputs[0])
    lav = rampa(nt, ruido(nt, 7, 6), .40, .72, 0, .22); col = mix(nt, 'MIX', lav, col, (.36, .22, .20)); col, hc = pinta_camiseria(nt, b, col, q, (.045, .040, .038), (.30, .16, .15)); nt.links.new(col, b.inputs['Base Color']); relieve(nt, b, hi.outputs[0], .55, .00045, normal, 1.15, ruido(nt, 38, 5), uv, hc); return m

def m_tinte(name, dye, normal, col, lo=.5, hi=.86, k0=.35, hilo=None, esc=1, rough=.85, kn=1, claro=None, sheen=.15):
    """Tela lisa: el mapa neutro de la prenda (costuras y sombras) teñido con un color."""
    m, nt, b = mat(name, Roughness=rough, Specular_IOR_Level=.25, Sheen_Weight=sheen); uv = nodo_uv(nt, 'uv'); d = tex(nt, bpy.data.images.load(P.TEX(dye), check_existing=True), uv); d.image.colorspace_settings.name = 'Non-Color'
    k = rampa(nt, d.outputs[0], lo, hi, k0, 1.0); gr = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(k, gr.inputs[i]) for i in range(3)]; c = mix(nt, 'MULTIPLY', 1.0, gr.outputs[0], col); c = mix(nt, 'MIX', rampa(nt, ruido(nt, 9, 7), .42, .75, 0, .30), c, claro or tuple(min(x * 1.7 + .01, 1) for x in col)); h = None
    if hilo is not None:
        sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = esc; nt.links.new(uv, sc.inputs[0]); ht = tex(nt, hilo, sc.outputs[0]); h = ht.outputs[0]
        kk = rampa(nt, h, 0, 1, .80, 1.12); g2 = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(kk, g2.inputs[i]) for i in range(3)]; c = mix(nt, 'MULTIPLY', 1.0, c, g2.outputs[0])
    nt.links.new(c, b.inputs['Base Color']); relieve(nt, b, h, .5, .0005, normal, kn, ruido(nt, 34, 5), uv); return m

def m_foto(name, f, normal, sat=1, val=1, tint=None, rough=.85, kn=1, contraste=None, hilo=None, esc=1):
    """Textura fotográfica de la prenda (vaquero, botas) con el tejido encima."""
    m, nt, b = mat(name, Roughness=rough, Specular_IOR_Level=.28); uv = nodo_uv(nt, 'uv'); t = tex(nt, bpy.data.images.load(P.TEX(f), check_existing=True), uv); c = t.outputs[0]
    if contraste:   # comprime los lavados blancos del vaquero
        g = nt.nodes.new('ShaderNodeRGBCurve'); q = g.mapping.curves[3]; q.points[1].location = (1, contraste); q.points.new(.35, .33); g.mapping.update(); nt.links.new(c, g.inputs[1]); c = g.outputs[0]
    h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; nt.links.new(c, h.inputs['Color']); c = h.outputs[0]
    if tint: c = mix(nt, 'MULTIPLY', 1.0, c, tint)
    hh = None
    if hilo is not None:
        sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = esc; nt.links.new(uv, sc.inputs[0]); hh = tex(nt, hilo, sc.outputs[0]).outputs[0]; kk = rampa(nt, hh, 0, 1, .74, 1.18); g2 = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(kk, g2.inputs[i]) for i in range(3)]; c = mix(nt, 'MULTIPLY', 1.0, c, g2.outputs[0])
    nt.links.new(c, b.inputs['Base Color']); relieve(nt, b, hh, .5, .0005, normal, kn, ruido(nt, 30, 5), uv); return m

def prenda(p, name, mats, mat_de, telas=None, sub=1, ajuste=None):
    """Viste a p con el conjunto `name`; mat_de(isla, centro)->índice de material; telas = función que da los grupos de la segunda UV."""
    k, fs, fu, uv, isl = leer(name); c = fit(k, p.v); co = to_bl(c); co = ajuste(co, isl, fs) if ajuste else co
    refs = k['refs'].reshape(-1, 3); w = k['weights'].reshape(-1, 3); W = {q: (a[refs] * w).sum(1) for q, a in p.W.items()}; t = np.maximum(sum(W.values()), 1e-6); W = {q: np.clip(a / t, 0, 1) for q, a in W.items()}
    p.hide.update(k['deleteVerts'].tolist()); o = p._obj(name, co, fs, uv, fu, W, mats[0], None, sub); o.data.uv_layers[0].name = 'uv'
    for m in mats[1:]: o.data.materials.append(m)
    cen = np.array([co[f].mean(0) for f in fs]); o.data.polygons.foreach_set('material_index', [mat_de(i, q) for i, q in zip(isl, cen)])
    a_ = o.data.attributes.new('reposo', 'FLOAT_VECTOR', 'POINT'); a_.data.foreach_set('vector', co.astype('f4').ravel())
    if telas: segunda_uv(o, co, fs, fu, len(uv), telas(isl, cen, co))
    return o, isl, cen, co

def eje(p, a, b): A, B = Vector(p.H[a]), Vector(p.H[b]); return A, (B - A).normalized(), (B - A).length
def camisa_antonio(p, corte=.42):
    """Conjunto 01: camisa con pliegues modelados, cinturón y vaquero. Mangas cortadas a `corte` del antebrazo y vuelta remangada."""
    n01 = 'outfit_male_casualsuit01'; _, hd = sarga((1, 1, 1), 64); hd = imagen('hilo', hd, True); M = [m_cuadros(n01 + '_normal.jpg', n01 + '_dye.jpg', p.H['upperarm_l'].z), m_foto('vaquero_a', n01 + '.jpg', n01 + '_normal.jpg', .95, .92, None, .88, 1.2, None, hd, 34)]
    def telas(isl, cen, co):
        cte = lambda *w: (lambda C: np.tile(np.array(w, float), (len(C), 1))); G = []; t = isl == 1; zs = p.H['upperarm_l'].z; fr = cen[:, 1] < np.where(cen[:, 2] > zs + .01, .012, -.02); xz = lambda q: q[:, [0, 2]]
        hom = lambda sg: (lambda C: np.stack([C[:, 0] * 0, sg * np.clip((C[:, 2] - zs + .05) / .08, 0, 1), C[:, 0] * 0 + 1], 1))      # por el hombro la tela pasa hacia atrás
        G += [(np.nonzero(t & fr)[0], hom(1), xz), (np.nonzero(t & ~fr)[0], hom(-1), lambda q: q[:, [0, 2]] * (-1, 1))]
        for i, sd in ((3, 'r'), (4, 'l')): A, d, _ = eje(p, 'upperarm_' + sd, 'hand_' + sd); d = np.array(d); G.append((np.nonzero(isl == i)[0], cte(*-d), lambda q, A=np.array(A), d=d: np.stack([(q - A)[:, 0] * 0, -((q - A) @ d)], 1)))
        cu = np.nonzero(isl == 5)[0]; m = cen[cu].mean(0); G.append((cu, lambda C, m=m: np.stack([m[1] - C[:, 1], C[:, 0] - m[0], C[:, 0] * 0], 1), xz)); return G      # el cuello, al hilo del contorno: así el dibujo no se estira en el doblez
    o, isl, cen, co = prenda(p, n01, M, lambda i, c: 0 if i in (1, 3, 4, 5) else 1, telas)
    if corte:
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); dv = bm.verts.layers.deform.verify(); L = {}
        for sd, sg in (('r', -1), ('l', 1)):
            A, d, L_ = eje(p, 'lowerarm_' + sd, 'hand_' + sd); q = A + d * L_ * corte
            g = [f for f in bm.faces if f.material_index == 0 and sg * f.calc_center_median().x > .13 and (f.calc_center_median() - A).dot(d) > -.02]; e = {x for f in g for x in f.edges}; v = {x for f in g for x in f.verts}
            r = bmesh.ops.bisect_plane(bm, geom=list(g) + list(e) + list(v), plane_co=q, plane_no=d, clear_outer=True); L[sd] = (q, d, [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)])
        # vuelta de la manga: banda doblada hacia arriba, con arrugas
        uv0, uv1 = bm.loops.layers.uv['uv'], bm.loops.layers.uv['tela']
        for sd, (q, d, ed) in L.items():
            ed = [x for x in ed if x.is_valid]; vs = list({v for x in ed for v in x.verts});
            if not vs: continue
            cxy = sum((v.co for v in vs), Vector()) / len(vs); e1 = d.orthogonal().normalized(); e2 = d.cross(e1); ang = sorted(vs, key=lambda v: math.atan2((v.co - cxy).dot(e2), (v.co - cxy).dot(e1))); NA = 64; prof = [(0, .000), (.004, -.004), (.0085, -.0035), (.0105, .004), (.0095, .016), (.0105, .028), (.0100, .042), (.0075, .0475), (.0015, .047)]
            th = np.array([math.atan2((v.co - cxy).dot(e2), (v.co - cxy).dot(e1)) for v in ang]); rr = np.array([(v.co - cxy - d * (v.co - cxy).dot(d)).length for v in ang]); grid = []; lw = ang[0][dv]
            wts = {k: w for k, w in lw.items()}
            for r_, s_ in prof:
                ring = []
                for k in range(NA):
                    a = -math.pi + 2 * math.pi * k / NA; R = np.interp(a, th, rr, period=2 * math.pi); wr = noise.noise((math.cos(a) * 2.2, math.sin(a) * 2.2, s_ * 60 + (7 if sd == 'l' else 0))) * .0042 + noise.noise((math.cos(a) * 6, math.sin(a) * 6, s_ * 110)) * .0018
                    x = bm.verts.new(cxy + (e1 * math.cos(a) + e2 * math.sin(a)) * (R + r_ + (wr + .0008 if r_ > .003 else 0)) - d * (s_ + noise.noise((math.cos(a) * 1.5, math.sin(a) * 1.5, 3)) * .006 * (s_ > .03))); ring.append(x)
                    for g_, w_ in wts.items(): x[dv][g_] = w_
                grid.append(ring)
            for i in range(len(prof) - 1):
                for k in range(NA):
                    f = bm.faces.new((grid[i][k], grid[i][(k + 1) % NA], grid[i + 1][(k + 1) % NA], grid[i + 1][k])); f.material_index = 0; f.smooth = True
                    for l, (a_, b_) in zip(f.loops, ((k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1))): l[uv1].uv = (a_ / NA * .23 + .031, prof[b_][1] + prof[b_][0]); l[uv0].uv = (.05, .97)
        bm.normal_update(); bm.to_mesh(me); bm.free()
        cv = to_bl(p.v)
        for sd, sg in (('r', -1), ('l', 1)):
            A, d, L_ = eje(p, 'lowerarm_' + sd, 'hand_' + sd); t = (cv - np.array(A)) @ np.array(d) / L_; rad = np.linalg.norm(cv - np.array(A) - np.outer((cv - np.array(A)) @ np.array(d), np.array(d)), axis=1); p.hide -= set(np.nonzero((t > corte - .28) & (rad < .14) & (sg * cv[:, 0] > .12))[0].tolist())
    return o

def ropa_comercial(p):
    """Conjunto 05: chaqueta de campo abierta sobre camisa blanca y vaquero."""
    n = 'outfit_male_casualsuit05'; _, hd = sarga((1, 1, 1), 64); hd = imagen('hilo2', hd, True)
    ch = m_tinte('chaqueta', n + '_dye.jpg', n + '_normal.jpg', (.026, .047, .033), .42, .74, .30, hd, 30, .84, 1.15, (.055, .088, .062)); va = m_foto('vaquero_c', n + '.jpg', n + '_normal.jpg', .82, .62, (.80, .88, 1.0), .88, 1.2, .62, hd, 34)
    ca, nt, b = mat('camisa_blanca', Roughness=.8, Specular_IOR_Level=.25, Sheen_Weight=.1); cq, hc = pinta_camiseria(nt, b, (.70, .71, .73), camiseria(nt, b, p.H['upperarm_l'].z, None, False, .082), (.62, .60, .56), (.55, .56, .58)); nt.links.new(cq, b.inputs['Base Color']); uv = nodo_uv(nt, 'uv'); sc = nt.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs[3].default_value = 46; nt.links.new(uv, sc.inputs[0]); relieve(nt, b, tex(nt, hd, sc.outputs[0]).outputs[0], .35, .0003, n + '_normal.jpg', 1.0, ruido(nt, 26, 5), uv, hc)
    return prenda(p, n, [ch, va, ca], lambda i, c: 1 if i in (0, 1) else 2 if i in (9, 10, 11, 14) else 0)[0]
