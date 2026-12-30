"""Une fondo, cielo, personajes y ambiente a 1080x1920 y 30 fps. Uso: python componer.py [A1,B1...] -> out/v/<plano>.mp4; «unir» monta ../proyecto/assets/animacion.mp4"""
import cv2, glob, math, os, random, re, subprocess, sys, numpy as np
import cielos
H = os.path.dirname(os.path.abspath(__file__)); O = os.environ.get('SALIDA', H + '/out'); W, Hh = 1080, 1920; FIN = 36.1; cv2.setNumThreads(int(os.environ.get('HILOS', '2')))
# plano: inicio, fin, zoom ini, zoom fin, centro del zoom (x, y), temblor, viento (px)
P = dict(A1=(0, 2.5, 1.02, 1.09, .5, .5, 3, 2.4), A2=(2.5, 4.6, 1.02, 1.07, .5, .56, 4, 4.5), B1=(4.6, 7.5, 1.02, 1.08, .52, .55, 4, 3), B2=(7.5, 10.6, 1.02, 1.09, .5, .5, 5, 4), B3=(10.6, 13.0, 1.02, 1.08, .52, .55, 4, 5), C1=(13.0, 15.5, 1.02, 1.06, .5, .5, 1, 5), C2=(15.5, 16.8, 1.03, 1.07, .55, .55, 4, 4.5), C3=(16.8, 18.0, 1.02, 1.06, .5, .52, 3, 5),
         D1=(18.0, 20.2, 1.02, 1.05, .5, .5, 4, 2.6), D2=(20.2, 21.3, 1.02, 1.05, .5, .55, 4, 5), D3=(21.3, 22.5, 1.02, 1.06, .53, .62, 4, 2.8), D4=(22.5, 23.7, 1.03, 1.06, .5, .55, 4, 4.5), E=(23.7, 28.2, 1.0, 1.0, .5, .5, 0, 0), F=(28.2, FIN, 1.10, 1.01, .5, .72, 1.5, 2.6))
LUZ = dict(A1=1.12, A2=1.08, B1=1.08, B2=1.04, B3=1.04, C2=1.10, C3=1.10, D1=1.04, D3=1.04)         # aclarado por plano
def fichas():
    """Cámara de cada plano, leída de planos.py sin cargar Blender."""
    s = open(H + '/planos.py').read(); s = s[s.index('CUTS = dict('):]; return eval(s[7:s.index('\n)\n') + 2])
CUTS = fichas(); rd = lambda f, m=cv2.IMREAD_COLOR: cv2.imread(f, m); num = lambda f: int(re.findall(r'(\d+)\.png$', f)[0])
def pipe(args): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', *args], stdin=subprocess.PIPE)
def des(a, s, r=1):
    """Desenfoque gaussiano rápido, a 1/r de tamaño."""
    if r == 1: return cv2.GaussianBlur(a, (0, 0), s)
    h, w = a.shape[:2]; return cv2.resize(cv2.GaussianBlur(cv2.resize(a, (w // r, h // r), interpolation=cv2.INTER_AREA), (0, 0), s / r), (w, h), interpolation=cv2.INTER_LINEAR)
def leaf(im, x, y, s, a, flip, col, blur):
    """Hoja de almendro (lanceolada, algo curvada, con nervio) que gira al caer."""
    q = []; an = .24 * (.30 + .70 * abs(flip)); cv = .16 * math.sin(a * 2 + s)
    for sg in (1, -1): q += [((u * 2 - 1) * s, sg * math.sin(math.pi * u ** .85) ** .9 * s * an + cv * s * (1 - (u * 2 - 1) ** 2)) for u in (np.linspace(0, 1, 15) if sg > 0 else np.linspace(1, 0, 15))]
    R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); q = np.array(q) @ R.T + (x, y); r = int(s * 1.4 + 12); x0, y0 = int(x) - r, int(y) - r
    if x0 < 0 or y0 < 0 or x0 + 2 * r > W or y0 + 2 * r > Hh: return
    m = np.zeros((2 * r, 2 * r), 'f4'); cv2.fillPoly(m, [np.round((q - (x0, y0)) * 8).astype(int)], 1, cv2.LINE_AA, 3); n = np.zeros_like(m); cv2.polylines(n, [np.round(((q[:15] + q[15:][::-1]) / 2 - (x0, y0)) * 8).astype(int)], False, 1, 1, cv2.LINE_AA, 3); m, n = cv2.GaussianBlur(m, (0, 0), blur)[..., None], cv2.GaussianBlur(n, (0, 0), max(blur * .7, .6))[..., None]; im[y0:y0 + 2 * r, x0:x0 + 2 * r] = im[y0:y0 + 2 * r, x0:x0 + 2 * r] * (1 - m) + np.array(col) * (.86 + .26 * flip) * (1 + .5 * n) * m
def mota(im, x, y, r, a):
    """Mota de polvo desenfocada que brilla con la luz que tiene detrás."""
    q = int(r * 2 + 4); x0, y0 = int(x) - q, int(y) - q
    if x0 < 0 or y0 < 0 or x0 + 2 * q > W or y0 + 2 * q > Hh: return
    m = np.zeros((2 * q, 2 * q), 'f4'); cv2.circle(m, (int((x - x0) * 16), int((y - y0) * 16)), int(r * 16), 1, -1, cv2.LINE_AA, 4); z = im[y0:y0 + 2 * q, x0:x0 + 2 * q]; l = z.mean() / 255; im[y0:y0 + 2 * q, x0:x0 + 2 * q] = z + (np.array((205, 232, 255), 'f4') - z) * (cv2.GaussianBlur(m, (0, 0), max(r * .22, .7)) * a * min(l * l * 3.2, 1))[..., None]
rng = np.random.default_rng(1); GR = [cv2.resize(rng.normal(0, 1, (Hh * 2 // 3, W * 2 // 3)).astype('f4'), (W, Hh), interpolation=cv2.INTER_CUBIC) for _ in range(7)]
yy, xx = np.mgrid[0:Hh, 0:W].astype('f4'); VG = (1 - .22 * np.clip(((xx / W - .5) ** 2 * 1.6 + (yy / Hh - .5) ** 2) * 2.2 - .12, 0, 1)).astype('f4')[..., None]
ND = np.clip((yy[:, :1] - 620) / 710, 0, 1); ND = (.53 + .47 * ND * ND * (3 - 2 * ND))[..., None]      # filtro degradado del cierre: cielo más oscuro sin perder el color, para que el texto se lea
ruido = lambda a, h, w: cv2.resize(rng.uniform(-1, 1, (a, max(a * 9 // 16, 2))).astype('f4'), (w, h), interpolation=cv2.INTER_CUBIC)
def color(a, i, k):
    """Acabado: halo en las luces, contraste suave, tono cálido y grano."""
    g = des(np.clip(a - 165, 0, 90), 26, 4); a = a + g * .42; b = cv2.GaussianBlur(a, (0, 0), 1.3); a = np.clip(a + (a - b) * .45, 0, 255) / 255; e = LUZ.get(k, 1)
    if e != 1: a = 1 - cv2.pow(1 - np.clip(a, 0, .9999), e)
    l = a.mean(-1, keepdims=True); a = l + (a - l) * 1.0; a = a * (1 + (np.array((.965, 1.0, 1.025), 'f4') - 1) * np.clip(l * 1.6, 0, 1)); a = np.clip(a, 0, 1); a = a + (a * a * (3 - 2 * a) - a) * .16; return np.clip((a * (VG * ND if k == 'F' else VG) + GR[i % 7][..., None] * (.013 - .006 * l)) * 255, 0, 255).astype('u1')
def tez(c):
    """Piel algo menos anaranjada: solo toca los tonos carne de la capa de personajes (premultiplicada)."""
    x = c[..., :3]; h = cv2.cvtColor(np.clip(x / 255, 0, 1).astype('f4'), cv2.COLOR_BGR2HSV); w = (np.clip((16 - np.abs(h[..., 0] - 20)) / 9, 0, 1) * np.clip((h[..., 1] - .12) / .15, 0, 1))[..., None]; l = (x @ np.array((.0722, .7152, .2126), 'f4'))[..., None]
    c[..., :3] = np.clip(l + (x - l) * (1 - .10 * w) + l * w * np.array((.0084, -.0021, .0014), 'f4'), 0, 255); return c
def dorado(a):
    """Hojas al atardecer: del verde lima al dorado, a juego con el cielo."""
    H, S, V = cv2.split(cv2.cvtColor(np.clip(a / 255, 0, 1).astype('f4'), cv2.COLOR_BGR2HSV)); w = cv2.GaussianBlur(np.clip((H - 42) / 14, 0, 1) * np.clip((140 - H) / 30, 0, 1) * np.clip((S - .18) / .2, 0, 1), (0, 0), 1.2)
    return cv2.cvtColor(cv2.merge((H - 19 * w * np.clip((H - 30) / 40, 0, 1), S * (1 - .10 * w), V * (1 - .14 * w))), cv2.COLOR_HSV2BGR) * 255
def repasa(a, hj):
    """Fondo del atardecer: fuera los destellos blancos de un par de píxeles en las hojas (hj) y el hilo de luz al pie de la colina."""
    u = np.clip(a, 0, 255).astype('u1'); m = cv2.medianBlur(u, 7).astype('f4'); w = np.clip((a.min(-1) - m.min(-1) - 34) / 20, 0, 1) * (hj > .5); w = cv2.GaussianBlur(cv2.dilate(w, np.ones((3, 3))), (0, 0), .6)[..., None]; a = a + (m - a) * w
    z = (slice(1468, 1494), slice(490, 640)); o = cv2.morphologyEx(u[z], cv2.MORPH_OPEN, np.ones((9, 1), 'u1')).astype('f4'); w = np.clip((a[z].min(-1) - o.min(-1) - 9) / 4, 0, 1); w = cv2.GaussianBlur(cv2.dilate(w, np.ones((3, 3))), (0, 0), .8) * (cv2.dilate(hj[z], np.ones((3, 3))) < .1); a[z] += (o - a[z]) * w[..., None]; return a
RAY = .0243, .20, .37      # haz de mediodía: detalle, velo y opacidad. Son fijos para que de noche los rayos salgan más tenues que de día
def rayos(a, fs):
    """Oficina: suma los rayos de sol que cruzan el aire (e1.py rayos), promediados con sus vecinos (fs: antes, ahora y después) para que el grano no tiemble.
    Solo los haces, reforzados; el velo general se quita para no lavar el contraste."""
    h = cv2.GaussianBlur(sum(rd(f, cv2.IMREAD_UNCHANGED)[..., :3].astype('f4') * w for f, w in zip(fs, (.25, .5, .25))) / 65535, (0, 0), 1.0); m = h.mean(-1); b = cv2.GaussianBlur(m, (0, 0), 16); c = h.reshape(-1, 3).mean(0) ** 1.5; r = np.clip((m - b * .93) / RAY[0], 0, 1) * np.clip(b / RAY[1], 0, 1) * RAY[2]
    return 255 - (255 - a) * (1 - np.clip(cv2.resize(r, (W, Hh), interpolation=cv2.INTER_CUBIC), 0, 1)[..., None] * (c / max(c.max(), 1e-6)).astype('f4'))
TEL = dict(B2=((.262, .480, .376, .530), (.262, .530, .385, .600), (.300, .5945, .352, .618)), B3=((.140, .590, .290, .728), (.165, .690, .262, .722)))         # zonas de la pantalla y, la última, la esquina que asoma tras la muñeca
def telefono(a, k):
    """Con el móvil en la oreja no se ve la pantalla encendida: la palma la cubre. También borra la esquina que atraviesa la muñeca."""
    h, w = a.shape[:2]; o = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); B = lambda m, r: cv2.GaussianBlur(m, (0, 0), r)[..., None]; M = []
    for j, (x0, y0, x1, y1) in enumerate(TEL[k]):
        m = np.zeros((h, w), 'u1'); z = (slice(int(y0 * h), int(y1 * h)), slice(int(x0 * w), int(x1 * w))); c = a[z]; G, R = c[..., 1], c[..., 2]; m[z] = (c[..., 3] > 20) & (((R > 120) & (G > .9 * R) | (R < 45)) if j == len(TEL[k]) - 1 else (R > 165) & (G > R - 12)); M.append(m)
    # quita solo la esquina suelta: ni lo que toca el borde de la zona ni el cuello de la camisa (línea cu)
    n, L, st, ce = cv2.connectedComponentsWithStats(M.pop()); cu = dict(B2=(370, 1177, 1.125), B3=(231, 1399, .64))[k]; e = np.isin(L, [i for i in range(1, n) if st[i, 4] > 5 and (ce[i][0] / w * 1080 - cu[0]) * cu[2] + ce[i][1] / h * 1920 - cu[1] < -14 and st[i, 0] > x0 * w + 1 and st[i, 1] > y0 * h + 1 and st[i, 0] + st[i, 2] < x1 * w - 1 and st[i, 1] + st[i, 3] < y1 * h - 1]).astype('u1'); e = B(cv2.dilate(e, o(5)).astype('f4'), .7); m = cv2.dilate(cv2.morphologyEx(np.maximum.reduce(M), cv2.MORPH_CLOSE, o(7)), o(7)); y, x = np.nonzero(m)
    if len(y): z = (slice(max(y.min() - 14, 0), y.max() + 14), slice(max(x.min() - 14, 0), x.max() + 14)); c = np.clip(a[z][..., :3], 0, 255).astype('u1'); q = cv2.GaussianBlur(cv2.inpaint(c, m[z], 4, cv2.INPAINT_TELEA).astype('f4'), (0, 0), 1.6); f = B(m[z].astype('f4'), .8); a[z][..., :3] = a[z][..., :3] * (1 - f) + q * f
    a[..., 3:] = a[..., 3:] * (1 - e); return a
def sombra(a):
    """D1: el suelo recoge la sombra de quien camina, pero también las que ya trae el fondo (piedras, gomas) y el canto del recuadro. Deja solo la suya."""
    al = a[..., 3]; n = (a[..., :3].max(-1) < 4) & (al < 250); q = cv2.dilate((~n).astype('u1'), np.ones((15, 15), 'u1')) > 0; q[1200:] = False; n &= ~q; w = n.astype('f4')
    g = np.clip((cv2.GaussianBlur(al * w, (0, 0), 7) / np.maximum(cv2.GaussianBlur(w, (0, 0), 7), .05) - 28) / 32, 0, 1); a[..., 3] = np.where(n, al * g * g * (3 - 2 * g), al); return a
def limpia(a):
    """Color premultiplicado (sin halos), borde suave y pelo oscuro sin grano ni reflejo azul del cielo."""
    a[..., :3] *= a[..., 3:] / 255; a = tez(a); B = lambda x, r: cv2.GaussianBlur(x, (0, 0), r); al = a[..., 3] / 255; r = np.abs(al - cv2.medianBlur(al, 3)); g = np.clip(B(r, 2.2) * 9 - .25, 0, 1)[..., None]
    a = a + (cv2.medianBlur(a, 3) - a) * np.clip(r * 4, 0, 1)[..., None]; a = a * (1 - g) + B(a, 1.8) * g; al = a[..., 3] / 255; h = B(al, 1.7); e = np.clip(5 * h * (1 - h), 0, 1)[..., None]      # g: zonas con grano (pelo fino, cristal de las gafas)
    v = B(a[..., :3].max(-1), 2.5) / np.maximum(B(a[..., 3], 2.5), 1); d = np.clip((.46 - v) / .14, 0, 1)[..., None]; a = a * (1 - e) + (B(a, .85) * (1 - d) + B(a, 1.45) * d) * e
    x = a[..., :3]; az = np.clip((x[..., 0] - x[..., 2]) / np.maximum(x[..., 0], 8) * 4 - .3, 0, 1) * np.clip(2.6 - 2.6 * des(al, 12, 4), 0, 1); l = (x @ np.array((.0722, .7152, .2126), 'f4'))[..., None]; a[..., :3] = x + (l * np.array((1.0, .97, .98), 'f4') - x) * (az[..., None] * d * .85); return a
class Plano:
    def __init__(s, k, prueba=False):
        s.k = k; s.t0, s.t1, *s.z = P[k]; s.n = round(s.t1 * 30) - round(s.t0 * 30); r = random.Random(k)
        s.hojas = [(r.random() * W, r.random() * Hh, r.uniform(13, 30), r.random() * 6, r.uniform(1.5, 3.6), r.uniform(230, 430), r.uniform(.8, 3.2)) for _ in range({'C1': 26, 'C2': 9, 'C3': 5, 'D1': 7, 'F': 4}.get(k, 0))]
        s.motas = [(r.random() * W, r.random() * Hh, r.uniform(1.0, 5.5) ** 1.15, r.random() * 6, r.uniform(-14, 26), r.uniform(-20, 9), r.uniform(.15, .5)) for _ in range({'E': 95, 'A2': 16, 'C2': 16, 'C3': 14, 'F': 26, 'A1': 14, 'B1': 8, 'B2': 8, 'B3': 8, 'D2': 8, 'D4': 8}.get(k, 0))]
        if k == 'E':
            s.e, s.r = (sorted(glob.glob(f'{O}/{d}/*.png')) for d in ('e1', 'rayos'))
            if len(s.r) != len(s.e) and not prueba: raise SystemExit(f'oficina: {len(s.e)} fotogramas y {len(s.r)} de rayos')
            return
        s.cam = CUTS[k]; s.ojo = float(open(f'{O}/ojo_{k}.txt').read()); m = rd(f'{O}/masc_{k}.png').astype('f4') / 255; s.a = 1 - m[..., 0]; hj, tr = m[..., 1], m[..., 2]; u = m.shape[1] / 1080; s.hj = hj; s.g = np.clip(des(hj, 14 * u) * 1.6, 0, 1) * (1 - .8 * np.clip(des(tr, 6 * u) * 1.5, 0, 1))
        s.pl = {num(f): f for f in glob.glob(O + '/placa_C1/*.png')} if k == 'C1' else {0: f'{O}/placa_{k}.png'}; s.cache = {}; fs = {num(f): f for f in glob.glob(f'{O}/capa_{k}/*.png') if re.search(r'/\d+\.png$', f)}; L = [int(x) for x in open(f'{O}/capa_{k}/lista.txt').read().split()]
        if prueba: L = [i for i in L if i in fs]
        if set(L) - set(fs): raise SystemExit(f'faltan {len(set(L) - set(fs))} fotogramas de {k}')
        s.cp = {i: fs[i] for i in L}; s.L = L; s.cc = {}; s.fi = [ruido(a, 96, 54) for a in (6, 9, 7, 11)]; s.fl = ruido(40, 240, 135); s.prueba = prueba
    def _placa(s, j):
        if j not in s.cache:
            a = rd(s.pl[j]).astype('f4'); a = repasa(dorado(a), s.hj) if s.k == 'F' else a; al = s.a if s.a.shape == a.shape[:2] else cv2.resize(s.a, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA); w = np.clip(1 - al * 12, 0, 1); s.cache = {q: v for q, v in s.cache.items() if abs(q - j) <= 2}; s.cache[j] = (a, (a * w[..., None]).sum((0, 1)) / max(w.sum(), 1e-3) if w.sum() > 50 else None)
        return s.cache[j]
    def camara(s, i):
        """Zoom y pulso de la cámara: x' = z·x + b, en píxeles del vídeo."""
        z0, z1, cx, cy, tb, _ = s.z; t = i / 30; u = i / max(s.n - 1, 1); e = u if s.k != 'F' else u * u * (3 - 2 * u); z = z0 + (z1 - z0) * e; f = lambda w, o: math.sin(t * w + o) + .5 * math.sin(t * w * 2.3 + o * 2); return z, cx * W * (1 - z) + tb * f(1.7, len(s.k) + ord(s.k[-1])), cy * Hh * (1 - z) + tb * f(2.1, ord(s.k[0]))
    def fondo(s, i):
        z, bx, by = s.camara(i); t = i / 30; X = (xx + .5 - bx) / (z * W); Y = (yy + .5 - by) / (z * Hh); A = s.z[5]; f1, f2, f3, f4 = s.fi; gu = .62 + .38 * math.sin(t * .8 + s.t0) + .2 * math.sin(t * 2.1 + 2 * s.t0); v = 2.2 if s.k == 'C1' else 1; up = lambda a: cv2.resize(a, (W, Hh), interpolation=cv2.INTER_CUBIC)
        dx = A * gu * (.62 * np.sin(2.3 * v * t + 5 * f1) + .38 * np.sin(4.6 * v * t + 8 * f2)); dy = .42 * A * gu * np.sin(3.1 * v * t + 6 * f3); fx = .24 * A * np.sin(9.5 * t + 15 * s.fl); g = cv2.remap(s.g, X * s.g.shape[1] - .5, Y * s.g.shape[0] - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); Xv, Yv = X + (up(dx) + up(fx)) * g / W, Y + (up(dy) - .6 * up(fx)) * g / Hh
        js = sorted(s.pl); j0 = max([j for j in js if j <= i], default=js[0]); j1 = min([j for j in js if j >= i], default=js[-1]); q = 0 if j1 == j0 else (i - j0) / (j1 - j0); r = 0; al = cv2.remap(s.a, Xv * s.a.shape[1] - .5, Yv * s.a.shape[0] - .5, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[..., None]; S = cielos.cielo(s.k, s.cam, s.ojo, s.t0 + t, X, Y) * 255
        for j, w in ((j0, 1 - q), (j1, q)):
            if w > 0: a, c0 = s._placa(j); b = cv2.remap(a, Xv * a.shape[1] - .5, Yv * a.shape[0] - .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); r = r + (b + (S - (c0 if c0 is not None else S)) * (1 - al)) * w
        return np.clip(r, 0, 255)
    def _capa(s, j):
        if j not in s.cc: s.cc = {q: v for q, v in s.cc.items() if abs(q - j) <= 5}; a = rd(s.cp[j], cv2.IMREAD_UNCHANGED).astype('f4'); s.cc[j] = limpia(telefono(a, s.k) if s.k in TEL else sombra(a) if s.k == 'D1' else a)
        return s.cc[j]
    def capa(s, i):
        """Capa de personajes en i; entre dos calculados casi iguales, interpola con flujo óptico."""
        if i in s.cp: return s._capa(i)
        j0, j1 = max(j for j in s.L if j < i), min(j for j in s.L if j > i); return s.entre(s._capa(j0), s._capa(j1), (i - j0) / (j1 - j0))
    def entre(s, a, b, q):
        gr = lambda c: np.clip(c[..., :3].mean(-1) + 128 * (1 - c[..., 3] / 255), 0, 255).astype('u1'); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); ga, gb = gr(a), gr(b); f, r = D.calc(ga, gb, None), D.calc(gb, ga, None); h, w = ga.shape; gy, gx = np.mgrid[0:h, 0:w].astype('f4')
        f0 = -(1 - q) * q * f + q * q * r; f1 = (1 - q) ** 2 * f - q * (1 - q) * r; m = lambda c, u: cv2.remap(c, gx + u[..., 0], gy + u[..., 1], cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); return m(a, f0) * (1 - q) + m(b, f1) * q
    def cuadro(s, i, final=True):
        t = i / 30
        if s.k == 'E': a = rayos(cv2.resize(rd(s.e[i]).astype('f4'), (W, Hh), interpolation=cv2.INTER_LANCZOS4), [s.r[min(max(j, 0), s.n - 1)] for j in (i - 1, i, i + 1)])
        else:
            a = s.fondo(i); lum = a[600:1500].mean() / 110; vuela = lambda hs: [leaf(a, (x + math.sin(t * w_ + ph) * 45 + t * 90) % W, (y + t * v) % Hh, r, ph + math.sin(t * w_) * 1.2, math.cos(t * w_ * 1.7 + ph), tuple(q * min(max(lum, .45), 1.1) for q in (52, 142, 196)), bl) for x, y, r, ph, w_, v, bl in hs]; vuela(s.hojas if s.k in ('C2', 'C3') else s.hojas[::2]); z, bx, by = s.camara(i); c = s.capa(i); h, w = c.shape[:2]; e = W / w; M = np.float32([[z * e, 0, bx + (z * e - 1) / 2], [0, z * e, by + (z * e - 1) / 2]]); c = np.clip(cv2.warpAffine(c, M, (W, Hh), flags=cv2.INTER_LANCZOS4 if e > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT), 0, 255); al = c[..., 3:] / 255
            en = des(a, 22, 4) * al * np.clip(1 - 1.25 * des(al[..., 0], 5)[..., None], 0, 1) * .30; a = np.minimum(c[..., :3], 255 * al) + a * (1 - al); a = a + en * (1 - a / 255)      # la luz del fondo muerde un poco el borde
            if s.k not in ('C2', 'C3'): vuela(s.hojas[1::2])
        for x, y, r, ph, vx, vy, o in s.motas: Y = (y + t * vy + 12 * math.sin(t * .7 + ph * 2)) % Hh; mota(a, (x + t * vx + 16 * math.sin(t * .9 + ph)) % W, Y, r, o * (.55 + .45 * math.sin(t * 1.6 + ph * 3)) * (1 if s.k == 'E' else min(max((Y - (1050 if s.k == 'F' else 700)) / 300, 0), 1)))      # en el cielo no se ven motas
        return color(a, i, s.k) if final else a
def plano(k):
    s = Plano(k); q = pipe(['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{Hh}', '-r', '30', '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-crf', '11', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{O}/v/{k}.mp4'])
    for i in range(s.n): q.stdin.write(s.cuadro(i).tobytes())
    q.stdin.close(); q.wait(); print(k, s.n, flush=True)
if __name__ == '__main__':
    os.makedirs(O + '/v', exist_ok=True); ks = [] if 'unir' in sys.argv else sys.argv[1].split(',') if len(sys.argv) > 1 else list(P); [plano(k) for k in ks]
    if len(sys.argv) < 2 or not ks:
        open(O + '/v/lista.txt', 'w').write(''.join(f"file '{k}.mp4'\n" for k in P)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', O + '/v/lista.txt', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-g', '15', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', H + '/../proyecto/assets/animacion.mp4'], check=True)
