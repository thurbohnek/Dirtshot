from plants import *
from PIL import Image
def pn2(seed,nx,ny,lx,ly,lo,hi,beta,ax=1.):
    """periodic noise on a lx*ly patch; lo..hi = wavelengths in units (long..short)"""
    r=np.random.default_rng(seed); kx,ky=np.meshgrid(np.fft.fftfreq(nx,lx/nx)*ax,np.fft.fftfreq(ny,ly/ny)); f=np.hypot(kx,ky); f[0,0]=1; A=np.where((f>=1/lo)&(f<=1/hi),f**-beta,0); h=np.fft.ifft2(np.fft.fft2(r.standard_normal((ny,nx)))*A).real; return h/h.std()
def grass():
    s=bl.reset(48); r=np.random.default_rng(3); L_=64.; lm=leafmat('g',.35); studio(up=(.8,.95,1.2),mid=(.7,.75,.8),low=(.3,.24,.18),strength=.8); bl.sun((D(50),0,D(-30)),4.4,.08,(1,.94,.82))
    nx,ny=768,40; e=pn2(1,nx,8,L_,4,16,.35,.9)[0]; x=np.linspace(0,L_,nx,endpoint=False); dep=2.0+.42*np.clip(e,-1.6,2.2); X=np.concatenate([x+k*L_ for k in(-1,0,1)]); n3=pn2(2,nx,ny,L_,4,3,.15,.9)
    t=np.linspace(0,1,ny); V=[];C=[]; top=np.array(lin('#4f7a24')); sl=np.array(lin('#8a5a34')); s2=np.array(lin('#5f3b20'))
    for j,q in enumerate(t):
        z=.12-q*dep; yy=-1.0-.75*np.sin(np.pi*min(q*1.15,1))+.6*q**3-.16*n3[j]; V.append(np.stack([X,np.tile(yy,3),np.tile(z,3)],-1)); f=np.clip((q*dep-.35-.22*n3[(j*3)%ny])/.35,0,1)[:,None]; c=top*(1-f)+(sl*(1-q)+s2*q)*f*(1+.18*n3[j][:,None]); C.append(np.tile(c,(3,1)))
    g=N('turf'); g.bs(Base_Color=g.n('Attribute',0,_p=dict(attribute_name='c')),Roughness=.95); o=mesh('turf',np.stack(V).reshape(-1,3),gridf(ny,3*nx),g.m); attr(o,'c',np.stack(C).reshape(-1,3))
    mt=lm; cols=('#2f6b18','#4f9422','#7dbb33','#b9dc5c')
    grassblades(5200,(0,L_),(-1.9,1.2),2.1,r,mt,cols,w=.075,periodic=L_,lean=.30); grassblades(3200,(0,L_),(-2.1,-1.),1.15,r,mt,('#3a7a1c','#5fa52a','#8ecb3c','#c4e36a'),w=.07,periodic=L_,lean=.5)
    # overhanging tufts: same blades drooping over the edge
    n=1500; xx=r.uniform(0,L_,n); ln=r.uniform(.45,1.25,n); sx=r.normal(0,.35,n); k=np.linspace(0,1,5); V=[];C=[]; c0=np.array(lin('#3f7f1e')); c1=np.array(lin('#93cc40')); m=r.random((n,1))
    for q in k:
        z=.15+.25*np.sin(q*2.2)-ln*q**2; y=-1.7-.55*q**.7; w=.075*(1-q**2)+.004
        for sg in(-1,1): V.append(np.stack([xx+sx*q+sg*w,y+0*xx,z],-1)); C.append((c0+(c1-c0)*m)*(.7+.5*q))
    V=np.stack(V,1); C=np.stack(C,1); b=np.arange(n)[:,None,None]*10; F=(b+np.array([[2*i,2*i+1,2*i+3,2*i+2] for i in range(4)])[None]).reshape(-1,4); V=np.concatenate([V+[a*L_,0,0] for a in(-1,0,1)]); o=mesh('ov',V.reshape(-1,3),np.concatenate([F+a*n*10 for a in range(3)]),mt); attr(o,'c',np.concatenate([C]*3).reshape(-1,3))
    rm=bl.mat('rt',lin('#a87f54'),.9)
    for _ in range(46):
        a=r.uniform(0,L_); l=r.uniform(.4,1.3); p=[(a+r.normal(0,.06)*k+.1*math.sin(k+a),-1.8,-1.2-dep[int(a/L_*nx)%nx]*.25-l*k/7) for k in range(8)]
        for i in(-1,0,1):
            if -2<a+i*L_<L_+2: tube([(p_[0]+i*L_,p_[1],p_[2]) for p_ in p],.05,.012,rm)
    for col,nn in((lin('#fff6e6'),16),(lin('#ffd23a'),12)):       # few small meadow flowers
        fm=bl.mat('fl',col,.6); bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=.17); f=bpy.context.object; f.scale=(1,1,.6); f.location=(0,200,0); f.data.materials.append(fm)
        for _ in range(nn):
            a,z=r.uniform(0,L_),r.uniform(1.0,1.8)
            for i in(-1,0,1):
                if -1<a+i*L_<L_+1: inst(f,(a+i*L_,-1.5,z),(0,0,0),(1,1,.6))
    # ground line at y=22 of 64 -> z=0 ; 8 px per unit
    bl.ortho(L_,loc=(L_/2,-50,-(32-22)/8.)); f='/tmp/real/grass.png'; bl.render(f,512,64); grade(Image.open(f),1.1,1.12,40,1.08).save(OUT+'grass.png')
def lump(seed,mt,h=1.,sharp=False):
    """small distant tree: noisy blob or cone"""
    from mathutils import noise as mn
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3); o=bpy.context.object; me=o.data; v=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); q=np.array([mn.fractal(Vector((*(p*2.4+seed*5),)),.7,2.,3) for p in v])
    if sharp: t=(v[:,2]+1)/2; v[:,:2]*=((1-t)**.8*.9+.02)[:,None]/np.maximum(np.hypot(v[:,0],v[:,1]),.25)[:,None]*np.hypot(v[:,0],v[:,1])[:,None]*.8*(1+.35*q)[:,None]; v[:,2]=v[:,2]*1.5+1.3
    else: v*=(1+.32*q)[:,None]*np.array([1,1,.95]); v[:,2]+=.75
    me.vertices.foreach_set('co',v.astype(np.float32).ravel()); me.materials.append(mt); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); o.location=(0,500,0); return o
def hills(k):
    s=bl.reset(32); W=102.4; tilt=D(6 if k==0 else 11); haze=lin('#c3dbe6') if k==0 else lin('#bcd8dc'); LY=120. if k==0 else 70.
    nx,ny=768,420; x=np.arange(nx)*W/nx; y=np.linspace(0,LY,ny); r=np.random.default_rng(20+k)
    if k==0: # mountains
        a=pn2(41,nx,ny,W,LY,60,18,2.4); rg=1-np.abs(pn2(42,nx,ny,W,LY,40,2.6,2.3))*.75; e=np.clip(y/LY*1.35,0,1)[:,None]; H=(e**1.2*(15+5.5*a+10.5*rg*(e**.8))-3.5)*.60; H=16.5*np.tanh(H/16.5); H=np.maximum(H,-3.)+.25*pn2(43,nx,ny,W,LY,5,1.2,1.6)*e
    else:
        a=pn2(52,nx,ny,W,LY,60,16,2.6); e=(y/LY)[:,None]; H=e**1.05*5.5+a*(.7+2.1*e)-.6+.05*pn2(53,nx,ny,W,LY,4,1.,1.4); H[0]=-14
    gy,gx=np.gradient(H,y,x); sl=np.hypot(gx,gy); m1=pn2(60+k,nx,ny,W,LY,16,.6,1.6); m2=pn2(70+k,nx,ny,W,LY,3,.3,1.); A=lambda c:np.array(lin(c)); f=lambda v:np.clip(v,0,1)[...,None]
    if k==0:
        c=A('#5d8a4a')+(A('#86a55a')-A('#5d8a4a'))*f(m1*.4+.5); wood=f((m1+.6-sl*.3)*2)*f((9-H)/4); c=c+(A('#2f5c3c')-c)*wood; rock=f((sl-.75+.12*m2)*3)+f((H-13+2*m1)/5); rock=np.clip(rock,0,1); c=c+((A('#7d7f86')+(A('#a9a49a')-A('#7d7f86'))*f(.5+.3*m2))-c)*rock
    else:
        c=A('#6c9440')+(A('#98ae5a')-A('#6c9440'))*f(m1*.45+.5); c=c*(1+.05*m2[...,None]); fld=pn2(75,nx,ny,W,LY,30,12,1.5); c=c+(A('#c0b46a')-c)*(f((fld-1.2)*5)*.6)
    g=N('land'); geo=g.pos(); z=g.n('SeparateXYZ',i0=geo); yy=z.node.outputs[1]; col=g.n('Attribute',0,_p=dict(attribute_name='c')); g.bs(Base_Color=col,Roughness=.95); g.b.inputs['Specular IOR Level'].default_value=.1
    def hz(g,yy,zz):
        a=(.50,.20) if k==0 else (.20,.36); f_=g.ma('ADD',a[0],g.ma('MULTIPLY',g.ma('DIVIDE',yy,LY),a[1])); low=g.ma('MULTIPLY',g.ramp(zz,9. if k==0 else 3.,-3.),.22 if k==0 else .12); fc=g.ma('ADD',f_,low,clamp=True); e=g.n('Emission',Color=haze,Strength=1.); m=g.n('MixShader',i0=fc); g.t.links.new(g.b.outputs[0],m.node.inputs[1]); g.t.links.new(e,m.node.inputs[2]); g.t.links.new(m,g.o.inputs[0])
    hz(g,yy,z.node.outputs[2]); X=np.concatenate([x-W,x,x+W]); GX,GY=np.meshgrid(X,y); sel=(X>-14)&(X<W+14); n=sel.sum(); T=lambda q:np.concatenate([q,q,q],1)[:,sel]
    o=mesh('land',np.stack([GX[:,sel],GY[:,sel],T(H)],-1).reshape(-1,3),gridf(ny,n)[:,::-1],g.m); attr(o,'c',T(c).reshape(-1,3))
    def tm(a,b):
        g=N('tree'); p=g.pos(); q=g.n('SeparateXYZ',i0=p); g.bs(Base_Color=g.mix(g.n('ObjectInfo',5),a,b),Roughness=.95); g.bump(g.noise(2.2,4,.7,p),.9,.3); hz(g,q.node.outputs[1],q.node.outputs[2]); return g.m
    con=[lump(i,tm(lin('#1d4a2c'),lin('#37693a')),1,True) for i in range(3)]; dec=[lump(i+5,tm(lin('#3c6f24'),lin('#7fa53a'))) for i in range(4)]; fo=pn2(80+k,nx,ny,W,LY,18,4,1.8); cnt=0
    N_=5200 if k==0 else 3600
    for _ in range(N_):
        i,j=r.integers(nx),r.integers(6,ny-4); dn=fo[j,i]
        if k==0:
            if H[j,i]>9+2*m1[j,i] or sl[j,i]>1.1 or dn<-.2: continue
            sc=r.uniform(.28,.5); pr=con[r.integers(3)] 
        else:
            if dn<.95 and r.random()>.02: continue
            sc=r.uniform(.45,1.0)*(1.15 if dn>.75 else .9); pr=(con[r.integers(3)] if m1[j,i]>.2 else dec[r.integers(4)])
        cnt+=1
        for q in(-1,0,1):
            xx=x[i]+q*W
            if -3<xx<W+3: inst(pr,(xx,y[j],H[j,i]-.08),(0,0,r.random()*6.28),(sc,sc,sc*r.uniform(.9,1.3)))
    print('trees',cnt)
    w=bpy.context.scene.world; bl.world((.62,.78,1.),.75); bl.sun((D(56),0,D(-48)),4.2,.02,(1,.93,.80))
    # row 400 of 512 = z 0 at y 0 ; the camera looks slightly down
    d=300; bl.ortho(W,rot=(D(90)-tilt,0,0),loc=(W/2,-d*math.cos(tilt),d*math.sin(tilt)+(256-112)/10./math.cos(tilt))); bpy.context.scene.camera.data.clip_end=900; f=f'/tmp/real/h{k}.png'; bl.render(f,1024,512); post(k)
def post(k):
    im=grade(Image.open(f'/tmp/real/h{k}.png'),1.08,1.10,40,1.0); a=np.asarray(im).astype(float); R=np.arange(512)[:,None]; low=np.median(a[360:392,:,:3].reshape(-1,3),0); t=np.clip((R-372)/30,0,1)[...,None]; a[...,:3]=a[...,:3]*(1-t)+low*t; a[...,3]=np.where(R>400,255,a[...,3])*np.clip((508-R)/70,0,1); Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(OUT+f'hills{k}.png')
if __name__=='__main__':
    for a in sys.argv[1:] or ['g','0','1']:
        try: grass() if a=='g' else hills(int(a))
        except Exception: import traceback; traceback.print_exc()
