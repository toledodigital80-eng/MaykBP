"""Música del vídeo 5, compuesta con código: piano vertical, arpa y cuerdas (muestras CC0 de VSCO 2 CE y VCSL). Sin letra.
Noche en mi menor, casi parada · silencio en «Te falta la lista» · piano mientras se rellena la lista · sol mayor cuando amanece.
No lleva un tempo fijo: los pulsos se reparten entre los sucesos de ../tiempos.json, así que sigue a la voz."""
import json, os, sys
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('LIB', os.path.expanduser('~/lemo-opuscar')); sys.path.insert(0, LIB)
from core.audio import sampler as S
from scipy.signal import butter, sosfilt
SR = 48000; T = json.load(open(f'{AQUI}/../tiempos.json')); DUR = T['dur']; N = int(round(DUR * SR)); S.seed(50); az = np.random.default_rng(50)
bus = {k: np.zeros((N, 2)) for k in ('piano', 'arpa', 'cuerdas', 'bajo', 'brillo')}
def pon(b, x, t, g=1., pan=0.):
    x = np.asarray(x, float); i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    n = min(len(x), N - i); a = (pan + 1) * np.pi / 4
    if n > 0: bus[b][i:i + n, 0] += x[:n] * g * np.cos(a) * 1.414; bus[b][i:i + n, 1] += x[:n] * g * np.sin(a) * 1.414
mano = lambda s=.007: az.normal(0, s)                              # nadie toca clavado al milímetro
def pia(t, p, v=.4, d=1.6, pan=None): pon('piano', S.note('upright', p, d, v), t + mano(), 1.9, np.clip((S.midi(p) - 62) / 60, -.35, .35) if pan is None else pan)
def arp(t, p, v=.4, d=1.8, pan=.22): pon('arpa', S.note('harp', p, d, v), t + mano(), 1.25, pan)
def baj(t, p, v=.5, d=1.2): pon('bajo', S.note('contrabass_pizz', p, d, v), t + mano(.004), 1.0, .05)
def cue(t, i, p, d, v, curva, g=1., pan=0., corte=.25):
    """Nota larga de cuerda con su propia curva de volumen: puntos (fracción, nivel)."""
    x = S.note(i, p, d, v, attack=.12); m = len(x); u = np.arange(m) / SR / d; x = x * np.interp(u, [c[0] for c in curva], [c[1] for c in curva]); pon('cuerdas', x, t, 2.6 * g, pan)
def acorde(t, d, notas, v, curva, g=1.):
    for p in notas:
        m = S.midi(p); i, pan = ('cellos', .22) if m < 55 else ('violas', .05) if m < 67 else ('violins', -.28); cue(t + az.uniform(0, .03), i, p, d, v, curva, g, pan)
rep = lambda a, b, n: [a + (b - a) * k / n for k in range(n)]
G0, G1 = T['giro']; C0, C1 = T['compran']; F0, F1 = T['enfrian']; R0, R1 = T['aros']; CALLA = T['lista_entra'][0]; LUZ0 = T['llega_luz'][0]; Q0, Q1 = T['reordena']; PR, BO, FI = T['pregunta'], T['boton'], T['firma']

# ───────── 1. una sola luz en lo oscuro, y el círculo (mi menor)
pia(0, 'E2', .42, 4.2); pia(0, 'B2', .30, 4.2); pia(.02, 'F#5', .30, 3.); pia(.05, 'B5', .26, 3.)
cue(0, 'cellos', 'E2', C0 + .5, .42, [(0, .25), (.35, .7), (.85, 1.), (1, .0)], .95, .2); cue(.4, 'cellos', 'B2', C0 + .1, .40, [(0, 0), (.4, .6), (.85, .9), (1, 0)], .8, .12)
cue(T['linea'][0], 'violas', 'F#4', C0 - T['linea'][0] + .2, .38, [(0, 0), (.6, .55), (.9, .9), (1, 0)], .8, -.05); cue(G0, 'violins', 'B4', C0 - G0 + .3, .36, [(0, 0), (.75, .9), (1, 0)], .8, -.3)
ESC = ['E3', 'B3', 'E4', 'F#4', 'G4', 'B4', 'D5', 'E5', 'F#5', 'G5', 'B5', 'D6']                                     # el arpa sigue al compás: despacio, deprisa, despacio
giro = lambda u: 6 * u**5 - 15 * u**4 + 10 * u**3
us = np.linspace(0, 1, 400); [arp(G0 + (G1 - G0) * float(np.interp((k + .5) / len(ESC), giro(us), us)), p, .24 + .018 * k, 1.6, -.4 + .8 * k / 11) for k, p in enumerate(ESC)]
for k, p in enumerate(['E3', 'B3', 'G4', 'E5']): arp(G1 + .012 * k, p, .46, 2.4)
pia(G1, 'E3', .30, 2.2); pia(G1, 'G4', .28, 2.2)
# ───────── 2. las que ya compran: arpa completa (do mayor con séptima)
t0, t1 = G1 + .42, F0 - .2; n = max(6, int(round((t1 - t0) / .27))); PAT = ['C3', 'G3', 'B3', 'E4', 'G4', 'D5', 'B4', 'G4']
[arp(t, PAT[k % 8], .36 + (.08 if k % 4 == 0 else 0), 1.7, .1 + .25 * (k % 2)) for k, t in enumerate(rep(t0, t1, n))]
baj(t0, 'C2', .42, 1.8); acorde(t0 - .2, t1 - t0 + .7, ['C3', 'G3', 'E4'], .38, [(0, 0), (.3, .8), (.8, .8), (1, 0)], .75)
# ───────── 3. las que se enfrían: el arpa va perdiendo notas (la menor → fa sostenido semidisminuido)
t0, t1 = F0 - .2, R0 + .1; n = max(8, int(round((t1 - t0) / .29))); PAT = ['A2', 'E3', 'B3', 'C4', 'G4', 'E4', 'C4', 'B3']; PAT2 = ['F#2', 'C4', 'E4', 'A3', 'C4', 'E3', 'A3', 'C4']
for k, t in enumerate(rep(t0, t1, n)):
    u = k / n
    if u < .55 or (u < .8 and k % 2 == 0) or k % 4 == 0: arp(t, (PAT if u < .5 else PAT2)[k % 8], .38 - .16 * u, 1.9 - .5 * u, .3 - .3 * u)
m = t0 + (t1 - t0) * .52; baj(t0, 'A1', .42, 1.6); acorde(t0 - .1, m - t0 + .5, ['A2', 'E3', 'C4'], .38, [(0, 0), (.3, .8), (.8, .75), (1, 0)], .72); acorde(m - .1, t1 - m + .6, ['F#2', 'C3', 'A3', 'E4'], .36, [(0, 0), (.3, .75), (.8, .6), (1, 0)], .7)
# ───────── 4. las desconocidas: solo cuerda, y muere antes de «Te falta la lista»
t0 = R0; d = CALLA + .12 - t0; cur = [(0, 0), (.25, .75), (.62, .8), (.9, .30), (1, 0)]
acorde(t0, d, ['B2', 'F#3', 'A3'], .36, cur, .8); cue(t0 + .3, 'violins', 'E5', d * .5, .34, [(0, 0), (.5, .7), (1, 0)], .62, -.3); cue(t0 + d * .46, 'violins', 'D#5', d * .54, .34, [(0, 0), (.3, .7), (.8, .3), (1, 0)], .62, -.3)
pia(T['voz_frase5'], 'B4', .22, 1.6); pia(T['voz_frase5'] + .52, 'F#4', .18, 1.6)
# ───────── 5. la lista: piano y contrabajo, un pulso ligero
def pulsos(a, b, p=.78): n = max(2, int(round((b - a) / p))); return rep(a, b, n) + [b]
X = pulsos(LUZ0 + .02, Q0 + .06); n = len(X) - 1
AC = [(['C3', 'G3', 'D4', 'E4'], 'C2'), (['C3', 'E3', 'G3', 'D4'], None), (['B2', 'G3', 'D4', 'E4'], 'B1'), (['B2', 'D3', 'G3', 'B3'], None), (['A2', 'E3', 'G3', 'C4'], 'A1'), (['A2', 'E3', 'B3', 'C4'], None), (['D3', 'A3', 'C4', 'E4'], 'D2'), (['D3', 'A3', 'C4', 'F#4'], 'D2')]
MEL = ['E5', 'D5', 'B4', None, 'C5', 'B4', 'A4', 'F#4']
for k in range(n):
    j = k if n <= 7 and k < 6 else (6 if k == n - 1 else min(k, 5)); ps, b = AC[j]; p = X[k + 1] - X[k]
    for q in range(4): pia(X[k] + p * q / 4, ps[q], .31 + (.07 if q == 0 else 0), 1.2)
    if b: baj(X[k], b, .50, 1.0)
    elif k % 2: baj(X[k] + p * .5, 'G1' if j < 4 else 'E2', .30, .5)
    if MEL[j]: pia(X[k], MEL[j], .37, 1.5)
acorde(X[2], X[-1] - X[2] + .4, ['G3', 'D4'], .32, [(0, 0), (.5, .45), (.9, .6), (1, 0)], .55)
# ───────── 6. «y empieza por las que ya te pidieron precio»: crece con el sol
X = pulsos(Q0 + .06, PR); n = len(X) - 1; AC = [(['E3', 'B3', 'D4', 'G4'], 'E2'), (['C3', 'G3', 'D4', 'E4'], 'C2'), (['D3', 'G3', 'B3', 'D4'], 'D2'), (['D3', 'A3', 'D4', 'G4'], 'D2'), (['D3', 'A3', 'D4', 'F#4'], 'D2')]; sube = lambda a, b: [(0, a), (.9, b), (1, 0)]
for k in range(n):
    j = max(0, min(4, k + (5 - n) * (k >= 2))); ps, b = AC[j]; p = X[k + 1] - X[k]; f = k / n
    for q in range(4): pia(X[k] + p * q / 4, ps[q], .34 + .14 * f, 1.3)
    baj(X[k], b, .50 + .15 * f, 1.0); [arp(X[k] + p * q / 4, x, .26 + .20 * f, 1.5, .35 - .2 * q) for q, x in enumerate({0: ['G4', 'B4', 'D5', 'G5'], 1: ['G4', 'C5', 'E5', 'G5'], 2: ['B4', 'D5', 'G5', 'B5'], 3: ['A4', 'D5', 'G5', 'A5'], 4: ['A4', 'D5', 'F#5', 'A5']}[j])]
a = X[1]; d = PR - a; acorde(a, X[2] - a + .3, ['C3', 'G3', 'E4'], .45, [(0, 0), (.6, .8), (1, .1)], .8); acorde(X[2], PR - X[2] + .25, ['D3', 'A3', 'D4'], .55, sube(.45, 1.15), .95)
cue(X[2], 'violins', 'G4', (PR - X[2]) * .55, .5, [(0, .1), (.8, .8), (1, 0)], .8, -.3); cue(X[2] + (PR - X[2]) * .5, 'violins', 'F#4', (PR - X[2]) * .52, .58, [(0, .3), (.9, 1.1), (1, 0)], .85, -.3); cue(X[2], 'violins', 'D5', PR - X[2] + .1, .55, sube(.2, 1.1), .8, -.2)
[arp(PR - .46 + .058 * k, p, .34 + .02 * k, 1.6, -.4 + .1 * k) for k, p in enumerate(['D4', 'F#4', 'A4', 'D5', 'E5', 'F#5', 'A5', 'D6'])]
# ───────── 7. ya es de día: sol mayor
X = pulsos(PR, FI); n = len(X) - 1; AC = [(['G2', 'D3', 'B3', 'D4'], 'G1'), (['F#3', 'A3', 'D4', 'A4'], 'F#2'), (['E3', 'B3', 'D4', 'G4'], 'E2'), (['C3', 'G3', 'D4', 'E4'], 'C2'), (['D3', 'A3', 'D4', 'G4'], 'D2')]
for k in range(n):
    ps, b = AC[k % 5]; p = X[k + 1] - X[k]
    for q in range(4): pia(X[k] + p * q / 4, ps[q], .40 + (.06 if q == 0 else 0), 1.4)
    baj(X[k], b, .62, 1.1); [arp(X[k] + p * (q + .5) / 4, x, .30, 1.6, .4 - .2 * q) for q, x in enumerate({0: ['G4', 'B4', 'D5', 'B4'], 1: ['A4', 'D5', 'F#5', 'D5'], 2: ['G4', 'B4', 'E5', 'B4'], 3: ['G4', 'C5', 'E5', 'G5'], 4: ['A4', 'D5', 'G5', 'A5']}[k % 5])]
for t, p, v in [(X[0], 'B4', .5), (X[1], 'A4', .42), (X[min(2, n)], 'G4', .42), (X[min(3, n)], 'E5', .44)]: pia(t, p, v, 1.6)
q = [(0, .55), (.2, .95), (.8, .8), (1, 0)]; acorde(PR, X[2] - PR + .35, ['G2', 'D3', 'B3', 'G4'], .52, q, .92); acorde(X[2], FI - X[2] + .35, ['E3', 'B3', 'G4'], .46, q, .85); cue(PR, 'violins', 'D5', X[2] - PR + .3, .5, q, .75, -.3); cue(X[2], 'violins', 'E5', FI - X[2] + .3, .46, q, .7, -.3)
# ───────── 8. la firma: do, re y el acorde final, limpio
p = min(.80, (DUR - FI - 2.6) / 2); a, b, c = FI, FI + p, FI + 2 * p
for t, ps, bx, v in [(a, ['C3', 'G3', 'D4', 'E4'], 'C2', .40), (b, ['D3', 'A3', 'D4', 'F#4'], 'D2', .42)]:
    [pia(t + p * q / 4, x, v + (.05 if q == 0 else 0), 1.4) for q, x in enumerate(ps)]; baj(t, bx, .58, 1.0)
pia(a, 'G4', .42, 1.4); pia(b, 'A4', .44, 1.4); [arp(b + p * (.25 + .25 * k), x, .32, 1.6) for k, x in enumerate(['A4', 'D5', 'F#5'])]
acorde(a, p + .25, ['C3', 'G3', 'E4'], .45, [(0, .3), (.5, .85), (1, 0)], .85); acorde(b, p + .25, ['D3', 'A3', 'F#4'], .48, [(0, .3), (.7, .95), (1, 0)], .88)
L = DUR - c; [pia(c + .03 * k, x, .50 - .02 * k, L) for k, x in enumerate(['G2', 'D3', 'G3', 'B3', 'D4', 'G4', 'B4'])]; [arp(c + .055 * k, x, .44 - .012 * k, L, -.4 + .11 * k) for k, x in enumerate(['G3', 'B3', 'D4', 'G4', 'B4', 'D5', 'G5', 'B5'])]; baj(c, 'G1', .66, L)
acorde(c, L - .15, ['G2', 'D3', 'B3', 'G4', 'D5'], .46, [(0, .25), (.16, .9), (.45, .7), (1, 0)], .85); pia(c + .95, 'D5', .30, L - .95); pia(c + 1.35, 'G5', .28, L - 1.35)
# ───────── mezcla de instrumentos
fil = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x, axis=0)
bus['piano'] = fil(bus['piano'], 60, 'high'); bus['arpa'] = fil(bus['arpa'], 90, 'high'); bus['cuerdas'] = fil(fil(bus['cuerdas'], 55, 'high'), 7500, 'low'); bus['bajo'] = fil(fil(bus['bajo'], 38, 'high'), 2200, 'low')
NIV = dict(piano=1.75, arpa=1.25, cuerdas=.62, bajo=.95, brillo=1.0); sec = sum(bus[k] * NIV[k] for k in bus); mx = np.asarray(S.room(sec.astype(np.float32), size=.72, mix=.24), float)[:N]
tt = np.arange(N) / SR
# mano en el mando: cada parte a su nivel, para que la noche se oiga y el amanecer crezca sin tapar a nadie
PARTES = [(0, G0, -25.), (G0, C0, -23.), (C0, F0, -23.), (F0, R0, -23.5), (R0, CALLA - 1.2, -25.), (LUZ0, Q0, -23.), (Q0, T['llegan'][0], -21.5), (T['llegan'][0], PR, -19.5), (PR, FI, -20.5), (FI, c, -21.5), (c, DUR - .9, -26.)]
kw = fil(mx, 120, 'high'); nivel = lambda x: 10 * np.log10(np.mean(np.sum(x ** 2, 1)) + 1e-12)
pts = [(a_, b_, float(np.clip(o - nivel(kw[int(a_ * SR):int(b_ * SR)]), -12, 12))) for a_, b_, o in PARTES]; man = np.zeros(N); xs, ys = [], []
for a_, b_, g in pts: e = min(.35, (b_ - a_) / 3); xs += [a_ + e, b_ - e]; ys += [g, g]
mx *= 10 ** (np.interp(tt, xs, ys)[:, None] / 20); print('mando', [round(g, 1) for _, _, g in pts])
if os.environ.get('TABLA'):
    for (a_, b_, _) in pts: i_, j_ = int(a_ * SR), int(b_ * SR); print(f'{a_:5.1f}-{b_:5.1f}  ' + '  '.join(f"{k} {10*np.log10(np.mean(np.sum((bus[k][i_:j_]*NIV[k])**2,1))+1e-9):6.1f}" for k in bus if k != 'brillo'))
mx *= np.interp(tt, [CALLA - .15, CALLA + .30, LUZ0 - .30, LUZ0 - .05], [1, 0, 0, 1])[:, None]                                  # silencio de verdad en «Te falta la lista»
q = int(.9 * SR); cola = np.ones(N); cola[-q:] = np.cos(np.linspace(0, np.pi / 2, q)) ** 1.4; mx *= cola[:, None]
sf.write(f'{AQUI}/musica.wav', mx.astype(np.float32), SR, subtype='FLOAT'); print('música pico %.2f' % np.abs(mx).max(), {k: round(20 * np.log10(np.sqrt(np.mean((bus[k] * NIV[k]) ** 2)) + 1e-9), 1) for k in bus})
