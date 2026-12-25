from plants import *
from PIL import Image
def shot(i,wid,hei,px=400):
    s=bpy.context.scene; studio(up=(.75,.95,1.3),mid=(.75,.80,.85),low=(.18,.22,.12),strength=.75); bl.sun((D(48),0,D(-38)),4.6,.06,(1,.94,.82)); bl.sun((D(70),0,D(60)),.7,.5,(.8,.9,1)); w=max(wid,hei); W,H=(px,int(px*hei/wid)) if wid>=hei else (int(px*wid/hei),px)
    bl.ortho(w,rot=(D(86),0,0),loc=(0,-50*math.cos(D(4)),hei/2-.06*w+50*math.sin(D(4)))); f=f'/tmp/real/p{i}.png'; bl.render(f,W,H); im=grade(Image.open(f),1.12,1.12,60,1.05); a=np.asarray(im.getchannel('A')); ys,xs=np.where(a>20); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); im.save(OUT+f'prop_{i}.png'); print('PROP',i,im.size,flush=True)
def tuft(r,n,x,hh=.7,lm=None): grassblades(n,(-x,x),(-1.2,.6),hh,r,lm or leafmat('g'),w=.05)
def p0(): broadleaf(4,11,dens=1.1); tuft(np.random.default_rng(1),160,1.1); shot(0,14,14,460)
def p1(): conifer(2,13); tuft(np.random.default_rng(2),110,.8); shot(1,14,14.5,460)
def p2():
    r=np.random.default_rng(6); lm=leafmat('leaf'); P=[];O=[]
    for cx,cz,R in((-1.6,.9,1.05),(0,1.35,1.45),(1.5,1.0,1.15),(.7,.7,1.),(-.7,.7,1.)):
        n=3600; u=r.standard_normal((n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); k=1+.16*np.sin(5*u[:,:1]+cx)*np.cos(6*u[:,2:]); q=u*R*k*r.random((n,1))**.22+[cx,r.uniform(-.3,.3),cz]; m=q[:,2]>.05; P.append(q[m]); O.append(u[m]+[0,0,.3])
    leaves(np.vstack(P),.155,('#2c5a1c','#4c8a28','#7db53a','#b0d650'),r,lm,np.vstack(O)); b=bl.mat('berry',(.85,.06,.03),.25)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.085); s=bpy.context.object; s.data.materials.append(b); s.location=(0,60,0)
    A=np.vstack(P); B=np.vstack(O); idx=r.choice(len(A),400)
    for i in idx:
        if B[i,1]<-.45: inst(s,A[i]+B[i]*.12)
    tuft(r,240,2.6,.8); shot(2,6.4,3.6,320)
def p3():
    m=rockm(); boulder(3,m,1.5,(-.3,0,.75),.85); boulder(5,m,.95,(1.55,-.4,.42),.8); boulder(8,m,.6,(-1.95,-.6,.25),.8); boulder(12,m,.32,(.75,-1.3,.12)); tuft(np.random.default_rng(3),420,2.7,.85); shot(3,6.4,3.4,320)
def p4(): # weathered field shed with a rusty corrugated roof
    r=np.random.default_rng(9); g=N('plank'); p=g.obj(); rn=g.n('ObjectInfo',5); f=g.noise(1.6,8,.7,g.n('Mapping',Vector=p,Scale=(5.,5.,.5))); c=g.mix(g.ramp(f,.3,.7),(.16,.09,.055),(.52,.33,.20)); c=g.mix(g.ma('MULTIPLY',rn,.6),c,(.36,.31,.27)); g.bs(Base_Color=c,Roughness=.85); g.bump(f,.5,.05); wood=g.m
    g=N('roof'); p=g.pos(); f=g.noise(1.1,7,.7,p); c=g.mix(g.ramp(f,.42,.58),(.25,.27,.28),(.24,.085,.03)); g.bs(Base_Color=c,Metallic=.35,Roughness=.5); roof=g.m; dk=bl.mat('in',(.015,.012,.01),.9); st=bl.mat('trim',(.62,.56,.47),.8)
    box('core',(5.9,4,2.9),(0,0,1.5),(0,0,0),dk,0)
    for k in range(20):
        x=-2.95+k*.31; 
        if not(.55<x<1.85): box('b',(.28,.1,3.0+r.uniform(-.05,.05)),(x,-2.05,1.5),(0,r.normal(0,.006),0),wood,.02)
        else: box('b',(.28,.1,.75),(x,-2.05,2.62),(0,0,0),wood,.02); box('b',(.27,.08,2.05),(x-.0,-2.12,1.08),(0,0,0),wood,.02)
    for z in(.5,1.75): box('d',(1.45,.08,.16),(1.17,-2.2,z),(0,0,0),st,.02)
    box('d',(1.8,.07,.13),(1.17,-2.2,1.12),(0,D(-42),0),st,.02); [box('t',(.13,.14,2.3),(x,-2.14,1.15),(0,0,0),st,.02) for x in(.36,1.98)]; box('t',(1.8,.14,.14),(1.17,-2.14,2.28),(0,0,0),st,.02)
    gl=bl.mat('win',(.05,.10,.14),.06); box('w',(1.15,.08,.95),(-1.5,-2.12,1.75),(0,0,0),gl,0); [box('t',(1.35,.12,.1),(-1.5,-2.16,z),(0,0,0),st,.02) for z in(1.25,2.25)]; [box('t',(.1,.12,1.1),(x,-2.16,1.75),(0,0,0),st,.02) for x in(-2.12,-1.5,-.88)]
    n=330; x=np.linspace(-3.5,3.5,n); v=[]; 
    for y,z in((-2.75,2.72),(0.,4.25)): v+=[(a,y,z+.055*math.sin(a*22)) for a in x]
    o=mesh('r',v,gridf(2,n)[:,::-1],roof); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.05; box('ridge',(7.05,.3,.14),(0,-.02,4.28),(0,0,0),st,.04); box('fas',(7.0,.08,.16),(0,-2.68,2.62),(0,0,0),st,.02)
    bpy.ops.mesh.primitive_cylinder_add(radius=.2,depth=1.3,location=(-2.1,-1.2,4.0)); bpy.context.object.data.materials.append(roof); bpy.ops.mesh.primitive_cone_add(radius1=.36,radius2=.02,depth=.26,location=(-2.1,-1.2,4.78)); bpy.context.object.data.materials.append(roof)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40,radius=.42,depth=1.1,location=(2.75,-2.7,.55)); b=bpy.context.object; b.data.materials.append(bl.mat('brl',(.05,.20,.34),.45)); b.data.set_sharp_from_angle(angle=.5)
    lm=leafmat('g'); grassblades(420,(-3.6,3.6),(-3.0,-2.3),.75,r,lm,w=.05); shot(4,7.6,5.8,420)
def p5(): # farm wind pump
    g=N('st'); f=g.noise(1.5,6,.7,g.pos()); g.bs(Base_Color=g.mix(g.ramp(f,.45,.62),(.50,.53,.55),(.36,.17,.08)),Metallic=.4,Roughness=.45); st=g.m; bl_=bl.mat('bl',(.55,.57,.58),.35,.3); rd=bl.mat('rd',(.72,.09,.04),.4); w=.115
    H=9.5; q=lambda t:1.45*(1-t)+.22*t
    for sx in(-1,1):
        for sy in(-1,1): tube([(sx*q(0),sy*q(0),-.2),(sx*q(1),sy*q(1),H)],w,w*.8,st)
    lv=[0,.17,.33,.48,.62,.75,.87,.97]
    for a,b in zip(lv,lv[1:]):
        for y in(-1,1): tube([(-q(a),y*q(a),a*H),(q(b),y*q(b),b*H)],.05,.05,st); tube([(q(a),y*q(a),a*H),(-q(b),y*q(b),b*H)],.05,.05,st); tube([(-q(b),y*q(b),b*H),(q(b),y*q(b),b*H)],.06,.06,st)
        for x in(-1,1): tube([(x*q(b),-q(b),b*H),(x*q(b),q(b),b*H)],.06,.06,st)
    for k in range(18):
        a=k*math.pi/9; v=[]; 
        for rr,hw in((.55,.12),(2.15,.33)):
            for s in(-1,1): v.append((rr*math.cos(a)-s*hw*math.sin(a),-1.0+s*.16*(1 if rr<1 else 1.1),H+.45+rr*math.sin(a)+s*hw*math.cos(a)))
        o=mesh('bl',v,[[0,1,3,2]],rd if k%6==0 else bl_,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.03
    for rr in(.95,1.75): tube([(rr*math.cos(t),-.98,H+.45+rr*math.sin(t)) for t in np.linspace(0,6.2832,49)],.035,.035,st)
    box('hub',(.5,1.4,.5),(0,-.5,H+.45),(0,0,0),st,.1); tube([(0,.2,H+.45),(2.9,.7,H+.55)],.07,.05,st)
    o=mesh('tail',[(2.0,.6,H+.15),(3.7,.8,H-.15),(3.7,.8,H+1.3),(2.0,.6,H+.95)],[[0,1,2,3]],rd,False); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.05
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=1.0,depth=.8,location=(1.9,-1.4,.4)); b=bpy.context.object; b.data.materials.append(st); tuft(np.random.default_rng(3),330,2.6,.8); shot(5,9,13,460)
if __name__=='__main__':
    for n in sys.argv[1:] or '012345':
        bl.reset(40)
        try: globals()['p'+n]()
        except Exception: import traceback; traceback.print_exc()
