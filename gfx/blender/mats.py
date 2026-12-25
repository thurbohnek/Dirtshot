"""seamless ground textures: periodic height/colour fields (numpy) -> dense displaced mesh + scattered stones -> Cycles"""
from common import *
from PIL import Image
G=512           # height samples per period; one period = 10 blender units
P=10.
def pn(seed,lo,hi,beta=1.6,ax=1.,az=1.):
    """periodic noise 0..1, band lo..hi cycles per tile"""
    r=np.random.default_rng(seed); k=np.fft.fftfreq(G,1/G); kx,ky=np.meshgrid(k*ax,k*az); f=np.hypot(kx,ky); f[0,0]=1; A=f**(-beta)*((f>=lo)&(f<=hi))
    h=np.fft.ifft2(np.fft.fft2(r.standard_normal((G,G)))*A).real; h-=h.mean(); h/=h.std()+1e-9; return np.clip(h*.18+.5,0,1)
def vor(seed,n,warp=0,sx=1.,sy=1.):
    """periodic voronoi: f1, f2-f1, cell id, with cell centres; sx/sy squash"""
    from scipy.spatial import cKDTree
    r=np.random.default_rng(seed); 
    p=[]; 
    while len(p)<n:   # relaxed-ish
        c=r.random((12,2)); 
        if p: q=np.array(p); d=np.abs(c[:,None]-q[None]); d=np.minimum(d,1-d); p.append(c[np.argmax(np.min(np.hypot(d[...,0]*sx,d[...,1]*sy),1))])
        else: p.append(c[0])
    p=np.array(p); t=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]); y,x=np.mgrid[0:G,0:G]/G
    if warp: x=x+(pn(seed+50,2,40,1.5)-.5)*warp; y=y+(pn(seed+51,2,40,1.5)-.5)*warp
    d,i=cKDTree(t*[sx,sy]).query(np.stack([x*sx,y*sy],-1),k=2); return d[...,0],d[...,1]-d[...,0],i[...,0]%n
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): return np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def L(h): return np.array(lin(h))
def ground(h,col,rough=.9,rgh=None,emi=None,estr=0,spec=.3,metal=0):
    """h in units, arrays indexed [row down, col]"""
    M=G//2; idx=np.arange(-M//2,G+M//2+1)[::1]; ix,iy=np.meshgrid(idx,idx); H=h[iy%G,ix%G]; n=len(idx)
    v=np.stack([ix/G*P,-H,-iy/G*P],-1).reshape(-1,3); g=N('g'); o=mesh('g',v,gridf(n,n)[:,::-1],g.m)
    attr(o,'c',col[iy%G,ix%G].reshape(-1,3)); g.bs(Base_Color=g.n('Attribute',0,_p=dict(attribute_name='c')),Roughness=rough,Metallic=metal); g.b.inputs['Specular IOR Level'].default_value=spec
    if rgh is not None: attr(o,'r',rgh[iy%G,ix%G].ravel()); g.bs(Roughness=g.n('Attribute',2,_p=dict(attribute_name='r')))
    if emi is not None: attr(o,'e',emi[iy%G,ix%G].reshape(-1,3)); g.bs(Emission_Color=g.n('Attribute',0,_p=dict(attribute_name='e')),Emission_Strength=estr)
    return o
def stone(seed,mt,flat=.75,ang=.0,sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1); o=bpy.context.object; me=o.data; n=len(me.vertices); v=np.empty(n*3,np.float32); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); r=np.random.default_rng(seed)
    for k in range(int(9+ang*10)):       # planar cuts make it a broken stone
        d=r.standard_normal(3); d/=np.linalg.norm(d); c=r.uniform(.62,.92); s=v@d; v-=np.outer(np.maximum(s-c,0)*(.8+ang*.2),d)
    from mathutils import noise as mn
    v*=1+.07*np.array([mn.fractal(Vector((*(q*1.6+seed*7),)),.8,2.1,4) for q in v])[:,None]; v*=[1,flat,r.uniform(.7,1)]
    me.vertices.foreach_set('co',v.ravel().astype(np.float32)); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.materials.append(mt); o.location=(0,500,0)
    if ang: me.set_sharp_from_angle(angle=.35)
    return o
def rockmat(name,a,b,rough=.75,scale=3.):
    g=N(name); p=g.obj(); f=g.noise(scale,8,.7,p); r=g.n('ObjectInfo',4) if False else g.n('ObjectInfo','Random' if False else 5) 
    c=g.mix(g.ramp(f,.3,.7),a,b); c=g.mix(g.ma('MULTIPLY',r,.55),c,(.5*a[0],.48*a[1],.45*a[2])); g.bs(Base_Color=c,Roughness=rough); g.bump(f,.5,.15); return g.m
def scatter(protos,n,smin,smax,h,seed,depth=.35,power=2.2,sep=.8,taken=None,zone=None):
    r=np.random.default_rng(seed); pts=[] if taken is None else taken; c=0
    for s in np.sort(smin+(smax-smin)*r.random(n)**power)[::-1]:
        for _ in range(30):
            x,y=r.random(2)*P
            if zone is not None and zone[int(y/P*G),int(x/P*G)]<r.random(): continue
            if all(math.hypot(min(abs(x-a),P-abs(x-a)),min(abs(y-b),P-abs(y-b)))>(s+t)*sep for a,b,t in pts): break
        else: continue
        pts.append((x,y,s)); o=protos[r.integers(len(protos))]; rot=r.random(3)*6.283; rot[0]=r.uniform(-.35,.35); rot[2]=r.uniform(-.35,.35); yy=-h[int(y/P*G)%G,int(x/P*G)%G]+s*depth*.3; rnd=r.random(); c+=1
        for i in(-1,0,1):
            for j in(-1,0,1):
                X,Y=x+i*P,y+j*P
                if -1.5<X<P+1.5 and -1.5<Y<P+1.5: q=inst(o,(X,yy,-Y),(rot[0],rot[1],rot[2]),s); 
    return pts
def roots(n,h,seed,mt,w=(.03,.08),length=(1.5,3.5)):
    r=np.random.default_rng(seed)
    for _ in range(n):
        x,y=r.random(2)*P; a=r.uniform(.2,2.9); l=r.uniform(*length); m=16; pts=[]
        for k in range(m): pts.append((x,y)); a+=r.normal(0,.28); x+=math.cos(a)*l/m; y+=math.sin(a)*l/m
        W=r.uniform(*w)
        for i in(-1,0,1):
            for j in(-1,0,1):
                if not(-3<pts[0][0]+i*P<P+3 and -3<pts[0][1]+j*P<P+3): continue
                cu=bpy.data.curves.new('r','CURVE'); cu.dimensions='3D'; cu.bevel_depth=W; cu.bevel_resolution=3; s=cu.splines.new('POLY'); s.points.add(m-1)
                for k,(a_,b_) in enumerate(pts): s.points[k].co=(a_+i*P,-h[int(b_/P*G)%G,int(a_/P*G)%G]-W*.7,-(b_+j*P),1); s.points[k].radius=1-.8*k/m
                o=bpy.data.objects.new('r',cu); cu.materials.append(mt); bpy.context.collection.objects.link(o)
SKY=dict(up=(.95,1.,1.1),mid=(.6,.62,.66),low=(.35,.32,.3))
CALM={1:.9,2:.72,3:.72,4:.66,10:.70,15:.62,16:.78,11:.8}
def shoot(n,key=3.,amb=.55,con=1.12,sat=1.12,gain=1.,sharp=50,kc=(1,.95,.86)):
    s=bpy.context.scene; studio(strength=amb,**SKY); bl.ortho(P,loc=(P/2,-40,-P/2)); bl.sun((D(42),0,D(-32)),key,.12,kc); bl.sun((D(80),0,D(40)),key*.18,.5,(.7,.8,1)); s.render.film_transparent=False
    f=f'/tmp/real/m{n}.png'; bl.render(f,512,512); finish(n,con,sat,gain,sharp)
def finish(n,con=1.12,sat=1.12,gain=1.,sharp=50):
    f=f'/tmp/real/m{n}.png'; im=Image.open(f).convert('RGB').resize((256,256),Image.LANCZOS)
    # flatten large-scale brightness so the 256 px repeat does not show
    a=np.asarray(im).astype(np.float32); from scipy.ndimage import gaussian_filter as gf; lo=gf(a,(34,34,0),mode='wrap'); a=a-(lo-a.mean((0,1)))*.6; mm=a.mean((0,1)); a=mm*(1.04 if n in(4,10) else 1)+(a-mm)*CALM.get(n,.8); w=np.tile(np.clip(a,0,255).astype(np.uint8),(3,3,1)); im=grade(Image.fromarray(w),con,sat,sharp,gain).convert('RGB').crop((256,256,512,512)); im.save(OUT+f'mat_{n}.png')
    a=np.asarray(im).reshape(-1,3); q=lambda lo,hi:'#%02x%02x%02x'%tuple(int(z) for z in a[(a.mean(1)>=np.percentile(a.mean(1),lo))&(a.mean(1)<=np.percentile(a.mean(1),hi))].mean(0)); print('MCOL',n,q(20,80),q(5,20),q(82,96),flush=True)
def m1():  # displaced topsoil: crumbs, small stones, roots
    _,e,i=vor(3,420,.02); f,e2,i2=vor(4,1500,.015); r=np.random.default_rng(1); hh=r.random(420)[i]; lo=pn(5,2,9); fi=pn(6,30,200,.9); mask=sm(.45,.62,pn(7,4,14))
    h=.30*(lo-.5)+(.16*sm(0,.035,e)*(.4+hh))*(.35+.65*mask)+.09*sm(0,.018,e2)*(1-.4*mask)+.10*(fi-.5)
    c=lerp(L('#5a3319'),L('#8d5a30'),np.clip(sm(.3,.75,pn(8,3,40,1.2))*.6+.4*hh,0,1)); c*=(.75+.5*fi)[...,None]; ground(h,c,.95)
    st=[stone(k,rockmat(f's{k}',a,b)) for k,(a,b) in enumerate([(L('#a88f74'),L('#7d6750')),(L('#8b7a6a'),L('#b8a48c')),(L('#7a5f48'),L('#a07f60'))])]
    scatter(st,26,.10,.34,h,11); scatter(st,110,.035,.09,h,12,power=1.2)
    cl=stone(9,rockmat('clod',L('#6b3f20'),L('#8a5830'),.95,2.)); scatter([cl],70,.07,.22,h,13)
    g=N('root'); g.bs(Base_Color=g.mix(g.noise(2.,5,.7),L('#c49a68'),L('#7c5230')),Roughness=.85); roots(11,h,21,g.m,(.02,.05),(1.4,3.2)); roots(24,h,22,g.m,(.008,.016),(.7,1.8)); shoot(1,3.,gain=1.08)
def m2():  # terracotta clay: wavy strata, shrink cracks, few pebbles
    y=np.mgrid[0:G,0:G][0]/G; w=y+.030*np.sin(2*np.pi*(np.mgrid[0:G,0:G][1]/G))+.11*(pn(30,2,7)-.5); b=np.zeros((G,G)); r=np.random.default_rng(5)
    for k,a in ((3,.5),(7,.9),(13,.6),(29,.45)): b+=a*np.sin(2*np.pi*(k*w+r.random()))
    b=(b+pn(31,3,60,1.2,.35,1.)*1.6-.8); bb=sm(-1.4,1.4,b); _,e,i=vor(33,85,.05,1,1.7); cr=sm(.0,.016,e); keep=sm(.45,.7,pn(34,2,6)); cr=1-(1-cr)*keep; fi=pn(35,25,220,1.)
    h=.16*bb+.13*cr+.07*(fi-.5)+.25*(pn(36,2,10)-.5); c=lerp(L('#9c4425'),L('#d48a58'),np.clip(bb*.8+.2*(fi-.5)+.1,0,1)); c*=(.55+.45*cr)[...,None]; ground(h,c,.72,spec=.4)
    st=[stone(k,rockmat(f's{k}',a,b_)) for k,(a,b_) in enumerate([(L('#d8b494'),L('#a87858')),(L('#b06a48'),L('#d49468'))])]; scatter(st,16,.07,.2,h,41); scatter(st,40,.03,.07,h,42); shoot(2,2.7,gain=1.)
def m3():  # gravel: packed rounded pebbles
    h=.15*pn(50,3,30); ground(h,lerp(L('#4a4238'),L('#6d6252'),pn(51,8,120,1.)),.95)
    cs=[('#a59c8c','#80786a'),('#c4b89f','#a3957c'),('#7f8890','#5f686f'),('#94806a','#74614e'),('#d6cfbf','#b2aa98'),('#6d6a66','#8d8982')]; st=[stone(60+k,rockmat(f's{k}',L(a),L(b),.7,2.),.8) for k,(a,b) in enumerate(cs)]
    t=scatter(st,170,.26,.62,h,61,.8,1.7,.80); scatter(st,520,.10,.24,h,62,1.,1.,.72,t); shoot(3,2.8,gain=1.02,sat=1.25)
def fract(seed,n,sx,sy,warp,crack=.02):
    """broken rock faces: every cell a tilted facet"""
    f,e,i=vor(seed,n,warp,sx,sy); r=np.random.default_rng(seed); lev=r.random(n)[i]; pl=sum(r.uniform(-1,1,n)[i]*pn(seed+9+k,1,5,1.2) for k in range(3)); return .5*lev+.35*pl+0, sm(0,crack,e),lev
def m4():  # fractured blue-grey rock
    a,ca,l=fract(70,40,1,1.35,.09,.016); b,cb,l2=fract(80,210,1,1.5,.05,.012); fi=pn(85,20,240,1.1)
    h=.75*a+.34*b*(.6+.4*cb)+.10*ca+.09*(fi-.5); c=lerp(L('#4d5a6b'),L('#93a0ac'),np.clip(.55*l+.3*l2+.5*(fi-.5),0,1)); rust=sm(.62,.75,pn(86,3,30,1.4)); c=c*(1-.45*rust[...,None])+.45*rust[...,None]*L('#8d7358'); c*=(.62+.38*ca)[...,None]; ground(h,c,.72,spec=.45); shoot(4,2.7,gain=1.10,sat=1.5,sharp=50)
def m10(): # deep rock: dark teal slate, foliated, quartz threads
    a,ca,l=fract(100,38,.6,2.4,.09,.018); b,cb,l2=fract(110,200,.6,3.0,.05,.012); fi=pn(115,20,240,1.); v=np.abs(pn(116,2,30,1.7)-.5); q=(1-sm(.0,.011,v))*sm(.5,.62,pn(117,2,5))
    h=.75*a+.34*b*(.6+.4*cb)+.10*ca+.08*(fi-.5)+.04*q; c=lerp(L('#1b4048'),L('#47808a'),np.clip(.5*l+.35*l2+.5*(fi-.5),0,1)); c*=(.6+.4*ca)[...,None]; c=lerp(c,L('#d5ecea'),q*.8) if False else c*(1-.75*q[...,None])+.75*q[...,None]*L('#cfe8e6'); ground(h,c,.5,spec=.55); shoot(10,2.6,gain=1.18,sat=1.2,sharp=50,kc=(.95,.97,1))
def m15(): # basalt crust with glowing magma veins
    f,e,i=vor(120,26,.10); _,e2,i2=vor(121,110,.07); r=np.random.default_rng(3); gate=sm(.44,.60,pn(122,3,7)); wd=.007+.016*pn(123,3,12); vein=np.maximum((1-sm(wd*.35,wd,e)),.0)*(.12+.88*gate); fine=(1-sm(.004,.013,e2))*gate*.45; fi=pn(124,20,240,1.); lev=r.random(26)[i]; l2=r.random(110)[i2]
    vv=np.clip(np.maximum(vein,fine),0,1); h=.42*sm(0,.07,e)+.2*lev+.13*l2*sm(0,.02,e2)+.10*(fi-.5); c=lerp(L('#3d2426'),L('#7a4a44'),np.clip(.4*l2+.3*lev+.6*(fi-.5)+.2,0,1)); hot=np.clip(1-e/.07,0,1)**2*gate
    em=vv[...,None]*np.where((vv>.0)[...,None],1,0)*lerp((1.,.10,.005),(1.,.55,.10),sm(.7,1.,vv))+hot[...,None]*np.array([.09,.010,.002]); ground(h,c,.8,emi=em,estr=1.35); shoot(15,2.3,gain=1.08,sat=1.15)
def m16(): # violet rock full of crystals
    a,ca,l=fract(130,40,1,1.25,.09,.016); fi=pn(131,20,240,1.); h=.75*a+.10*ca+.1*(fi-.5); c=lerp(L('#34255c'),L('#6a4f9a'),np.clip(.6*l+.7*(fi-.5)+.2,0,1)); c*=(.65+.35*ca)[...,None]; ground(h,c,.6,spec=.5)
    def cr(col,em,seed):
        g=N('cr'); g.bs(Base_Color=col,Roughness=.12,Emission_Color=em,Emission_Strength=.03,Coat_Weight=.6,Metallic=.15); p=[(0,1)]; k=6; v=[]; 
        for z,rr in((-1.2,.8),(.55,1.),(1.25,.0)): v+=[(rr*.32*math.cos(q*math.pi/3),z,rr*.32*math.sin(q*math.pi/3)) for q in range(k)]
        o=mesh('cr',v,gridf(3,k,True),g.m,False); o.location=(0,500,0); return o
    ps=[cr(L('#7d58c4'),L('#7a35e8'),0),cr(L('#6c62cf'),L('#1f86e0'),1),cr(L('#a066bd'),L('#b03ad8'),2)]; r=np.random.default_rng(8); pts=[]
    while len(pts)<34:
        x,y=r.random(2)*P
        if all(math.hypot(min(abs(x-a),P-abs(x-a)),min(abs(y-b),P-abs(y-b)))>.95 for a,b in pts): pts.append((x,y))
        elif r.random()<.003: break
    for x,y in pts:
        base=r.random()*6.28; s0=r.uniform(.22,.52); pr=ps[r.choice(3,p=(.62,.2,.18))]
        for k in range(r.integers(2,6)):
            d=Vector((math.cos(base+r.normal(0,.7)),-r.uniform(.25,.9),math.sin(base+r.normal(0,.7)))).normalized(); s=s0*r.uniform(.45,1.1); e=d.to_track_quat('Y','Z').to_euler(); dx,dy=r.normal(0,.13,2)
            for i in(-1,0,1):
                for j in(-1,0,1):
                    X,Y=x+dx+i*P,y+dy+j*P
                    if -1.5<X<P+1.5 and -1.5<Y<P+1.5: inst(pr,(X,-h[int(y/P*G)%G,int(x/P*G)%G]-.05,-Y),e,s)
    shoot(16,2.7,gain=1.05,sat=1.1)
def m11(): # sand
    y,x=np.mgrid[0:G,0:G]/G; w=y+.03*np.sin(2*np.pi*x)+.05*(pn(140,2,8)-.5); rp=.5+.5*np.sin(2*np.pi*(14*w+1.2*pn(141,2,9))); g_=pn(142,60,250,.2); h=.10*rp**1.6+.05*(g_-.5)+.2*(pn(143,2,8)-.5); ground(h,lerp(L('#c89a52'),L('#f0d292'),np.clip(.6*rp+.8*(g_-.5)+.2,0,1)),.95)
    st=[stone(150,rockmat('s',L('#e8d4a8'),L('#b89868')))]; scatter(st,30,.03,.09,h,151); shoot(11,2.5)
def m9():  # coal
    a,ca,l=fract(160,90,1,1.2,.03,.02); b,cb,l2=fract(170,420,1,1.2,.02,.012); h=.65*a*ca+.35*b*cb+.2*ca; c=lerp(L('#16171c'),L('#33363f'),l2); ground(h,c,.28,spec=.8); shoot(9,4.2,.8,gain=1.15)
def m13(): # ash
    lo=pn(180,2,20,1.5); fi=pn(181,30,240,.7); _,e,i=vor(182,600,.02); h=.4*lo+.10*sm(0,.02,e)+.08*fi; ground(h,lerp(L('#6d6662'),L('#a8a09a'),np.clip(.5*lo+.6*fi,0,1)),1.); st=[stone(190,rockmat('s',L('#5c5450'),L('#8a807a')))]; scatter(st,60,.04,.16,h,191); shoot(13,2.4)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a.isdigit()] or ['1','2','3','4','10','15','16','11','9','13']:
        random.seed(int(n)); bl.reset(24)
        try: globals()['m'+n]()
        except Exception: import traceback; traceback.print_exc()
