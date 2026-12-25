"""Glacia and Gemini: far and near hills (1024x512, ground line y=400, seamless).  python3 tw_land.py g00 g10 ... = <planet g|m><layer 0 far|1 near><biome>"""
from plants import *
from land import pn2
from mats import vor
from PIL import Image
TMP=os.environ.get('GFXTMP','/tmp/pb/tmp')+'/'; os.makedirs(TMP,exist_ok=True); W=102.4; NX,NY=1024,480
A=lambda c:np.array(lin(c)); F=lambda v:np.clip(v,0,1)[...,None]; S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ridged(seed,LY,lo,octs=6,gain=2.,ax=1.):
    """ridged multifractal, periodic in x: 0..~1"""
    H=0; w=1.; amp=1.; tot=0
    for k in range(octs):
        l=lo/2**k; n=pn2(seed+k,NX,NY,W,LY,l*1.5,l*.6,1.,ax); s=(1-np.minimum(np.sqrt(n*n+.012)*.8,1))**1.6; H=H+amp*w*s; tot+=amp; w=np.clip(s*gain,0,1)*w**.3; amp*=.5
    return H/tot
class Land:
    def __init__(q,LY,tilt,haze,h=(.5,.2,.22,9.,-3.),sunc=(1,.93,.80),sune=4.2,sky=(.62,.78,1.),skye=.75,sunr=(56,-48),samples=22):
        bl.reset(samples); q.LY=LY; q.tilt=D(tilt); q.hc=lin(haze); q.h=h; q.x=np.arange(NX)*W/NX; q.y=np.linspace(0,LY,NY); q.e=(q.y/LY)[:,None]; bl.world(sky,skye); bl.sun((D(sunr[0]),0,D(sunr[1])),sune,.02,sunc)
    def hz(q,g,p):
        """distance haze, thicker low down"""
        s=g.n('SeparateXYZ',i0=p).node; a,b,l,z0,z1=q.h; f=g.ma('ADD',a,g.ma('MULTIPLY',g.ma('DIVIDE',s.outputs[1],q.LY),b)); f=g.ma('ADD',f,g.ma('MULTIPLY',g.ramp(s.outputs[2],z0,z1),l),clamp=True); e=g.n('Emission',Color=q.hc,Strength=1.); m=g.n('MixShader',i0=f); g.t.links.new(g.b.outputs[0],m.node.inputs[1]); g.t.links.new(e,m.node.inputs[2]); g.t.links.new(m,g.o.inputs[0]); return g.m
    def ground(q,H,c,rough=.95,spec=.1):
        q.H=H; g=N('land'); p=g.pos(); g.bs(Base_Color=g.n('Attribute',0,_p=dict(attribute_name='c')),Roughness=rough); g.b.inputs['Specular IOR Level'].default_value=spec; q.hz(g,p); X=np.concatenate([q.x-W,q.x,q.x+W]); GX,GY=np.meshgrid(X,q.y); sel=(X>-14)&(X<W+14); T=lambda v:np.concatenate([v]*3,1)[:,sel]
        o=mesh('land',np.stack([GX[:,sel],GY[:,sel],T(H)],-1).reshape(-1,3),gridf(NY,sel.sum())[:,::-1],g.m); attr(o,'c',T(np.broadcast_to(c,(NY,NX,3))).reshape(-1,3)); return o
    def put(q,o,i,j,rot,sc,dz=0.):
        for k in(-1,0,1):
            xx=q.x[i]+k*W
            if -12<xx<W+12: inst(o,(xx,q.y[j],q.H[j,i]+dz),rot,sc)
    def crystal(q,a,b,seed=0,rough=.40,em=.05,tint=None):
        """a pointed six-sided prism standing on z=0, height 1; dark foot, light tip"""
        g=N('cry%d'%seed); ob=g.obj(); z=g.n('SeparateXYZ',2,i0=ob); r=g.n('ObjectInfo',5); c=g.mix(g.ramp(g.ma('ADD',z,g.ma('MULTIPLY',g.ma('SUBTRACT',g.noise(5,3,.6,ob),.5),.5)),.05,1.),a,b); c=g.mix(g.ma('MULTIPLY',r,.7),c,tint or b); g.bs(Base_Color=c,Roughness=rough,Metallic=.35,Emission_Color=c,Emission_Strength=em); g.b.inputs['Specular IOR Level'].default_value=.8; q.hz(g,g.pos()); return crygeo(seed,g.m)
    def done(q,name,con=1.08,sat=1.10,gain=1.):
        d=300; t=q.tilt; bl.ortho(W,rot=(D(90)-t,0,0),loc=(W/2,-d*math.cos(t),d*math.sin(t)+(256-112)/10./math.cos(t))); bpy.context.scene.camera.data.clip_end=900; f=TMP+name+'.png'; bl.render(f,1024,512); post(name,con,sat,gain)
def crygeo(seed,mt,k=6):
    r=np.random.default_rng(seed+5); an=np.arange(k)*2*math.pi/k+r.normal(0,.12,k); rr=.16*(1+r.normal(0,.12,k)); v=[]
    for z,s in((-.25,.85),(.0,.92),(1.,1.)):
        zz=np.full(k,z) if z<1 else .70+r.uniform(-.09,.09,k); v+=[(rr[i]*s*math.cos(an[i]),rr[i]*s*math.sin(an[i]),zz[i]) for i in range(k)]
    tx,ty=r.normal(0,.03,2); v+=[(tx,ty,1.)]*k; o=mesh('cry',v,gridf(4,k,True)[:,::-1],mt,False); o.data.polygons.foreach_set('use_smooth',np.zeros(len(o.data.polygons),bool)); o.location=(0,900,0); return o
def cluster(q,ps,i,j,s,r,n=(3,8),lean=.5,dz=-.05):
    for k in range(r.integers(*n)):
        a=r.random()*6.28; l=r.random()*lean; h=s*(1. if k==0 else r.uniform(.3,.75)); di=int(math.cos(a)*s*.22*(k>0)*NX/W); q.put(ps[r.integers(len(ps))],(i+di)%NX,j,(l*math.sin(a),l*math.cos(a)*(1 if k else .3),a),(h*r.uniform(.8,1.3),)*2+(h,),dz*s)
def post(name,con,sat,gain):
    im=grade(Image.open(TMP+name+'.png'),con,sat,40,gain); a=np.asarray(im).astype(float); R=np.arange(512)[:,None]; low=np.median(a[360:392,:,:3].reshape(-1,3),0); t=np.clip((R-372)/30,0,1)[...,None]; a[...,:3]=a[...,:3]*(1-t)+low*t; a[...,3]=np.where(R>400,255,a[...,3])*np.clip((508-R)/70,0,1); Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(OUT+name+'.png'); print('DONE',name,flush=True)
def slope(H,q): gy,gx=np.gradient(H,q.y,q.x); return np.hypot(gx,gy)
def dunes(q,seed,wl,h,sharp=.8,warp=.55):
    """wind dunes: long gentle windward side, short slip face"""
    X=np.broadcast_to(q.x,(NY,NX)); Y=q.y[:,None]; w=pn2(seed,NX,NY,W,q.LY,90,34,2.6); k=round(W/wl); p=(X/W*k+warp*w+Y/wl*.55)%1; t=np.where(p<sharp,p/sharp,(1-p)/(1-sharp)); t=np.where(p<sharp,t*t*(1.6-.6*t),t**1.15*(1.-.0*t)); return h*t*(.55+.45*S(-1.2,1.2,pn2(seed+1,NX,NY,W,q.LY,60,16,2.)))
# ---------------------------------------------------------------- Glacia
ICY=dict(sunc=(1,.94,.84),sune=2.7,sky=(.42,.66,1.),skye=.52,sunr=(66,-56))
def snowrock(q,H,seed,line=.9,dark='#39485e',light='#66758a',blue=.0):
    s=slope(H,q); m=pn2(seed,NX,NY,W,q.LY,10,.5,1.2); r=S(line-.12,line+.22,s+.16*m); r[:12]=0; c=A('#eef4fa')+(A(dark)+(A(light)-A(dark))*F(.5+.35*m)-A('#eef4fa'))*r[...,None]
    return c
def g00():  # ice sheet: a wide ice cap on the horizon, dark rock peaks sticking out of it
    q=Land(120.,6,'#bdd8ea',(.46,.22,.22,8.,-3.),**ICY); r=ridged(201,q.LY,52.); a=pn2(210,NX,NY,W,q.LY,70,30,2.); pk=S(.25,1.3,pn2(211,NX,NY,W,q.LY,50,20,1.5)); H=S(.15,.85,q.e)*(8.5+1.2*a)+pk*S(.35,.7,q.e)*(2+15*r)*.95-2+.10*pn2(212,NX,NY,W,q.LY,6,1.,1.6); q.ground(H,snowrock(q,H,213,.85)); q.done('glacia_hills0_b0',1.12,1.)
def g01():  # snowfields: big soft snow mountains
    q=Land(120.,6,'#c6dcec',(.44,.24,.22,9.,-3.),**ICY); r=ridged(221,q.LY,74.,6,1.6); a=pn2(230,NX,NY,W,q.LY,70,26,2.2); H=S(.05,1.,q.e)*(7+3*a+17*r)-2.5; q.ground(H,snowrock(q,H,231,1.25,'#54657c','#8494a8')); q.done('glacia_hills0_b1',1.12,1.)
def g02():  # glacier: steep needles of rock, ice falls between them
    q=Land(120.,6,'#b2d0e8',(.36,.26,.24,10.,-3.),**ICY); r=ridged(241,q.LY,58.,7,2.); a=pn2(250,NX,NY,W,q.LY,60,24,1.8); H=S(.05,.8,q.e)*(1+2.5*a+25*r**1.15)-2.5; H=24*np.tanh(H/24); q.ground(H,snowrock(q,H,251,1.25,'#2c3a50','#5a6a82')); q.done('glacia_hills0_b2',1.12,1.)
def slab(g,seed):
    from mats import stone
    o=stone(seed,g,.55,.6,3); return o
def icemat(q,a='#5fa9d6',b='#e3f2fb'):
    g=N('ice'); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); f=g.noise(1.2,5,.6,g.pos()); c=g.mix(g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.5)),.35,.75),lin(a),lin(b)); g.bs(Base_Color=c,Roughness=.35,Emission_Color=c,Emission_Strength=.06); g.b.inputs['Specular IOR Level'].default_value=.5; q.hz(g,g.pos()); return g.m
def g10():  # flat ice with pressure ridges: rows of broken, tilted slabs
    q=Land(70.,11,'#bfdcec',(.10,.40,.10,3.,-3.),**ICY); a=pn2(261,NX,NY,W,q.LY,50,14,2.4); _,ed,ii=vor(262,60,.05); 
    from scipy.ndimage import zoom
    ed=zoom(ed,(NY/512,NX/512),order=1); cr=1-S(0,.012,ed); s=.045*pn2(263,NX,NY,W,q.LY,6,.8,1.3,.4); H=a*.55+q.e**1.6*3.2+s-.12*cr-.4; H[0]=-14; m=pn2(264,NX,NY,W,q.LY,24,5,1.6); c=A('#e9f2f8')+(A('#8fc3e0')-A('#e9f2f8'))*F(S(.2,1.2,m)*.75); c=c*(1-F(cr*.6))+A('#4f97c4')*F(cr*.6); q.ground(H,c,.55,.35)
    r=np.random.default_rng(6); im=icemat(q); ps=[slab(im,300+k) for k in range(5)]; X=np.arange(NX)
    for y0,amp,n,sm in((13,3.,75,.8),(30,5.,130,1.5),(50,6,120,2.1)):
        w=pn2(270+int(y0),NX,8,W,8,60,14,1.4)[0]; d=S(-.6,.6,pn2(280+int(y0),NX,8,W,8,50,16,1.2)[0])
        for _ in range(n):
            i=r.integers(NX)
            if r.random()>d[i]: continue
            y=y0+amp*w[i]*.5+r.normal(0,.7); j=int(np.clip(y/q.LY*NY,8,NY-4)); s=sm*r.uniform(.35,1.)*(.5+.5*d[i]); q.put(ps[r.integers(5)],i,j,(r.uniform(-.7,.7),r.uniform(-.9,.9),r.random()*6.28),(s*1.2,s*.55 if r.random()<.6 else s*.9,s),s*.25)
    q.done('glacia_hills1_b0',1.1,1.)
def g11():  # rolling snow with wind marks and a few dark rocks
    q=Land(70.,11,'#c3dbec',(.12,.36,.10,3.,-3.),**ICY); a=pn2(291,NX,NY,W,q.LY,60,18,2.8); H=q.e**1.05*6+a*(.8+2.1*q.e)+dunes(q,292,17.,1.0,.85)*(.4+.6*q.e)+.012*pn2(294,NX,NY,W,q.LY,3,.6,1.,.35)-.8; H[0]=-14; q.ground(H,snowrock(q,H,295,1.15,'#5b6c82','#8a9ab0'))
    r=np.random.default_rng(9); g=N('rk'); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); f=g.noise(2.,6,.65,g.pos()); c=g.mix(g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.8)),.45,.6),g.mix(f,lin('#38465a'),lin('#75849a')),lin('#f0f5fa')); g.bs(Base_Color=c,Roughness=.9); q.hz(g,g.pos()); ps=[slab(g.m,320+k) for k in range(4)]; dn=pn2(296,NX,NY,W,q.LY,20,6,1.6)
    for _ in range(420):
        i,j=r.integers(NX),r.integers(14,NY-6)
        if dn[j,i]<1.15: continue
        s=r.uniform(.25,1.)**1.5*1.7; q.put(ps[r.integers(4)],i,j,(0,0,r.random()*6.28),(s*1.2,s,s*1.1),s*.1)
    q.done('glacia_hills1_b1',1.12,1.)
def g12():  # the front of a glacier: blue broken wall, crevasses on top, rubble at its foot
    q=Land(70.,11,'#b6d6ea',(.08,.36,.10,3.,-3.),**ICY); from scipy.ndimage import zoom,gaussian_filter as gf; Y=q.y[:,None]; w=pn2(331,NX,NY,W,q.LY,60,16,2.); _,e1,i1=vor(332,240,.05,1.,1.6); r=np.random.default_rng(2); z=lambda v,o=1:zoom(v,(NY/512,NX/512),order=o); lev=z(r.random(240)[i1],0); cr=1-S(0,.016,z(e1))
    front=17+3.2*w+2.6*(lev-.5); st=S(0,1.3,Y-front); up=np.clip((Y-front)/40,0,1); H=.25*pn2(333,NX,NY,W,q.LY,8,1.5,1.4)*(1-st)-.5+st*(6.2+1.1*pn2(334,NX,NY,W,q.LY,40,16,1.6)+(2.2*lev-1.1)*np.exp(-up*5)+up*9)-cr*st*2.2*np.exp(-up*2.2); H[0]=-14
    s=slope(gf(H,.8),q); bl_=F(S(.9,2.4,s)); m=pn2(335,NX,NY,W,q.LY,8,.6,1.1); ice=A('#3b8fc4')+(A('#a9dcf2')-A('#3b8fc4'))*F(.5+.4*m); c=A('#eef5fa')*(1-bl_)+ice*bl_; q.ground(H,c,.6,.3); im=icemat(q,'#4b9fd0'); ps=[slab(im,340+k) for k in range(5)]
    for _ in range(330):
        i=r.integers(NX); y=front[NY//4,i]-abs(r.normal(0,2.2))-.6; j=int(np.clip(y/q.LY*NY,5,NY-4)); s_=.25+1.25*r.random()**3; q.put(ps[r.integers(5)],i,j,tuple(r.uniform(-1,1,3)),(s_,s_,s_*1.1),s_*.15)
    q.done('glacia_hills1_b2',1.1,1.)
# ---------------------------------------------------------------- Gemini
ROSY=dict(sunc=(1,.88,.78),sune=3.1,sky=(.66,.56,1.),skye=.62,sunr=(63,-54))
SILV=dict(sunc=(1,.90,.82),sune=2.3,sky=(.62,.56,1.),skye=.48,sunr=(70,-60))
VIO=[('#2f1580','#b58cf5','#7a48dc'),('#4a1f8c','#f59adf','#b94cc4'),('#202c90','#8cc8f8','#5474e0')]
def crys(q,L=VIO,em=.07): return [q.crystal(lin(a),lin(b),i,em=em,tint=lin(t)) for i,(a,b,t) in enumerate(L)]
def rockc(q,H,seed,a,b,c2,line=.8):
    m=pn2(seed,NX,NY,W,q.LY,12,.5,1.2); s=slope(H,q); c=A(a)+(A(b)-A(a))*F(.5+.4*m); return c+(A(c2)-c)*F(S(line-.2,line+.3,s+.2*m))
def m00():  # crystal plains, far: table mountains and lone giant crystals
    q=Land(120.,6,'#dcbcec',(.46,.24,.22,8.,-3.),**ROSY); a=pn2(401,NX,NY,W,q.LY,40,14,1.6); mesa=S(.25,1.15,a+.10*pn2(402,NX,NY,W,q.LY,9,2.5,2.)); H=S(.1,.9,q.e)*(3.5+.8*pn2(403,NX,NY,W,q.LY,60,20,2.))+mesa*S(.3,.6,q.e)*(8+2.*pn2(404,NX,NY,W,q.LY,50,20,2.))+.10*pn2(405,NX,NY,W,q.LY,5,.8,1.8)-2; q.ground(H,rockc(q,H,406,'#9a78c8','#b99ae0','#5d4394')); r=np.random.default_rng(3); ps=crys(q)
    for _ in range(20): i=r.integers(NX); j=r.integers(NY//3,NY-20); cluster(q,ps,i,j,r.uniform(3.5,10)*(.7 if mesa[j,i]>.5 else 1),r,(2,6),.4)
    q.done('gemini_hills0_b0')
def m01():  # rose fields, far: soft pink ranges
    q=Land(120.,6,'#f0c4e0',(.44,.26,.20,9.,-3.),**ROSY); r=ridged(421,q.LY,72.,5,1.4); a=pn2(430,NX,NY,W,q.LY,70,26,2.2); H=S(.05,1.,q.e)*(6+3.*a+15*r)-2.5; m=pn2(431,NX,NY,W,q.LY,16,2,1.6); c=rockc(q,H,432,'#c86aa4','#e79ac8','#7a5aa8',1.); c=c+(A('#8d5fb4')-c)*F(S(.3,1.,m)*.6); q.ground(H,c); q.done('gemini_hills0_b1')
def m02():  # silver dunes, far
    q=Land(120.,6,'#dccfee',(.34,.26,.20,8.,-3.),**SILV); H=S(.02,1.,q.e)*(5+2.5*pn2(441,NX,NY,W,q.LY,70,30,2.))+dunes(q,442,51.,6.,.62,.26)*S(.1,.6,q.e)-2.5; m=pn2(443,NX,NY,W,q.LY,3,.4,.8,.3); c=A('#c9c0e2')+(A('#efeafa')-A('#c9c0e2'))*F(.6+.1*m); q.ground(H,c,.6,.3); q.done('gemini_hills0_b2')
def m03():  # prism peaks, far: mountains made of giant prisms
    q=Land(120.,6,'#cdb0ea',(.34,.28,.24,10.,-3.),**ROSY); r_=ridged(451,q.LY,56.,6,1.8); a=pn2(460,NX,NY,W,q.LY,60,24,1.8); H=S(.05,.9,q.e)*(3+3*a+14*r_)-2.5; q.ground(H,rockc(q,H,461,'#7a62b8','#9d86d6','#3f3180',.8)); r=np.random.default_rng(12); ps=crys(q); n=0
    while n<46:
        i,j=r.integers(NX),r.integers(NY//4,NY-15)
        if a[j,i]+r_[j,i]*2<.75: continue
        n+=1; cluster(q,ps,i,j,r.uniform(7,19)*(.75+.12*a[j,i]),r,(3,7),.42)
    q.done('gemini_hills0_b3',1.1)
def m10():  # crystal plains, near
    q=Land(70.,11,'#d9b8ec',(.10,.38,.10,3.,-3.),**ROSY); a=pn2(471,NX,NY,W,q.LY,50,14,2.4); H=a*(.5+.9*q.e)+q.e**1.4*4.2+.05*pn2(472,NX,NY,W,q.LY,4,.8,1.3)-.6; H[0]=-14; c=rockc(q,H,473,'#7b57b4','#a07cd2','#573c94',.6); q.ground(H,c,.7,.3); r=np.random.default_rng(4); ps=crys(q); dn=pn2(474,NX,NY,W,q.LY,24,6,1.6)
    for _ in range(900):
        i,j=r.integers(NX),r.integers(12,NY-6)
        if dn[j,i]<.75: continue
        cluster(q,ps,i,j,.5+3.6*r.random()**2.5,r,(2,6),.6)
    q.done('gemini_hills1_b0')
def m11():  # rose fields, near: flower carpets, round pink trees
    from land import lump
    q=Land(70.,11,'#f0c2de',(.12,.36,.10,3.,-3.),**ROSY); a=pn2(481,NX,NY,W,q.LY,60,16,2.6); H=q.e**1.05*5.5+a*(.7+2.1*q.e)-.6+.05*pn2(482,NX,NY,W,q.LY,4,1.,1.4); H[0]=-14; m=pn2(483,NX,NY,W,q.LY,20,4,1.6); f=pn2(484,NX,NY,W,q.LY,1.2,.3,.3); c=A('#a8568c')+(A('#d98abc')-A('#a8568c'))*F(.5+.4*pn2(485,NX,NY,W,q.LY,14,1,1.3)); c=c+(A('#ff9ccb')-c)*F(S(.1,.7,m)*S(-.3,.6,f)); c=c+(A('#8a62bc')-c)*F(S(.4,1.1,-m)*.7); q.ground(H,c)
    def tm(a_,b_):
        g=N('tree'); p=g.pos(); g.bs(Base_Color=g.mix(g.n('ObjectInfo',5),lin(a_),lin(b_)),Roughness=.95); g.bump(g.noise(2.2,4,.7,p),.9,.3); return q.hz(g,p)
    dec=[lump(i+5,tm('#a83684','#ec86c4')) for i in range(3)]+[lump(9,tm('#7d3f9c','#b679dc'))]; r=np.random.default_rng(5); fo=pn2(486,NX,NY,W,q.LY,18,4,1.8)
    for _ in range(3000):
        i,j=r.integers(NX),r.integers(6,NY-4)
        if fo[j,i]<1.0 and r.random()>.02: continue
        s=r.uniform(.4,.95); q.put(dec[r.integers(4)],i,j,(0,0,r.random()*6.28),(s,s,s*r.uniform(.85,1.15)),-.08)
    q.done('gemini_hills1_b1',1.08,.92)
def m12():  # silver dunes, near
    q=Land(70.,11,'#dccdee',(.08,.34,.10,3.,-3.),**SILV); H=q.e**1.1*5+dunes(q,501,25.5,3.4,.72)*(.45+.6*q.e)+.9*pn2(503,NX,NY,W,q.LY,60,20,2.4)-1.; X=np.broadcast_to(q.x,(NY,NX)); rp=np.sin(2*np.pi*(X/W*96+q.y[:,None]*.35+1.1*pn2(504,NX,NY,W,q.LY,30,6,1.6))); H=H+.022*rp; H[0]=-14; m=pn2(505,NX,NY,W,q.LY,3,.3,.6,.3); c=A('#bdb3d8')+(A('#ece6f8')-A('#bdb3d8'))*F(.6+.1*m); q.ground(H,c,.45,.45); r=np.random.default_rng(4); ps=crys(q)
    for _ in range(9): cluster(q,ps,r.integers(NX),r.integers(60,NY-60),r.uniform(1.,2.6),r,(2,5),.6)
    q.done('gemini_hills1_b2')
def m13():  # prism peaks, near
    q=Land(70.,11,'#c9aaea',(.08,.36,.12,4.,-3.),**ROSY); a=pn2(511,NX,NY,W,q.LY,50,14,2.); r_=ridged(512,q.LY,26.,5,2.); H=q.e**1.1*5+a*(.6+1.3*q.e)+r_*4*(.2+q.e)-1.6; H[0]=-14; q.ground(H,rockc(q,H,519,'#5a4798','#8068bc','#30245e',.75),.6,.4); r=np.random.default_rng(15); ps=crys(q); dn=pn2(520,NX,NY,W,q.LY,26,8,1.8)
    for _ in range(700):
        i,j=r.integers(NX),r.integers(20,NY-6)
        if dn[j,i]<.6: continue
        cluster(q,ps,i,j,(1.+8.5*r.random()**2.6)*(.6+.5*q.e[j,0]),r,(3,8),.5)
    q.done('gemini_hills1_b3')
if __name__=='__main__':
    for a in sys.argv[1:]:
        try: globals()[a]()
        except Exception: import traceback; traceback.print_exc()
