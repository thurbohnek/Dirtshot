# soft underground pictures made with numpy: water, gas, puff, lava, rock rims, glows, glint   GFXOUT=... python3 ug_flat.py
import numpy as np,os
from PIL import Image
from scipy.ndimage import gaussian_filter as G,distance_transform_edt
OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; os.makedirs(OUT,exist_ok=True)
def fbm(h,w,seed,b=2.,wrap=True,sx=1.,sy=1.):
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((h,w))); ky=np.fft.fftfreq(h)[:,None]*h*sy; kx=np.fft.rfftfreq(w)[None]*w*sx; k=np.hypot(ky,kx); k[0,0]=1e9; k=np.maximum(k,2.); a=np.fft.irfft2(f*k**(-b/2-.5),s=(h,w)); a-=a.mean(); return a/a.std()
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def col(h): return np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def ramp(t,*st):
    p=[s[0] for s in st]; c=np.array([col(s[1]) for s in st]); return np.stack([np.interp(t,p,c[:,i]) for i in range(3)],-1)
def save(n,c,a=None):
    c=np.clip(c,0,255); a=np.full(c.shape[:2],1.) if a is None else np.clip(a,0,1); Image.fromarray(np.dstack([c,a*255]).round().astype(np.uint8),'RGBA').save(OUT+n+'.png')
def voro(h,w,n,seed,asp=1.):
    r=np.random.default_rng(seed); p=np.stack([r.random(n)*w,r.random(n)*h],-1); Y,X=np.mgrid[0:h,0:w]; X=X+6*fbm(h,w,seed+1,2.4); Y=Y+6*fbm(h,w,seed+2,2.4); d=[]
    for x,y in p:
        dx=np.abs(X-x)%w; dx=np.minimum(dx,w-dx); dy=np.abs(Y-y)%h; dy=np.minimum(dy,h-dy); d.append(np.hypot(dx,dy*asp))
    d=np.array(d); i=np.argsort(d,0); s=np.take_along_axis(d,i[:3],0); return s[0],s[1],i[0]
def water():
    h,w=176,288; y=np.linspace(0,1,h)[:,None]*np.ones(w); x=np.linspace(-1,1,w)[None]*np.ones((h,1))
    c=ramp(y+.05*fbm(h,w,1,2.6),(0,'#5fd3e6'),(.10,'#2ba6cf'),(.45,'#0f6aa6'),(1,'#06294f'))
    a,b,_=voro(h,w,46,4,1.5); ca=np.exp(-((b-a)/3.2)); ca=G(ca,1.7)*1.3*ss(y,.95,.05); c+=ca[...,None]*np.array([80,140,145])*.42
    X=(x*w/2+y*h*.45); sh=np.zeros_like(x)
    for p,q,k in((-90,16,.8),(-30,26,1.),(35,14,.7),(80,22,.8)): sh+=k*np.exp(-((X-p)/q)**2)
    c+=(sh*ss(y,.9,0)*.33)[...,None]*np.array([110,190,200]); c*=(1-.45*np.abs(x)**3*ss(y,0,.4))[...,None]
    r=np.random.default_rng(3); o=np.zeros((h,w)); 
    for _ in range(26): o[r.integers(20,h-8),r.integers(20,w-20)]=r.uniform(20,60)
    c+=G(o,1.1)[...,None]*8; save('ug_water',c)
    # surface seen a little from above: a bright thin lens
    h,w=20,288; Y=(np.arange(h)[:,None]-9)/9.; X=np.linspace(-1,1,w)[None]; q=1-X**2*.9-Y**2; f=fbm(h,w,8,1.6,sx=.5,sy=1.); t=.5+.5*Y; c=ramp(np.clip(t+f*.13,0,1)*np.ones((1,w)),(0,'#dff9ff'),(.35,'#8fdfee'),(1,'#2f9fc6')); save('ug_watertop',c,ss(np.broadcast_to(q,(h,w)),0,.35)*.95)
def gas():
    h,w=176,288; f=fbm(h,w,21,3.7,sx=1.2); g=fbm(h,w,22,3.4); X=np.roll(f,9,1)*.55+g*.45; y=np.linspace(0,1,h)[:,None]*np.ones(w); t=.40+.13*X+.14*(1-y); L=G(X,3)-np.roll(np.roll(G(X,3),7,0),7,1)
    c=ramp(np.clip(t,0,1),(0,'#1e1a0c'),(.3,'#4f4a1e'),(.6,'#a89a3e'),(1,'#f0e08a')); c*=(1+.55*np.clip(L,-1,1))[...,None]; save('ug_gas',c)
    n=96; Y,X=np.mgrid[0:n,0:n]/(n-1)*2-1
    for i in range(2):
        f=fbm(n,n,31+i,3.6); r=np.hypot(X,Y)+.13*f; a=ss(r,.88,.15)*(.75+.2*f); l=G(f,2); l=l-np.roll(np.roll(l,4,0),4,1); c=ramp(np.clip(.62+.5*l-.18*Y,0,1),(0,'#8a8448'),(.5,'#cfc584'),(1,'#fbf5cf')); save(f'ug_puff{i}',c,a)
def lava():
    h,w=256,512; a,b,i=voro(h,w,70,7,2.); r=np.random.default_rng(5); lv=r.random(70)[i]; e=b-a; f=fbm(h,w,41,1.9); y=np.linspace(0,1,h)[:,None]*np.ones(w)
    crust=ss(e+f*2.2,5.,15.)*ss(lv+.10*f,.30,.45); hot=np.clip(.80-.30*y+.10*fbm(h,w,42,2.6)-.012*e,0,1)
    c=ramp(hot,(0,'#8e1604'),(.3,'#d93a06'),(.55,'#ff7a12'),(.78,'#ffbe3c'),(1,'#fff2a8')); s=G(f,.8); s=s-np.roll(np.roll(s,2,0),2,1); k=ramp(np.clip(.4+.5*s+.12*f,0,1),(0,'#1c0b08'),(.5,'#48201a'),(1,'#8a4a38'))
    c=c*(1-crust[...,None]*.9)+k*crust[...,None]*.9; gl=G(1-crust,7,mode='wrap'); c+=(crust*gl)[...,None]*np.array([150,42,4]); top=np.exp(-np.arange(h)/7.)[:,None]; c=c*(1-top[...,None])+top[...,None]*np.array([255,232,140]); save('ug_lava',c)
    h=24; Y=(np.arange(h)[:,None]-10)/10.; f=fbm(h,w,44,1.8,sx=.35); a=np.exp(-(np.abs(Y)/.42)**1.6)*np.clip(.9+.12*f,0,1); save('ug_lavatop',ramp(np.clip(.55+.25*f-.25*np.abs(Y),0,1),(0,'#ff7a18'),(.5,'#ffd050'),(1,'#fffbe0')),a)
def rim():
    # edge of a hollow cut through rock. rows: ground side (0) -> hollow (h). two lights: f = floor (light falls on the edge), c = ceiling
    h,w=56,512; a,b,i=voro(128,w,64,11,1.); a,b,i=a[30:30+h],b[30:30+h],i[30:30+h]; r=np.random.default_rng(6); f=fbm(128,w,51,1.9)[30:30+h]; Y=np.arange(h)[:,None]*np.ones(w)
    j=r.uniform(-5,5,64)[i]; edge=41+j+2.2*f; al=ss(edge-Y,-1.2,1.2); hh=np.minimum(np.sqrt(np.clip(edge-Y,0,None))*3.4,11)+np.clip(b-a,0,9)*.75+r.uniform(-2,2,64)[i]+f*1.0
    hh=G(hh,.8,mode=('nearest','wrap')); gx=(np.roll(hh,-1,1)-np.roll(hh,1,1))/2; gy=np.gradient(hh,axis=0); n=np.sqrt(gx**2+gy**2+1.4); fade=ss(Y+3*f,3,24)
    for k,ly,amb in(('f',1.,.34),('c',-1.,.20)):
        L=np.clip((-gx*(-.45*(1 if ly>0 else -1))-gy*(ly*.72)*1.+1.18*.62)/n,0,2); s=amb+L*.62; s*=.55+.45*ss(b-a,0,4)
        if k=='c': s*=1-.45*ss(Y,18,44)
        else: s+=.16*ss(Y,28,40)
        s=.40+(s-.40)*ss(Y+3*f,10,36)
        save('ug_rim_'+k,np.repeat((s*165)[...,None],3,-1),al*fade)
def glows():
    n=64; Y,X=np.mgrid[0:n,0:n]/(n-1)*2-1; r=np.hypot(X,Y); g=np.clip(1-r,0,1)**2.1; save('ug_glow',np.full((n,n,3),255.),g)
    s=np.exp(-(np.abs(X)*np.abs(Y))*170)*np.clip(1-r,0,1)**1.7+np.exp(-(r/.13)**2); save('ug_glint',np.full((n,n,3),255.),s)
def bubble():
    n=64; Y,X=np.mgrid[0:n,0:n]/(n-1)*2-1; r=np.hypot(X,Y); z=np.sqrt(np.clip(1-r*r,0,1)); f=fbm(n,n,71,2.6); l=np.clip(.30+.55*(-.45*X-.6*Y+.5*z)+.05*f,0,1); c=ramp(l,(0,'#7a1403'),(.35,'#e2480a'),(.65,'#ff9a20'),(1,'#fff0a8')); rim=ss(r,.72,.98); c=c*(1-.45*rim[...,None])+rim[...,None]*np.array([255,120,20])*.45; h=np.exp(-(((X+.36)/.17)**2+((Y+.46)/.10)**2)); c+=h[...,None]*np.array([200,220,180]); save('ug_bubble',c,ss(r,1.,.95))
def wood():
    h,w=28,160; f=fbm(h,w,61,2.2,sx=6.,sy=.8); g=fbm(h,w,62,2.); Y=np.linspace(-1,1,h)[:,None]*np.ones(w); t=.5+.20*f+.05*g; c=ramp(np.clip(t,0,1),(0,'#3a2110'),(.45,'#7d5230'),(.75,'#a97845'),(1,'#c99c66')); c*=(1.05-.35*Y-.55*np.abs(Y)**5)[...,None]; c*=(1-.6*np.exp(-((f+.9)/.16)**2)*(g>0))[...,None]
    a=ss(1-np.abs(Y)-.03*np.abs(g),0,.08); save('ug_wood',c,a)
if __name__=='__main__': water(); gas(); lava(); rim(); glows(); wood(); bubble()
