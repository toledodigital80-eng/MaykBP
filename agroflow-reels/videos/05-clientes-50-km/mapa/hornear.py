"""Prepara lo que usa el motor: relieve único de 62,5 m, color del suelo por niveles, agua, horizonte del sol y cielo visible.
python hornear.py altura | color N | luz"""
import sys, time, numpy as np, cv2, numba as nb
EXA=3.0; G=.0625; X0,X1,Y0,Y1=-126.,108.,-124.,214.; W,H=int((X1-X0)/G),int((Y1-Y0)/G)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def altura():
    z0=np.load('datos/z0.npy'); z1=np.load('datos/z1.npy'); g0=.24
    # nivel ancho, remuestreado
    cx=((np.arange(W)+.5)*G/g0-.5).astype('f4'); cy=((np.arange(H)+.5)*G/g0-.5).astype('f4'); mx,my=np.meshgrid(cx,cy)
    z=cv2.remap(z0,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    # nivel fino en ±64 km, fundido en 4 km
    c=int((-64-X0)/G); f=int((Y1-64)/G); n=z1.shape[0]; e=(np.arange(n)+.5)*G; b=np.minimum(e,e[::-1]); b=sm(0,4,b).astype('f4'); w=np.minimum.outer(b,b)
    z[f:f+n,c:c+n]=z[f:f+n,c:c+n]*(1-w)+z1*w
    # quita los escalones de un metro en los llanos sin tocar las sierras
    s=cv2.GaussianBlur(z,(0,0),2.2); gy,gx=np.gradient(cv2.GaussianBlur(z,(0,0),3),G*1000); p=np.hypot(gx,gy); k=1-sm(.015,.07,p); z=(z*(1-k)+s*k)
    z=(z/1000*EXA).astype('f4'); np.save('datos/Z.npy',z); print('altura',z.shape,z.min(),z.max())
def color(n):
    b=np.load(f'datos/f{n}_B04B03B02B08.npy',mmap_mode='r'); h,w=b.shape[1:]; o=np.empty((h,w,4),'u1')
    for a in range(0,h,512):
        r,g,z,i=[np.asarray(x[a:a+512],'f4')/1e4 for x in b]; hu=r==0
        nd=(i-r)/(i+r+1e-4); v=sm(.2,.75,nd); wi=(g-i)/(g+i+1e-4); agua=sm(.02,.30,wi)*(1-sm(.06,.14,i))
        R=r*(1-.10*v)+i*.040*v; Gr=g*(1-.08*v)+i*.052*v; B=z*(1-.16*v)
        c=np.stack([R,Gr,B],-1); l=c@np.array([.3,.55,.15],'f4'); c=np.clip(l[...,None]+(c-l[...,None])*1.10,0,None)*2.10*np.array([1.05,1.0,.94],'f4')
        c=c/(1+np.clip(c-.45,0,None)*1.1)                                        # nieve y tejados, sin quemar
        o[a:a+512,:,:3]=np.sqrt(np.clip(c/.9,0,1))*255; o[a:a+512,:,3]=agua*255; o[a:a+512][hu]=0
    if n==0:                                                                      # fuera de la foto: se refleja lo que hay al lado
        for f in range(h):
            v=np.nonzero(o[f,:,:3].any(1))[0]; k=v[-1]-3
            if k<w-1: m=w-1-k; q=np.arange(1,m+1); o[f,k+1:]=o[f,k-np.minimum(q,k)]
    np.save(f'datos/C{n}.npy',o); print('color',n,o.shape,np.percentile(o[...,:3].reshape(-1,3)[::97],[5,50,95],axis=0).round().tolist(),'agua %.2f%%'%(100*(o[...,3]>128).mean()))
@nb.njit(parallel=True,fastmath=True)
def horizonte(Z,dx,dy,g,paso0,crece,tmax):
    """Tangente del ángulo del horizonte en la dirección (dx,dy) para cada celda."""
    h,w=Z.shape; o=np.zeros((h,w),np.float32)
    for f in nb.prange(h):
        for c in range(w):
            z=Z[f,c]; m=-1.; t=paso0
            while t<tmax:
                x=c+dx*t/g; y=f-dy*t/g
                if x<0 or y<0 or x>=w-1 or y>=h-1: break
                i=int(x); j=int(y); a=x-i; b=y-j; q=(Z[j,i]*(1-a)+Z[j,i+1]*a)*(1-b)+(Z[j+1,i]*(1-a)+Z[j+1,i+1]*a)*b; s=(q-z)/t
                if s>m: m=s
                t=t*crece+g*.6
            o[f,c]=m
    return o
def luz(az):
    Z=np.load('datos/Z.npy'); t=time.time(); a=np.radians(az); s=np.maximum(horizonte(Z,np.cos(a),np.sin(a),G,G*1.2,1.045,70.),-.2); np.save('datos/HS.npy',cv2.GaussianBlur(s,(0,0),.7).astype('f4')); print('horizonte del sol %.0f s'%(time.time()-t),np.percentile(s[::9,::9],[5,50,95,99]).round(3))
    q=cv2.resize(Z,(W//2,H//2),interpolation=cv2.INTER_AREA); v=np.zeros_like(q); n=12
    for k in range(n): a=2*np.pi*(k+.5)/n; m=np.maximum(horizonte(q,np.cos(a),np.sin(a),2*G,2*G,1.28,16.),0); v+=1/(1+m*m)          # cos² del horizonte
    v/=n; np.save('datos/SVF.npy',v.astype('f4')); print('cielo visible %.0f s'%(time.time()-t),np.percentile(v[::5,::5],[1,20,50,99]).round(3))
    # techo de la niebla: fondo de valle suavizado
    p=cv2.resize(Z,(W//8,H//8),interpolation=cv2.INTER_AREA); m=cv2.erode(p,np.ones((13,13))); m=cv2.GaussianBlur(m,(0,0),7); np.save('datos/VALLE.npy',m.astype('f4')); print('fin %.0f s'%(time.time()-t))
if __name__=='__main__':
    q=sys.argv[1]
    if q=='altura': altura()
    elif q=='color': color(int(sys.argv[2]))
    else: luz(float(sys.argv[2]))
