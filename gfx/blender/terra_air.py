"""Terra, numpy only: sky by day, dusk and night, sun, moon, snow cap for the peaks, eruption and lava bomb."""
import numpy as np, math, os
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom,map_coordinates
OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; os.makedirs(OUT,exist_ok=True)
def sv(n,a): Image.fromarray(np.clip(a+.5,0,255).astype(np.uint8),'RGBA' if a.shape[2]==4 else 'RGB').save(OUT+n+'.png')
def fn(seed,h,w,lo,hi,beta,ax=1.,ay=1.):
    r=np.random.default_rng(seed); f=np.hypot(np.fft.fftfreq(h,1/h)[:,None]*ay,np.fft.rfftfreq(w,1/w)[None]*ax); f[0,0]=1; n=np.fft.irfft2(np.fft.rfft2(r.standard_normal((h,w)))*np.where((f>=lo)&(f<=hi),f**-beta,0),s=(h,w)); return n/n.std()
H,W=844,390; y=np.linspace(0,1,H)[:,None]; X=np.linspace(0,1,W)[None]
def grad(ks): return np.dstack([np.interp(y,[k[0] for k in ks],[k[1][c] for k in ks])*np.ones((1,W)) for c in range(3)])
def soft(g): return gaussian_filter(g,(26,0,0),mode='nearest')
def cirrus(seed,amt,y0,wd,thr=.15): n=fn(seed,844,844,1.4,200,1.75,1.0,.30); t=np.linspace(0,843,844); yy,xx=np.meshgrid(t,t,indexing='ij'); n=map_coordinates(n,[(yy+xx*.16)%844,xx],order=1,mode='wrap')[:,:W]; return np.clip(n*.30-thr,0,.5)*amt*np.exp(-((y-y0)/wd)**2)
rg=np.random.default_rng(4); dith=lambda:rg.uniform(-.9,.9,(H,W,1))
s=soft(grad([(0,(28,98,182)),(.20,(62,138,212)),(.42,(130,186,232)),(.60,(196,221,236)),(.74,(226,236,236)),(1,(230,236,230))])); c=cirrus(4,.85,.20,.17); s+=(255-s)*c[...,None]; sv('terra_sky',s+dith())
s=soft(grad([(0,(38,48,104)),(.18,(82,74,138)),(.34,(168,98,134)),(.47,(236,136,100)),(.58,(255,186,116)),(.70,(255,214,150)),(1,(250,206,150))])); c=cirrus(9,1.7,.30,.20,.10); s+=(np.array([255,150,120])-s)*np.clip(c,0,.75)[...,None]*np.clip(1.2-y,0,1)[...,None]; sv('terra_sky_dusk',s+dith())
s=soft(grad([(0,(5,9,28)),(.25,(9,17,46)),(.5,(20,34,74)),(.7,(38,58,100)),(1,(46,66,104))])); d=(X*.75+y*1.15-.62)/.17; mw=np.exp(-d**2)*np.clip(.62+.30*fn(12,844,844,2,90,1.5)[:,:W],0,1.4); dk=np.exp(-(d/.42)**2)*np.clip(fn(13,844,844,3,120,1.4)[:,:W]*.5+.35,0,1); fade=np.clip(1.25-y*1.7,0,1); s+=(mw*(1-.65*dk)*fade)[...,None]*np.array([40,40,56])
st=np.zeros((H,W)); n=900; sy,sx=rg.random(n)**1.3*H*.75,rg.random(n)*W; st[sy.astype(int),sx.astype(int)]=rg.random(n)**5*190+18; s+=(st*np.clip(1.3-y*1.8,0,1))[...,None]*np.array([.92,.96,1.]); sv('terra_sky_night',s*1.45+dith()*.6)
# sun: bright disc with a soft glow, by day and at dusk. Radius of the disc = 1/5 of the picture
g=np.linspace(-1,1,192); GX,GY=np.meshgrid(g,g); R=np.hypot(GX,GY)
for nm,core,gl,gs in(('sky_sun',(255,253,240),(255,240,196),.62),('sky_sun2',(255,226,150),(255,128,56),.72)):
    d=np.clip((.205-R)/.035,0,1); d=d*d*(3-2*d); h=np.clip(1-R,0,1); a=np.clip(d+gs*(h**3.2)*1.15+.25*np.exp(-(R/.25)**2),0,1); a*=np.clip((1-R)/.12,0,1); m=np.clip(d+np.exp(-(R/.22)**4)*.6,0,1)[...,None]; sv(nm,np.dstack([np.array(gl)*(1-m)+np.array(core)*m,a*255]))
# moon
n=128; g=np.linspace(-1.06,1.06,n); GX,GY=np.meshgrid(g,g); R=np.hypot(GX,GY); Z=np.sqrt(np.clip(1-R**2,0,1)); hm=fn(21,n,n,2,50,1.9)*.007; r=np.random.default_rng(5)
for _ in range(46): cx,cy=r.uniform(-.85,.85,2); q=r.random()**3*.20+.03; d=np.hypot(GX-cx,GY-cy)/q; hm+=np.where(d<1,(d**2-1)*.30*q,0)+.09*q*np.exp(-((d-1.05)/.16)**2)
gy,gx=np.gradient(hm,g,g); L=np.array([-.45,-.45,.77]); nx,ny,nz=GX-gx,GY-gy,Z; l=(nx*L[0]+ny*L[1]+nz*L[2])/np.sqrt(nx**2+ny**2+nz**2+1e-6); mare=np.clip(fn(22,n,n,1.5,12,1.8)*.55,0,1); al=1-.24*mare; v=np.clip(.30+.85*np.clip(l,0,1),0,1.05)*al; sv('sky_moon',np.dstack([v*246,v*243,v*232,np.clip((1-R)/.03,0,1)*255]))
# snow cap: 512x256, seamless sideways, surface at y=22; the game stretches it to the thickness of the snow (0-170 units)
n=512; q=np.arange(256)[:,None]; e=fn(31,64,n,1,14,1.3)[0]*12+fn(32,64,n,6,24,1.4)[0]*5; lo=205+e; sh=fn(33,256,n,2,60,1.7,1.,2.2); sh2=fn(34,256,n,10,160,1.1,1.,2.4); v=.985+.016*sh+.007*sh2-.10*np.clip((q-90)/130,0,1)**1.5-.05*np.exp(-((q-lo)/9)**2); col=np.array([246,250,254])*v[...,None]; bl=np.clip(1-v,0,1)[...,None]; col-=bl*np.array([90,45,0]); a=np.clip((lo+1.5*sh2-q)/7,0,1); a*=np.clip((q-(19+1.5*fn(35,64,n,2,30,1.)[0]))/2.,0,1); sv('terra_peak',np.dstack([np.clip(col,0,255),a*255]))
# eruption: glowing drops thrown up and falling back, 256x512, two pictures; premultiplied look for 'lighter' drawing on a dark core
def erupt(seed):
    r=np.random.default_rng(seed); h=np.zeros((512,256)); heat=np.zeros((512,256)); 
    for k in range(4200):
        vy=(r.random()**.62)*1.02; vx=r.normal(0,.27)*(.35+vy*.65); T=2*vy*1.0; t0=r.random(); tt=np.linspace(max(0,t0-.05-.05*r.random()),t0,14)*T*.86; X_=vx*tt; Y=vy*tt*2-tt**2; px=(128+X_*150).astype(int); py=(506-Y*478).astype(int); ok=(px>1)&(px<254)&(py>1)&(py<510); w=r.random()**2*1.6+.2; np.add.at(h,(py[ok],px[ok]),w*np.linspace(.3,1,14)[ok]); 
    yy=np.arange(512)[:,None]; xx=np.arange(256)[None]-128; core=np.exp(-(xx/(9+.085*(512-yy)*(1+.12*fn(seed+7,512,1,3,40,1.))))**2)*np.clip((yy-70)/300,0,1)**1.2; h=gaussian_filter(h,.7)*1.6+gaussian_filter(h,2.4)*1.5+gaussian_filter(h,9)*.9; t=h*.42*(1-.55*np.clip((yy-420)/90,0,1))+core*(.55+.8*np.clip((yy-180)/330,0,1))*(1+.25*fn(seed+9,512,256,4,60,1.3,1.,.4)); t*=np.clip((512-yy)/6,0,1); a=np.clip(t,0,1)**.8; u=np.clip(t,0,2.)
    c=np.dstack([np.interp(u,[0,.25,.6,1.1,2],[170,232,255,255,255]),np.interp(u,[0,.25,.6,1.1,2],[26,66,132,206,246]),np.interp(u,[0,.25,.6,1.1,2],[8,12,28,96,200])]); return np.dstack([c,a*255])
for k in(0,1): sv(f'fx_erupt_{k}',erupt(41+k))
# lava bomb: dark crust, glowing cracks, 64x64
n=128; g=np.linspace(-1.1,1.1,n); GX,GY=np.meshgrid(g,g); th=np.arctan2(GY,GX); R=np.hypot(GX,GY)*(1+.07*np.sin(th*3+1)+.05*np.sin(th*5+2)); Z=np.sqrt(np.clip(1-R**2,0,1)); nn=fn(51,n,n,2,18,1.1); cr=np.exp(-(nn/.20)**2)*np.clip(fn(52,n,n,1,5,1.)*.6+.55,0,1); hm=fn(53,n,n,3,50,1.2)*.05; gy,gx=np.gradient(hm,g,g); l=np.clip(((GX-gx)*-.5+(GY-gy)*-.55+Z*.67),0,1); v=.16+.55*l; col=np.dstack([v*110,v*88,v*84]); col=col*(1-cr[...,None])+np.dstack([255*cr**0,120+110*cr,20+90*cr])*cr[...,None]; rim=np.clip(R-.62,0,1)[...,None]*np.array([190,60,10]); a=np.clip((1-R)/.05,0,1)*255; im=np.dstack([np.clip(col+rim,0,255),a]); Image.fromarray(im.astype(np.uint8),'RGBA').resize((64,64),Image.LANCZOS).save(OUT+'fx_bomb.png')
