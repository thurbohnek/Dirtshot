"""clouds (small volume ray-marcher in numpy: density field, self shadow, scattering) and sky"""
import numpy as np, math
from PIL import Image
from scipy.ndimage import zoom,gaussian_filter
import os; OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; os.makedirs(OUT,exist_ok=True)
def n3(r,sh,lo,beta):
    k=[np.fft.fftfreq(s,1/s)*(max(sh)/s) for s in sh[:2]]+[np.fft.rfftfreq(sh[2],1/sh[2])*(max(sh)/sh[2])]; f=np.sqrt(k[0][:,None,None]**2+k[1][None,:,None]**2+k[2][None,None,:]**2); f[0,0,0]=1; A=np.where(f>=lo,f**-beta,0); h=np.fft.irfftn(np.fft.rfftn(r.standard_normal(sh).astype(np.float32))*A,s=sh); return (h/h.std()).astype(np.float32)
def cloud(i,seed,blobs):
    H,Wd,Dp=128,256,96; r=np.random.default_rng(seed); z,x,y=np.meshgrid(np.arange(H)[::-1]/H,np.arange(Wd)/H,(np.arange(Dp)-Dp/2)/H,indexing='ij'); d=np.full((H,Wd,Dp),-9.,np.float32)
    for cx,cz,R in blobs:
        d=np.maximum(d,(1-np.sqrt((x-cx)**2+(1.15*(z-cz))**2+y**2)/R).astype(np.float32))
        for _ in range(9):
            a,b=r.uniform(-.2,math.pi+.2),r.uniform(-1.2,1.2); q=R*r.uniform(.35,.6); d=np.maximum(d,(1-np.sqrt((x-cx-R*.72*math.cos(a)*math.cos(b))**2+(z-cz-R*.72*math.sin(a))**2+(y-R*.72*math.sin(b))**2)/q).astype(np.float32)*.6)
    d=d+.10*n3(r,(H,Wd,Dp),5,2.2)+.05*n3(r,(H,Wd,Dp),16,1.9)-.45*np.clip((.24-z)/.10,0,1); d=np.clip((d-.03)*7,0,1)*.17; edge=np.clip(np.minimum(x,2-x)/.08,0,1)*np.clip((1-z)/.05,0,1); d*=edge
    dz=np.zeros_like(d); acc=np.zeros((Wd,Dp),np.float32)     # light comes from above, slightly left and from the viewer
    for k in range(H): acc=.5*acc+.5*np.roll(acc,1,0); acc=.67*acc+.33*np.roll(acc,1,1); dz[k]=acc; acc=acc+d[k]
    Lt=.62*np.exp(-dz*.55)+.38*np.exp(-dz*.10); T=np.exp(-np.cumsum(d,2)+d); a=T*(1-np.exp(-d)); lum=(a*Lt).sum(2); al=a.sum(2); l=lum/np.maximum(al,1e-4); h=z[...,0]
    l=np.clip(l*1.15,0,1); lo=np.array([.60,.68,.80]); hi=np.array([1.,.995,.975]); c=lo+(hi-lo)*(np.clip(l*1.05,0,1)[...,None]**.75); im=np.dstack([c,np.clip(al*1.04,0,1)]); im=np.dstack([zoom(im[...,q],2,order=3) for q in range(4)]); Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8),'RGBA').save(OUT+f'cloud_{i}.png')
cloud(0,1,[(.55,.38,.25),(.95,.50,.34),(1.38,.40,.27),(1.68,.31,.15),(.32,.30,.14)])
cloud(1,2,[(.45,.34,.18),(.80,.44,.27),(1.12,.34,.2),(1.45,.31,.17),(1.7,.27,.10)])
cloud(2,3,[(.6,.36,.22),(1.0,.42,.25),(1.35,.53,.33),(1.66,.34,.18),(.33,.28,.12)])
y=np.linspace(0,1,844)[:,None]; ks=[(0,(47,126,205)),(.22,(94,165,228)),(.42,(156,203,238)),(.56,(214,232,240)),(.68,(232,239,236)),(1,(232,238,232))]
s=np.dstack([np.interp(y,[k[0] for k in ks],[k[1][c] for k in ks])*np.ones((1,390)) for c in range(3)]); r=np.random.default_rng(4); f=np.fft.fftfreq(844,1/844)[:,None]; g=np.fft.rfftfreq(844,1/844)[None]; q=np.hypot(f*.32,g*1.0+f*.12); q[0,0]=1; n=np.fft.irfft2(np.fft.rfft2(r.standard_normal((844,844)))*np.where(q>1.4,q**-1.75,0)); n=(n/n.std())[:,:390]; w=np.clip(n*.30-.10,0,.38)*np.exp(-((y-.17)/.16)**2); s=s+(255-s)*w[...,None]; s+=r.uniform(-.8,.8,(844,390,1)); Image.fromarray(np.clip(s,0,255).astype(np.uint8)).save(OUT+'sky.png')
