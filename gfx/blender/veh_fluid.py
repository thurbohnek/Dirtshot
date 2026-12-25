"""water, flood, avalanche and rotor pictures, made with numpy (no Blender)"""
import numpy as np, math, os
from PIL import Image
from scipy.ndimage import gaussian_filter,zoom
OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def pn(seed,H,W,lo,hi,beta=1.7,ax=1.,ay=1.):
    r=np.random.default_rng(seed); kx=np.fft.fftfreq(W,1/W)*ax; ky=np.fft.fftfreq(H,1/H)*W/H*ay; f=np.hypot(*np.meshgrid(kx,ky)); f[0,0]=1; A=np.where((f>=lo)&(f<=hi),f**-beta,0); h=np.fft.ifft2(np.fft.fft2(r.standard_normal((H,W)))*A).real; return (h-h.mean())/h.std()
def save(n,c,a=None):
    c=np.clip(c,0,1); im=np.dstack([c,np.clip(a,0,1)]) if a is not None else c; Image.fromarray((im*255+.5).astype(np.uint8),'RGBA' if a is not None else 'RGB').save(OUT+n+'.png')
L=lambda *c:np.array(c)/255
def ridge(seed,H,W,lo,hi,beta,ax=1,ay=1): return 1-np.abs(np.clip(pn(seed,H,W,lo,hi,beta,ax,ay)*.8,-1,1))
def mix(a,b,t): return a*(1-t[...,None])+b*t[...,None]
def water():   # reservoir: 1 px = 1 unit, surface at the top edge, 256 deep, seamless sideways
    H,W=256,512; y=np.arange(H)[:,None]/H*np.ones((1,W)); n=pn(1,H,W,2,40,1.5,1,2.2); c=mix(L(92,176,206),L(32,104,152),sm(0,.28,y)); c=mix(c,L(12,50,92),sm(.22,.95,y))
    x=np.arange(W); s=np.zeros((H,W)); r=np.random.default_rng(3)     # slanted light shafts
    for k in range(17): x0=r.random()*W; w=6+26*r.random(); d=(x[None]+np.arange(H)[:,None]*.42-x0+W/2)%W-W/2; s+=np.exp(-(d/w)**2)*(.25+.75*r.random())
    s*=np.exp(-y*2.6)*.16; ca=ridge(5,H,W,4,30,1.4,1,3)**5*np.exp(-y*7)*.10; c=c+(s+ca)[...,None]*L(200,235,235)+n[...,None]*.012
    save('veh_water',c)
def shine():   # the surface line itself: bright wet rim with small ripples, 512x24, surface at y=10
    H,W=24,512; w=1.6*np.sin(np.arange(W)/W*6.283*9)+.9*np.sin(np.arange(W)/W*6.283*23+1); y=np.arange(H)[:,None]-10-w[None]; n=.6+.4*np.clip(pn(8,H,W,4,60,1.2,1,.5)*.6+.6,0,1); a=np.exp(-(y/1.5)**2)*.95*n+np.clip(np.exp(-np.maximum(y,0)/4.5),0,1)*(y>0)*.35*n; save('veh_shine',np.ones((H,W,3))*L(232,248,250),a)
def flood():   # rolling water, 512x128, seamless; stretched between ground and crest
    H,W=128,512; x=np.arange(W)/W*6.283; y=np.arange(H)[:,None]/H; cr=.10+.035*np.sin(x*3)+.025*np.sin(x*7+1)+.018*np.sin(x*13+2); d=y-cr[None]; f=ridge(11,H,W,3,60,1.35,1,2.4); f2=pn(12,H,W,3,70,1.4,1,1.8); lump=pn(13,H,W,5,60,1.6)
    c=mix(L(120,196,214),L(40,122,166),sm(.0,.45,d)); c=mix(c,L(26,74,112),sm(.4,.95,d)); c=mix(c,L(104,104,88),sm(.72,1.,d+f2*.05)*.45)
    foam=np.clip(sm(.20,-.02,d+lump*.035)+f**5*sm(.75,.1,d)*.85+sm(.9,1.9,f2)*.4*sm(.9,.3,d),0,1); sh=.95+.10*np.clip(gaussian_filter(lump,2,mode='wrap')-np.roll(gaussian_filter(lump,2,mode='wrap'),(3,3),(0,1)),-1,1); c=mix(c,L(226,241,246)*sh[...,None],foam); a=sm(-.045,.03,d+lump*.02)
    save('veh_flood',c,a)
def vol(H,W,Dp,dens,per=False,k1=.55,k2=.10,lo=(.60,.69,.82),hi=(1.,1.,.985),up=2):
    d=dens; dz=np.zeros_like(d); acc=np.zeros((W,Dp),np.float32)
    for k in range(H): acc=.5*acc+.5*np.roll(acc,1,0); acc=.67*acc+.33*np.roll(acc,1,1); dz[k]=acc; acc=acc+d[k]
    Lt=.62*np.exp(-dz*k1)+.38*np.exp(-dz*k2); T=np.exp(-np.cumsum(d,2)+d); a=T*(1-np.exp(-d)); al=a.sum(2); l=np.clip((a*Lt).sum(2)/np.maximum(al,1e-4)*1.15,0,1); c=np.array(lo)+(np.array(hi)-np.array(lo))*(np.clip(l*1.05,0,1)[...,None]**.75); im=np.dstack([c,np.clip(al*1.04,0,1)]); 
    if up>1: im=np.dstack([zoom(np.pad(im[...,q],((0,0),(4,4)),mode='wrap' if per else 'edge'),up,order=3)[:,4*up:-4*up] for q in range(4)])
    return np.clip(im,0,1)
def n3(r,sh,lo,beta):
    k=[np.fft.fftfreq(s,1/s)*(max(sh)/s) for s in sh[:2]]+[np.fft.rfftfreq(sh[2],1/sh[2])*(max(sh)/sh[2])]; f=np.sqrt(k[0][:,None,None]**2+k[1][None,:,None]**2+k[2][None,None,:]**2); f[0,0,0]=1; A=np.where(f>=lo,f**-beta,0); h=np.fft.irfftn(np.fft.rfftn(r.standard_normal(sh).astype(np.float32))*A,s=sh); return (h/h.std()).astype(np.float32)
def snow():    # billowing powder: a seamless strip 512x128 and two round puffs 128x128
    H,W,Dp=64,256,64; r=np.random.default_rng(5); z,x,y=np.meshgrid(1-np.arange(H)/H,np.arange(W)/H,(np.arange(Dp)-Dp/2)/H,indexing='ij'); d=np.full((H,W,Dp),-9.,np.float32)
    for k in range(46):
        cx=r.random()*4; cz=r.uniform(.05,.66); R=r.uniform(.15,.30)*(1.15-cz*.55); cy=r.uniform(-.25,.15); dx=(x-cx+2)%4-2; d=np.maximum(d,(1-np.sqrt(dx**2+(z-cz)**2+(y-cy)**2)/R).astype(np.float32))
    d=np.maximum(d,(.50-z)*1.6); d=d+.13*n3(r,(H,W,Dp),6,2.1)+.05*n3(r,(H,W,Dp),16,1.8); d=np.clip((d-.03)*7,0,1)*.34*sm(0,.04,1-z); im=vol(H,W,Dp,d,True); Image.fromarray((im*255).astype(np.uint8),'RGBA').save(OUT+'veh_snow.png')
    for i in(0,1):
        H=W=72; Dp=72; r=np.random.default_rng(20+i); z,x,y=np.meshgrid(.5-np.arange(H)/H,np.arange(W)/W-.5,(np.arange(Dp)-Dp/2)/Dp,indexing='ij'); d=(1-np.sqrt(x**2+z**2+y**2)/.27).astype(np.float32)
        for _ in range(20): u=r.standard_normal(3); u/=np.linalg.norm(u); q=r.uniform(.10,.17); d=np.maximum(d,(1-np.sqrt((x-u[0]*.23)**2+(z-u[1]*.23)**2+(y-u[2]*.23)**2)/q).astype(np.float32)*.6)
        d=d+.10*n3(r,(H,W,Dp),4,2.1)+.05*n3(r,(H,W,Dp),12,1.8); e=sm(.5,.44,np.maximum(np.abs(x),np.abs(z))); d=np.clip((d-.03)*7,0,1)*.24*e; im=vol(H,W,Dp,d,up=2)[8:136,8:136]; Image.fromarray((im*255).astype(np.uint8),'RGBA').save(OUT+f'veh_puff{i}.png')
def surge():   # the breaking front of the flood, moving right: 224x176, foam boiling over a dark blue base; ground at the bottom
    H,W,Dp=88,112,72; r=np.random.default_rng(9); z,x,y=np.meshgrid(1-np.arange(H)/H,np.arange(W)/H,(np.arange(Dp)-Dp/2)/H,indexing='ij'); d=np.full((H,W,Dp),-9.,np.float32)
    top=lambda q:.22+.54*np.exp(-((q-.66)/.42)**2)
    for k in range(120):
        cx=r.uniform(.05,1.04); t=top(cx)*(1 if cx<.85 else max(0,1-(cx-.85)/.22)); cz=r.uniform(.0,1.02)*t; R=r.uniform(.07,.15); d=np.maximum(d,(1-np.sqrt((x-cx)**2+(z-cz)**2+(y-r.uniform(-.2,.2))**2)/R).astype(np.float32)*.8)
    d=d+.12*n3(r,(H,W,Dp),5,2.0)+.06*n3(r,(H,W,Dp),16,1.7); d=np.clip((d-.03)*8,0,1)*.42*sm(0,.05,np.minimum(x,W/H-x))*sm(0,.05,1-z); im=vol(H,W,Dp,d,lo=(.36,.62,.76),hi=(.97,1.,1.)); H*=2; W*=2; yy,xx=np.mgrid[0:H,0:W]
    f=ridge(31,H,W,3,40,1.4,1,1.6); k=sm(.45,.95,yy/H)*(.75-.6*f**4); im[...,:3]=mix(im[...,:3],L(38,116,160),np.clip(k,0,1)); 
    for _ in range(150):   # spray
        a=r.uniform(-.2,2.6); q=r.uniform(.30,.52)*H; px=W*.62+math.cos(a)*q*1.05; py=H*.55-math.sin(a)*q; s=r.uniform(.7,2.3); g=np.exp(-((xx-px)**2+(yy-py)**2)/s**2)*.9; al=im[...,3]; im[...,:3]=mix(im[...,:3],L(236,248,252),np.clip(g*(1-al)+g*.3,0,1)); im[...,3]=np.maximum(al,g)
    im[...,3]*=sm(0,62,xx+10*np.sin(yy*.21))   # melts into the strip behind it
    Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8),'RGBA').save(OUT+'veh_surge.png')
def rotor():   # 4 steps of a turning three-blade rotor seen from the side (256x32 each) and 3 steps of the tail rotor (40x40)
    def disc(W,H,ph,n,ry,S=4,wd=.10):
        yy,xx=np.mgrid[0:H*S,0:W*S]; u=(xx/S-W/2+.1)/(W/2-2); v=(yy/S-H/2+.1)/ry; R=np.hypot(u,v); a=np.arctan2(v,u); q=((a-ph)%(6.283/n)); w=wd/np.maximum(R,.12); blade=np.exp(-(np.minimum(q,6.283/n-q)/w)**2); tr=np.exp(-q/.55)*.42; al=np.clip(blade*.92+tr+.10,0,1)*sm(1.,.985,R)*sm(.02,.05,R); rim=np.exp(-((R-.965)/.02)**2)*.30; al=np.clip(al+rim*sm(1.02,1.,R),0,1); lum=.16+.5*tr+.25*sm(.93,.95,R)*blade; c=np.dstack([lum*.95,lum,lum*1.08,al]); c=c.reshape(H,S,W,S,4); a_=c[...,3:]; o=(c*np.dstack([np.ones(1)])).copy(); p=(c[...,:3]*a_).mean((1,3)); A=a_.mean((1,3)); return np.dstack([p/np.maximum(A,1e-4),A])
    O=np.vstack([disc(256,32,i*2.0944/4,3,11.) for i in range(4)]); Image.fromarray((np.clip(O,0,1)*255).astype(np.uint8),'RGBA').save(OUT+'veh_rotor.png')
    O=np.vstack([disc(40,40,i*3.1416/3,2,18.,wd=.16) for i in range(3)]); Image.fromarray((np.clip(O,0,1)*255).astype(np.uint8),'RGBA').save(OUT+'veh_trotor.png')
def glows():
    yy,xx=np.mgrid[0:64,0:64]; R=np.hypot(xx-31.5,yy-31.5)/32; save('veh_glow',np.ones((64,64,3))*L(255,205,90),np.exp(-(R/.42)**2)*sm(1,.7,R))
if __name__=='__main__':
    for f in(water,shine,flood,snow,surge,rotor,glows): f(); print(f.__name__,flush=True)
