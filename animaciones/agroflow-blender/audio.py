"""Banda sonora sintetizada (sin samples): viento, golpe de contraventana, papel, grillos, motor, pájaros y música.  python audio.py out.wav"""
import sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 44100; DUR = 24.5; N = int(SR * DUR); t = np.arange(N) / SR; r = np.random.default_rng(4); out = np.zeros((N, 2))
bp = lambda x, a, b: sosfilt(butter(2, [a, b], "band", fs=SR, output="sos"), x)
env = lambda *k: np.interp(t, [p[0] for p in k], [p[1] for p in k])
def put(x, at, g=1, pan=0):
    i = int(at * SR); x = x[:max(0, N - i)]; out[i:i + len(x), 0] += x * g * np.sqrt((1 - pan) / 2); out[i:i + len(x), 1] += x * g * np.sqrt((1 + pan) / 2)
# viento
for ch in (0, 1):
    w = r.normal(size=N); w = bp(w, 120, 700) * (1 + .5 * np.sin(t * 1.7 + ch)) + .35 * bp(r.normal(size=N), 700, 2200) * (1 + np.sin(t * 2.3 + ch * 2)) / 2
    out[:, ch] += w * env((0, .05), (1.8, .10), (2.1, .42), (3.2, .3), (6, .1), (10.8, .06), (13, .16), (16, .16), (18, .06), (21, .02), (24.5, 0))
def burst(d, a, b, k): n = int(d * SR); return bp(r.normal(size=n), a, b) * np.exp(-np.arange(n) / SR * k)
for q in np.arange(1.35, 1.95, .09): put(burst(.08, 300, 1800, 70), q, .35 * (q - 1.0), .3)          # tiembla
th = np.sin(2 * np.pi * np.cumsum(np.interp(np.arange(int(.35 * SR)) / SR, [0, .3], [170, 70])) / SR) * np.exp(-np.arange(int(.35 * SR)) / SR * 14)
put(th, 2.18, .55, .3); put(burst(.2, 250, 3000, 32), 2.18, 1.1, .3); put(burst(.12, 250, 2600, 45), 2.52, .4, .2)
def flutter(at, g, pan): n = int(.35 * SR); q = np.arange(n) / SR; put(bp(r.normal(size=n), 1800, 7500) * np.exp(-q * 9) * (np.sin(2 * np.pi * r.uniform(14, 24) * q) ** 2), at, g, pan)
for q in np.sort(2.2 + 3.4 * r.random(34) ** 1.2): flutter(q, .17, r.uniform(-.8, .8))
for i in range(11): put(burst(.1, 1200, 6000, 45), 6.15 + .16 * i, .22, r.uniform(-.6, .6))
for i in range(6): flutter(11.35 + .09 * i, .16, r.uniform(-.6, .6)); put(burst(.05, 2200, 8000, 80), 11.95 + .09 * i, .5, 0); put(burst(.05, 2200, 8000, 80), 12.3 + .09 * i, .5, 0)
put(burst(1.6, 500, 2600, 1.6)[::-1] * .5, 12.2, .5); put(burst(.08, 900, 4000, 60), 18.95, .5, .1)
# noche: grillos y motor que se aleja
cr = np.sin(2 * np.pi * 4350 * t) * (np.sin(2 * np.pi * 27 * t) > 0) * (np.sin(2 * np.pi * 1.55 * t) > .1); cr2 = np.sin(2 * np.pi * 3900 * t) * (np.sin(2 * np.pi * 24 * t) > 0) * (np.sin(2 * np.pi * 1.15 * t + 1) > .25)
ne = env((5.8, 0), (6.8, 1), (10.4, 1), (11.3, 0)); out[:, 0] += cr * ne * .016; out[:, 1] += cr2 * ne * .014
ph = 2 * np.pi * np.cumsum(env((6, 46), (7.2, 62), (7.6, 50), (9, 68), (11, 64))) / SR; en = sum(np.sin(ph * k + k) / k for k in range(1, 9)) + .5 * bp(r.normal(size=N), 60, 260); en = sosfilt(butter(2, 480, "low", fs=SR, output="sos"), en)
for ch in (0, 1): out[:, ch] += en * env((5.9, 0), (6.1, .12), (7.5, .085), (9, .035), (11, 0))
# pájaros al amanecer
def bird(at, f, g, pan):
    for j in range(r.integers(2, 5)): n = int(r.uniform(.05, .11) * SR); q = np.arange(n) / n; put(np.sin(2 * np.pi * np.cumsum(f * (1 + .22 * np.sin(q * np.pi * r.uniform(1, 2.5)))) / SR) * np.sin(np.pi * q) ** 2, at + j * .12, g, pan)
for q in np.concatenate([r.uniform(11.6, 16.3, 9), r.uniform(16.6, 21.5, 12)]): bird(q, r.uniform(2600, 4300), .030, r.uniform(-.9, .9))
# música: cuerda pulsada (Karplus-Strong) + colchón. Re menor → Fa mayor/Re mayor al amanecer
mus = np.zeros((N + 4 * SR, 2)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(m, at, g, pan=0, d=2.6):
    P = int(SR / hz(m)); n = int(d * SR); y = np.zeros(n); b = np.convolve(r.uniform(-1, 1, P), np.ones(5) / 5, "same"); y[:P] = b
    for k in range(P, n, P): e = min(P, n - k); prev = y[k - P:k - P + e]; y[k:k + e] = .4975 * (prev + np.roll(prev, 1))
    y = np.interp(np.arange(n) * (P + .5) * hz(m) / SR, np.arange(n), y)   # afina: el periodo entero desafina los agudos
    y *= np.minimum(1, np.arange(n) / 60) * np.linspace(1, 0, n); i = int(at * SR); y = y[:max(0, len(mus) - i)]; mus[i:i + len(y), 0] += y * g * np.sqrt((1 - pan) / 2); mus[i:i + len(y), 1] += y * g * np.sqrt((1 + pan) / 2)
def pad(ms, a, b, g):
    i, j = int(a * SR), int(b * SR); q = np.arange(j - i) / SR; e = np.minimum(1, q / 1.2) * np.minimum(1, (q[-1] - q) / 1.2)
    for m in ms:
        for ch, dt in ((0, -.6), (1, .7)): mus[i:j, ch] += g * e * sum(np.sin(2 * np.pi * (hz(m) + dt) * k * q + k * m) / k ** 2.2 for k in (1, 2, 3))
CH = [(0, 3.1, (50, 57, 62, 65)), (2.9, 6.2, (46, 53, 62, 65)), (5.9, 8.7, (50, 57, 60, 65)), (8.4, 11.5, (45, 52, 57, 61)), (11.2, 13.8, (53, 57, 60, 65)), (13.5, 16.3, (48, 55, 60, 64)), (16, 18.9, (46, 53, 58, 65)), (18.6, 21.4, (48, 55, 64, 67)), (21.1, 24.5, (53, 60, 65, 69))]
for a, b, ms in CH:
    pad(ms, a, b, .020 if a < 11 else .026); pluck(ms[0], a + .15, .42, -.1)
    pat = (1, 2, 3, 2) if a < 5 else (1, None, 3, None) if a < 11 else (1, 2, 3, 2, 3, 1, 3, 2); st = .7 if a < 11 else .35
    for k in range(int((b - a - .3) / st)):
        n = pat[k % len(pat)]; 
        if n is not None and a < 21: pluck(ms[n] + (12 if a > 11 and k % 2 else 0), a + .15 + (k + (0 if a > 11 else .5)) * st, .26 + .08 * r.random(), r.uniform(-.5, .5))
for i, h in enumerate((15.25, 15.75, 16.25)): pluck((77, 79, 84)[i] - 0, h - .0, .34, (-.5, 0, .5)[i])   # las casas se encienden
for i, m in enumerate((65, 69, 72, 77)): pluck(m, 21.25 + .09 * i, .34, -.3 + .2 * i, 3.2)
L = int(1.9 * SR); ir = r.normal(size=(L, 2)) * np.exp(-np.arange(L) / SR * 3.2)[:, None]; ir = np.stack([bp(ir[:, c], 200, 5000) for c in (0, 1)], 1); ir /= np.sqrt((ir ** 2).sum(0))
mus = mus[:N] + .22 * np.stack([fftconvolve(mus[:, c], ir[:, c])[:N] for c in (0, 1)], 1); out = out * .8 + .09 * np.stack([fftconvolve(out[:, c], ir[:, c])[:N] for c in (0, 1)], 1) + mus * .95
out *= np.minimum(1, t / .3)[:, None] * np.minimum(1, (DUR - t) / 1.4)[:, None]; out = np.tanh(out / np.abs(out).max() * 1.5); out *= .84 / np.abs(out).max(); wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16))
