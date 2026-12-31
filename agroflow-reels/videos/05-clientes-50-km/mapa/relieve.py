"""Relieve (AWS Terrain Tiles, formato terrarium) en UTM 30N: python relieve.py salida.npy E0 N0 E1 N1 metros zoom"""
import sys, io, time, numpy as np, urllib.request as u
from concurrent.futures import ThreadPoolExecutor as P
from PIL import Image; from rasterio.warp import transform; from scipy.ndimage import map_coordinates
def tesela(a):
    z,x,y=a
    for _ in range(4):
        try: i=np.asarray(Image.open(io.BytesIO(u.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png',timeout=25).read())).convert('RGB'),'f4'); return a,i[...,0]*256+i[...,1]+i[...,2]/256-32768
        except Exception as e: err=e
    raise err
def relieve(E0,N0,E1,N1,g,z):
    W,H=round((E1-E0)/g),round((N1-N0)/g); n=33; ee=np.linspace(E0+g/2,E1-g/2,n); nn=np.linspace(N1-g/2,N0+g/2,n); X,Y=np.meshgrid(ee,nn)
    lo,la=transform('EPSG:32630','EPSG:4326',X.ravel(),Y.ravel()); lo,la=np.array(lo),np.radians(np.array(la)); px=((lo+180)/360*2**z*256).reshape(n,n); py=((1-np.arcsinh(np.tan(la))/np.pi)/2*2**z*256).reshape(n,n)
    x0,x1,y0,y1=int(px.min()//256),int(px.max()//256),int(py.min()//256),int(py.max()//256); T=[(z,x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]
    m=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),'f4')
    with P(24) as p:
        for (_,x,y),i in p.map(tesela,T): m[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=i
    c=np.linspace(0,n-1,W); f=np.linspace(0,n-1,H); o=np.empty((H,W),'f4')
    for a in range(0,H,256):
        F,C=np.meshgrid(f[a:a+256],c,indexing='ij'); gx=map_coordinates(px,[F,C],order=3,mode='nearest'); gy=map_coordinates(py,[F,C],order=3,mode='nearest'); o[a:a+256]=map_coordinates(m,[gy-y0*256-.5,gx-x0*256-.5],order=1,mode='nearest')
    return o,len(T)
if __name__=='__main__':
    t=time.time(); a=[float(v) for v in sys.argv[2:7]]; o,n=relieve(*a,int(sys.argv[7])); np.save(sys.argv[1],o); print(o.shape,'teselas',n,'altura',o.min().round(),np.median(o).round(),o.max().round(),'%.0f s'%(time.time()-t))
