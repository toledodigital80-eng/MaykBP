"""Cielos fotográficos (Poly Haven, CC0): recortes de panorámicas proyectados con la cámara de cada plano y con deriva de nubes."""
import cv2, os, math, numpy as np
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/cielos'); _im = {}
REC = dict(amanecer=(150, 272, 4, 52), dia=(160, 208, 10, 58), dia2=(258, 314, 24, 60), tarde=(250, 352, 4, 52), ocaso=(168, 294, 0, 56), noche=(196, 290, 22, 60))      # acimut y elevación del recorte
# plano: recorte, acimut en el centro, elevación en el horizonte, aumento, deriva (grados/s), color (b, g, r), gamma
CI = dict(A1=('amanecer', 204, 5, 1.7, .5, (.80, .97, 1.10), .70), A2=('amanecer', 196, 7, 1.7, .5, (.80, .97, 1.10), .70), B1=('dia', 184, 13, 2.0, .6, (1, 1, 1), .92), B2=('dia', 186, 15, 2.4, .6, (1, 1, 1), .92), B3=('dia', 178, 18, 2.4, .6, (1, 1, 1), .92),
          C2=('tarde', 292, 8, 2.2, .6, (.93, 1.0, 1.07), .74), C3=('tarde', 276, 10, 2.2, .6, (.93, 1.0, 1.07), .74), D1=('dia2', 287, 25, 1.7, .6, (.98, 1, 1.02), .88), D2=('dia2', 279, 27, 1.9, .6, (.98, 1, 1.02), .88), D3=('dia2', 291, 26, 1.9, .6, (.98, 1, 1.02), .88), D4=('dia', 184, 17, 2.2, .6, (1, 1, 1), .90),
          F=('ocaso', 236, 1.5, 2.1, .35, (.70, .92, 1.06), 1.0))
CI['MANOS'] = CI['D3']
def foto(n):
    if n not in _im: _im[n] = cv2.imread(f'{A}/{n}.jpg').astype('f4') / 255
    return _im[n]
def rejilla(P, e, w, h):
    """Grados de cada píxel respecto al centro del plano y sobre el horizonte. P: ficha del plano; e: altura de los ojos."""
    sh = (e - P['hc']) / P['H'] - .5 + P['f']; X = (((np.arange(w) + .5) / w - .5) * P['H'] * 9 / 16 / P['d']).astype('f4'); Y = ((.5 - (np.arange(h) + .5) / h + sh) * P['H'] / P['d']).astype('f4'); return np.meshgrid(np.degrees(np.arctan(X)), np.degrees(np.arctan(Y)))
def muestra(n, az0, e0, k, dx, el):
    a0, a1, b0, b1 = REC[n]; im = foto(n); h, w = im.shape[:2]; return cv2.remap(im, ((az0 + dx * k - a0) / (a1 - a0) * w).astype('f4'), ((b1 - (e0 + np.maximum(el, 0) * k)) / (b1 - b0) * h).astype('f4'), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
def cielo(k, P, e, t, w, h, u=None):
    """Imagen BGR 0..1 del cielo del plano k en el instante t."""
    dx, el = rejilla(P, e, w, h); tt = t - P['t'][0]
    if k != 'C1': n, az0, e0, z, dr, col, g = CI[k]; return np.clip(muestra(n, az0 + dr * z * tt, e0, z, dx, el), 1e-4, 1) ** g * np.array(col, 'f4')
    # día y noche acelerados: nubes que corren, ocaso y estrellas
    f = (min(max((t - 13.0) / 2.5, 0), 1) * 2 + .12) % 1; d = f / .68; s = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(min(max((x - a) / (b - a), 0), 1)); D = muestra('dia', 168 + 13 * tt, 14, 2.0, dx, el) ** .9; O = muestra('ocaso', 205 + 12 * tt, 2, 2.0, dx, el) * np.array((.80, .93, 1.04), 'f4'); N = np.clip(muestra('noche', 236 + 6 * tt, 26, 2.2, dx, el) * 2.2, 0, 1) + np.array((.17, .085, .045), 'f4') * (1.1 - el / 40)[..., None]
    if d < 1: q = math.sin(d * math.pi); a = s(.30, .72, q); n = 1 - s(0, .30, q); c = D * a + O * (1 - a); return c * (1 - n * .8) + N * n * .8
    return N
def pon(rgba, k, P, e, t):
    """Pone el cielo detrás de un fondo BGRA (0..255) -> BGR 0..255."""
    a = rgba[..., 3:].astype('f4') / 255; h, w = a.shape[:2]; return rgba[..., :3].astype('f4') * a + np.clip(cielo(k, P, e, t, w, h), 0, 1) * 255 * (1 - a)
