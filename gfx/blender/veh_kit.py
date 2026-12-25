"""Traffic area: shared parts for veh_*.py. 1 unit = 1 game unit, side view, nose to +x, ground z=0.
Pictures that take a colour in the game are saved double height: on top the picture with neutral grey paint, below it the paint mask (white = paint)."""
from common import *
from d_bomb import rod,turned,loft,glow,empty
from PIL import Image
import bmesh
def paint(name='paint',v=.36,rough=.3): g=N(name); f=g.noise(.35,5,.65,g.obj()); g.bs(Base_Color=g.mix(g.ramp(f,.3,.8),(v,v,v),(v*.86,)*3),Roughness=rough,Coat_Weight=.7,Coat_Roughness=.06); g.m['paint']=1; return g.m
def M():
    m={}
    for n,c,r,k in (('tyre',(.018,.018,.02),.75,0),('black',(.022,.024,.028),.45,0),('dark',(.05,.055,.065),.5,.3),('chrome',(.72,.72,.74),.2,1),('grey',(.30,.31,.33),.45,.2),('white',(.52,.53,.55),.34,0),('cream',(.78,.70,.52),.4,0),('red',(.62,.035,.015),.35,0),('under',(.03,.028,.026),.8,0)): m[n]=bl.mat(n,c,r,k)
    g=N('glass'); s=g.n('SeparateXYZ',i0=g.pos()); g.bs(Base_Color=(.02,.045,.07),Roughness=.04,Coat_Weight=1.,Emission_Color=(.10,.26,.38),Emission_Strength=.22); m['glass']=g.m
    m['lamp']=glow('lamp',(1,.9,.6),(1,.85,.5),1.0); m['tail']=glow('tail',(.6,.02,.01),(.8,.02,.01),.5); return m
def prism(name,pts,y0,y1,mt,bev=1.,taper=None,seg=3):
    """polygon in the x-z plane pulled from y0 to y1; taper(z) scales y"""
    b=bmesh.new(); A=[b.verts.new((x,y0,z)) for x,z in pts]; B=[b.verts.new((x,y1,z)) for x,z in pts]; n=len(pts); b.faces.new(A); b.faces.new(B[::-1])
    for i in range(n): b.faces.new((A[i],B[i],B[(i+1)%n],A[(i+1)%n]))
    bmesh.ops.recalc_face_normals(b,faces=b.faces)
    if taper:
        for v in b.verts: v.co.y*=taper(v.co.z)
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); me.materials.append(mt); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=seg; m.limit_method='ANGLE'; m.angle_limit=.3; m.harden_normals=True
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=D(35)); return o
def cut(o,x,z,r,y=60):
    c=rod('cut',(x,-y,z),(x,y,z),r,o.data.materials[0],seg=48,bev=0); c.hide_render=True; m=o.modifiers.new('c','BOOLEAN'); m.object=c; m.operation='DIFFERENCE'; m.solver='EXACT'
    if len(o.modifiers)>1: o.modifiers.move(len(o.modifiers)-1,0)
def wheel(m,x,y,r,w=5,rim=.62,spokes=0,mt=None,z=None):
    z=r if z is None else z; s=-1 if y<0 else 1; tw=lambda n,p,mm: _t(n,p,mm,x,y,z,s)
    if not spokes:
        tw('ty',[(-w/2,.01),(-w/2,r*.62),(-w/2,r*.9),(-w*.36,r),(w*.36,r),(w/2,r*.9),(w/2,r*.62),(w*.3,r*.6),(w*.3,.01)],m['tyre']); tw('rm',[(w*.3,r*rim),(w*.52,r*rim),(w*.5,r*rim*.86),(w*.30,r*rim*.7),(w*.44,r*.2),(w*.5,.01)],m['chrome'])
        for k in range(5): a=k*1.2566+.3; rod('h',(x+math.cos(a)*r*.38,y+s*w*.36,z+math.sin(a)*r*.38),(x+math.cos(a)*r*.38,y+s*w*.44,z+math.sin(a)*r*.38),r*.09,m['black'],seg=12,bev=0)
    else:
        mt=mt or m['red']; tw('ti',[(-w/2,r*.80),(-w/2,r*1.06),(-w*.3,r*1.06),(-w*.28,r),(w/2,r*.98),(w/2,r*.82),(-w/2,r*.80)],m['chrome']); tw('hb',[(-w/2,.01),(-w/2,r*.24),(w*.6,r*.22),(w*.65,.01)],mt); tw('in',[(w*.3,r*.70),(w*.42,r*.84),(-w*.3,r*.84),(-w*.3,r*.7),(w*.3,r*.70)],mt); tw('bk',[(-w*.3,.01),(-w*.3,r*.8)],m['under'])
        for k in range(spokes): a=k*2*math.pi/spokes+.2; rod('sp',(x+math.cos(a)*r*.2,y,z+math.sin(a)*r*.2),(x+math.cos(a)*r*.8,y,z+math.sin(a)*r*.8),r*.065,mt,seg=10,bev=0)
def _t(n,p,mt,x,y,z,s): o=lathe(n,p,mt,48); o.rotation_euler=(0,0,s*math.pi/2); o.location=(x,y,z); return o
def light(st=.7,e=3.9): studio(strength=st); bl.sun((D(38),0,D(22)),e,.25,(1,.955,.87)); bl.sun((D(115),0,D(-35)),.8,.6,(.7,.82,1))
def shoot(name,x0,x1,z0,z1,px,tint=True,tilt=6,yref=0,sat=1.08,gain=1.05):
    """crop box in game units at depth yref; px = pixels per unit"""
    w,h=x1-x0,z1-z0; t=D(tilt); cx,cz=(x0+x1)/2,(z0+z1)/2; W,H=round(w*px),round(h*px); f=OUT+'_'+name+'.png'
    o=bl.ortho(max(w,h),(math.pi/2-t,0,0),(cx,yref-300*math.cos(t),cz+300*math.sin(t))); bpy.context.scene.camera.data.clip_end=2000; bl.render(f,W,H); im=grade(Image.open(f),1.16,sat,70,gain); 
    if tint:
        s=bpy.context.scene; wd=next(n for n in s.world.node_tree.nodes if n.type=='BACKGROUND'); wd.inputs[1].default_value=0
        for l in bpy.data.objects:
            if l.type=='LIGHT': l.hide_render=True
        for q in bpy.data.materials:
            if not q.node_tree: continue
            t_=q.node_tree; out=next((n for n in t_.nodes if n.type=='OUTPUT_MATERIAL'),None); e=t_.nodes.new('ShaderNodeEmission'); v=1. if q.get('paint') else 0.; e.inputs[0].default_value=(v,v,v,1)
            if out: t_.links.new(e.outputs[0],out.inputs[0])
        s.cycles.samples=12; s.cycles.use_denoising=False; bl.render(f,W,H); a=np.asarray(Image.open(f).convert('RGBA')).astype(float)/255; k=np.where(a[...,:1]<=.04,a[...,:1]/12.92,((a[...,:1]+.055)/1.055)**2.4)[...,0]; k=(np.clip(k,0,1)*255).astype(np.uint8)
        O=Image.new('RGBA',(W,H*2)); O.paste(im,(0,0)); O.paste(Image.merge('RGBA',[Image.fromarray(k)]*3+[Image.new('L',(W,H),255)]),(0,H)); im=O
    im.save(OUT+name+'.png'); print(name,im.size,flush=True)
