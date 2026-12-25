"""Glacia and Gemini: ground edge strips 512x64 (ground line y=22, seamless) and props.  python3 tw_turf.py g0 g1 g2 m0 m1 m2 m3   python3 tw_turf.py G0..G5 M0..M5 (props)"""
from plants import *
from land import pn2
from tw_land import crygeo
from PIL import Image
TMP=os.environ.get('GFXTMP','/tmp/pb/tmp')+'/'; L_=64.; A=lambda c:np.array(lin(c))
def light(up=(.8,.95,1.2),mid=(.7,.75,.8),low=(.35,.36,.42),st=.8,key=4.,kc=(1,.94,.84)): studio(up=up,mid=mid,low=low,strength=st); bl.sun((D(50),0,D(-32)),key,.08,kc)
def sheet(dep,top,cols,seed,bulge=.75,rough=.9,nz=.16,z0=.12,lo=3,hi=.15,spec=.2,edge=.35,em=0.):
    """the crust of the ground seen from the side: a hanging, uneven sheet. cols = top, just below, bottom"""
    nx,ny=len(dep),40; x=np.linspace(0,L_,nx,endpoint=False); X=np.concatenate([x+k*L_ for k in(-1,0,1)]); n3=pn2(seed,nx,ny,L_,4,lo,hi,.9); V=[];C=[]
    for j,q in enumerate(np.linspace(0,1,ny)):
        z=z0+top-q*(dep+top); yy=-1.0-bulge*np.sin(np.pi*min(q*1.15,1))+.6*q**3-nz*n3[j]; V.append(np.stack([X,np.tile(yy,3),np.tile(np.broadcast_to(z,nx),3)],-1)); f=np.clip((q*(dep+top)-edge-.22*n3[(j*3)%ny])/.4,0,1)[:,None]; c=A(cols[0])*(1-f)+(A(cols[1])*(1-q)+A(cols[2])*q)*f*(1+.14*n3[j][:,None]); C.append(np.tile(c,(3,1)))
    # flat top going back
    V=[np.stack([X,np.full(3*nx,2.5),np.tile(np.broadcast_to(z0+top,nx),3)],-1)]+V; C=[C[0]]+C; g=N('turf'); c=g.n('Attribute',0,_p=dict(attribute_name='c')); g.bs(Base_Color=c,Roughness=rough,Emission_Color=c,Emission_Strength=em); g.b.inputs['Specular IOR Level'].default_value=spec; o=mesh('turf',np.stack(V).reshape(-1,3),gridf(ny+1,3*nx),g.m); attr(o,'c',np.stack(C).reshape(-1,3)); return n3
def rep(o,a,y,z,rot,sc):
    for i in(-1,0,1):
        if -4<a+i*L_<L_+4: inst(o,(a+i*L_,y,z),rot,sc)
def shotT(n,con=1.1,sat=1.12,gain=1.05):
    bl.ortho(L_,loc=(L_/2,-50,-(32-22)/8.)); f=TMP+n+'.png'; bl.render(f,512,64); grade(Image.open(f),con,sat,40,gain).save(OUT+n+'.png'); print('DONE',n,flush=True)
def icem(a='#4f9fd0',b='#eaf5fc',tr=.35,rough=.18,em=.05):
    g=N('ice'); p=g.pos(); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); f=g.noise(1.3,6,.65,p); c=g.mix(g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.7)),.30,.72),g.mix(f,lin(a),lin('#a4d6ee')),lin(b)); g.bs(Base_Color=c,Roughness=rough,Transmission_Weight=tr,IOR=1.31,Emission_Color=c,Emission_Strength=em); g.bump(f,.35,.12); return g.m
def cone(mt):
    v=[]; 
    for z,r in((0,1.),(-.35,.62),(-.75,.28),(-1,.02)): v+=[(r*math.cos(a),r*math.sin(a),z) for a in np.arange(8)*math.pi/4]
    o=mesh('cone',v,gridf(4,8,True),mt); o.location=(0,500,0); return o
def icicles(n,r,dep,mt,l=(.4,1.9)):
    c=cone(mt)
    for _ in range(n):
        a=r.uniform(0,L_); d=dep[int(a/L_*len(dep))%len(dep)]; k=r.random()**2; rep(c,a,-1.45-r.random()*.3,-d*.86,(r.normal(0,.05),r.normal(0,.05),r.random()*6),(.10+.12*k,.10+.12*k,l[0]+(l[1]-l[0])*k))
def g0():
    r=np.random.default_rng(1); light(st=.6,key=2.7,low=(.75,.9,1.1)); e=pn2(1,768,8,L_,4,12,.6,1.1)[0]; dep=1.35+.35*np.clip(e,-1.5,2); sheet(dep,.25,('#f4f9fd','#c3e2f2','#69b0da'),2,.7,.35,.12,spec=.5,edge=.45,em=.03); im=icem(); icicles(260,r,dep,im); from mats import stone; ps=[stone(20+k,im,.6,.6,3) for k in range(3)]
    for _ in range(34): s=.12+.5*r.random()**2; rep(ps[r.integers(3)],r.uniform(0,L_),-1.2+r.random()*.8,.38+s*.1,tuple(r.uniform(-.8,.8,3)),s)
    shotT('glacia_turf_b0')
def g1():
    light(st=.55,key=2.4,low=(.95,1.05,1.25)); e=pn2(5,768,8,L_,4,18,1.6,1.4)[0]; t=.35+.28*np.clip(pn2(6,768,8,L_,4,30,3,1.4)[0],-1.2,2); sheet(1.7+.55*np.clip(e,-1.6,2.2),t,('#f7fbff','#eaf3fa','#bcd6ea'),7,1.0,.8,.05,lo=6,hi=.6,edge=.9,em=.04); shotT('glacia_turf_b1',1.12,1.1,1.02)
def g2():
    r=np.random.default_rng(3); light(st=.62,key=2.9,low=(.6,.75,.95)); e=pn2(11,768,8,L_,4,10,.5,1.)[0]; dep=1.9+.5*np.clip(e,-1.5,2); sheet(dep,.15,('#dcf0fa','#7fc2e4','#2f86bd'),12,.6,.3,.22,spec=.5,edge=.25,em=.04); im=icem('#3f94ca'); icicles(120,r,dep,im,(.4,1.4)); from mats import stone; ps=[stone(30+k,im,.7,.8,3) for k in range(4)]
    for _ in range(110): s=.2+.75*r.random()**2; rep(ps[r.integers(4)],r.uniform(0,L_),-1.3+r.random()*1.6,.2+s*.25,tuple(r.uniform(-.9,.9,3)),(s*.8,s*.7,s*1.25))
    shotT('glacia_turf_b2')
def cry(a,b,seed,em=.05,tr=.6):
    g=N('cr%d'%seed); ob=g.obj(); z=g.n('SeparateXYZ',2,i0=ob); f=g.noise(6,4,.65,ob); r=g.n('ObjectInfo',5); c=g.mix(g.ramp(g.ma('ADD',z,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.7)),.0,.95),lin(a),lin(b)); c=g.mix(g.ma('MULTIPLY',r,.12),c,(1,.92,1)); g.bs(Base_Color=c,Roughness=.10,Transmission_Weight=tr,IOR=1.45,Coat_Weight=.5,Emission_Color=c,Emission_Strength=em); g.bump(f,.12,.05); return crygeo(seed,g.m)
CR=[('#2e1284','#b083f2'),('#5a1c8a','#f094da'),('#1c2f98','#86c6f6')]
def crust(name,seed,cols,n,smax,dens):
    r=np.random.default_rng(seed); light(up=(1.,.88,1.2),mid=(.8,.7,.85),low=(.85,.62,1.1)); e=pn2(seed,768,8,L_,4,10,.35,.9)[0]; sheet(1.75+.45*np.clip(e,-1.6,2.2),.1,cols,seed+1,.7,.7,.2,spec=.4,edge=.3); from mats import stone,rockmat; ps=[cry(a,b,i) for i,(a,b) in enumerate(CR)]; st=stone(4,rockmat('s',A(cols[1])*1.3,A(cols[2]),.8,2.)); w=pn2(seed+3,768,8,L_,4,14,3,1.)[0]
    for _ in range(70): s=.1+.35*r.random()**2; rep(st,r.uniform(0,L_),-1.2+r.random(),.2,tuple(r.random(3)*6),s)
    for _ in range(n):
        a=r.uniform(0,L_)
        if w[int(a/L_*768)%768]<dens and r.random()>.12: continue
        s=.35+smax*r.random()**2.2; k=r.integers(2,5); y=-1.3+r.random()*.9
        for q in range(k): h=s*(1 if q==0 else r.uniform(.35,.75)); rep(ps[r.choice(3,p=(.55,.25,.2))],a+r.normal(0,.14)*s,y,.12,(r.normal(0,.25),r.normal(0,.42 if q else .15),r.random()*6),(h*1.1,h*1.1,h))
    shotT(name)
def m0(): crust('gemini_turf_b0',41,('#a27fd8','#6f4fae','#3d2a78'),90,1.9,.25)
def m3(): crust('gemini_turf_b3',61,('#8673cc','#5643a0','#2b2066'),190,2.4,-.4)
def rose(r,n,zr,mt2):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.2); f=bpy.context.object; f.scale=(1,1,.8); me=f.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); an=np.arctan2(v[:,1],v[:,0]); v*=(1+.16*np.sin(5*an+v[:,2]*22))[:,None]; me.vertices.foreach_set('co',v.ravel()); f.location=(0,200,0); fs=[]
    for m in mt2: q=inst(f,(0,200,0)); q.data=f.data.copy(); q.data.materials.append(m); fs.append(q)
    return fs
def m1():
    r=np.random.default_rng(3); light(up=(1.,.88,1.1),mid=(.8,.7,.8),low=(1.,.7,1.)); e=pn2(71,768,40,L_,4,16,.35,.9)[0]; sheet(2.0+.42*np.clip(e,-1.6,2.2),0.,('#8a3f6a','#8a4a72','#54284e'),72); lm=pinkleaf()
    grassblades(4600,(0,L_),(-1.9,1.2),1.8,r,lm,('#6d2f6e','#a8487f','#e07ab0','#ffc0dd'),w=.075,periodic=L_,lean=.3); grassblades(2800,(0,L_),(-2.1,-1.),1.05,r,lm,('#5a3a78','#8d4a96','#cf6fae','#f6a8d0'),w=.07,periodic=L_,lean=.5); fs=rose(r,0,0,[bl.mat('f%d'%i,lin(c),.6) for i,c in enumerate(('#ff5f9a','#ffd9ea','#e0357a'))])
    for _ in range(105): s=r.uniform(.7,1.35); rep(fs[r.choice(3,p=(.5,.2,.3))],r.uniform(0,L_),-1.6+r.random()*.5,r.uniform(.8,1.75),(.5,0,r.random()*6),s)
    shotT('gemini_turf_b1')
def m2():
    r=np.random.default_rng(8); light(up=(1.,.92,1.2),mid=(.8,.75,.85),low=(.95,.88,1.2),st=.55,key=2.4); e=pn2(81,768,8,L_,4,20,1.,1.3)[0]; t=.2+.22*np.clip(pn2(86,768,8,L_,4,30,3,1.4)[0],-1,2); sheet(1.5+.5*np.clip(e,-1.6,2.2),t,('#f3effc','#d6cdea','#a99cc8'),82,.9,.5,.05,lo=5,hi=.3,spec=.5,edge=.8); from mats import stone,rockmat; st=stone(4,rockmat('s',lin('#c9c2e0'),lin('#8c82ae'),.5,2.)); ps=[cry(a,b,i) for i,(a,b) in enumerate(CR)]
    for _ in range(26): s=.1+.4*r.random()**2; rep(st,r.uniform(0,L_),-1.2+r.random(),.3,tuple(r.random(3)*6),s)
    for _ in range(9): s=.5+.9*r.random(); rep(ps[r.integers(3)],r.uniform(0,L_),-1.,.25,(0,r.normal(0,.4),r.random()*6),s)
    shotT('gemini_turf_b2')
# ------------------------------------------------ props
def shotP(n,wid,hei,px=360,con=1.12,sat=1.12,gain=1.03,lz=0):
    w=max(wid,hei); S_=(px,int(px*hei/wid)) if wid>=hei else (int(px*wid/hei),px); bl.sun((D(70),0,D(60)),.7,.5,(.8,.9,1)); bl.ortho(w,rot=(D(86),0,0),loc=(0,-50*math.cos(D(4)),hei/2-.05*w+50*math.sin(D(4)))); f=TMP+n+'.png'; bl.render(f,*S_); im=grade(Image.open(f),con,sat,50,gain); zb=S_[1]/2+(hei/2-.05*w+.10)/w*max(S_); im=im.crop((0,0,im.width,min(im.height,int(zb)))); a=np.asarray(im.getchannel('A')); ys,xs=np.where(a>20); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1)); im.save(OUT+n+'.png'); print('DONE',n,im.size,flush=True)
def drift(xw,h,seed=1,mt=None,col='#d3e2ef'):
    """low mound of snow or sand that seats a prop"""
    n=64; d,an=np.meshgrid(np.linspace(0,1,n),np.linspace(0,2*math.pi,n),indexing='ij'); gx,gy=d*np.cos(an),d*np.sin(an); r=np.random.default_rng(seed); z=h*np.clip(1-d**2,0,1)**1.3*(1+.3*np.sin(gx*5+r.random()*6)+.18*np.sin(gy*7+gx*9)); g=N('dr'); g.bs(Base_Color=lin(col),Roughness=.75,Emission_Color=lin(col),Emission_Strength=.02); return mesh('dr',np.stack([gx*xw,gy*xw*.5-.4,z-.05],-1).reshape(-1,3),gridf(n,n),mt or g.m)
def block(seed,mt,loc,s,rot=(0,0,0),ang=.8):
    from mats import stone
    o=stone(seed,mt,.9,ang,5); o.scale=s; o.location=loc; o.rotation_euler=rot; return o
def capm(a,b,snow='#f3f8fd',rough=.85,t=.55,sc=2.):
    g=N('cap'); p=g.obj(); f=g.noise(sc,9,.66,p); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); c=g.mix(g.ramp(f,.35,.68),lin(a),lin(b)); s=g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',f,.5),.6)),t,t+.08); c=g.mix(s,c,lin(snow)); g.bs(Base_Color=c,Roughness=rough); g.bump(f,.6,.2); return g.m
icy=lambda:light(st=.55,key=2.7)
def G0():
    icy(); im=icem('#3f97cc','#f3f9fd',.25,.25,.06); r=np.random.default_rng(4)
    for k,(x,y,h,w) in enumerate(((0,0,4.6,1.25),(-1.7,.3,3.2,1.),(1.6,.2,2.7,1.),(.9,-.8,1.6,.8),(-1.,-.9,1.5,.8),(2.7,-.2,1.2,.7),(-2.8,-.1,1.3,.7))): block(50+k,im,(x,y,h*.42),(w,w*.9,h*.62),(r.normal(0,.08),r.normal(0,.10),r.random()*6),.9)
    drift(3.9,.7); shotP('glacia_prop_0',8.4,8.6)
def G1():
    icy(); m=capm('#36455a','#77869b')
    for k,(x,y,s) in enumerate(((-.3,0,1.5),(1.6,-.4,.9),(-2.,-.5,.65),(.7,-1.1,.45))): block(3+k*5,m,(x,y,s*.5),(s*1.15,s,s*.9),(0,0,k*1.7),.6)
    drift(3.4,.45); shotP('glacia_prop_1',7,3.6)
def G2():
    icy(); im=icem('#58aadb','#eef7fd',.3,.2,.06); r=np.random.default_rng(6)
    for k in range(13): x=r.normal(0,1.5); s=r.uniform(.7,1.5)*(1-abs(x)/6); o=box('s',(s*2.0,s*1.5,s*.6),(x,r.uniform(-.8,.6),s*.55),(r.uniform(-.5,.5),r.uniform(-1.1,1.1),r.uniform(-.6,.6)),im,.06)
    drift(3.6,.5); shotP('glacia_prop_2',7.6,4.2)
def G3():
    icy(); L=[('#125a9c','#a4dcf6'),('#284aa6','#b4ccf6'),('#1a7c9e','#aeeaf2')]; ps=[cry(a,b,i+10,.06,.6) for i,(a,b) in enumerate(L)]; r=np.random.default_rng(9)
    for k in range(17): a=r.random()*6.28; l=r.uniform(.15,.75)*(k>0); h=4.6 if k==0 else r.uniform(1.2,3.3); inst(ps[r.integers(3)],(math.cos(a)*.5*(k>0),math.sin(a)*.3-.2,.1),(-abs(l*math.sin(a))*.6,l*math.cos(a)*1.1,a),(h*.85,h*.85,h))
    drift(2.8,.55); shotP('glacia_prop_3',6.4,5.6)
def G4():
    from mathutils import noise as mn
    icy(); im=icem('#4a9fd2','#f4fafe',.2,.28,.06); nu,nv=150,56; t=np.linspace(-.12,math.pi+.12,nu); a=np.arange(nv)*2*math.pi/nv; V=[]
    for q in t:
        R=3.2; rad=.75+.75*abs(math.cos(q))**1.6; c=np.array([-math.cos(q)*R*1.15,0,math.sin(q)*R*1.15-.2]); d=np.array([-math.cos(q),0,math.sin(q)])
        for b in a: p=c+d*rad*math.cos(b)+np.array([0,1.,0])*rad*1.15*math.sin(b); n=mn.fractal(Vector(tuple(p*.75)),.8,2.,5)+.7*mn.cell(Vector(tuple(p*1.1)))*.25; V.append(p+(d*math.cos(b)+np.array([0,1,0])*math.sin(b))*n*.45)
    o=mesh('arch',V,gridf(nu,nv,True),im); drift(5.6,.7); block(71,im,(4.7,-.9,.4),(.8,.7,.8)); block(72,im,(-4.9,-.8,.3),(.6,.6,.6)); shotP('glacia_prop_4',12,6.6,400)
def G5():
    icy(); m=bl.mat('st',(.55,.58,.62),.35,.6); rd=bl.mat('rd',(.75,.13,.05),.45); wh=bl.mat('wh',(.8,.83,.86),.4); dk=bl.mat('dk',(.05,.07,.10),.25,.2); tube([(0,0,-.2),(0,0,9)],.12,.09,m)
    for a in(0,2.1,4.2): tube([(0,0,5.6),(2.5*math.cos(a+.4),1.5*math.sin(a+.4),0)],.025,.025,m)
    tube([(-1.2,0,7.6),(1.2,0,7.6)],.06,.06,m); tube([(-1.2,0,7.6),(-1.2,0,8.2)],.05,.05,m); tube([(1.2,0,7.6),(1.2,0,8.1)],.05,.05,m)
    for k in range(3): a=k*2.1+.5; bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.22,location=(-1.2+.45*math.cos(a),.45*math.sin(a),8.2)); bpy.context.object.data.materials.append(rd); tube([(-1.2,0,8.2),(-1.2+.45*math.cos(a),.45*math.sin(a),8.2)],.03,.03,m)
    box('v',(.9,.05,.4),(1.3,0,8.25),(0,0,0),rd,.02); box('b',(1.1,.7,1.3),(.05,-.35,2.2),(0,0,0),wh,.06); box('d',(.8,.05,1.),(.05,-.72,2.2),(0,0,0),dk,.02); box('sp',(1.9,.08,1.3),(0,-.6,4.4),(D(-35),0,0),dk,.02); box('sf',(2.,.05,1.4),(0,-.55,4.38),(D(-35),0,0),wh,.02)
    for k in range(8): z=.35+k*1.02; box('r',(.27,.27,.34),(0,0,z),(0,0,0),rd if k%2 else wh,.05)
    drift(2.2,.6); shotP('glacia_prop_5',5.6,10,380)
def bigcry(name,L,seed,n,h0,lean,wid,hei,col,px=380):
    light(up=(1.,.9,1.2),mid=(.8,.7,.85),low=(.35,.26,.42)); ps=[cry(a,b,i+seed,.06,.6) for i,(a,b) in enumerate(L)]; r=np.random.default_rng(seed)
    for k in range(n): a=r.random()*6.28; l=r.uniform(.12,lean)*(k>0); h=h0 if k==0 else h0*r.uniform(.22,.72); inst(ps[0 if k==0 else r.integers(len(ps))],(math.cos(a)*h0*.11*(k>0),math.sin(a)*.4-.2,.05),(-abs(l*math.sin(a))*.6,l*math.cos(a)*1.1,a),(h*r.uniform(.55,.82),)*2+(h,))
    m=capm(*col,.6,.9,2.); m2=np.random.default_rng(seed+1)
    for k in range(9): s=m2.uniform(.3,.75)*h0/5; block(seed+k,m,(m2.normal(0,h0*.2),-.5-m2.random()*.6,s*.25),(s*1.3,s,s*.8),(0,0,k))
    shotP(name,wid,hei,px)
def capm2(*a): return capm(*a)
ROC=('#4a3690','#8f74cc','#b79ce6')
def M0(): bigcry('gemini_prop_0',CR,31,19,6.,.8,8.4,7.4,ROC)
def M1(): bigcry('gemini_prop_1',[('#86206e','#f49ad4'),('#14608a','#8ce8e0'),('#5422a0','#c398f6')],44,13,3.8,.95,6.,4.8,ROC,300)
def M5(): bigcry('gemini_prop_5',[('#281c84','#9f92f4'),('#36148c','#ba88f4'),('#1c2f98','#86c6f6')],52,11,11.,.42,8.4,12.4,('#33256e','#6a56b0','#8f7cd0'),440)
def pinkleaf(): 
    m=leafmat('leaf',.3)
    for n in m.node_tree.nodes:
        if n.type=='MIX': [setattr(i,'default_value',(1.,.35,.65,1)) for i in n.inputs if i.type=='RGBA' and not i.is_linked]
    return m
def M2():
    light(up=(1.,.9,1.1),mid=(.8,.7,.82),low=(.30,.22,.26)); r=np.random.default_rng(6); lm=leafmat('leaf',.25); P=[];O=[]
    for cx,cz,R in((-1.6,.9,1.05),(0,1.35,1.45),(1.5,1.0,1.15),(.7,.7,1.),(-.7,.7,1.)): n=2600; u=r.standard_normal((n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); k=1+.16*np.sin(5*u[:,:1]+cx)*np.cos(6*u[:,2:]); q=u*R*k*r.random((n,1))**.22+[cx,r.uniform(-.3,.3),cz]; m=q[:,2]>.05; P.append(q[m]); O.append(u[m]+[0,0,.3])
    leaves(np.vstack(P),.155,('#4a2a66','#6f3f8a','#a058a8','#d58ccc'),r,lm,np.vstack(O)); fs=rose(r,0,0,[bl.mat('f%d'%i,lin(c),.55) for i,c in enumerate(('#f0709f','#f6d3e2','#c83a78'))]); Q=np.vstack(P); B=np.vstack(O)
    for i in r.choice(len(Q),620):
        if B[i,1]<-.3: inst(fs[r.choice(3,p=(.55,.15,.3))],Q[i]+B[i]*.13,tuple(r.random(3)*2),r.uniform(.55,1.05))
    grassblades(240,(-2.6,2.6),(-1.2,.6),.7,r,pinkleaf(),('#6d2f6e','#a8487f','#e07ab0','#ffc0dd'),w=.05); shotP('gemini_prop_2',6.4,3.6,300)
def M3():
    light(up=(1.,.9,1.1),mid=(.8,.7,.82),low=(.30,.22,.26)); broadleaf(7,11,('#7a2f7c','#b04a96','#dc7ab4','#f6bcd8'),1.,pinkleaf(),barkmat((.10,.07,.13),(.36,.27,.40))); grassblades(160,(-1.1,1.1),(-1.2,.6),.7,np.random.default_rng(1),pinkleaf(),('#6d2f6e','#a8487f','#e07ab0','#ffc0dd'),w=.05); shotP('gemini_prop_3',13,14,430)
def M4():
    light(up=(1.,.92,1.2),mid=(.8,.75,.85),low=(.34,.30,.42),st=.55,key=3.); m=capm('#8a80a8','#c6bede','#f0ecfa',.6,.75,1.3); r=np.random.default_rng(3)
    from mathutils import noise as mn
    for x,h,s in((-.9,5.,1.),(1.2,3.6,.9),(2.7,1.6,.7),(-2.8,1.5,.75)):   # wind-worn pillars: harder and softer layers, a wide cap
        nu,nv=90,40; V=[]; rr=r.random(3)*6
        for k in range(nu):
            t=k/(nu-1); z=t*h; w=s*(.80-.34*t+.10*math.sin(z*3.1/s+rr[0])+.07*math.sin(z*7.3/s+rr[1])+.42*max(0,(t-.82)/.18)**.6); w*=1 if t<.96 else math.sqrt(max(0,1-((t-.96)/.04)**2)); ox=.16*math.sin(z*.9+rr[2])
            for j in range(nv): an=j*2*math.pi/nv; p=Vector((math.cos(an),math.sin(an),0)); n=mn.fractal(Vector((p.x*1.3+x*9,p.y*1.3,z*1.6)),.8,2.,5); V.append((x+ox+p.x*w*(1+.16*n),p.y*w*(1+.16*n),z+.04*n))
        mesh('hoo',V,gridf(nu,nv,True)[:,::-1],m)
    drift(3.9,.6,2,None,'#cdc4e2'); shotP('gemini_prop_4',8,6.8,340)
if __name__=='__main__':
    for a in sys.argv[1:]:
        bl.reset(32)
        try: globals()[a]()
        except Exception: import traceback; traceback.print_exc()
