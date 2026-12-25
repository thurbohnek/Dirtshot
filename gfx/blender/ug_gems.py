# gems made to be seen at 25-40 px: strong facets, bright core, thin dark edge, coloured halo   python3 ug_gems.py
import gems as GE
from gems import *
def gm(col,em,es=.22):
    g=N('gem'); n=g.n('NewGeometry',1); d=g.n('VectorMath',1,_p=dict(operation='DOT_PRODUCT'),i0=n,i1=(-.42,-.62,.66)); t=g.ramp(d,-.05,1.); c=g.mix(t,tuple(v*.30 for v in lin(col)),lin(col)); g.bs(Base_Color=c,Roughness=.08,IOR=1.8,Coat_Weight=.9,Emission_Color=lin(em),Emission_Strength=g.ma('ADD',es*.35,g.ma('MULTIPLY',g.ma('POWER',t,2.5),es*1.5))); return g.m
GE.gm=gm
def go(i,f):
    s=bl.reset(40); s.cycles.max_bounces=6; studio(up=(1.1,1.1,1.15),mid=(.16,.16,.2),low=(.30,.30,.36)); f(); bl.ortho(2.5); bl.sun((D(50),0,D(-35)),5.,.05); bl.sun((D(80),0,D(60)),.8,.2)
    p=f'/tmp/ug/g{i}.png'; bl.render(p,256,256); im=grade(Image.open(p).resize((128,128),Image.LANCZOS),1.3,1.3,80,1.15); a=np.asarray(im).astype(float); al=im.getchannel('A'); A=a[...,3:]/255; c=np.array(GL[i])*255.
    ed=np.asarray(al.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.9))).astype(float)[...,None]/255; gl=np.asarray(al.filter(ImageFilter.GaussianBlur(7))).astype(float)[...,None]/255*.85; T=ed*.9+(1-ed*.9)*gl; tc=(c*.16*ed*.9+c*(1-ed*.9)*gl)/np.maximum(T,1e-4)
    O=A+T*(1-A); out=(a[...,:3]*A+tc*T*(1-A))/np.maximum(O,1e-4); Image.fromarray(np.clip(np.dstack([out,O*255]),0,255).astype(np.uint8),'RGBA').save(OUT+f'gem_{i}.png')
if __name__=='__main__':
    for i,f in enumerate((g0,g1,g2,g3)): go(i,f); print('OK gem',i,flush=True)
