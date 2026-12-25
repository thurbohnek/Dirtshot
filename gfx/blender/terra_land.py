"""Terra, biomes 1 desert, 2 tundra, 3 volcano: hills (far 0, near 1) and the turf strip.  python3 terra_land.py h01 h11 h02 h12 h03 h13 t1 t2 t3
   Same size, light and ridge envelope as land.py (biome 0), so kitHills can cross-fade them."""
from land import *
from mats import stone,rockmat,sm
TMP=os.environ.get('GFXTMP','/tmp/tr/r')+'/'; os.makedirs(TMP,exist_ok=True); A=lambda c:np.array(lin(c)); f1=lambda v:np.clip(v,0,1)[...,None]; W=102.4
HAZE={1:('#ead9c0','#ecd6b4'),2:('#cfe0ee','#d8e6f0'),3:('#a79ca6','#95858c')}
def hz(g,yy,zz,k,b,LY):
    a=((.36,.24),(.14,.30)) if b!=3 else ((.42,.20),(.12,.34)); a=a[k]; f_=g.ma('ADD',a[0],g.ma('MULTIPLY',g.ma('DIVIDE',yy,LY),a[1])); low=g.ma('MULTIPLY',g.ramp(zz,9. if k==0 else 3.,-3.),.22 if k==0 else .10); fc=g.ma('ADD',f_,low,clamp=True)
    e=g.n('Emission',Color=lin(HAZE[b][k]),Strength=1.); m=g.n('MixShader',i0=fc); g.t.links.new(g.b.outputs[0],m.node.inputs[1]); g.t.links.new(e,m.node.inputs[2]); g.t.links.new(m,g.o.inputs[0])
def hills(k,b):
    s=bl.reset(24); tilt=D(6 if k==0 else 11); LY=120. if k==0 else 70.; nx,ny=768,420; x=np.arange(nx)*W/nx; y=np.linspace(0,LY,ny); r=np.random.default_rng(20+k+b*10); P=lambda sd,lo,hi,be:pn2(sd,nx,ny,W,LY,lo,hi,be); m1=P(60+k+b,16,.6,1.6); m2=P(70+k+b,3,.3,1.); em=np.zeros((ny,nx)); e=np.clip(y/LY*1.35,0,1)[:,None]
    if k==0 and b==1:   # mesas and buttes in layers
        a=P(41,60,18,2.4); q=P(141,34,3.2,2.0)+.35*a; dune=1.2*P(142,30,6,2.2); mesa=sm(.92,1.10,q)*(7.6+1.2*a)+sm(1.45,1.58,q)*3.; tal=sm(.30,1.,q)*3.4; H=e**1.1*7.+dune*(.4+e)+(mesa+tal)*sm(.10,.28,e)-2.2; H=17*np.tanh(H/17); H+=.22*P(43,4,.8,1.4)*sm(.8,1.1,q)
    elif k==0 and b==2: # sharp snowy mountains
        a=P(41,60,18,2.4); rg=1-np.abs(P(42,40,2.2,2.1))*.75; H=(e**1.2*(15+5.5*a+12.5*rg*(e**.8))-3.5)*.62; H=17*np.tanh(H/17); H=np.maximum(H,-3.)+.30*P(43,5,.9,1.5)*e
    elif k==0:          # dark ridges with two cones
        a=P(41,60,18,2.4); rg=1-np.abs(P(44,30,2.,2.0))*.75; H=(e**1.2*(9+5.*a+9.*rg*(e**.8))-3.5)*.55; GX_,GY_=np.meshgrid(x,y)
        for cx,cy,R,h in((26,76,19,15.5),(73,92,23,16.5)):
            dx=(GX_-cx+W/2)%W-W/2; d=np.hypot(dx,(GY_-cy)*1.0); th=np.arctan2(GY_-cy,dx); g_=1+.045*np.sin(th*19+2*m1)+.03*np.sin(th*31); c=h*np.clip(1-d/R*g_,0,1)**1.35*1.14; c=np.where(d<2.9,np.minimum(c,h*.80+.22*d*d*.55-.4),c); H=np.where(c>1,np.maximum(H*np.clip(d/R,.2,1),c),H); em=np.maximum(em,np.exp(-(d/2.6)**2)); fl=np.exp(-((np.sin(th*2.5+1+.5*np.sin(d*.6)+.25*m2))-1)**2*420)*(d<R*.72)*(d>1.5)*(GY_<cy); em=np.maximum(em,.75*fl*np.clip(1.2-d/R*1.3,0,1))
        H=17*np.tanh(H/17)+.2*P(43,5,1.0,1.5)*e
    elif b==1:          # dunes with a sharp crest
        GX_,GY_=np.meshgrid(x,y); a=P(52,60,16,2.6); ph=(GX_*3/W+GY_/15+.17*P(152,50,10,2.4)); t=ph%1; crest=np.where(t<.70,(t/.70)**1.5,((1-t)/.30)**1.1); H=e**1.05*5.+a*(.7+1.6*e)+crest*(1.5+2.6*e)-1.5+.03*P(53,4,1.,1.4); H+=.035*np.sin(ph*150+m1*1.5)*(1-e)
    else: a=P(52+b,60,16,2.6) if b==3 else P(52,60,16,2.6); H=e**1.05*5.6+a*(.7+2.1*e)-.6+(.05 if b==2 else .16)*P(53,4,1.,1.4)
    if k==1: H[0]=-14
    gy,gx=np.gradient(H,y,x); sl=np.hypot(gx,gy)
    if b==1:
        c=A('#c79a66')+(A('#d9b586')-A('#c79a66'))*f1(m1*.35+.5)
        if k==0: bands=.5+.5*np.sin(H*2.6+.5*m1)+.35*np.sin(H*6.1); rock=f1((sl-.55)*2.5); rc=A('#a4532f')+(A('#d2905c')-A('#a4532f'))*f1(bands*.7); rc=rc*(1+.10*m2[...,None]); c=c+(rc-c)*rock; top=f1((H-9)/2)*(1-rock); c=c+(A('#cf9660')-c)*top*.6
        else: c=c*(1+.03*m2[...,None])
    elif b==2:
        c=A('#f3f7fb')+(A('#dfeaf4')-A('#f3f7fb'))*f1(m1*.35+.5)
        if k==0: rock=f1((sl-1.02+.22*m2+.1*m1)*3.2); c=c+((A('#55606e')+(A('#8a8f98')-A('#55606e'))*f1(.5+.3*m2))-c)*rock
    else:
        c=A('#2d282b')+(A('#4b4143')-A('#2d282b'))*f1(m1*.4+.45); c=c*(1+.12*m2[...,None])
        if k==0: c=c+(A('#5d4a48')-c)*f1((H-8)/9)*.6
        else:
            n=P(77,26,3.,1.7); cr=np.exp(-(n/.045)**2)*np.clip(P(78,30,10,2)*1.1-.35,0,1); em=cr; c=c+(A('#6c5a50')-c)*f1((P(75,30,12,1.5)-1.)*3)*.5
    g=N('land'); p=g.pos(); z=g.n('SeparateXYZ',i0=p); yy,zz=z.node.outputs[1],z.node.outputs[2]; g.bs(Base_Color=g.n('Attribute',0,_p=dict(attribute_name='c')),Roughness=.95); g.b.inputs['Specular IOR Level'].default_value=.1
    if b==3: ea=g.n('Attribute',2,_p=dict(attribute_name='e')); g.set(g.b.inputs['Emission Color'],lin('#ff4a06')); g.set(g.b.inputs['Emission Strength'],g.ma('MULTIPLY',ea,2.2 if k==0 else 2.6))
    if b==2: g.set(g.b.inputs['Subsurface Weight'],.0)
    hz(g,yy,zz,k,b,LY); X=np.concatenate([x-W,x,x+W]); GX,GY=np.meshgrid(X,y); sel=(X>-14)&(X<W+14); n=sel.sum(); T=lambda q:np.concatenate([q,q,q],1)[:,sel]; o=mesh('land',np.stack([GX[:,sel],GY[:,sel],T(H)],-1).reshape(-1,3),gridf(ny,n)[:,::-1],g.m); attr(o,'c',T(c).reshape(-1,3)); attr(o,'e',T(em).ravel())
    def tm(ca,cb,snow=0,col2='#f4f8fc'):
        g=N('tree'); p=g.pos(); q=g.n('SeparateXYZ',i0=p); c=g.mix(g.n('ObjectInfo',5),ca,cb)
        if snow: up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); c=g.mix(g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',g.noise(3.2,4,.6,p),.5),1.4)),.42-snow,.62-snow),c,lin(col2))
        g.bs(Base_Color=c,Roughness=.95); g.bump(g.noise(2.2,4,.7,p),.9,.3); hz(g,q.node.outputs[1],q.node.outputs[2],k,b,LY); return g.m
    fo=P(80+k,18,4,1.8); cnt=0
    if b==1: pr=[lump(i+5,tm(lin('#6d7038'),lin('#97894a'))) for i in range(3)]; N_=0 if k==0 else 750; sz=(.12,.34); th=1.15; hh=(.6,.9)
    elif b==2: pr=[lump(i,tm(lin('#24423a'),lin('#3d5a4c'),.12),1,True) for i in range(3)]; N_=3600 if k==0 else 2600; sz=(.28,.5) if k==0 else (.5,1.05); th=.1 if k==0 else .75; hh=(.9,1.3)
    else: pr=[lump(i,tm(lin('#1b1719'),lin('#3a3032')),1,True) for i in range(2)]+[stone(i+3,tm(lin('#221d20'),lin('#443a3c')),.8,.6,3) for i in range(3)]; N_=0 if k==0 else 800; sz=(.18,.5); th=.5; hh=(1.,1.7)
    for _ in range(N_):
        i,j=r.integers(nx),r.integers(6,ny-4)
        if fo[j,i]<th and r.random()>(.02 if b==2 else .03): continue
        if k==0 and (H[j,i]>8+2*m1[j,i] or sl[j,i]>1.1): continue
        if em[j,i]>.05: continue
        sc=r.uniform(*sz); q0=pr[r.integers(len(pr))]; cnt+=1; ro=r.random()*6.28; sz_=sc*r.uniform(*hh); 
        if b==3 and q0 in pr[:2]: sc*=.55; sz_=sc*r.uniform(1.8,2.6)
        for q in(-1,0,1):
            if -3<x[i]+q*W<W+3: inst(q0,(x[i]+q*W,y[j],H[j,i]-.08),(0,0,ro),(sc,sc,sz_))
    print('things',cnt); bl.world((.62,.78,1.) if b!=3 else (.72,.70,.80),.62 if b==2 else .75); bl.sun((D(56),0,D(-48)),{1:3.7,2:3.2,3:4.2}[b],.02,(1,.93,.80))
    d=300; bl.ortho(W,rot=(D(90)-tilt,0,0),loc=(W/2,-d*math.cos(tilt),d*math.sin(tilt)+(256-112)/10./math.cos(tilt))); bpy.context.scene.camera.data.clip_end=900; f=TMP+f'h{k}{b}.png'; bl.render(f,1024,512); post(k,b)
def post(k,b):
    im=grade(Image.open(TMP+f'h{k}{b}.png'),1.08 if b!=2 else 1.12,1.10,40,1.0 if b!=2 else .93); a=np.asarray(im).astype(float); R=np.arange(512)[:,None]; low=np.median(a[360:392,:,:3].reshape(-1,3),0); t=np.clip((R-372)/30,0,1)[...,None]; a[...,:3]=a[...,:3]*(1-t)+low*t; a[...,3]=np.where(R>400,255,a[...,3])*np.clip((508-R)/70,0,1)
    if b==3: m=np.clip((a[...,0]-a[...,1]-38)/90,0,1)[...,None]; a[...,:3]=a[...,:3]*(1-m)+np.array([255,132,48])*m   # lava seen through haze turns pink: back to orange
    Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(OUT+f'terra_hills{k}_b{b}.png')
def turf(b):
    """512x64, 8 px per unit, ground line y=22 = z 0; the lower edge is broken up and faded into the ground texture below"""
    s=bl.reset(40); r=np.random.default_rng(30+b); L_=64.; nx,ny=768,48; studio(up=(.8,.95,1.2),mid=(.7,.75,.8),low={1:(.40,.30,.18),2:(.5,.58,.68),3:(.30,.20,.16),4:(.3,.32,.36)}[b],strength=.8); bl.sun((D(50),0,D(-30)),4.2 if b!=2 else 2.,.08,(1,.94,.82))
    x=np.linspace(0,L_,nx,endpoint=False); e=pn2(1+b,nx,8,L_,4,16,.8,1.2)[0]; e2=pn2(5+b,nx,8,L_,4,5,.5,1.)[0]; n3=pn2(2+b,nx,ny,L_,4,3 if b!=2 else 6,.2 if b!=2 else .8,1. if b!=2 else 1.6); dep=2.6+.3*np.clip(e,-1.5,2); X=np.concatenate([x+k*L_ for k in(-1,0,1)]); V=[];C=[];E=[]
    pal={1:('#efcf92','#d8ab63','#c8974f'),2:('#fbfdff','#e4eef8','#b4d2ea'),3:('#3b3336','#292326','#1f1a1c'),4:('#8b93a0','#626d7e','#46536a')}[b]; c0,c1,c2=[A(q) for q in pal]
    for j,q in enumerate(np.linspace(0,1,ny)):
        z=(.30+.10*np.clip(e2,-1.5,1.5))*(1-q)**.5-q*dep if b<3 else .22*(1-q)+.16*n3[j]*(1-q)-q*dep; bul={1:.75,2:1.15,3:.55,4:.5}[b]; yy=-.6-bul*np.sin(np.pi*min(q*1.25,1))**.8+.5*q**3-{1:.05,2:.10,3:.26,4:.2}[b]*n3[j]
        V.append(np.stack([X,np.tile(yy,3),np.tile(z,3)],-1)); w=np.clip(q*2+.12*n3[j],0,1)[:,None]; w2=np.clip(q*2-1+.15*n3[j],0,1)[:,None]; c=c0*(1-w)+c1*w; c=c*(1-w2)+c2*w2; c=c*(1+{1:.06,2:.0,3:.2,4:.12}[b]*n3[j][:,None]); C.append(np.tile(c,(3,1)))
        ck=np.exp(-(pn2(90,nx,ny,L_,4,7,.5,1.2)[j]/.07)**2)*np.clip(pn2(91,nx,ny,L_,4,14,5,2.)[j]*.9-.45,0,1)*np.clip(q*6,0,1); E.append(np.tile(ck if b==3 else ck*0,3))
    g=N('turf'); at=g.n('Attribute',0,_p=dict(attribute_name='c')); g.bs(Base_Color=at,Roughness={1:.95,2:.6,3:.8,4:.9}[b]); g.bump(g.noise({1:9,2:3,3:6,4:5}[b],5,.7,g.pos()),{1:.35,2:.12,3:.8,4:.7}[b],.1)
    if b==3: g.set(g.b.inputs['Emission Color'],lin('#ff5a12')); g.set(g.b.inputs['Emission Strength'],g.ma('MULTIPLY',g.n('Attribute',2,_p=dict(attribute_name='e')),5.))
    if b==2: g.bs(Subsurface_Weight=.35,Subsurface_Scale=.4); g.b.inputs['Subsurface Radius'].default_value=(.5,.8,1.)
    o=mesh('turf',np.stack(V).reshape(-1,3),gridf(ny,3*nx),g.m); attr(o,'c',np.stack(C).reshape(-1,3)); attr(o,'e',np.concatenate(E)); lm=leafmat('g',.3)
    def put(pr,n,sm_,zr,yr,fz=1.):
        for _ in range(n):
            a,sc,z,y=r.uniform(0,L_),r.uniform(*sm_),r.uniform(*zr),r.uniform(*yr); q=pr[r.integers(len(pr))]; ro=(r.random()*6,r.random()*6,r.random()*6)
            for i in(-1,0,1):
                if -2<a+i*L_<L_+2: inst(q,(a+i*L_,y,z),ro,(sc,sc,sc*fz))
    def tufts(n,m,h,cols,sp=.35,w=.05):
        xs=[];
        for _ in range(n):
            cx=r.uniform(0,L_); 
            for i in(-1,0,1):
                if -2<cx+i*L_<L_+2: grassblades(m,(cx+i*L_-sp,cx+i*L_+sp),(-1.2,-.5),h*1.,np.random.default_rng(int(cx*1000)),lm,cols,w=w,z=lambda a,b_:np.full(len(a),.15),lean=.7)
    if b==1: tufts(17,46,1.9,('#8a7434','#b59a4c','#d8bf74','#efdca0')); tufts(12,22,1.1,('#77733a','#9c9448','#c7b768','#e4d592')); pr=[stone(i,rockmat('s',lin('#a8784a'),lin('#e0b98a')),.8,.4,3) for i in range(4)]; put(pr,40,(.10,.30),(.05,.22),(-1.3,-.7)); put(pr,46,(.08,.22),(-1.9,-.4),(-1.5,-1.2))
    if b==2:
        tufts(9,16,1.5,('#7a6a4a','#a08a5c','#c9b688','#eee6d2'),.25); ic=bl.mat('ice',lin('#bfe0f4'),.08); ic.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.5
        for _ in range(38):
            a=r.uniform(0,L_); l=r.uniform(.3,.95); 
            for i in(-1,0,1):
                if -2<a+i*L_<L_+2: bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.09+.05*l,radius2=.005,depth=l,location=(a+i*L_,-1.55,-1.35-l/2),rotation=(D(180),0,0)); bpy.context.object.data.materials.append(ic)
        sn=bl.mat('sn',lin('#f6fafe'),.7); pr=[stone(i,sn,.8,0,3) for i in range(3)]; put(pr,26,(.25,.75),(-.05,.12),(-1.2,-.3),.7)
    if b==4: rm=rockmat('s',lin('#4a5564'),lin('#a3a8ad'),.85); pr=[stone(i,rm,.8,.7,3) for i in range(5)]; put(pr,80,(.18,.62),(-.12,.18),(-1.3,-.3)); put(pr,60,(.12,.4),(-2.2,-.4),(-1.4,-1.1))
    if b==3: rm=rockmat('s',lin('#1d181a'),lin('#4c4144'),.8); pr=[stone(i,rm,.8,.7,3) for i in range(5)]; put(pr,95,(.12,.48),(-.05,.28),(-1.3,-.3)); put(pr,60,(.10,.34),(-2.0,-.3),(-1.4,-1.1))
    bl.ortho(L_,loc=(L_/2,-50,-(32-22)/8.)); f=TMP+f't{b}.png'; bl.render(f,512,64); im=grade(Image.open(f),1.08,1.06,40,1.05); a=np.asarray(im).astype(float); R=np.arange(64)[:,None]; q=np.interp(np.arange(512)/8,x,e); q2=pn2(9,512,64,64.,8.,2.,.3,.8); a[...,3]*=np.clip((41+2.2*q+2.2*q2-R)/(7. if b!=2 else 4.),0,1); Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(OUT+f'terra_turf_b{b if b<4 else "m"}.png')
if __name__=='__main__':
    for a in sys.argv[1:]:
        try: turf(int(a[1])) if a[0]=='t' else hills(int(a[1]),int(a[2])); print('DONE',a,flush=True)
        except Exception: import traceback; traceback.print_exc()
