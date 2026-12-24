# Vídeo 2 · "Antonio esperó tres semanas una llamada"
# Monta la animación pintada (assets/animacion.mp4) con la Voz AGROFLOW, la música, subtítulos palabra a palabra y el cierre.
# Genera index.html y compositions/*.html: python3 generar.py
import os, json, html

P = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(P, 'compositions'), exist_ok=True)

DUR = 36.0
CTA_START = 28.2
VOZ = 32.76
PALABRAS = json.load(open(os.path.join(P, '..', 'voz-palabras.json')))

C = dict(noche='#10261a', verde='#2f6b35', hoja='#8db255', trigo='#e2c27a', tierra='#7a5230', crema='#f6efe0')
# palabras que se resaltan en color trigo
CLAVE = {'tres', 'semanas', 'otro.', 'riego.', 'precio.', 'semana»,', 'dos.', 'tercera,', 'ganas.', 'nadie', 'volvió', 'llamar.'}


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


def write(name, content):
    with open(os.path.join(P, 'compositions', name), 'w') as f:
        f.write(content)


# ---------- Subtítulos (0 – 28.2 s): grupos cortos, palabra activa en trigo ----------
narr = [w for w in PALABRAS if w['start'] < CTA_START - 0.05]
# corta en la puntuación o cuando la línea pasaría de ~18 letras; nunca deja al final una palabra corta que pide la siguiente
DEBIL = {'el', 'la', 'de', 'a', 'y', 'una', 'un', 'tu', 'su', 'con', 'por', 'lo', 'le', 'se', 'no', 'tres', 'al', 'otro', '«te', 'esta'}
grupos, g = [], []
for i, w in enumerate(narr):
    g.append(w)
    sig = narr[i + 1]['text'] if i + 1 < len(narr) else ''
    largo = len(' '.join(x['text'] for x in g) + ' ' + sig)
    if w['text'][-1] in '.,»?…' or (largo > 19 and w['text'].lower() not in DEBIL):
        grupos.append(g); g = []
if g: grupos.append(g)

sub_body, sub_js = [], []
for i, gr in enumerate(grupos):
    ini = gr[0]['start']
    fin = grupos[i + 1][0]['start'] if i + 1 < len(grupos) else min(gr[-1]['end'] + 0.3, CTA_START - 0.05)
    spans = []
    for j, w in enumerate(gr):
        cls = 'w clave' if w['text'] in CLAVE else 'w'
        spans.append(f'<span id="g{i}w{j}" class="{cls}">{html.escape(w["text"])}</span>')
        sub_js.append(f"tl.set('#g{i}w{j}', {{ backgroundColor: 'rgba(28,70,34,.96)' }}, {w['start']:.3f});")
    sub_body.append(f'<div id="g{i}" class="grupo">{" ".join(spans)}</div>')
    sub_js.append(f"tl.fromTo('#g{i}', {{ opacity: 0, y: 24, scale: .96 }}, {{ opacity: 1, y: 0, scale: 1, duration: .14, ease: 'power2.out' }}, {ini:.3f});")
    sub_js.append(f"tl.set('#g{i}', {{ opacity: 0 }}, {fin - 0.02:.3f});")

sub_css = f"""
.grupo {{ position:absolute; left:70px; right:70px; top:330px; text-align:center; opacity:0; }}
.w {{ display:inline-block; padding:10px 22px; margin:6px 2px; border-radius:22px; background:rgba(16,38,26,.78);
  font-size:84px; font-weight:900; line-height:1.05; text-transform:uppercase; letter-spacing:-1px; color:#fff; }}
.w.clave {{ color:#f3d999; }}
.w.on {{ background:rgba(28,70,34,.96); }}
"""
write('subtitulos.html', comp('subtitulos', sub_css, '\n'.join(sub_body), '\n        '.join(sub_js), CTA_START))

# ---------- Cierre (28.2 – 36 s) ----------
cta = [w for w in PALABRAS if w['start'] >= CTA_START - 0.05]
pregunta = [w for w in cta if w['start'] < 30.66]
q_spans = ' '.join(f'<span id="q{j}" class="qw{" clave" if w["text"].startswith("Antonios") else ""}">{html.escape(w["text"])}</span>' for j, w in enumerate(pregunta))
cta_js = [f"tl.fromTo('#q{j}', {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: .18, ease: 'power2.out' }}, {w['start'] - CTA_START:.3f});" for j, w in enumerate(pregunta)]
cta_js += [
    "tl.fromTo('#velo', { opacity: 0 }, { opacity: 1, duration: .5 }, 0);",
    f"tl.fromTo('#pastilla', {{ scale: .6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: .45, ease: 'back.out(2.2)' }}, {30.68 - CTA_START:.2f});",
    f"tl.fromTo('#revisamos', {{ opacity: 0 }}, {{ opacity: 1, duration: .3 }}, {31.8 - CTA_START:.2f});",
    f"tl.to('#pastilla', {{ scale: 1.04, duration: .55, ease: 'sine.inOut', yoyo: true, repeat: 3 }}, {32.2 - CTA_START:.2f});",
    f"tl.fromTo('#firma', {{ y: 40, opacity: 0 }}, {{ y: 0, opacity: 1, duration: .45, ease: 'power2.out' }}, {32.9 - CTA_START:.2f});",
]
cta_css = f"""
#velo {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(16,38,26,.22) 0%, rgba(16,38,26,.14) 42%, rgba(16,38,26,0) 66%); }}
#q {{ position:absolute; left:70px; right:70px; top:330px; text-align:center; font-size:86px; font-weight:900; line-height:1.08; letter-spacing:-1px;
  text-shadow:0 6px 26px rgba(0,0,0,.5); }}
.qw {{ display:inline-block; opacity:0; }}
.qw.clave {{ color:{C['trigo']}; }}
#pastilla {{ position:absolute; left:110px; right:110px; top:668px; padding:34px 0; border-radius:40px; text-align:center; opacity:0;
  background:{C['trigo']}; color:{C['noche']}; font-size:66px; font-weight:900; white-space:nowrap; box-shadow:0 24px 60px rgba(0,0,0,.35); }}
#revisamos {{ position:absolute; left:290px; right:290px; top:836px; padding:8px 0 12px; border-radius:30px; background:rgba(16,38,26,.8); text-align:center; font-family:'Lato',sans-serif; font-weight:900; font-size:52px; color:{C['crema']}; opacity:0;
  text-shadow:0 4px 18px rgba(0,0,0,.5); }}
#firma {{ position:absolute; left:70px; right:70px; top:942px; padding:24px 20px 28px; border-radius:36px; text-align:center; opacity:0; background:rgba(16,38,26,.82); }}
#linea {{ width:120px; height:6px; margin:0 auto 18px; border-radius:3px; background:{C['hoja']}; }}
#f1 {{ font-family:'Lato',sans-serif; font-weight:900; font-size:50px; color:{C['crema']}; }}
#f2 {{ margin-top:8px; font-size:58px; font-weight:800; }}
"""
cta_body = f"""
<div id="velo"></div>
<div id="q">{q_spans}</div>
<div id="pastilla">Escríbeme por privado</div>
<div id="revisamos">y lo revisamos</div>
<div id="firma"><div id="linea"></div><div id="f1">Diagnóstico Comercial Agro Gratuito</div><div id="f2">Maykel Espinosa</div></div>
"""
write('cta.html', comp('cta', cta_css, cta_body, '\n        '.join(cta_js), round(DUR - CTA_START, 2)))

# ---------- Root ----------
hosts = [
    f'<video id="anim" class="clip" src="assets/animacion.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:0"></video>',
    f'<div id="h-subs" class="clip" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html" data-start="0" data-duration="{CTA_START}" data-track-index="1" data-track-kind="captions" style="z-index:2"></div>',
    f'<div id="h-cta" class="clip" data-composition-id="cta" data-composition-src="compositions/cta.html" data-start="{CTA_START}" data-duration="{round(DUR - CTA_START, 2)}" data-track-index="2" data-track-kind="graphics" style="z-index:2"></div>',
]
audios = [
    f'<audio id="voz" class="clip" src="assets/voz.mp3" data-start="0" data-duration="{VOZ}" data-track-index="3" data-volume="1"></audio>',
    f'<audio id="musica" class="clip" src="assets/musica-36s.mp3" data-start="0" data-duration="{DUR}" data-track-index="4" data-volume="0.56"></audio>',
]
# un roce suave en cada cambio de plano (barrido de pincel) y una campanilla en la llamada a la acción
for k, s in enumerate([4.3, 12.7, 17.7, 23.4]):
    audios.append(f'<audio id="fx-w{k}" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{s}" data-duration="0.57" data-track-index="5" data-volume="0.22"></audio>')
audios.append(f'<audio id="fx-cta" class="clip" src="assets/sfx/chime.mp3" data-start="30.7" data-duration="2.54" data-track-index="5" data-volume="0.35"></audio>')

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
      {(chr(10) + '      ').join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
with open(os.path.join(P, 'index.html'), 'w') as f:
    f.write(index)
print('ok', len(grupos), 'grupos de subtítulos')
