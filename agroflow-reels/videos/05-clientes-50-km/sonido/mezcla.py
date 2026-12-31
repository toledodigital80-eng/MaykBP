"""Mezcla del vídeo 5: coloca la voz por tramos (tiempos.json), baja la música y los efectos cuando habla y nivela a -14 LUFS.
Sin voz.mp3 mezcla solo la música y los sonidos, al mismo nivel.
Deja tres pistas en ../proyecto/assets (voz, musica, efectos) que, sumadas a volumen 1, dan la mezcla final."""
import json, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, lfilter, resample_poly
from scipy.ndimage import maximum_filter1d, uniform_filter1d
AQUI = os.path.dirname(os.path.abspath(__file__)); SR = 48000; T = json.load(open(f'{AQUI}/../tiempos.json')); DUR = T['dur']; N = int(round(DUR * SR))
media = lambda x, n: np.maximum(uniform_filter1d(x, n), 0)
DB = lambda x: 20 * np.log10(np.maximum(x, 1e-9)); AMP = lambda d: 10 ** (d / 20)
def ponderado(x):                                                 # curva K de BS.1770
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0); return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
def bloques(x, w=.4, h=.1): y = ponderado(x) ** 2; e = np.cumsum(np.vstack([np.zeros((1, 2)), y]), 0); i = np.arange(0, len(x) - int(w * SR), int(h * SR)); return i / SR, ((e[i + int(w * SR)] - e[i]) / int(w * SR)).sum(1)
def lufs(x): m = bloques(x)[1]; m = m[-.691 + 10 * np.log10(m + 1e-12) > -70]; c = -.691 + 10 * np.log10(m.mean()) - 10; m = m[-.691 + 10 * np.log10(m + 1e-12) > c]; return -.691 + 10 * np.log10(m.mean())
# ───────── voz
HAY = os.path.exists(f'{AQUI}/../voz.mp3'); voz = np.zeros((N, 2))
if HAY:
    v0 = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{AQUI}/../voz.mp3', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
    voz = np.zeros(N)
    for s in T['voz']:
        x = v0[int(s['de'] * SR):int(s['a'] * SR)].copy(); a, b = int(.004 * SR), int(.010 * SR); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.linspace(1, 0, b); i = int(round((s['de'] + s['mas']) * SR)); n = min(len(x), N - i); voz[i:i + n] += x[:n]
    voz = sosfilt(butter(2, 75, 'high', fs=SR, output='sos'), voz)
    siseo = sosfilt(butter(2, [5200, 9500], 'band', fs=SR, output='sos'), voz); e = np.sqrt(media(siseo ** 2, int(.006 * SR))); voz -= siseo * (1 - np.minimum(1, (AMP(-31) / np.maximum(e, 1e-6)) ** .5))      # eses más suaves
    e = DB(np.sqrt(media(voz ** 2, int(.02 * SR)))); g = np.minimum(0, -(e + 21) * .45); g = uniform_filter1d(np.minimum(g, np.roll(g, -int(.006 * SR))), int(.045 * SR)); voz *= AMP(g)                       # compresión ligera
    voz = np.stack([voz, voz], 1) * .7071; voz *= AMP(-15.2 - lufs(voz))
# ───────── cuándo habla: baja un poco antes y sube despacio
hab = (np.sqrt(media(voz[:, 0] ** 2, int(.03 * SR))) > AMP(-44)).astype(float); an, de = int(.20 * SR), int(.34 * SR); hab = maximum_filter1d(np.concatenate([hab, np.zeros(de)]), an + de + 1, origin=(de - an) // 2)[:N]; hab = np.clip(uniform_filter1d(hab, int(.2 * SR)), 0, 1)
mus, fx, ag = (sf.read(f'{AQUI}/{n}.wav')[0][:N] for n in ('musica', 'efectos', 'ambiente'))
tt = np.arange(N) / SR
# ───────── volúmenes (dB): con voz / sin voz
MUS = dict(base=-23.0 - lufs(mus), voz=-9.0); FX = dict(base=(-28.0 if HAY else -29.5) - lufs(fx), voz=-8.5); AG = dict(base=-29.5 - lufs(ag), voz=-9.0)
final = np.interp(tt, [T['voz_fin'] + .2, T['voz_fin'] + 1.0], [0, 3.0])                      # al acabar la voz, la música puede crecer
gm = AMP(MUS['base'] + MUS['voz'] * hab + final); gf = AMP(FX['base'] + FX['voz'] * hab); ga = AMP(AG['base'] + AG['voz'] * hab)
mus = mus * gm[:, None]; efe = fx * gf[:, None] + ag * ga[:, None]; mez = voz + mus + efe
# ───────── nivel final y techo
def techo(x, c=AMP(-2.0), ve=.004): n = int(ve * SR); m = maximum_filter1d(np.abs(x).max(1), 2 * n + 1); return uniform_filter1d(np.minimum(1, c / np.maximum(m, 1e-9)), n)
G = np.ones(N)
NIVEL = float(os.environ.get('NIVEL', -14))
for _ in range(5): G *= AMP(NIVEL - lufs(mez * G[:, None])); G *= techo(mez * G[:, None])
A = f'{AQUI}/../proyecto/assets'; os.makedirs(A, exist_ok=True)
for n, x in [('voz', voz), ('musica', mus), ('efectos', efe)]:
    if n == 'voz' and not HAY:
        if os.path.exists(f'{A}/voz.flac'): os.remove(f'{A}/voz.flac')
        continue
    sf.write(f'{A}/{n}.flac', x * G[:, None], SR, subtype='PCM_16')
fin = mez * G[:, None]; sf.write(f'{AQUI}/mezcla.wav', fin.astype(np.float32), SR, subtype='PCM_24'); pico = np.abs(resample_poly(fin, 4, 1, axis=0)).max()
print(f'mezcla {lufs(fin):.1f} LUFS · pico real {DB(pico):.1f} dBTP · recorte máximo {DB(techo(mez * G[:, None]).min()):.1f} dB')
b, V = bloques(voz * G[:, None]); M, F = bloques(mus * G[:, None])[1], bloques(efe * G[:, None])[1]; L = lambda m: -.691 + 10 * np.log10(m + 1e-12); c = L(V) > -24
if HAY: print(f'con voz: voz {np.median(L(V)[c]):.1f} · música {np.median(L(M)[c]):.1f} ({np.median(L(M)[c] - L(V)[c]):.1f}) · efectos {np.median(L(F)[c]):.1f} ({np.median(L(F)[c] - L(V)[c]):.1f})')
if os.environ.get('TABLA'):
    for s in range(int(DUR)): k = (b >= s) & (b < s + 1); print(f'{s:2d}s  voz {L(V[k].mean()):6.1f}  música {L(M[k].mean()):6.1f}  efectos {L(F[k].mean()):6.1f}')
