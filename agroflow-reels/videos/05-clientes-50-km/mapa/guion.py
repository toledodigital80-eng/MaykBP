"""Línea de tiempo del vídeo 5: qué hace la cámara, la luz y cada finca en el segundo t."""
import numpy as np, json, os; from escena import *
T=json.load(open(AQ+'../tiempos.json'))
def _h(ks,t):
    """Interpolación suave entre claves (Hermite con tangentes de Catmull-Rom, sin pasarse)."""
    n=len(ks)
    if t<=ks[0][0]: return np.array(ks[0][1],float)
    if t>=ks[-1][0]: return np.array(ks[-1][1],float)
    i=max(k for k in range(n-1) if ks[k][0]<=t); a,b=ks[i],ks[i+1]; h=b[0]-a[0]; u=(t-a[0])/h; va,vb=np.array(a[1],float),np.array(b[1],float); d=(vb-va)/h
    def tan(j):
        if j==0 or j==n-1: return np.zeros_like(va)
        l=(np.array(ks[j][1],float)-np.array(ks[j-1][1],float))/(ks[j][0]-ks[j-1][0]); r=(np.array(ks[j+1][1],float)-np.array(ks[j][1],float))/(ks[j+1][0]-ks[j][0]); return np.where(l*r>0,2*l*r/(l+r+1e-12),0.)
    ma,mb=tan(i),tan(i+1); return (2*u**3-3*u*u+1)*va+(u**3-2*u*u+u)*h*ma+(-2*u**3+3*u*u)*vb+(u**3-u*u)*h*mb
SALEN=[2,12,71,18,68,20]                                                                             # fincas que vuelan a la lista, una por fila
VUELVE={12:T['vuelven'][0]+.62,18:T['vuelven'][0]+.70,20:T['vuelven'][0]+.78}                          # las tres que vuelven encendidas
# clave: t, (x, y respecto al almacén, altura, log distancia, inclinación, giro, campo)
CAM=[(k[0],(k[1],k[2],k[3],np.log(k[4]),k[5],k[6],k[7])) for k in T['camara']]
def cam(t):
    x,y,z,d,p,g,f=_h(CAM,t); return dict(b=(A[0]+x,A[1]+y,mundo().za+z),d=float(np.exp(d)),p=float(p),g=float(g),f=float(f))
def luz_t(t):
    k=T['luz']
    if t<=k[0][0]: return LUZ[k[0][1]].copy(),k[0][2],k[0][3]
    for a,b in zip(k[:-1],k[1:]):
        if t<=b[0]: f=sua(a[0],b[0],t); return mezcla_luz(a[1],b[1],f),a[2]*(b[2]/a[2])**f,a[3]+(b[3]-a[3])*f
    return LUZ[k[-1][1]].copy(),k[-1][2],k[-1][3]
def estado(t):
    m=mundo(); n=len(FINCAS); on=np.zeros(n); col=np.tile(ORO,(n,1)); aro=np.zeros(n); L,exp_,noche=luz_t(t); dat={}
    a,b=T['linea']; c,d=T['giro']; th0=np.radians(T['angulo']); s=suav2(c,d,t); th=th0-2*np.pi*s
    lar=50*suav2(a,b,t)**.9; dat[4]=lar; dat[5]=th; dat[6]=1.25*(1-sua(d-.05,d+.55,t))*(1 if t>=a else 0); dat[1]=th0; dat[2]=2*np.pi*s; dat[3]=(1.05*(1-.45*sua(d,d+1.2,t)))*(1-sua(T['cierre']-1.2,T['cierre'],t)*.75) if s>0 else 0; dat[7]=.9*(sua(c,c+.3,t)-sua(d-.3,d+.1,t)); dat[11]=.55*sua(c,d,t)*(1-sua(*T['amanece'],t))
    pasa=np.array([c+(d-c)*_inv(((th0-g)%(2*np.pi))/(2*np.pi)) for g in m.ang])                         # segundo en que pasa el compás por cada finca
    i1=i2=0; et=T['compran']; ef=T['enfrian']
    for i,f in enumerate(FINCAS):
        chispa=.55*np.exp(-max(t-pasa[i],0)/.22) if t>pasa[i] and t<d+.8 else 0.
        if f['c']=='compra':
            e=et[0]+(et[1]-et[0])*i1/7; i1+=1; k=sua(e,e+.25,t); on[i]=max(k*(1+.6*np.exp(-max(t-e-.2,0)/.25))*(1-.68*(sua(ef[0]-.3,ef[0]+.3,t)-sua(*T['aros'],t))),chispa)
        elif f['c']=='fria':
            e=ef[0]+(ef[1]-ef[0])*min(i2/9.,1.2); i2+=1; k=sua(e,e+.22,t); fr=sua(e+T['frio'][0],e+T['frio'][1],t); v=(k*(1+.5*np.exp(-max(t-e-.2,0)/.25)))*(1-.50*fr); cc=AMBAR*(1-fr)+FRIO*fr
            q=T['llegan'][0]+(T['llegan'][1]-T['llegan'][0])*(m.dist[i]/42.); q=min(q,VUELVE.get(i,99.)); w=sua(q,q+.25,t); cc=cc*(1-w)+AMBAR*np.array([1.,1.18,1.6])*w; v=v*(1-w)+w*(1.1+.8*np.exp(-max(t-q-.2,0)/.3)); on[i]=max(v,chispa); col[i]=cc
        else:
            e=T['aros'][0]+(T['aros'][1]-T['aros'][0])*(m.dist[i]/48.)+.12*np.sin(i*2.4); aro[i]=sua(e,e+.28,t)*(1-sua(T['amanece'][0],T['amanece'][1]+.8,t)*.65); on[i]=chispa*.7
    if t>T['ola'][0]:                                                                                 # «quizá no te faltan clientes»: una ola de luz sale del almacén y enciende todas las fincas un instante
        b=T['ola'][0]+(T['ola'][1]-T['ola'][0])*m.dist[:n]/48.; b=np.where(t>b,np.exp(-np.maximum(t-b,0)/.30)*np.clip((t-b)/.05,0,1),0.); r=np.array([f['c'] not in('compra','fria') for f in FINCAS])
        on=np.where(r,np.maximum(on,.95*b),on*(1+1.1*b)); aro=aro*(1+.35*b)
    dat[9]=60*suav2(T['rutas'][0],T['rutas'][1],t); dat[10]=1.15*sua(T['rutas'][0],T['rutas'][0]+.1,t)*(1-.55*sua(T['cierre']-1.2,T['cierre'],t))
    li=sua(*T['lista_entra'],t)*(1-sua(*T['lista_sale'],t)); dia=sua(T['amanece'][0],T['amanece'][1]+2.5,t)
    aro*=(1-.93*li)*(1-sua(T['cierre']-3.,T['cierre']-1.,t)); on*=1-.90*li; ob=T.get('obturador',.5)
    if li>0: dat[3]*=1-.55*li
    return dict(t=t,almacen=.50+.45*dia,cams=lambda ns:[cam(t+((i+.5)/ns-.5)*ob/FPS) for i in range(ns)],luz=L,exp=exp_,noche=noche,on=on,col=col,aro=aro,dat=dat,luces=1-.80*dia,cortina=(.085 if s>0 else 0)*(1-.6*sua(d,d+1.,t))*(1-dia),apaga=.62*li,foco=T['foco'][0]*(1-sua(1.2,2.6,t))+T['foco'][1]*sua(T['cierre']-1.5,T['cierre'],t),bloom=.10,vi=.24)
def _inv(p):
    a,b=0.,1.
    for _ in range(30):
        m=(a+b)/2
        if m**3*(m*(6*m-15)+10)<p: a=m
        else: b=m
    return (a+b)/2
def puntos(t,W=1.,H=16/9):
    """Dónde caen en pantalla (0-1) la punta de la línea y 72 puntos del círculo, para colocar los rótulos."""
    m=mundo(); e=estado(t); c=camara(cam(t)); d=e['dat']
    def p(r,g): x,y=A[0]+r*np.cos(g),A[1]+r*np.sin(g); u,v,z=proyecta(c,W,H,(x,y,altura(m.Z,x,y)+.05)); return [round(float(u/W),5),round(float(v/H),5),round(float(z),3)]
    return dict(punta=p(max(d[4],.01),d[5]),circulo=[p(50.,2*np.pi*k/72) for k in range(72)])
if __name__=='__main__':
    import sys
    esc=float(sys.argv[2]); ns=int(sys.argv[3]); pre=sys.argv[4]; mundo()
    for t in map(float,sys.argv[1].split(',')):
        q=time.time(); im,px=cuadro(estado(t),int(1080*esc),int(1920*esc),ns); cv2.imwrite(f'{pre}_{t:05.2f}.png',(im*255+.5).astype('u1')[...,::-1])
        px=[[round(float(v),5) for v in p] for p in px]; json.dump(dict(t=t,almacen=px[-1],fincas=[dict(c=f['c'],p=p) for f,p in zip(FINCAS,px)],**puntos(t)),open(f'{pre}_{t:05.2f}.json','w')); print(t,'%.1f s'%(time.time()-q),flush=True)
