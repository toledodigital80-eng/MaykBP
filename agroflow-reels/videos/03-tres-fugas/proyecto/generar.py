# Vídeo 3 · "Las 3 fugas de ventas de una distribuidora"
# Monta la pizarra animada (assets/animacion.mp4) con la Voz AGROFLOW, la música, los sonidos, los subtítulos palabra a palabra y la llamada a la acción.
# Los tiempos salen de ../tiempos.json y ../palabras-pelicula.json. Genera index.html y compositions/*.html: python3 generar.py
import os, json, html

P = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(P, 'compositions'), exist_ok=True)
T = json.load(open(os.path.join(P, '..', 'tiempos.json'))); PALABRAS = json.load(open(os.path.join(P, '..', 'palabras-pelicula.json')))
DUR = T['dur']; CTA = T['cta'] - .05; FIN_CTA = T['sube'][0] + .1
C = dict(noche='#10261a', trigo='#e2c27a', crema='#f6efe0')
# palabras que se resaltan en color trigo: las que cuentan la historia si solo lees esas
CLAVE = {('tres', 0), ('fugas.', 0), ('agua.', 0), ('seguimiento.', 0), ('nadie', 1), ('llamar.', 0), ('distintos.', 0), ('olvidados.', 0), ('quedaron.', 0), ('igual.', 0), ('tapa', 0), ('fecha', 0), ('sola', 0), ('lunes.', 0)}


def comp(cid, css, body, js, dur):
    return f"""<template id="{cid}-template">
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur}">
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      #root {{ position:absolute; inset:0; width:1080px; height:1920px; overflow:hidden; font-family:'Montserrat', sans-serif; color:#fff; }}
      {css}
    </style>
    {body}
    <script>
      (function () {{
        const tl = gsap.timeline({{ paused: true }});
        {js}
        window.__timelines = window.__timelines || {{}};
        window.__timelines["{cid}"] = tl;
      }})();
    </script>
  </div>
</template>
"""


def escribe(nombre, x):
    with open(os.path.join(P, 'compositions', nombre), 'w') as f: f.write(x)


# ---------- Subtítulos: grupos cortos, palabra que suena con fondo más claro ----------
narr = [w for w in PALABRAS if w['start'] < CTA - .05]; veces = {}
for w in narr:
    k = w['text'].lower(); w['clave'] = (k, veces.get(k, 0)) in CLAVE; veces[k] = veces.get(k, 0) + 1
# líneas cortadas a mano: caben en una fila y respetan las frases (y los cortes que se escriben en la pizarra)
LINEAS = """Tu distribuidora|tiene tres fugas.|Y no son de agua.|Una:|nadie hace|seguimiento.|El agricultor|pregunta|y nadie le vuelve|a llamar.|Dos:|consultas en|sitios distintos.|El móvil,|el correo,|una libreta.
Tres:|presupuestos|olvidados.|Nadie sabe|en qué quedaron.|Más publicidad|es echar|más agua.|Se sale igual.|Primero|tapa las fugas:|una fecha para|volver a llamar,|una sola lista|y un repaso|cada lunes.""".replace('\n', '|').split('|')
grupos, k = [], 0
for l in LINEAS:
    n = len(l.split()); g = narr[k:k + n]; assert ' '.join(w['text'] for w in g) == l, (l, [w['text'] for w in g]); grupos.append(g); k += n
assert k == len(narr)
cuerpo, js = [], []
for i, gr in enumerate(grupos):
    ini = gr[0]['start'] - .03; sig = grupos[i + 1][0]['start'] - .03 if i + 1 < len(grupos) else CTA; fin = min(sig, gr[-1]['end'] + .55); spans = []
    seguido = i > 0 and ini - fin_ant < .02; fin_ant = fin  # si el anterior sigue en pantalla, el relevo es directo: sin fotogramas vacíos
    for j, w in enumerate(gr):
        spans.append(f'<span id="g{i}w{j}" class="w{" clave" if w["clave"] else ""}">{html.escape(w["text"].rstrip(".,:"))}</span>')
        js.append(f"tl.set('#g{i}w{j}', {{ backgroundColor: 'rgba(28,70,34,.96)' }}, {w['start']:.3f});")
    cuerpo.append(f'<div id="g{i}" class="grupo" data-layout-allow-safe-zone>{" ".join(spans)}</div>')
    if seguido:
        js.append(f"tl.set('#g{i}', {{ opacity: 1 }}, {ini:.3f});"); js.append(f"tl.fromTo('#g{i}', {{ y: 9, scale: .97 }}, {{ y: 0, scale: 1, duration: .12, ease: 'power2.out' }}, {ini:.3f});")
    else:
        js.append(f"tl.fromTo('#g{i}', {{ opacity: 0, y: 22, scale: .96 }}, {{ opacity: 1, y: 0, scale: 1, duration: .14, ease: 'power2.out' }}, {max(0, ini):.3f});")
    js.append(f"tl.set('#g{i}', {{ opacity: 0 }}, {fin:.3f});")
css = """
.grupo { position:absolute; left:50px; right:50px; top:272px; text-align:center; opacity:0; white-space:nowrap; }
.w { display:inline-block; padding:10px 17px; margin:6px 1px; border-radius:21px; background:rgba(16,38,26,.86);
  font-size:80px; font-weight:900; line-height:1.05; text-transform:uppercase; letter-spacing:-1px; color:#fff; }
.w.clave { color:#f3d999; }
"""
escribe('subtitulos.html', comp('subtitulos', css, '\n'.join(cuerpo), '\n        '.join(js), round(CTA, 2)))

# ---------- Llamada a la acción: lo que dice la voz, sobre la chuleta terminada ----------
r = lambda t: f'{t - CTA:.3f}'; w = {x['text'].lower().strip('.,:'): x['start'] for x in PALABRAS if x['start'] > CTA - .1}
js = [f"tl.fromTo('#pastilla', {{ scale: .6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: .38, ease: 'back.out(2)' }}, {r(T['cta'])});",
      f"tl.fromTo('#marca', {{ y: -34, opacity: 0 }}, {{ y: 0, opacity: 1, duration: .28, ease: 'back.out(2.4)' }}, {r(w['vídeo'])});",
      f"tl.fromTo('#equipo', {{ y: 18, opacity: 0 }}, {{ y: 0, opacity: 1, duration: .22, ease: 'power2.out' }}, {r(w['revísalo'] - .1)});",
      f"tl.to('#pastilla', {{ scale: 1.045, duration: .3125, ease: 'sine.inOut', yoyo: true, repeat: 3 }}, {r(31.875)});",
      f"tl.to('#todo', {{ y: -420, duration: .22, ease: 'power2.in' }}, {r(T['sube'][0] - .02)});"]
css = f"""
#pastilla {{ position:absolute; left:115px; right:115px; top:252px; height:120px; border-radius:38px; text-align:center; background:{C['trigo']}; color:{C['noche']};
  font-size:72px; font-weight:900; line-height:118px; letter-spacing:-1px; white-space:nowrap; box-shadow:0 20px 50px rgba(0,0,0,.4); opacity:0; }}
#marca {{ display:inline-block; height:64px; width:64px; margin-right:16px; vertical-align:-10px; fill:{C['noche']}; }}
#equipo {{ position:absolute; left:200px; right:200px; top:381px; text-align:center; color:{C['crema']}; font-size:47px; font-weight:800; white-space:nowrap; opacity:0; }}
"""
body = '<div id="todo"><div id="pastilla" data-layout-allow-safe-zone><svg id="marca" viewBox="0 0 24 24"><path d="M6 2h12a1 1 0 0 1 1 1v19l-7-5.2L5 22V3a1 1 0 0 1 1-1z"/></svg>Guarda el vídeo</div><div id="equipo">y revísalo con tu equipo</div></div>'
escribe('cta.html', comp('cta', css, body, '\n        '.join(js), round(FIN_CTA + .15 - CTA, 2)))

# ---------- Película ----------
hosts = [
    f'<video id="anim" class="clip" src="assets/animacion.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:0"></video>',
    f'<div id="h-subs" class="clip" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html" data-start="0" data-duration="{round(CTA, 2)}" data-track-index="1" data-track-kind="captions" style="z-index:2"></div>',
    f'<div id="h-cta" class="clip" data-composition-id="cta" data-composition-src="compositions/cta.html" data-start="{round(CTA, 2)}" data-duration="{round(FIN_CTA + .15 - CTA, 2)}" data-track-index="2" data-track-kind="graphics" style="z-index:2"></div>',
    *[f'<audio id="{n}" class="clip" src="assets/{n}.flac" data-start="0" data-duration="{DUR}" data-track-index="{k}" data-volume="1"></audio>' for k, n in enumerate(('voz', 'musica', 'efectos'), 3)],
]
index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:{C['noche']}; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-duration="{DUR}">
      {(chr(10) + '      ').join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
with open(os.path.join(P, 'index.html'), 'w') as f: f.write(index)
print(len(grupos), 'grupos:', ' | '.join(' '.join(x['text'] for x in gr) for gr in grupos))
