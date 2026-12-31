"""Descarga los niveles del mapa. Mundo en km: x hacia la derecha (el este real queda EN ESPEJO, a la izquierda), y hacia el norte; origen = almacén.
python niveles.py 0|1|2 z      relieve (AWS Terrain Tiles)
python niveles.py 0|1|2 foto   bandas B04,B03,B02,B08 de Sentinel-2 (31 mar 2025)"""
import sys, time, numpy as np
from mosaico import mosaico; from relieve import relieve
EC,NC=252000,4322000
NIV={0:dict(x=(-126,108),y=(-124,214),g=60,zg=240,z=10), 1:dict(x=(-64,64),y=(-64,64),g=20,zg=62.5,z=12), 2:dict(x=(-20,20),y=(-8,54),g=10,zg=31.25,z=12)}
def caja(n): d=NIV[n]; return EC-d['x'][1]*1000,NC+d['y'][0]*1000,EC-d['x'][0]*1000,NC+d['y'][1]*1000
if __name__=='__main__':
    n=int(sys.argv[1]); t=time.time(); d=NIV[n]; q=caja(n)
    if sys.argv[2]=='foto': o=mosaico(*q,d['g'],['B04','B03','B02','B08']); np.save(f'datos/f{n}_B04B03B02B08.npy',o[:,:,::-1]); print(n,o.shape,'huecos %.2f%%'%(100*(o[0]==0).mean()),'%.0f s'%(time.time()-t))
    else: o,k=relieve(*q,d['zg'],d['z']); np.save(f'datos/z{n}.npy',o[:,::-1]); print('relieve',n,o.shape,k,'teselas',o.min().round(),o.max().round(),'%.0f s'%(time.time()-t))
