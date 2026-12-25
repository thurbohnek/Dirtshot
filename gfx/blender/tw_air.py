"""Glacia and Gemini, made with numpy: skies, clouds (from the Terra clouds), aurora curtain, Pollux (the green twin)"""
import numpy as np, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf, map_coordinates
HERE=os.path.dirname(os.path.abspath(__file__)); IMG=HERE+'/../img/'; OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; os.makedirs(OUT,exist_ok=True)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
def fn(seed,h,w,lo,beta,ay=1.,ax=1.,sh=0.):
    r=np.random.default_rng(seed); n=max(h,w); f=np.fft.fftfreq(n,1/n)[:,None]; g=np.fft.rfftfreq(n,1/n)[None]; q=np.hypot(f*ay+g*sh,g*ax); q[0,0]=1; v=np.fft.irfft2(np.fft.rfft2(r.standard_normal((n,n)))*np.where(q>lo,q**-beta,0))[:h,:w]; return (v-v.mean())/v.std()
def sky(name,ks,wisp,wc,wy,ws,seed,veil=None):
    y=np.linspace(0,1,844)[:,None]; s=np.dstack([np.interp(y,[k[0] for k in ks],[hx(k[1])[c] for k in ks])*np.ones((1,390)) for c in range(3)]); n=fn(seed,844,390,1.4,1.8,.30,1.,.14); w=np.clip(n*.30-.06,0,.5)*wisp*np.exp(-((y-wy)/ws)**2); s=s+(hx(wc)-s)*w[...,None]
    if veil: n2=fn(seed+1,844,390,.8,2.4,.6,1.,-.5); w=np.clip(n2*.35,0,.6)*np.exp(-((y-veil[1])/veil[2])**2); s=s+(hx(veil[0])-s)*(w*veil[3])[...,None]
    s+=np.random.default_rng(1).uniform(-.8,.8,(844,390,1)); Image.fromarray(np.clip(s,0,255).astype(np.uint8)).save(OUT+name+'.png')
sky('glacia_sky',[(0,'#1d4f8f'),(.2,'#3f80bb'),(.40,'#86b9dc'),(.55,'#c4deee'),(.68,'#e4eff6'),(1,'#dfecf5')],1.,'#f2f9ff',.24,.17,14)
sky('gemini_sky',[(0,'#4b34a0'),(.18,'#7a56c4'),(.36,'#b583dc'),(.50,'#e3aade'),(.62,'#f8cddd'),(.72,'#fbdfe2'),(1,'#f3d3e4')],1.1,'#ffe9f4',.30,.16,24,('#ff9fc8',.42,.14,.7))
def clouds(pid,lo,hi,sq,al,fl):
    for i in range(3):
        im=Image.open(IMG+f'terra/terra_cloud_{(i+fl)%3}.webp').convert('RGBA'); im=im.transpose(Image.FLIP_LEFT_RIGHT); im=im.crop(im.getchannel('A').point(lambda v:255*(v>4)).getbbox()); im=im.resize((400,int(im.height*400/im.width*sq)),Image.LANCZOS); a=np.asarray(im).astype(float); l=a[...,:3].mean(-1); m=a[...,3]>60; p,q=np.percentile(l[m],[3,97]); t=np.clip((l-p)/(q-p),0,1)[...,None]; yy=np.linspace(0,1,a.shape[0])[:,None,None]; t=np.clip(t*.75+.35*(1-yy),0,1); a[...,:3]=hx(lo)*(1-t)+hx(hi)*t; a[...,3]*=al; Image.fromarray(a.astype(np.uint8),'RGBA').save(OUT+f'{pid}_cloud_{i}.png')
clouds('glacia','#9fbbd6','#fbfdff',.62,.92,1); clouds('gemini','#b48fd8','#ffeef2',.85,.95,2)
def aurora():  # one curtain, 512x256, seamless; drawn additively in the game
    W,H=512,256; X=np.arange(W); r=np.random.default_rng(3); per=lambda s,lo,hi,b:(lambda f:np.fft.irfft(np.where((f>=lo)&(f<=hi),np.maximum(f,1)**-b,0)*np.exp(2j*np.pi*np.random.default_rng(s).random(len(f))),W))(np.arange(W//2+1.)); nz=lambda v:(v-v.mean())/v.std()
    img=np.zeros((H,W,3)); Y=np.arange(H)[:,None]
    for k,(yb,am,st) in enumerate(((205,16,1.),(165,20,.6))):
        base=yb+am*nz(per(5+k,1,4,1.)); ray=np.clip(.55+.28*nz(per(9+k,6,120,.55)),.06,1.3); env=np.clip(.6+.4*nz(per(12+k,1,3,.5)),.12,1.3); ln=(60+26*nz(per(15+k,2,30,.7))).clip(24,130); d=(base-Y); a=np.where(d>0,np.exp(-d/ln),np.exp(d/5.))*ray*env*st; t=np.clip(d/110,0,1)[...,None]; c=hx('#46ffa6')*(1-t)+hx('#8a5cff')*t; img+=a[...,None]*c
    img=gf(img*1.55,(1.2,1.0,0),mode='wrap'); img*=np.clip(Y/50,0,1)[...,None]*np.clip((H-1-Y)/20,0,1)[...,None]; a=img.max(-1); al=np.clip(a/255,0,1); c=np.where(a[...,None]>0,img/np.maximum(a,1)[...,None]*255,0); Image.fromarray(np.dstack([c,al*255]).clip(0,255).astype(np.uint8),'RGBA').save(OUT+'glacia_aurora.png')
aurora()
def pollux(N=384):  # green twin: jade land, dark seas of crystal, cloud bands; pole up, light from upper left
    v=(np.arange(N)+.5)/N*2-1; x,y=np.meshgrid(v,v); r=np.hypot(x,y); R=.985; m=r<R; z=np.sqrt(np.clip(R*R-x*x-y*y,0,None)); 
    r3=np.random.default_rng(8); S=96; f=np.fft.fftfreq(S,1/S); g=np.fft.rfftfreq(S,1/S); q=np.sqrt(f[:,None,None]**2+f[None,:,None]**2+g[None,None]**2); q[0,0,0]=1
    def n3(beta,lo,sy=1.): v=np.fft.irfftn(np.fft.rfftn(r3.standard_normal((S,)*3))*np.where(q>=lo,q**-beta,0),s=(S,)*3); v/=v.std(); return lambda k=1.,w=0:map_coordinates(v,[(x+w)*k*S/2.6+S/2,(y*sy)*k*S/2.6+S/2,z*k*S/2.6+S/2],order=1,mode='wrap')
    a=n3(2.3,1.5); b=n3(1.6,4); c=n3(2.1,2,3.2); w=b()*.03; H=a(1.,w)+.22*b(); t=np.clip((H+.05)*4,0,1)[...,None]; hi=np.clip((H-.6)*1.3,0,1)[...,None]; sea=hx('#0f4a50')*(1-np.clip(.5+.3*b()[...,None],0,1))+hx('#1c7a72')*np.clip(.5+.3*b()[...,None],0,1); land=hx('#4f9e6a')+(hx('#a9dba0')-hx('#4f9e6a'))*np.clip(.45+.4*b(1.7)[...,None],0,1); land=land*(1-hi)+hx('#d9f6dc')*hi; col=sea*(1-t)+land*t; vein=np.clip(1-np.abs(a(1.8,.3))*14,0,1)[...,None]*t; col=col+(hx('#b4ffdc')-col)*vein*.5; cl=np.clip(c(1.,b()*.05)*.55-.15,0,.85)[...,None]; col=col*(1-cl)+hx('#f2fff6')*cl
    lam=np.clip((-.52*x-.42*y+.74*z)/R,0,1)[...,None]; flat=.80+.30*lam**.8; rim=np.clip((r/R-.80)/.2,0,1)[...,None]**2; col=col*flat*(1-.25*rim)+hx('#8effd0')*rim*.45*(.4+.6*lam); al=np.clip((R-r)*N/2,0,1); Image.fromarray(np.dstack([col,al*255]).clip(0,255).astype(np.uint8),'RGBA').save(OUT+'gemini_pollux.png')
pollux()
def night(pid,dusk,ni,wd,wn,seed,neb):
    for nm,ks,wc,amt in((f'{pid}_sky_dusk',dusk,wd,.9),(f'{pid}_sky_night',ni,wn,.35)): sky(nm,ks,amt,wc,.30,.20,seed,neb if 'night' in nm else None)
night('glacia',[(0,'#1c2a66'),(.22,'#40559c'),(.40,'#8d86c4'),(.54,'#d3a9c6'),(.64,'#f3cdbf'),(1,'#d9c2cd')],[(0,'#040a1e'),(.3,'#0a1a3c'),(.55,'#17335c'),(.70,'#29527c'),(1,'#1f4066')],'#f6c4cf','#5f86b8',14,('#2a8a8c',.36,.2,.35))
night('gemini',[(0,'#2a1766'),(.22,'#6a2f96'),(.40,'#c6539c'),(.54,'#f58a9a'),(.64,'#ffc19a'),(1,'#d98ba6')],[(0,'#090420'),(.3,'#1b0e42'),(.55,'#3b2068'),(.70,'#5d3484'),(1,'#472868')],'#ffb0a8','#9a6cc8',24,('#8a3fa8',.30,.2,.9))
