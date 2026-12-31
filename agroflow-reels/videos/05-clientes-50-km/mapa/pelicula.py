"""Genera los fotogramas del mapa del vídeo 5. Uso: ve/bin/python pelicula.py <carpeta> <escala> <muestras> [desde] [hasta] [paso]  (fotogramas, a 30 por segundo)
Salta los que ya existen, así que se puede cortar y seguir. En png si la escala es 1; en jpg para los borradores."""
import sys, os, time
from guion import *
def main():
    dst,esc,ns=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); N=int(round(T['dur']*FPS)); a,b,p=(int(v) for v in (sys.argv[4:7]+['0',str(N),'1'][len(sys.argv)-4:])); os.makedirs(dst,exist_ok=True); mundo()
    ext='png' if esc==1 else 'jpg'; op=[cv2.IMWRITE_PNG_COMPRESSION,1] if esc==1 else [cv2.IMWRITE_JPEG_QUALITY,95]; W,H=int(round(1080*esc/2))*2,int(round(1920*esc/2))*2; q=time.time(); h=0
    for f in range(a,min(b,N),p):
        d=f'{dst}/{f:04d}.{ext}'
        if os.path.exists(d): continue
        im,_=cuadro(estado(f/FPS),W,H,ns); t=f'{dst}/.{f:04d}.{ext}'; cv2.imwrite(t,(im*255+.5).astype('u1')[...,::-1],op); os.replace(t,d); h+=1      # se escribe aparte y se renombra: nunca queda uno a medias
        if h%30==0: print(f,'%.2f s por fotograma'%((time.time()-q)/h),flush=True)
    print('listo',h,'fotogramas en %.0f s'%(time.time()-q),flush=True)
if __name__=='__main__': main()
