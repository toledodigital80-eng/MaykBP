"""Mosaico de Sentinel-2 (31 mar 2025, sin nubes) en UTM 30N: python mosaico.py salida.npy E0 N0 E1 N1 metros_por_pixel bandas"""
import os, sys, time, numpy as np
if os.path.exists('/root/.ccr/ca-bundle.crt'): os.environ['CURL_CA_BUNDLE']='/root/.ccr/ca-bundle.crt'   # solo en el entorno de Claude
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif', GDAL_HTTP_MULTIRANGE='YES', GDAL_HTTP_MERGE_CONSECUTIVE_RANGES='YES', GDAL_HTTP_MAX_RETRY='4', GDAL_HTTP_RETRY_DELAY='1', VSI_CACHE='TRUE')
import warnings; warnings.filterwarnings("ignore"); import rasterio; from rasterio.enums import Resampling; from rasterio.transform import from_origin; from rasterio.warp import transform_bounds
from concurrent.futures import ThreadPoolExecutor as P
TES='30STJ 30SUJ 30STH 30SUH 30TTK 30TUK 29SQD 29SQC 29TQE 30TTL 30TUL 29TQF'.split()
def url(t,b): return f'/vsicurl/https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/{t[:2]}/{t[2]}/{t[3:]}/2025/3/S2C_{t}_20250331_0_L2A/{b}.tif'
def una(a):
    """Lee solo la ventana necesaria en el nivel reducido adecuado y la reproyecta en memoria."""
    from rasterio.warp import reproject; from rasterio.windows import from_bounds as ventana, Window
    t,b,E0,N0,E1,N1,g=a; W,H=round((E1-E0)/g),round((N1-N0)/g)
    with rasterio.open(url(t,b)) as s:
        l,bo,r,to=transform_bounds(s.crs,'EPSG:32630',*s.bounds,densify_pts=41); x0,x1=max(E0,l-g),min(E1,r+g); y0,y1=max(N0,bo-g),min(N1,to+g)
        if x0>=x1 or y0>=y1: return None
        c0,f0=max(int((x0-E0)//g),0),max(int((N1-y1)//g),0); c1,f1=min(int(np.ceil((x1-E0)/g)),W),min(int(np.ceil((N1-y0)/g)),H)
        q=transform_bounds('EPSG:32630',s.crs,x0,y0,x1,y1,densify_pts=41); m=4*g
        w=ventana(max(q[0]-m,s.bounds.left),max(q[1]-m,s.bounds.bottom),min(q[2]+m,s.bounds.right),min(q[3]+m,s.bounds.top),s.transform).round_offsets().round_lengths()
        k=max(1,2**int(np.floor(np.log2(max(g/s.res[0],1))))); k=min(k,16); h2,w2=max(1,int(np.ceil(w.height/k))),max(1,int(np.ceil(w.width/k)))
        d=s.read(1,window=w,out_shape=(h2,w2)); tr=s.window_transform(w)*rasterio.Affine.scale(w.width/w2,w.height/h2); crs=s.crs
    o=np.zeros((f1-f0,c1-c0),'u2')
    reproject(d,o,src_transform=tr,src_crs=crs,dst_transform=from_origin(E0+c0*g,N1-f0*g,g,g),dst_crs='EPSG:32630',src_nodata=0,dst_nodata=0,resampling=Resampling.average if g>=1.5*k*10 else Resampling.cubic,num_threads=1)
    return c0,f0,o
def mosaico(E0,N0,E1,N1,g,bandas,tes=TES):
    W,H=round((E1-E0)/g),round((N1-N0)/g); o=np.zeros((len(bandas),H,W),'u2')
    with P(16) as x: R=list(x.map(una,[(t,b,E0,N0,E1,N1,g) for b in bandas for t in tes]))
    for i,b in enumerate(bandas):
        for k,t in enumerate(tes):
            r=R[i*len(tes)+k]
            if r is None: continue
            c,f,a=r; z=o[i,f:f+a.shape[0],c:c+a.shape[1]]; m=(z==0)&(a>0); z[m]=a[m]
    return o
if __name__=='__main__':
    t=time.time(); E0,N0,E1,N1,g=map(float,sys.argv[2:7]); o=mosaico(E0,N0,E1,N1,g,sys.argv[7].split(',')); np.save(sys.argv[1],o); print(o.shape,'huecos %.2f%%'%(100*(o[0]==0).mean()),'percentiles',[np.percentile(b[b>0],[1,50,99]).round().tolist() for b in o],'%.0f s'%(time.time()-t))
