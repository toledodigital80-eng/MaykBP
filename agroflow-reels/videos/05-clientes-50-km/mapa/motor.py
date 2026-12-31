"""Motor del mapa: trazado de rayos sobre el relieve (numba), con luz de amanecer, bruma, agua y luces de las fincas.
Unidades: km; la altura va exagerada x3 (ver hornear.py). Imagen lineal en coma flotante + profundidad."""
import numpy as np, numba as nb, cv2
from math import sqrt, exp, sin, cos, atan2, floor, pi
G=.0625; X0,X1,Y0,Y1=-126.,108.,-124.,214.
F4=np.float32

# ---------- datos ----------
def _mips(a,n):
    r=[a]
    for _ in range(n-1): a=cv2.resize(a,(max(a.shape[1]//2,1),max(a.shape[0]//2,1)),interpolation=cv2.INTER_AREA); r.append(np.ascontiguousarray(a))
    return tuple(r)
def cargar(d='datos/'):
    Z=np.load(d+'Z.npy'); h,w=Z.shape; m=np.full((8192,8192),-9,F4); q=np.maximum(np.maximum(Z[:-1,:-1],Z[1:,:-1]),np.maximum(Z[:-1,1:],Z[1:,1:])); m[:h-1,:w-1]=q; M=[m[:h,:w].copy()]
    a=m
    for k in range(1,12): a=np.maximum(np.maximum(a[::2,::2],a[1::2,::2]),np.maximum(a[::2,1::2],a[1::2,1::2])); M.append(np.ascontiguousarray(a))
    gy,gx=np.gradient(Z,G); D=np.stack([gx,-gy],-1).astype(F4)
    return dict(Z=Z,M=tuple(M),D=_mips(D,6),HS=np.load(d+'HS.npy'),SV=np.load(d+'SVF.npy'),VA=np.load(d+'VALLE.npy'),C0=_mips(np.load(d+'C0.npy'),6),C1=_mips(np.load(d+'C1.npy'),4),C2=_mips(np.load(d+'C2.npy'),3))

# ---------- utilidades ----------
@nb.njit(fastmath=True,inline='always')
def _s(a,b,x):
    t=(x-a)/(b-a); t=0. if t<0 else (1. if t>1 else t); return t*t*(3-2*t)
@nb.njit(fastmath=True,inline='always')
def bil(A,u,v):
    h,w=A.shape; u=min(max(u,0.),w-1.001); v=min(max(v,0.),h-1.001); i=int(u); j=int(v); a=u-i; b=v-j
    return (A[j,i]*(1-a)+A[j,i+1]*a)*(1-b)+(A[j+1,i]*(1-a)+A[j+1,i+1]*a)*b
@nb.njit(fastmath=True,inline='always')
def bil2(A,u,v):
    h,w=A.shape[0],A.shape[1]; u=min(max(u,0.),w-1.001); v=min(max(v,0.),h-1.001); i=int(u); j=int(v); a=u-i; b=v-j; p=(1-a)*(1-b); q=a*(1-b); r=(1-a)*b; s=a*b
    return A[j,i,0]*p+A[j,i+1,0]*q+A[j+1,i,0]*r+A[j+1,i+1,0]*s, A[j,i,1]*p+A[j,i+1,1]*q+A[j+1,i,1]*r+A[j+1,i+1,1]*s
@nb.njit(fastmath=True,inline='always')
def bil4(A,u,v):
    h,w=A.shape[0],A.shape[1]; u=min(max(u,0.),w-1.001); v=min(max(v,0.),h-1.001); i=int(u); j=int(v); a=u-i; b=v-j; p=(1-a)*(1-b); q=a*(1-b); r=(1-a)*b; s=a*b
    return (A[j,i,0]*p+A[j,i+1,0]*q+A[j+1,i,0]*r+A[j+1,i+1,0]*s, A[j,i,1]*p+A[j,i+1,1]*q+A[j+1,i,1]*r+A[j+1,i+1,1]*s,
            A[j,i,2]*p+A[j,i+1,2]*q+A[j+1,i,2]*r+A[j+1,i+1,2]*s, A[j,i,3]*p+A[j,i+1,3]*q+A[j+1,i,3]*r+A[j+1,i+1,3]*s)
@nb.njit(fastmath=True,inline='always')
def azar(i,j):
    n=(i*374761393+j*668265263)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
@nb.njit(fastmath=True)
def ruido(x,y):
    i=int(floor(x)); j=int(floor(y)); a=x-i; b=y-j; a=a*a*(3-2*a); b=b*b*(3-2*b)
    return (azar(i,j)*(1-a)+azar(i+1,j)*a)*(1-b)+(azar(i,j+1)*(1-a)+azar(i+1,j+1)*a)*b
@nb.njit(fastmath=True)
def fbm(x,y,n):
    s=0.; a=.5; t=0.
    for _ in range(n): s+=a*ruido(x,y); t+=a; a*=.5; x,y=x*1.63+y*1.21+7.3,y*1.63-x*1.21+3.1
    return s/t

@nb.njit(fastmath=True)
def ruido3(x,y,z):
    k=int(floor(z)); c=z-k; c=c*c*(3-2*c); return ruido(x+k*17.31,y+k*7.77)*(1-c)+ruido(x+(k+1)*17.31,y+(k+1)*7.77)*c

# ---------- color del suelo ----------
@nb.njit(fastmath=True)
def _tex(T,g,x0,y1,x,y,fp):
    """Muestra un nivel con sus reducciones (mezcla lineal entre dos)."""
    l=np.log2(max(fp/g,1.)); n=len(T)-1; l=min(l,n-.001); k=int(l); f=l-k; a=0.;b=0.;c=0.;d=0.
    for m in range(2):
        q=k+m; e=(1-f) if m==0 else f
        if e<.02: continue
        s=1./(g*(1<<q)); r=bil4(T[q],(x-x0)*s-.5,(y1-y)*s-.5); a+=e*r[0]; b+=e*r[1]; c+=e*r[2]; d+=e*r[3]
    return a,b,c,d
@nb.njit(fastmath=True)
def suelo(C0,C1,C2,x,y,fp):
    if fp<.045 and -19.9<x<19.9 and -7.9<y<53.9:
        r=_tex(C2,.010,-20.,54.,x,y,fp); w=_s(0.,1.2,min(min(x+19.9,19.9-x),min(y+7.9,53.9-y)))
        if w<.99: q=_tex(C1,.020,-64.,64.,x,y,fp); r=(q[0]+(r[0]-q[0])*w,q[1]+(r[1]-q[1])*w,q[2]+(r[2]-q[2])*w,q[3]+(r[3]-q[3])*w)
    elif fp<.15 and -63.9<x<63.9 and -63.9<y<63.9: r=_tex(C1,.020,-64.,64.,x,y,fp)
    else: r=_tex(C0,.060,-126.,214.,x,y,fp)
    a=r[0]/255.; b=r[1]/255.; c=r[2]/255.
    return a*a*.9,b*b*.9,c*c*.9,r[3]/255.

# ---------- cielo ----------
# L: vector de luz de la escena (ver escena.py)
#  0-2 dirección al sol; 3-5 color del sol; 6-8 cenit; 9-11 horizonte; 12-14 resplandor; 15 exponente; 16 densidad de bruma; 17 altura de bruma; 18 niebla de valle; 19 tangente del sol; 20 tiempo; 21 estrellas; 22 nubes; 23-25 color de la niebla; 26-28 ambiente; 29 resplandor que coge la bruma
@nb.njit(fastmath=True)
def bruma(dx,dy,L):
    """Color de la bruma lejana en una dirección."""
    g=max(dx*L[0]+dy*L[1],0.)/sqrt(dx*dx+dy*dy+1e-9); g=g**L[15]*.87*L[29]; return L[6]+(L[9]-L[6])*.86+L[12]*g, L[7]+(L[10]-L[7])*.86+L[13]*g, L[8]+(L[11]-L[8])*.86+L[14]*g
@nb.njit(fastmath=True)
def cielo(dx,dy,dz,L,det):
    e=max(dz,0.); h=exp(-e*5.2); g=max(dx*L[0]+dy*L[1],0.)/sqrt(dx*dx+dy*dy+1e-9); g=g**L[15]*exp(-e*4.6)
    r=L[6]+(L[9]-L[6])*h+L[12]*g; v=L[7]+(L[10]-L[7])*h+L[13]*g; b=L[8]+(L[11]-L[8])*h+L[14]*g
    if det:
        if L[22]>0 and dz>.012:
            k=1./(dz+.06); n=fbm(dx*k*.75+3.7+L[20]*.004,dy*k*.34+1.2,5); n2=fbm(dx*k*2.6+9.,dy*k*.9+4.,3); c=_s(.50,.80,n*.8+n2*.2)*L[22]*_s(.012,.09,dz)
            s=max(dx*L[0]+dy*L[1]+dz*L[2],0.); q=.35+1.2*s**3
            r+=(L[12]*1.15*q+L[3]*.10*q+L[9]*.35-r*.55)*c; v+=(L[13]*1.15*q+L[4]*.10*q+L[10]*.35-v*.55)*c; b+=(L[14]*1.15*q+L[5]*.10*q+L[11]*.35-b*.55)*c
        if L[21]>0 and dz>.05:
            a=atan2(dy,dx)*170.; q=dz*260.; i=int(floor(a)); j=int(floor(q)); p=azar(i,j)
            if p>.965: u=a-i-.5-(azar(i+9,j)-.5)*.6; w=q-j-.5-(azar(i,j+9)-.5)*.6; s=exp(-(u*u+w*w)*70.)*L[21]*(p-.965)*28.*_s(.05,.25,dz); r+=s*.9; v+=s*.95; b+=s
        if L[2]>-.02:
            s=dx*L[0]+dy*L[1]+dz*L[2]
            if s>.9: k=_s(.99965,.99985,s)*30.+exp((s-1)*900.)*1.6+exp((s-1)*90.)*.25; r+=L[3]*k*.3; v+=L[4]*k*.3; b+=L[5]*k*.3
    return r,v,b

# ---------- trazado ----------
@nb.njit(fastmath=True)
def traza(Z,M,u0,v0,oz,du,dv,dz,t,tmax,kmin,zmax):
    """Primer corte del rayo con el relieve. (u,v) en celdas de 62,5 m. Devuelve la distancia o -1."""
    if oz>zmax:
        if dz>=0: return -1.
        t=max(t,(zmax-oz)/dz)
    h,w=Z.shape; iu=1e9 if du==0 else 1./du; iv=1e9 if dv==0 else 1./dv; k=7; e=1e-4
    # recorte al borde de los datos
    a=(1.-u0)*iu; b=(w-3.-u0)*iu
    if a>b: a,b=b,a
    t=max(t,a); tmax=min(tmax,b); a=(1.-v0)*iv; b=(h-3.-v0)*iv
    if a>b: a,b=b,a
    t=max(t,a); tmax=min(tmax,b)
    for _ in range(420):
        if t>=tmax: return -1.
        z=oz+dz*t
        if dz>0 and z>zmax: return -1.
        u=u0+du*t; v=v0+dv*t; s=1<<k; i=int(u)>>k; j=int(v)>>k; Mk=M[k]
        if j>=Mk.shape[0] or i>=Mk.shape[1] or i<0 or j<0: return -1.
        m=Mk[j,i]; tu=((i+(1 if du>0 else 0))*s-u0)*iu; tv=((j+(1 if dv>0 else 0))*s-v0)*iv; te=min(tu,tv)+e
        if te<=t: te=t+e*4
        ze=oz+dz*te
        if (z if z<ze else ze)>m:
            t=te; k=min(k+1,9); continue
        if k>kmin:
            if dz<0 and z>m: t=max(t,(m-oz)/dz)
            k-=1; continue
        n=2 if k==0 else 5; ta=t; fa=oz+dz*ta-bil(Z,u0+du*ta,v0+dv*ta)
        if fa<=0: return ta
        for q in range(1,n+1):
            tb=t+(te-t)*q/n; fb=oz+dz*tb-bil(Z,u0+du*tb,v0+dv*tb)
            if fb<=0:
                for _ in range(5):
                    tc=ta+(tb-ta)*fa/(fa-fb); fc=oz+dz*tc-bil(Z,u0+du*tc,v0+dv*tc)
                    if fc>0: ta=tc; fa=fc
                    else: tb=tc; fb=fc
                return tb
            ta=tb; fa=fb
        t=te; k=min(k+1,9)
    return t

# ---------- sólidos (almacén, casas, árboles) ----------
# S[i]: 0-2 centro; 3 escala; 4 cos; 5 sen; 6 tipo; 7 radio; 8 encendido; 9-11 color de luz; 12 semilla
@nb.njit(fastmath=True)
def _planos(P,n0,n1,ox,oy,oz,dx,dy,dz):
    a=-1e9; b=1e9; k=-1
    for i in range(n0,n1):
        d=P[i,0]*dx+P[i,1]*dy+P[i,2]*dz; q=P[i,3]-(P[i,0]*ox+P[i,1]*oy+P[i,2]*oz)
        if d<-1e-9:
            t=q/d
            if t>a: a=t; k=i
        elif d>1e-9:
            t=q/d
            if t<b: b=t
        elif q<0: return -1.,-1
        if a>b: return -1.,-1
    return a,k
@nb.njit(fastmath=True)
def corta(S,P,B,NV,NI,m,ox,oy,oz,dx,dy,dz,tl):
    """Corta el rayo con el modelo m. Devuelve distancia, plano, bloque y dirección y origen locales."""
    s=S[m]; q=1./s[3]; a=(ox-s[0])*q; b=(oy-s[1])*q; c=(oz-s[2])*q; lx=a*s[4]+b*s[5]; ly=-a*s[5]+b*s[4]; ex=(dx*s[4]+dy*s[5])*q; ey=(-dx*s[5]+dy*s[4])*q; ez=dz*q
    T=int(s[6]); t0=tl; kp=-1; kb=-1; ee=1./(ex*ex+ey*ey+ez*ez)
    i=NI[T,0]; fin=NI[i,0]                                              # árbol de esferas recorrido en orden, con salto si el rayo no toca la rama
    while i<fin:
        qx=NV[i,0]-lx; qy=NV[i,1]-ly; qz=NV[i,2]-c; w=(qx*ex+qy*ey+qz*ez)*ee; qx-=ex*w; qy-=ey*w; qz-=ez*w; h=NV[i,3]-qx*qx-qy*qy-qz*qz
        if h<=0: i=NI[i,0]; continue
        h=sqrt(h*ee)
        if w+h<0 or w-h>t0: i=NI[i,0]; continue
        g=NI[i,1]; i+=1
        if g<0: continue
        if B[g,1]==0:
            t,k=_planos(P,B[g,2],B[g,3],lx,ly,c,ex,ey,ez)
            if k>=0 and 1e-4<t<t0: t0=t; kp=k; kb=g
        else:
            n0=B[g,2]; rx=lx-P[n0,0]; ry=ly-P[n0,1]; rz=c-P[n0,2]; r=P[n0,3]; f=P[n0+1,3]; A=ex*ex+ey*ey+ez*ez*f; Bq=rx*ex+ry*ey+rz*ez*f; Cq=rx*rx+ry*ry+rz*rz*f-r*r; D=Bq*Bq-A*Cq
            if D>0:
                D=sqrt(D); t=(-Bq-D)/A; t2=(-Bq+D)/A
                if t2>1e-4 and t<t0:                                  # copa: se avanza por dentro hasta tocar hojas
                    h=(t2-t)/14.; t+=h*.5; fr=2.6/r
                    for _ in range(14):
                        if t>=t0: break
                        if t>1e-4:
                            X=rx+ex*t; Y=ry+ey*t; Z=rz+ez*t; q1=sqrt(X*X+Y*Y+Z*Z*f)/r; n1=ruido3(X*fr+n0*3.1,Y*fr,Z*fr)*.6+ruido3(X*fr*2.7,Y*fr*2.7+n0,Z*fr*2.7)*.4
                            if q1+(n1-.5)*1.05<.80: t0=t; kp=n0; kb=g; break
                        t+=h
    return t0,kp,kb,lx+ex*t0,ly+ey*t0,c+ez*t0

@nb.njit(fastmath=True)
def pinta_solido(S,P,B,PC,m,kp,kb,x,y,z,fp,L,sol,dx,dy,dz):
    """Color de una cara: devuelve rgb ya iluminado (difuso + luz propia)."""
    s=S[m]; q=B[kb,1]; mat=int(PC[kp,3]); r,g,b=PC[kp,0],PC[kp,1],PC[kp,2]
    if q==0: nx,ny,nz=P[kp,0],P[kp,1],P[kp,2]
    else:
        f=P[kp+1,3]; nx,ny,nz=x-P[kp,0],y-P[kp,1],(z-P[kp,2])*f; w=1./sqrt(nx*nx+ny*ny+nz*nz+1e-9); nx*=w; ny*=w; nz*=w
        k=9./P[kp,3]; n1=ruido3(x*k+s[12],y*k,z*k)-.5; n2=ruido3(y*k,z*k+s[12],x*k)-.5; nx+=n1*1.1; ny+=n2*1.1; nz+=(n1+n2)*.6+.12; w=1./sqrt(nx*nx+ny*ny+nz*nz+1e-9); nx*=w; ny*=w; nz*=w; k=(.62+.75*(n1+.5))*(.55+.45*_s(-1.,.7,(z-P[kp,2])/P[kp,3])); r*=k; g*=k; b*=k*.9
    em=0.; er,eg,eb=1.,.72,.38
    if mat==1:                                                       # chapa: nervios verticales
        u=x*abs(ny)+y*abs(nx); k=.5+.5*sin(u*150.); a=_s(.05,.010,fp/s[3]); k=1-.16*a*k; r*=k; g*=k; b*=k
    elif mat==2:                                                     # cubierta de chapa
        k=.5+.5*sin(x*120.); a=_s(.05,.010,fp/s[3]); k=1-.20*a*k; r*=k; g*=k; b*=k
        if abs(((x*2.0)%1.)-.5)<.09 and .16<abs(y)<.40: r,g,b=.55,.60,.62; em=.05*s[8]; er,eg,eb=1.,.8,.5
    elif mat==3:                                                     # teja
        k=.82+.36*ruido(x*40.+s[12],z*60.+y*9.); r*=k; g*=k; b*=k
    elif mat==4:                                                     # portón abierto: se ve la nave por dentro
        ex=dx*s[4]+dy*s[5]; ey=max(-dx*s[5]+dy*s[4],.02); t=.30/ey; q1=0; er=eg=eb=0.
        if dz<0 and -z/dz<t: t=-z/dz; q1=1
        X=x+ex*t; Yp=ey*t; Zp=max(z+dz*t,0.); w=1./(1+((X+.06)**2+(Zp-.24)**2)*9.)
        if q1==1: v=.17+.06*ruido(X*40.,Yp*40.); er,eg,eb=v*1.05,v*.86,v*.62
        else:
            i=int(floor(X/.036)); j=int(floor(Zp/.045)); fx=X/.036-i; fz=Zp/.045-j; h1=azar(i+40,j+7); 
            if fz>.90 or fx<.05: er,eg,eb=.20,.13,.07
            elif h1<.12: er,eg,eb=.10,.075,.05
            elif h1<.40: er,eg,eb=.24,.33,.18
            elif h1<.62: er,eg,eb=.62,.56,.44
            elif h1<.82: er,eg,eb=.52,.36,.17
            else: er,eg,eb=.26,.31,.34
            v=.72+.42*fz; er*=v; eg*=v*.88; eb*=v*.66
        if X<-.30 or X>.20: er*=.45; eg*=.45; eb*=.45
        em=s[8]*(1.0+2.3*w)
        if fp/s[3]>.02: em*=1.25
    elif mat==5: em=1.9*s[8]*(.75+.5*ruido(x*55.,z*40.)); er,eg,eb=1.,.72,.38; r,g,b=.05,.05,.05          # ventana de la nave
    elif mat==6:                                                     # muro de casa con ventanas
        u=x if abs(ny)>abs(nx) else y; a=abs(abs(u)-.24); w=1. if (a<.052 and .13<z<.25) else 0.; d=1. if (abs(u)<.05 and z<.22 and abs(ny)>.5) else 0.
        if w+d>0: r,g,b=.10,.10,.11; em=(1.9 if w>0 else 1.4)*s[8]; er,eg,eb=s[9],s[10],s[11]
        else: k=.93+.10*ruido(x*14.+s[12],z*20.+y*11.); r*=k; g*=k; b*=k
    # luz: sol, cielo y resplandor del amanecer (en ejes del mundo)
    wx=nx*s[4]-ny*s[5]; wy=nx*s[5]+ny*s[4]; nl=max(wx*L[0]+wy*L[1]+nz*L[2],0.)*sol; up=.5+.5*nz; oc=.62+.38*_s(0.,.30,z); gl=max(wx*L[0]+wy*L[1],0.)*.55
    if s[6]==0 and y<-.30: w=1.1*s[8]*max(ny,0.)*_s(.62,.02,abs(x+.06))*_s(-.85,-.32,y)*_s(.30,.0,z); em2=w
    else: em2=0.
    a=(em2+L[3]*nl+(L[26]*up+L[12]*gl*.6)*oc); c=(em2*.72+L[4]*nl+(L[27]*up+L[13]*gl*.6)*oc); d=(em2*.40+L[5]*nl+(L[28]*up+L[14]*gl*.6)*oc)
    return r*a+em*er, g*c+em*eg, b*d+em*eb

# ---------- imagen ----------
@nb.njit(parallel=True,fastmath=True)
def imagen(W,Hh,cam,L,Z,M,D,HS,SV,VA,C0,C1,C2,LM,RT,dat,S,P,B,NV,NI,PC,tl0,tl1,TS,SO,off,zmax,out,dep):
    """cam: filas (posición, derecha, arriba, delante, tan(fov/2) vertical); cuatro cámaras por muestra (desenfoque de movimiento): cada bloque de 2x2 píxeles las reparte para que no se vea a rayas."""
    ns=off.shape[0]; asp=W/Hh; ntx=(W+TS-1)//TS
    for py in nb.prange(Hh):
        for px in range(W):
            R=0.;Gn=0.;Bl=0.;dp=0.; ti=(py//TS)*ntx+px//TS; a0=tl0[ti]; a1=tl0[ti+1]
            for q in range(ns):
                c=cam[q*4+(((px&1)*2)^((py&1)*3))]; k=c[12]; sx=(2*(px+off[q,0])/W-1)*k*asp; sy=(1-2*(py+off[q,1])/Hh)*k
                dx=c[9]+c[3]*sx+c[6]*sy; dy=c[10]+c[4]*sx+c[7]*sy; dz=c[11]+c[5]*sx+c[8]*sy; n=1./sqrt(dx*dx+dy*dy+dz*dz); dx*=n; dy*=n; dz*=n
                pix=2*k/Hh; ox,oy,oz=c[0],c[1],c[2]; u0=(ox-X0)/G-.5; v0=(Y1-oy)/G-.5
                t=traza(Z,M,u0,v0,oz,dx/G,-dy/G,dz,.02,900.,0,zmax)
                # LOD de lejos: ya resuelto por los máximos; el sombreado usa reducciones
                sol_t=1e9 if t<0 else t; hm=-1; kp=-1; kb=-1; lx=0.;ly=0.;lz=0.
                for ii in range(a0,a1):
                    m=tl1[ii]; r=corta(S,P,B,NV,NI,m,ox,oy,oz,dx,dy,dz,sol_t)
                    if r[1]>=0: sol_t=r[0]; hm=m; kp=r[1]; kb=r[2]; lx=r[3]; ly=r[4]; lz=r[5]
                if hm>=0:
                    t=sol_t; x=ox+dx*t; y=oy+dy*t; z=oz+dz*t; hor=bil(HS,(x-X0)/G-.5,(Y1-y)/G-.5); sh=_s(-.020,.022,L[19]-hor)
                    if sh>0 and SO>0:                                 # sombra de unos modelos sobre otros
                        for m in range(SO):
                            w=S[m]; ddx=w[0]-x; ddy=w[1]-y
                            if ddx*ddx+ddy*ddy<(w[7]*5)**2:
                                r=corta(S,P,B,NV,NI,m,x+L[0]*.004,y+L[1]*.004,z+.004,L[0],L[1],max(L[2],.05),50.)
                                if r[1]>=0: sh=0.; break
                    cr,cg,cb=pinta_solido(S,P,B,PC,hm,kp,kb,lx,ly,lz,t*pix,L,sh,dx,dy,dz)
                elif t>=0:
                    x=ox+dx*t; y=oy+dy*t; z=oz+dz*t; fp=t*pix; u=(x-X0)/G-.5; v=(Y1-y)/G-.5
                    l=np.log2(max(fp/G,1.)); kk=min(int(l),4); f=min(l-kk,1.); s=1./(1<<kk); gx,gy=bil2(D[kk],(u+.5)*s-.5,(v+.5)*s-.5)
                    if f>.02: s*=.5; g2,g3=bil2(D[kk+1],(u+.5)*s-.5,(v+.5)*s-.5); gx+=(g2-gx)*f; gy+=(g3-gy)*f
                    nz=1./sqrt(1+gx*gx+gy*gy); nx=-gx*nz; ny=-gy*nz; vn=max(-(dx*nx+dy*ny+dz*nz),.06)
                    ar,ag,ab,wa=suelo(C0,C1,C2,x,y,fp/sqrt(max(vn,.22)))
                    if fp<.030:                                        # grano de campo que la foto no alcanza a dar
                        w=_s(.030,.006,fp); e=ruido(x*95.,y*95.)*.5+ruido(x*233.,y*233.)*.5; e=1+(e-.5)*.62*w*(1-wa); ar*=e; ag*=e; ab*=e
                    hor=bil(HS,u,v); sh=_s(-.020,.022,L[19]-hor); sv=bil(SV,u*.5-.25,v*.5-.25); nl=max(nx*L[0]+ny*L[1]+nz*L[2],0.)
                    xa=x-dat[26]; ya=y-dat[27]; dc2=xa*xa+ya*ya
                    if sh>0 and dc2<64. and SO>0:
                        for m in range(SO):
                            w=S[m]; ddx=w[0]-x; ddy=w[1]-y
                            if ddx*ddx+ddy*ddy<(w[7]*5)**2:
                                r=corta(S,P,B,NV,NI,m,x,y,z+.002,L[0],L[1],max(L[2],.05),50.)
                                if r[1]>=0: sh=0.; break
                    if dat[20]>0 and dc2<4.:                           # patio del almacén
                        lxx=xa*dat[21]+ya*dat[22]; lyy=-xa*dat[22]+ya*dat[21]; w=_s(.05,.0,max(abs(lxx)-dat[23],max(lyy-dat[24],-dat[25]-lyy))); e=.23*(.85+.3*ruido(x*60.,y*60.)); ar+=(e*1.04-ar)*w; ag+=(e-ag)*w; ab+=(e*.93-ab)*w; wa*=1-w
                    gl=max(nx*L[0]+ny*L[1],0.); a=.5+.5*nz; sv2=sv*sv
                    cr=ar*(L[3]*nl*sh+(L[26]*a+L[12]*gl*.9)*sv2); cg=ag*(L[4]*nl*sh+(L[27]*a+L[13]*gl*.9)*sv2); cb=ab*(L[5]*nl*sh+(L[28]*a+L[14]*gl*.9)*sv2)
                    if wa>.03:                                         # agua: refleja el cielo
                        w1=(fbm(x*7.+L[20]*.10,y*7.,3)-.5)*.10; w2=(fbm(x*7.+40.,y*7.-L[20]*.08,3)-.5)*.10; rx=dx-2*dz*w1; ry=dy-2*dz*w2; rz=abs(dz)+.02; n=1./sqrt(rx*rx+ry*ry+rz*rz); rx*=n; ry*=n; rz*=n
                        fr=.05+.95*(1-min(abs(dz),1.))**5; r1,r2,r3=cielo(rx,ry,rz,L,False); s=max(rx*L[0]+ry*L[1]+rz*L[2],0.); s=(s**420*9.+s**60*.55)*sh; fr=.25+.75*fr
                        cr+=(r1*fr+L[3]*s*.30+.004-cr)*wa; cg+=(r2*fr+L[4]*s*.30+.008-cg)*wa; cb+=(r3*fr+L[5]*s*.30+.011-cb)*wa
                    # luz de las fincas sobre el campo
                    if -64.<x<64. and -64.<y<64.:
                        a=(x+64)*8-.5; w=(64-y)*8-.5; i=int(max(a,0.)); j=int(max(w,0.)); fa=a-i; fb=w-j
                        if i<LM.shape[1]-1 and j<LM.shape[0]-1 and i>=0 and j>=0:
                            p0=(1-fa)*(1-fb); p1=fa*(1-fb); p2=(1-fa)*fb; p3=fa*fb
                            cr+=(ar+.012)*(LM[j,i,0]*p0+LM[j,i+1,0]*p1+LM[j+1,i,0]*p2+LM[j+1,i+1,0]*p3); cg+=(ag+.012)*(LM[j,i,1]*p0+LM[j,i+1,1]*p1+LM[j+1,i,1]*p2+LM[j+1,i+1,1]*p3); cb+=(ab+.012)*(LM[j,i,2]*p0+LM[j,i+1,2]*p1+LM[j+1,i,2]*p2+LM[j+1,i+1,2]*p3)
                    # ---- datos dibujados sobre el terreno ----
                    # dat: 0 radio dibujado, 1 ángulo inicial, 2 barrido, 3 brillo del círculo, 4 longitud de la línea, 5 ángulo de la línea, 6 brillo de la línea, 7 estela, 8 grosor px, 9 rutas: cabeza, 10 brillo rutas, 11 velo exterior
                    rr=sqrt(dc2); lw=max(fp/sqrt(vn)*dat[8],.012)
                    if dat[11]>0: a=1-dat[11]*_s(49.5,56.,rr); w=(cr+cg+cb)*.333; cr=(w+(cr-w)*(.4+.6*a))*a; cg=(w+(cg-w)*(.4+.6*a))*a; cb=(w+(cb-w)*(.4+.6*a))*a
                    e=0.
                    if dat[3]>0 and abs(rr-50.)<9.:
                        a=(dat[1]-atan2(ya,xa))%(2*pi); w=1. if a<=dat[2] else 0.
                        if w>0: q1=abs(rr-50.); e+=dat[3]*(_s(lw,lw*.35,q1)*1.0+.10*exp(-q1/(lw*2.6))+.05*exp(-q1/1.6))
                    if dat[6]>0:
                        ca=cos(dat[5]); sa=sin(dat[5]); al=xa*ca+ya*sa; q1=abs(-xa*sa+ya*ca)
                        if .9<al<dat[4]: e+=dat[6]*(_s(lw,lw*.35,q1)+.12*exp(-q1/(lw*2.6)))*_s(.9,1.6,al)
                        if rr<50. and dat[7]>0: a=(atan2(ya,xa)-dat[5])%(2*pi); e+=dat[7]*exp(-a/.30)*.10*(.35+.65*rr/50.)
                    if dat[10]>0 and rr<54.:
                        a=(xa+56)*20-.5; w=(56-ya)*20-.5; q1,al=bil2(RT,a,w)
                        if q1<2. and al<dat[9]: hd=exp(-(dat[9]-al)/2.2); e+=dat[10]*(_s(lw*.9,lw*.3,q1)*(.75+1.8*hd)+(.10+.45*hd)*exp(-q1/(lw*2.4)))
                    cr+=e*1.0; cg+=e*.80; cb+=e*.48
                else:
                    t=900.; x=ox+dx*t; y=oy+dy*t; z=oz+dz*t
                    if dz>-.0005:
                        cr,cg,cb=cielo(dx,dy,dz,L,True); w=exp(-max(dz,0.)*38.); h1,h2,h3=bruma(dx,dy,L); cr+=(h1-cr)*w; cg+=(h2-cg)*w; cb+=(h3-cb)*w
                    else: cr,cg,cb=bruma(dx,dy,L)
                # bruma: exponencial con la altura, más niebla en el fondo de los valles
                if t<899.:
                    zz=max(oz+dz*t,0.); hs=L[17]; q1=exp(-zz/hs); q2=exp(-max(oz,0.)/hs); tau=L[16]*(hs*abs(q1-q2)/max(abs(dz),1e-4) if abs(dz)*t>.02*hs else t*q1); T=exp(-tau); bo=_s(0.,16.,min(min(x-X0,X1-x),min(y-Y0,Y1-y)))
                    if hm<0: T*=bo
                    g=max(dx*L[0]+dy*L[1],0.); h1,h2,h3=bruma(dx,dy,L); cr=cr*T+h1*(1-T); cg=cg*T+h2*(1-T); cb=cb*T+h3*(1-T)
                    if L[18]>0 and t<899.:
                        u=(x-X0)/(8*G)-.5; v=(Y1-y)/(8*G)-.5; te=bil(VA,u,v)+.30-zz
                        if te>0:
                            n1=fbm(x*.105+L[20]*.030+5.,y*.21-L[20]*.012,5); n2=(x-dat[26])**2+(y-dat[27])**2; a=te*L[18]*max(n1*3.4-1.45,0.)*(.25+.75*_s(30.,330.,n2))/max(-dz,.12); F=(1-exp(-min(a,1.5)))*bo; sun=.35+.65*_s(-.02,.03,L[19]-bil(HS,(x-X0)/G-.5,(Y1-y)/G-.5))
                            cr+=(L[23]*sun-cr)*F; cg+=(L[24]*sun-cg)*F; cb+=(L[25]*sun-cb)*F
                cr=min(cr,dat[28]); cg=min(cg,dat[28]); cb=min(cb,dat[28]); R+=cr; Gn+=cg; Bl+=cb; dp+=1./t
            out[py,px,0]=R/ns; out[py,px,1]=Gn/ns; out[py,px,2]=Bl/ns; dep[py,px]=ns/dp

@nb.njit(parallel=True,fastmath=True)
def cortina(W,Hh,c,Z,dep,out,R0,alto,brillo,a0,barrido,cr,cg,cb,ax,ay):
    """Velo de luz vertical sobre el círculo de 50 km (cilindro)."""
    asp=W/Hh; k=c[12]
    for py in nb.prange(Hh):
        for px in range(W):
            sx=(2*(px+.5)/W-1)*k*asp; sy=(1-2*(py+.5)/Hh)*k; dx=c[9]+c[3]*sx+c[6]*sy; dy=c[10]+c[4]*sx+c[7]*sy; dz=c[11]+c[5]*sx+c[8]*sy; n=1./sqrt(dx*dx+dy*dy+dz*dz); dx*=n; dy*=n; dz*=n
            A=dx*dx+dy*dy; px0=c[0]-ax; py0=c[1]-ay; Bq=px0*dx+py0*dy; C=px0*px0+py0*py0-R0*R0; D=Bq*Bq-A*C
            if D<=0: continue
            D=sqrt(D); e=0.
            for s in (-1.,1.):
                t=(-Bq+s*D)/A
                if t<=0 or t>dep[py,px]*1.004: continue
                x=c[0]+dx*t; y=c[1]+dy*t; h=c[2]+dz*t-bil(Z,(x-X0)/G-.5,(Y1-y)/G-.5)
                if -.05<h<alto and (a0-atan2(y-ay,x-ax))%(2*pi)<=barrido: q=1-max(h,0.)/alto; e+=q*q*brillo*min(1./max(abs(dx*(x-ax)+dy*(y-ay))/R0,.25),3.)
            out[py,px,0]+=e*cr; out[py,px,1]+=e*cg; out[py,px,2]+=e*cb
