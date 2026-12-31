"""Escena del vídeo 5: modelos, fincas, luces, cámara y acabado."""
import numpy as np, cv2, json, os, sys, time
from math import sin, cos, radians, pi, hypot, atan2, sqrt, exp, log
import motor as mo
F4=np.float32; AQ=os.path.dirname(os.path.abspath(__file__))+'/'

# ---------- modelos ----------
P=[];PC=[];B=[]
def _bloque(T,planos): B.append([T,0,len(P),len(P)+len(planos)]); [ (P.append([*n,d]),PC.append([*c,m])) for n,d,c,m in planos ]
def _elipse(T,x,y,z,r,alto,c): B.append([T,1,len(P),0]); P.append([x,y,z,r]); PC.append([*c,0]); P.append([0,0,0,(1/alto)**2]); PC.append([0,0,0,0])
def _caja(T,x0,x1,y0,y1,z0,z1,c,m=0,techo=None,mt=0):
    _bloque(T,[((1,0,0),x1,c,m),((-1,0,0),-x0,c,m),((0,1,0),y1,c,m),((0,-1,0),-y0,c,m),((0,0,1),z1,techo or c,mt),((0,0,-1),-z0,c,0)])
def _dos_aguas(T,x0,x1,y0,y1,alero,cumbre,c,m,ct,mt):
    ym=(y0+y1)/2; p=(cumbre-alero)/(y1-ym); n=1/sqrt(1+p*p); k=[((1,0,0),x1,c,m),((-1,0,0),-x0,c,m),((0,1,0),y1,c,m),((0,-1,0),-y0,c,m),((0,0,-1),.35,c,0)]
    for s in (1,-1): k.append(((0,s*p*n,n),n*(cumbre+s*p*ym),ct,mt))
    _bloque(T,k)
def _cilindro(T,x,y,r,z1,punta,c,m,n=12):
    k=[]
    for i in range(n):
        a=2*pi*(i+.5)/n; nx,ny=cos(a),sin(a); k.append(((nx,ny,0),nx*x+ny*y+r,c,m)); q=(punta-z1)/r; w=1/sqrt(1+q*q); k.append(((nx*q*w,ny*q*w,w),w*(q*(nx*x+ny*y)+punta),(.50,.52,.53),0))
    k.append(((0,0,-1),.3,c,0)); _bloque(T,k)
# 0 · almacén
BL=(.60,.61,.58); _dos_aguas(0,-.50,.50,-.30,.30,.25,.345,BL,1,(.40,.46,.43),2)
_caja(0,-.215,.095,-.306,-.29,-.02,.215,(.10,.13,.11)); _caja(0,-.20,.08,-.3075,-.29,-.02,.20,(.5,.4,.3),4)
for a in (.18,.27,.36): _caja(0,a,a+.055,-.306,-.29,.13,.175,(.12,.13,.14),5)
_caja(0,.50,.76,-.24,.04,-.3,.165,(.70,.66,.58),0,(.45,.45,.43)); _caja(0,.55,.61,-.246,-.23,.07,.125,(.1,.1,.1),5); _caja(0,.655,.715,-.246,-.23,.07,.125,(.1,.1,.1),5)
_cilindro(0,-.62,.10,.080,.34,.40,(.58,.60,.60),1); _cilindro(0,-.80,.10,.080,.34,.40,(.58,.60,.60),1)
_caja(0,.17,.40,-.60,-.515,.030,.128,(.62,.62,.57),0,(.58,.58,.54)); _caja(0,.41,.468,-.597,-.518,.022,.102,(.075,.22,.115),0); _caja(0,.468,.476,-.590,-.525,.022,.066,(.075,.22,.115),0)   # camión
_caja(0,.424,.462,-.5985,-.5165,.062,.092,(.03,.04,.05)); _caja(0,.17,.476,-.588,-.527,.004,.032,(.045,.045,.045))
for a in (.205,.245,.445): _bloque(0,[((cos(pi*k/5),0,sin(pi*k/5)),a*cos(pi*k/5)+.018*sin(pi*k/5)+.0175,(.018,.018,.018),0) for k in range(10)]+[((0,-1,0),.601,(.05,.05,.05),0),((0,1,0),-.514,(.05,.05,.05),0)])
for a,b,h in ((-.36,-.47,.05),(-.36,-.54,.05),(-.43,-.47,.05),(-.36,-.47,.10)): _caja(0,a,a+.055,b,b+.055,h-.05,h-.004,(.42,.31,.18))
for a,b,r,h in ((-1.05,-.02,.085,1.3),(-1.12,.24,.10,1.5),(-.98,.46,.105,1.7),(-.70,.52,.10,1.5),(.93,.34,.115,1.6),(1.05,.04,.085,1.25),(.76,.50,.10,1.75),(1.16,.30,.09,1.4)): _elipse(0,a,b,r*h*.92,r,h,(.085,.125,.045)); _bloque(0,[((cos(k*pi/3),sin(k*pi/3),0),a*cos(k*pi/3)+b*sin(k*pi/3)+r*.09,(.10,.07,.045),0) for k in range(6)]+[((0,0,1),r*h*.6,(.1,.07,.045),0),((0,0,-1),.2,(.1,.07,.045),0)])
# 1 · casa de campo
_dos_aguas(1,-.5,.5,-.32,.32,.34,.54,(.80,.76,.68),6,(.46,.215,.115),3)
_caja(1,.5,.86,-.20,.26,-.3,.24,(.78,.74,.66),0,(.44,.22,.13)); _caja(1,-.30,-.20,.06,.16,.4,.62,(.74,.70,.62),0)
for a,b,r in ((-.86,.22,.17),(-.80,-.30,.13),(1.18,.20,.18),(.35,.66,.16),(-.25,.70,.15)): _elipse(1,a,b,r*1.15,r*1.12,1.3,(.080,.118,.044))
P=np.array(P,F4); PC=np.array(PC,F4); B=np.array(B,np.int64)
def _esferas():
    import itertools; o=[]
    for T,tipo,a,b in B:
        if tipo==1: k=P[a]; o.append([*k[:3],(k[3]*max(1,1/sqrt(P[a+1,3])))**2]); continue
        q=P[a:b].astype(float); v=[]
        for i,j,k in itertools.combinations(range(len(q)),3):
            M=q[[i,j,k],:3]
            if abs(np.linalg.det(M))<1e-6: continue
            x=np.linalg.solve(M,q[[i,j,k],3])
            if (q[:,:3]@x<=q[:,3]+1e-6).all(): v.append(x)
        v=np.array(v); c=(v.min(0)+v.max(0))/2; o.append([*c,(np.linalg.norm(v-c,axis=1).max()*1.001)**2])
    return np.array(o,F4)
E=_esferas()
def _arbol():
    """Árbol de esferas por modelo. NV: centro y radio²; NI: por dónde seguir si no se toca, y bloque (-1 si es rama). Las dos primeras filas de NI apuntan a la raíz de cada modelo."""
    V=[[0,0,0,0],[0,0,0,0]]; I=[[0,-1],[0,-1]]
    def nodo(ks):
        i=len(V); V.append(None); I.append([0,-1])
        if len(ks)==1: V[i]=list(E[ks[0]]); I[i][1]=int(ks[0])
        else:
            c=E[ks,:3]; r=np.sqrt(E[ks,3]); a=(c-r[:,None]).min(0); b=(c+r[:,None]).max(0); o=(a+b)/2; V[i]=[*o,((np.linalg.norm(c-o,axis=1)+r).max()*1.0005)**2]
            e=np.argmax(c.max(0)-c.min(0)); q=[ks[k] for k in np.argsort(c[:,e])]; nodo(q[:len(q)//2]); nodo(q[len(q)//2:])
        I[i][0]=len(V)
    for T in (0,1): I[T][0]=len(V); nodo([int(k) for k in np.where(B[:,0]==T)[0]])
    return np.array(V,F4),np.array(I,np.int64)
NV,NI=_arbol()
RAD={0:1.25,1:1.45}

# ---------- fincas ----------
def altura(Z,x,y):
    u=(x-mo.X0)/mo.G-.5; v=(mo.Y1-y)/mo.G-.5; i,j=int(u),int(v); a,b=u-i,v-j
    return float((Z[j,i]*(1-a)+Z[j,i+1]*a)*(1-b)+(Z[j+1,i]*(1-a)+Z[j+1,i+1]*a)*b)

# ---------- luz ----------
AZ=radians(158)
def luz(sol,csol,cenit,horiz,resp,ex,den,hb,niebla,estr,nubes,cn,amb,rb):
    e=radians(sol); return np.array([cos(AZ)*cos(e),sin(AZ)*cos(e),sin(e),*csol,*cenit,*horiz,*resp,ex,den,hb,niebla,np.tan(e),0,estr,nubes,*cn,*amb,rb],np.float64)
LUZ=dict(
 noche=luz(-6,(0,0,0),(.0040,.0085,.0215),(.026,.050,.082),(.62,.250,.080),7.,.0052,5.5,.55,1.,.55,(.030,.048,.070),(.050,.090,.150),.30),
 azul =luz(-3,(0,0,0),(.010,.021,.046),(.052,.095,.140),(.80,.330,.110),6.,.0040,6.0,.50,.35,.7,(.050,.078,.105),(.105,.170,.250),.16),
 alba =luz(5.5,(3.7,1.95,.86),(.060,.120,.225),(.42,.40,.38),(1.15,.56,.20),5.,.0050,6.0,.75,0.,1.,(.95,.62,.38),(.215,.270,.345),.75),
 dia  =luz(17,(3.9,3.05,2.10),(.110,.225,.440),(.56,.64,.70),(.62,.42,.22),4.,.0042,6.0,.40,0.,1.,(.95,.84,.70),(.330,.410,.500),.8))
def mezcla_luz(a,b,f):
    r=LUZ[a]*(1-f)+LUZ[b]*f; n=sqrt((r[:3]**2).sum()); r[:3]/=n; r[19]=r[2]/hypot(r[0],r[1]); return r

# ---------- cámara ----------
def camara(c):
    """c: dict con blanco (x,y,z), d distancia, p inclinación, g giro, f campo vertical (grados)."""
    p,g=radians(c['p']),radians(c['g']); F=np.array([sin(g)*cos(p),cos(g)*cos(p),-sin(p)]); R=np.array([cos(g),-sin(g),0.]); U=np.cross(R,F); o=np.array(c['b'],float)-F*c['d']
    return np.array([*o,*R,*U,*F,np.tan(radians(c['f'])/2)],np.float64)
def proyecta(c,W,H,q):
    d=np.asarray(q,float)-c[:3]; z=d@c[9:12]; return W/2*(1+d@c[3:6]/(z*c[12]*W/H)),H/2*(1-d@c[6:9]/(z*c[12])),z
OFF4=np.array([[.375,.125],[.875,.375],[.125,.625],[.625,.875]],np.float64)
def rejilla(cams,W,H,S,TS=16):
    nx=(W+TS-1)//TS; ny=(H+TS-1)//TS; L=[[] for _ in range(nx*ny)]
    for m,s in enumerate(S):
        x0=y0=1e9; x1=y1=-1e9
        for c in cams:
            r=s[7]; u,v,z=proyecta(c,W,H,s[:3]+np.array([0,0,r*.3]))
            if z<r*1.05: x0,y0,x1,y1=0,0,W,H; break
            e=r/(z-r)/c[12]*H/2*1.1; x0=min(x0,u-e); x1=max(x1,u+e); y0=min(y0,v-e); y1=max(y1,v+e)
        if x1<0 or y1<0 or x0>=W or y0>=H: continue
        for j in range(max(int(y0)//TS,0),min(int(y1)//TS,ny-1)+1):
            for i in range(max(int(x0)//TS,0),min(int(x1)//TS,nx-1)+1): L[j*nx+i].append(m)
    a=np.zeros(nx*ny+1,np.int64); a[1:]=np.cumsum([len(l) for l in L]); return a,np.array([m for l in L for m in l] or [0],np.int64),TS

# ---------- acabado ----------
def acabado(im,exp=1.,bloom=.09,semilla=0,vi=.22,cal=(1.,1.,1.)):
    H,W=im.shape[:2]; k=H/1920
    b=np.clip(im-.55,0,14); s=np.zeros_like(im); a=b
    for n in range(6):
        a=cv2.resize(a,(max(a.shape[1]//2,2),max(a.shape[0]//2,2)),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(a,(0,0),1.6); s+=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)*(1.,1.,.9,.7,.5,.35)[n]
    im=(im+np.clip(s,0,None)*bloom)*exp*np.array(cal,F4)
    y,x=np.mgrid[0:H,0:W].astype(F4); r=((x/W-.5)/.72)**2+((y/H-.5)/.66)**2; im=im*(1-vi*np.clip(r,0,1.2)**1.4)[...,None]
    a,bb,c,d,e=2.51,.03,2.43,.59,.14; m=im*.72; m=np.clip(m*(a*m+bb)/(m*(c*m+d)+e),0,1); l=m@np.array([.25,.65,.10],F4); m=np.clip(l[...,None]+(m-l[...,None])*1.10,0,1)**(1/2.2)
    g=np.random.default_rng(semilla).normal(0,1,(H,W)).astype(F4); g=cv2.GaussianBlur(g,(0,0),.7*max(k,.6)); m+=(g*.011)[...,None]*(1-.5*l[...,None])
    return np.clip(m,0,1)

# ---------- la comarca ----------
A=(3.4,7.0); FPS=30
try: FINCAS=json.load(open(AQ+'fincas.json'))
except Exception: FINCAS=[]
def sua(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t*t*(3-2*t)
def suav2(a,b,x): t=min(max((x-a)/(b-a),0.),1.); return t**3*(t*(6*t-15)+10)
class Mundo:
    def __init__(s):
        s.D=mo.cargar(AQ+'datos/'); s.Z=s.D['Z']; s.zmax=float(s.Z.max())+.02; s.za=altura(s.Z,*A)
        s.G=np.array([-.10,1.]); g=radians(-14); s.giro=g                      # orientación del almacén (el portón mira al sur)
        S=[[A[0],A[1],s.za-.01,1.75,cos(g),sin(g),0,1.25*1.75,1,1,.72,.4,3]]
        for f in FINCAS: S.append([f['x'],f['y'],f['z']-.02,f['e'],cos(f['a']),sin(f['a']),1,1.45*f['e'],0,1,.70,.35,f['s']])
        s.S=np.array(S,F4); s.pos=np.array([[f['x'],f['y'],f['z']+.18] for f in FINCAS]+[[A[0],A[1],s.za+.25]])
        s.dist=np.array([hypot(f['x']-A[0],f['y']-A[1]) for f in FINCAS]); s.ang=np.array([atan2(f['y']-A[1],f['x']-A[0]) for f in FINCAS]); s.cl=np.array([f['c'] for f in FINCAS])
        s.RT=np.load(AQ+'datos/RT.npy') if os.path.exists(AQ+'datos/RT.npy') else np.full((2240,2240,2),99,F4)
MU=None
def mundo():
    global MU
    if MU is None: MU=Mundo()
    return MU

ORO=np.array([1.,.66,.27]); AMBAR=np.array([1.,.47,.13]); FRIO=np.array([.11,.33,1.]); BLANCO=np.array([1.,.80,.50])
def _punto(I,W,H,x,y,s,c,k):
    """Suma un destello gaussiano (sigma s, en píxeles)."""
    r=int(max(3.2*s,2)); x0,x1=max(int(x)-r,0),min(int(x)+r+1,W); y0,y1=max(int(y)-r,0),min(int(y)+r+1,H)
    if x0>=x1 or y0>=y1: return
    yy,xx=np.mgrid[y0:y1,x0:x1]; g=np.exp(-((xx+.5-x)**2+(yy+.5-y)**2)/(2*s*s))*k; I[y0:y1,x0:x1]+=(g[...,None]*c).astype(F4)
def cuadro(e,W=1080,H=1920,ns=4,extra=None,hdr=False):
    """e: estado de la escena (cámara, luz, datos, encendido por finca). Devuelve imagen 0-1 y posiciones en pantalla."""
    m=mundo(); D=m.D; k=H/1920; S=m.S.copy(); n=len(FINCAS)
    on,col,aro=e['on'],e['col'],e['aro']; S[0,8]=e.get('almacen',1.); S[1:,8]=np.minimum(on,1.4); S[1:,9:12]=col
    if e.get('casas',True) is False: S=S[:1]
    cams=np.array([camara(c) for c in e['cams'](ns*4)]); cen=camara(e['cams'](1)[0]); off=OFF4 if ns==4 else np.array([[(i+.5)/ns,((i*0.618034+.31)%1.)] for i in range(ns)])
    a,b,TS=rejilla(cams,W,H,S)
    LM=np.zeros((1024,1024,3),F4)
    def pozo(x,y,r,c,q):
        u,v=(x+64)*8-.5,(64-y)*8-.5; R=int(r*8*5)+2; i0,i1=max(int(u)-R,0),min(int(u)+R+1,1024); j0,j1=max(int(v)-R,0),min(int(v)+R+1,1024)
        if i0>=i1 or j0>=j1: return
        yy,xx=np.mgrid[j0:j1,i0:i1]; d2=((xx-u)**2+(yy-v)**2)/(8*r)**2; f=q/(1+d2)**2*np.clip(1-d2/25,0,1); LM[j0:j1,i0:i1]+=(f[...,None]*c).astype(F4)
    lz=e.get('luces',1.)
    g=m.giro; pozo(A[0]+sin(g)*1.0,A[1]-cos(g)*1.0,.62,BLANCO,3.0*S[0,8]*lz); pozo(*A,1.9,BLANCO,.35*S[0,8]*lz)
    for i in range(n):
        if on[i]>.01: fr=1+1.3*min(max((col[i][2]-col[i][0])*1.4,0.),1.); pozo(FINCAS[i]['x'],FINCAS[i]['y'],.62,col[i],1.5*on[i]*lz*fr); pozo(FINCAS[i]['x'],FINCAS[i]['y'],1.7,col[i],.22*on[i]*lz*fr)   # el azul se ve menos: se refuerza
    dat=np.zeros(32); dat[8]=1.5; dat[20:26]=(1,cos(g),sin(g),1.75*.95,1.75*.62,1.75*.80); dat[26:28]=A; dat[28]=4.2/e.get('exp',1.)
    for q,v in e['dat'].items(): dat[q]=v
    L=e['luz'].copy(); L[20]=e['t']; out=np.zeros((H,W,3),F4); dep=np.zeros((H,W),F4)
    mo.imagen(W,H,cams,L,m.Z,D['M'],D['D'],D['HS'],D['SV'],D['VA'],D['C0'],D['C1'],D['C2'],LM,m.RT,dat,S,P,B,NV,NI,PC,a,b,TS,1,off,m.zmax,out,dep)
    w=corrido(cams,cen,dep,W,H)                                          # donde la imagen corre se juntan los 16 instantes de cada bloque de 2x2: desenfoque liso, sin trama
    if w is not None: k3=np.array([.25,.5,.25],F4); out+=(cv2.sepFilter2D(out,-1,k3,k3)-out)*w[...,None]
    # purpurina nocturna: de noche el ojo pierde color
    nq=e.get('noche',0.)
    if nq>0:
        l=out@np.array([.25,.62,.13],F4); w=nq*(1-np.clip((l*e.get('exp',1.)-.10)/.55,0,1)); s=(out[...,0]-out[...,2])/(l+1e-4); w*=1-np.clip((s-.55)/.9,0,1); out+=(l[...,None]*np.array([.70,.97,1.38],F4)-out)*w[...,None]
    if e.get('cortina',0)>0 and dat[2]>0: mo.cortina(W,H,cen,m.Z,dep,out,50.,e.get('alto',2.6),e['cortina'],dat[1],dat[2],1.,.78,.44,*A)
    if e.get('foco',0)>0: out=desenfoque(out,dep,e['cams'](1)[0]['d'],e['foco']*k)
    if e.get('apaga',0)>0: out*=1-e['apaga']; out=cv2.GaussianBlur(out,(0,0),max(e['apaga']*7*k,.1))
    # destellos y aros en pantalla
    px=[]; ex=1/e.get('exp',1.)
    def visible(u,v,z):
        x,y=int(round(u)),int(round(v))
        if not(0<=x<W and 0<=y<H): return 0.
        q=dep[max(y-2,0):y+3,max(x-2,0):x+3]; return float((q>z*.975-.4).mean())
    M2=np.zeros((H*2,W*2),np.uint8)
    for i in range(n+1):
        u,v,z=proyecta(cen,W,H,m.pos[i]); px.append((u/W,v/H,z))
        if z<=0: continue
        esc=H/2/cen[12]/z; vi=visible(u,v,z)
        if vi<=0: continue
        q=S[0,8]*1.5 if i==n else on[i]; c=BLANCO if i==n else col[i]; fr=0. if i==n else min(max((c[2]-c[0])*1.4,0.),1.); q*=vi*lz*(1-(.86-.42*fr)*sua(24,95,esc*(1.75 if i==n else 1.)))*(1+.9*fr*sua(14,40,esc))   # de cerca manda la luz de verdad, no el destello
        if q>.01:
            s1=max(.16*esc,2.3*k); f=min(1.,(14*k/ (esc*.9))) if esc*.9>14*k else 1.
            _punto(out,W,H,u,v,s1,c*.70+.30*c.max(),2.3*q*ex*f); _punto(out,W,H,u,v,max(s1*2.6,6.5*k),c,.62*q*ex*(.35+.65*f)); _punto(out,W,H,u,v,max(s1*6.5,19*k),c,.13*q*ex*(.45+.55*f))
        if i<n and aro[i]>.01:
            r=max(1.05*esc,6.6*k); sp=max(abs(cen[11]),.16); uu,vv,_=proyecta(cen,W,H,m.pos[i]-[0,0,.16]); t=np.zeros((int(2*(r+6)*2)+8,)*2,np.uint8) if False else None
            cv2.ellipse(M2,(int(uu*2*16),int(vv*2*16)),(int(r*2*16),int(r*sp*2*16)),0,0,360,int(255*min(aro[i]*vi,1)),max(int(round(2*2.0*k)),1),cv2.LINE_AA,4)
    if M2.any(): r=cv2.resize(M2,(W,H),interpolation=cv2.INTER_AREA).astype(F4)/255*e.get('karo',.62)*ex; out+=r[...,None]*np.array([.80,.93,1.],F4)
    if extra: extra(out,cen,dep,ex)
    if hdr: return out,dep,px
    return acabado(out,e.get('exp',1.),e.get('bloom',.09),int(e['t']*FPS),e.get('vi',.22),e.get('cal',(1,1,1))),px
def corrido(cams,cen,dep,W,H,s=8):
    """Cuánto se mueve cada zona mientras el obturador está abierto, de 0 (quieta) a 1 (más de 4 píxeles)."""
    yy,xx=np.mgrid[0:H:s,0:W:s]; k=cen[12]; asp=W/H; a=((2*(xx+.5)/W-1)*k*asp)[...,None]; b=((1-2*(yy+.5)/H)*k)[...,None]; D=cen[9:12]+cen[3:6]*a+cen[6:9]*b; X=cen[:3]+D/np.linalg.norm(D,axis=-1,keepdims=True)*np.minimum(dep[::s,::s],900)[...,None]
    def pr(c): q=X-c[:3]; z=np.maximum(q@c[9:12],1e-3)*c[12]; return np.stack([(q@c[3:6])/(z*asp)*W/2,(q@c[6:9])/z*H/2],-1)
    w=np.clip((np.linalg.norm(pr(cams[-1])-pr(cams[0]),axis=-1)-1.2)/2.8,0,1).astype(F4)
    return None if w.max()<=0 else cv2.resize(w,(W,H),interpolation=cv2.INTER_LINEAR)
def desenfoque(im,dep,zf,k):
    c=np.abs(1/np.maximum(dep,.3)-1/zf)*zf*k; c=np.clip(c,0,9*k/ max(k,1e-6) if k<1 else 9); c=cv2.GaussianBlur(c.astype(F4),(0,0),1.5); o=im; ant=0.
    for s in (1.2,2.6,5.2): b=cv2.GaussianBlur(im,(0,0),s); w=np.clip((c-ant)/(s-ant),0,1)[...,None]; o=o+(b-o)*w; ant=s
    return o
