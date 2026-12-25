"""airliner, helicopter (without rotor), satellites, asteroids. python3 veh_air.py plane heli sat0 sat1 ast0 ast1 ast2"""
from veh_kit import *
def slab(name,pts,th,mt,loc=(0,0,0),rot=(0,0,0),bev=.4):
    """flat plate: polygon in x-y, thickness th"""
    b=bmesh.new(); A=[b.verts.new((x,y,-th/2)) for x,y in pts]; B=[b.verts.new((x,y,th/2)) for x,y in pts]; n=len(pts); b.faces.new(A); b.faces.new(B)
    for i in range(n): b.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces); me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(mt); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=D(35)); return o
def plane():
    m=M(); p=paint(v=.40); wh=m['white']; x=[80,79,76,71,64,54,-34,-50,-64,-76,-84]; r=[.05,3.2,6.6,9.6,11.8,12.8,12.8,11.8,9.4,5.8,2]; cz=[-2,-2,-1.5,-.8,-.2,0,0,.8,2.6,5,7]
    o=lathe('f',list(zip(x,r))[::-1],wh,96); v=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); v[:,2]+=np.interp(v[:,0],x[::-1],cz[::-1]); o.data.vertices.foreach_set('co',v.ravel().astype(np.float32)); o.data.update()
    sd=o.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=1
    # colour band along the hull (shell a hair outside), belly
    q=o.copy(); q.data=o.data.copy(); bpy.context.collection.objects.link(q); q.data.materials.clear(); q.data.materials.append(p); q.modifiers.clear(); me=q.data; b=bmesh.new(); b.from_mesh(me); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,-2.6),plane_no=(.05,0,1),clear_outer=True); bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,-6.6),plane_no=(.03,0,1),clear_inner=True); 
    for vv in b.verts: c=np.interp(vv.co.x,x[::-1],cz[::-1]); vv.co.y*=1.018; vv.co.z=(vv.co.z-c)*1.018+c
    b.to_mesh(me); b.free()
    for i in range(16): xx=-44+i*6.2; box('w',(2.7,.8,3.6),(xx,-12.5,2.6),(D(-8),0,0),m['glass'],.7)
    box('dr',(5,.5,10.5),(57,-12.1,-.4),(0,0,D(8)),m['grey'],.3); box('dr',(4.4,.52,9.9),(57,-12.15,-.4),(0,0,D(8)),wh,.3)
    prism('ck',[(65,3.2),(66.6,7.2),(71.4,5.2),(73.4,2.6)],-10.6,10.6,m['glass'],.5,lambda z:1-.03*(z-3))
    prism('fin',[(-52,10),(-64,20),(-74,41),(-85,41),(-80,10)],-.9,.9,p,.6)
    for s in(-1,1): slab('hs',[(-66,0),(-80,0),(-88,s*25),(-82,s*25)],1.3,wh,(0,s*4,8),(D(5*s),0,0))
    for s in(-1,1): slab('wg',[(22,0),(-14,0),(-36,s*80),(-26,s*80)],2.6,m['grey'],(0,s*8,-7),(D(4*s),0,0),.9); slab('wt',[(-24.6,s*77),(-37.4,s*77),(-39,s*82),(-31,s*82)],1.6,p,(0,s*8,-7+.4),(D(4*s),0,0),.5)
    for s in(-1,1):
        e=lathe('en',[(-13,.01),(-13,2.4),(-9,4),(-4,5.4),(4,6.4),(9,6.2),(10.4,5.4),(9.6,4.7),(6,4.4),(5.6,.01)],wh,48); e.location=(12,s*30,-12.6); q=lathe('en',[(8.7,6.3),(10.4,5.5),(9.6,4.6)],m['chrome'],48); q.location=(12,s*30,-12.6); q=lathe('eb',[(-3,5.75),(-3,5.85),(3,6.45),(3,6.35)],p,48); q.location=(12,s*30,-12.6)
    shoot('veh_plane',-92,86,-46,48,2.3,tilt=17)
def heli():
    m=M(); p=paint(v=.40); o=loft('f',[(-30,.6,.8),(-27,6,7),(-18,12,14.6),(-4,15,18.6),(10,15,18.4),(22,13,15),(30,8.6,9.6),(34.5,3.4,4),(35.4,.01,.01)],p,2.3); o.location=(0,0,-1); sd=o.modifiers.new('s','SUBSURF'); sd.levels=sd.render_levels=2
    q=o.copy(); q.data=o.data.copy(); bpy.context.collection.objects.link(q); q.data.materials.clear(); q.data.materials.append(m['glass']); q.scale=(1.012,1.02,1.02); 
    def keep(q,co,no):
        q.modifiers.clear() if False else None; md=q.modifiers.new('x','BOOLEAN'); return md
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(q.evaluated_get(dg)); q.modifiers.clear(); q.data=me; b=bmesh.new(); b.from_mesh(me)
    for co,no in(((9,0,0),(-1,0,-.18)),((0,0,-6),(-.35,0,-1)),((0,0,14),(.1,0,1))): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=co,plane_no=no,clear_outer=True)
    b.to_mesh(me); b.free()
    prism('sw',[(-12,-1),(-11,9.6),(4.6,10.4),(6.4,-1)],-15.55,15.55,m['glass'],1.2,lambda z:1-.004*max(0,z)**1.6); box('dl',(.5,.5,24),(7.4,-15,-1),(0,0,0),m['black'],0); box('dl',(.5,.5,20),(-13.6,-14.2,0),(0,0,0),m['black'],0); box('wb',(52,1,2.4),(-2,-14.4,-6.6),(0,0,0),m['white'],.4)
    rod('bm',(-24,0,3),(-84,0,5),4.6,p,seg=40,bev=0); bpy.context.object.data.transform(Matrix.Identity(4)); t=bpy.context.object
    for v in t.data.vertices:
        k=(v.co.z+30)/60; f=1.15-.62*k; v.co.x*=f; v.co.y*=f
    prism('tf',[(-78,4),(-88,24),(-94,24),(-89,2)],-.9,.9,p,.6); prism('tf2',[(-80,3),(-87,-9),(-91,-9),(-88,3)],-.8,.8,p,.5); slab('ts',[(-62,-13),(-70,-13),(-70,13),(-62,13)],1.2,m['white'],(0,0,5)); box('bs',(9,9.6,9.6),(-52,0,4.4),(0,0,0),m['white'],3)
    loft('eg',[(-24,.01,.01),(-22,6,3.4),(-8,8,5.4),(6,7,4.6),(12,3,2),(13,.01,.01)],m['grey'],2.6).location=(0,0,18.6); rod('ex',(-22,-4,20),(-29,-5.4,21),2.2,m['dark']); rod('mast',(0,0,22),(0,0,30),1.8,m['chrome']); rod('hub',(0,0,28),(0,0,30.6),4,m['dark'])
    for s in(-1,1): rod('sk',(-24,s*13,-26),(24,s*13,-26),1.3,m['dark']); rod('sk',(24,s*13,-26),(30,s*13,-22.6),1.25,m['dark']); [rod('st',(x,s*8,-17),(x,s*13,-26),1.1,m['dark'],bev=0) for x in(-13,13)]
    rod('tr',(-88,-2,14),(-88,1,14),1.8,m['chrome']); rod('ld',(14,0,-20.4),(16,0,-21),2.2,m['lamp']); shoot('veh_heli',-98,40,-30,34,2.3,tilt=7)
def spacelight(): studio(up=(.45,.52,.65),mid=(.10,.12,.17),low=(.05,.06,.09),strength=.75); bl.sun((D(38),0,D(28)),4.6,.02,(1,.97,.9)); bl.sun((D(120),0,D(-50)),.5,.6,(.5,.7,1))
def solar(m):
    g=N('sol'); p=g.obj(); s=g.n('SeparateXYZ',i0=p); X=s.node.outputs[0]; Z=s.node.outputs[2]
    def ln(v,st,w): return g.ma('LESS_THAN',g.ma('PINGPONG',g.ma('ADD',v,100*st),st/2),w)
    l=g.ma('MAXIMUM',ln(X,5.2,.34),ln(Z,5.2,.34)); f=g.noise(.12,3,.6,p); g.bs(Base_Color=g.mix(l,g.mix(f,(.015,.05,.24),(.03,.13,.48)),(.62,.68,.78)),Metallic=.3,Roughness=.22,Coat_Weight=1.); return g.m
def foil():
    g=N('foil'); f=g.noise(.5,5,.65,g.obj()); g.bs(Base_Color=g.mix(g.ramp(f,.3,.7),(.95,.52,.12),(1.,.72,.28)),Metallic=1.,Roughness=.24); g.bump(f,1.,1.4); return g.m
def sat0():
    m=M(); so=solar(m); fo=foil(); box('bus',(23,20,23),(0,0,0),(0,0,D(24)),fo,1.2); box('pl',(17,.8,15),(0,-10.5,-1),(0,0,D(24)),m['grey'],.5); box('tp',(25,22,4),(0,0,10.6),(0,0,D(24)),m['white'],.8)
    for s in(-1,1): rod('ar',(s*10,0,0),(s*16,0,0),1.1,m['chrome']); box('sp',(31.2,1.2,20.8),(s*31.5,0,0),(D(-14),0,0),so,.2); [box('fr',(32,1.6,.9),(s*31.5,-.3 if z>0 else .3,z),(D(-14),0,0),m['chrome'],.2) for z in(-10.4,10.4)]
    d=lathe('dish',[(0,.01),(.4,3),(1.4,6),(3.2,9),(3.6,9),(1.9,6),(.9,3),(.5,.01)],m['white'],48); d.rotation_euler=(0,D(-28),D(-62)); d.location=(1,-15,-3); rod('fd',(1,-15,-3),(4.6,-22,1),.4,m['chrome'],bev=0); rod('an',(6,0,12),(9,0,17),.4,m['chrome'],bev=0); shoot('veh_sat0',-50,50,-20,20,2.4,tint=False,tilt=10)
def sat1():
    m=M(); so=solar(m); lathe('bd',[(-20,.01),(-20,7),(-19,8.6),(12,8.6),(15,7),(19,4),(20,.01)],m['white'],48); [lathe('b',[(x,8.5),(x,9),(x+2,9),(x+2,8.5)],m['grey'],48) for x in(-14,-4,8)]; lathe('fo',[(-3,8.6),(-3,8.9),(8,8.9),(8,8.6)],foil(),48); lathe('nz',[(-20,2.4),(-23,3.6),(-27,6.4),(-26.6,6),(-22,2),(-22,.01)],m['chrome'],40)
    for s in(-1,1): rod('ar',(-2,0,s*8),(-2,0,s*13),.9,m['chrome']); box('sp',(20.8,1.2,20.8),(-2,0,s*24),(0,0,D(12)),so,.2)
    d=lathe('dish',[(0,.01),(.5,4),(2,8),(4.6,11.5),(5.1,11.5),(2.5,8),(1,4),(.6,.01)],m['white'],48); d.location=(21,0,0); rod('fd',(21,0,0),(31,0,0),.5,m['chrome'],bev=0); [rod('wh',(x,-8,4),(x+s2,-13,12),.35,m['chrome'],bev=0) for x,s2 in((-10,-5),(12,3))]; shoot('veh_sat1',-37,37,-37,37,2.4,tint=False,tilt=10)
def ast(i,seed,sc,a,b,met=0):
    from mats import stone
    g=N('ast'); p=g.obj(); f=g.noise(3.,8,.72,p); v=g.n('Attribute',2,_p=dict(attribute_name='h')); c=g.mix(g.ramp(f,.3,.7),a,b); c=g.mix(g.ma('MULTIPLY',v,.75),c,tuple(k*.28 for k in a)); g.bs(Base_Color=c,Roughness=.86-.35*met,Metallic=met); g.bump(f,.8,.14)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=7,radius=1); o=bpy.context.object; o.data.materials.append(g.m); n=len(o.data.vertices); q=np.zeros(n*3); o.data.vertices.foreach_get('co',q); q=q.reshape(-1,3); r=np.random.default_rng(seed); R=np.ones(n)
    for k in range(9): w=r.standard_normal(3)*(1.2 if k<5 else 3.4); R+=(.085 if k<5 else .03)*np.sin(q@w*1.6+r.random()*6)
    for k in range(7): d=r.standard_normal(3); d/=np.linalg.norm(d); R=np.minimum(R,(r.uniform(.80,.98))/np.maximum(q@d,.05))   # flat broken faces
    h=np.zeros(n)
    for k in range(26):
        d=r.standard_normal(3); d/=np.linalg.norm(d); s=.07+.30*r.random()**2.2; t=np.arccos(np.clip(q@d,-1,1))/s; R+=-s*.36*np.clip(1-t**2,0,1)+s*.10*np.exp(-((t-1.08)/.16)**2); h=np.maximum(h,np.clip(1.1-t,0,1))
    q=q*R[:,None]*np.array(sc); q/=np.abs(np.linalg.norm(q,axis=1)).max(); o.data.vertices.foreach_set('co',q.astype(np.float32).ravel()); attr(o,'h',h); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.update(); shoot(f'veh_ast{i}',-1.02,1.02,-1.02,1.02,94,tint=False,tilt=0,sat=1.05)
def ast0(): ast(0,3,(1.1,1,.85),(.20,.15,.11),(.46,.37,.29))
def ast1(): ast(1,11,(1,1,.95),(.15,.145,.15),(.38,.36,.35))
def ast2(): ast(2,23,(1.25,1,.75),(.26,.14,.08),(.52,.31,.18))
if __name__=='__main__':
    for n in sys.argv[1:]:
        bl.reset(32); (spacelight if n[:3] in('sat','ast') else light)()
        try: globals()[n]()
        except Exception: import traceback; traceback.print_exc()
