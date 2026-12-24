"""Cabezas: piel con poros y arrugas pintada sobre el rostro real, pelo y bigote hebra a hebra, gorra cosida de seis gajos y gafas."""
import bpy, math, os, numpy as np, cv2
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
import persona as P
from persona import mat, img, mix, bump, base, to_bl, hair_mat
from ropa import imagen, sarga, tex, math_, rampa, ruido, nodo_uv, lin
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
eje_y = lambda p: p.H['head'].y - .0115                        # eje vertical del cráneo
ang = lambda p, q: np.arctan2(q[..., 0], -(q[..., 1] - eje_y(p)))     # 0 frente, ±pi nuca, + a su izquierda

# ---------- piel ----------
UVB = (.765, 1.0, .33, .63)                    # recorte del rostro en la textura del cuerpo (u0, u1, v0, v1)
def hornea(p, W=2048):
    """Posición 3D (reposo) de cada píxel del recorte del rostro."""
    B = base(); co = to_bl(p.v); u0, u1, v0, v1 = UVB; H = int(W * (v1 - v0) / (u1 - u0)); pos = np.zeros((H, W, 3), 'f4'); m = np.zeros((H, W), 'u1')
    for f, u in zip(B['faces'], B['fuv']):
        q = B['vt'][u]
        if q[:, 0].max() < u0 or q[:, 1].max() < v0 or q[:, 1].min() > v1 or q[:, 0].min() > u1 + .1: continue
        xy = np.stack([(q[:, 0] - u0) / (u1 - u0) * W, (v1 - q[:, 1]) / (v1 - v0) * H], 1)
        for k in range(1, len(f) - 1):
            t = xy[[0, k, k + 1]]; c = co[[f[0], f[k], f[k + 1]]]; a = np.maximum(np.floor(t.min(0)).astype(int) - 1, 0); b = np.minimum(np.ceil(t.max(0)).astype(int) + 2, (W, H))
            if (b <= a).any(): continue
            y, x = np.mgrid[a[1]:b[1], a[0]:b[0]]; d = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
            if abs(d) < 1e-9: continue
            X, Y = x + .5 - t[2, 0], y + .5 - t[2, 1]; w0 = ((t[1, 1] - t[2, 1]) * X + (t[2, 0] - t[1, 0]) * Y) / d; w1 = ((t[2, 1] - t[0, 1]) * X + (t[0, 0] - t[2, 0]) * Y) / d; w2 = 1 - w0 - w1; ok = (w0 > -.02) & (w1 > -.02) & (w2 > -.02)
            pos[y[ok], x[ok]] = (w0[ok, None] * c[0] + w1[ok, None] * c[1] + w2[ok, None] * c[2]); m[y[ok], x[ok]] = 1
    return pos, m

def piel_rostro(p, textura, cfg):
    """Mapas del rostro (color, relieve, brillo, máscara), con caché en out/cache."""
    import hashlib, inspect; cl = hashlib.md5((repr(sorted(cfg.items())) + textura + inspect.getsource(pinta_rostro) + inspect.getsource(hornea) + inspect.getsource(barba_zona)).encode() + p.v.round(4).tobytes()).hexdigest()[:16]; f = os.path.join(P.HERE, 'out/cache', f'piel_{cl}.npz'); p.labio = cfg['boca']
    if not os.path.exists(f): os.makedirs(os.path.dirname(f), exist_ok=True); r = pinta_rostro(p, textura, cfg); np.savez(f + f'.{os.getpid()}.npz', **{k: (v * 65535).astype('u2') for k, v in zip('chrm', r)}); os.replace(f + f'.{os.getpid()}.npz', f)
    d = np.load(f); c, h, r, m = (d[k].astype('f4') / 65535 for k in 'chrm'); return imagen(p.name + '_cara', c), _flot(p.name + '_relieve', h), _flot(p.name + '_brillo', r), _flot(p.name + '_masc', m)

def pinta_rostro(p, textura, cfg):
    """Pinta color, relieve y brillo del rostro. cfg: tono, arrugas (0..1), barba (color, fuerza), rojez, manchas."""
    pos, m = hornea(p); H, W = m.shape; ez = p.H['eye_l'].z; rng = np.random.default_rng(cfg.get('seed', 3)); u0, u1, v0, v1 = UVB
    im = cv2.imread(P.TEX(textura))[..., ::-1].astype('f4') / 255; S = im.shape[0]; c = cv2.resize(im[int((1 - v1) * S):int((1 - v0) * S), int(u0 * S):int(u1 * S)], (W, H), interpolation=cv2.INTER_CUBIC); c = np.clip(c, 0, 1)
    x = pos[..., 0] * 1000; z = (pos[..., 2] - ez) * 1000; a = np.degrees(ang(p, pos)); q = np.radians(a) * 88; ax = np.abs(x); aq = np.abs(q)       # q: mm sobre la piel, medido alrededor del cráneo
    def nz(s, k=0): f = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype('f4'), (0, 0), s); return f / f.std()
    mm = W * .235 / .235 / 118                                        # píxeles por mm (aprox.)
    gx = lambda cx, cz, rx, rz: np.exp(-(((ax - cx) / rx) ** 2 + ((z - cz) / rz) ** 2))
    h = np.zeros((H, W), 'f4'); cav = np.zeros((H, W), 'f4')
    # arrugas: líneas (en q, z) espejadas con pequeñas diferencias a cada lado
    def linea(pts, prof, ancho, lados=(1, -1)):
        nonlocal h, cav
        for sg in lados:
            t = np.linspace(0, 1, 40); pp = np.array(pts, float); k = np.linspace(0, 1, len(pp)); Lx = np.interp(t, k, pp[:, 0]) + rng.normal(0, .35) + np.interp(t, np.linspace(0, 1, 9), rng.normal(0, .45, 9)); Lz = np.interp(t, k, pp[:, 1]) + rng.normal(0, .5) + np.interp(t, np.linspace(0, 1, 9), rng.normal(0, .45, 9))
            for _ in range(3): Lx[1:-1] = (Lx[:-2] + Lx[1:-1] * 2 + Lx[2:]) / 4; Lz[1:-1] = (Lz[:-2] + Lz[1:-1] * 2 + Lz[2:]) / 4
            qq = q * sg; box = (qq > Lx.min() - 6) & (qq < Lx.max() + 6) & (z > Lz.min() - 6) & (z < Lz.max() + 6) & (m > 0)
            if not box.any(): continue
            Q, Z = qq[box], z[box]; best = np.full(Q.shape, 1e9, 'f4'); bt = np.zeros(Q.shape, 'f4')
            for i in range(39):
                dx, dz = Lx[i + 1] - Lx[i], Lz[i + 1] - Lz[i]; l2 = dx * dx + dz * dz + 1e-9; s = np.clip(((Q - Lx[i]) * dx + (Z - Lz[i]) * dz) / l2, 0, 1); d = (Q - Lx[i] - s * dx) ** 2 + (Z - Lz[i] - s * dz) ** 2; b = d < best; best[b] = d[b]; bt[b] = t[i] + s[b] / 39
            d = np.sqrt(best); env = np.sin(np.clip(bt, .02, .98) * math.pi) ** .55; g = np.exp(-(d / ancho) ** 2) * env; rim = np.exp(-((d - ancho * 2.1) / (ancho * 1.3)) ** 2) * env; h[box] += (-g + .32 * rim) * prof; cav[box] = np.maximum(cav[box], g * min(prof / .55, 1))
    A = cfg['arrugas']; L = p.labio = cfg['boca']      # z de: base nariz, borde labio sup., comisura, surco, mentón
    if A > 0:
        for i, zf in enumerate((38, 46.5, 55, 63)): linea([(-44, zf - 5), (-24, zf + 1.5), (0, zf - 1.5), (24, zf + 1.5), (44, zf - 5)], .50 * A, .75, (1,))
        for dx in (5.5, 9.5): linea([(dx, 27), (dx - 1.2, 17), (dx - .5, 8)], .20 * A, .8)      # entrecejo suave: el ceño lo pone el gesto
        linea([(-9, 5), (0, 3.4), (9, 5)], .35 * A, .7, (1,)); linea([(-8, 1), (0, -.8), (8, 1)], .25 * A, .6, (1,))
        for (z1, z2, l) in ((12, 19, 21), (6, 8.5, 25), (.5, 0, 27), (-5, -8, 25), (-10, -17, 20)): linea([(48, z1 * .55 - 1), (48 + l * .5, (z1 + z2) / 2 + .8), (48 + l, z2)], .42 * A, .62)
        for k in range(3): linea([(14 + k * 2, -9 - k * 4), (28, -14.5 - k * 4.6), (45 + k, -9 - k * 4.6)], (.42 - .1 * k) * A, .75)
        for k in range(4): linea([(50 + k * 6, -24 - k * 6), (56 + k * 5, -35 - k * 7), (56 + k * 4, -46 - k * 8)], .13 * A, .7)
    n0, ls, cm, su, me = L; linea([(18, n0 + 15), (24, n0 + 6), (30, n0 - 4), (34, cm - 1), (35, cm - 9)], .72 * max(A, .25), 1.5); linea([(28, cm - 3), (31, cm - 10), (30, cm - 18)], .38 * A + .04, 1.1); linea([(-15, su), (0, su + 1.6), (15, su)], .5 * max(A, .3), 1.3, (1,))
    # poros, microrrelieve y vello
    T = np.clip(gx(0, -25, 17, 26) + gx(26, -28, 17, 18) * .9 + gx(0, 40, 40, 22) * .55 + gx(0, me, 16, 12) * .7, 0, 1); w = rng.random((H, W)).astype('f4'); por = np.zeros((H, W), 'f4')
    for s, u in ((1.7, .9975), (1.2, .9965)): k = cv2.GaussianBlur((w > u).astype('f4'), (0, 0), s); por = np.maximum(por, k / k.max()); w = np.roll(w, 713, 0)
    por = np.clip(por * 1.6, 0, 1); micro = nz(1.1) * .5 + nz(2.3) * .7 + nz(5) * .6; h += -por * (.055 + .085 * T) + micro * .011 * (1 + A * .8) + nz(16) * .03 * (1 + A)
    # color
    g = c.mean(-1, keepdims=True); c = g + (c - g) * cfg.get('sat', .9); c = c * np.array(cfg['tono'], 'f4')
    roj = np.clip(gx(0, -42, 13, 13) * 1.0 + gx(34, -26, 17, 14) * .75 + gx(0, me + 4, 13, 9) * .35 + np.clip((aq - 118) / 10, 0, 1) * ss(12, 0, z) * .7, 0, 1) * cfg['rojez'] * (1 + .25 * nz(9)); c = c * (1 - np.clip(roj, 0, 1)[..., None] * np.array((.05, .24, .25), 'f4'))
    sol = nz(30) * .5 + nz(11) * .5; c = c * (1 + np.clip(sol, -2, 2)[..., None] * np.array((.018, .03, .04), 'f4')); c = c * (1 + (nz(1.6) * .012 + nz(3.5) * .018)[..., None])
    for _ in range(int(cfg['manchas'])):
        cq, cz, r = rng.uniform(-75, 75), rng.uniform(-40, 70), rng.uniform(.7, 2.6)
        if abs(cq) < 48 and -12 < cz < 12: continue
        c = c * (1 - (np.exp(-(((q - cq) ** 2 + (z - cz) ** 2) / r ** 2) ** 1.6) * rng.uniform(.10, .30))[..., None] * np.array((.55, .85, 1.0), 'f4'))
    ojera = gx(27, -12, 14, 8) * cfg.get('ojera', .3); c = c * (1 - ojera[..., None] * np.array((.22, .30, .22), 'f4')); c = c * (1 - np.clip(cav, 0, 1)[..., None] * np.array((.16, .27, .28), 'f4')); c = c * (1 - (por * T)[..., None] * .10)
    # barba: sombra + puntos
    bz, bf = cfg['barba']; boca = np.exp(-((ax / 27) ** 4 + ((z - cm + .5) / 8.5) ** 4)); zona = barba_zona(aq, z, L) * (1 - boca) * (1 - .55 * gx(25, cm - 9, 8, 10)); sb = np.clip((n0 + 1 - z) / 4, 0, 1) * np.clip((z - ls + 1) / 4, 0, 1) * (ax < 30); zona = np.maximum(zona, sb * .8)
    pt = cv2.GaussianBlur((rng.random((H, W)) > .955).astype('f4'), (0, 0), 1.0); pt = np.clip(pt / pt.max() * 1.8, 0, 1); k = np.clip(zona * bf * (.42 + .75 * pt) * (1 + .15 * nz(8)), 0, .85)[..., None]; c = c * (1 - k) + (c * .35 + np.array(bz, 'f4') * .65) * k
    labio = np.exp(-((ax / 23.5) ** 4 + ((z - cm + .3) / 7.2) ** 4)); c = c * (1 - labio[..., None] * np.array((.06, .12, .10), 'f4'))
    r = .50 - .13 * T + .05 * zona - .10 * labio + .02 * nz(4) + por * .10 + cfg.get('rug', 0)
    f = cv2.GaussianBlur(m.astype('f4'), (0, 0), 3); bo = np.ones((H, W), 'f4'); e = int(W * .07); bo[:, :e] *= np.linspace(0, 1, e)[None]; bo[:e] *= np.linspace(0, 1, e)[:, None]; bo[-e:] *= np.linspace(1, 0, e)[:, None]; masc = np.clip(bo, 0, 1)
    return np.clip(c, 0, 1), np.clip(h / 3 + .6, 0, 1), np.clip(r, .12, .95), masc

def barba_zona(aq, z, L):
    """0..1: dónde hay barba (aq = mm alrededor de la cara): patilla, mejilla baja, mandíbula y mentón."""
    n0, ls, cm, su, me = L; sup = np.interp(aq, (0, 24, 34, 48, 66, 90, 112, 124), (cm - 6, cm - 4, n0 - 5, n0 + 3, n0 + 10, n0 + 20, n0 + 38, n0 + 44)); inf = np.interp(aq, (0, 40, 80, 110, 124), (me - 26, me - 22, me - 4, me + 20, me + 45)); return ss(3, -7, z - sup) * ss(-6, 6, z - inf) * ss(128, 116, aq)

def _flot(name, a):
    h, w = a.shape; i = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True, is_data=True); b = np.ones((h, w, 4), 'f4'); b[..., :3] = a[::-1][..., None]; i.pixels.foreach_set(b.ravel()); i.pack(); return i

def piel(p, textura, cfg):
    """Material de piel: cuerpo con la textura base y rostro con los mapas pintados."""
    col, hgt, rug, msk = piel_rostro(p, textura, cfg); m, nt, b = mat(p.name + '_piel', Specular_IOR_Level=.42, Subsurface_Weight=.22, Subsurface_Scale=.0075); b.inputs['Subsurface Radius'].default_value = (1.0, .32, .16)
    uv = nodo_uv(nt, p.uvname); mp = nt.nodes.new('ShaderNodeMapping'); u0, u1, v0, v1 = UVB; mp.inputs['Scale'].default_value = (1 / (u1 - u0), 1 / (v1 - v0), 1); mp.inputs['Location'].default_value = (-u0 / (u1 - u0), -v0 / (v1 - v0), 0); nt.links.new(uv, mp.inputs[0]); q = mp.outputs[0]
    t = tex(nt, bpy.data.images.load(P.TEX(textura), check_existing=True), uv); hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = cfg.get('sat', .9); nt.links.new(t.outputs[0], hs.inputs['Color']); g = lambda x: x ** 2.2; cu = mix(nt, 'MULTIPLY', 1.0, hs.outputs[0], tuple(g(x) for x in cfg['tono'])); cu = mix(nt, 'MULTIPLY', rampa(nt, ruido(nt, 46, 6, 'UV'), .46, .72, 0, .35), cu, (.82, .66, .58))
    A = lambda n, o='Fac': (lambda a: (setattr(a, 'attribute_name', n), a.outputs[o])[1])(nt.nodes.new('ShaderNodeAttribute')); bz, nu, R = A('brazo'), A('nudillo'), A('reposo', 'Vector')
    def nz(kind, sc, det=3): n_ = nt.nodes.new(kind); n_.inputs['Scale'].default_value = sc; nt.links.new(R, n_.inputs['Vector']); return n_
    cu = mix(nt, 'MULTIPLY', bz, cu, cfg.get('brazo', (.9, .85, .8))); cu = mix(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', nu, bz), cu, (.93, .70, .64)); mo = nz('ShaderNodeTexNoise', 95); mo.inputs['Detail'].default_value = 6; cu = mix(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', rampa(nt, mo.outputs['Fac'], .45, .70, 0, .55), bz), cu, (.86, .68, .60))
    mk = tex(nt, msk, q, 'CLIP').outputs[0]; nt.links.new(mix(nt, 'MIX', mk, cu, tex(nt, col, q, 'EXTEND').outputs[0]), b.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMix'); nt.links.new(mk, rr.inputs[0]); rr.inputs[2].default_value = .52; nt.links.new(tex(nt, rug, q, 'EXTEND').outputs[0], rr.inputs[3]); nt.links.new(rr.outputs[0], b.inputs['Roughness'])
    bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(t.outputs[0], bw.inputs[0]); b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .5; b1.inputs['Distance'].default_value = .0035; nt.links.new(bw.outputs[0], b1.inputs['Height'])
    b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .30; b2.inputs['Distance'].default_value = .0006; nt.links.new(ruido(nt, 1100, 3, 'UV'), b2.inputs['Height']); nt.links.new(b1.outputs[0], b2.inputs['Normal'])
    vo = nz('ShaderNodeTexVoronoi', 780); vo.feature = 'DISTANCE_TO_EDGE'; b4 = nt.nodes.new('ShaderNodeBump'); b4.inputs['Distance'].default_value = .00035; nt.links.new(math_(nt, 'MULTIPLY', bz, .55), b4.inputs['Strength']); nt.links.new(rampa(nt, vo.outputs['Distance'], 0, .22), b4.inputs['Height']); nt.links.new(b2.outputs[0], b4.inputs['Normal'])
    ve = nz('ShaderNodeTexNoise', 60); ve.inputs['Detail'].default_value = 5; b5 = nt.nodes.new('ShaderNodeBump'); b5.inputs['Distance'].default_value = .0030; nt.links.new(math_(nt, 'MULTIPLY', bz, .55), b5.inputs['Strength']); nt.links.new(ve.outputs['Fac'], b5.inputs['Height']); nt.links.new(b4.outputs[0], b5.inputs['Normal']); b2 = b5
    b3 = nt.nodes.new('ShaderNodeBump'); b3.inputs['Strength'].default_value = 1; b3.inputs['Distance'].default_value = .003; nt.links.new(tex(nt, hgt, q, 'EXTEND').outputs[0], b3.inputs['Height'])
    mn = nt.nodes.new('ShaderNodeMix'); mn.data_type = 'VECTOR'; nt.links.new(mk, mn.inputs[0]); nt.links.new(b2.outputs[0], mn.inputs[4]); nt.links.new(b3.outputs[0], mn.inputs[5]); nt.links.new(mn.outputs[1], b.inputs['Normal']); return m

# ---------- pelo ----------
def cuero(p):
    """Malla de la cabeza: árbol de búsqueda, normales y zona de las orejas."""
    if hasattr(p, 'cu'): return p.cu
    co = to_bl(p.v); B = base(); ez = p.H['eye_l'].z; F = [f for f in B['faces'] if min(co[i][2] for i in f) > ez - .15]; dz = co[:, 2] - ez; dy = np.abs(co[:, 1] - p.H['head'].y) < .03; ax = np.abs(co[:, 0]); nb = np.arange(len(co)) <= max(B['groups']['body']); ore = (ax > ax[nb & dy & (dz > .016) & (dz < .03)].max() + .0022) & (dz < .014) & (dz > -.06)      # pabellón: lo que sobresale del cráneo
    N = np.zeros_like(co)
    for f in F: n = np.cross(co[f[1]] - co[f[0]], co[f[-1]] - co[f[0]]); N[f] += n
    N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; n = max(B['groups']['body']) + 1; Fo = [f for f in F if max(f) < n]
    p.cu = dict(co=co, F=Fo, N=N, ore=ore, bvh=BVHTree.FromPolygons([Vector(c) for c in co[:n]], Fo), n=n, ez=ez); return p.cu

def siembra(p, cuenta, region, seed=1):
    """Raíces repartidas por área donde region(a en grados, z en mm, x en mm, y en mm) -> densidad 0..1."""
    c = cuero(p); rng = np.random.default_rng(seed); co, N = c['co'], c['N']; T = np.array([[f[0], f[k], f[k + 1]] for f in c['F'] for k in range(1, len(f) - 1) if not c['ore'][f].any()]); A = np.linalg.norm(np.cross(co[T[:, 1]] - co[T[:, 0]], co[T[:, 2]] - co[T[:, 0]]), axis=1); R, Nn, V = [], [], []; tot = 0
    for _ in range(400):
        i = rng.choice(len(T), 20000, p=A / A.sum()); r = np.sqrt(rng.random(20000)); s = rng.random(20000); w = np.stack([1 - r, r * (1 - s), r * s], 1); q = (co[T[i]] * w[..., None]).sum(1); d = region(np.degrees(ang(p, q)), (q[:, 2] - c['ez']) * 1000, q[:, 0] * 1000, q[:, 1] * 1000); ok = rng.random(20000) < d; q = q[ok]
        R.append(q); nn = (N[T[i][ok]] * w[ok][..., None]).sum(1); Nn.append(nn / np.linalg.norm(nn, axis=1)[:, None]); V.append(np.concatenate([T[i][ok], w[ok]], 1)); tot += len(q)
        if tot >= cuenta: break
    return np.concatenate(R)[:cuenta], np.concatenate(Nn)[:cuenta], np.concatenate(V)[:cuenta]

def crece(p, R, N, largo, peine, alza, capa, seg=8, caida=.25, jit=.12, mechon=.45, ngu=22, seed=1, onda=0):
    """Hace crecer cada hebra pegada a la cabeza: sale de la piel, se peina en la dirección peine(puntos) y no la atraviesa."""
    import hashlib, inspect; cl = hashlib.md5(repr((R[::97].round(5).tolist(), np.asarray(largo).ravel()[::97].tolist(), np.asarray(alza).ravel()[::97].tolist(), np.asarray(capa).ravel()[::97].tolist(), seg, caida, jit, mechon, ngu, seed, onda, len(R))).encode() + inspect.getsource(crece).encode() + peine.__code__.co_code + repr(peine.__code__.co_consts).encode()).hexdigest()[:16]; fc = os.path.join(P.HERE, 'out/cache', cl + '.npy')
    if os.path.exists(fc): return np.load(fc)
    c = cuero(p); bvh = c['bvh']; rng = np.random.default_rng(seed); n = len(R); pts = np.zeros((n, seg, 3)); pts[:, 0] = R - N * .0006; q = R.copy(); J = rng.normal(0, jit, (n, 3)); hmin = np.asarray(capa) * rng.uniform(.25, 1, n); st = np.asarray(largo) / (seg - 1); fa = rng.uniform(0, 6.28, n)
    for k in range(1, seg):
        t = k / (seg - 1); d = peine(q, t); Nq = np.zeros_like(q); Pq = np.zeros_like(q)
        for i, v in enumerate(q):
            h = bvh.find_nearest(Vector(v)); Pq[i] = h[0]; e = v - Pq[i]; l = math.sqrt(e @ e); Nq[i] = h[1] if l < 2e-4 else e / l
        s = np.sign((Nq * N).sum(1)); Nq *= np.where(s == 0, 1, s)[:, None]; d = d - Nq * (d * Nq).sum(1)[:, None]; d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; al = np.broadcast_to(np.asarray(alza, float) * (1 - t) ** 1.3, (n,))
        D = d * (1 - al)[:, None] + Nq * al[:, None] + J + np.array((0, 0, -1)) * caida * t; D /= np.linalg.norm(D, axis=1)[:, None]; q = q + D * st[:, None]
        if onda: q = q + np.cross(D, Nq) * (np.sin(fa + t * 7) * onda * st)[:, None]
        dist = ((q - Pq) * Nq).sum(1); need = hmin * min(1, t * 2.2); q = q + Nq * np.maximum(need - dist, 0)[:, None]; pts[:, k] = q
    if mechon:      # mechones: las puntas se juntan hacia una hebra guía
        g = rng.choice(n, max(n // ngu, 1), replace=False); from mathutils.kdtree import KDTree; kd = KDTree(len(g)); [kd.insert(Vector(R[j]), i) for i, j in enumerate(g)]; kd.balance(); w = np.array([g[kd.find(Vector(r))[1]] for r in R]); t = np.linspace(0, 1, seg)[None, :, None] ** 1.4; m = (mechon * rng.uniform(.5, 1.15, n))[:, None, None] * t; pts = pts * (1 - m) + (pts[w] + (R - R[w])[:, None] * .25) * m
    os.makedirs(os.path.dirname(fc), exist_ok=True); np.save(fc + f'.{os.getpid()}.npy', pts); os.replace(fc + f'.{os.getpid()}.npy', fc); return pts

def hebras(p, name, pts, m, r0, r1=None, vidx=None):
    n, seg = pts.shape[:2]; cu = bpy.data.hair_curves.new(p.name + name); cu.add_curves([seg] * n); a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.tile(np.linspace(r0, r1 if r1 is not None else r0 * .35, seg), n).astype('f4')); cu.materials.append(m)
    o = bpy.data.objects.new(p.name + '_' + name, cu); bpy.context.scene.collection.objects.link(o); o['bone'] = 'head'; p.hairs.append((o, pts, vidx)); p.objs2.append(o); cu.position_data.foreach_set('vector', pts.astype('f4').ravel()); return o

def m_pelo(name, col, rug=.32, var=.35):
    """Pelo físico; cada hebra varía un poco de tono."""
    m = hair_mat(name, col, rug); nt = m.node_tree; h = next(n for n in nt.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'); hi = nt.nodes.new('ShaderNodeHairInfo'); r = rampa(nt, hi.outputs['Random'], 0, 1, 1 - var, 1 + var); g = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(r, g.inputs[i]) for i in range(3)]; nt.links.new(mix(nt, 'MULTIPLY', 1.0, g.outputs[0], col), h.inputs['Color']); return m

def reparte(p, name, pts, mats, r0, vidx=None, seed=1):
    """Reparte las hebras entre varios colores de pelo: mats = [(material, proporción)]."""
    k = np.random.default_rng(seed).choice(len(mats), len(pts), p=np.array([w for _, w in mats]) / sum(w for _, w in mats))
    for i, (m, _) in enumerate(mats):
        if (k == i).any(): hebras(p, f'{name}{i}', pts[k == i], m, r0, None, None if vidx is None else vidx[k == i])

def cuero_oscuro(p, reg, fuerza, color):
    """Tiñe la piel donde nace pelo, para que no clareen las raíces."""
    o = p.bodyo; n = len(o.data.vertices); co = to_bl(p.v)[:n]; v = np.clip(reg(np.degrees(ang(p, co)), (co[:, 2] - p.H['eye_l'].z) * 1000, co[:, 0] * 1000, co[:, 1] * 1000), 0, 1) * (co[:, 2] > p.H['eye_l'].z - .08) * ~cuero(p)['ore'][:n]; o.data.attributes.new('cuero', 'FLOAT', 'POINT').data.foreach_set('value', v.astype('f4'))
    nt = p.skinmat.node_tree; b = nt.nodes['Principled BSDF']; ln = b.inputs['Base Color'].links[0].from_socket; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'cuero'; nt.links.new(mix(nt, 'MULTIPLY', math_(nt, 'MULTIPLY', a.outputs['Fac'], fuerza), ln, color), b.inputs['Base Color'])

def linea_pelo(a, z, frente):
    """1 donde nace pelo: patillas, contorno de la oreja, nuca y nacimiento frontal."""
    A = np.abs(a); lo = np.interp(A, (0, 66, 71, 77, 81, 84, 103, 106, 125, 150, 180), (-400, -400, -20, -24, -23, 10, 10, -30, -46, -58, -61)); hi = np.interp(A, *frente); k = ss(-2.5, 3.5, z - lo); return k * np.where(A < 74, ss(-3, 6, z - hi), 1)

def pelo_antonio(p, capline):
    G = [(m_pelo('cana', (.27, .245, .22)), .46), (m_pelo('blanca', (.56, .54, .51)), .18), (m_pelo('gris_osc', (.045, .034, .026)), .36)]; p.canas = G
    F = ((0, 40, 55, 62, 66, 70, 74), (90, 80, 52, 40, 22, 4, -20)); reg = lambda a, z, x, y: linea_pelo(a, z, F) * (z < 62)
    cuero_oscuro(p, reg, .85, (.36, .33, .32)); R, N, V = siembra(p, 24000, reg, 2); z = (R[:, 2] - p.H['eye_l'].z) * 1000; A = np.abs(np.degrees(ang(p, R))); lar = np.interp(z, (-60, -30, 0, 40), (.006, .010, .015, .020)) * np.random.default_rng(3).uniform(.65, 1.15, len(R))
    peine = lambda q, t: np.stack([q[:, 0] * 0, np.interp(np.abs(np.degrees(ang(p, q))), (60, 95, 150, 180), (.75, .85, .30, .0)), np.full(len(q), -1.0)], 1); pts = crece(p, R, N, lar, peine, .55, .0022, 6, .2, .16, .35, 18, 3); reparte(p, 'pelo', pts, G, .000075, None, 4)

def pelo_comercial(p):
    M = [(m_pelo('castano', (.0125, .0078, .0052), .30, .5), 1)]; F = ((0, 18, 34, 48, 58, 66, 70, 74), (61, 63, 68, 62, 47, 25, 2, -18)); p.castano = M
    reg = lambda a, z, x, y: linea_pelo(a, z, F); cuero_oscuro(p, reg, .95, (.12, .09, .08)); R, N, V = siembra(p, 42000, reg, 5); q = (R[:, 2] - p.H['eye_l'].z) * 1000; A = np.abs(np.degrees(ang(p, R))); rng = np.random.default_rng(6); top = ss(48, 78, q); fr = np.clip(1 - (R[:, 1] + .115) / .10, 0, 1) * top
    lar = (.0075 + .010 * ss(-10, 45, q) + (.024 + .014 * fr) * top) * rng.uniform(.62, 1.1, len(R)); alza = .42 + .20 * top + .16 * fr; capa = .0014 + .0025 * ss(0, 50, q) + .0085 * top + .006 * fr
    def peine(v, t):
        zz = (v[:, 2] - p.H['eye_l'].z) * 1000; tp = ss(52, 86, zz); lado = np.stack([v[:, 0] * 0, np.interp(np.abs(np.degrees(ang(p, v))), (60, 95, 150, 180), (.7, .8, .3, 0)), np.full(len(v), -1.0)], 1); arr = np.stack([np.full(len(v), -.80) - v[:, 0] * 2, .55 - (v[:, 1] + .02) * 1.5, v[:, 0] * 0 - .1], 1); return lado * (1 - tp)[:, None] + arr * tp[:, None]
    pts = crece(p, R, N, lar, peine, alza, capa, 9, .12, .08, .72, 34, 7, .12); reparte(p, 'pelo', pts, M, .000085, None, 8)

def cejas(p, mats, n, largo, r0, base_z=16, alto=8, seed=4, grueso=1.0):
    c = cuero(p); X = np.array((11, 17, 27, 38, 47, 54)); Zc = np.array((base_z - 1, base_z + 1.5, base_z + 5.5, base_z + 7.5, base_z + 5, base_z + .5)); Hc = np.array((3.4, 4.4, 4.0, 3.2, 2.2, 1.0)) * grueso
    reg = lambda a, z, x, y: np.where((np.abs(x) > 10) & (np.abs(x) < 54) & (y < -40), np.clip(1.25 - np.abs(z - np.interp(np.abs(x), X, Zc)) / np.interp(np.abs(x), X, Hc), 0, 1), 0); R, N, V = siembra(p, n, reg, seed)
    def peine(q, t): x = np.abs(q[:, 0] * 1000); s = np.sign(q[:, 0]); up = np.interp(x, (10, 18, 30, 42, 54), (1.5, .75, .28, -.05, -.45)); return np.stack([s, q[:, 0] * 0 + .15, up - .35 * t], 1)
    reparte(p, 'cejas', crece(p, R, N, largo * np.random.default_rng(seed).uniform(.55, 1.15, len(R)), peine, .42, .0012, 5, 0, .14, .3, 14, seed), mats, r0, V, seed)

def bigote(p, n=3400):
    """Bigote recortado que nace del labio superior, bajo la nariz."""
    n0, ls, cm = p.labio[:3]; X = (0, 8, 15, 24, 31, 35); top = (n0 - 1.5, n0 - 1, n0 - .5, n0 - 5.5, n0 - 12, n0 - 17); bot = (ls + 1.0, ls + .5, ls - .5, ls - 4, cm - 3, cm - 6)
    reg = lambda a, z, x, y: np.where((np.abs(x) < 34) & (y < -60), np.clip(np.minimum(np.interp(np.abs(x), X, top) - z, z - np.interp(np.abs(x), X, bot)) / 1.6 + .25, 0, 1) * ss(35, 29, np.abs(x)) * (.55 + .45 * ss(.4, 2.2, np.abs(x))), 0); R, N, V = siembra(p, n, reg, 9)
    x = R[:, 0] * 1000; lar = np.interp(np.abs(x), (0, 12, 24, 34), (.0085, .0098, .0105, .0075)) * np.random.default_rng(9).uniform(.7, 1.1, len(R)); peine = lambda q, t: np.stack([np.clip(q[:, 0] * 1000 / 26, -1, 1) * 1.05, q[:, 0] * 0, np.full(len(q), -1.0)], 1); reparte(p, 'bigote', crece(p, R, N, lar, peine, .40, .0016, 7, .1, .13, .38, 16, 9), p.canas, .000088, V, 9)

def barba(p, mats, n, largo, r0, seed=11):
    n0, ls, cm, su, me = p.labio
    reg = lambda a, z, x, y: barba_zona(np.abs(a) * 1.536, z, p.labio) * np.where((np.abs(x) < 29) & (z > cm - 10) & (z < n0 + 14), 0, 1)
    R, N, V = siembra(p, n, reg, seed); reparte(p, 'barba', crece(p, R, N, largo * np.random.default_rng(seed).uniform(.5, 1.2, len(R)), lambda q, t: np.stack([q[:, 0] * 0, q[:, 0] * 0 + .25, np.full(len(q), -1.0)], 1), .62, .0004, 3, 0, .25, 0, 1, seed), mats, r0, V, seed)

# ---------- gorra ----------
def gorra(p):
    """Gorra de algodón lavado: seis gajos con pespunte, ojales, botón, parche de cuero, visera curva y cierre trasero."""
    from reparto import mesh_obj
    c = cuero(p); YH = eje_y(p); ez = p.H['eye_l'].z; bvh = c['bvh']; zb = lambda a: ez + .0285 + .0225 * math.cos(a) - .0035 * math.cos(2 * a); top = max(c['co'][:c['n']][:, 2]) + .015; NA, NT = 144, 34; TP = Vector((0, YH + .006, top)); RR = np.zeros((NT, NA)); ZZ = np.zeros((NT, NA))
    def rad(a, z):
        d = Vector((math.sin(a), -math.cos(a), 0)); h = bvh.ray_cast(Vector((0, YH, z)) + d * .3, -d)[0]; return (Vector((h.x, h.y - YH, 0)).dot(d)) if h else 0
    R0 = np.array([max(rad(j / NA * 2 * math.pi, zb(j / NA * 2 * math.pi) + dz) for dz in (.004, .012)) for j in range(NA)])
    for _ in range(10): R0 = (np.roll(R0, 1) + R0 * 2 + np.roll(R0, -1)) / 4
    for i in range(NT):
        t = i / (NT - 1); th = t * math.pi / 2
        for j in range(NA):
            a = j / NA * 2 * math.pi; f = max(0, math.cos(a)); b = max(0, -math.cos(a)); e1 = .66 - .12 * f + .06 * b; z = zb(a) + (top - zb(a)) * math.sin(th) ** (1.02 - .08 * f); r = (R0[j] + .0065 + .0035 * math.sin(th * 2) * f) * max(math.cos(th), 0) ** e1; RR[i, j] = max(r, rad(a, z) + .0055 if z < top - .012 else 0); ZZ[i, j] = z
    RR[-1] = 0
    for _ in range(7): RR[1:-1] = (np.roll(RR, 1, 1)[1:-1] + RR[1:-1] * 4 + np.roll(RR, -1, 1)[1:-1] + RR[:-2] + RR[2:]) / 8
    vs, uv = [], []
    for i in range(NT):
        t = i / (NT - 1)
        for j in range(NA + 1):
            a = j / NA * 2 * math.pi; jj = j % NA; s = ((a / (math.pi / 3)) % 1); ds = min(s, 1 - s) * math.pi / 3 * max(RR[i, jj], .004); pl = Vector((math.sin(a) * 9, math.cos(a) * 9, t * 6)); w = noise.noise(pl * .42) * .0034 + noise.noise(pl * 1.0) * .0014; w *= math.sin(min(t * 1.6, 1) * math.pi) ** .5 if t < .98 else 0
            r = RR[i, jj] - .0015 * math.exp(-(ds / .0022) ** 2) + .0009 * math.exp(-((ds - .0062) / .003) ** 2) + w + .0003 * math.sin(RR[i, jj] * 2600 + ZZ[i, jj] * 1900) * math.exp(-(ds / .006) ** 2); vs.append(Vector((math.sin(a) * max(r, 0), YH + .006 * t - math.cos(a) * max(r, 0), ZZ[i, jj] + w * .4)))
    fs = [(i * (NA + 1) + j, i * (NA + 1) + j + 1, (i + 1) * (NA + 1) + j + 1, (i + 1) * (NA + 1) + j) for i in range(NT - 1) for j in range(NA)]
    # mapa de color, relieve y recorte en (ángulo, altura)
    Wt, Ht = 4096, 1024; rng = np.random.default_rng(8); aa = (np.arange(Wt) + .5) / Wt * 2 * math.pi; tt = 1 - (np.arange(Ht) + .5) / Ht; ia = (np.arange(Wt) + .5) / Wt * NA; R_ = np.stack([np.interp(ia, np.arange(NA + 1), np.append(RR[i], RR[i, 0])) for i in range(NT)]); Rm = cv2.resize(R_.astype('f4'), (Wt, NT * 8), interpolation=cv2.INTER_LINEAR); Rm = cv2.resize(Rm, (Wt, Ht))[::-1]; Zr = np.stack([np.interp(ia, np.arange(NA + 1), np.append(ZZ[i], ZZ[i, 0])) for i in range(NT)]); Zm = cv2.resize(Zr.astype('f4'), (Wt, Ht))[::-1]
    s = (aa / (math.pi / 3)) % 1; ds = np.minimum(s, 1 - s)[None] * math.pi / 3 * np.maximum(Rm, .002); zr = Zm - Zm[-1:]; arc = zr + (Rm[-1:] - Rm) * .6
    def nz(sx, sy): f = cv2.GaussianBlur(rng.normal(0, 1, (Ht, Wt)).astype('f4'), (0, 0), sigmaX=sx, sigmaY=sy, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT); return f / f.std()
    punto = lambda d, w, lo, paso=.0034: np.exp(-(d / w) ** 2) * (((lo / paso) % 1) < .68); st = punto(ds - .0042, .00045, arc) + punto(ds - .0072, .00045, arc + .001) * 0; ba = punto(arc - .0045, .00045, aa[None] * Rm) + punto(arc - .0225, .00045, aa[None] * Rm)
    xb = (aa[None] - math.pi) * Rm; yb = (arc - .004) ; arco = np.sqrt((xb / .037) ** 2 + (np.maximum(yb, 0) / .046) ** 2); rec = (arco < 1).astype('f4'); st = np.clip(st + ba + punto((arco - 1.10) * .040, .0005, np.arctan2(yb, xb) * .042), 0, 1); st *= (arco > 1.03)
    gas = np.clip(np.exp(-(ds / .0028) ** 2) * .55 + np.exp(-(arc / .003) ** 2) * .8 + np.exp(-((arco - 1.03) / .05) ** 2) * .7, 0, 1) * (1 + .4 * nz(5, 5)); osc = np.exp(-(ds / .0008) ** 2) * .55; ver = np.array(lin('505A49')); cla = np.array(lin('A3A78F')); mot = nz(60, 40) * .5 + nz(18, 14) * .35 + nz(5, 4) * .22
    col = ver[None, None] * (1 + .16 * mot[..., None]); col = col * (1 - np.clip(gas, 0, 1)[..., None] * .55) + cla * np.clip(gas, 0, 1)[..., None] * .55; col = col * (1 - osc[..., None]); pol = np.exp(-(arc / .030) ** 2) * (np.cos(aa)[None] > .2) * .30 * (1 + .3 * nz(30, 10)); col = col * (1 - np.clip(pol, 0, .5)[..., None] * np.array((.35, .45, .55))); col = col * (1 - st[..., None] * .25) + np.array(lin('8A8E74')) * st[..., None] * .55
    srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, 1) ** (1 / 2.4) - .055); hh = np.clip(.5 + st * .28 - np.exp(-(ds / .0009) ** 2) * .35 + .10 * np.exp(-((ds - .0035) / .0022) ** 2) + nz(7, 5) * .012, 0, 1)
    ci = imagen('gorra_c', np.clip(srgb(col), 0, 1)); hi = _flot('gorra_h', hh.astype('f4')); ri = _flot('gorra_a', 1 - rec); _, hilo = sarga((1, 1, 1), 64); hilo = imagen('hilo_g', hilo, True)
    def m_tela(name, ci, hi, ri, eu, ev):
        m, nt, b = mat(name, Roughness=.93, Specular_IOR_Level=.2, Sheen_Weight=.12); v = nodo_uv(nt, 'uv'); nt.links.new(tex(nt, ci, v).outputs[0], b.inputs['Base Color']); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (eu, ev, 1); nt.links.new(v, mp.inputs[0]); b1 = nt.nodes.new('ShaderNodeBump'); b1.inputs['Strength'].default_value = .8; b1.inputs['Distance'].default_value = .0022; nt.links.new(tex(nt, hi, v).outputs[0], b1.inputs['Height']); b2 = nt.nodes.new('ShaderNodeBump'); b2.inputs['Strength'].default_value = .5; b2.inputs['Distance'].default_value = .0004; nt.links.new(tex(nt, hilo, mp.outputs[0]).outputs[0], b2.inputs['Height']); nt.links.new(b1.outputs[0], b2.inputs['Normal']); nt.links.new(b2.outputs[0], b.inputs['Normal'])
        if ri: nt.links.new(math_(nt, 'GREATER_THAN', tex(nt, ri, v).outputs[0], .5), b.inputs['Alpha'])
        return m
    def con_uv(name, vs, fs, uvs, m, **k):
        o = mesh_obj(name, vs, fs, m, **k); l = o.data.uv_layers.new(name='uv'); l.data.foreach_set('uv', np.array([uvs[v] for f in fs for v in f], 'f4').ravel()); return o
    uvs = [(j / NA, i / (NT - 1)) for i in range(NT) for j in range(NA + 1)]; mt = m_tela('gorra', ci, hi, ri, 15, 4); p.attach(con_uv('gorra', vs, fs, uvs, mt, solid=.0016, sub=1), 'head')
    g = lambda a, t: (lambda j, i: (lambda j0, i0, fj, fi: (vs[i0 * (NA + 1) + j0 % NA] * (1 - fj) + vs[i0 * (NA + 1) + (j0 + 1) % NA] * fj) * (1 - fi) + (vs[min(i0 + 1, NT - 1) * (NA + 1) + j0 % NA] * (1 - fj) + vs[min(i0 + 1, NT - 1) * (NA + 1) + (j0 + 1) % NA] * fj) * fi)(int(j), int(i), j - int(j), i - int(i)))((a / (2 * math.pi) * NA) % NA, t * (NT - 1))
    # visera: lámina curva con seis filas de pespunte
    K, Q = 61, 18; V, VU = [], []; am = math.radians(66); zf = g(0, 0).z
    for q in range(Q):
        t = q / (Q - 1)
        for k in range(K):
            f = k / (K - 1) * 2 - 1; a = f * am; e = g(a, .012); L = .071 * max(1 - abs(f) ** 2.6, 0) ** .55; y = e.y - L * t + .004 * (1 - t); x = e.x * (1 + .06 * t * (1 - f * f)); T = t * L / .071; zc = e.z - .001 - .004 * T - .005 * T * T - .024 * (abs(x) / .078) ** 2 * T ** .8; V.append(Vector((x, y, zc))); VU.append((k / (K - 1), t))
    Vw, Vh = 2048, 1024; ff = (np.arange(Vw) + .5) / Vw * 2 - 1; q_ = 1 - (np.arange(Vh) + .5) / Vh; Lm = .071 * np.maximum(1 - np.abs(ff) ** 2.6, 0) ** .55; dd = (1 - q_)[:, None] * Lm[None]; stv = sum(punto(dd - d0, .00045, ff[None] * .085 + d0 * 3) for d0 in (.004, .0125, .021, .0295, .038, .0465)); rng = np.random.default_rng(12)
    def nv(s): f = cv2.GaussianBlur(rng.normal(0, 1, (Vh, Vw)).astype('f4'), (0, 0), s); return f / f.std()
    bor = np.clip(np.exp(-(dd / .0024) ** 2) * (.85 + .35 * nv(5)), 0, 1); cv = ver[None, None] * (1 + .14 * (nv(50) * .6 + nv(14) * .4)[..., None]); cv = cv * (1 - bor[..., None] * .6) + cla * bor[..., None] * .6; cv = cv * (1 - stv[..., None] * .2) + np.array(lin('8A8E74')) * stv[..., None] * .5; hv = np.clip(.5 + stv * .22 - sum(np.exp(-((dd - d0) / .0013) ** 2) for d0 in (.004, .0125, .021, .0295, .038, .0465)) * .14 + nv(9) * .015, 0, 1)
    mv = m_tela('visera', imagen('visera_c', np.clip(srgb(cv), 0, 1)), _flot('visera_h', hv.astype('f4')), None, 8, 4); p.attach(con_uv('visera', V, [(q * K + k, q * K + k + 1, (q + 1) * K + k + 1, (q + 1) * K + k) for q in range(Q - 1) for k in range(K - 1)], VU, mv, solid=.0032, sub=1), 'head')
    # parche de cuero cosido
    mc, nt, b = mat('cuero', Roughness=.62, Specular_IOR_Level=.4); Pw, Ph = 640, 400; X, Y = np.meshgrid(np.linspace(-1, 1, Pw), np.linspace(1, -1, Ph)); ex, ey = (1 - np.abs(X)) * .026, (1 - np.abs(Y)) * .016; bd = np.minimum(ex, ey); rng = np.random.default_rng(4); nn = lambda s: (lambda f: f / f.std())(cv2.GaussianBlur(rng.normal(0, 1, (Ph, Pw)), (0, 0), s)); sp = np.exp(-((bd - .0024) / .0004) ** 2) * ((((np.where(ex < ey, Y * .016, X * .026)) / .0030) % 1) < .7); cc = np.array(lin('9A6B3F'))[None, None] * (1 + .10 * nn(22) + .06 * nn(3))[..., None] * (1 - .45 * np.exp(-(bd / .0012) ** 2))[..., None]; cc = cc * (1 - sp[..., None]) + np.array(lin('D8C29A')) * sp[..., None]
    v = nodo_uv(nt, 'uv'); nt.links.new(tex(nt, imagen('cuero_c', np.clip(srgb(cc), 0, 1)), v).outputs[0], b.inputs['Base Color']); bb = nt.nodes.new('ShaderNodeBump'); bb.inputs['Strength'].default_value = .7; bb.inputs['Distance'].default_value = .0012; nt.links.new(tex(nt, _flot('cuero_h', np.clip(.5 + sp * .3 - np.exp(-((bd - .0024) / .001) ** 2) * .2 + nn(2.5) * .05, 0, 1).astype('f4')), v).outputs[0], bb.inputs['Height']); nt.links.new(bb.outputs[0], b.inputs['Normal'])
    PV, PU = [], []; ca = g(0, .30);
    for i in range(9):
        for j in range(13):
            sx, sy = (j / 12 * 2 - 1), (i / 8 * 2 - 1); q = .985 if abs(sx) == 1 and abs(sy) == 1 else 1; a = sx * q * .026 / .095; e = g(a, .325 + sy * q * .115); n = Vector((math.sin(a), -math.cos(a), .28)).normalized(); PV.append(e + n * .0026); PU.append((j / 12, i / 8))
    p.attach(con_uv('parche', PV, [(i * 13 + j, i * 13 + j + 1, i * 13 + j + 14, i * 13 + j + 13) for i in range(8) for j in range(12)], PU, mc, solid=.0016, sub=1), 'head')
    # botón y ojales
    import bmesh
    def bola(loc, r, sz, m, name):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=r); [setattr(v_, 'co', Vector((v_.co.x, v_.co.y, v_.co.z * sz)) + loc) for v_ in bm.verts]; me = bpy.data.meshes.new(name); bm.to_mesh(me); me.materials.append(m); me.shade_smooth(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.uv_layers.new(name='uv'); p.attach(o, 'head')
    liso, nt, b = mat('gorra_lisa', Roughness=.9); b.inputs['Base Color'].default_value = (*lin('5B6650'), 1); bump(nt, b, 900, .4, .0004, 3, 'Object'); bola(vs[-1] + Vector((0, 0, .0005)), .0068, .55, liso, 'boton')
    neg, _, b = mat('ojal', Roughness=1); b.inputs['Base Color'].default_value = (.006, .007, .005, 1)
    for k in range(6):
        a = (k + .5) * math.pi / 3; e = g(a, .62); n = ((g(a, .62) - Vector((0, YH, ez + .03))).normalized() + Vector((0, 0, .2))).normalized(); u = n.orthogonal().normalized(); w = n.cross(u); tv, tf = [], []
        for i in range(18):
            for j in range(6): A_, B_ = i / 18 * 6.2832, j / 6 * 6.2832; tv.append(e + (u * math.cos(A_) + w * math.sin(A_)) * (.0030 + .0011 * math.cos(B_)) + n * (.0012 + .0008 * math.sin(B_)))
        tf = [(i * 6 + j, i * 6 + (j + 1) % 6, ((i + 1) % 18) * 6 + (j + 1) % 6, ((i + 1) % 18) * 6 + j) for i in range(18) for j in range(6)]; p.attach(mesh_obj('ojal', tv, tf, liso), 'head'); p.attach(mesh_obj('ojal_n', [e + n * .0011 + (u * math.cos(i / 12 * 6.2832) + w * math.sin(i / 12 * 6.2832)) * .0024 for i in range(12)], [tuple(range(12))], neg), 'head')
    # cierre trasero: tira que cruza la abertura
    TV, TF = [], []
    for i in range(25):
        a = math.pi + (i / 24 - .5) * .92; lo, hi_ = g(a, .012), g(a, .135); o_ = Vector((math.sin(a), -math.cos(a), 0)) * .0016; TV += [lo + o_, lo.lerp(hi_, .5) + o_ * 1.5, hi_ + o_]
    TF = [(i * 3 + j, i * 3 + 3 + j, i * 3 + 4 + j, i * 3 + 1 + j) for i in range(24) for j in range(2)]; p.attach(mesh_obj('tira', TV, TF, liso, solid=.0016, sub=1), 'head')
    p.capline = lambda c_: c_[:, 2] - np.array([zb(x) for x in ang(p, c_)])

# ---------- gafas ----------
def gafas(p):
    """Montura negra de pasta con varillas y cristales que reflejan el cielo."""
    from reparto import mesh_obj
    m, nt, b = mat('pasta', Roughness=.22, Coat_Weight=.4, Specular_IOR_Level=.5); b.inputs['Base Color'].default_value = (.012, .010, .009, 1); cr = bpy.data.materials.new('cristal'); cr.use_nodes = True; nt = cr.node_tree; nt.nodes.clear(); ou = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.96, .98, .97, 1); gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.45; lp = nt.nodes.new('ShaderNodeLightPath'); sc = math_(nt, 'MULTIPLY', fr.outputs[0], lp.outputs['Is Camera Ray']); [nt.links.new(a, c) for a, c in ((sc, mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (gl.outputs[0], mx.inputs[2]), (mx.outputs[0], ou.inputs[0]))]
    G = []
    for sd in 'lr':
        e = p.H['eye_' + sd]; sg = 1 if sd == 'l' else -1; c = Vector((e.x + sg * .0015, e.y - .030, e.z - .0055)); N = 56; ring = []
        for k in range(N):
            a = k / N * 2 * math.pi; ca, sa = math.cos(a), math.sin(a); r = 1 / (abs(ca) ** 2.9 + abs(sa) ** 2.9) ** (1 / 2.9); x = ca * .0232 * r; ring.append((x, sa * .0170 * r * (1.0 if sa > 0 else .97), max(0, x * sg) ** 2 * 7))
        V = []; prof = [(.0000, -.0015), (.0029, -.0017), (.0031, .0012), (.0002, .0014)]
        for o, d in prof:
            for x, z, y in ring: n = Vector((x / .0232 ** 2, z / .0170 ** 2)).normalized(); t = .95 if z > .006 else .72; V.append(c + Vector((x + n.x * o * t, y + d, z + n.y * o * t)))
        mesh_obj('aro', V, [(q * N + k, q * N + (k + 1) % N, ((q + 1) % 4) * N + (k + 1) % N, ((q + 1) % 4) * N + k) for q in range(4) for k in range(N)], m, sub=1); G.append(bpy.context.scene.collection.objects[-1]); mesh_obj('lente', [c + Vector((x, y, z)) for x, z, y in ring], [tuple(range(N))], cr, smooth=False); G.append(bpy.context.scene.collection.objects[-1])
        ex = c + Vector((sg * .0250, .0046, .0080)); hd = p.H['head'].y; bv = cuero(p)['bvh']
        def sien(y, z, ex_=.0022): h = bv.ray_cast(Vector((sg * .3, y, z)), Vector((-sg, 0, 0)))[0]; return Vector((sg * (abs(h.x) + ex_), y, z))
        pt = [ex, ex + Vector((sg * .0040, .006, .0002)), sien(e.y + .040, e.z + .0045, .0040), sien(hd - .022, e.z + .0060, .0030), sien(hd + .003, e.z + .0085, .0030)] + [Vector((sg * (abs(q.x)), q.y, q.z)) for q in (sien(hd + .024, e.z + .004, .0030), sien(hd + .035, e.z - .010, .0026), sien(hd + .041, e.z - .026, .0022))]
        pt[1].x = sg * max(abs(pt[1].x), abs(ex.x)); T = []
        for i, q in enumerate(pt): hz = (.0034, .0034, .0030, .0027, .0026, .0026, .0028, .0018)[i]; T += [q + Vector((sg * .0010, 0, hz)), q + Vector((sg * .0010, 0, -hz)), q + Vector((-sg * .0010, 0, -hz)), q + Vector((-sg * .0010, 0, hz))]
        mesh_obj('varilla', T, [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(7) for k in range(4)], m, sub=2); G.append(bpy.context.scene.collection.objects[-1])
    a, b_ = p.H['eye_l'], p.H['eye_r']; y = a.y - .030; T = []
    for i in range(7): f = i / 6 * 2 - 1; q = Vector((f * .0085, y - .0016 + .0004 * abs(f), a.z + .0010 + .0022 * (1 - f * f))); T += [q + Vector((0, -.0011, .0016)), q + Vector((0, -.0011, -.0014)), q + Vector((0, .0011, -.0014)), q + Vector((0, .0011, .0016))]
    mesh_obj('puente', T, [(i * 4 + k, i * 4 + (k + 1) % 4, i * 4 + 4 + (k + 1) % 4, i * 4 + 4 + k) for i in range(6) for k in range(4)], m, sub=1); G.append(bpy.context.scene.collection.objects[-1])
    for o in G: o['bone'] = 'head'; p.objs2.append(o)
