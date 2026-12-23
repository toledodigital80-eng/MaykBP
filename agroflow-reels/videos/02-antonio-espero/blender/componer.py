"""Une fondo + personajes, suaviza a 30 fps, añade cámara, hojas y color. Uso: python componer.py [A1,B1...]  -> out/v/<plano>.mp4; sin argumentos (o con «unir», solo unir) monta ../proyecto/assets/animacion.mp4"""
import cv2, glob, math, os, random, subprocess, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/out'; W, Hh = 1080, 1920; FIN = 36.1
# plano: inicio, fin, zoom ini, zoom fin, centro del zoom (x, y), temblor
P = dict(A1=(0, 2.5, 1.02, 1.09, .5, .5, 3), A2=(2.5, 4.6, 1.02, 1.07, .5, .56, 4), B1=(4.6, 7.5, 1.02, 1.08, .52, .55, 4), B2=(7.5, 10.6, 1.02, 1.09, .5, .5, 5), B3=(10.6, 13.0, 1.02, 1.08, .52, .55, 4), C1=(13.0, 15.5, 1.02, 1.06, .5, .5, 1), C2=(15.5, 16.8, 1.03, 1.07, .55, .55, 4), C3=(16.8, 18.0, 1.02, 1.06, .5, .52, 3),
         D1=(18.0, 20.2, 1.02, 1.05, .5, .5, 4), D2=(20.2, 21.3, 1.02, 1.05, .5, .55, 4), D3=(21.3, 22.5, 1.02, 1.06, .53, .62, 4), D4=(22.5, 23.7, 1.03, 1.06, .5, .55, 4), E=(23.7, 28.2, 1.0, 1.0, .5, .5, 0), F=(28.2, FIN, 1.10, 1.01, .5, .72, 1.5))
rd = lambda f, m=cv2.IMREAD_COLOR: cv2.imread(f, m)
fit = lambda a: cv2.resize(a, (W, Hh), interpolation=cv2.INTER_LANCZOS4 if a.shape[1] < W else cv2.INTER_AREA)
def pipe(args): return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', *args], stdin=subprocess.PIPE)
def sharpen(a, k=.35): return np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 1.6)) * k, 0, 255)
def leaf(im, x, y, s, a, flip, col, blur):
    q = np.array([(math.cos(t) * s, math.sin(t) * s * .30 * abs(flip)) for t in np.linspace(0, 6.28, 14)]); R = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); q = (q @ R.T + (x, y)); r = int(s * 2 + 12); x0, y0 = int(x) - r, int(y) - r
    if x0 < 0 or y0 < 0 or x0 + 2 * r > W or y0 + 2 * r > Hh: return
    m = np.zeros((2 * r, 2 * r), 'f4'); cv2.fillPoly(m, [np.round((q - (x0, y0)) * 8).astype(int)], 1, cv2.LINE_AA, 3); m = cv2.GaussianBlur(m, (0, 0), blur)[..., None]; im[y0:y0 + 2 * r, x0:x0 + 2 * r] = im[y0:y0 + 2 * r, x0:x0 + 2 * r] * (1 - m) + np.array(col) * m
rng = np.random.default_rng(1); GR = [cv2.resize(rng.normal(0, 1, (Hh // 2 * 2 // 2, W // 2)).astype('f4'), (W, Hh)) for _ in range(6)]
yy, xx = np.mgrid[0:Hh, 0:W]; VG = (1 - .20 * np.clip(((xx / W - .5) ** 2 * 1.6 + (yy / Hh - .5) ** 2) * 2.2 - .12, 0, 1)).astype('f4')[..., None]
def grade(a, i, k):
    a = 1 - (1 - np.clip(a / 255, 0, 1)) ** {'A1': 1.45, 'A2': 1.2, 'C3': 1.15, 'F': 1.15}.get(k, 1.0); l = a.mean(-1, keepdims=True); a = l + (a - l) * {'A1': .86, 'A2': .95}.get(k, 1.06); t = np.array((.965, 1.0, 1.035), 'f4'); a = a * (1 + (t - 1) * (1 if k != 'E' else .5)); a = a + (a * a * (3 - 2 * a) - a) * .22
    return np.clip((a * VG + GR[i % 6][..., None] * .009) * 255, 0, 255)
def plano(k):
    t0, t1, z0, z1, cx, cy, tb = P[k]; n30 = round(t1 * 30) - round(t0 * 30); base = f'{O}/v/{k}_b.mp4'
    fps = '7.5' if k == 'F' else '15'
    if k == 'E': fs = sorted(glob.glob(O + '/e1/*.png')); gen = (fit(rd(f)) for f in fs)
    else:
        fs = sorted(glob.glob(f'{O}/capa_{k}/*.png'))
        if k == 'C1': pl = [fit(rd(f)).astype('f4') for f in sorted(glob.glob(O + '/placa_C1/*.png'))]
        else: bg = fit(rd(f'{O}/placa_{k}.png')).astype('f4')
        def g():
            for i, f in enumerate(fs):
                c = fit(rd(f, cv2.IMREAD_UNCHANGED)).astype('f4'); a = np.clip(c[..., 3:] / 255, 0, 1); b = bg if k != 'C1' else None
                if b is None: q = min(i / 3, len(pl) - 1.001); j = int(q); b = pl[j] * (1 - q + j) + pl[j + 1] * (q - j)
                yield (sharpen(c[..., :3]) * a + b * (1 - a)).astype('u1')     # PNG: color sin premultiplicar
        gen = g()
    if not fs: raise SystemExit('faltan fotogramas de ' + k)
    p = pipe(['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{Hh}', '-r', fps, '-i', '-', '-vf', ('minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1' if k != 'C1' else 'minterpolate=fps=30:mi_mode=blend') + ':scd=none,tpad=stop_mode=clone:stop=60', '-c:v', 'libx264', '-qp', '6', '-preset', 'ultrafast', '-pix_fmt', 'yuv444p', base])
    for a in gen: p.stdin.write(a.tobytes())
    p.stdin.close(); p.wait(); cap = cv2.VideoCapture(base); r = random.Random(k); L = [(r.random() * W, r.random() * Hh, r.uniform(9, 24), r.random() * 6, r.uniform(1.5, 4), r.uniform(240, 460), r.uniform(.7, 3)) for _ in range({'C1': 26, 'C2': 9, 'C3': 5, 'D1': 7}.get(k, 0))]
    q = pipe(['-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{Hh}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '12', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', f'{O}/v/{k}.mp4'])
    for i in range(n30):
        ok, a = cap.read()
        if not ok: raise SystemExit(f'{k}: vídeo corto {i}/{n30}')
        a = a.astype('f4'); t = i / 30; u = i / max(n30 - 1, 1); e = u if k != 'F' else u * u * (3 - 2 * u); z = z0 + (z1 - z0) * e
        lum = a[600:1500].mean() / 110
        for x, y, s, ph, w, v, bl in L: X = (x + math.sin(t * w + ph) * 45 + t * 90) % W; Y = (y + t * v) % Hh; leaf(a, X, Y, s, ph + math.sin(t * w) * 1.2, math.cos(t * w * 1.7 + ph), tuple(c * min(lum, 1.1) for c in (38, 140, 196)), bl)
        s1 = lambda f, o: math.sin(t * f + o) + .5 * math.sin(t * f * 2.3 + o * 2); dx, dy = tb * s1(1.7, len(k) + ord(k[-1])), tb * s1(2.1, ord(k[0]))
        M = np.float32([[z, 0, cx * W * (1 - z) + dx], [0, z, cy * Hh * (1 - z) + dy]])
        if z != 1: a = cv2.warpAffine(a, M, (W, Hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
        q.stdin.write(grade(a, i, k).astype('u1').tobytes())
    q.stdin.close(); q.wait(); os.remove(base); print(k, n30, flush=True)
if __name__ == '__main__':
    ks = [] if 'unir' in sys.argv else sys.argv[1].split(',') if len(sys.argv) > 1 else list(P); [plano(k) for k in ks]
    if len(sys.argv) < 2 or not ks:
        open(O + '/v/lista.txt', 'w').write(''.join(f"file '{k}.mp4'\n" for k in P)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', O + '/v/lista.txt', '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', '-g', '15', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', H + '/../proyecto/assets/animacion.mp4'], check=True)
