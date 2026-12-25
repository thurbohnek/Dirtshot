"""Ember and Titan: far and near land for each biome, 1024x512, seamless left-right, ground line row 400.  python3 pa_land.py [ember_0_0 titan_1_2 ...]  = planet_layer_biome
A height field is lit with pa_lib.shade and seen from the front, slightly from above; dust and distance come from the haze."""
from pa_lib import *
W=102.4; NX=1536; U=W/NX; SS=2
class Land:
    def __init__(s,seed,LY,tilt): s.seed=seed; s.LY=LY; s.ny=int(LY/U); s.t=math.radians(tilt); s.x=np.arange(NX,dtype=np.float32)*U; s.y=np.arange(s.ny,dtype=np.float32)*U; s.X,s.Y=np.meshgrid(s.x,s.y); s.e=s.Y/LY; s.k=0; s.em=np.zeros((s.ny,NX,3),np.float32); s.plumes=[]
    def n(s,long,short,beta=1.8,ax=1.,ay=1.): s.k+=1; return noise(s.seed*100+s.k,s.ny,NX,s.LY,W,long,short,beta,ax,ay)
    def dx(s,x0): return (s.X-x0+W/2)%W-W/2
    def ridged(s,long,short,beta=2.): return 1-np.abs(s.n(long,short,beta))*.8
    def cone(s,x0,y0,R,H,cr=.12,lava=0,rough=1.,p=1.5):
        """volcano: concave flanks with gullies, a crater, streams of lava"""
        dx,dy=s.dx(x0),s.Y-y0; d=np.hypot(dx,dy)/R; wob=s.n(R*.8,R*.08,1.6); th=np.arctan2(dy,dx); gu=np.sin(th*17+wob*1.6)*.5+np.sin(th*31+wob*2.2)*.3; z=H*np.clip(1.06-d+.018*wob,0,None)**p; z=z*(1+.05*gu*sm(cr,.4,d)*rough); rim=H*(1.06-cr)**p; z=np.where(d<cr,rim-(cr-d)*H*.9,z)
        if lava:
            r=np.random.default_rng(s.seed+7)
            for q in range(lava):
                a0=-math.pi/2+r.uniform(-1.15,1.15); a=a0+.16*np.sin(d*9+q*2)+.10*wob*d; w=(.012+.012*r.random())/np.maximum(d,.08); m=np.exp(-((((th-a+math.pi)%(2*math.pi))-math.pi)/w)**2)*sm(cr*.7,cr*1.1,d)*(1-sm(.55,r.uniform(.75,1.05),d))
                s.em=s.em+m[...,None]*lerp((.95,.34,.05),(.55,.07,.01),sm(.08,.8,d)); z=z-m*H*.012
            s.em=s.em+(np.exp(-((d-cr*.8)/(cr*.5))**2)*.35)[...,None]*np.array([1.,.25,.03])
        return z
    def dunes(s,wl,H,warp=.8,sharp=.72):
        """wind-blown dunes: long soft windward side, short steep lee side"""
        ph=(s.X*2/W*round(W/wl/2)+s.Y/wl*.9+warp*.35*s.n(wl*3,wl*.9,2.)+.02*s.n(wl,.3,1.4)); f=(ph%1.); z=np.where(f<sharp,(f/sharp)**1.25,((1-f)/(1-sharp))**.9); return H*z*np.clip(.75+.35*s.n(wl*4,wl*1.5,2.),.15,1.5)
    def render(s,name,H,c,haze,a0,a1,low=(0.,1.),el=30,az=-150,sat=1.05,con=1.05,calm=.9,spec=0.,gloss=20,rough=None,sun=(1.45,1.16,.86),sky=(.36,.40,.50),gain=1.,ao=1.,soft=1.4):
        H=H.astype(np.float32); f0=sm(.0,.075,s.e+.012*s.n(12,2)); H=H*f0-1.6*(1-f0)     # the front edge always dips below the ground line
        if soft: H=gf(H,soft,mode=('nearest','wrap'))
        C=shade(H,c,U,el=el,az=az,sun=sun,sky=sky,wrapy=False,maxd=220,steps=52,spec=spec,gloss=gloss,rough=rough,emi=None,ao=ao); hz=lin(haze); f=np.clip(a0+a1*s.e+low[0]*np.clip(1-H/low[1],0,1),0,1); C=lerp(C,hz,f); C=C+s.em*(1-.55*f)[...,None]; C=srgb(C)
        v=H*math.cos(s.t)+s.Y*math.sin(s.t); M=np.maximum.accumulate(v,0); h,w=512*SS,1024*SS; tgt=(400*SS-.5-np.arange(h))/(10.*SS); cx=((np.arange(w)+.5)/w*NX-.5); xi=np.floor(cx).astype(int)%NX; fx=(cx-np.floor(cx))[None]
        im=np.zeros((h,w,4),np.float32)
        for q in range(w):
            for xx,wt in((xi[q],1-fx[0,q]),((xi[q]+1)%NX,fx[0,q])):
                col=M[:,xx]; i=np.searchsorted(col,tgt); ok=i<s.ny; j=np.minimum(i,s.ny-1); im[:,q,:3]+=wt*C[j,xx]; im[:,q,3]+=wt*ok
        a=im[...,3]; low_=np.median(im[int(372*SS):int(388*SS),:,:3].reshape(-1,3),0)
        # premultiplied down-scaling, plumes behind the ridge line, then the soft foot below the ground line
        rgb=im[...,:3]*a[...,None]; b=lambda q:q.reshape(512,SS,1024,SS,-1).mean((1,3)); rgb=b(rgb); a=b(a[...,None])[...,0]
        for px,pz,ph_,pw,pc,al,lean in s.plumes:
            P,A=plume(s.seed+int(px*3),px,pz,ph_,pw,pc,al,lean); k=(A*(1-a))[...,None]; rgb=rgb+P*k; a=a+k[...,0]
        c_=rgb/np.maximum(a,1e-4)[...,None]; R=np.arange(512)[:,None]; t=sm(366,398,R)[...,None]; c_=c_*(1-t)+low_*t; m=c_[200:380].mean((0,1)); c_=np.where(c_>0,m+(c_-m)*calm,0); a=np.where(R>400,1,a)*np.clip((508-R)/72,0,1)
        o=grade(Image.fromarray((np.clip(np.dstack([c_,a]),0,1)*255+.5).astype(np.uint8),'RGBA'),con,sat,35,gain); o.save(OUT+name+'.png'); print(name,'low','#%02x%02x%02x'%tuple(int(q*255) for q in low_),flush=True)
def plume(seed,px,pz,h,w,col,al,lean):
    """smoke column: px,pz foot in units, h height, w width at the top; returns colour and alpha pictures"""
    n1=noise(seed,512,1024,51.2,W,9,.35,1.9); n2=noise(seed+1,512,1024,51.2,W,16,3,2.); y,x=np.mgrid[0:512,0:1024]/10.; z=40-y-pz; k=np.clip(z/h,0,1); cx=px+lean*k**1.4+.9*n2*k; ww=(.10+.90*k**.75)*w; d=(((x-cx)+W/2)%W-W/2)/ww; a=np.clip(1.15-d*d+.55*n1*(.35+k),0,1)*sm(0,.4,z)*(1-sm(.45,1.,k))*np.clip((40-z-pz)/3,0,1); l=np.clip(.62-.30*d+.22*np.roll(n1,(4,5),(0,1))-.1*n1,.2,1.15); base=lin(col); c=base*(l[...,None]*1.25); return srgb(c),np.clip(a*al,0,1)
A=lin
def rockcol(s,H,a,b,strat=None,k=1.):
    gy,gx=np.gradient(H,U); sl=np.hypot(gx,gy); m=s.n(14,.5,1.5); c=lerp(A(a),A(b),np.clip(.5+.28*m*k,0,1)); return c,sl,m
HZ=dict(ember=('#b8735c','#a7604c'),titan=('#dfae6c','#d29c58'))
def ember_0_0():  # ash country: two sleeping cones far out
    s=Land(1,95,6.5); e=s.e; H=e**1.2*(6+2.2*s.n(50,14))+1.6*s.ridged(24,1.4)*e**.7-1.5; H=np.maximum(H,s.cone(70,66,25,24,.11,2)); H=np.maximum(H,s.cone(24,80,17,14.5,.14)); H=H+.12*s.n(5,.5,1.4); c,sl,m=rockcol(s,H,'#3f3231','#7b6459'); c=lerp(c,A('#8a4a38'),.45*sm(.4,1.4,m)); s.plumes=[(70,30,17,6,'#7b5650',.72,9)]; s.render('ember_hills0_b0',H,c,HZ['ember'][0],.34,.30,(.25,9),ao=1.2)
def mesa(s,k,lev,edge=.10,seedl=(40,3)):
    n=s.n(*seedl,2.1); z=0
    for t,h in lev: z=z+h*sm(t-edge,t+edge,n+k)
    return z,n
def strata(s,H,cols,wl=1.1):
    z=H/wl+.12*s.n(30,8,2.); i=np.floor(z).astype(int); r=np.random.default_rng(3); pal=np.array([A(q) for q in cols]); idx=r.integers(0,len(cols),200); f=sm(.75,1.,z-i)[...,None]; return pal[idx[i%200]]*(1-f)+pal[idx[(i+1)%200]]*f
def ember_0_1():  # red desert: table mountains
    s=Land(2,95,6.5); e=s.e; z,n=mesa(s,-1.35+e*1.5,[(.45,4.5),(.75,3.5),(1.0,4.)],.11,(46,3.5)); H=e*4.5+z*(.6+.6*e)-1.+.5*s.n(18,3)*e+.05*s.n(4,.5,1.6); c=strata(s,H,['#a04a2c','#c2693f','#8a3b26','#d08a5c','#b05633']); gy,gx=np.gradient(H,U); sl=np.hypot(gx,gy); c=lerp(A('#c0683e'),c,sm(.35,.9,sl)); c=c*(1+.10*s.n(6,.3,1.2))[...,None]; s.render('ember_hills0_b1',H,c,HZ['ember'][0],.36,.30,(.18,8))
def ember_0_2():  # basalt plateaus with columns and a broken skyline
    s=Land(3,95,6.5); e=s.e; z,n=mesa(s,-1.15+e*1.35,[(.35,4.5),(.7,4.),(1.,4.5)],.07,(40,3)); col=s.n(1.6,.5,.6,1.,5.); H=e*4+z*(.6+.6*e)-1.+.08*col*sm(.5,3,z)+.5*s.n(9,1.,1.8)*sm(1,5,z); c,sl,m=rockcol(s,H,'#2f282c','#64534f'); c=c*(1-.25*sm(.4,1.,col)*sm(.6,1.5,sl))[...,None]; s.plumes=[(18,17,18,5,'#74524d',.45,8)]; s.render('ember_hills0_b2',H,c,HZ['ember'][0],.40,.28,(.22,8),ao=1.2)
def ember_0_3():  # the volcano itself
    s=Land(4,95,6.5); e=s.e; H=e**1.1*5+2.4*s.ridged(18,1.)*e**.6-1.6; H=np.maximum(H,s.cone(52,60,38,24,.10,5,1.3,1.4)); H=np.maximum(H,s.cone(96,72,18,14,.13,1)); H=H+.14*s.n(5,.4,1.4); c,sl,m=rockcol(s,H,'#2e2527','#66504b'); s.plumes=[(51.5,28.,13,8,'#6b4640',.9,7),(53,28.5,8,4,'#b8643c',.3,5)]; s.render('ember_hills0_b3',H,c,HZ['ember'][0],.28,.30,(.24,9),ao=1.3)
def ember_1_0():  # ash hills with boulders and small cinder cones
    s=Land(5,62,11); e=s.e; H=e*6+(.8+2.2*e)*s.n(40,12,2.4)-.8; H=np.maximum(H,s.cone(30,40,13,11,.16)); H=np.maximum(H,s.cone(80,50,10,10,.18)); H=H+.10*s.n(4,.5,1.4); c,sl,m=rockcol(s,H,'#453836','#7f6a5f'); c=np.ascontiguousarray(c); z_=stones_land(s,H,c,520,['#3a2f30','#5d4b47','#6f4a3c']); s.render('ember_hills1_b0',H,c,HZ['ember'][1],.16,.24,(.12,4),ao=1.2)
def stones_land(s,H,c,n,cols,smin=3,smax=15,**k): h=H/U; stones(h,c,n,smin,smax,cols,s.seed,2.6,1.,.3,**k); H[:]=h*U
def ember_1_1():  # red dunes
    s=Land(6,62,11); e=s.e; H=e*7+s.dunes(17,3.6)*(.5+.8*e)+1.2*s.n(50,20,2.5)*e-.8; rip=.018*np.sin(s.Y*9+s.X*2*np.pi*20/W+2.5*s.n(9,2)); H=H+rip; c=lerp(A('#8b4530'),A('#b56c4c'),np.clip(.5+.2*s.n(12,1.,1.5),0,1)); s.render('ember_hills1_b1',H,c,HZ['ember'][1],.14,.24,(.08,3),el=24)
def cells(s,n,sx,sy,warp=0.):
    f,e,i=vor(s.seed,n,s.ny,warp,sx,sy,NX); return f,e,i
def ember_1_2():  # columnar basalt
    s=Land(7,62,11); e=s.e; n_=5200; f,ed,i=cells(s,n_,W/60,1.); base=e*5+4.6*sm(-.2,.9,s.n(28,7,2.2)+e*.9-.35)*(.5+.9*e)+1.8*sm(.7,1.4,s.n(16,5,2.))-.8; r=np.random.default_rng(2); cnt=np.bincount(i.ravel(),minlength=n_); q=np.bincount(i.ravel(),base.ravel(),n_)/np.maximum(cnt,1)+r.normal(0,.16,n_); H=q[i]-.12*(1-sm(0,.0016,ed)); H=H*.92+.08*base; c=lerp(A('#3a3033'),A('#75625b'),np.clip(r.random(n_)[i]*.7+.12*s.n(6,.5,1.4)+.15,0,1)); s.render('ember_hills1_b2',H,c,HZ['ember'][1],.14,.24,(.12,4),ao=1.1,soft=.7)
def ember_1_3():  # lava field: black crags, glowing channels
    s=Land(8,62,11); e=s.e; m=s.n(26,5,2.1); H=e*5.5+1.9*np.abs(m)**.8*(.7+1.1*e)+1.1*s.ridged(9,.7,1.8)*sm(.1,.7,np.abs(m))-1.; ch=np.exp(-(m/.15)**2)*sm(.02,.12,e)*(1-sm(.8,.95,e)); c,sl,mm=rockcol(s,H,'#2a2325','#5f4a45'); w=np.clip(.75+.25*s.n(3,.4,1.2),0,1); s.em=(ch*w)[...,None]*lerp((.9,.13,.015),(1.,.55,.12),ch*w)+(np.exp(-(m/.40)**2)*.12*sm(.02,.12,e)*(1-sm(.8,.95,e)))[...,None]*np.array([1.,.2,.03]); H=H-.2*ch+.08*s.n(3,.4,1.4); s.plumes=[(77,13,13,4,'#7a5148',.4,6)]; s.render('ember_hills1_b3',H,c,HZ['ember'][1],.12,.22,(.10,3),ao=1.2)
TS=dict(sun=(1.12,.92,.62),sky=(.58,.50,.38))
def titan_0_0():  # endless dune sea in the haze
    s=Land(11,95,6.5); e=s.e; H=e*8+s.dunes(26,5.)*(.35+.9*e)+2.*s.n(60,25,2.5)*e-1.; H=np.maximum(H,e*7+9*np.clip(s.ridged(34,4.,2.4)-.55,0,1)*sm(.7,1.,e)*1.2); c=lerp(A('#8e6236'),A('#b78a50'),np.clip(.5+.2*s.n(14,1.,1.5),0,1)); s.render('titan_hills0_b0',H,c,HZ['titan'][0],.42,.32,(.2,8),el=26,**TS)
def lakes(s,H,lev,c,col,wet=1.):
    m=sm(lev+.06,lev-.02,H); H2=np.maximum(H,lev); return H2,lerp(c,A(col),m),m
def titan_0_1():  # tar flats: black lakes between low hills
    s=Land(12,95,7.5); e=s.e; H=e**1.3*9+(1.2+2.6*e)*s.n(34,5,2.2)-1.+.1*s.n(4,.4,1.4); H=np.maximum(H,e*5+9*np.clip(s.ridged(34,4.,2.4)-.5,0,1)*sm(.6,.95,e)*1.3); c,sl,m=rockcol(s,H,'#4a372a','#866444'); H,c,l=lakes(s,H,2.4,c,'#1a1310'); s.em=(l*(.02+.16*e))[...,None]*A('#e8b878'); s.render('titan_hills0_b1',H,c,HZ['titan'][0],.30,.40,(.0,6),**TS)
def titan_0_2():  # water-ice mountains, dusted with tholin
    s=Land(13,95,6.5); e=s.e; r_=s.ridged(36,.8,2.05); H=e**1.05*(5+11*r_+3*s.n(50,18,2.4))-1.5; H=np.maximum(H,-2); H=19*np.tanh(H/19)+.1*s.n(3,.3,1.2); c,sl,m=rockcol(s,H,'#a9b4b6','#dfe5e2'); c=lerp(c,A('#c08a50'),.8*sm(.85,.35,sl+.18*m)); s.render('titan_hills0_b2',H,c,HZ['titan'][0],.32,.34,(.24,8),el=28,**{**TS,'sky':(.50,.48,.44)})
def flows(s,x0,y0,R,z,c,col,seed,n=5,crest=.14):
    dx,dy=s.dx(x0),s.Y-y0; d=np.hypot(dx,dy)/R; th=np.arctan2(dy,dx); r=np.random.default_rng(seed); w_=s.n(R*.5,R*.05,1.7); m=np.zeros_like(d)
    for q in range(n): a=-math.pi/2+r.uniform(-1.3,1.3)+.14*np.sin(d*8+q)+.12*w_*d; w=r.uniform(.035,.075)/np.maximum(d,.12)*(1+.9*d); e_=r.uniform(.6,1.05); m=np.maximum(m,np.exp(-(np.abs(((th-a+math.pi)%(2*math.pi))-math.pi)/w)**4)*(1-sm(e_-.12,e_,d)))
    m=np.maximum(m,1-sm(crest,crest+.07,d+.03*w_)); return z+m*.35,lerp(c,A(col),.85*m)
def titan_0_3():  # cryovolcano: a wide dome with frozen flows and a cold plume
    s=Land(14,95,6.5); e=s.e; H=e**1.1*6+2.6*s.ridged(22,1.2)*e**.7-1.6; H=np.maximum(H,s.cone(48,62,42,25,.10,0,.7,1.25)); H=np.maximum(H,s.cone(98,74,20,12,.15,0,.7,1.25)); H=H+.12*s.n(4,.4,1.3); c,sl,m=rockcol(s,H,'#5b4a40','#94796040'[:7]); H,c=flows(s,48,62,42,H,c,'#dfe9ea',4,6); H,c=flows(s,98,74,20,H,c,'#d3dfe1',5,4); H=gf(H,2.2,mode=('nearest','wrap')); s.plumes=[(48,28,11,4.5,'#f1e3c8',.8,-6)]; s.render('titan_hills0_b3',H,c,HZ['titan'][0],.32,.32,(.22,8),**TS)
def titan_1_0():
    s=Land(15,62,11); e=s.e; H=e*7+s.dunes(21,4.4,1.)*(.45+.8*e)+1.4*s.n(50,20,2.5)*e-.8+.016*np.sin(s.Y*8+s.X*2*np.pi*16/W+2.5*s.n(9,2)); c=lerp(A('#85562b'),A('#b5844a'),np.clip(.5+.2*s.n(12,1.,1.5),0,1)); s.render('titan_hills1_b0',H,c,HZ['titan'][1],.20,.28,(.08,3),el=24,**TS)
def titan_1_1():
    s=Land(16,62,12); e=s.e; H=e**1.1*7+(1.+1.7*e)*s.n(26,3,2.1)-.6+.07*s.n(3,.4,1.4); c,sl,m=rockcol(s,H,'#3e3027','#745842'); c=np.ascontiguousarray(c); stones_land(s,H,c,260,['#6a5443','#8d857a','#3a2e27']); H,c,l=lakes(s,H,1.9,c,'#120d0b'); s.em=(l*(.01+.16*e))[...,None]*A('#e2ae6a'); s.render('titan_hills1_b1',H,c,HZ['titan'][1],.10,.32,(.0,3),**TS)
def titan_1_2():  # broken ice: tilted blocks
    s=Land(17,62,11); e=s.e; n_=150; f,ed,i=cells(s,n_,W/62,1.,.04); r=np.random.default_rng(5); gx,gy,l=r.normal(0,.16,n_),r.normal(-.05,.13,n_),r.random(n_); cx_=np.zeros(n_); cy_=np.zeros(n_); o_=np.argsort(f.ravel())[::-1]; cx_[i.ravel()[o_]]=s.X.ravel()[o_]; cy_[i.ravel()[o_]]=s.Y.ravel()[o_]; dX=(s.X-cx_[i]+W/2)%W-W/2; dY=(s.Y-cy_[i]+s.LY/2)%s.LY-s.LY/2; up=sm(-.4,1.1,s.n(30,8,2.2)+e*.8-.2); H=e*5+up*(1.+4.2*l[i]*(.5+.8*e)+gx[i]*np.clip(dX,-6,6)+gy[i]*np.clip(dY,-6,6))-.7+.10*s.n(4,.4,1.4)-.35*(1-sm(0,.004,ed)); H=gf(H,1.); c,sl,m=rockcol(s,H,'#9fb0b6','#e2e9e8'); c=lerp(c,A('#bd8850'),.75*sm(.62,.2,sl+.2*m)); c=lerp(c,A('#6f93a0'),.45*sm(1.2,2.6,sl)); s.render('titan_hills1_b2',H,c,HZ['titan'][1],.15,.26,(.12,3),**{**TS,'sky':(.50,.49,.46)})
def titan_1_3():
    s=Land(18,62,11); e=s.e; H=e*5.5+(1.+2.*e)*s.n(28,6,2.2)+.9*s.ridged(9,.8,1.8)-1.2; H=np.maximum(H,s.cone(26,38,15,11.5,.16,0,.8,1.2)); H=np.maximum(H,s.cone(84,46,11,10.5,.2,0,.8,1.2)); c,sl,m=rockcol(s,H,'#50413a','#8c7460'); H,c=flows(s,26,38,15,H,c,'#dce7e8',6,6,.18); H,c=flows(s,84,46,11,H,c,'#dce7e8',9,5,.22); H=H+.07*s.n(3,.4,1.4); s.plumes=[(26,17.5,14,3,'#f3e6cd',.65,-5)]; s.render('titan_hills1_b3',H,c,HZ['titan'][1],.15,.26,(.08,3),**TS)
if __name__=='__main__':
    for n in sys.argv[1:] or [f'{p}_{l}_{b}' for p in('ember','titan') for l in(0,1) for b in range(4)]:
        try: globals()[n]()
        except Exception: import traceback; traceback.print_exc()
