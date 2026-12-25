from common import *
def leafmat(name,tr=.45,rough=.5):
    g=N(name); c=g.n('Attribute',0,_p=dict(attribute_name='c')); g.bs(Base_Color=c,Roughness=rough); g.b.inputs['Specular IOR Level'].default_value=.3
    t=g.n('BsdfTranslucent',Color=g.mix(.5,c,(.55,.70,.08),'MIX')); m=g.n('MixShader',i0=tr); n=m.node; g.t.links.new(g.b.outputs[0],n.inputs[1]); g.t.links.new(t,n.inputs[2]); g.t.links.new(m,g.o.inputs[0]); return g.m
def barkmat(a=(.17,.11,.07),b=(.40,.30,.21)):
    g=N('bark'); p=g.obj(); f=g.noise(3.,7,.7,g.n('Mapping',Vector=p,Scale=(2.,2.,.35))); g.bs(Base_Color=g.mix(g.ramp(f,.35,.65),a,b),Roughness=.9); g.bump(f,.8,.1); return g.m
def leaves(P,size,cols,r,mt,out=None,jit=.35,asp=1.7,name='leaves'):
    """one mesh of diamond leaves at points P (n,3); out = outward direction for believable shading"""
    n=len(P); d=r.standard_normal((n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True)
    nrm=d if out is None else out*.9+d*.75; nrm/=np.linalg.norm(nrm,axis=1,keepdims=True); a=np.cross(nrm,r.standard_normal((n,3))); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(nrm,a); s=(size*r.uniform(.65,1.25,n))[:,None]
    v=np.stack([P-a*s*asp/2,P+b*s*.42,P+a*s*asp/2+nrm*s*-.25,P-b*s*.42],1).reshape(-1,3); f=np.arange(4*n).reshape(-1,4); o=mesh(name,v,f,mt); c=np.array([lin(q) for q in cols]); w=r.random((n,1))*(len(c)-1); i=w[:,0].astype(int); C=c[i]*(1-(w-i[:,None]))+c[np.minimum(i+1,len(c)-1)]*(w-i[:,None]); C*=1+jit*(r.random((n,1))-.5); attr(o,'c',np.repeat(C,4,0)); return o
def tube(pts,r0,r1,mt):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=4; s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for k,p in enumerate(pts): s.points[k].co=(*p,1); s.points[k].radius=r0+(r1-r0)*k/(len(pts)-1)
    o=bpy.data.objects.new('t',cu); cu.materials.append(mt); bpy.context.collection.objects.link(o); return o
def broadleaf(seed=1,h=10.,cols=('#24501a','#3f7a22','#6aa52e','#9cc742'),dens=1.,lm=None,bm=None,leaf=.20):
    r=np.random.default_rng(seed); lm=lm or leafmat('leaf'); bm=bm or barkmat(); ends=[]
    def br(p,d,l,rad,lev):
        pts=[p]; q=np.array(p,float); d=np.array(d,float); 
        for k in range(6): d+=r.normal(0,.10,3); d[2]+=.03; d/=np.linalg.norm(d); q=q+d*l/6; pts.append(tuple(q))
        tube(pts,rad,rad*.55,bm)
        if lev==0 or l<.6: ends.append(q); return
        if lev<=1: ends.append(q)
        for k in range(r.integers(3,5)):
            a=r.random()*6.283; t=r.uniform(.45,.95); e=d*t+np.array([math.cos(a),math.sin(a),r.uniform(.0,.5)])*(1.1-.35*t); br(tuple(q-d*l*r.uniform(0,.3)),e/np.linalg.norm(e),l*r.uniform(.60,.78),rad*.52,lev-1)
    br((0,0,-.3),(0.02,0,1),h*.30,h*.034,3)
    for _ in range(26):
        u=r.standard_normal(3); u/=np.linalg.norm(u); ends.append(np.array([0,0,h*.62])+u*[h*.27,h*.27,h*.24]*r.uniform(.55,1.)); E=np.array(ends); E=E[E[:,2]>h*.25]; c=E.mean(0); n=int(150*dens); P=[];O=[]
    for e in E:
        R=h*r.uniform(.075,.125); u=r.standard_normal((n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); P.append(e+u*R*r.random((n,1))**.4*[1,1,.75]); O.append(u*.6+(e-c)/h*1.5+[0,0,.3])
    return leaves(np.vstack(P),leaf*h/10,cols,r,lm,np.vstack(O))
def conifer(seed=1,h=12.,cols=('#143a22','#1f5530','#3a7a40','#63a052'),lm=None,bm=None):
    r=np.random.default_rng(seed); lm=lm or leafmat('needle',.2); bm=bm or barkmat(); tube([(0,0,-.3),(.05,0,h*.5),(0,0,h*.98)],h*.022,.02,bm); P=[];O=[]; z=h*.09
    while z<h*.985:
        t=z/h; L_=h*.25*(1-t)**.9+.12; 
        for k in range(max(5,int(13*(1-t)+4))):
            a=r.random()*6.283; l=L_*r.uniform(.72,1.1); d=np.array([math.cos(a),math.sin(a),0]); m=int(70+260*l/h*4*1.1); s=r.random(m)**.7; w=.17*l*(1-s*.8); side=np.array([-d[1],d[0],0]); q=d*l*s[:,None]+side*(r.uniform(-1,1,m)*w)[:,None]; q[:,2]+=z-l*.42*s+l*.20*s**3+r.normal(0,.03,m)-np.abs(r.normal(0,.05*l,m)); P.append(q); O.append(np.tile(d*.6+[0,0,.9],(m,1)))
        z+=h*.040*(1.15-.6*t)
    return leaves(np.vstack(P),h*.0125,cols,r,lm,np.vstack(O),asp=3.6)
def grassblades(n,xr,yr,h,r,mt,cols=('#2f6b18','#4f9422','#7dbb33','#b3d957'),w=.09,z=None,periodic=None,lean=.5):
    x=r.uniform(*xr,n); y=r.uniform(*yr,n); hh=r.uniform(.45,1,n)*h; a=r.uniform(0,6.283,n); ln=r.normal(.12,lean,n)*hh; ly=r.normal(-.1,.3,n)*hh; zz=np.zeros(n) if z is None else z(x,y); k=np.linspace(0,1,5); c=np.array([lin(q) for q in cols]); V=[];C=[]
    cw=r.random(n); base=c[0]+(c[1]-c[0])*cw[:,None]; tip=c[2]+(c[3]-c[2])*r.random((n,1))
    for t in k:
        px=x+ln*t**1.8; py=y+ly*t**1.8; pz=zz+hh*t*(1-.16*t*np.abs(ln)/hh)-.1; ww=w*(1-t**1.6)*r.uniform(.9,1.1,n)+.004
        for sg in(-1,1): V.append(np.stack([px+sg*ww*np.cos(a)*1.0,py+sg*ww*np.sin(a)*.6,pz],-1)); C.append(base+(tip-base)*t)
    V=np.stack(V,1); C=np.stack(C,1); m=10; b=np.arange(n)[:,None,None]*m; q=np.array([[2*i,2*i+1,2*i+3,2*i+2] for i in range(4)])[None]; F=(b+q).reshape(-1,4)
    if periodic: V=np.concatenate([V+[s*periodic,0,0] for s in(-1,0,1)]); C=np.concatenate([C]*3); F=np.concatenate([F+s*n*m for s in range(3)])
    o=mesh('blades',V.reshape(-1,3),F,mt); attr(o,'c',C.reshape(-1,3)); return o
def boulder(seed,mt,s,loc,flat=1.):
    from mats import stone
    o=stone(seed,mt,.9,.6,5); o.scale=(s,s*.9,s*flat); o.location=loc; o.rotation_euler=(0,0,seed*1.3); return o
def rockm(name='bld'):
    g=N(name); p=g.obj(); f=g.noise(2.2,9,.68,p); up=g.n('SeparateXYZ',2,i0=g.n('NewGeometry',1)); ms=g.ramp(g.ma('ADD',up,g.ma('MULTIPLY',g.ma('SUBTRACT',g.noise(2.6,5,.6,p),.5),1.6)),.62,.80); c=g.mix(g.ramp(f,.35,.68),(.17,.17,.175),(.50,.48,.44)); c=g.mix(ms,c,(.10,.19,.03)); g.bs(Base_Color=c,Roughness=.88); g.bump(f,.7,.2); return g.m
