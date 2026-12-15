import os, html
P=os.path.dirname(os.path.abspath(__file__))
MONO="@font-face{font-family:'Roboto Mono';src:url('assets/fonts/RobotoMono-Bold.woff2') format('woff2');font-weight:700;font-style:normal;}"
BASE="#root{position:absolute;inset:0;overflow:hidden;font-family:'Lato',sans-serif;}"
def scene(cid, css, body, js, extra_attr=''):
    return f"""<template>
<style>
{MONO}
{BASE}
{css}
</style>
<div id="root" data-composition-id="{cid}" data-width="1080" data-height="1920"{extra_attr}>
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

# ---------- shared chat bits ----------
JUAN_MSG='Hola, ¿tenéis <span class="hl hl1">goteros</span> para <span class="hl hl2">4&nbsp;ha</span> de <span class="hl hl3">almendro</span>? Necesito precio <span class="hl hl4">esta semana</span>.'
def juan(prefix, msg_html):
    return f"""<div id="{prefix}-juan" class="juan">
  <div class="jhead"><div class="av" style="background:#A8C686">J</div><div><div id="{prefix}-jname" class="jname">Juan · agricultor</div><div class="jtag">ejemplo</div></div></div>
  <div class="bubble"><div class="btext">{msg_html}</div><div class="btime">23:04 ✓✓</div></div>
</div>"""
JUAN_CSS="""
.juan{position:absolute;left:0;right:0;top:30px;}
.jhead{display:flex;align-items:center;gap:24px;margin-bottom:22px;}
.av{width:88px;height:88px;border-radius:50%;display:flex;align-items:center;justify-content:center;font:900 44px 'Roboto',sans-serif;color:#152C3D;flex:none;}
.jname{font:900 42px 'Lato',sans-serif;color:#FFFFFF;}
.jtag{font:700 30px 'Lato',sans-serif;color:#B0B0B0;margin-top:2px;}
.bubble{background:#FFFFFF;border-radius:28px;padding:34px 40px 26px;}
.btext{font:700 48px/1.28 'Lato',sans-serif;color:#111111;}
.btime{font:700 30px 'Roboto Mono',monospace;color:#5E7282;text-align:right;margin-top:14px;}
.clock{position:absolute;left:0;right:0;top:1330px;text-align:center;font:700 150px/1 'Roboto Mono',monospace;letter-spacing:-2px;}
"""

# ---------- 1-2 noche (0-9) ----------
chats=[('n-c1','#A8DADC','P','Pedido abono · Finca Los Llanos','¿Me confirmas la entrega?','08:12'),
       ('n-c2','#B0B0B0','R','Repuestos Talleres Sur','Te paso la factura','10:47'),
       ('n-c3','#A8DADC','A','Antonio · cooperativa','Visita mañana a las 10','16:05'),
       ('n-c4','#B0B0B0','M','María · viveros','¿Tenéis el filtro de malla?','09:30')]
rows=''.join(f"""<div id="{i}" class="row"><div class="av sm" style="background:{c}">{a}</div><div class="rtx"><div class="rn">{n}</div><div class="rp">{p}</div></div><div class="rt">{t}</div></div>""" for i,c,a,n,p,t in chats)
noche_css=JUAN_CSS+"""
#n-ground{position:absolute;inset:0;background:#152C3D;}
#n-feed{position:absolute;left:80px;right:80px;top:420px;height:690px;overflow:hidden;}
.row{position:absolute;left:0;right:0;top:0;height:150px;opacity:0;background:#1E3A4C;border-radius:24px;display:flex;align-items:center;gap:22px;padding:0 28px;}
.av.sm{width:76px;height:76px;font-size:36px;}
.rtx{flex:1;min-width:0;}
.rn{font:900 36px 'Lato',sans-serif;color:#FFFFFF;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.rp{font:700 32px 'Lato',sans-serif;color:#A8DADC;white-space:nowrap;margin-top:4px;}
.rt{font:700 28px 'Roboto Mono',monospace;color:#B0B0B0;}
#n-lost{position:absolute;left:0;right:0;top:0;height:170px;opacity:0;background:#FFFFFF;border-radius:24px;display:flex;align-items:center;gap:22px;padding:0 28px;border-left:14px solid #E63946;}
#n-lost .rn{color:#111111;} #n-lost .rp{color:#E63946;font-weight:900;white-space:normal;font-size:34px;}
.k{opacity:0;}
"""
noche_body=f"""<div id="n-ground"></div>
<div id="n-feed" data-layout-allow-overflow>
{juan('n',JUAN_MSG.replace('class="hl ','class="'))}
{rows}
<div id="n-lost"><div class="av sm" style="background:#A8C686">J</div><div class="rtx"><div class="rn">Juan · agricultor</div><div class="rp">Ya lo he pedido en otro sitio. Gracias.</div></div><div class="rt">17:30</div></div>
</div>
<div id="n-k0" class="clock" style="color:#A8DADC">MAR 23:04</div>
<div id="n-k1" class="clock k" style="color:#A8DADC">MIÉ 12:40</div>
<div id="n-k4" class="clock k" style="color:#E63946">JUE 17:30</div>"""
js=["tl.set('#n-k0',{opacity:1},0);"]
# chat pile: each card enters from above; Juan + earlier cards pushed down
starts=[3.3,3.9,4.5,5.1]
ids=['n-c1','n-c2','n-c3','n-c4']
STEP=165
# absolute stack positions (no relative tweens)
pos={'n-juan':0,'n-c1':None,'n-c2':None,'n-c3':None,'n-c4':None,'n-lost':None}
events=[(3.3,'n-c1',165),(3.9,'n-c2',165),(4.5,'n-c3',165),(5.1,'n-c4',165),(6.2,'n-lost',185)]
for st,new,step in events:
    for k in pos:
        if pos[k] is not None:
            pos[k]+=step
            js.append(f"tl.to('#{k}',{{y:{pos[k]},duration:0.4,ease:'expo.out'}},{st});")
    pos[new]=0
    js.append(f"tl.fromTo('#{new}',{{y:-220,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:'expo.out'}},{st});")
# clock swaps
for a,b,t in [('n-k0','n-k1',3.9),('n-k1','n-k4',6.0)]:
    js.append(f"tl.set('#{a}',{{opacity:0}},{t}); tl.fromTo('#{b}',{{opacity:0,filter:'blur(8px)'}},{{opacity:1,filter:'blur(0px)',duration:0.15,ease:'power4.out'}},{t});")
W('noche.html',scene('noche',noche_css,noche_body,'\n'.join(js)))

# ---------- 3-4 ia (9-15.5) ----------
ia_css=JUAN_CSS+"""
#ia-ground{position:absolute;inset:0;background:#152C3D;}
#ia-day{position:absolute;inset:0;background:#EEF5F7;opacity:0;}
#ia-stage{position:absolute;left:80px;right:80px;top:420px;height:700px;}
#ia-juan .bubble{border:4px solid #457B9D;}
.hl{background-image:linear-gradient(#A8C686,#A8C686);background-repeat:no-repeat;background-position:0 90%;background-size:0% 45%;}
.hl4{background-image:linear-gradient(rgba(230,57,70,.45),rgba(230,57,70,.45));}
#ia-ficha{position:absolute;left:0;right:0;top:20px;background:#FFFFFF;border:4px solid #457B9D;border-radius:28px;padding:34px 40px;opacity:0;}
.ft{font:900 50px 'Roboto',sans-serif;color:#152C3D;} .ft span{font:700 30px 'Lato',sans-serif;color:#5E7282;margin-left:14px;}
.fr{display:flex;justify-content:space-between;align-items:baseline;border-top:2px solid #DDE7EC;padding:16px 0;opacity:0;}
.fr:first-of-type{margin-top:18px;}
.fl{font:700 34px 'Lato',sans-serif;color:#457B9D;} .fv{font:700 38px 'Roboto Mono',monospace;color:#111111;}
"""
frows=[('Cliente','Juan'),('Producto','Goteros'),('Superficie','4 ha'),('Cultivo','Almendro'),('Urgencia','Esta semana'),('Siguiente paso','Llamar')]
fhtml=''.join(f'<div id="ia-r{i}" class="fr"><div class="fl">{l}</div><div class="fv"{" style=\"color:#E63946\"" if l=="Urgencia" else ""}>{v}</div></div>' for i,(l,v) in enumerate(frows))
ia_body=f"""<div id="ia-ground"></div><div id="ia-day"></div>
<div id="ia-stage" data-layout-allow-overflow>
{juan('ia',JUAN_MSG)}
<div id="ia-ficha"><div class="ft">Ficha de cliente<span>ejemplo</span></div>{fhtml}</div>
</div>
<div id="ia-clock" class="clock" style="color:#A8DADC">MAR 23:04</div>"""
js=["tl.to('#ia-day',{opacity:1,duration:0.4,ease:'power2.inOut'},0.15);",
    "tl.fromTo('#ia-jname',{color:'#FFFFFF'},{color:'#152C3D',duration:0.4,ease:'power2.inOut'},0.15);",
    "tl.fromTo('#ia-juan .jtag',{color:'#B0B0B0'},{color:'#5E7282',duration:0.4,ease:'power2.inOut'},0.15);",
    "tl.fromTo('#ia-clock',{color:'#A8DADC'},{color:'#457B9D',duration:0.4,ease:'power2.inOut'},0.15);"]
for i,t in enumerate([1.6,2.1,2.6,3.1],1):
    js.append(f"tl.fromTo('#ia-juan .hl{i}',{{backgroundSize:'0% 45%'}},{{backgroundSize:'100% 45%',duration:0.3,ease:'power2.out'}},{t});")
js.append("tl.to('#ia-juan',{opacity:0,filter:'blur(8px)',duration:0.18,ease:'power3.in'},3.7);")
js.append("tl.fromTo('#ia-ficha',{opacity:0,scale:0.94,filter:'blur(8px)'},{opacity:1,scale:1,filter:'blur(0px)',duration:0.35,ease:'expo.out'},3.8);")
for i in range(6):
    js.append(f"tl.fromTo('#ia-r{i}',{{opacity:0}},{{opacity:1,duration:0.15,ease:'power2.out'}},{4.05+i*0.12:.2f});")
W('ia.html',scene('ia',ia_css,ia_body,'\n'.join(js)))

# ---------- 5 borrador (15.5-20) ----------
draft="Hola Juan, sí tenemos goteros para almendro. Mañana a las 8:00 te llamo con el precio."
words=draft.split(' ')
dw=' '.join(f'<span id="b-w{i}" class="dw">{html.escape(w)}</span>' for i,w in enumerate(words))
b_css="""
#b-ground{position:absolute;inset:0;background:#EEF5F7;}
#b-card{position:absolute;left:80px;right:80px;top:430px;}
.bh{font:900 40px 'Lato',sans-serif;color:#457B9D;margin-bottom:20px;}
.bh span{color:#5E7282;font-weight:700;}
.bb{background:#E3EFD3;border:4px solid #A8C686;border-radius:28px;padding:36px 40px;font:700 50px/1.3 'Lato',sans-serif;color:#111111;}
.dw{color:#C3CED5;}
.bbtn{margin-top:26px;display:inline-block;background:#457B9D;color:#FFFFFF;font:900 38px 'Lato',sans-serif;padding:20px 34px;border-radius:14px;}
#b-task{position:absolute;left:80px;right:80px;top:1300px;height:300px;background:#457B9D;border-radius:28px;padding:34px 40px;opacity:0;}
.tk1{font:700 64px 'Roboto Mono',monospace;color:#FFFFFF;}
.tk2{font:900 52px 'Roboto',sans-serif;color:#FFFFFF;margin-top:12px;}
.tk3{font:700 34px 'Lato',sans-serif;color:#A8DADC;margin-top:8px;}
"""
b_body=f"""<div id="b-ground"></div>
<div id="b-card"><div class="bh">Respuesta preparada · <span>la revisas y la envías tú</span></div><div class="bb">{dw}</div><div class="bbtn">Revisar y enviar</div></div>
<div id="b-task"><div class="tk1">MIÉ 08:00</div><div class="tk2">Llamar a Juan</div><div class="tk3">Goteros · almendro · 4 ha</div></div>"""
js=[f"tl.fromTo('#b-w{i}',{{color:'#C3CED5'}},{{color:'#111111',duration:0.1,ease:'none'}},{0.2+i*0.075:.3f});" for i in range(len(words))]
js.append("tl.fromTo('#b-task',{opacity:0,y:-40,scale:1.06},{opacity:1,y:0,scale:1,duration:0.5,ease:'expo.out'},2.5);")
W('borrador.html',scene('borrador',b_css,b_body,'\n'.join(js)))

# ---------- 6 llamada (20-25) ----------
ll_css="""
#ll-ground{position:absolute;inset:0;background:#457B9D;}
#ll-time{position:absolute;left:0;right:0;top:300px;text-align:center;font:700 170px/1 'Roboto Mono',monospace;color:#FFFFFF;letter-spacing:-3px;}
#ll-list{position:absolute;left:80px;right:80px;top:540px;background:#FFFFFF;border-radius:28px;padding:34px 40px;}
.lh{font:900 54px 'Roboto',sans-serif;color:#152C3D;margin-bottom:10px;}
.li{display:flex;align-items:center;gap:24px;border-top:2px solid #DDE7EC;padding:22px 0;}
.lt{font:700 36px 'Roboto Mono',monospace;color:#457B9D;flex:none;}
.lx{font:900 40px 'Lato',sans-serif;color:#111111;} .li.dim .lx{color:#5E7282;font-weight:700;} .li.dim .lt{color:#5E7282;}
.box{width:52px;height:52px;border:5px solid #457B9D;border-radius:12px;flex:none;position:relative;}
#ll-fill{position:absolute;inset:-5px;border-radius:12px;background:#A8C686;opacity:0;display:flex;align-items:center;justify-content:center;font:900 40px 'Roboto',sans-serif;color:#152C3D;}
#ll-call{position:absolute;left:80px;right:80px;top:1300px;height:230px;background:#152C3D;border-radius:28px;display:flex;align-items:center;gap:28px;padding:0 36px;opacity:0;}
.ph{width:110px;height:110px;border-radius:50%;background:#A8C686;flex:none;display:flex;align-items:center;justify-content:center;}
.cx{flex:1;} .c1{font:900 48px 'Roboto',sans-serif;color:#FFFFFF;} .c2{font:700 32px 'Lato',sans-serif;color:#A8DADC;margin-top:6px;}
.tm{font:700 48px 'Roboto Mono',monospace;color:#A8C686;position:relative;width:150px;height:60px;}
.tm div{position:absolute;right:0;top:0;opacity:0;}
"""
phone='<svg width="56" height="56" viewBox="0 0 24 24"><path fill="#152C3D" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>'
timers=''.join(f'<div id="ll-t{i}">00:0{i+1}</div>' for i in range(3))
ll_body=f"""<div id="ll-ground"></div>
<div id="ll-time">MIÉ 08:00</div>
<div id="ll-list"><div class="lh">Hoy</div>
<div class="li"><div class="box"><div id="ll-fill">✓</div></div><div class="lt">08:00</div><div class="lx">Llamar a Juan · goteros</div></div>
<div class="li dim"><div class="box"></div><div class="lt">09:30</div><div class="lx">Visita finca</div></div>
<div class="li dim"><div class="box"></div><div class="lt">11:00</div><div class="lx">Pedido de abono</div></div>
</div>
<div id="ll-call"><div class="ph">{phone}</div><div class="cx"><div class="c1">Llamando a Juan</div><div class="c2">Ficha abierta · goteros</div></div><div class="tm">{timers}</div></div>"""
js=["tl.fromTo('#ll-fill',{opacity:0,scale:0.6},{opacity:1,scale:1,duration:0.3,ease:'back.out(1.4)'},1.4);",
    "tl.fromTo('#ll-call',{opacity:0,y:60},{opacity:1,y:0,duration:0.45,ease:'expo.out'},1.75);"]
for i in range(3):
    js.append(f"tl.set('#ll-t{i}',{{opacity:1}},{2.0+i:.1f});")
    if i: js.append(f"tl.set('#ll-t{i-1}',{{opacity:0}},{2.0+i:.1f});")
W('llamada.html',scene('llamada',ll_css,ll_body,'\n'.join(js)))

# ---------- 7 claim (25-29) ----------
cl_css="""
#cl-ground{position:absolute;inset:0;background:#152C3D;}
.cl{position:absolute;left:0;right:0;text-align:center;font-family:'Roboto',sans-serif;font-weight:900;letter-spacing:-2px;}
#cl-a{top:700px;font-size:116px;color:#FFFFFF;}
#cl-b{top:880px;font-size:156px;color:#A8C686;}
.cw{display:inline-block;opacity:0;}
"""
cl_body="""<div id="cl-ground"></div>
<div id="cl-a" class="cl"><span id="cl-w0" class="cw">La</span> <span id="cl-w1" class="cw">IA</span> <span id="cl-w2" class="cw">ordena.</span></div>
<div id="cl-b" class="cl"><span id="cl-w3" class="cw">Tú</span> <span id="cl-w4" class="cw">vendes.</span></div>"""
js=[f"tl.fromTo('#cl-w{i}',{{opacity:0,filter:'blur(6px)'}},{{opacity:1,filter:'blur(0px)',duration:0.13,ease:'power4.out'}},{t});" for i,t in enumerate([0.25,0.32,0.39,1.4,1.47])]
W('claim.html',scene('claim',cl_css,cl_body,'\n'.join(js)))

# ---------- 8 cta (29-34) ----------
cta_css="""
#cta-ground{position:absolute;inset:0;background:#EEF5F7;}
#cta-a{position:absolute;left:0;right:0;top:600px;text-align:center;font:900 66px 'Lato',sans-serif;color:#152C3D;}
#cta-b{position:absolute;left:0;right:0;top:690px;text-align:center;font:900 116px/1 'Roboto',sans-serif;color:#457B9D;letter-spacing:-1px;}
#cta-bar{position:absolute;left:190px;right:190px;top:830px;height:14px;background:#A8C686;border-radius:7px;transform-origin:0 50%;}
#cta-c{position:absolute;left:100px;right:100px;top:900px;text-align:center;font:700 48px/1.3 'Lato',sans-serif;color:#152C3D;}
#cta-d{position:absolute;left:100px;right:100px;top:1080px;text-align:center;font:700 36px 'Lato',sans-serif;color:#5E7282;}
#cta-logo{position:absolute;left:880px;top:1460px;width:120px;height:120px;border-radius:50%;background:#457B9D;display:flex;align-items:center;justify-content:center;font:900 52px 'Roboto',sans-serif;color:#FFFFFF;}
"""
cta_body="""<div id="cta-ground"></div>
<div id="cta-a">Comenta</div>
<div id="cta-b" data-var-text="cta_word">DIAGNÓSTICO</div>
<div id="cta-bar"></div>
<div id="cta-c">y vemos juntos qué consultas se te escapan</div>
<div id="cta-d">Diagnóstico Comercial Agro Gratuito</div>
<div id="cta-logo">ME</div>"""
js=["tl.fromTo('#cta-a',{opacity:0,filter:'blur(8px)'},{opacity:1,filter:'blur(0px)',duration:0.18,ease:'power4.out'},0.05);",
    "tl.fromTo('#cta-b',{opacity:0,scale:1.12},{opacity:1,scale:1,duration:0.45,ease:'expo.out'},0.3);",
    "tl.fromTo('#cta-bar',{scaleX:0},{scaleX:1,duration:0.5,ease:'expo.out'},0.7);",
    "tl.fromTo('#cta-c',{opacity:0,filter:'blur(8px)'},{opacity:1,filter:'blur(0px)',duration:0.2,ease:'power4.out'},1.1);",
    "tl.fromTo('#cta-d',{opacity:0},{opacity:1,duration:0.25,ease:'power2.out'},1.5);",
    "tl.fromTo('#cta-logo',{opacity:0,scale:0.6},{opacity:1,scale:1,duration:0.4,ease:'back.out(1.4)'},1.8);"]
W('cta.html',scene('cta',cta_css,cta_body,'\n'.join(js),
  ''' data-composition-variables='[{"id":"cta_word","type":"string","label":"Palabra clave CTA","default":"DIAGNÓSTICO"}]\''''))

# ---------- titular (0-17) ----------
t_css="""
#t-box{position:absolute;left:50%;top:190px;transform:translateX(-50%);background:#000000CC;padding:18px 28px;border-radius:14px;text-align:center;white-space:nowrap;font:900 64px/1.15 'Roboto',sans-serif;}
#t-l1{color:#FFFFFF;} #t-l2{color:#A8C686;}
"""
t_body="""<div id="t-box"><div id="t-l1" data-var-text="linea1">MENSAJE A LAS 23:04</div><div id="t-l2" data-var-text="linea2">¿QUIÉN LO CONTESTA?</div></div>"""
W('titular.html',scene('titular',t_css,t_body,"",
  ''' data-composition-variables='[{"id":"linea1","type":"string","label":"Titular línea 1","default":"MENSAJE A LAS 23:04"},{"id":"linea2","type":"string","label":"Titular línea 2","default":"¿QUIÉN LO CONTESTA?"}]\''''))

# ---------- subtítulos (0-25) ----------
G,R='g','r'
subs=[(0.30,0.90,[('Un agricultor',None)]),(1.20,0.80,[('pide precio',None)]),(2.00,1.00,[('a las ',None),('23:04',R)]),
 (3.10,0.80,[('Le llegan',None)]),(3.90,1.20,[('otros chats…',None)]),(5.10,1.00,[('y su mensaje',None)]),(6.10,0.80,[('se ',None),('hunde.',R)]),
 (6.90,0.80,[('El jueves',None)]),(7.70,1.30,[('compró a ',None),('otro.',R)]),
 (9.05,0.55,[('Ahora,',None)]),(9.60,0.90,[('con ',None),('IA:',G)]),(10.60,1.00,[('lee el mensaje',None)]),(11.60,0.90,[('a las 23:04',None)]),
 (12.60,0.70,[('y saca',None)]),(13.30,1.40,[('lo ',None),('importante.',G)]),
 (15.60,0.70,[('Te deja',None)]),(16.30,0.70,[('la respuesta',None)]),(17.00,0.90,[('preparada',G)]),(18.00,0.80,[('y la llamada',None)]),(18.80,1.20,[('en tu ',None),('agenda.',G)]),
 (20.20,1.10,[('Miércoles, 8:00.',None)]),(21.40,0.90,[('Llamas ',None),('tú,',G)]),(22.40,0.90,[('con la ficha',None)]),(23.30,1.60,[('delante.',None)])]
s_css="""
.sb{position:absolute;left:40px;right:40px;top:1140px;height:100px;text-align:center;}
.si{display:inline-block;font:900 74px/100px 'Lato',sans-serif;color:#FFFFFF;text-shadow:6.0px 0.0px 0 #000,5.5px 2.3px 0 #000,4.2px 4.2px 0 #000,2.3px 5.5px 0 #000,0.0px 6.0px 0 #000,-2.3px 5.5px 0 #000,-4.2px 4.2px 0 #000,-5.5px 2.3px 0 #000,-6.0px 0.0px 0 #000,-5.5px -2.3px 0 #000,-4.2px -4.2px 0 #000,-2.3px -5.5px 0 #000,-0.0px -6.0px 0 #000,2.3px -5.5px 0 #000,4.2px -4.2px 0 #000,5.5px -2.3px 0 #000;white-space:nowrap;}
.si .g{color:#A8C686;} .si .r{color:#E63946;}
"""
sb=[];js=[]
for i,(st,du,parts) in enumerate(subs):
    inner=''.join(f'<span class="{c}">{html.escape(t)}</span>' if c else html.escape(t) for t,c in parts)
    sb.append(f'<div id="s-b{i}" class="sb clip" data-start="{st}" data-duration="{du}" data-track-index="0"><span id="s-i{i}" class="si">{inner}</span></div>')
    js.append(f"tl.fromTo('#s-i{i}',{{scale:0.85}},{{scale:1,duration:0.133,ease:'power2.out'}},{st});")
W('subtitulos.html',scene('subtitulos',s_css,'\n'.join(sb),'\n'.join(js)))

# ---------- index ----------
scenes=[('noche',0,9),('ia',9,6.5),('borrador',15.5,4.5),('llamada',20,5),('claim',25,4),('cta',29,5)]
hosts='\n'.join(f'      <div id="{c}" data-composition-id="{c}" data-composition-src="compositions/{c}.html" data-start="{s}" data-duration="{d}" data-track-index="0" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:1"></div>' for c,s,d in scenes)
sfx=[('fx-ping1','notificacion',0.1,0.8),('fx-swipe1','swipe',3.3,0.6),('fx-ping2','notificacion',6.25,0.8),('fx-imp1','impacto',9.0,0.8),
     ('fx-c1','click',10.6,0.7),('fx-c2','click',11.1,0.7),('fx-c3','click',11.6,0.7),('fx-c4','click',12.1,0.7),('fx-swipe2','swipe',12.75,0.5),
     ('fx-c5','click',18.03,0.8),('fx-c6','click',21.43,0.8),('fx-imp2','impacto',26.43,0.8),('fx-c7','click',29.33,0.7)]
DUR={'notificacion':2.5,'swipe':0.6,'click':0.4,'impacto':0.6}
au='\n'.join(f'      <audio id="{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{s}" data-duration="{DUR[f]}" data-track-index="3" data-volume="{v}"></audio>' for i,f,s,v in sfx)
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
    <div id="root" data-composition-id="main" data-start="0" data-duration="34" data-width="1080" data-height="1920">
{hosts}
      <div id="titular" data-composition-id="titular" data-composition-src="compositions/titular.html" data-start="0" data-duration="17" data-track-index="1" data-track-kind="graphics" data-width="1080" data-height="1920" style="z-index:5"></div>
      <div id="subtitulos" data-composition-id="subtitulos" data-composition-src="compositions/subtitulos.html" data-start="0" data-duration="25" data-track-index="2" data-track-kind="captions" data-width="1080" data-height="1920" style="z-index:6"></div>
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
