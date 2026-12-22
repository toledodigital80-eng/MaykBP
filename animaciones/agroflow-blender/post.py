"""Acabado de óleo + textos + tarjeta final.  python post.py frames salida.mp4 audio.wav | python post.py --still in.png out.png"""
import glob, os, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
cv2.setNumThreads(1); W, H, FPS = 1080, 1920, 24
SHOTS = [("A", 144), ("B", 120), ("C1", 60), ("C2", 90), ("D", 90)]; CARD = 84; XF = 10
GREEN, CREAM, SAGE = (62, 78, 44), (249, 248, 244), (197, 212, 180)
IN = "/usr/share/fonts/opentype/inter/"; F = lambda n, s: ImageFont.truetype(IN + n, s)
# --- pintura: Kuwahara generalizado de 8 sectores + pinceladas orientadas + lienzo
def sectors(r=7):
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); a = np.arctan2(y, x); g = np.exp(-(x * x + y * y) / (2 * (r * .5) ** 2)); K = []
    for i in range(8):
        d = np.abs((a - i * np.pi / 4 + np.pi) % (2 * np.pi) - np.pi); k = np.where(d < np.pi / 4, np.cos(d * 2) ** 2, 0) * g; k[r, r] = g[r, r] * .125; K.append((k / k.sum()).astype(np.float32))
    return K
KS = sectors()
def kuwahara(im):
    num = np.zeros_like(im); den = np.zeros(im.shape[:2], np.float32); sq = im * im
    for k in KS:
        m = cv2.filter2D(im, -1, k, borderType=cv2.BORDER_REFLECT); v = cv2.filter2D(sq, -1, k, borderType=cv2.BORDER_REFLECT) - m * m
        w = 1 / (1 + (np.sqrt(np.clip(v.sum(2), 0, None)) * 60) ** 6); num += m * w[..., None]; den += w
    return num / den[..., None]
def strokes(im, seed):
    """relieve de pincel: ruido arrastrado a lo largo de los contornos de la imagen"""
    s = cv2.resize(im, (W // 2, H // 2), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(s, cv2.COLOR_BGR2GRAY); gx, gy = cv2.Sobel(g, 5, 1, 0), cv2.Sobel(g, 5, 0, 1); b = lambda a: cv2.GaussianBlur(a, (0, 0), 7)
    A, B, C = b(gx * gx) + 1e-6, b(gx * gy) + 4e-6, b(gy * gy) + 3e-6; th = .5 * np.arctan2(2 * B, A - C) + np.pi / 2; vx, vy = np.cos(th).astype(np.float32), np.sin(th).astype(np.float32)
    n = cv2.GaussianBlur(np.random.default_rng(seed).random((H // 2, W // 2)).astype(np.float32), (0, 0), .9); Y, X = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32); acc = n.copy()
    for sg in (1, -1):
        for i in range(1, 9): acc += cv2.remap(n, X + sg * i * 1.4 * vx, Y + sg * i * 1.4 * vy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    acc = (acc - acc.mean()) / acc.std(); e = cv2.Sobel(acc, 5, 1, 1, ksize=3); return cv2.resize(acc * .6 + e * .25, (W, H), interpolation=cv2.INTER_CUBIC)
_c = np.random.default_rng(1).random((H, W)).astype(np.float32); CANVAS = cv2.GaussianBlur(_c, (0, 0), .8) + .06 * (np.sin(np.arange(W) * 1.7)[None] + np.sin(np.arange(H) * 1.7)[:, None]); CANVAS = ((CANVAS - CANVAS.mean()) / CANVAS.std()).astype(np.float32)
_y, _x = np.mgrid[0:H, 0:W].astype(np.float32); VIG = 1 - .20 * np.clip(((_x / W - .5) ** 2 * 1.6 + (_y / H - .5) ** 2 * 1.5) * 1.6, 0, 1)
def finish(path, idx):
    im = cv2.imread(path).astype(np.float32) / 255
    if os.path.basename(path).startswith("B_"):      # el reflejo de los pilotos en la tierra parecía una mancha: se neutraliza
        b, g, r = im[..., 0], im[..., 1], im[..., 2]; y = np.linspace(0, 1, im.shape[0], dtype=np.float32)[:, None]; red = np.clip((r / (np.maximum(g, b) + .03) - 1.05) / .5, 0, 1) * np.clip((y - .583) / .012, 0, 1)
        red = cv2.GaussianBlur(red.astype(np.float32), (0, 0), 1.5)[..., None]; n = (np.maximum(g, b) * .6 + r * .25)[..., None] * np.array([.92, .98, 1.08], np.float32); im = im * (1 - red) + n * red
    hi = np.clip(im - .78, 0, 1); bl = sum(cv2.GaussianBlur(hi, (0, 0), s) for s in (6, 18, 45)); im = 1 - (1 - np.clip(im, 0, 1)) * (1 - np.clip(bl * .55, 0, 1))
    im = np.clip(cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4), 0, 1).astype(np.float32)
    k = kuwahara(im); out = k * .82 + im * .18; st = strokes(k, 100 + idx // 3)
    lum = cv2.cvtColor(out, cv2.COLOR_BGR2GRAY); amp = .020 * (.35 + 1.3 * np.sqrt(np.clip(lum, 0, 1)) * (1.15 - lum)); out = out + (st * amp + CANVAS * .008)[..., None]
    g = cv2.cvtColor(np.clip(out, 0, 1), cv2.COLOR_BGR2GRAY)[..., None]; out = g + (out - g) * 1.12; out = np.clip(out, 0, 1); out = out + .16 * (out * out * (3 - 2 * out) - out); return np.clip(out * VIG[..., None], 0, 1)
# --- textos
CAPS = [(.5, 5.7, ["Cada semana salen", "presupuestos de", "su empresa..."]), (6.4, 10.8, ["...y sin seguimiento,", "se enfrían y el", "cliente se va."]),
        (11.5, 16.6, ["Con seguimiento,", "cada presupuesto", "llega a su cliente."]), (17.6, 20.7, ["AGROFLOW™", "Ningún presupuesto", "sin seguimiento."])]
def caption(lines):
    im = Image.new("RGBA", (W, H)); sh = Image.new("L", (W, H)); f = F("InterDisplay-Bold.otf", 88); d, s = ImageDraw.Draw(im), ImageDraw.Draw(sh); y = 1300
    for i, l in enumerate(lines): p = (96, y + i * 104); s.text((p[0], p[1] + 4), l, font=f, fill=255); d.text(p, l, font=f, fill=SAGE if l.startswith("AGRO") else CREAM)
    d.rounded_rectangle([56, y + 14, 64, y + len(lines) * 104 - 4], 4, fill=SAGE); a = np.asarray(im).astype(np.float32) / 255
    s = np.asarray(sh).astype(np.float32) / 255; s = np.clip(cv2.GaussianBlur(s, (0, 0), 5) * .8 + cv2.GaussianBlur(s, (0, 0), 26) * .9, 0, .75)
    yy = np.arange(H, dtype=np.float32); gr = np.clip((yy - 1080) / 320, 0, 1) * .50; return a[..., 2::-1], a[..., 3], 1 - (1 - s) * (1 - gr[:, None])
CAP = [caption(c[2]) for c in CAPS]
sm = lambda x: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, x)))
def texts(im, t):
    for (a, b, _), (rgb, al, sh) in zip(CAPS, CAP):
        k = sm((t - a) / .45) * sm((b - t) / .35)
        if k <= 0: continue
        im = im * (1 - sh * k)[..., None]; dy = int(round((1 - sm((t - a) / .6)) * 26)); A, C = np.roll(al, dy, 0)[..., None] * k, np.roll(rgb, dy, 0); im = im * (1 - A) + C * A
    return im
def card():
    im = Image.new("RGB", (W, H), GREEN); d = ImageDraw.Draw(im); c = lambda s, f, y, fill: d.text(((W - d.textlength(s, font=f)) / 2, y), s, font=f, fill=fill); B, S_, R = "InterDisplay-Bold.otf", "Inter-SemiBold.otf", "Inter-Regular.otf"
    c("AGROFLOW™", F(B, 128), 560, CREAM); c("Seguimiento comercial", F(S_, 54), 730, SAGE); c("para empresas agrícolas", F(S_, 54), 798, SAGE)
    d.rounded_rectangle([90, 960, W - 90, 1262], 44, fill=CREAM); c("Solicite su Diagnóstico", F(B, 68), 1000, GREEN); c("Comercial Gratuito", F(B, 68), 1082, GREEN); c("30-45 minutos", F(R, 44), 1180, (105, 90, 77))
    c("www.agroflowes.com", F(B, 72), 1370, CREAM); a = np.asarray(im)[..., ::-1].astype(np.float32) / 255; return np.clip(a + CANVAS[..., None] * .008, 0, 1)
def plan(fr):
    L = [os.path.join(fr, f"{s}_{i:04d}.png") for s, n in SHOTS for i in range(1, n + 1)]; miss = [p for p in L if not os.path.exists(p)]
    if miss: sys.exit(f"faltan {len(miss)} fotogramas, p. ej. {miss[0]}")
    return L
def job(a):
    i, L = a; n = len(L); cuts = np.cumsum([s[1] for s in SHOTS])[:-1]
    im = texts(finish(L[min(i, n - 1)], i), i / FPS) if i < n else None
    for c in cuts:                       # fundido corto entre planos (entre C1 y C2 y el resto)
        j = i - (c - XF // 2)
        if 0 <= j < XF: k = (j + 1) / (XF + 1); o = min(n - 1, c) if i < c else c - 1; ot = texts(finish(L[o], i), i / FPS); k = k if i < c else 1 - k; im = im * (1 - k) + ot * k
    if i >= n - 12: k = sm((i - n + 12) / 14); im = CARDIM * k + (im if im is not None else CARDIM) * (1 - k)
    return (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8).tobytes()
CARDIM = card()
if __name__ == "__main__":
    if sys.argv[1] == "--still": im = finish(sys.argv[2], 0); im = texts(im, float(sys.argv[4])) if len(sys.argv) > 4 else im; cv2.imwrite(sys.argv[3], im * 255); sys.exit()
    fr, out, wav = sys.argv[1:4]; L = plan(fr); N = len(L) + CARD
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with ProcessPoolExecutor(4) as ex:
        for b in ex.map(job, ((i, L) for i in range(N)), chunksize=2): p.stdin.write(b)
    p.stdin.close(); sys.exit(p.wait())
