"""key image 1080x1350: the drill bursts out of a cut-open meadow"""
from drillgeo import *
from plants import *
import mats as MT
from PIL import Image,ImageFilter
q='test' in sys.argv; s=bl.reset(16 if q else 26); s.render.threads=1; r=np.random.default_rng(12)
# world: 1 unit ~ 1 m-ish; the cut face is the plane y=0, ground surface z=0, camera in front (-y)
M=mats(); dm=bpy.data.objects.new('DR',None); bpy.context.collection.objects.link(dm); Hh,B=build(M); Hh.parent=dm; B.parent=dm; B.rotation_euler=(.6,0,0); dm.scale=(.083,)*3; ANG=D(57); dm.rotation_euler=(D(14),-ANG,D(-8)); dm.location=(.60,-1.15,3.2)
ax=np.array([math.cos(ANG),math.sin(ANG)]); p0=np.array([.60,3.2])-ax*3.0     # tunnel axis in x,z
from mathutils import noise as mn
def surfz(x,y): return .22*np.sin(x*.55+.4)+.10*np.sin(x*1.3+y*.8)+.03*y+.010*np.clip(y-4,0,None)**1.35*0
def tdist(x,z): return np.where((x-p0[0])*ax[0]+(z-p0[1])*ax[1]>4.2,9,np.abs((x-p0[0])*-ax[1]+(z-p0[1])*ax[0]))
# cross-section wall: strata with carved tunnel
nx,nz=900,900; X=np.linspace(-7,7,nx); Z=np.linspace(0,1,nz); GX,T=np.meshgrid(X,Z); st=surfz(GX,0); GZ=st-T*11.2
sc=lambda n,z=1.:MT.pn(n,2,200,1.5)
def samp(h,x,z,per): return h[(np.mod(-z/per,1)*MT.G).astype(int)%MT.G,(np.mod(x/per,1)*MT.G).astype(int)%MT.G]
wob=.35*np.sin(GX*.7+1)+.18*np.sin(GX*1.9)+.5*(samp(MT.pn(301,2,40,1.6),GX,GZ,9)-.5); dep=(st-GZ)+wob
fr=samp(MT.pn(302,12,220,1.),GX,GZ,5)-.5; md=samp(MT.pn(303,3,60,1.6),GX,GZ,6)-.5; _,e4,i4=MT.vor(304,120,.05,1,1.5); e4=samp(e4,GX,GZ,6); l4=samp(np.random.default_rng(5).random(120)[i4],GX,GZ,6); _,e5,i5=MT.vor(305,420,.02); e5=samp(e5,GX,GZ,4); l5=samp(np.random.default_rng(6).random(420)[i5],GX,GZ,4)
sm=MT.sm; L=MT.L; band=np.sin(dep*13+md*7)*.5+.5
c1=MT.lerp(L('#5e3517'),L('#925c31'),np.clip(.5+md+.5*l5-.2,0,1)); c2=MT.lerp(L('#ad4a22'),L('#e39152'),np.clip(band*.8+.2+fr*.3,0,1)); c3=MT.lerp(L('#6a6052'),L('#8a7f6e'),np.clip(l5,0,1)); c4=MT.lerp(L('#3d5a68'),L('#7c9aa6'),np.clip(l4*.9+fr*.4,0,1)); c5=MT.lerp(L('#2b1b28'),L('#5a3a4a'),np.clip(l4*.8+fr*.5,0,1))
h1=.07*sm(0,.05,e5)*(.4+l5)+.06*fr+.25*md; h2=.06*band+.05*fr+.18*md; h3=.05*fr+.1*md; h4=.22*l4*sm(0,.05,e4)+.10*sm(0,.05,e4)+.06*fr; h5=h4
b=[1.35,2.95,4.35,6.15]; col=c1; hh=h1
for bb,c,h in zip(b,(c2,c3,c4,c5),(h2,h3,h4,h5)): t=sm(bb-.07,bb+.07,dep+fr*.35); col=col*(1-t[...,None])+c*t[...,None]; hh=hh*(1-t)+h*t
col=col*np.where(dep>4.35,(.45+.55*sm(0,.05,e4)),1.)[...,None]
_,ev,_2=MT.vor(306,30,.12); ev=samp(ev,GX,GZ,5); vein=(1-sm(.008,.030,ev))*sm(6.2,6.9,dep); emi=np.array([1.,.20,.02])*vein[...,None]+np.array([.20,.02,.004])*((np.clip(1-ev/.11,0,1)**2)*sm(6.1,7.2,dep))[...,None]
td=tdist(GX,GZ)+.22*md+.10*fr; car=1-sm(1.22,1.55,td); Y=-hh+car*2.3*np.sqrt(np.clip(1-(td/1.62)**2,0,1)); col=col*(1-.72*car[...,None])
g=N('wall'); g.bs(Base_Color=g.n('Attribute',0,_p=dict(attribute_name='c')),Roughness=.85,Emission_Color=g.n('Attribute',0,_p=dict(attribute_name='e')),Emission_Strength=3.); o=mesh('wall',np.stack([GX,Y,GZ],-1).reshape(-1,3),gridf(nz,nx)[:,::-1],g.m); attr(o,'c',col.reshape(-1,3)); attr(o,'e',emi.reshape(-1,3))
inner=[]                                                      # stones, crystals and gems sit in the wall
def wy(x,z): i=int((x+7)/14*(nx-1)); j=int((surfz(np.array(x),0)-z)/11.2*(nz-1)); j=min(max(j,0),nz-1); return Y[j,i],dep[j,i],car[j,i]
P1=[MT.stone(k,MT.rockmat(f'a{k}',L(a),L(b_)),.8,.3) for k,(a,b_) in enumerate([('#a89a86','#7b6e5e'),('#c2b59c','#9a8b74'),('#7d868e','#59636b'),('#93806b','#6f5c4a')])]
def put(n,d0,d1,s0,s1,ps,pw=2.):
    for _ in range(n):
        x=r.uniform(-6,6); z=-r.uniform(d0-.6,d1+.6); y,d,c=wy(x,z)
        if c>.25 or not d0<d<d1: continue
        k=s0+(s1-s0)*r.random()**pw; inst(ps[r.integers(len(ps))],(x,y-k*.25,z),tuple(r.random(3)*6.28),k)
put(230,.2,1.3,.02,.15,P1,2.8); put(2600,2.95,4.3,.04,.21,P1,1.5); put(70,1.4,2.8,.02,.11,P1)
import gems as GE
def gem(f,x,z,k,rot=(0,0,0),dy=.0):
    b0=set(bpy.data.objects); f(); e=bpy.data.objects.new('ge',None); bpy.context.collection.objects.link(e)
    for o in set(bpy.data.objects)-b0-{e}: o.parent=e
    y=wy(x,z)[0] if z<0 else 0; e.location=(x,y-k*.55+dy,z); e.rotation_euler=rot; e.scale=(k,)*3
for a in ((GE.g0,-3.6,-.9,.30),(GE.g0,2.9,-.95,.26),(GE.g0,3.7,-2.2,.30),(GE.g1,-4.2,-2.3,.36),(GE.g1,2.7,-3.5,.36),(GE.g2,1.2,-4.95,.55),(GE.g2,-4.1,-5.2,.45),(GE.g3,3.5,-6.1,.50),(GE.g1,-1.6,-5.6,.3)): gem(*a,(0,r.uniform(-.4,.4),0))
# ground surface with grass, trees and hills behind
gx,gy=np.meshgrid(np.linspace(-26,26,420),np.linspace(-.25,60,380)**1.0,indexing='xy')
def gz(x,y): return surfz(x,y)*np.exp(-y/14)+.12*np.sin(x*.35)*np.sin(y*.3)+.015*y+3.4*np.clip((y-16)/40,0,1)**1.5*(1+.45*np.sin(x*.21+1)+.3*np.sin(x*.42+2))
g=N('mead'); f=g.noise(.5,8,.65,g.pos()); g.bs(Base_Color=g.mix(g.ramp(f,.35,.65),lin('#4d7a22'),lin('#8fb040')),Roughness=.95); mesh('mead',np.stack([gx,gy,gz(gx,gy)-.02],-1).reshape(-1,3),gridf(380,420)[:,::-1],g.m)
lm=leafmat('gr',.35); hole=lambda x,y:(x-(p0[0]+ax[0]*3.0-.45))**2/2.2**2+(y+.3)**2/1.7**2
def blades(n,xr,yr,h,w):
    b0=grassblades(n,xr,yr,h,r,lm,w=w,z=lambda x,y:gz(x,y)-40*(hole(x,y)<1),lean=.4)
blades(12000,(-7,7),(-.32,.5),.50,.014); blades(16000,(-7,7),(.4,5),.42,.018); blades(12000,(-14,14),(5,16),.45,.035)
n=3800; xx=r.uniform(-7,7,n); xx=xx[hole(xx,-.3)>1]; n=len(xx); V=[];C=[]                      # overhang
for t in np.linspace(0,1,5):
    ln=.42; z=gz(xx,-.25)+.03+.05*np.sin(t*2.4)-(.10+.30*((xx*7919)%1))*t**2
    for sg in(-1,1): V.append(np.stack([xx+.08*np.sin(xx*50)*t+sg*(.014*(1-t*t)+.001),-.27-.13*t**.7+0*xx,z],-1)); C.append(np.tile(np.array(lin('#4c8a22'))*(1-t)+np.array(lin('#a2d048'))*t,(n,1)))
V=np.stack(V,1);C=np.stack(C,1);F=(np.arange(n)[:,None,None]*10+np.array([[2*i,2*i+1,2*i+3,2*i+2] for i in range(4)])[None]).reshape(-1,4); o=mesh('ov',V.reshape(-1,3),F,lm); attr(o,'c',C.reshape(-1,3))
rt=bl.mat('root',lin('#b08a5c'),.9)
for _ in range(90):
    x=r.uniform(-4.6,4.6); z=float(surfz(np.array(x),0))-.25; l=r.uniform(.25,1.2); 
    if hole(x,-.3)<1: continue
    a=r.normal(0,.25); pts=[]
    for k in range(9): zz=z-l*k/8; pts.append((x+a*l*k/8+.05*math.sin(k*1.3+x*9),wy(min(max(x+a*l*k/8,-6),6),zz)[0]-.025,zz))
    tube(pts,r.uniform(.012,.035),.004,rt)
def grp(fn,loc,sc,rot=0):
    b0=set(bpy.data.objects); fn(); e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e)
    for o in set(bpy.data.objects)-b0-{e}: o.parent=e
    e.location=loc; e.scale=(sc,)*3; e.rotation_euler=(0,0,rot); return e
def copy(e,loc,sc,rot):
    c=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(c); c.location=loc; c.scale=(sc,)*3; c.rotation_euler=(0,0,rot)
    for o in e.children: inst(o,(0,0,0),(0,0,0),1,c)
bk=barkmat(); l1=leafmat('lf'); l2=leafmat('nd',.2); G1=lambda x,y:(x,y,float(gz(np.array(x),np.array(y)))-.05)
t1=grp(lambda:broadleaf(4,11,dens=1.2,lm=l1,bm=bk),G1(-6.2,11),.55); t2=grp(lambda:conifer(2,13,lm=l2,bm=bk),G1(6.6,12),.48)
for _ in range(95):
    y=r.uniform(17,55); x=r.uniform(-.42,.42)*(y+16)*1.1; copy(t2 if r.random()<.62 else t1,G1(x,y),r.uniform(.28,.46),r.random()*6)
copy(t1,G1(4.9,16),.42,2); copy(t2,G1(-8.2,14),.5,1); copy(t2,G1(-4.4,19),.45,3)
# far ridge
rx=np.linspace(-90,90,500); ry=np.linspace(0,60,120); RX,RY=np.meshgrid(rx,ry); from land import pn2
nz_=np.abs(pn2(400,500,120,180,60,60,1.2,2.1)); hz=np.clip(RY/45,0,1)**1.1*(19+4*pn2(401,500,120,180,60,90,25,2.)-6*nz_)
g=N('ridge'); p=g.pos(); g.bs(Base_Color=g.mix(g.ramp(g.noise(.12,8,.6,p),.4,.6),lin('#4f7a52'),lin('#8b9378')),Roughness=1.); e=g.n('Emission',Color=lin('#a9cbe2'),Strength=1.); m=g.n('MixShader',i0=.50); g.t.links.new(g.b.outputs[0],m.node.inputs[1]); g.t.links.new(e,m.node.inputs[2]); g.t.links.new(m,g.o.inputs[0]); mesh('ridge',np.stack([RX,RY+85,hz-3],-1).reshape(-1,3),gridf(120,500)[:,::-1],g.m)
# ejected soil: clods, stones, crumbs flying out along the drill, plus a collar round the hole
cl=[MT.stone(30+k,MT.rockmat(f'c{k}',L('#54300f'),L('#8f5a30'),.95,2.),.8,.55) for k in range(3)]; mix_=cl*3+P1[:2]
cx=p0[0]+ax[0]*3.0-.45
for _ in range(1500):
    a=r.random()*6.283; k=.03+.30*r.random()**3; R_=1.35+r.random()**1.5*1.5; x=cx+R_*math.cos(a)*1.1; y=.15+R_*math.sin(a)*.8; h=.62*max(0,1-abs(R_-1.75)/1.1); 
    if y<-.75: continue
    inst(mix_[r.integers(len(mix_))],(x,y,float(gz(np.array(x),np.array(max(y,0))))+h*r.random()**.5),tuple(r.random(3)*6.28),k)
for _ in range(1250):
    t=r.random()**.75; sd=-1 if r.random()<.5 else 1; spread=r.normal(0,.30)+sd*.62; a=math.pi/2+spread-.10; d=1.1+t*5.2; x=cx+.15+d*math.cos(a); z=.1+d*math.sin(a)*(1-.25*abs(spread)); y=r.normal(-.5,.9); k=.012+.23*r.random()**5*(1.2-t*.7)
    if k>.07 and abs((x-.6)*ax[1]-(z-3.2)*ax[0])<1.25 and y<0: continue
    inst(mix_[r.integers(len(mix_))],(x,y,z),tuple(r.random(3)*6.28),(k,k*r.uniform(.5,1.),k*r.uniform(.6,1.2)))
gem(GE.g0,-1.55,2.6,.20,(.3,.5,0),-1.6); gem(GE.g1,2.55,1.75,.21,(.2,-.4,0),-1.6); gem(GE.g2,-2.15,4.6,.24,(0,.6,0),-1.2); gem(GE.g0,-.9,1.15,.13,(.1,.9,0),-1.8)
# thruster flame and dust
g=N('flame'); x_=g.n('SeparateXYZ',i0=g.obj()); t=g.ramp(x_,-46.,-104.); lw=g.n('LayerWeight',1,Blend=.35); nz_=g.ramp(g.noise(.22,4,.6,g.n('Mapping',Vector=g.obj(),Scale=(.35,1.,1.))),.30,.62); al=g.ma('MULTIPLY',g.ma('MULTIPLY',g.ma('POWER',g.ma('SUBTRACT',1.,lw),2.6),g.ma('POWER',g.ma('SUBTRACT',1.,t),1.1)),g.ma('ADD',.35,g.ma('MULTIPLY',nz_,.65))); cr=g.n('ValToRGB',Fac=t); e=cr.node.color_ramp.elements; e[0].color=(1,.72,.34,1); e[1].color=(.9,.05,.005,1); q_=e.new(.35); q_.color=(1,.30,.03,1)
em=g.n('Emission',Color=cr,Strength=1.9); tr=g.n('BsdfTransparent'); m=g.n('MixShader',i0=al); g.t.links.new(tr,m.node.inputs[1]); g.t.links.new(em,m.node.inputs[2]); g.t.links.new(m,g.o.inputs[0]); fl=lathe('fl',[(-44,8),(-48,10),(-54,10.8),(-62,10.4),(-72,8.6),(-84,5.8),(-95,2.6),(-104,.2)],g.m,64,False); fl.parent=dm; f2=lathe('f2',[(-44,5),(-50,6.4),(-58,5.8),(-68,3.6),(-78,.2)],g.m,48,False); f2.parent=dm; f2.scale=(1,1,1)
def dust(k,loc,w,col,op,ry=0):
    im=bpy.data.images.load(OUT+f'cloud_{k}.png',check_existing=True); g=N('dust'); ti=g.n('TexImage',Vector=g.n('TexCoord',2)); ti.node.image=im; ti.node.extension='CLIP'; tr=g.n('BsdfTransparent'); em=g.n('Emission',Color=g.mix(1.,ti,col,'MULTIPLY'),Strength=1.); m=g.n('MixShader',i0=g.ma('MULTIPLY',ti.node.outputs[1],op)); g.t.links.new(tr,m.node.inputs[1]); g.t.links.new(em,m.node.inputs[2]); g.t.links.new(m,g.o.inputs[0])
    o=mesh('dust',[(-w/2,0,-w/4),(w/2,0,-w/4),(w/2,0,w/4),(-w/2,0,w/4)],[[0,1,2,3]],g.m,False); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',c) for i,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o.location=loc; o.rotation_euler=(0,ry,0); o.visible_shadow=False
dc=(.62,.44,.29); dust(0,(cx-.2,1.6,1.7),6.2,dc,.62); dust(2,(cx+1.7,1.4,2.6),4.6,dc,.45,.5); dust(1,(cx-1.6,1.3,1.0),4.6,dc,.5); dust(2,(cx+1.5,-2.2,.75),3.6,dc,.34); dust(1,(cx-1.3,-2.3,.55),3.4,dc,.30)
# light
studio(up=(.42,.72,1.25),mid=(.80,.90,1.0),low=(.30,.24,.18),strength=.62); bl.sun((D(50),0,D(-42)),4.6,.03,(1,.91,.76)); bl.sun((D(78),0,D(35)),.75,.6,(1,.88,.75))
def lamp(loc,e,c,sz=.5): l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=sz; o=bpy.data.objects.new('p',l); o.location=loc; bpy.context.collection.objects.link(o)
tl=p0-ax*1.1; lamp((tl[0],-.3,tl[1]),420,(1,.42,.08)); tl=p0-ax*4.0; lamp((tl[0],.6,tl[1]),160,(1,.30,.05)); lamp((0,-3,-10.4),150,(1,.35,.08),1.5)
c=bpy.data.cameras.new('c'); c.lens=62; c.clip_end=600; o=bpy.data.objects.new('c',c); o.location=(-.15,-24.5,1.6); bpy.context.collection.objects.link(o); s.camera=o; c.shift_y=-.075; o.rotation_euler=(D(89),0,0); c.sensor_fit='VERTICAL'; c.sensor_height=36; c.dof.use_dof=not q; c.dof.focus_distance=23.6; c.dof.aperture_fstop=.45
s.view_layers[0].use_pass_z=False; W,H=(432,540) if q else (1080,1350); f='/tmp/real/hero_raw.png'; s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=24; bl.render(f,W,H)
im=Image.open(f).convert('RGBA'); S=Image.open(OUT+'sky.png').convert('RGB').resize((W,int(W*844/390)),3).crop((0,int(.02*H),W,int(.02*H)+H)); S=S.resize((W,int(H*1.0))).convert('RGBA')
y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None]; d=np.hypot((x-.20),(y-.10)*1.25); a=np.asarray(S).astype(np.float32); gl=(np.exp(-(d/.16)**1.2)*.95)[...,None]; a[...,:3]=a[...,:3]*(1-gl)+np.array([255,247,222])*gl; S=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
for k,cx_,cy_,w_ in ((0,.06,.22,.62),(2,.80,.12,.52),(1,.52,.315,.34)): c_=Image.open(OUT+f'cloud_{k}.png').resize((int(W*w_),int(W*w_/2)),3); S.alpha_composite(c_.crop((max(0,int(c_.width/2-cx_*W)),0,c_.width,c_.height)),(max(0,int(cx_*W-c_.width/2)),int(cy_*H-c_.height/2))) if cx_*W+c_.width/2<=W else S.alpha_composite(c_.crop((0,0,int(W-cx_*W+c_.width/2)+3,c_.height)),(int(cx_*W-c_.width/2),int(cy_*H-c_.height/2)))
S.alpha_composite(im); o=np.asarray(S.convert('RGB')).astype(np.float32); b_=np.asarray(S.convert('RGB').resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(W/90)).resize((W,H),3)).astype(np.float32); o=o+np.clip(b_-165,0,255)*.32; v=1-.30*np.clip(np.hypot(x-.5,(y-.48)*1.05)-.38,0,1)[...,None]*1.5; o=o*v; o=Image.fromarray(np.clip(o,0,255).astype(np.uint8)); grade(o,1.10,1.06,45,1.02,1.4).convert('RGB').save('/tmp/real/hero_t.png' if q else OUT+'hero.png')
