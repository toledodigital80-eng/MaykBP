"""Cielos fotográficos (Poly Haven, CC0): recortes de panorámicas proyectados con la cámara de cada plano y con deriva de nubes."""
import cv2, os, math, numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/cielos'); _im = {}
REC = dict(amanecer=(150, 272, 4, 52), dia=(160, 208, 10, 58), dia2=(258, 314, 24, 60), tarde=(250, 352, 4, 52), ocaso=(168, 294, 0, 56), noche=(196, 290, 22, 60))      # acimut y elevación del recorte
# plano: recorte, acimut en el centro, elevación en el horizonte, aumento, deriva (grados/s), color (b, g, r), gamma
AL = ((1.06, .97, .98), (.86, .89, 1.09)); CI = dict(A1=('amanecer', 204, 5, 1.7, .5, AL, .78), A2=('amanecer', 196, 7, 1.7, .5, AL, .78), B1=('dia', 184, 13, 2.0, .6, (1, 1, 1), .92), B2=('dia', 186, 15, 2.4, .6, (1, 1, 1), .92), B3=('dia', 178, 18, 2.4, .6, (1, 1, 1), .92),
          C2=('tarde', 292, 8, 2.2, .6, (.93, 1.0, 1.07), .74), C3=('tarde', 276, 10, 2.2, .6, (.93, 1.0, 1.07), .74), D1=('dia2', 287, 25, 1.7, .6, (.98, 1, 1.02), .88), D2=('dia2', 279, 27, 1.9, .6, (.98, 1, 1.02), .88), D3=('dia2', 291, 26, 1.9, .6, (.98, 1, 1.02), .88), D4=('dia', 184, 17, 2.2, .6, (1, 1, 1), .90),
          F=('ocaso', 236, 1.5, 2.1, .35, ((.92, .90, .98), (.80, .93, 1.05)), 1.06))
CI['MANOS'] = CI['D3']; suave = lambda x, k=.72: np.where(x > k, k + (1 - k) * (1 - np.exp(-(x - k) / (1 - k))), x).astype('f4'); s_ = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(max((x - a) / (b - a), 0), 1))
def foto(n):
    if n not in _im:
        a = _im[n] = cv2.imread(f'{A}/{n}.jpg').astype('f4') / 255
        if n == 'ocaso': a[..., 0] = np.maximum(a[..., 0], .66 * np.minimum(a[..., 1], a[..., 2]) ** 2.5)      # la foto trae las nubes quemadas en amarillo puro
    return _im[n]
def rejilla(P, e, X, Y):
    """Grados respecto al centro del plano y sobre el horizonte. X, Y: posición 0..1 en el encuadre; e: altura de los ojos."""
    sh = (e - P['hc']) / P['H'] - .5 + P['f']; k = 180 / math.pi; return np.arctan((X - .5) * float(P['H'] * 9 / 16 / P['d'])) * k, np.arctan((.5 + sh - Y) * float(P['H'] / P['d'])) * k
def muestra(n, az0, e0, k, dx, el):
    a0, a1, b0, b1 = REC[n]; im = foto(n); h, w = im.shape[:2]; return cv2.remap(im, ((az0 + dx * k - a0) / (a1 - a0) * w).astype('f4'), ((b1 - (e0 + np.maximum(el, 0) * k)) / (b1 - b0) * h).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def cielo(k, P, e, t, X, Y):
    """Cielo del plano k en el instante t: BGR 0..1."""
    dx, el = rejilla(P, e, X, Y); tt = t - P['t'][0]
    if k != 'C1': 
        n, az0, e0, z, dr, col, g = CI[k]; c = cv2.pow(np.clip(muestra(n, az0 + dr * z * tt, e0, z, dx, el), 1e-4, 1), g)
        if isinstance(col[0], tuple): q = np.clip(el / 24, 0, 1)[..., None]; col = np.array(col[1], 'f4') * (1 - q) + np.array(col[0], 'f4') * q
        c = c * np.array(col, 'f4'); l = c.mean(-1, keepdims=True); return np.clip(suave(c + (l - c) * np.clip((l - .70) * 1.6, 0, .55)), 0, 1)
    # día y noche acelerados: nubes que corren, ocaso y estrellas
    f = (min(max((t - 13.0) / 2.5, 0), 1) * 2 + .12) % 1; q = math.sin(min(f / .68, 1) * math.pi); a = s_(.30, .72, q); n = 1 - s_(0, .30, q) if f < .68 else 1.; z = 0
    if n < 1: D = cv2.pow(np.clip(muestra('dia', 168 + 13 * tt, 14, 2.0, dx, el), 1e-4, 1), .9); z = D * a + muestra('ocaso', 205 + 12 * tt, 2, 2.0, dx, el) * np.array((.80, .93, 1.04), 'f4') * (1 - a)
    if n > 0: N = cv2.GaussianBlur(np.clip(muestra('noche', 236 + 6 * tt, 26, 2.2, dx, el) * 2.0, 0, 1), (0, 0), .8) + np.array((.25, .135, .075), 'f4') * np.clip(1.1 - el / 40, 0, 2)[..., None]; z = z * (1 - n) + N * n
    return np.clip(z, 0, 1)
def medio(k, P, e, t):
    """Color medio del cielo visible, en luz lineal RGB: es el fondo liso que ve la cámara al renderizar."""
    X, Y = np.meshgrid(np.linspace(0, 1, 27, dtype='f4'), np.linspace(0, 1, 48, dtype='f4')); c = cielo(k, P, e, t, X, Y)[rejilla(P, e, X, Y)[1] > 1]; return tuple(float(x) for x in ((c ** 2.2).mean(0) * .72)[::-1])
