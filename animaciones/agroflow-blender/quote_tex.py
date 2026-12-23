"""Dibuja la textura del presupuesto (datos ficticios, sin nombres)."""
import os
from PIL import Image, ImageDraw, ImageFont
def make(path):
    W, H = 720, 1000
    im = Image.new("RGB", (W, H), (250, 244, 228)); d = ImageDraw.Draw(im)
    B = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
    f = lambda s: ImageFont.truetype(B, s) if os.path.exists(B) else ImageFont.load_default(s)
    g, k, l = (62, 78, 44), (60, 58, 54), (150, 146, 136)
    d.rectangle([0, 0, W, 34], fill=g)
    d.text((60, 80), "PRESUPUESTO", font=f(76), fill=g)
    for i, w in enumerate((330, 260, 300)): d.rounded_rectangle([60, 200 + i * 34, 60 + w, 214 + i * 34], 7, fill=l)
    d.rectangle([60, 340, W - 60, 388], fill=g)
    for i in range(7):
        y = 420 + i * 52
        d.rounded_rectangle([72, y, 72 + (300, 240, 330, 210, 280, 320, 190)[i], y + 14], 7, fill=k)
        d.rounded_rectangle([W - 180, y, W - 78, y + 14], 7, fill=k)
        d.line([60, y + 33, W - 60, y + 33], fill=(210, 204, 190), width=3)
    d.text((330, 825), "TOTAL", font=f(50), fill=g)
    d.rounded_rectangle([W - 210, 838, W - 72, 868], 8, fill=g)
    im.save(path)
