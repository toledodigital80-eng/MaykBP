"""Sonidos del vídeo 5, hechos con código: noche con grillos, la línea y el compás, una nota por cada finca, la lista y la mañana con pájaros.
Lee ../tiempos.json y ../sucesos.json (cuándo se enciende cada finca) y escribe efectos.wav y ambiente.wav, 48 kHz estéreo.
No se usa ninguna grabación, salvo las notas de vibráfono y de campanillas (VCSL, CC0)."""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('LIB', os.path.expanduser('~/lemo-opuscar')); sys.path.insert(0, LIB)
from core.audio import sampler as S
SR = 48000; T = json.load(open(f'{AQUI}/../tiempos.json')); E = json.load(open(f'{AQUI}/../sucesos.json')); DUR = T['dur']; N = int(round(DUR * SR)); az = np.random.default_rng(505); S.seed(505)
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
    """pan: un número, o una curva de la misma longitud que x."""
    i = int(round(t * SR)); x = np.asarray(x, float)
    if i < 0: x = x[-i:]; pan = pan[-i:] if np.ndim(pan) else pan; i = 0
    n = min(len(x), N - i)
    if n > 0: p = pan[:n] if np.ndim(pan) else pan; a = (np.clip(p, -1, 1) + 1) * np.pi / 4; B[i:i + n, 0] += x[:n] * g * np.cos(a) * 1.414; B[i:i + n, 1] += x[:n] * g * np.sin(a) * 1.414
def lento(d, hz, a=0., b=1.): m = int(d * hz) + 4; k = az.random(m); return a + (b - a) * np.interp(seg(d) * hz, np.arange(m), k)
def soplo(d, f, fuerza, ancho=.8, trozo=960):
    """Aire que cambia de tono: f y fuerza son curvas de 0 a 1 en el tiempo."""
    x = ruido(d); y = np.zeros(len(x)); v = np.hanning(2 * trozo); u = np.arange(0, len(x), trozo)
    for i in u:
        a, b = max(0, i - trozo), min(len(x), i + trozo); k = f(i / len(x)); s = sosfilt(butter(2, [max(40, k * (1 - ancho / 2)), min(20000, k * (1 + ancho / 2))], 'band', fs=SR, output='sos'), x[max(0, a - 600):b])[-(b - a):]; y[a:b] += s * v[a - (i - trozo):b - (i - trozo)]
    return y * fuerza(np.arange(len(x)) / len(x))
def nota(inst, p, v, d, g=1.): return np.asarray(S.note(inst, p, d, v), float) * g
PAN = lambda x: float(np.clip((x - .5) * 1.5, -.75, .75))
fx, amb = np.zeros((N, 2)), np.zeros((N, 2)); FI = lambda t: [k for k in E['fincas'] if k['tipo'] == t]; tt = np.arange(N) / SR
G0, G1 = T['giro']; L0, L1 = T['linea']; CALLA = T['lista_entra'][0]; AMA = T['amanece'][0]

# ───────────────────────── noche: grillos lejanos y algo de viento
def grillo(f, cada, pan, g, n=3):
    y = np.zeros(N); t = az.uniform(0, .3)
    while t < CALLA + .2:
        for k in range(n): d = .017; s = seg(d); x = np.sin(2 * np.pi * f * s + 1.2 * np.sin(2 * np.pi * 180 * s)) * np.sin(np.pi * s / d) ** 1.2; i = int((t + k * .034) * SR); m = min(len(x), N - i); y[i:i + m] += x[:m] * az.uniform(.75, 1.)
        t += cada * az.uniform(.92, 1.1) + (az.uniform(.5, 1.6) if az.random() < .09 else 0)
    pon(amb, y * np.interp(tt, [0, .4, T['compran'][0], T['enfrian'][0], T['aros'][0], CALLA - 1.2, CALLA], [.6, 1, .85, .55, .3, .12, 0]), 0, g, pan)
for a in [(4350, .46, -.6, .050), (4720, .53, .55, .040), (4080, .61, .1, .026), (5010, .39, .85, .018)]: grillo(*a)
v = filt(filt(ruido(DUR), 620, 'low'), 140, 'high') * lento(DUR, .55, .35, 1.) * np.interp(tt, [0, 5, T['enfrian'][0], T['aros'][0], CALLA - 1, CALLA + .1, AMA, AMA + 2, DUR - 2, DUR], [.35, .4, 1, 1.1, .7, 0, 0, .55, .45, .3]); pon(amb, v, 0, .085, -.2); pon(amb, np.roll(v, 1500), 0, .085, .25)
# ───────────────────────── la línea sale del almacén y llega a 50 km
d = L1 - L0 + .1; s = seg(d); u = s / d; x = soplo(d, lambda k: 700 + 3400 * k**1.3, lambda k: np.clip(k / .15, 0, 1) * (.35 + .65 * k) * np.clip((1 - k) / .06, 0, 1), .7) * .55
f = 330 * 2 ** (1.0 * u ** 1.2); x += (np.sin(2 * np.pi * np.cumsum(f) / SR) + .4 * np.sin(4 * np.pi * np.cumsum(f) / SR)) * (.7 + .3 * np.sin(2 * np.pi * 19 * s)) * np.clip(u / .2, 0, 1) * np.clip((1 - u) / .1, 0, 1) * .10; pon(fx, borde(x), L0, .13, np.linspace(-.1, .7, len(x)))
for q, g in [(2093, .5), (3136, .3), (4186, .18)]: s = seg(.7); pon(fx, borde(np.sin(2 * np.pi * q * s) * np.exp(-s / .16), .001, .1), L1 - .01, .050 * g, .5)
# ───────────────────────── el compás gira: el sonido da la vuelta con él y se cierra
d = G1 - G0; s = seg(d); u = s / d; th = np.radians(T['angulo']) - 2 * np.pi * (6 * u**5 - 15 * u**4 + 10 * u**3); vel = 30 * u**2 * (1 - u)**2 / 1.875
x = soplo(d, lambda k: 380 + 1500 * (16 * k**2 * (1 - k)**2), lambda k: (16 * k**2 * (1 - k)**2) ** .7, .9); pon(fx, borde(x, .02, .05), G0, .16, .8 * np.cos(th[:len(x)]))
for k in FI('pasa')[::4]: p = az.choice([1318.5, 1480, 1568, 1975.5, 2349.3, 2637]); s = seg(.35); pon(fx, borde(np.sin(2 * np.pi * p * s) * np.exp(-s / .055) + .3 * np.sin(2 * np.pi * 2.76 * p * s) * np.exp(-s / .02), .0008, .05), k['t'], .016 * az.uniform(.6, 1.), PAN(k['x']))
s = seg(.5); pon(fx, borde(np.sin(2 * np.pi * np.cumsum(62 + 50 * np.exp(-s / .025)) / SR) * np.exp(-s / .10) + banda(ruido(.5), 900, 5200) * np.exp(-s / .006) * .55, .0008, .1), G1 - .01, .16, 0)
# ───────────────────────── soplos de cámara: baja, sube y vuelve a bajar
for a, d, g, f0, f1 in [(L0 + .2, 1.9, .5, 240, 620), (G1 + .05, 1.25, .75, 820, 300), (T['enfrian'][0] - .55, 1.0, .35, 320, 460), (T['aros'][0] - .3, 1.9, .70, 300, 800), (T['lista_sale'][0] - .1, 1.9, .75, 500, 950), (T['pregunta'] + .15, 2.3, .65, 760, 280)]:
    x = soplo(d, lambda k: f0 + (f1 - f0) * k, lambda k: np.sin(np.pi * k) ** 1.6, 1.0); pon(fx, borde(x, .02, .05), a, .060 * g, -.15); pon(fx, borde(np.roll(x, 700), .02, .05), a, .060 * g, .2)
# ───────────────────────── una nota por finca: doradas, ámbar que se enfrían, aros secos
for k, p in zip(FI('compra'), ['G4', 'B4', 'D5', 'E5', 'G5', 'B5', 'D6', 'E6']): pon(fx, nota('vibraphone', p, .5, 1.8), k['t'] - .005, .44, PAN(k['x']))
fr = FI('fria')[:10]
for k, p in zip(fr, ['C5', 'E5', 'G5', 'A5', 'C6', 'E5', 'G5', 'A5', 'B5', 'C6']): pon(fx, nota('vibraphone', p, .34, 1.1), k['t'] - .005, .31 if k['ve'] else .13, PAN(k['x']))
for n, k in enumerate(FI('frio')[:10]):                             # se apaga como una brasa: la nota cae y queda un soplo
    d = .62; s = seg(d); f0 = [523.3, 659.3, 784, 880, 1046.5, 659.3, 784, 880, 987.8, 1046.5][n]; f = f0 * 2 ** (-.42 * np.clip(s / .42, 0, 1) ** 1.4); x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s / .17) + .22 * np.sin(4 * np.pi * np.cumsum(f) / SR) * np.exp(-s / .08) + banda(ruido(d), 1800, 5200) * np.exp(-s / .10) * .20
    pon(fx, borde(x, .02, .08), k['t'] - .12, .042 if k['ve'] else .018, PAN(k['x']))
for n, k in enumerate(FI('aro')[::2]):
    s = seg(.05); f = az.choice([1480, 1720, 1960, 2240]) * az.uniform(.97, 1.03); pon(fx, borde(np.sin(2 * np.pi * f * s) * np.exp(-s / .0055) + banda(ruido(.05), 2500, 8000) * np.exp(-s / .0016) * .5, .0004, .01), k['t'], .036 * az.uniform(.5, 1.), PAN(k['x']))
# «quizá no te faltan clientes»: la ola pasa por todas las fincas y suena cada vez más arriba
ol = FI('ola'); ES = [783.99, 880, 987.77, 1174.66, 1318.51, 1567.98, 1760, 1975.53, 2349.32, 2637.02]
for n, k in enumerate(ol[::2]): u = n / (len(ol) / 2); p = ES[min(9, int(u * 7) + az.integers(0, 3))]; s = seg(.5); pon(fx, borde(np.sin(2 * np.pi * p * s) * np.exp(-s / .085) + .25 * np.sin(2 * np.pi * 2.76 * p * s) * np.exp(-s / .03), .0015, .08), k['t'], .017 * az.uniform(.6, 1.) * (.7 + .5 * u), PAN(k['x']))
# ───────────────────────── la lista: huecos a trazos, luces que llegan, lápiz
rep = lambda p, n: [p[0] + (p[1] - p[0]) * i / (n - 1) for i in range(n)]
for i, t in enumerate(rep([T['huecos'][0], T['huecos'][1] - .25], 6)):
    d = .26; s = seg(d); x = banda(ruido(d), 1500, 6500, 1) * (np.sin(2 * np.pi * 46 * s) > -.2) * np.sin(np.pi * s / d) ** .5; pon(fx, borde(x, .003, .02), t, .020, np.linspace(-.5, .5, len(x)))
sale, llega = rep(T['vuelan'], 6), rep(T['llega_luz'], 6)
def golpe(f, t, g, pan): s = seg(.26); pon(fx, borde(np.sin(2 * np.pi * f * s) * np.exp(-s / .040) + .45 * np.sin(2 * np.pi * 2.42 * f * s) * np.exp(-s / .016) + banda(ruido(.26), 700, 3600) * np.exp(-s / .004) * .5, .0006, .05), t - .006, g, pan)
for i in range(6):
    d = llega[i] - sale[i]; x = soplo(d, lambda k: 600 + 2100 * np.sin(np.pi * k), lambda k: np.sin(np.pi * k) ** 1.5, .8); pon(fx, borde(x, .01, .02), sale[i], .070, np.linspace(PAN(E['salen'][i][0]), -.55, len(x))); golpe([392, 440, 493.9, 587.3, 659.3, 784][i], llega[i], .115, -.45)
def lapiz(t, d, g, pan): s = seg(d); x = banda(ruido(d), 2300, 7800, 1) * (.35 + .65 * np.abs(np.sin(2 * np.pi * az.uniform(9, 13) * s + az.uniform(0, 3)))) * np.sin(np.pi * s / d) ** .5; pon(fx, borde(x, .004, .02), t, g, pan)
for k, n in enumerate(('quien', 'cultiva', 'llamada')):
    for t in rep(T[n], 6): lapiz(t, az.uniform(.13, .19), .022, -.35 + .35 * k)
# ───────────────────────── las tres que pidieron precio suben, y vuelven al mapa
q0, q1 = T['reordena']; d = q1 - q0 + .1; x = soplo(d, lambda k: 420 + 700 * k, lambda k: np.sin(np.pi * k) ** 1.2, .9); pon(fx, borde(x, .01, .04), q0, .085, 0)
for n, (f, p) in enumerate([(523.3, 'E5'), (587.3, 'G5'), (659.3, 'B5')]): golpe(f, q1 + .04 * n + .01, .10, -.2); pon(fx, nota('vibraphone', p, .45, 1.6), q0 + .12 + .07 * n, .42, -.3)
for n in range(3): x = soplo(.62, lambda k: 700 + 1900 * np.sin(np.pi * k), lambda k: np.sin(np.pi * k) ** 1.5, .8); pon(fx, borde(x, .01, .02), T['vuelven'][0] + .08 * n, .060, np.linspace(-.5, [-.2, .5, .25][n], len(x)))
# ───────────────────────── las rutas corren y cada finca se enciende al llegar
a, b = T['rutas']; d = b - a; x = soplo(d, lambda k: 900 + 2500 * k, lambda k: np.clip(k / .15, 0, 1) * np.clip((1 - k) / .25, 0, 1) * .8, .6); pon(fx, borde(x), a, .055, -.35); pon(fx, borde(np.roll(x, 1100)), a, .055, .35)
for k, p in zip(FI('llega'), ['E5', 'G5', 'B5', 'D5', 'G5', 'A5', 'B5', 'D6', 'E6', 'D6', 'G6', 'A6', 'B6', 'D7', 'B6', 'G6']): i = S.midi(p) > 93; pon(fx, nota('vibraphone', S.midi(p) - (12 if i else 0), .40, 1.3), k['t'] - .005, .40 if k['ve'] else .15, PAN(k['x']))
# ───────────────────────── mañana: pájaros sueltos, cada vez más
def pajaro(t, tipo, g, pan):
    if tipo == 0:                                                 # tres o cuatro píos que bajan
        for k in range(az.integers(2, 5)): d = az.uniform(.05, .08); s = seg(d); f = np.linspace(az.uniform(4600, 5400), az.uniform(3100, 3700), len(s)); pon(amb, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * s / d) ** 1.4, t + k * az.uniform(.11, .15), g, pan)
    elif tipo == 1:                                               # trino
        f0 = az.uniform(3300, 4200); m = az.integers(7, 13); r = az.uniform(.040, .055)
        for k in range(m): d = r * .8; s = seg(d); f = f0 * (1 + .16 * np.sin(np.pi * s / d)) * (1 + .010 * k); pon(amb, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * s / d) ** 1.3, t + k * r, g * .8 * np.sin(np.pi * (k + .7) / (m + .4)) ** .5, pan)
    else:                                                         # silbo de dos notas
        for k, (a, b, d) in enumerate([(2500, 2750, .16), (3300, 2900, .24)]): s = seg(d); f = np.linspace(a, b, len(s)) * (1 + .006 * np.sin(2 * np.pi * 28 * s)); pon(amb, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * s / d) ** 1.1, t + k * .21, g, pan)
t = AMA + 1.3
while t < DUR - 1.2: u = np.clip((t - AMA) / 5, 0, 1); pajaro(t, az.integers(0, 3), az.uniform(.012, .034) * (.45 + .55 * u), az.uniform(-.85, .85)); t += az.uniform(.35, 1.15) * (1.6 - .7 * u)
# ───────────────────────── botón y firma
s = seg(.22); pon(fx, borde(np.sin(2 * np.pi * np.cumsum(300 + 420 * np.clip(s / .05, 0, 1)) / SR) * np.exp(-s / .045), .002, .05), T['boton'] - .02, .11, 0)
for k, p in enumerate(['D5', 'G5']): pon(fx, nota('vibraphone', p, .42, 1.8), T['boton'] + .02 + .09 * k, .42, .1)
golpe(392, T['firma'] + .05, .05, 0)
# ───────────────────────── aire libre: algo de espacio
fx = np.asarray(S.room(fx.astype(np.float32), size=.45, mix=.16), float)[:N]; amb = np.asarray(S.room(amb.astype(np.float32), size=.70, mix=.30), float)[:N]
q = int(.9 * SR); c = np.ones(N); c[-q:] = np.cos(np.linspace(0, np.pi / 2, q)) ** 1.4; fx *= c[:, None]; amb *= c[:, None]
for n, x in [('efectos', fx), ('ambiente', amb)]: sf.write(f'{AQUI}/{n}.wav', x.astype(np.float32), SR, subtype='FLOAT'); print(n, 'pico %.2f' % np.abs(x).max(), 'medio %.4f' % np.sqrt(np.mean(x ** 2)))
