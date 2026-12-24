# Alarga la pista para que dure lo que el vídeo: repite dos compases mientras Antonio espera y el acorde final cae al acabar la voz.
# Uso: python3 montar_musica.py   (assets/musica.mp3 -> assets/musica-36s.mp3; necesita numpy y ffmpeg)
import subprocess, numpy as np
SR, DUR = 48000, 36.0
VUELTA, UNION = 6.665, 13.407   # segundos: duración de dos compases y punto de unión, justo antes de un ataque
CRUCE = .06                     # fundido cruzado, escondido delante del ataque
SUBE = 2.8                      # +9 dB cuando la voz ya ha terminado; con la voz no cambia
s = lambda t: int(round(t * SR))
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', 'assets/musica.mp3', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2)
n, u, c, v = s(DUR), s(UNION), s(CRUCE), s(VUELTA)
r = np.linspace(0, 1, c)[:, None]
m = np.concatenate([a[:u - c], a[u - c:u] * np.cos(r * np.pi / 2) + a[u - c - v:u - v] * np.sin(r * np.pi / 2), a[u - v:]])[:n]
t = np.arange(len(m)) / SR
g = 10 ** (np.interp(t, [32.62, 33.35], [0, 20 * np.log10(SUBE)]) / 20)
g *= np.cos(np.clip((t - 35.1) / .85, 0, 1) * np.pi / 2) ** 2
m = m * g[:, None] / SUBE       # el volumen en el montaje es 0.2 * SUBE
print('duración %.3f s · pico %.2f · acorde final en %.2f s' % (len(m) / SR, np.abs(m).max(), 26.75 + VUELTA))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '256k', 'assets/musica-36s.mp3'], input=m.astype('f4').tobytes(), check=True)
