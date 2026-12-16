# Reel 5 · "Campo moderno, ventas en libreta" (pilar: modernización del sector)
import os, html, math
P=os.path.dirname(os.path.abspath(__file__))
MONO="@font-face{font-family:'Roboto Mono';src:url('assets/fonts/RobotoMono-Bold.woff2') format('woff2');font-weight:700;font-style:normal;}"
BASE="#root{position:absolute;inset:0;overflow:hidden;font-family:'Lato',sans-serif;}"
def scene(cid, css, body, js, extra=''):
    return f"""<template>
<style>
{MONO}
{BASE}
{css}
</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920"{extra}>
{body}
</div>
<script>
const tl = gsap.timeline({{ paused: true }});
{js}
window.__timelines["{cid}"] = tl;
</script>
</template>
"""
W=lambda n,s: open(os.path.join(P,'compositions',n),'w').write(s)

# ---------- 1-4 campo (0-10): 4 fotos con corte seco, zoom lento ----------
fotos=[('pivot',0,2.5),('goteo',2.5,2.5),('cosechadora',5,2.5),('trigo',7.5,2.5)]
c_css="""
.bg{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover;}
.card{position:absolute;left:40px;right:40px;top:420px;height:666px;border-radius:28px;overflow:hidden;}
.card img{width:100%;height:100%;object-fit:cover;display:block;}
.tag{position:absolute;left:40px;top:1110px;font:700 30px 'Lato',sans-serif;color:#A8DADC;}
"""
body=[]; js=[]
for i,(n,s,d) in enumerate(fotos):
    body.append(f'<div id="c-s{i}" class="clip" data-start="{s}" data-duration="{d}" data-track-index="0"><img id="c-bg{i}" class="bg" src="assets/img/{n}_fondo.jpg"><div class="card" data-layout-allow-overflow><img id="c-im{i}" src="assets/img/{n}.jpg"></div></div>')
    js.append(f"tl.fromTo('#c-im{i}',{{scale:1.0}},{{scale:1.08,duration:{d},ease:'none'}},{s});")
W('campo.html',scene('campo',c_css,'\n'.join(body),'\n'.join(js)))

# ---------- 5 libreta (10-15.5) ----------
rows=[('Pedro · presupuesto riego','¿enviado?'),('Antonio · cooperativa: llamar','¿cuándo?'),('María · viveros: filtros','¿?'),('Contactos de la feria','¿dónde están?')]
l_css="""
#l-ground{position:absolute;inset:0;background:#152C3D;}
#l-book{position:absolute;left:80px;right:80px;top:420px;height:660px;background:#FFFFFF;border-radius:20px;padding:40px 44px 0 96px;
 background-image:linear-gradient(90deg,transparent 70px,#E63946 70px,#E63946 73px,transparent 73px),repeating-linear-gradient(#FFFFFF 0 104px,#D4DEE4 104px 107px);}
.lt{font:900 46px 'Roboto',sans-serif;color:#152C3D;height:104px;line-height:96px;}
.lr{height:107px;line-height:107px;font:700 italic 40px 'Lato',sans-serif;color:#2B3A45;white-space:nowrap;clip-path:inset(0 100% 0 0);}
.lr span{color:#E63946;font-style:normal;font-weight:900;margin-left:14px;}
#l-wa{position:absolute;left:80px;right:80px;top:1300px;height:150px;background:#1E3A4C;border-radius:24px;display:flex;align-items:center;gap:24px;padding:0 32px;opacity:0;}
.dot{width:26px;height:26px;border-radius:50%;background:#E63946;flex:none;}
.wa1{font:900 40px 'Lato',sans-serif;color:#FFFFFF;} .wa2{font:700 30px 'Lato',sans-serif;color:#A8DADC;margin-top:4px;}
"""
lb='<div class="lt">Clientes</div>'+''.join(f'<div id="l-r{i}" class="lr">{html.escape(a)}<span>{html.escape(b)}</span></div>' for i,(a,b) in enumerate(rows))
l_body=f"""<div id="l-ground"></div>
<div id="l-book">{lb}</div>
<div id="l-wa"><div class="dot"></div><div><div class="wa1">WhatsApp · chats sin leer</div><div class="wa2">consultas mezcladas con todo lo demás</div></div></div>"""
js=[f"tl.fromTo('#l-r{i}',{{clipPath:'inset(0 100% 0 0)'}},{{clipPath:'inset(0 0% 0 0)',duration:0.45,ease:'power1.inOut'}},{0.35+i*0.55:.2f});" for i in range(len(rows))]
js.append("tl.fromTo('#l-wa',{opacity:0,y:50},{opacity:1,y:0,duration:0.45,ease:'expo.out'},3.0);")
W('libreta.html',scene('libreta',l_css,l_body,'\n'.join(js)))

# ---------- 6 panel (15.5-21.5) ----------
prow=[('Pedro','Riego por goteo','Presupuesto enviado','MAR 10:00','Llamar'),
      ('Antonio','Cooperativa','Visita hecha','JUE 09:00','Enviar oferta'),
      ('María','Viveros','Nueva consulta','HOY','Responder'),
      ('Feria','Contactos','Por calificar','VIE','Clasificar')]
p_css="""
#p-ground{position:absolute;inset:0;background:#457B9D;}
#p-card{position:absolute;left:60px;right:60px;top:420px;background:#FFFFFF;border-radius:28px;padding:30px 36px 14px;}
.pt{font:900 48px 'Roboto',sans-serif;color:#152C3D;} .pt span{font:700 30px 'Lato',sans-serif;color:#5E7282;margin-left:14px;}
.pr{display:flex;align-items:center;border-top:2px solid #DDE7EC;padding:20px 0;opacity:0;}
.pa{flex:1;min-width:0;} .pn{font:900 40px 'Lato',sans-serif;color:#111111;} .ps{font:700 30px 'Lato',sans-serif;color:#457B9D;margin-top:2px;}
.pb{text-align:right;} .pd{font:700 36px 'Roboto Mono',monospace;color:#152C3D;} .pq{font:900 30px 'Lato',sans-serif;color:#5E7282;margin-top:2px;}
.pr.hoy .pd{color:#E63946;}
#p-ok{position:absolute;left:60px;right:60px;top:1300px;height:150px;background:#152C3D;border-radius:24px;display:flex;align-items:center;gap:24px;padding:0 32px;opacity:0;}
.ok{width:70px;height:70px;border-radius:50%;background:#A8C686;flex:none;display:flex;align-items:center;justify-content:center;font:900 44px 'Roboto',sans-serif;color:#152C3D;}
.o1{font:900 42px 'Lato',sans-serif;color:#FFFFFF;} .o2{font:700 30px 'Lato',sans-serif;color:#A8DADC;margin-top:4px;}
"""
pr=''.join(f'<div id="p-r{i}" class="pr{" hoy" if d=="HOY" else ""}"><div class="pa"><div class="pn">{n} · {t}</div><div class="ps">{e}</div></div><div class="pb"><div class="pd">{d}</div><div class="pq">{q}</div></div></div>' for i,(n,t,e,d,q) in enumerate(prow))
p_body=f"""<div id="p-ground"></div>
<div id="p-card"><div class="pt">Panel comercial<span>ejemplo</span></div>{pr}</div>
<div id="p-ok"><div class="ok">✓</div><div><div class="o1">Nadie sin próximo paso</div><div class="o2">cada cliente con fecha y responsable</div></div></div>"""
js=[f"tl.fromTo('#p-r{i}',{{opacity:0,filter:'blur(8px)'}},{{opacity:1,filter:'blur(0px)',duration:0.2,ease:'power4.out'}},{0.3+i*0.35:.2f});" for i in range(4)]
js.append("tl.fromTo('#p-ok',{opacity:0,y:50},{opacity:1,y:0,duration:0.45,ease:'expo.out'},4.2);")
W('panel.html',scene('panel',p_css,p_body,'\n'.join(js)))

# ---------- 7 claim (21.5-26) ----------
cl_css="""
#cl-ground{position:absolute;inset:0;background:#152C3D;}
#cl-card{position:absolute;left:60px;right:60px;top:300px;height:640px;border-radius:28px;overflow:hidden;}
#cl-card img{width:100%;height:100%;object-fit:cover;display:block;}
.cl{position:absolute;left:0;right:0;text-align:center;font-family:'Roboto',sans-serif;font-weight:900;letter-spacing:-1px;}
#cl-a{top:1010px;font-size:76px;color:#FFFFFF;}
#cl-b{top:1110px;font-size:92px;color:#A8C686;}
.cw{display:inline-block;opacity:0;}
"""
a='Ya modernizaste el campo.'.split(); b='Ahora, cómo vendes.'.split()
cl_body='<div id="cl-ground"></div><div id="cl-card" data-layout-allow-overflow><img id="cl-im" src="assets/img/calabacin.jpg"></div>'
cl_body+='<div id="cl-a" class="cl">'+' '.join(f'<span id="cl-a{i}" class="cw">{html.escape(w)}</span>' for i,w in enumerate(a))+'</div>'
cl_body+='<div id="cl-b" class="cl">'+' '.join(f'<span id="cl-b{i}" class="cw">{html.escape(w)}</span>' for i,w in enumerate(b))+'</div>'
js=["tl.fromTo('#cl-im',{scale:1.0},{scale:1.08,duration:4.5,ease:'none'},0);"]
js+=[f"tl.fromTo('#cl-a{i}',{{opacity:0,filter:'blur(6px)'}},{{opacity:1,filter:'blur(0px)',duration:0.13,ease:'power4.out'}},{0.3+i*0.07:.2f});" for i in range(len(a))]
js+=[f"tl.fromTo('#cl-b{i}',{{opacity:0,filter:'blur(6px)'}},{{opacity:1,filter:'blur(0px)',duration:0.13,ease:'power4.out'}},{1.6+i*0.07:.2f});" for i in range(len(b))]
W('claim.html',scene('claim',cl_css,cl_body,'\n'.join(js)))

# ---------- 8 cta (26-31) ----------
cta_css="""
#cta-ground{position:absolute;inset:0;background:#EEF5F7;}
#cta-card{position:absolute;left:60px;right:60px;top:260px;height:600px;border-radius:28px;overflow:hidden;}
#cta-card img{width:100%;height:100%;object-fit:cover;display:block;}
#cta-a{position:absolute;left:0;right:0;top:920px;text-align:center;font:900 62px 'Lato',sans-serif;color:#152C3D;}
#cta-b{position:absolute;left:0;right:0;top:1000px;text-align:center;font:900 112px/1 'Roboto',sans-serif;color:#457B9D;letter-spacing:-1px;}
#cta-bar{position:absolute;left:200px;right:200px;top:1135px;height:14px;background:#A8C686;border-radius:7px;transform-origin:0 50%;}
#cta-c{position:absolute;left:100px;right:100px;top:1185px;text-align:center;font:700 44px/1.3 'Lato',sans-serif;color:#152C3D;}
#cta-d{position:absolute;left:100px;right:100px;top:1340px;text-align:center;font:700 34px 'Lato',sans-serif;color:#5E7282;}
#cta-logo{position:absolute;left:880px;top:1480px;width:120px;height:120px;border-radius:50%;background:#457B9D;display:flex;align-items:center;justify-content:center;font:900 52px 'Roboto',sans-serif;color:#FFFFFF;}
"""
cta_body="""<div id="cta-ground"></div>
<div id="cta-card" data-layout-allow-overflow><img id="cta-im" src="assets/img/colinas.jpg"></div>
<div id="cta-a">Comenta</div>
<div id="cta-b" data-var-text="cta_word">DIAGNÓSTICO</div>
<div id="cta-bar"></div>
<div id="cta-c">y vemos cómo ordenar tus ventas</div>
<div id="cta-d">Diagnóstico Comercial Agro Gratuito</div>
<div id="cta-logo">ME</div>"""
js=["tl.fromTo('#cta-im',{scale:1.0},{scale:1.06,duration:5,ease:'none'},0);",
    "tl.fromTo('#cta-a',{opacity:0,filter:'blur(8px)'},{opacity:1,filter:'blur(0px)',duration:0.18,ease:'power4.out'},0.05);",
    "tl.fromTo('#cta-b',{opacity:0,scale:1.12},{opacity:1,scale:1,duration:0.45,ease:'expo.out'},0.3);",
    "tl.fromTo('#cta-bar',{scaleX:0},{scaleX:1,duration:0.5,ease:'expo.out'},0.7);",
    "tl.fromTo('#cta-c',{opacity:0,filter:'blur(8px)'},{opacity:1,filter:'blur(0px)',duration:0.2,ease:'power4.out'},1.1);",
    "tl.fromTo('#cta-d',{opacity:0},{opacity:1,duration:0.25,ease:'power2.out'},1.5);",
    "tl.fromTo('#cta-logo',{opacity:0,scale:0.6},{opacity:1,scale:1,duration:0.4,ease:'back.out(1.4)'},1.8);"]
W('cta.html',scene('cta',cta_css,cta_body,'\n'.join(js),
  ''' data-composition-variables='[{"id":"cta_word","type":"string","label":"Palabra clave CTA","default":"DIAGNÓSTICO"}]\''''))

# ---------- titular (0-15.5) ----------
t_css="""
#t-box{position:absolute;left:50%;top:190px;transform:translateX(-50%);background:#000000CC;padding:18px 28px;border-radius:14px;text-align:center;white-space:nowrap;font:900 64px/1.15 'Roboto',sans-serif;}
#t-l1{color:#FFFFFF;} #t-l2{color:#A8C686;}
"""
t_body="""<div id="t-box"><div id="t-l1" data-var-text="linea1">EN LA FINCA, TECNOLOGÍA</div><div id="t-l2" data-var-text="linea2">¿Y EN LAS VENTAS?</div></div>"""
W('titular.html',scene('titular',t_css,t_body,"",
  ''' data-composition-variables='[{"id":"linea1","type":"string","label":"Titular línea 1","default":"EN LA FINCA, TECNOLOGÍA"},{"id":"linea2","type":"string","label":"Titular línea 2","default":"¿Y EN LAS VENTAS?"}]\''''))

# ---------- subtítulos (0-21.5) ----------
G,R='g','r'
subs=[(0.25,0.75,[('Riego',None)]),(1.0,1.3,[('por pívot.',None)]),
 (2.6,0.8,[('Goteo',None)]),(3.4,1.5,[('en cada línea.',None)]),
 (5.1,0.9,[('Maquinaria',None)]),(6.0,1.4,[('de precisión.',None)]),
 (7.6,1.15,[('Todo ',None),('medido.',G)]),(8.8,1.15,[('Todo ',None),('planificado.',G)]),
 (10.2,1.3,[('¿Y las ',None),('ventas?',None)]),(11.6,1.3,[('En una ',None),('libreta',R)]),(13.0,1.3,[('y en WhatsApp.',None)]),(14.4,1.0,[('Sin ',None),('fecha.',R)]),
 (15.6,0.9,[('Con el mismo',None)]),(16.5,0.9,[('criterio',G)]),(17.4,1.3,[('que en la finca:',None)]),(18.8,1.0,[('cada cliente,',None)]),(19.8,1.6,[('su próximo ',None),('paso.',G)])]
sh=','.join(f'{6*math.cos(a*math.pi/8):.1f}px {6*math.sin(a*math.pi/8):.1f}px 0 #000' for a in range(16))
s_css=f"""
.sb{{position:absolute;left:40px;right:40px;top:1140px;height:100px;text-align:center;}}
.si{{display:inline-block;font:900 74px/100px 'Lato',sans-serif;color:#FFFFFF;text-shadow:{sh};white-space:nowrap;}}
.si .g{{color:#A8C686;}} .si .r{{color:#E63946;}}
"""
sb=[];js=[]
for i,(st,du,parts) in enumerate(subs):
    inner=''.join(f'<span class="{c}">{html.escape(t)}</span>' if c else html.escape(t) for t,c in parts)
    sb.append(f'<div id="s-b{i}" class="sb clip" data-start="{st}" data-duration="{du}" data-track-index="0"><span id="s-i{i}" class="si">{inner}</span></div>')
    js.append(f"tl.fromTo('#s-i{i}',{{scale:0.85}},{{scale:1,duration:0.133,ease:'power2.out'}},{st});")
W('subtitulos.html',scene('subtitulos',s_css,'\n'.join(sb),'\n'.join(js)))

# ---------- index ----------
scenes=[('campo',0,10),('libreta',10,5.5),('panel',15.5,6),('claim',21.5,4.5),('cta',26,5)]
hosts='\n'.join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{s}" data-duration="{d}" data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:1"></div>' for c,s,d in scenes)
DUR={'notificacion':2.5,'swipe':0.6,'click':0.4,'impacto':0.6}
sfx=[('fx-w1','swipe',2.5,0.5),('fx-w2','impacto',5.0,0.5),('fx-w3','swipe',7.5,0.5),('fx-imp1','impacto',10.0,0.8),
     ('fx-c1','click',10.37,0.6),('fx-c2','click',10.92,0.6),('fx-c3','click',11.47,0.6),('fx-c4','click',12.02,0.6),('fx-ping','notificacion',13.03,0.7),
     ('fx-w4','swipe',15.5,0.6),('fx-c5','click',19.73,0.8),('fx-imp2','impacto',23.13,0.8),('fx-c6','click',26.33,0.7)]
au='\n'.join(f'      <audio id="{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{s}" data-duration="{DUR[f]}" data-track-index="{4 if i in ('fx-c1','fx-w4') else 3}" data-volume="{v}"></audio>' for i,f,s,v in sfx)
idx=f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: #152C3D; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="31" data-width="1080" data-height="1920">
{hosts}
      <div id="titular" data-composition-id="titular" data-composition-src="compositions/titular.html" data-start="0" data-duration="15.5" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:5"></div>
      <div id="subtitulos" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html" data-start="0" data-duration="21.5" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:6"></div>
{au}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(os.path.join(P,'index.html'),'w').write(idx)
print('ok')
