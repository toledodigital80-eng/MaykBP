"""Dibuja las texturas de la oficina: presupuesto con sello, nota adhesiva y esfera del reloj. Uso: python papeles.py <Inter-Regular> <Inter-Bold> <letra manuscrita>"""
import os, sys, math, random; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets/textures/'); R, B, M = sys.argv[1:4]; rng = random.Random(7); T = lambda f, s: ImageFont.truetype(f, s)
def grano(im, k): n = Image.effect_noise(im.size, k).convert('L'); return ImageChops.add(im, Image.merge('RGB', [n] * 3), 1, -128)
# presupuesto (sin cifras: los importes son trazos)
w, h = 1400, 1980; im = Image.new('RGB', (w, h), (243, 240, 230)); d = ImageDraw.Draw(im); g, t, v = (150, 152, 150), (38, 42, 46), (47, 94, 54)
d.ellipse((120, 120, 220, 220), fill=v); d.pieslice((140, 95, 260, 215), 90, 180, fill=(122, 160, 74))
for i, L in enumerate((300, 240, 270)): d.rounded_rectangle((950, 130 + i * 34, 950 + L, 142 + i * 34), 6, fill=g)
d.text((118, 300), 'PRESUPUESTO', font=T(B, 124), fill=t); d.text((122, 470), 'Cliente: Antonio', font=T(B, 50), fill=t); d.text((122, 540), 'Renovación del riego · Finca de almendros', font=T(R, 42), fill=(74, 78, 82)); y = 680
d.rectangle((118, y, w - 118, y + 74), fill=v)
for x, s in ((150, 'Concepto'), (850, 'Uds.'), (1080, 'Importe')): d.text((x, y + 13), s, font=T(B, 40), fill=(250, 250, 244))
for i, s in enumerate(('Tubería de goteo', 'Goteros', 'Filtro', 'Válvulas', 'Montaje en finca')):
    yy = y + 104 + i * 92; d.text((150, yy), s, font=T(R, 42), fill=t); d.rounded_rectangle((860, yy + 18, 860 + rng.randint(50, 90), yy + 34), 8, fill=g); d.rounded_rectangle((1090, yy + 18, 1090 + rng.randint(110, 170), yy + 34), 8, fill=g); d.line((118, yy + 74, w - 118, yy + 74), fill=(205, 203, 194), width=3)
d.text((850, y + 610), 'Total', font=T(B, 52), fill=t); d.rounded_rectangle((1060, y + 632, 1262, y + 654), 10, fill=(90, 92, 92))
for i in range(5): d.rounded_rectangle((122, 1540 + i * 36, 122 + rng.randint(620, 1080), 1551 + i * 36), 5, fill=(188, 187, 180))
s = Image.new('L', (900, 300), 0); q = ImageDraw.Draw(s); q.rounded_rectangle((12, 12, 888, 288), 26, outline=255, width=15); f = T(B, 142); b = q.textbbox((0, 0), 'SIN ENVIAR', font=f); q.text(((900 - b[2] + b[0]) / 2 - b[0], (300 - b[3] + b[1]) / 2 - b[1]), 'SIN ENVIAR', font=f, fill=255)
n = Image.effect_noise((225, 75), 90).resize((900, 300)).point(lambda x: 255 if x > 88 else 110); s = ImageChops.multiply(s, n).filter(ImageFilter.GaussianBlur(1.4)).rotate(13, expand=True, resample=Image.BICUBIC); im.paste((176, 30, 26), (330, 1150), s); grano(im, 7).save(A + 'presupuesto.jpg', quality=90)
# nota adhesiva
im = Image.new('RGB', (760, 760), (246, 205, 62)); d = ImageDraw.Draw(im)
for yy in range(150): d.line((0, yy, 760, yy), fill=(236 + yy // 15, 192 + yy // 12, 46 + yy // 10))
s = Image.new('L', im.size, 0); q = ImageDraw.Draw(s); q.text((84, 150), 'Llamar a', font=T(M, 178), fill=255); q.text((78, 330), 'Antonio', font=T(M, 218), fill=255); q.line([(88 + i * 5.6, 590 + 9 * math.sin(i / 14)) for i in range(98)], fill=255, width=13); s = s.rotate(4, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(.8)); im.paste((24, 34, 78), (0, 0), s); grano(im, 6).save(A + 'nota.jpg', quality=90)
# esfera del reloj
im = Image.new('RGB', (900, 900), (238, 234, 222)); d = ImageDraw.Draw(im)
for i in range(60): a = i * math.pi / 30; r0 = 365 if i % 5 else 335; d.line([(450 + math.sin(a) * r, 450 - math.cos(a) * r) for r in (r0, 405)], fill=t, width=6 if i % 5 else 15)
for i in range(1, 13): a = i * math.pi / 6; d.text((450 + math.sin(a) * 272, 450 - math.cos(a) * 272), str(i), font=T(B, 92), fill=t, anchor='mm')
im.save(A + 'esfera.jpg', quality=90); print('ok')
