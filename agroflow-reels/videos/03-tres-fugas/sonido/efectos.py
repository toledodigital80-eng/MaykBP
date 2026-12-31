"""Sonidos del vídeo 3, hechos con código: tiza, agua, grifo, borrador, tapones y pizarra que sube.
Lee ../tiempos.json y ../sucesos.json (cada trazo con su hora) y escribe efectos.wav y agua.wav, 48 kHz estéreo.
No se usa ninguna grabación, salvo el golpe de madera de los tapones (VCSL, CC0)."""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter
AQUI = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('LIB', os.path.expanduser('~/lemo-opuscar')); sys.path.insert(0, LIB)
from core.audio import sampler as S
SR = 48000; T = json.load(open(f'{AQUI}/../tiempos.json')); E = json.load(open(f'{AQUI}/../sucesos.json')); DUR = T['dur']; N = int(round(DUR * SR))
az = np.random.default_rng(303); S.seed(303)
seg = lambda d: np.arange(int(round(d * SR))) / SR
ruido = lambda d: az.standard_normal(int(round(d * SR)))
filt = lambda x, f, k, o=2: sosfilt(butter(o, f, k, fs=SR, output='sos'), x)
banda = lambda x, a, b, o=2: filt(x, [a, b], 'band', o)
def borde(x, a=.004, b=.02):
    n = len(x); i, j = min(int(a * SR), n // 2), min(int(b * SR), n // 2); x = x.copy()
    if i: x[:i] *= np.linspace(0, 1, i)
    if j: x[n - j:] *= np.linspace(1, 0, j)
    return x
def pon(B, x, t, g=1., pan=0.):
    i = int(round(t * SR)); x = np.asarray(x, float)
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i)
    if n > 0: a = (pan + 1) * np.pi / 4; B[i:i + n, 0] += x[:n] * g * np.cos(a) * 1.414; B[i:i + n, 1] += x[:n] * g * np.sin(a) * 1.414
def lento(d, hz, a=0., b=1.):                                   # azar suave entre a y b
    m = int(d * hz) + 4; k = az.random(m); return a + (b - a) * np.interp(seg(d) * hz, np.arange(m), k)
def dibuja(ts, vs, d): return np.interp(seg(d), ts, vs)         # curva de volumen por puntos

fx, agua = np.zeros((N, 2)), np.zeros((N, 2))
# ───────────────────────── tiza: roce con grano (pega y suelta) y el golpecito al apoyar la barra
def roces(n=10):
    r = []
    for _ in range(n):
        d = 1.2; x = ruido(d); f = az.uniform(2300, 3300)
        y = banda(x, 1100, 7800) * .55 + banda(x, f * .86, f * 1.16) * 1.25 + banda(x, f * 1.9, f * 2.3) * .5
        g = np.repeat(az.random(int(d * 330) + 2) ** 1.7, SR // 330 + 1)[:len(y)]; g = filt(g, 420, 'low', 1)   # granos de tiza que se rompen
        r.append(y * (.28 + 1.15 * g)); r[-1] /= np.sqrt(np.mean(r[-1] ** 2))
    return r
ROCE = roces()
def toque():                                                    # la pizarra es una plancha: suena a madera hueca y a clic seco
    t = seg(.09); f = az.uniform(.9, 1.12); y = sum(a * np.sin(2 * np.pi * h * f * t + p) * np.exp(-t / q) for h, a, q, p in [(212, .9, .020, .3), (468, .55, .013, 1.), (1180, .4, .006, 2.), (2650, .35, .003, .7)])
    return borde(y + banda(ruido(.09), 1500, 9000) * np.exp(-t / .0022) * .45, .0004, .02)
for k in E['tiza']:
    d = max(.035, k['d']); n = int(d * SR); r = ROCE[az.integers(len(ROCE))]; i = az.integers(len(r) - n) if n < len(r) else 0; x = np.resize(r[i:], n)
    v = np.sin(np.pi * np.clip(seg(d)[:n] / d, 0, 1)) ** .45; prisa = min(1.6, k['len'] / d / 900)                 # más rápido, más fuerte
    g = (.020 + .030 * prisa) * {'white': 1., 'yellow': .95, 'blue': .8}[k['color']] * (1.25 if k['grupo'] == 'firma' else 1.); pan = np.clip((k['x'] - 645) / 1100, -.45, .45)
    pon(fx, borde(x * v, .003, .012), k['t'], g, pan)
    if k['len'] > 26: pon(fx, toque(), k['t'] - .004, g * (1.5 + .9 * min(1, k['len'] / 160)) * az.uniform(.6, 1.), pan)
# el agua del principio, frotada con la tiza de lado
for t0 in np.arange(.02, .95, .078):
    d = .105; x = ROCE[az.integers(10)][:int(d * SR)]; pon(fx, borde(filt(x, 2600, 'low') * np.sin(np.pi * seg(d) / d) ** .6, .01, .03), t0, .030, -.3 + .25 * (int(t0 / .078) % 2))

# ───────────────────────── agua
def burbujas(d, por_s, f0, f1, amp=1.):                          # cada burbuja es un silbidito que sube y se apaga
    y = np.zeros(int(d * SR) + SR // 4)
    for t in np.cumsum(az.exponential(1 / por_s, int(d * por_s * 1.5) + 5)):
        if t >= d: break
        q = az.uniform(.008, .03); s = seg(q * 6); f = np.exp(az.uniform(np.log(f0), np.log(f1))); x = np.sin(2 * np.pi * (f * s + f * az.uniform(1., 5.) * s * s)) * np.exp(-s / q) * az.uniform(.15, 1.) ** 2
        i = int(t * SR); y[i:i + len(x)] += x[:len(y) - i] * amp
    return y[:int(round(d * SR))]
def corriente(d, f0=420, f1=5200, burb=70):
    x = ruido(d); y = banda(x, f0, f1, 1) * lento(d, 14, .55, 1.) * lento(d, 3, .75, 1.) + banda(ruido(d), 2500, 9000, 1) * .35 * lento(d, 22, .2, 1.)
    return y * .25 + burbujas(d, burb, 480, 2400, .42)
fuerza = np.zeros(N); tt = np.arange(N) / SR                      # cuántos chorros corren y con cuánta fuerza llegan al suelo
for i, iv in enumerate(E['corre']):
    for a, b in iv:
        c = E['caida'][i]; fuerza += np.clip((tt - a - c * .6) / .25, 0, 1) * np.clip((b + c - tt) / .22, 0, 1) * [.5, .42, .36][i]
fuerza *= np.interp(tt, [0, 3.4, 4.3, 18.9, 19.7, 20.9, 21.5, 22.2, 24.4, 25, 28.4], [1.05, 1.05, .82, .62, .5, .7, 1.7, 1.5, .6, .55, .5])
W = corriente(DUR); W2 = corriente(DUR, 300, 4200, 50)
agua[:, 0] += W * fuerza * .034 + W2 * fuerza * .016; agua[:, 1] += np.roll(W, 700) * fuerza * .040 + W2 * fuerza * .016
# se abre cada fuga: crac + salida a presión
for i, t in enumerate(T['fugas']):
    s = seg(.16); crac = banda(ruido(.16), 900, 9000) * np.exp(-s / .010) + .8 * np.sin(2 * np.pi * (330 - 40 * i) * s) * np.exp(-s / .022); crac[int(.028 * SR):] += .6 * (banda(ruido(.16), 1500, 9500) * np.exp(-s / .006))[:len(crac) - int(.028 * SR)]
    pon(fx, borde(crac, .0005, .03), t - .01, .115, .05); d = .5; s = seg(d); pon(agua, borde(banda(ruido(d), 900, 6500, 1) * np.exp(-s / .13) * (1 - np.exp(-s / .012))), t, .045, .1 + .1 * i)
# lavados: una sábana de agua que baja y se lleva el dibujo
for k, t in enumerate(T['lavados']):
    d = 1.25; s = seg(d); v = np.clip(s / .10, 0, 1) ** 1.5 * np.exp(-np.maximum(0, s - .22) / .30); x = ruido(d); m = np.clip(s / .75, 0, 1)
    y = banda(x, 1400, 7500, 1) * (1 - m) + banda(x, 420, 2600, 1) * (.35 + .8 * m); y = y * .22 + burbujas(d, 150, 380, 2100, .5) * v
    g = .085 if k else .05; pon(agua, borde(y * v, .01, .2), t - .03, g, .28); pon(agua, borde(np.roll(y, 900) * v, .01, .2), t, g * .5, -.25)
# gotas sueltas: caen con el compás y afinadas con la música
NOTA = {0: [880, 1046.5, 659.3], 1: [659.3, 784, 987.8]}
for i, r in enumerate(E['gotas']):
    for j, t in enumerate(r):
        s = seg(.16); f = NOTA[i][j % 3]; ph = 2 * np.pi * np.cumsum(f * (1 + .55 * np.exp(-s / .010) * -1 + .22 * s / .05 * (s < .05) + .22 * (s >= .05))) / SR
        x = np.sin(ph) * np.exp(-s / .034) + banda(ruido(.16), 2500, 9000) * np.exp(-s / .002) * .35; pon(agua, borde(x, .001, .03), t, .055, .12 + .1 * i); pon(agua, borde(x, .001, .03), t + .11, .013, -.3)
# el grifo: chirría al abrir, el agua cae dentro y el depósito va subiendo de nota
a, b = T['grifo']['abre'], T['grifo']['cierra']; s = seg(.17); f = 1500 + 900 * s / .17 + 90 * np.sin(2 * np.pi * 31 * s); y = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .3 + np.sin(4 * np.pi * np.cumsum(f) / SR) * .3
pon(fx, borde(banda(y, 1200, 6000) * np.sin(np.pi * s / .17) ** 1.4, .01, .04), a - .17, .024, -.4)
niv = np.array(T['nivel'], float); NV = lambda t: np.interp(t, niv[:, 0], niv[:, 1])
def llenando(t0, d, g, pan):                                    # cavidad: resonancia que sube cuando sube el agua
    x = corriente(d, 260, 4500, 110); hop = 960; y = np.zeros(len(x)); z1 = np.zeros(2)
    for i in range(0, len(x), hop):
        aire = np.clip((NV(t0 + i / SR) - 600) / 1022, .06, 1); fr = 210 / aire ** .62; w = 2 * np.pi * min(fr, 2400) / SR; r = .965; p, z1 = lfilter([1 - r], [1, -2 * r * np.cos(w), r * r], x[i:i + hop], zi=z1); y[i:i + hop] = p
    v = np.clip(seg(d) / .12, 0, 1) * np.clip((d - seg(d)) / .22, 0, 1); pon(agua, (x * .35 + y * 2.1) * v, t0, g, pan)
llenando(a + .06, b - a + .05, .070, -.32)
llenando(28.42, 2.35, .036, -.2)
# ───────────────────────── borrador de fieltro: dos pasadas
t0, t1 = T['borrador']; d = t1 - t0 + .12; s = seg(d); u = s / (t1 - t0); v = np.clip(np.sin(np.pi * np.clip(u / .52, 0, 1)), 0, 1) ** .8 + np.clip(np.sin(np.pi * np.clip((u - .5) / .5, 0, 1)), 0, 1) ** .8
x = banda(ruido(d), 260, 2400, 1) * (.8 + .2 * lento(d, 40)) + banda(ruido(d), 90, 260) * .8; y = borde(x * v, .02, .08); pan = np.interp(u, [0, .5, 1], [.4, -.45, .35])
i = int(t0 * SR); ang = (pan + 1) * np.pi / 4; fx[i:i + len(y), 0] += y * np.cos(ang) * .115; fx[i:i + len(y), 1] += y * np.sin(ang) * .115
# ───────────────────────── tapones: corcho que entra a presión
def suma(*xs): y = np.zeros(max(map(len, xs))); [y.__setitem__(slice(0, len(x)), y[:len(x)] + x) for x in xs]; return y
for i, t in enumerate(T['tapones']):
    s = seg(.3); f = 96 * np.exp(-s / .05) + 78; golpe = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / .062) * .9 + banda(ruido(.3), 200, 1400) * np.exp(-s / .012) * .5
    m = S.hit('woodblock', 'a', .75, sem=-7 + 2 * i) if 'sem' in S.hit.__code__.co_varnames else S.hit('woodblock', 'a', .75); m = np.asarray(m, float)[:int(.5 * SR)]
    pon(fx, suma(borde(golpe, .0005, .05) * .34, borde(m, 0, .1) * .42), t, 1., .06)
    d = .1; s = seg(d); pon(fx, borde(banda(ruido(d), 700, 2600) * np.linspace(.2, 1, len(s)) ** 2, .01, .01), t - .1, .05, .06)
# ───────────────────────── acercamientos de cámara: un soplo muy leve
for t, d, g in [(3.5, .75, .5), (9.35, .65, .3), (14.88, .65, .3), (19.0, .62, .5), (24.36, .56, .5), (26.42, .42, .25), (29.6, .75, .4)]:
    s = seg(d + .2); u = s / (d + .2); pon(fx, borde(banda(ruido(d + .2), 180, 1100, 1) * np.sin(np.pi * u) ** 2.2, .02, .05), t - .1, .045 * g, 0)
# ───────────────────────── la pizarra sube por sus guías y hace tope
t0, t1 = T['sube']; d = t1 - t0; s = seg(d + .05); vel = np.sin(np.pi * np.clip(s / d, 0, 1)) ** 1.3; rueda = filt(np.cumsum(ruido(d + .05)) * .02, 40, 'high'); rueda = banda(rueda / np.abs(rueda).max(), 45, 420) * (.8 + .2 * lento(d + .05, 28))
paso = np.cumsum(vel) / SR; dientes = np.zeros(len(s)); k = np.flatnonzero(np.diff(np.floor(paso * 60)) > 0)
for q in k: n = min(420, len(s) - q); dientes[q:q + n] += np.exp(-np.arange(n) / 55) * np.sin(2 * np.pi * 760 * np.arange(n) / SR) * vel[q]
pon(fx, borde(rueda * vel * 1.5 + dientes * .10 + banda(ruido(d + .05), 500, 2600, 1) * vel ** 2 * .06, .02, .02), t0, .34, 0)
s = seg(.55); tope = np.sin(2 * np.pi * np.cumsum(58 + 44 * np.exp(-s / .03)) / SR) * np.exp(-s / .11) + banda(ruido(.55), 150, 1300) * np.exp(-s / .018) * .6 + .25 * np.sin(2 * np.pi * 317 * s) * np.exp(-s / .05)
pon(fx, borde(tope, .0008, .1), t1 - .02, .30, 0); pon(fx, borde(tope, .0008, .1), t1 + .085, .07, .1)
# ───────────────────────── aula: un poco de sala
fx = np.asarray(S.room(fx.astype(np.float32), size=.28, mix=.10), float)[:N]; agua = np.asarray(S.room(agua.astype(np.float32), size=.22, mix=.08), float)[:N]
aire = filt(ruido(DUR), 700, 'low') * .0022; fx[:, 0] += aire; fx[:, 1] += np.roll(aire, 991)
for n, x in [('efectos', fx), ('agua', agua)]: sf.write(f'{AQUI}/{n}.wav', x.astype(np.float32), SR, subtype='FLOAT'); print(n, 'pico %.2f' % np.abs(x).max(), 'medio %.4f' % np.sqrt(np.mean(x ** 2)))
