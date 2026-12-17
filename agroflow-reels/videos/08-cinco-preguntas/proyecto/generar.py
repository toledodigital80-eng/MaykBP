# Vídeo 8 · "5 preguntas para saber si pierdes ventas"
# Genera index.html y compositions/*.html. Cambia los textos aquí y ejecuta: python3 generar.py
import os, html

P = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(P, 'compositions'), exist_ok=True)

DUR = 34.0
INTRO = 3.0
QDUR = 5.0
CTA_START = INTRO + 5 * QDUR  # 28

# Paleta: verdes de campo y tierra
C = dict(
    noche='#10261a', verde='#2f6b35', hoja='#8db255', trigo='#e2c27a',
    tierra='#7a5230', crema='#f6efe0', tinta='#ffffff',
)

# (texto, palabras a resaltar en color trigo)
PREGUNTAS = [
    ("¿Tienes presupuestos enviados hace más de una semana a los que nadie ha vuelto a llamar?", "nadie ha vuelto a llamar"),
    ("¿Te llegan consultas por WhatsApp, correo y teléfono… y no están juntas en ningún sitio?", "en ningún sitio"),
    ("Si tu comercial se va de vacaciones, ¿nadie sabe a qué clientes tenía que llamar?", "nadie sabe"),
    ("¿Los contactos de la última feria siguen en un cajón o en el móvil de alguien?", "en un cajón"),
    ("¿No sabes cuántas consultas entraron el mes pasado ni cuántas acabaron en venta?", "No sabes"),
]

BASE_CSS = """
* { margin:0; padding:0; box-sizing:border-box; }
"""


def resalta(texto, clave):
    t = html.escape(texto)
    k = html.escape(clave)
    return t.replace(k, f'<span class="clave">{k}</span>', 1)


def comp(cid, w_css, body, js, dur):
    return f"""<template id="{cid}-template">
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur}">
    <style>
      {BASE_CSS}
      #root {{ position:absolute; inset:0; width:1080px; height:1920px; overflow:hidden; font-family:'Montserrat', sans-serif; color:{C['tinta']}; }}
      {w_css}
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


# ---------- Fondo: MeshGradient de Paper Shaders, gobernado por el tiempo del timeline ----------
fondo_css = f"""
#lienzo {{ position:absolute; left:0; top:0; width:1080px; height:1920px; }}
#velo {{ position:absolute; inset:0; background:
  radial-gradient(120% 80% at 50% 45%, rgba(8,20,12,0.10) 0%, rgba(8,20,12,0.55) 100%); }}
"""
fondo_body = '<canvas id="lienzo" width="540" height="960"></canvas><div id="velo"></div>'
fondo_js = f"""
        const cols = ['{C['noche']}', '{C['verde']}', '#4f7d2c', '{C['tierra']}', '#a9824a', '#1d4a2a'];
        const lienzo = document.querySelector('[data-composition-id="fondo"] #lienzo');
        // MeshGradient de Paper Shaders: se dibuja solo con el tiempo del timeline
        const draw = window.MeshFondo(lienzo, cols, {{ distortion: 0.75, swirl: 0.35, grainOverlay: 0.08 }});
        const reloj = {{ s: 0 }};
        draw(0);
        tl.to(reloj, {{ s: {DUR} * 0.35, duration: {DUR}, ease: 'none', onUpdate: () => draw(reloj.s) }}, 0);
"""
write('fondo.html', comp('fondo', fondo_css, fondo_body, fondo_js, DUR))

# ---------- Intro (0–3 s): el titular está en pantalla desde el fotograma 0 ----------
intro_css = f"""
#bloque {{ position:absolute; left:90px; right:90px; top:330px; text-align:center; }}
#num {{ font-size:300px; font-weight:900; line-height:0.9; color:{C['trigo']}; text-shadow:0 10px 40px rgba(0,0,0,.35); }}
#t1 {{ font-size:92px; font-weight:900; line-height:1.0; letter-spacing:-1px; text-shadow:0 6px 24px rgba(0,0,0,.45); }}
#t2 {{ margin-top:18px; font-size:92px; font-weight:900; line-height:1.0; letter-spacing:-1px; text-shadow:0 6px 24px rgba(0,0,0,.45); }}
#t2 .clave {{ color:{C['trigo']}; }}
#chip {{ display:inline-block; margin-top:56px; padding:22px 44px; border-radius:60px; background:{C['crema']}; color:{C['noche']};
  font-family:'Lato', sans-serif; font-weight:900; font-size:50px; }}
"""
intro_body = """
<div id="bloque">
  <div id="num">5</div>
  <div id="t1">PREGUNTAS PARA SABER</div>
  <div id="t2">SI <span class="clave">PIERDES VENTAS</span></div>
  <div id="chip">Cuenta tus síes ✔</div>
</div>
"""
intro_js = """
        tl.fromTo('#num', { scale: 1 }, { scale: 1.06, duration: 2.6, ease: 'sine.inOut' }, 0.2);
        tl.fromTo('#chip', { y: 0 }, { y: -10, duration: 0.5, ease: 'power2.out' }, 1.2);
        tl.to('#bloque', { x: -140, opacity: 0, duration: 0.25, ease: 'power2.in' }, 2.72);
"""
write('intro.html', comp('intro', intro_css, intro_body, intro_js, INTRO))

# ---------- Preguntas (5 s cada una) ----------
preg_css = f"""
#barra {{ position:absolute; left:150px; right:150px; top:290px; display:flex; gap:14px; }}
#barra .seg {{ flex:1; height:12px; border-radius:6px; background:rgba(255,255,255,.25); }}
#barra .seg.hecho {{ background:{C['trigo']}; }}
#contador {{ position:absolute; left:0; right:0; top:322px; text-align:center; font-family:'Lato',sans-serif; font-weight:900; font-size:46px; color:{C['crema']}; letter-spacing:2px; }}
#tarjeta {{ position:absolute; left:80px; right:80px; top:420px; padding:60px 60px 70px; border-radius:44px;
  background:rgba(12,30,18,.62); border:3px solid rgba(226,194,122,.45); box-shadow:0 30px 80px rgba(0,0,0,.35); }}
#texto {{ font-size:72px; font-weight:800; line-height:1.18; letter-spacing:-0.5px; }}
#texto .clave {{ color:{C['trigo']}; }}
#opciones {{ position:absolute; left:120px; right:120px; top:1105px; display:flex; gap:60px; justify-content:center; }}
.op {{ position:relative; display:flex; align-items:center; gap:26px; padding:26px 48px; border-radius:30px; background:{C['crema']}; color:{C['noche']};
  font-family:'Lato',sans-serif; font-weight:900; font-size:64px; }}
.caja {{ position:relative; width:76px; height:76px; border-radius:16px; border:6px solid {C['noche']}; background:#fff; }}
.relleno {{ position:absolute; inset:-6px; border-radius:16px; background:{C['hoja']}; opacity:0; }}
.check {{ position:absolute; left:16px; top:-4px; width:32px; height:58px; border-right:12px solid #fff; border-bottom:12px solid #fff; transform:rotate(45deg); opacity:0; }}
#si-anillo {{ position:absolute; inset:-14px; border-radius:40px; border:6px solid {C['hoja']}; opacity:0; }}
"""


def pregunta(i, texto, clave):
    segs = ''.join(f'<div class="seg{" hecho" if k <= i else ""}"></div>' for k in range(1, 6))
    body = f"""
<div id="barra">{segs}</div>
<div id="contador">PREGUNTA {i}/5</div>
<div id="tarjeta"><div id="texto">{resalta(texto, clave)}</div></div>
<div id="opciones">
  <div class="op" id="op-si"><div id="si-anillo"></div><div class="caja"><div class="relleno" id="si-relleno"></div><div class="check" id="si-check"></div></div>SÍ</div>
  <div class="op" id="op-no"><div class="caja"></div>NO</div>
</div>
"""
    js = """
        tl.fromTo('#tarjeta', { x: 160, opacity: 0 }, { x: 0, opacity: 1, duration: 0.35, ease: 'power3.out' }, 0);
        tl.fromTo('#opciones', { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.3, ease: 'power2.out' }, 0.45);
        tl.to('#tarjeta', { scale: 1.015, duration: 3.0, ease: 'sine.inOut' }, 0.4);
        tl.to('#op-si', { scale: 0.92, duration: 0.08, ease: 'power2.in' }, 3.55);
        tl.to('#op-si', { scale: 1.0, duration: 0.2, ease: 'back.out(3)' }, 3.63);
        tl.to('#si-relleno', { opacity: 1, duration: 0.12 }, 3.6);
        tl.fromTo('#si-check', { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.2, ease: 'back.out(3)' }, 3.62);
        tl.fromTo('#si-anillo', { opacity: 0.9, scale: 1 }, { opacity: 0, scale: 1.25, duration: 0.5, ease: 'power2.out' }, 3.62);
        tl.to('#op-no', { opacity: 0.45, duration: 0.2 }, 3.65);
        tl.to(['#tarjeta', '#opciones'], { x: -160, opacity: 0, duration: 0.25, ease: 'power2.in' }, 4.72);
"""
    write(f'p{i}.html', comp(f'p{i}', preg_css, body, js, QDUR))


for i, (t, k) in enumerate(PREGUNTAS, start=1):
    pregunta(i, t, k)

# ---------- Cierre (28–34 s) ----------
cta_dur = DUR - CTA_START
cta_css = f"""
#q {{ position:absolute; left:80px; right:80px; top:320px; text-align:center; font-size:110px; font-weight:900; line-height:1.0; text-shadow:0 8px 30px rgba(0,0,0,.45); }}
#q .clave {{ color:{C['trigo']}; }}
#comenta {{ position:absolute; left:0; right:0; top:575px; text-align:center; font-family:'Lato',sans-serif; font-weight:900; font-size:64px; color:{C['crema']}; }}
#pastilla {{ position:absolute; left:110px; right:110px; top:665px; padding:40px 0; border-radius:40px; text-align:center;
  background:{C['trigo']}; color:{C['noche']}; font-size:104px; font-weight:900; letter-spacing:2px; box-shadow:0 24px 60px rgba(0,0,0,.35); }}
#firma {{ position:absolute; left:80px; right:80px; top:960px; text-align:center; }}
#linea {{ width:140px; height:6px; margin:0 auto 40px; border-radius:3px; background:{C['hoja']}; }}
#f1 {{ font-family:'Lato',sans-serif; font-weight:900; font-size:54px; color:{C['crema']}; }}
#f2 {{ margin-top:18px; font-size:60px; font-weight:800; }}
"""
cta_body = """
<div id="q">¿<span class="clave">3 o más</span> síes?</div>
<div id="comenta">Comenta</div>
<div id="pastilla">DIAGNÓSTICO</div>
<div id="firma"><div id="linea"></div><div id="f1">Diagnóstico Comercial Agro Gratuito</div><div id="f2">Maykel Espinosa</div></div>
"""
cta_js = """
        tl.fromTo('#q', { y: 60, opacity: 0 }, { y: 0, opacity: 1, duration: 0.4, ease: 'power3.out' }, 0.0);
        tl.fromTo('#comenta', { opacity: 0 }, { opacity: 1, duration: 0.3 }, 0.7);
        tl.fromTo('#pastilla', { scale: 0.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: 'back.out(2.2)' }, 0.8);
        tl.to('#pastilla', { scale: 1.05, duration: 0.6, ease: 'sine.inOut', yoyo: true, repeat: 3 }, 1.6);
        tl.fromTo('#firma', { y: 40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.4, ease: 'power2.out' }, 1.8);
"""
write('cta.html', comp('cta', cta_css, cta_body, cta_js, cta_dur))

# ---------- Root ----------
hosts = []
hosts.append(f'<div id="h-fondo" class="clip" data-composition-id="fondo" data-composition-src="compositions/fondo.html" data-start="0" data-duration="{DUR}" data-track-index="0" data-track-kind="graphics" style="z-index:0"></div>')
hosts.append(f'<div id="h-intro" class="clip" data-composition-id="intro" data-composition-src="compositions/intro.html" data-start="0" data-duration="{INTRO}" data-track-index="1" data-track-kind="graphics" style="z-index:2"></div>')
for i in range(1, 6):
    s = INTRO + (i - 1) * QDUR
    hosts.append(f'<div id="h-p{i}" class="clip" data-composition-id="p{i}" data-composition-src="compositions/p{i}.html" data-start="{s}" data-duration="{QDUR}" data-track-index="1" data-track-kind="graphics" style="z-index:2"></div>')
hosts.append(f'<div id="h-cta" class="clip" data-composition-id="cta" data-composition-src="compositions/cta.html" data-start="{CTA_START}" data-duration="{cta_dur}" data-track-index="1" data-track-kind="graphics" style="z-index:2"></div>')

audios = [f'<audio id="musica" class="clip" src="assets/musica.mp3" data-start="0" data-duration="{DUR}" data-track-index="2" data-volume="0.55"></audio>']
for i in range(1, 6):
    s = INTRO + (i - 1) * QDUR
    audios.append(f'<audio id="fx-w{i}" class="clip" src="assets/sfx/whoosh-short.mp3" data-start="{s:.2f}" data-duration="0.57" data-track-index="3" data-volume="0.5"></audio>')
    audios.append(f'<audio id="fx-c{i}" class="clip" src="assets/sfx/click.mp3" data-start="{s + 3.58:.2f}" data-duration="0.36" data-track-index="3" data-volume="0.9"></audio>')
audios.append(f'<audio id="fx-cta" class="clip" src="assets/sfx/chime.mp3" data-start="{CTA_START + 0.8:.2f}" data-duration="2.54" data-track-index="3" data-volume="0.55"></audio>')

index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <script src="assets/vendor/mesh-fondo.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:{C['noche']}; }}
      #root {{ position:relative; width:1080px; height:1920px; overflow:hidden; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-duration="{DUR}">
      {chr(10).join('      ' + h for h in hosts).strip()}
      {chr(10).join('      ' + a for a in audios).strip()}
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
print('ok')
