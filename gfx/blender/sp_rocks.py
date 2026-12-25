"""space area: loose rocks and crystals for the moon ground (grey, tinted in the game). python3 sp_rocks.py. sp_rock_3 was stretched to full grey range afterwards (mean = the 4th number in spProps)"""
from plants import *
from PIL import Image
def shot(n,wid,hei,px=200):
    s=bpy.context.scene; studio(up=(.5,.55,.65),mid=(.35,.37,.42),low=(.16,.16,.17),strength=.55); bl.sun((D(50),0,D(-42)),5.2,.03,(1,.98,.94)); W,H=(px,int(px*hei/wid)); bl.ortho(wid,rot=(D(84),0,0),loc=(0,-50*math.cos(D(6)),hei/2-.05*hei+50*math.sin(D(6)))); f=f'/tmp/sp/_{n}.png'; bl.render(f,W,H); im=grade(Image.open(f),1.12,.0,50,1.0); a=np.asarray(im.getchannel('A')); ys,xs=np.where(a>20); im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)).save(OUT+f'sp_rock_{n}.webp',quality=70,method=6); print('ROCK',n,flush=True)
def rk():
    g=N('mr'); p=g.obj(); f=g.noise(2.2,9,.68,p); g.bs(Base_Color=g.mix(g.ramp(f,.3,.7),(.22,.22,.22),(.46,.46,.46)),Roughness=.95); g.bump(f,.75,.2); return g.m
def r0(): m=rk(); boulder(3,m,1.5,(-.3,0,.6),.8); boulder(5,m,.8,(1.55,-.4,.3),.8); boulder(8,m,.5,(-1.95,-.6,.15),.8); boulder(12,m,.28,(.75,-1.3,.08)); shot(0,6.4,3.4,200)
def r1(): m=rk(); boulder(21,m,1.2,(0,0,.8),1.15); boulder(23,m,.45,(-1.3,-.5,.15)); boulder(26,m,.3,(1.25,-.7,.1)); shot(1,4.2,3.2,140)
def r2(): m=rk(); [boulder(30+i,m,s,(x,-.3*(i%3),s*.35),.75) for i,(x,s) in enumerate(((-2.2,.4),(-1.3,.7),(-.2,.5),(.7,.32),(1.5,.62),(2.4,.3)))]; shot(2,6.4,1.9,200)
def r3(): # crystals
    g=N('cr'); f=g.noise(1.3,5,.6,g.obj()); g.bs(Base_Color=g.mix(g.ramp(f,.35,.65),(.10,.10,.10),(.26,.26,.26)),Roughness=.16); g.set(g.b.inputs['Emission Color'],(1.,1.,1.)); g.set(g.b.inputs['Emission Strength'],.03); r=np.random.default_rng(4)
    for i in range(11):
        x=r.normal(0,.9); L=(3.4-abs(x)*1.1)*r.uniform(.6,1.1); R=.2+.12*L*r.uniform(.6,1); tl=x*.28+r.normal(0,.1); v=[]; 
        for z,q in((-.4,.75),(L*.72,1.),(L,.04)): v+=[(R*q*math.cos(a+i),R*q*math.sin(a+i),z) for a in np.arange(6)*math.pi/3]
        F=[[k*6+j,k*6+(j+1)%6,(k+1)*6+(j+1)%6,(k+1)*6+j] for k in(0,1) for j in range(6)]; o=mesh('c',v,F,g.m,False); o.location=(x,r.normal(0,.5),0); o.rotation_euler=(r.normal(0,.12),tl,0)
    shot(3,5.2,4.2,180)
for n in sys.argv[1:] or '0123':
    bl.reset(36)
    try: globals()['r'+n]()
    except Exception: import traceback; traceback.print_exc()
