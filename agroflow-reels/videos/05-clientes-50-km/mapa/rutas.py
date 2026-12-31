"""Rutas del almacén a las fincas que pidieron precio: camino más cómodo sobre el relieve, evitando cuestas y agua."""
import numpy as np, json, cv2, numba as nb
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
from escena import A, altura
import motor as mo
g=.25; N=448
@nb.njit
def pinta(o,P,R,g,x0,y1):
    """Distancia a la ruta más cercana y kilómetros recorridos hasta ese punto."""
    n=o.shape[0]
    for i in range(P.shape[0]-1):
        ax,ay,al=P[i]; bx,by,bl=P[i+1]
        if bl<=al: continue
        i0=max(int((min(ax,bx)-R-x0)/g),0); i1=min(int((max(ax,bx)+R-x0)/g)+2,n); j0=max(int((y1-max(ay,by)-R)/g),0); j1=min(int((y1-min(ay,by)+R)/g)+2,n); d2=(bx-ax)**2+(by-ay)**2+1e-9
        for j in range(j0,j1):
            y=y1-(j+.5)*g
            for k in range(i0,i1):
                x=x0+(k+.5)*g; t=min(max(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/d2,0.),1.); d=np.sqrt((x-ax-t*(bx-ax))**2+(y-ay-t*(by-ay))**2)
                if d<o[j,k,0]: o[j,k,0]=d; o[j,k,1]=al+(bl-al)*t
def main():
    Z=np.load('datos/Z.npy',mmap_mode='r'); C=np.load('datos/C0.npy',mmap_mode='r')
    c0=int(round((A[0]-56-mo.X0)/mo.G)); f0=int(round((mo.Y1-A[1]-56)/mo.G)); z=cv2.resize(np.asarray(Z[f0:f0+1792,c0:c0+1792]),(N,N),interpolation=cv2.INTER_AREA)
    q=np.asarray(C[int((214-A[1]-56)/.06):int((214-A[1]+56)/.06),int((A[0]-56+126)/.06):int((A[0]+56+126)/.06),3],'f4')/255; ag=cv2.resize(q,(N,N),interpolation=cv2.INTER_AREA)
    r=np.random.default_rng(3); ru=cv2.GaussianBlur(r.normal(0,1,(N,N)).astype('f4'),(0,0),5); ru/=ru.std(); pen=1+ag*14+np.clip(ru,-1.2,2)*.22
    idx=np.arange(N*N).reshape(N,N); I=[];J=[];V=[]
    for dy,dx in ((0,1),(1,0),(1,1),(1,-1)):
        a=(slice(0,N-dy),slice(max(0,-dx),N-max(0,dx))); b=(slice(dy,N),slice(max(0,dx),N-max(0,-dx))); l=g*np.hypot(dx,dy); s=np.abs(z[a]-z[b])/l; w=l*(1+(s*9)**1.6)*(pen[a]+pen[b])/2; I+= [idx[a].ravel(),idx[b].ravel()]; J+=[idx[b].ravel(),idx[a].ravel()]; V+=[w.ravel()]*2
    m=coo_matrix((np.concatenate(V),(np.concatenate(I),np.concatenate(J))),shape=(N*N,)*2).tocsr(); _,pr=dijkstra(m,indices=idx[N//2,N//2],return_predecessors=True)
    F=json.load(open('fincas.json')); o=np.full((2240,2240,2),99,'f4'); R=[]
    for f in F:
        if f['c']!='fria': continue
        j,i=int((56-(f['y']-A[1]))/g),int((f['x']-A[0]+56)/g); n=idx[j,i]; p=[]
        while n>=0: p.append((-56+(n%N+.5)*g,56-(n//N+.5)*g)); n=pr[n]
        p=np.array(p[::-1]); p[0]=(0,0); p=np.vstack([p,[(f['x']-A[0],f['y']-A[1])]])
        k=cv2.GaussianBlur(np.pad(p,((8,8),(0,0)),'edge').astype('f8'),(1,17),0,sigmaY=2.6)[8:-8]; k[0]=p[0]; k[-1]=p[-1]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(k,axis=0).T))]; R.append(np.c_[k,l]); 
    for k in sorted(R,key=lambda a:a[-1,2]): pinta(o,k,2.2,.05,-56.,56.)
    np.save('datos/RT.npy',o); json.dump([[[round(float(v),3) for v in q] for q in k[::3].tolist()+[k[-1].tolist()]] for k in R],open('rutas.json','w'),separators=(',',':')); print('rutas',[round(float(k[-1,2]),1) for k in R])
main()
