"""Música del vídeo 3, compuesta con código: guitarra de nailon, marimba, contrabajo, cajón y shaker (muestras CC0 de FreePats, VCSL y VSCO 2 CE).
96 pulsos por minuto. La menor mientras se escapa el agua · se corta con el borrador · do mayor cuando se tapan las fugas, y cada tapón trae un instrumento."""
import json, os, sys
import numpy as np, soundfile as sf
AQUI = os.path.dirname(os.path.abspath(__file__)); LIB = os.environ.get('LIB', os.path.expanduser('~/lemo-opuscar')); sys.path.insert(0, LIB)
from core.audio import sampler as S
from scipy.signal import butter, sosfilt
SR = 48000; T = json.load(open(f'{AQUI}/../tiempos.json')); DUR = T['dur']; N = int(round(DUR * SR)); P = 60 / T['bpm']; C8 = P / 2
S.seed(12); az = np.random.default_rng(12)
CORTE = T['borrador'][0]                                          # aquí se apaga todo lo que esté sonando
bus = {k: np.zeros((N, 2)) for k in ('guitarra', 'marimba', 'bajo', 'percusion', 'brillo')}
def pon(b, x, t, g, pan):
    x = np.asarray(x, float); i = int(round(t * SR))
    if t < CORTE < t + len(x) / SR: n = int((CORTE - t) * SR); q = int(.09 * SR); x = np.concatenate([x[:n], x[n:n + q] * np.linspace(1, 0, len(x[n:n + q])) ** 2])
    n = min(len(x), N - i); a = (pan + 1) * np.pi / 4
    if n > 0 and i >= 0: bus[b][i:i + n, 0] += x[:n] * g * np.cos(a) * 1.414; bus[b][i:i + n, 1] += x[:n] * g * np.sin(a) * 1.414
mano = lambda s=.006: az.normal(0, s)                              # nadie toca clavado al milímetro
def gui(t, p, v=.5, d=1.5, pan=-.16): pon('guitarra', S.note('guitar_nylon', p, d, v), max(0, t + mano()), 1.25, pan)
def rasgueo(t, ps, v=.55, d=1.8, sep=.017): [gui(t + k * sep, p, v * (1 - .04 * k), d) for k, p in enumerate(ps)]
def mar(t, p, v=.45, d=.7, pan=.24): pon('marimba', S.note('marimba', p, d, v), max(0, t + mano(.004)), 2.1, pan)
def baj(t, p, v=.6, d=1.0): pon('bajo', S.note('contrabass_pizz', p, d, v), max(0, t + mano(.004)), 1.15, 0)
def vib(t, p, v=.35, d=2.6, pan=.1): pon('brillo', S.note('vibraphone', p, d, v), t, 1.1, pan)
def camp(t, p, v=.3, pan=.2): pon('brillo', S.note('glockenspiel', p, 2.0, v), t, .16, pan)
def sha(t, v=.3, arriba=False): pon('percusion', S.hit('shaker', 'up' if arriba else 'down', v), max(0, t + mano(.003)), .42 * v / .3, -.3)
def caj(t, k, v=.4): pon('percusion', S.hit('cajon', k, v), max(0, t + mano(.003)), .85, .08)
def dedos(t0, ps, v=.42, acento=.12, d=1.5): [gui(t0 + k * C8, p, v + (acento if k % 4 == 0 else 0) + (.04 if k % 2 == 0 else 0), d) for k, p in enumerate(ps) if p]
def compas(n): return n * 4 * P

# ───────── 1. el depósito lleno y las tres fugas (0 – 3,4 s)
rasgueo(0, ['A2', 'E3', 'A3', 'C4', 'E4'], .56, 2.2); baj(0, 'A1', .66, 1.6)
for t, p, q in zip(T['fugas'], ['E5', 'C5', 'A4'], ['E4', 'C4', 'A3']): mar(t, p, .66); mar(t, q, .5); gui(t, q, .42, .8)
baj(T['fugas'][2], 'E2', .5, .5)
baj(compas(1), 'F1', .6, 1.6); dedos(compas(1), ['F2', 'C3', 'A3', 'C4', 'E4', None, None, None], .36); 
# ───────── 2. las tres razones (4,4 – 20 s): arpegio en menor, siempre por debajo de la voz
baj(compas(1) + 3 * P, 'E2', .45, .8); gui(compas(1) + 3 * P, 'E3', .34)
AM = ['A2', 'E3', 'B3', 'C4', 'E4', 'C4', 'B3', 'E3']; FA = ['F2', 'C3', 'A3', 'C4', 'E4', 'C4', 'A3', 'C3']; RE = ['D3', 'A3', 'C4', 'E4', 'F4', 'E4', 'C4', 'A3']
LC = ['C3', 'E3', 'A3', 'C4', 'E2', 'B2', 'G#3', 'B3']; MI = ['E2', 'B2', 'A3', 'B3', 'E4', 'B3', 'G#3', 'B2']
for n, (ps, b1, b2) in enumerate([(AM, 'A1', 'E2'), (FA, 'F1', 'C2'), (RE, 'D2', 'A1'), (LC, 'C2', 'E1'), (FA, 'F1', 'C2'), (MI, 'E1', 'B1')]):
    t0 = compas(2 + n); dedos(t0, ps, .36 + .012 * n); baj(t0, b1, .55, 1.0); baj(t0 + 2 * P, b2, .42, .8)
    if n >= 2:                                                     # a partir de la segunda fuga se suma un pulso muy suave
        for k in range(8): sha(t0 + k * C8, .20 if k % 2 == 0 else .14, k % 2 == 1)
        alto = {2: ['A4', 'F4'], 3: ['A4', 'G#4'], 4: ['A4', 'C5'], 5: ['B4', 'G#4']}[n]; mar(t0 + 1.5 * P, alto[0], .32); mar(t0 + 3.5 * P, alto[1], .32)
for t0, ps in [(T['lavados'][1], ['E5', 'C5', 'A4', 'F4']), (T['lavados'][2], ['E5', 'B4', 'G#4', 'E4']), (T['lavados'][3], ['E5', 'B4', 'G#4', 'E4'])]:
    [mar(t0 + .06 + k * C8 / 2, p, .42 - .04 * k) for k, p in enumerate(ps)]    # el mismo motivo de caída cada vez que el agua se lleva algo
# ───────── 3. más publicidad (20 – 22,45 s): sube con el nivel, y se vuelve a caer
t0 = compas(8); [gui(t0 - C8 * (2 - k), p, .4) for k, p in enumerate(['G3', 'B3'])]
for k, (ac, b) in enumerate([(['C3', 'G3', 'C4', 'E4'], 'C2'), (['B2', 'G3', 'D4', 'G4'], 'B1'), (['A2', 'E3', 'A3', 'E4'], 'A1'), (['E2', 'B2', 'G#3', 'D4'], 'E1')]):
    t = t0 + k * P; rasgueo(t, ac, .56 + .03 * k, .8, .012); rasgueo(t + C8, ac[1:], .42 + .03 * k, .5, .010); baj(t, b, .62, .6); caj(t, 'bass', .42); caj(t + C8, 'slap', .30); [sha(t + q * C8 / 2, .24, q % 2 == 1) for q in range(4)]
sube, baja = ['C4', 'E4', 'G4', 'B4', 'C5', 'E5', 'G5', 'A5'], ['E5', 'D5', 'B4', 'G#4', 'E4']
[mar(T['grifo']['abre'] + .06 + k * C8 / 2.2, p, .40 + .035 * k) for k, p in enumerate(sube)]; [mar(21.72 + k * C8 / 2.1, p, .52 - .03 * k) for k, p in enumerate(baja)]
# ───────── 4. silencio mientras se borra; dos notas para volver a empezar
[gui(t, p, v, 1.2) for t, p, v in [(compas(9) + 3 * P, 'G3', .38), (compas(9) + 3.5 * P, 'B3', .42)]]
# ───────── 5. se tapan las fugas: do mayor. Primero vuelve la guitarra, luego la marimba, luego el bajo
DO = ['C3', 'G3', 'D4', 'E4', 'G4', 'E4', 'D4', 'G3']; F2 = ['F2', 'C3', 'A3', 'C4', 'G4', 'C4']; G2 = ['G2', 'D3', 'B3', 'D4', 'G4', 'D4']
t1, t2, t3 = T['tapones']
rasgueo(t1, ['C3', 'G3', 'C4', 'E4'], .62, 2.0, .012); dedos(t1 + C8, DO[1:], .42)
for k, p in enumerate(['E5', 'G5', 'C5']): mar(t2 + (0 if k == 0 else k * C8), p, .58 if k == 0 else .40)
mar(t2, 'C4', .55); dedos(compas(11), F2[:4], .44); [mar(compas(11) + k * C8, p, .38) for k, p in enumerate(['A4', 'C5', 'E5'])]
baj(t3, 'G1', .8, .7); caj(t3, 'bass', .55); mar(t3, 'D5', .6); mar(t3, 'G4', .5); rasgueo(t3, ['G2', 'D3', 'G3', 'B3', 'D4'], .56, 1.4, .012)
dedos(t3 + C8, ['D3', 'B3', 'D4', 'G4'], .42); baj(compas(11) + 3 * P, 'B1', .6, .6); [sha(t3 + C8 * k, .26 if k % 2 else .18, k % 2 == 0) for k in range(1, 5)]; caj(compas(11) + 3 * P, 'slap', .32)
[mar(29.375 + k * C8 / 2, p, .40 + .04 * k) for k, p in enumerate(['G4', 'B4', 'D5', 'G5'])]     # el depósito se vuelve a llenar
# ───────── 6. la chuleta: ritmo completo, ligero
LA = ['A2', 'E3', 'G3', 'C4', 'E4', 'C4', 'G3', 'E3']; FC = ['F2', 'C3', 'A3', 'C4', 'E4', 'C4', 'A3', 'C3']
for n, (ps, b1, b2, m) in enumerate([(DO[:4] + LA[:4], 'C2', 'A1', ['E5', None, 'G5', 'E5', None, 'C5', 'E5', None])]):
    t0 = compas(12); rasgueo(t0, ['C3', 'G3', 'C4', 'E4', 'G4'], .60, 2.0, .012); dedos(t0, ps, .42)
    baj(t0, b1, .72, .9); baj(t0 + 1.5 * P, 'G1', .5, .4); baj(t0 + 2 * P, b2, .66, .9); baj(t0 + 3.5 * P, 'E2', .46, .4)
    [mar(t0 + k * C8, p, .44) for k, p in enumerate(m) if p]; vib(t0, 'E4', .30); vib(t0, 'G4', .28, pan=-.1)
    for k in range(8): sha(t0 + k * C8, .26 if k % 2 == 0 else .20, k % 2 == 1)
    for k, v in [(0, 'bass'), (2, 'slap'), (3, 'bass'), (4, 'bass'), (6, 'slap')]: caj(t0 + k * C8, v, .40 if v == 'bass' else .30)
t0 = compas(13); rasgueo(t0, ['F2', 'C3', 'F3', 'A3', 'E4'], .60, 1.6, .012); dedos(t0 + C8, ['C3', 'A3', 'C4', 'E4', 'G4'], .44); baj(t0, 'F1', .72, .8); baj(t0 + 1.5 * P, 'C2', .5, .4); baj(t0 + 2 * P, 'F1', .6, .5)
[mar(t0 + k * C8, p, .46) for k, p in [(0, 'A4'), (1, 'C5'), (2, 'E5'), (4, 'G5')]]; [sha(t0 + k * C8, .26 if k % 2 == 0 else .20, k % 2 == 1) for k in range(5)]; [caj(t0 + k * C8, v, .38) for k, v in [(0, 'bass'), (2, 'slap'), (3, 'bass'), (4, 'bass')]]
# ───────── 7. la pizarra hace tope (sol) y la firma cierra en do
tp = T['sube'][1]; rasgueo(tp, ['G2', 'D3', 'G3', 'B3', 'F4'], .62, 1.3, .012); baj(tp, 'G1', .78, .6); caj(tp, 'bass', .5); gui(tp + C8, 'D4', .4)
fin = compas(14); rasgueo(fin, ['C3', 'G3', 'C4', 'E4', 'G4'], .66, 3.4, .03); baj(fin, 'C2', .75, 2.6); vib(fin, 'E4', .36, 3.4); vib(fin, 'G4', .32, 3.4, -.15); mar(fin, 'C5', .5); mar(fin, 'E4', .4)
gui(fin + C8, 'D5', .40, 2.6); mar(fin + C8, 'D5', .38); gui(fin + 2 * C8, 'E5', .46, 2.8); mar(fin + 2 * C8, 'E5', .48); camp(fin + 2 * C8, 'C6', .32); camp(fin + 3 * C8, 'G6', .20, -.2)
# ───────── mezcla de instrumentos
fil = lambda x, f, k: sosfilt(butter(2, f, k, fs=SR, output='sos'), x, axis=0)
bus['guitarra'] = fil(bus['guitarra'], 95, 'high'); bus['marimba'] = fil(bus['marimba'], 160, 'high'); bus['bajo'] = fil(fil(bus['bajo'], 38, 'high'), 2600, 'low'); bus['percusion'] = fil(bus['percusion'], 60, 'high')
G = dict(guitarra=1.0, marimba=.92, bajo=.95, percusion=2.6, brillo=1.5); mx = sum(bus[k] * G[k] for k in bus)
mx = np.asarray(S.room(mx.astype(np.float32), size=.42, mix=.16), float)[:N]
cola = np.ones(N); q = int(1.1 * SR); cola[-q:] = np.cos(np.linspace(0, np.pi / 2, q)) ** 1.5; mx *= cola[:, None]
sf.write(f'{AQUI}/musica.wav', mx.astype(np.float32), SR, subtype='FLOAT')
print('música pico %.2f' % np.abs(mx).max(), '· medio por bus:', {k: round(20 * np.log10(np.sqrt(np.mean((bus[k] * G[k]) ** 2)) + 1e-9), 1) for k in bus})
