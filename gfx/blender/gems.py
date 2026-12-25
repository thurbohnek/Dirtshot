from common import *
from PIL import Image,ImageFilter
import bmesh
def hull(pts,mt,rot=(0,0,0),bev=.02):
    b=bmesh.new(); [b.verts.new(p) for p in pts]; bmesh.ops.convex_hull(b,input=b.verts); bmesh.ops.dissolve_limit(b,angle_limit=.03,verts=b.verts,edges=b.edges); me=bpy.data.meshes.new('g'); b.to_mesh(me); b.free(); o=bpy.data.objects.new('g',me); me.materials.append(mt); bpy.context.collection.objects.link(o); o.rotation_euler=rot
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def gm(col,em,es=.22):
    g=N('gem'); g.bs(Base_Color=lin(col),Roughness=.12,IOR=1.7,Transmission_Weight=0.,Emission_Color=lin(em),Emission_Strength=es*.55,Coat_Weight=.5); return g.m
def ringp(n,r,y,off=0,sx=1,sz=1): return [(sx*r*math.cos(2*math.pi*(k+off)/n),y,sz*r*math.sin(2*math.pi*(k+off)/n)) for k in range(n)]
def go(i,f):
    s=bl.reset(48); s.cycles.max_bounces=12; studio(up=(.75,.75,.8),mid=(.12,.12,.15),low=(.22,.22,.28)); f(); bl.ortho(2.55); bl.sun((D(50),0,D(-35)),4.6,.06); bl.sun((D(80),0,D(60)),.5,.2)
    p=f'/tmp/real/g{i}.png'; bl.render(p,128,128); im=grade(Image.open(p),1.3,1.25,80,1.12); a=np.asarray(im).astype(float); al=Image.fromarray(a[...,3].astype(np.uint8)); gl=np.asarray(al.filter(ImageFilter.GaussianBlur(6))).astype(float)/255*.8; c=np.array(GL[i])*255.
    A=a[...,3:]/255; T=gl[...,None]*(1-A); out=np.dstack([(a[...,:3]*A+c*T)/np.maximum(A+T,1e-4),(A+T)*255]); Image.fromarray(np.clip(out,0,255).astype(np.uint8),'RGBA').save(OUT+f'gem_{i}.png')
GL=[(1,.72,.15),(.2,1,.5),(.62,.4,1),(.6,.93,1)]
def g0(): m=gm('#ffb20a','#ff9500',.35); hull(ringp(8,.98,0,.5)+ringp(8,.55,-.55)+ringp(8,.5,.6,.5)+ringp(8,.9,-.12,0),m,(D(8),0,D(14)))
def g1():
    m=gm('#10e070','#00c850',.3); o=lambda w,h,c,y:[(sx*(w-(c if q else 0)),y,sz*(h-(0 if q else c))) for sx in(1,-1) for sz in(1,-1) for q in(0,1)]
    hull(o(.76,1.,.28,0)+o(.76,1.,.28,.1)+o(.62,.86,.23,-.2)+o(.40,.60,.16,-.52)+o(.3,.45,.1,.6),m,(D(10),D(12),D(16)))
def g2():
    m=gm('#a066ff','#8a3cff',.55); 
    for (x,z,r,h,a) in ((0,0,.42,1.12,4),(-.42,-.36,.27,.66,30),(.42,-.38,.28,.70,-27)):
        o=hull([(p[0],p[2],p[1]) for p in ringp(6,r,-h*.72)+ringp(6,r*1.06,h*.5)+[(r*.1,h,0),(-r*.1,-h*.98,0)]],m,(0,D(a),0)); o.rotation_euler=(D(6),-D(a),D(12)); o.location=(x,.1 if x else -.1,z)
def g3(): # rarest: brilliant cut seen from the side
    m=gm('#8fdcff','#7fe4ff',.30); f=lambda n,r,z,o=0:[(r*math.cos(2*math.pi*(k+o)/n),r*math.sin(2*math.pi*(k+o)/n),z) for k in range(n)]
    hull(f(8,.62,.62)+f(16,.86,.42,.5)+f(16,1.03,.16)+f(16,1.03,.08)+f(8,.55,-.45,.5)+[(0,0,-1.02)],m,(D(14),D(-8),D(10)))
if __name__=='__main__':
    for i,f in enumerate((g0,g1,g2,g3)): go(i,f)
