"""Reparte las fincas inventadas dentro del círculo: lejos del agua, de las cuestas y de los pueblos."""
import numpy as np, cv2, json
from escena import altura; import motor as mo
A=(3.4,7.0)
def candidatas(sep=4.2,semilla=5):
    Z=np.load('datos/Z.npy',mmap_mode='r'); C=np.load('datos/C1.npy',mmap_mode='r'); r=np.random.default_rng(semilla); q=[]
    for _ in range(9000):
        a=r.uniform(0,2*np.pi); d=48*np.sqrt(r.uniform(.004,.985)); x,y=A[0]+d*np.cos(a),A[1]+d*np.sin(a)
        if d<3.6 or any((x-u)**2+(y-v)**2<sep**2 for u,v in q): continue
        c=np.asarray(C[int((64-y-.6)/.02):int((64-y+.6)/.02),int((x+64-.6)/.02):int((x+64+.6)/.02)],'f4')
        if c.size==0 or c[...,3].max()>90: continue
        l=(c[...,:3]/255)**2; s=l.max(-1).mean()
        if (l.mean(-1)>.42).mean()>.05 or l.mean(-1).std()>.10: continue
        h=[altura(Z,x+u,y+v) for u,v in ((0,0),(.5,0),(-.5,0),(0,.5),(0,-.5))]
        if max(h)-min(h)>.16: continue
        q.append((round(x,2),round(y,2)))
    return q
if __name__=='__main__':
    q=candidatas(); print(len(q)); json.dump(q,open('/tmp/claude-0/s/627493298330/scratchpad/v5/cand.json','w'))
    c=np.load('datos/C0.npy',mmap_mode='r'); x0,x1,y0,y1=-52,60,-48,64; i=((np.asarray(c[int((214-y1)/.06):int((214-y0)/.06),int((x0+126)/.06):int((x1+126)/.06),:3])/255.)**2*2.0).clip(0,1)**(1/2.2)*255; i=i.astype('u1')[...,::-1].copy(); k=1/.06
    f=lambda x,y:(int((x-x0)*k),int((y1-y)*k)); cv2.circle(i,f(*A),int(50*k),(255,255,255),2,16); cv2.circle(i,f(*A),9,(0,0,255),-1,16)
    for n,(x,y) in enumerate(q): cv2.circle(i,f(x,y),5,(0,220,255),-1,16); cv2.putText(i,str(n),(f(x,y)[0]+6,f(x,y)[1]+5),0,.62,(0,0,0),4,16); cv2.putText(i,str(n),(f(x,y)[0]+6,f(x,y)[1]+5),0,.62,(255,255,255),1,16)
    cv2.imwrite('/tmp/claude-0/s/627493298330/scratchpad/v5/cand.jpg',i,[1,88]); print(i.shape)
def definitivas():
    """Elige: 8 que compran, 16 que se enfriaron y el resto desconocidas, bien repartidas."""
    q=json.load(open('/tmp/claude-0/s/627493298330/scratchpad/v5/cand.json')); Z=np.load('datos/Z.npy',mmap_mode='r')
    compra=[217,1,160,199,185,40,47,69]; fria=[240,84,176,211,51,195,97,168,132,75,66,151,94,241,13,130]; o=[(i,'compra') for i in compra]+[(i,'fria') for i in fria]; r=np.random.default_rng(11)
    for i in r.permutation(len(q)):
        if all((q[i][0]-q[j][0])**2+(q[i][1]-q[j][1])**2>(5.6 if c=='nada' else 4.4)**2 for j,c in o): o.append((int(i),'nada'))
    F=[dict(x=q[i][0],y=q[i][1],z=round(altura(Z,*q[i]),3),c=c,e=round(float(r.uniform(.82,1.08)),2),a=round(float(r.uniform(-.7,.7)),2),s=int(r.integers(1,99))) for i,c in o]
    json.dump(F,open('fincas.json','w'),separators=(',',':')); print(len(F),{c:sum(f['c']==c for f in F) for c in ('compra','fria','nada')})
if __name__=='__main__': definitivas()
