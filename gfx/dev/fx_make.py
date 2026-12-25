#!/usr/bin/env python3
"""Effect sprites (fire, smoke, vapour, plasma, sun, moon, aurora, weather ...): small volumes and noise, made with numpy.
   python3 gfx/dev/fx_make.py [name ...]   writes gfx/img/core/fx_*.png (the build turns them into webp). Clods come from gfx/blender/fx_clod.py"""
import sys,os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT=os.environ.get('FXOUT',R+'/gfx/img/core')+'/'; os.makedirs(OUT,exist_ok=True)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def noise(shape,beta,seed,lo=1.0,ani=None):
    """periodic noise 0..1-ish (mean .5, sd .17) with a power spectrum; ani = stretch per axis"""
    r=np.random.default_rng(seed); w=np.fft.rfftn(r.standard_normal(shape)); fr=[np.fft.fftfreq(n)*n for n in shape[:-1]]+[np.fft.rfftfreq(shape[-1])*shape[-1]]
    if ani: fr=[f*a for f,a in zip(fr,ani)]
    k=np.sqrt(sum(g*g for g in np.meshgrid(*fr,indexing='ij'))); k[(0,)*len(shape)]=1; m=np.where(k<lo,0,k**(-beta/2)); m[(0,)*len(shape)]=0
    n=np.fft.irfftn(w*m,s=shape,axes=range(len(shape))); return .5+.17*n/n.std()
def save(name,rgb,a):
    rgb=np.clip(rgb,0,1); a=np.clip(a,0,1); q=np.random.default_rng(1).random(a.shape)-.5
    im=np.dstack([rgb*255,a*255+q*(a>0)*(a<1)]); Image.fromarray(np.clip(np.rint(im),0,255).astype(np.uint8),'RGBA').save(OUT+name+'.png'); print(name,im.shape)
def strip(L,cols=None):
    cols=cols or len(L); rows=[np.concatenate(L[i:i+cols],1) for i in range(0,len(L),cols)]; return np.concatenate(rows,0)
def ramp(t,st):
    x=[s[0] for s in st]; return np.stack([np.interp(t,x,[s[1][c]/255 for s in st]) for c in range(3)],-1)
# colours of fire by temperature 0..1: soot, deep red, orange, yellow, near white
FIRE=[(0,(26,16,13)),(.18,(66,20,9)),(.34,(168,44,8)),(.5,(236,104,16)),(.66,(255,172,52)),(.82,(255,226,132)),(1,(255,250,226))]
def grid(N): g=(np.arange(N)+.5)/N*2-1; return np.meshgrid(g,g,g,indexing='ij')  # y (down), x, z (away)
def shadow(d,N,L=(-.62,-.5,-.6),st=14,k=3.2):
    """how much of the light from the upper left front is left inside the cloud"""
    s=np.zeros_like(d); L=np.array(L); L=L/np.linalg.norm(L); q=N/2/st*1.1
    for i in range(1,st): s+=ndi.shift(d,-L*q*i,order=1,mode='constant')
    return np.exp(-s*k/st*2)
def comp(d,col,N,k):
    """look through the volume along z: returns colour (not premultiplied) and alpha"""
    a=1-np.exp(-d*k/N*2); T=np.cumprod(1-a,2); T=np.concatenate([np.ones_like(T[...,:1]),T[...,:-1]],2); w=a*T; A=w.sum(2); C=(w[...,None]*col).sum(2)/np.maximum(A,1e-4)[...,None]; return C,A
def bleed(C,A):
    """carry colour out under the soft edge so tinting and webp do not darken it"""
    m=A>.03; i=ndi.distance_transform_edt(~m,return_distances=False,return_indices=True); return C[tuple(i)]
def billow(N,seed,R=.58,n0=26,n1=90,sq=1.,k=.035,amp=.10):
    """a heap of round lumps with smaller lumps on them (cauliflower): signed depth, > 0 inside, about -1..1"""
    y,x,z=grid(N); q=np.random.default_rng(seed); w=noise((N,)*3,5,seed+3,2); xx=x+(w-.5)*.22; yy=y*sq+(np.roll(w,N//3,0)-.5)*.22; f=.80*R-np.sqrt(xx*xx+yy*yy+z*z); C=[]
    for i in range(n0): v=q.standard_normal(3); v/=np.linalg.norm(v); C.append((v*R*q.uniform(.45,.80),R*q.uniform(.28,.50)))
    for i in range(n1): c,r=C[q.integers(n0)]; v=q.standard_normal(3); v/=np.linalg.norm(v); C.append((c+v*r*.9,r*q.uniform(.22,.42)))
    for c,r in C: g=r-np.sqrt((xx-c[1])**2+(yy-c[0])**2+(z-c[2])**2); h=np.clip(.5+.5*(f-g)/k,0,1); f=g*(1-h)+f*h+k*h*(1-h)
    return f+amp*(noise((N,)*3,4.6,seed+7,4)-.5)
def smoke():
    L=[];Al=[]
    for i in range(6):
        N=64; f=billow(N,10+i*7,.76,16,34,1.1,.11,.42); y,x,z=grid(N); d=ss(-.02,.40,f)*ss(1,.78,np.sqrt(x*x+y*y+z*z)); sh=shadow(d,N,k=3.2); g=.34+.76*sh; C,A=comp(d,np.stack([g*1.0,g*.985,g*.965],-1),N,4.6); C=bleed(C,A); L.append(C);Al.append(A)
    save('fx_smoke',strip(L),strip(Al))
def fire():
    # 8 stages of one flame ball: white hot and tight -> torn orange -> dark smoke with glowing cracks; 2 looks
    L=[];Al=[]
    for v in range(2):
        N=80; y,x,z=grid(N); r=np.sqrt(x*x+y*y+z*z); f0=billow(N,200+v*5,.80,22,70,1.,.06,.0); n=noise((N,)*3,4.6,230+v,3); n2=noise((N,)*3,4.2,260+v,5)
        for i in range(8):
            k=i/7; f=f0-.20*(1-k)**1.5+(.12+.5*k*k)*(n-.5); d=ss(-.02,.16+.2*k,f)*ss(1,.86,r); t=np.clip(1.10-1.02*k**.85+np.clip(f,0,.4)*(.9-.7*k)+(.35+.35*k)*(n2-.5)-.12,0,1); C,A=comp(d,ramp(t,FIRE),N,12-7*k); C=bleed(C,A); L.append(C);Al.append(A*(1-.35*k))
    save('fx_fire',strip(L,8),strip(Al,8))
def mush():
    # billows of the big cloud, 8 steps from glowing white to grey-brown smoke (lit from the upper left), 2 looks
    L=[];Al=[]
    for v in range(2):
        N=96; y,x,z=grid(N); f=billow(N,310+v*9,.66,30,150,1.06,.03,.06); d=ss(0,.07,f)*ss(1,.9,np.sqrt(x*x+y*y+z*z)); sh=shadow(d,N,k=4.2); n2=noise((N,)*3,4.4,330+v,3); fl=ndi.gaussian_filter(f,5); crk=ss(.02,-.05,f-fl)
        for i in range(8):
            h=1-i/7; t=np.clip(h*1.0+(n2-.5)*.7*(1-h*.6)-.16*(1-h)+(sh-.5)*.12+crk*.22*h,0,1); g=(.16+.66*sh)[...,None]*np.array([1,.925,.86]); em=ramp(t,FIRE); w=ss(.16,.46,t)[...,None]; C,A=comp(d,g*(1-w)+em*w*(.62+.38*sh[...,None]),N,26); C=bleed(C,A); L.append(C);Al.append(A)
    save('fx_mush',strip(L,8),strip(Al,8))
def flame():
    # jet flame, 8 looping frames, nozzle at the left; one frame 320x72. Two for colour: hot (orange) only, tinted when needed
    W,H,F=320,72,8; L=[];Al=[]; n=noise((F*4,H*2,W),5,400,3,(2.2,1,1.7)); n2=noise((F*4,H*2,W),4.6,401,7,(1.6,1,1.9)); X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H*2-1)
    for i in range(F):
        sh=int(i*W/F); a=np.roll(n[i*4],sh,1)[:H]; b=np.roll(n2[i*4],sh,1)[:H]; a=np.roll(np.pad(a,0),0)
        wob=(ndi.gaussian_filter1d(np.roll(n[i*4],sh,1)[H],14,mode='wrap')-.5)*1.1*X[0]**1.1; y=Y-wob[None]; hw=(.40+.42*np.minimum(1,X*4.2)**.7)*(1-X**2.4)*.93+.015
        e=(a-.5)*2.2*(.12+X*1.2)+(b-.5)*1.5*(.10+X*.9); q=1-np.abs(y)/hw+e; d=ss(-.05,.8,q)*ss(0,.012,X)*ss(1,.72,X+(a-.5)*.6)*ss(1,.86,np.abs(Y))
        t=np.clip(.30+.62*np.clip(q,0,1.2)*(1-.72*X)+.22*(1-X)**3+(b-.5)*.9*(.15+X)-.10*X,0,1); C=ramp(t*.94+.06,FIRE)
        dia=np.exp(-((np.abs(y)/.26)**2))*np.maximum(0,np.cos(X*2*np.pi*9))**3*np.exp(-X*7)*.8; C=C+(1-C)*dia[...,None]; L.append(C);Al.append(d*(1-.55*X)*(.55+.6*t))
    save('fx_flame',strip(L,2),strip(Al,2))
def vapor():
    # condensation cone of the sound barrier (nose at the right), 4 frames 160x192; thin shell, seen as a hollow cone
    L=[];Al=[]; W,H=160,192; X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H*2-1)
    for i in range(4):
        n=noise((H,W),4.2,500+i,2); m=noise((H,W),3.8,520+i,4); u=1-X; R=.10+.80*np.clip(u,0,1)**.62; q=np.abs(Y)/R
        shell=np.sqrt(np.clip(1-q*q,0,1)); body=.30/np.sqrt(np.clip(1-q*q,.10,1))*ss(1.05,.86,q+(m-.5)*.16); disc=np.exp(-((u-.10)/.07)**2)*ss(1.6,.2,np.abs(Y)/.55)*.55
        a=body*ss(0,.07,u)*np.clip(1-u,0,1)**1.15*(.35+1.9*(n-.12)*(.35+1.2*m))+disc*(.6+.8*(m-.3)); g=.80+.2*ss(.9,-.6,Y)+.12*(n-.5); L.append(np.dstack([g*.97,g*.985,g*1.02]));Al.append(np.clip(a,0,.95))
    save('fx_vapor',strip(L),strip(Al))
def bow():
    # hot gas in front of and around a very fast body (nose at the right): row 1 blue-white (Mach 2+), row 2 orange (re-entry); 4 frames 288x112
    L=[];Al=[]; W,H=288,112; X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H*2-1); BLUE=[(0,(24,40,150)),(.3,(46,96,240)),(.6,(120,186,255)),(.85,(214,236,255)),(1,(255,255,255))]
    for v,RP in enumerate((BLUE,FIRE)):
        for i in range(4):
            u=(.955-X)/.955; n=np.roll(noise((H,W),4.4,600+i,2,(1,2.6)),i*50,1); m=np.roll(noise((H,W),4.0,620+i,5,(1,3.4)),i*70,1); R=.62*np.sqrt(np.clip(u*3.6,0,1))*(1-.55*np.clip(u,0,1)**1.6); q=np.abs(Y)/np.maximum(R,.01)+(n-.5)*(.25+1.4*np.clip(u,0,1))
            rim=np.exp(-((q-.78)/.34)**2)*np.clip(1-u,0,1)**1.1; inn=ss(1.05,.2,q)*(.20+.25*np.clip(1-u*1.5,0,1))*np.clip(1-u,0,1); cap=np.exp(-((u-.05-.25*Y*Y)/.05)**2-(Y/.38)**2)*1.1; a=(rim*.85+inn)*(.45+1.1*(m-.05))+cap; a=a*ss(-.04,.05,u)*ss(1,.8,np.abs(Y))*ss(1,.75,u)
            t=np.clip(.36+.6*a*(1-.5*np.clip(u,0,1))+.25*(m-.5)+.25*cap,0,1); L.append(ramp(t,RP));Al.append(np.clip(a,0,1))
    save('fx_bow',strip(L,4),strip(Al,4))
def sun():
    N=320; y,x=np.mgrid[0:N,0:N]; r=np.hypot(x-N/2+.5,y-N/2+.5)/(N/2); an=np.arctan2(y-N/2+.5,x-N/2+.5); ray=sum(np.cos(an*k+p)*w for k,p,w in ((6,.4,.5),(11,1.9,.35),(17,3.1,.25),(29,.7,.2)))
    core=ss(.135,.095,r); g=.62*np.exp(-(r/.13)**1.1*.75)+.30*np.exp(-r*4.2)+.05*ray*np.exp(-r*6)*ss(.1,.2,r); a=np.maximum(core,g*ss(1,.45,r)); w=ss(.45,.06,r)[...,None]
    save('fx_sun',np.array([1,.90,.66])*(1-w)+np.array([1,.99,.93])*w,a)
def moon():
    N=144; y,x=np.mgrid[0:N,0:N]; x=(x-N/2+.5)/(N*.46); y=(y-N/2+.5)/(N*.46); r=np.hypot(x,y); z=np.sqrt(np.clip(1-r*r,0,1)); rg=np.random.default_rng(5); h=np.zeros((N,N)); alb=np.zeros((N,N))
    P=np.stack([x,y,z],-1)
    for i in range(170):
        c=rg.standard_normal(3); c[2]=abs(c[2]); c/=np.linalg.norm(c); s=.025+.16*rg.random()**5; d=np.arccos(np.clip(P@c,-1,1))/s; h+=s*(-.22*ss(1,.45,d)+.10*np.exp(-((d-1.05)/.2)**2)); alb+=.10*np.exp(-(d/1.6)**2)*(rg.random()<.3)
    m=noise((N,N),3.6,703,1.2); mare=ss(.52,.64,m+.09*np.exp(-((x+.25)**2+(y+.2)**2)/.25)); det=noise((N,N),2.2,704,4); h+=.006*(det-.5); gy,gx=np.gradient(h*N*.46); lim=ss(.05,.45,z); gx=gx*lim; gy=gy*lim; n=np.stack([x-gx*1.1,y-gy*1.1,z],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-6; Ld=np.array([-.62,-.38,.69]); l=np.clip(n@Ld,0,1)**.75
    g=l*(.97-.42*mare+alb+.14*(det-.5))+.035; g=1.42*g/(1+.42*g**2); save('fx_moon',np.dstack([g*1.0,g*.975,g*.92]),ss(1.02,.985,r))
def aurora():
    # curtain of light, seamless left-right: 512x160, bright lower hem (green), tall violet rays
    W,H=512,160; r1=noise((1,W),2.2,801,4)[0]; r2=noise((1,W),2.6,802,1)[0]; f=noise((H,W),3.6,803,3,(8,1)); X,Y=np.meshgrid(np.arange(W),(np.arange(H)+.5)/H); u=1-Y
    ray=np.clip(.5+1.5*(r1-.5)+.5*(f-.5),.04,1.3)[...]; top=.35+.65*np.clip(.5+1.6*(r2-.5)+.6*(r1-.5),0,1); hem=ss(0,.09,u); a=hem*np.exp(-u/top*2.6)*(.35+.9*ray)*ss(1,.7,u); w=ss(.12,.62,u)[...,None]; C=np.array([96,255,158])/255*(1-w)+np.array([168,92,255])/255*w; hot=(np.exp(-((u-.09)/.06)**2)*.35)[...,None]; save('fx_aurora',C+(1-C)*hot,a*.95)
def prom():
    # a loop of glowing gas over the horizon of a star, 256x192
    W,H=256,192; X,Y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H); n=noise((H,W),4.2,901,2); m=noise((H,W),3.8,902,4); a=0
    x=X+(n-.5)*.16; y=Y+(m-.5)*.10
    for k,(rx,ry,w,s) in enumerate([(.74,.80,.035,1),(.68,.72,.028,.8),(.80,.86,.022,.55),(.60,.62,.022,.6),(.5,.5,.016,.35)]):
        r=np.hypot(x/rx,y/ry); a=a+s*np.exp(-np.abs(r-1)/(w*(1.3+1.2*m)))*(.35+1.3*np.clip(np.roll(m,k*37,1)-.18,0,1))
    a=a+.16*np.exp(-np.abs(np.hypot(X/.70,Y/.74)-1)/.16); a*=ss(0,.05,Y)*ss(1,.9,np.abs(X))*ss(1,.94,Y); t=np.clip(.36+.5*a,0,1); save('fx_prom',ramp(t,FIRE),np.clip(a,0,1))
def lamp():
    # headlight beam, lamp at the left middle: 288x256, reaches x=1; alpha = light
    W,H=288,256; X,Y=np.meshgrid((np.arange(W)+.5)/W,((np.arange(H)+.5)/H-.5)*H/W); r=np.hypot(X,Y); an=np.abs(np.arctan2(Y,X)); n=noise((H,W),3.4,951,2); a=(.62*np.exp(-(an/.20)**2)+.38*np.exp(-(an/.36)**2))*(1-ss(0,1,r))**.9*(.86+.28*n)*ss(.0,.05,r+.03)*ss(.56,.42,an)
    a=a*ss(1,.9,np.abs(Y)/(H/W/2)); save('fx_lamp',np.ones((H,W,3))*np.array([1,.93,.78]),a)
def ring():
    # pressure wave: thin bright front, soft inside; 256
    N=256; y,x=np.mgrid[0:N,0:N]; dx=x-N/2+.5; dy=y-N/2+.5; r=np.hypot(dx,dy)/(N/2); an=(np.arctan2(dy,dx)/2/np.pi%1); s=noise((64,512),2.6,971,3); m=ndi.map_coordinates(s,[r*40,an*512],order=1,mode='wrap'); u=.94-r; a=(np.exp(-(u/.018)**2)*.9+ss(0,.02,u)*np.exp(-np.clip(u,0,1)/.09)*.42)*(.55+.9*(m-.05)); save('fx_ring',np.ones((N,N,3))*np.array([1,.97,.92]),a*ss(1,.97,r))
    # the same front seen edge-on, for the string of bow waves behind a supersonic drill: 48x160, bulge to the right
    W,H=48,160; X,Y=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H*2-1); u=(.12+.78*np.sqrt(np.clip(1-Y*Y,0,1)))-X; m=noise((H,W),2.8,972,2); a=(np.exp(-(u/.05)**2)*.85+ss(0,.03,u)*np.exp(-np.clip(u,0,1)/.2)*.4)*(.5+m)*ss(1,.55,np.abs(Y)); save('fx_arc',np.ones((H,W,3))*np.array([.95,.98,1]),a)
def bits():
    # atlas 8 x 32 px cells, 2 rows (row 2 = streaks 64 wide): 0 flake soft, 1 flake crystal, 2 far flake (out of focus), 3 ash scrap a, 4 ash scrap b, 5 ember, 6 spore, 7 star | 0-1 rain, 2-3 spark, 4-5 speed line, 6 drop, 7 glint
    N=32; y,x=np.mgrid[0:N,0:N]; x=(x-15.5)/16; y=(y-15.5)/16; r=np.hypot(x,y); an=np.arctan2(y,x); W3=np.ones((N,N,3)); L=[];A=[]; ad=lambda c,a:(L.append(W3*np.array(c) if not isinstance(c,np.ndarray) or c.ndim<3 else c),A.append(a))
    n=noise((N,N),4,991,2); ad((1,1,1),ss(.95,.05,r+(n-.5)*.7)**1.2)
    arm=np.abs(((an/(np.pi/3)+.5)%1)-.5)*np.pi/3; w=r*np.sin(arm); a=np.exp(-(w/.07)**2)*ss(.92,.8,r)+.8*np.exp(-((r-.45)/.07)**2)*(arm<.32)+ss(.3,.1,r); ad((1,1,1),np.clip(a*.95+.35*np.exp(-r*r*3),0,1))
    ad((1,1,1),.55*ss(.95,.7,r)*(.7+.3*r))
    for s in (1,2): n=noise((N,N),4.2,992+s,2); d=ss(.0,.10,.60+(n-.5)*1.7-np.hypot(x*(1+.5*s-.5),y*1.3)); g=.34+.5*noise((N,N),2.4,995+s,2)-.12*(x+y); ad(np.dstack([g,g*.95,g*.92]),d)
    c=np.exp(-(r/.2)**2); ad(ramp(np.clip(.42+.6*c,0,1),FIRE),np.clip(c+.42*np.exp(-r*3.6)*ss(1,.7,r),0,1)); c=np.exp(-(r/.24)**2); ad((1,1,1),np.clip(.85*c+.35*np.exp(-r*3)*ss(1,.7,r),0,1)); a=np.exp(-(r/.13)**2)+.35*np.exp(-r*5)*ss(1,.6,r)+.3*(np.exp(-(x/.04)**2-(y/.4)**2)+np.exp(-(y/.04)**2-(x/.4)**2)); ad((1,1,1),np.clip(a,0,1)*ss(1,.8,r))
    X,Y=np.meshgrid((np.arange(64)+.5)/64,(np.arange(32)+.5)/16-1)
    def two(c,a):
        for q in (0,1): L.append((np.ones((32,64,3))*np.array(c) if np.ndim(c)<2 else c)[:,q*32:q*32+32]); A.append(a[:,q*32:q*32+32])
    two((1,1,1),np.exp(-(Y/.10)**2)*ss(0,.7,X)*ss(1,.95,X)*.8+np.exp(-((X-.93)/.03)**2-(Y/.14)**2)*.3)
    w=.07+.15*X**2; a=np.exp(-(Y/w)**2)*X**1.3*ss(1,.94,X)+.45*np.exp(-(Y/.5)**2-((X-.88)/.13)**2)*ss(1,.9,X); c=np.clip(np.exp(-(Y/(w*.55))**2)*X*1.3,0,1); two(np.dstack([c,c,c]),np.clip(a,0,1))
    two((1,1,1),np.exp(-(Y/.35)**2)*np.sin(X*np.pi)**1.5)
    zz=np.sqrt(np.clip(1-(r/.8)**2,0,1)); hl=np.exp(-((x+.28)**2+(y+.32)**2)/.02)+.45*np.exp(-((x-.25)**2+(y-.33)**2)/.05); g=.35+.45*(1-zz); ad(np.dstack([.45*g+hl,.78*g+hl,1.05*g+hl]),ss(.84,.74,r)*(.62+.38*(1-zz)+hl)); ad((1,1,1),np.clip(np.exp(-r*4)*ss(1,.7,r),0,1))
    save('fx_bits',strip(L,8),strip(A,8))
ALL=[smoke,fire,mush,flame,vapor,bow,sun,moon,aurora,prom,lamp,ring,bits]
for f in ALL:
    if len(sys.argv)<2 or f.__name__ in sys.argv[1:]: f()
