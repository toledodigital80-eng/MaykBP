# Vídeo 5 · "Tus clientes potenciales en 50 km"
# Monta el mapa (assets/mapa.mp4) con los rótulos, la lista, los subtítulos palabra a palabra y el cierre.
# Los tiempos salen de ../tiempos.json y ../palabras-pelicula.json; las posiciones, de posiciones.json. Genera index.html y compositions/*.html: python3 generar.py
import os, json, html

P = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(P, 'compositions'), exist_ok=True)
lee = lambda n: json.load(open(os.path.join(P, n)))
T, PALABRAS, POS = lee('../tiempos.json'), lee('../palabras-pelicula.json'), lee('posiciones.json')
DUR = T['dur']; C = dict(noche='#10261a', trigo='#e2c27a', crema='#f6efe0'); J = lambda o: json.dumps(o, separators=(',', ':'))
FUENTES = """@font-face { font-family:'Montserrat'; src:url(assets/fonts/Montserrat.woff2) format('woff2'); font-weight:100 900; }
      @font-face { font-family:'Barlow Condensed'; src:url(assets/fonts/BarlowCondensed-600.woff2) format('woff2'); font-weight:600; }
      @font-face { font-family:'Barlow Condensed'; src:url(assets/fonts/BarlowCondensed-500.woff2) format('woff2'); font-weight:500; }"""
# posición interpolada entre fotogramas: la misma que tiene el mapa en ese instante
SIGUE = "const en=(o,t)=>{const k=Math.max(0,Math.min(o.p.length-1.001,t*30-o.f0)),i=Math.floor(k),f=k-i,a=o.p[i],b=o.p[i+1];return [a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f];};"


def comp(cid, css, body, js, dur):
    return f"""<template id="{cid}-template">
  <div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920" data-duration="{dur}">
    <style>
      {FUENTES}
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


# ---------- Rótulos sobre el mapa: «Tu almacén», «50 km» y la nota ----------
a0, a1 = T['rotulo_almacen']; k0, k1 = T['rotulo_50']; n0, n1 = T['nota']; FIN_ROT = round(n1 + .4, 2)
css = """
.rot { position:absolute; left:0; top:0; font-family:'Barlow Condensed', sans-serif; font-weight:600; line-height:1; white-space:nowrap; color:#fff3d8; text-shadow:0 2px 14px rgba(3,10,9,.95), 0 0 4px rgba(3,10,9,.8); }
.sigue { position:absolute; left:0; top:0; width:0; height:0; will-change:transform; }
#almacen-t { left:-204px; top:-164px; font-size:76px; opacity:0; }
#almacen-g { position:absolute; left:-60px; top:-90px; width:80px; height:110px; overflow:visible; }
#km-t { right:0; left:auto; top:0; font-size:116px; opacity:0; }
#km-p { position:absolute; left:-11px; top:-11px; width:22px; height:22px; border-radius:50%; background:#fff3d8; box-shadow:0 0 22px 6px rgba(255,205,130,.75); opacity:0; }
#nota { position:absolute; left:66px; top:1486px; font-family:'Barlow Condensed', sans-serif; font-weight:500; font-size:36px; line-height:1.1; color:#f6efe0; text-shadow:0 1px 8px rgba(3,10,9,.95), 0 0 3px rgba(3,10,9,.8); opacity:0; }
"""
body = """<div id="almacen" class="sigue">
      <svg id="almacen-g" viewBox="-60 -90 80 110" fill="none" stroke-linecap="round">
        <path id="g1" d="M-46 -70L0 0" stroke="rgba(3,10,9,.55)" stroke-width="8" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
        <path id="g2" d="M-46 -70L0 0" stroke="#fff3d8" stroke-width="3.5" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
        <circle id="g3" r="8" fill="#fff3d8" stroke="rgba(3,10,9,.6)" stroke-width="3" opacity="0"/>
      </svg>
      <div id="almacen-t" class="rot" data-layout-allow-overlap>Tu almacén</div>
    </div>
    <div id="punto" class="sigue"><div id="km-p"></div></div>
    <div id="km" class="sigue"><div id="km-t" class="rot" data-layout-allow-overlap>50 km</div></div>
    <div id="nota">Ejemplo ilustrativo</div>"""
js = f"""{SIGUE}
        const POS = {J(dict(techo=POS['techo'], km=POS['km']))}, q = (s) => document.querySelector(s), o = {{ t: 0 }};
        const pinta = () => {{
          const [x, y] = en(POS.techo, o.t); q('#almacen').style.transform = `translate(${{x.toFixed(1)}}px,${{y.toFixed(1)}}px)`;
          const [u, v] = en(POS.km, o.t); q('#punto').style.transform = `translate(${{u.toFixed(1)}}px,${{v.toFixed(1)}}px)`;
          q('#km').style.transform = `translate(${{Math.min(u - 34, 1000).toFixed(1)}}px,${{Math.max(v - 164, 410).toFixed(1)}}px)`;      // a la izquierda del arranque del círculo, sin tocar los subtítulos
        }};
        pinta();
        tl.to(o, {{ t: {FIN_ROT}, duration: {FIN_ROT}, ease: 'none', onUpdate: pinta }}, 0);
        tl.fromTo('#g3', {{ opacity: 0 }}, {{ opacity: 1, duration: .08 }}, {a0:.3f});
        tl.to(['#g1', '#g2'], {{ strokeDashoffset: 0, duration: .22, ease: 'power2.out' }}, {a0:.3f});
        tl.fromTo('#almacen-t', {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: .26, ease: 'power2.out' }}, {a0 + .12:.3f});
        tl.to(['#almacen-t', '#almacen-g'], {{ opacity: 0, duration: .22, ease: 'power1.in' }}, {a1 - .22:.3f});
        tl.fromTo('#km-p', {{ opacity: 0, scale: .2 }}, {{ opacity: 1, scale: 1, duration: .25, ease: 'back.out(3)' }}, {k0 + .25:.3f});
        tl.fromTo('#km-t', {{ opacity: 0, scale: .7, transformOrigin: '100% 100%' }}, {{ opacity: 1, scale: 1, duration: .32, ease: 'back.out(1.9)' }}, {k0 + .62:.3f});
        tl.to(['#km-t', '#km-p'], {{ opacity: 0, duration: .22, ease: 'power1.in' }}, {k1 - .2:.3f});
        tl.to('#nota', {{ opacity: .86, duration: .4 }}, {n0:.3f}); tl.to('#nota', {{ opacity: 0, duration: .35 }}, {n1:.3f});"""
escribe('rotulos.html', comp('rotulos', css, body, js, FIN_ROT))

# ---------- La lista: huecos vacíos, luces que vuelan del mapa, columnas que se rellenan con la voz y las tres que vuelven ----------
FILAS = [('oro', 'Carmen', 'Olivar', 'Este mes'), ('fria', 'Antonio', 'Almendro', 'Hace semanas'), ('nada', '¿Quién?', 'Cereal', 'Nunca'), ('fria', 'Manuel', 'Viña', 'Hace meses'), ('nada', '¿Quién?', 'Cítricos', 'Nunca'), ('fria', 'Lucía', 'Maíz', 'Hace meses')]
Y0, PASO, ALTO, XL, CX, CW = 506, 116, 104, 122, [186, 446, 702], [232, 228, 290]
INI = round(T['huecos'][0] - .15, 2); FIN_L = round(T['vuelven'][1] + 1.0, 2); r = lambda t: round(t - INI, 3)
rep = lambda p, n: [p[0] + (p[1] - p[0]) * i / (n - 1) for i in range(n)]
sale, llega = rep(T['vuelan'], 6), rep(T['llega_luz'], 6)
css = """
.cab { position:absolute; top:438px; font-family:'Barlow Condensed', sans-serif; font-weight:600; font-size:45px; line-height:1; color:#e8c987; white-space:nowrap; text-shadow:0 1px 8px rgba(3,10,9,.9); opacity:0; }
.hueco { position:absolute; left:62px; width:956px; height:104px; border-radius:20px; border:4px dashed rgba(255,240,205,.46); background:rgba(10,24,18,.62); clip-path:inset(0 100% 0 0 round 20px); }
.fila { position:absolute; left:62px; width:956px; height:104px; }
.panel { position:absolute; inset:0; border-radius:20px; background:linear-gradient(90deg, rgba(13,31,24,.95), rgba(13,31,24,.86)); clip-path:inset(0 100% 0 0 round 20px); }
.borde { position:absolute; inset:0; border-radius:20px; border:2px solid rgba(255,240,205,.13); }
.c { position:absolute; top:0; height:104px; font-family:'Barlow Condensed', sans-serif; font-weight:600; font-size:55px; line-height:98px; white-space:nowrap; color:#fbf5e8; opacity:0; }
.c.cul { font-weight:500; }
.raya { position:absolute; top:78px; height:2px; background:rgba(246,239,224,.26); }
.oro .ult { color:#f3d999; } .fria .ult { color:#a9c6ff; } .nada .ult, .nada .quien { color:#b9c4bb; }
.fria { z-index:2; }
#luces { position:absolute; left:0; top:0; width:1080px; height:1920px; z-index:3; }
"""
body = [f'<div id="cab{k}" class="cab" style="left:{CX[k]}px">{t}</div>' for k, t in enumerate(('Quién la lleva', 'Qué cultiva', 'Última llamada'))]
body += [f'<div id="h{i}" class="hueco" style="top:{Y0 + PASO * i}px"></div>' for i in range(6)]
for i, f in enumerate(FILAS):
    cel = ''.join(f'<div class="raya" style="left:{CX[k] - 62}px;width:{CW[k]}px"></div>' for k in range(3)); tex = ''.join(f'<div id="c{i}-{k}" class="c {("quien", "cul", "ult")[k]}" style="left:{CX[k] - 62}px">{f[k + 1]}</div>' for k in range(3))
    body.append(f'<div id="r{i}" class="fila {f[0]}" style="top:{Y0 + PASO * i}px"><div id="p{i}" class="panel"><div id="b{i}" class="borde"></div>{cel}</div>{tex}</div>')
body.append('<canvas id="luces" width="1080" height="1920"></canvas>')
js = [SIGUE]
for i in range(6):
    js.append(f"tl.to('#h{i}', {{ clipPath: 'inset(0 0% 0 0 round 20px)', duration: .30, ease: 'power2.inOut' }}, {r(rep([T['huecos'][0], T['huecos'][1] - .25], 6)[i])});")
    js.append(f"tl.to('#p{i}', {{ clipPath: 'inset(0 0% 0 0 round 20px)', duration: .34, ease: 'power2.out' }}, {r(llega[i] - .02)}); tl.to('#h{i}', {{ opacity: 0, duration: .2 }}, {r(llega[i] + .12)});")
for k, n in enumerate(('quien', 'cultiva', 'llamada')):
    js.append(f"tl.fromTo('#cab{k}', {{ opacity: 0, y: 12 }}, {{ opacity: 1, y: 0, duration: .24, ease: 'power2.out' }}, {r(T[n][0] - .1)});")
    js += [f"tl.fromTo('#c{i}-{k}', {{ opacity: 0, x: -16 }}, {{ opacity: 1, x: 0, duration: .22, ease: 'power2.out' }}, {r(t)});" for i, t in enumerate(rep(T[n], 6))]
# «y empieza por las que ya te pidieron precio»: las frías se encienden y suben; el resto se aparta
q0, q1 = T['reordena']; v0, v1 = T['vuelven']; D = q1 - q0
js += [f"tl.to('#r{i}', {{ opacity: 0, y: 34, duration: .26, ease: 'power1.in' }}, {r(q0)});" for i in (0, 2, 4)]
for n, i in enumerate((1, 3, 5)):
    js.append(f"tl.to('#r{i}', {{ y: {PASO * (n - i)}, duration: {D:.3f}, ease: 'power3.inOut' }}, {r(q0 + .04 * n)}); tl.to('#c{i}-2', {{ color: '#ffc27a', duration: .3 }}, {r(q0 + .1)}); tl.to('#b{i}', {{ borderColor: 'rgba(255,186,104,.62)', duration: .3 }}, {r(q0 + .1)});")
    js.append(f"tl.to('#r{i}', {{ opacity: 0, x: -24, duration: .20, ease: 'power1.out' }}, {r(v0 - .08 + .06 * n)});")
js.append(f"tl.to(['#cab0', '#cab1', '#cab2'], {{ opacity: 0, duration: .25 }}, {r(v0)});")
js.append(f"""const POS = {J(dict(salen=POS['salen'], vuelven=POS['vuelven']))}, TIPO = {J([f[0] for f in FILAS])}, SALE = {J([round(x, 3) for x in sale])}, LLEGA = {J([round(x, 3) for x in llega])}, V0 = {v0}, Q = {J([q0, round(D, 3)])}, INI = {INI};
        const COL = {{ oro: [255,196,108], fria: [92,142,255], pide: [255,168,76], nada: [236,232,214] }}, SUBE = {{ 1: 0, 3: 1, 5: 2 }};
        const cv = document.querySelector('#luces'), g = cv.getContext('2d'), io = (u) => u < .5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2, cl = (u) => Math.max(0, Math.min(1, u)), rgba = (c, a) => `rgba(${{c.map((v) => Math.round(v)).join(',')}},${{a}})`;
        const luz = (x, y, c, aro, k, s) => {{                                     // una finca convertida en luz, o en aro si no se sabe nada de ella
          if (k <= 0) return;
          if (aro) {{ g.beginPath(); g.arc(x, y, 15 * s, 0, 7); if (s > 1.02) {{ g.fillStyle = `rgba(13,31,24,${{k}})`; g.fill(); }} g.lineWidth = 5; g.strokeStyle = rgba(c, .92 * k); g.stroke(); return; }}
          const h = g.createRadialGradient(x, y, 0, x, y, 62 * s); [[0, .62], [.18, .34], [.45, .11], [1, 0]].forEach(([p, a]) => h.addColorStop(p, rgba(c, a * k))); g.fillStyle = h; g.fillRect(x - 62 * s, y - 62 * s, 124 * s, 124 * s);
          g.fillStyle = rgba(c, k); g.beginPath(); g.arc(x, y, 15 * s, 0, 7); g.fill(); g.fillStyle = rgba([255, 250, 238], .95 * k); g.beginPath(); g.arc(x, y, 8 * s, 0, 7); g.fill();
        }};
        const vuelo = (a, b, giro, u0, u1, c) => {{                                 // estela entre dos puntos del recorrido
          const dx = b[0] - a[0], dy = b[1] - a[1], m = [(a[0] + b[0]) / 2 - dy * giro, (a[1] + b[1]) / 2 + dx * giro], q = (u) => [(1 - u) ** 2 * a[0] + 2 * (1 - u) * u * m[0] + u * u * b[0], (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * m[1] + u * u * b[1]];
          if (u1 - u0 > .004) for (let i = 0; i < 44; i++) {{ const w = (i + 1) / 44, [x0, y0] = q(u0 + (u1 - u0) * i / 44), [x1, y1] = q(u0 + (u1 - u0) * w); g.strokeStyle = rgba(c, .9 * w ** 1.4); g.lineWidth = 2 + 9 * w ** 1.3; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y1); g.stroke(); }}
          return q(u1);
        }};
        const pinta = (t) => {{
          g.clearRect(0, 0, 1080, 1920);
          for (let i = 0; i < 6; i++) {{
            const d = LLEGA[i] - SALE[i], k = (t - SALE[i]) / d, fila = [{XL}, {Y0} + {PASO} * i + {ALTO} / 2], aro = TIPO[i] === 'nada'; let c = COL[TIPO[i]]; if (k < 0) continue;
            if (k < 1.45 && t < Q[0]) {{ const p = vuelo(en(POS.salen[i], SALE[i]), fila, i % 2 ? .20 : -.16, io(cl(k - .30)), io(cl(k)), c); if (k < 1) {{ luz(p[0], p[1], c, aro, cl(k * 6), 1.45 - .25 * cl(k)); continue; }} }}
            const e = Math.exp(-(t - LLEGA[i]) / .14);                              // al llegar da un latido
            if (!(i in SUBE)) {{ luz(fila[0], fila[1] + 34 * cl((t - Q[0]) / .26) ** 2, c, aro, 1 - cl((t - Q[0]) / .26), 1 + .5 * e); continue; }}
            const n = SUBE[i], u = cl((t - Q[0] - .04 * n) / Q[1]), sube = u < .5 ? 8 * u ** 4 : 1 - Math.pow(-2 * u + 2, 4) / 2, m = cl((t - Q[0] - .1) / .3), y = fila[1] + {PASO} * (n - i) * sube; c = c.map((v, j) => v + (COL.pide[j] - v) * m);
            const v = (t - V0 - .08 * n) / .62; if (v < 0) {{ luz(fila[0], y, c, false, 1, 1 + .5 * e + .28 * m * (1 - u * .4)); continue; }}
            if (v < 1.6) {{ const b = en(POS.vuelven[i], t), p = vuelo([fila[0], y], b, n % 2 ? -.14 : .16, io(cl(v - .30)), io(cl(v)), c); luz(p[0], p[1], c, false, 1 - cl((v - 1) / .5), 1.35 - .35 * cl(v) + .9 * cl((v - 1) / .5)); }}
          }}
        }};
        const o = {{ t: INI }}; pinta(INI); tl.to(o, {{ t: {FIN_L}, duration: {round(FIN_L - INI, 2)}, ease: 'none', onUpdate: () => pinta(o.t) }}, 0);""")
escribe('lista.html', comp('lista', css, '\n    '.join(body), '\n        '.join(js), round(FIN_L - INI, 2)))

# ---------- Subtítulos: grupos cortos, la palabra que suena con fondo más claro ----------
PREG = T['pregunta']; narr = [w for w in PALABRAS if w['start'] < PREG - .05]; veces = {}
CLAVE = {('círculo', 0), ('cincuenta', 0), ('kilómetros', 0), ('almacén.', 0), ('compran.', 0), ('enfriaron.', 0), ('quién', 0), ('lista.', 0), ('quién', 1), ('cultiva', 0), ('última', 0), ('pidieron', 1), ('precio.', 0)}
for w in narr:
    k = w['text'].lower(); w['clave'] = (k, veces.get(k, 0)) in CLAVE; veces[k] = veces.get(k, 0) + 1
LINEAS = """Dibuja un círculo|de cincuenta|kilómetros|alrededor|de tu almacén.|Dentro hay|fincas que|ya te compran.|Otras te pidieron|precio|y se enfriaron.|De las demás|no sabes ni|quién las lleva.|Quizá|no te faltan|clientes.|Te falta la lista.
Apunta|quién lleva|cada finca,|qué cultiva|y cuándo|hablasteis|por última vez.|Y empieza por|las que ya te|pidieron precio.""".replace('\n', '|').split('|')
grupos, k = [], 0
for l in LINEAS:
    n = len(l.split()); g = narr[k:k + n]; assert ' '.join(w['text'] for w in g) == l, (l, [w['text'] for w in g]); grupos.append(g); k += n
assert k == len(narr)
cuerpo, js = [], []
for i, gr in enumerate(grupos):
    ini = gr[0]['start'] - .03; sig = grupos[i + 1][0]['start'] - .03 if i + 1 < len(grupos) else PREG - .12; fin = min(sig, gr[-1]['end'] + .55); spans = []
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
escribe('subtitulos.html', comp('subtitulos', css, '\n'.join(cuerpo), '\n        '.join(js), round(PREG, 2)))

# ---------- Cierre: la pregunta, el botón y la firma, cada uno con su frase ----------
w = {x['text'].lower().strip('¿?.,'): x['start'] for x in PALABRAS if x['start'] > PREG - .1}; r = lambda t: f'{t - PREG + .1:.3f}'; I_C = round(PREG - .1, 2)
js = [f"tl.fromTo('#velo', {{ opacity: 0 }}, {{ opacity: 1, duration: .6, ease: 'power1.out' }}, {r(PREG - .05)});"]
js += [f"tl.fromTo('#{i}', {{ opacity: 0, y: 26, scale: .94 }}, {{ opacity: 1, y: 0, scale: 1, duration: .26, ease: 'back.out(1.7)' }}, {r(w[p] - .05)});" for i, p in (('q1', 'lo'), ('q2', 'vemos'), ('q3', 'en'), ('q4', 'tu'), ('q5', 'zona'))]
js += [f"tl.fromTo('#pastilla', {{ scale: .6, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: .40, ease: 'back.out(2)' }}, {r(T['boton'] - .06)});",
       f"tl.fromTo('#firma', {{ opacity: 0, y: 30 }}, {{ opacity: 1, y: 0, duration: .42, ease: 'power2.out' }}, {r(T['firma'])});",
       f"tl.fromTo('#f2', {{ opacity: 0, y: 14 }}, {{ opacity: 1, y: 0, duration: .36, ease: 'power2.out' }}, {r(T['firma'] + .22)});",
       f"tl.to('#pastilla', {{ scale: 1.04, duration: .42, ease: 'sine.inOut', yoyo: true, repeat: 3 }}, {r(T['firma'] + 1.3)});"]
# una bandada cruza el cielo por detrás del texto, para que el último plano no se quede quieto
az_ = [(0, 0, 25, 0.), (-62, -21, 22, .23), (-70, 26, 23, .61), (-128, -40, 20, .37), (-141, 47, 21, .82), (-196, -14, 19, .08), (-228, 31, 18, .55)]     # sitio en la bandada, tamaño y desfase del aleteo
js.append(f"""const cv = document.querySelector('#aves'), g = cv.getContext('2d'), AVES = {J(az_)}, A0 = {round(T['boton'] + .45 - I_C, 3)}, A1 = {round(DUR - I_C + .5, 3)}, o = {{ t: 0 }};
        const ave = (x, y, s, f) => {{                                              // f: posición de las alas, de abajo (-1) a arriba (1)
          const h = s * (.22 + .52 * f), b = s * .12; g.beginPath(); g.moveTo(x - s, y - h); g.quadraticCurveTo(x - .44 * s, y - h * 1.08 - b, x, y - b * .4); g.quadraticCurveTo(x + .44 * s, y - h * 1.08 - b, x + s * .96, y - h * .94);
          g.quadraticCurveTo(x + .40 * s, y - h * .55 + b, x, y + b); g.quadraticCurveTo(x - .40 * s, y - h * .55 + b, x - s, y - h); g.fill(); g.beginPath(); g.ellipse(x + .06 * s, y + .10 * s, .30 * s, .085 * s, -.10, 0, 7); g.fill();
        }};
        const pinta = (t) => {{
          g.clearRect(0, 0, 1080, 420); const u = (t - A0) / (A1 - A0); if (u < 0) return; g.fillStyle = 'rgba(20,34,46,.80)';
          for (const [dx, dy, s, k] of AVES) {{ const q = t * 2.3 + k, pl = Math.max(0, Math.min(1, .5 + 1.6 * Math.sin(t * .9 + k * 5))), x = -60 + 1400 * u + dx + 7 * Math.sin(t * 1.1 + k * 9), y = 236 - 52 * u + dy + 6 * Math.sin(t * 1.7 + k * 7); ave(x, y, s, (1 - pl) * .15 + pl * Math.sin(6.2832 * q)); }}
        }};
        tl.to(o, {{ t: {round(DUR - I_C, 2)}, duration: {round(DUR - I_C, 2)}, ease: 'none', onUpdate: () => pinta(o.t) }}, 0);""")
css = f"""
#aves {{ position:absolute; left:0; top:0; width:1080px; height:420px; }}
#velo {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(12,40,62,.34) 0%, rgba(12,40,62,.30) 30%, rgba(12,40,62,0) 52%); opacity:0; }}
#q {{ position:absolute; left:60px; right:60px; top:284px; text-align:center; font-size:104px; font-weight:900; line-height:1.06; letter-spacing:-2px; text-shadow:0 5px 26px rgba(6,20,14,.62), 0 1px 5px rgba(6,20,14,.45); }}
#q span {{ display:inline-block; opacity:0; }} #q .o {{ color:#f3d999; }}
#pastilla {{ position:absolute; left:104px; right:104px; top:532px; height:132px; border-radius:40px; text-align:center; background:{C['trigo']}; color:{C['noche']}; font-size:66px; font-weight:900; line-height:128px; letter-spacing:-.5px; white-space:nowrap; box-shadow:0 20px 50px rgba(6,20,14,.4); opacity:0; }}
#firma {{ position:absolute; left:104px; right:104px; top:694px; padding:20px 20px 24px; border-radius:32px; text-align:center; background:rgba(16,38,26,.86); opacity:0; }}
#f1 {{ font-weight:700; font-size:39px; line-height:1.25; color:{C['crema']}; white-space:nowrap; letter-spacing:-.3px; }}
#f2 {{ margin-top:4px; font-size:54px; font-weight:800; line-height:1.15; }}
"""
body = """<div id="velo"></div>
    <canvas id="aves" width="1080" height="420"></canvas>
    <div id="q" data-layout-allow-safe-zone><span id="q1">¿Lo</span> <span id="q2">vemos</span><br><span id="q3">en</span> <span id="q4" class="o">tu</span> <span id="q5" class="o">zona?</span></div>
    <div id="pastilla">Escríbeme por privado</div>
    <div id="firma"><div id="f1">Diagnóstico Comercial Agro Gratuito</div><div id="f2">Maykel Espinosa</div></div>"""
escribe('cierre.html', comp('cierre', css, body, '\n        '.join(js), round(DUR - I_C, 2)))

# ---------- Película ----------
hosts = [f'<video id="mapa" class="clip" src="assets/mapa.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" muted playsinline style="position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:0"></video>']
for k, (n, a, b, z, tipo) in enumerate([('rotulos', 0, FIN_ROT, 1, 'graphics'), ('lista', INI, FIN_L, 2, 'graphics'), ('subtitulos', 0, round(PREG, 2), 3, 'captions'), ('cierre', I_C, DUR, 4, 'graphics')], 1):
    hosts.append(f'<div id="h-{n}" class="clip" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{a}" data-duration="{round(b - a, 2)}" data-track-index="{k}" data-track-kind="{tipo}" style="z-index:{z}"></div>')
pistas = [n for n in ('voz', 'musica', 'efectos') if os.path.exists(os.path.join(P, 'assets', n + '.flac'))]
hosts += [f'<audio id="{n}" class="clip" src="assets/{n}.flac" data-start="0" data-duration="{DUR}" data-track-index="{k}" data-volume="1"></audio>' for k, n in enumerate(pistas, 5)]
index = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      html, body {{ width:1080px; height:1920px; overflow:hidden; background:#0c1712; }}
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
print(len(grupos), 'grupos ·', 'audio:', ', '.join(pistas) or 'ninguno')
