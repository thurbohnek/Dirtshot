"""Glider: white fuselage, sky-blue swept wings spread in Z, twin engines, tail fins, long slim bit."""
from d_std import *
from d_scan import worn,glow,smooth,cyl,ball,boltkit,group,surf
STARTS=3
def wing(name,st,mt,axis='z'):
    """st: (span, x lead, x trail, thickness) stations -> smooth aerofoil"""
    n=28; v=[]
    for (s,a,b,th) in st:
        for k in range(n):
            q=k/n*2*math.pi; c=.5+.5*math.cos(q); y=math.sin(q)*th*.5*(max(c,0)**.35 if c<.5 else 1)*(1.15-.3*c); x=b+(a-b)*c; v.append((x,y,s) if axis=='z' else (x,s,y))
    o=mesh(name,v,gridf(len(st),n,True),mt); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    for e in (0,len(st)-1): bm.faces.new([bm.verts[e*n+i] for i in range(n)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return smooth(o,.7)
def build():
    M=mats(); worn(M,'sky',(.03,.36,.92),(.02,.27,.78),.3,.7); worn(M,'white',(.93,.94,.95),(.78,.81,.85),.3,.7); worn(M,'accent',(1.,.42,.02),(.9,.3,.01),.3,.7)
    glow(M,'red',(.9,.01,.0),(1.,.06,.03),1.2); glow(M,'grn',(.0,.6,.05),(.08,1.,.2),1.1); glow(M,'fire',(1.,.16,.01),(1.,.55,.12),1.2)
    be=set(bpy.data.objects); b,ring=boltkit(M)
    lathe('nozz',[(-38,6),(-40,6.6),(-46,5.4),(-46.2,5),(-46,4.5),(-41,5)],M['nozzle']); lathe('fire',[(-41.5,5),(-42,.01)],M['fire'])
    lathe('tail',[(-40.4,5.4),(-40.4,6.6),(-36,7.9),(-29.5,9.2),(-29.5,8)],M['white']); lathe('st',[(-29.6,8),(-29.6,9.5),(-29.2,9.8),(-27.6,9.8),(-27.2,9.5),(-27.2,8)],M['sky'])
    lathe('fus',[(-27.3,8),(-27.3,9.4),(-20,10.1),(-10,10.4),(-1,10.2),(1.6,9.9),(1.6,8)],M['white'])
    lathe('nose',[(1.5,8),(1.5,10.1),(5,9.8),(8.2,9.1),(8.4,8)],M['sky']); lathe('col',[(8.2,7),(8.2,9.2),(8.6,9.6),(10.2,9.6),(10.7,9.2),(10.8,.01)],M['steel'])
    ring(-26.3,9.6,16,.38,.5); ring(.5,10.1,18,.38,.5); ring(-39,6.9,12,.36)
    for s in (1,-1):
        L=lambda z:(3.5-1.12*(z-6),-25.5-.40*(z-6))   # leading / trailing edge
        def seg(n,z0,z1,mt,g=0): wing(n,[(s*z,L(z)[0]+g,L(z)[1]-g,5.2-(z-6)*.185+g*1.4) for z in np.linspace(z0,z1,4)],mt)
        seg('w0',6,20.4,M['sky']); seg('w1',20.4,23.2,M['white'],.12); seg('w2',23.2,26.6,M['sky']); seg('rib',13.6,14.6,M['steel'],.22)
        z=27.; x0,x1=L(26.4); cyl(.85,(x0+1.2,0,s*z),(x1-1.5,0,s*z),M['dark'],.3); ball(1.35,(x0+.6,0,s*z),M['red' if s>0 else 'grn'],(1.4,1,1))
        for q in (1,-1): # flaps and rivet rows on both faces
            for z in (9.8,12.4,16.4,18.8):
                for f in (.22,.45): a,c=L(z); inst(b,(a+(c-a)*f,-q*(5.2-(z-6)*.185)*.49,s*z),(0,0,0),.32)
            box('flap',(3.0,.5,6.4),(-26.3,-q*.9,s*16.8),(0,-s*D(21),0),M['accent'],.15)
        # engine in the wing root
        cyl(3.5,(-24,0,s*11.2),(-3.5,0,s*11.2),M['white'],.5); lathe_o=lathe('int',[(-4.6,3.0),(-3.4,3.9),(-2.4,3.9),(-1.9,3.5),(-2.4,3.0),(-5,2.6),(-5,.01)],M['steel'],48); lathe_o.location=(0,0,s*11.2)
        q=lathe('ex',[(-23,3.2),(-27.5,2.7),(-27.7,2.3),(-24.5,2.2),(-24.5,.01)],M['nozzle'],40); q.location=(0,0,s*11.2); cyl(2.1,(-25,0,s*11.2),(-25.4,0,s*11.2),M['fire'],0)
        cyl(3.75,(-15,0,s*11.2),(-12.8,0,s*11.2),M['dark'],.3)
        # tail: planes in Z, fins in Y
        for ax,sp,mt in (('z',16.4,M['sky']),('y',14.5,M['accent'])):
            st=[(s*r,-29.5-.95*(r-6),-41-.42*(r-6),2.4-.12*(r-6)) for r in np.linspace(5.5,sp,4)]; wing('t',st,mt,ax)
        # canopy (both sides: the drill has no up or down)
        o=ball(1,(-7,-s*8.6,0),M['glass'],(9,4.4,4.6)); r=ball(1,(-7,-s*8.2,0),M['dark'],(10,3.6,5.6))
        for x in (-10.5,-4.5):
            bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=.11,major_segments=48,location=(x,-s*8.6,0),rotation=(0,math.pi/2,0)); t=bpy.context.object; k=math.sqrt(1-((x+7)/9)**2); t.scale=(4.6*k,4.4*k,3.); t.data.materials.append(M['steel']); smooth(t,3)
    H=group('H',be); be=set(bpy.data.objects); X0,X1,TU=11.,46.,1.45
    env=lambda t:9.6*(1-t)**.62*(1-.10*t)+.15
    def fn(X,T,t):
        ph=(3*(T/(2*np.pi)-TU*t**.95))%1.; p=np.where(ph<.7,(ph/.7)**1.4,np.clip(1-(ph-.76)/.12,0,1)); p=np.where((ph>=.7)&(ph<.76),1,p); return env(t)*(.66+.34*p),p
    surf('bit',X0,X1,fn,M['bit']); 
    for (t,) in ((.04,),): lathe('gold',[(X0-.6,6),(X0-.6,9.9),(X0,10.2),(X0+1.2,10.2),(X0+1.8,9.7),(X0+1.8,6)],M['carbide'])
    cyl(1.35,(42.6,0,0),(46.4,0,0),M['carbide'],0,.1,10)
    return H,group('B',be)
