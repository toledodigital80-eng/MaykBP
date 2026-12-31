"""Dónde cae en pantalla, fotograma a fotograma, lo que siguen los rótulos. Escribe ../proyecto/posiciones.json. Uso: ve/bin/python posiciones.py"""
from guion import *; from guion import _inv
def main():
    m=mundo(); W,H=1080,1920; g=m.giro; N=int(round(T['dur']*FPS)); loc=lambda x,y,z:(A[0]+1.75*(x*cos(g)-y*sin(g)),A[1]+1.75*(x*sin(g)+y*cos(g)),m.za+1.75*z)
    def px(p,a,b):
        o=[]
        for f in range(max(int(a*FPS),0),min(int(b*FPS)+2,N)): u,v,z=proyecta(camara(cam(f/FPS)),W,H,p); o.append([round(float(u),1),round(float(v),1)])
        return dict(f0=max(int(a*FPS),0),p=o)
    r=np.radians(T['angulo']); x,y=A[0]+50*cos(r),A[1]+50*sin(r)
    o=dict(fps=FPS,techo=px(loc(-.21,.01,.341),T['rotulo_almacen'][0]-.2,T['rotulo_almacen'][1]+.5),km=px((x,y,altura(m.Z,x,y)+.05),T['rotulo_50'][0],T['rotulo_50'][1]+.6),
        salen=[px(m.pos[i],T['vuelan'][0]-.1,T['vuelan'][1]+.6) for i in SALEN],vuelven={str(SALEN.index(i)):px(m.pos[i],T['vuelven'][0],T['vuelven'][1]+1.) for i in VUELVE},almacen=px(m.pos[-1],T['vuelven'][0],T['cierre']))
    os.makedirs(AQ+'../proyecto',exist_ok=True); json.dump(o,open(AQ+'../proyecto/posiciones.json','w'),separators=(',',':'))
    # cuándo se enciende, se enfría o aparece cada finca, y a qué lado de la pantalla: para los sonidos (mismas cuentas que en guion.estado)
    et,ef,ea,el=T['compran'],T['enfrian'],T['aros'],T['llegan']; suc=[]; i1=i2=0; c,d=T['giro']; th=np.radians(T['angulo'])
    def anota(tipo,t,i): u,v,z=proyecta(camara(cam(t)),W,H,m.pos[i]); suc.append(dict(tipo=tipo,t=round(float(t),3),x=round(float(u/W),3),ve=bool(z>0 and 0<u<W and 0<v<H),finca=i))
    for i,f in enumerate(FINCAS):
        anota('ola',T['ola'][0]+(T['ola'][1]-T['ola'][0])*(m.dist[i]/48.),i)
        anota('pasa',c+(d-c)*_inv(((th-m.ang[i])%(2*np.pi))/(2*np.pi)),i)
        if f['c']=='compra': anota('compra',et[0]+(et[1]-et[0])*i1/7,i); i1+=1
        elif f['c']=='fria': e=ef[0]+(ef[1]-ef[0])*min(i2/9.,1.2); i2+=1; anota('fria',e,i); anota('frio',e+sum(T['frio'])/2,i); anota('llega',min(el[0]+(el[1]-el[0])*(m.dist[i]/42.),VUELVE.get(i,99.)),i)
        else: anota('aro',ea[0]+(ea[1]-ea[0])*(m.dist[i]/48.)+.12*np.sin(i*2.4),i)
    json.dump(dict(fincas=sorted(suc,key=lambda k:k['t']),salen=[[round(s['p'][3][0]/W,3),round(s['p'][3][1]/H,3)] for s in o['salen']]),open(AQ+'../sucesos.json','w'),separators=(',',':'))
    q=lambda k,t: o[k]['p'][int(t*FPS)-o[k]['f0']]; print('techo',[q('techo',t) for t in (.2,.6,.95,1.2,1.5)],'\nkm',[q('km',t) for t in (2.4,2.6,3,3.6,4,4.4)],'\nsalen',[s['p'][3] for s in o['salen']],'\nvuelven',{k:[v['p'][0],v['p'][20],v['p'][-1]] for k,v in o['vuelven'].items()})
if __name__=='__main__': main()
