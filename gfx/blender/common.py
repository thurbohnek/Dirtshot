import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import bl,bpy,math,random,numpy as np
from mathutils import Vector,Matrix
OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; os.makedirs(OUT,exist_ok=True)
D=math.radians
def lin(h):
    h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)/12.92 if int(h[i:i+2],16)/255<.04045 else ((int(h[i:i+2],16)/255+.055)/1.055)**2.4) for i in (0,2,4))
class N:
    """tiny node-graph helper"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'); s.o=next(n for n in s.t.nodes if n.type=='OUTPUT_MATERIAL')
    def n(s,typ,_out=0,_p={},**inp):
        n=s.t.nodes.new('ShaderNode'+typ)
        for k,v in _p.items(): setattr(n,k,v)
        for k,v in inp.items(): s.set(n.inputs[int(k[1:]) if k[0]=='i' and k[1:].isdigit() else k.replace('_',' ')],v)
        return n.outputs[_out]
    def set(s,i,v):
        if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
        elif i.type=='RGBA' and len(v)==3: i.default_value=(*[float(q) for q in v],1)
        else: i.default_value=v
    def bs(s,**k):
        for a,v in k.items(): s.set(s.b.inputs[a.replace('_',' ')],v)
    def ma(s,op,a,b=0.,c=0.,clamp=False): return s.n('Math',_p=dict(operation=op,use_clamp=clamp),i0=a,i1=b,i2=c)
    def noise(s,scale,detail=4,rough=.6,vec=None):
        k=dict(Scale=scale,Detail=detail,Roughness=rough)
        if vec: k['Vector']=vec
        return s.n('TexNoise',**k)
    def obj(s): return s.n('TexCoord',3)
    def pos(s): return s.n('NewGeometry',0)
    def ramp(s,f,a,b): return s.n('MapRange',_p=dict(clamp=True),Value=f,From_Min=a,From_Max=b)
    def mix(s,f,a,b,mode='MIX'):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode; ii=[i for i in n.inputs if i.enabled]
        for i,v in zip(ii,(f,a,b)): s.set(i,v)
        return next(o for o in n.outputs if o.enabled)
    def bump(s,h,st=.3,dist=.3): s.set(s.b.inputs['Normal'],s.n('Bump',Height=h,Strength=st,Distance=dist))
    def edge(s,r=.5,samples=6):
        a=s.n('Bevel',_p=dict(samples=samples),Radius=r); g=s.n('NewGeometry',1)
        d=s.n('VectorMath',1,_p=dict(operation='DOT_PRODUCT'),i0=a,i1=g); return s.ma('SUBTRACT',1.,d)
def mesh(name,v,f,mt=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); v=np.asarray(v,dtype=np.float32); f=np.asarray(f,dtype=np.int32); k=f.shape[1]
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,k,dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    if mt: me.materials.append(mt)
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); return o
def attr(o,name,a):
    a=np.asarray(a,np.float32)
    if a.ndim==1: at=o.data.attributes.new(name,'FLOAT','POINT'); at.data.foreach_set('value',a)
    else: at=o.data.attributes.new(name,'FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.c_[a[:,:3],np.ones(len(a))].astype(np.float32).ravel())
def gridf(nu,nv,wrapv=False):
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv if wrapv else nv-1),indexing='ij'); j2=(j+1)%nv
    return np.stack([i*nv+j,(i+1)*nv+j,(i+1)*nv+j2,i*nv+j2],-1).reshape(-1,4)
def lathe(name,prof,mt,seg=96,sharp=True):
    """profile [(x,r)] about the X axis"""
    p=np.array(prof,float); th=np.linspace(0,2*np.pi,seg,endpoint=False)
    v=np.stack([np.repeat(p[:,0:1],seg,1),p[:,1:2]*np.cos(th),p[:,1:2]*np.sin(th)],-1).reshape(-1,3)
    o=mesh(name,v,gridf(len(p),seg,True)[:,::-1],mt)
    if sharp: o.data.set_sharp_from_angle(angle=D(28))
    return o
def box(name,size,loc,rot,mt,bev=.35):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mt)
    if bev: m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2
    return o
def inst(o,loc,rot=(0,0,0),sc=1,parent=None):
    c=bpy.data.objects.new(o.name,o.data); c.location=loc; c.rotation_euler=rot; c.scale=(sc,)*3 if np.isscalar(sc) else sc; bpy.context.collection.objects.link(c); c.parent=parent; return c
def studio(up=(1.,1.05,1.15),mid=(.32,.34,.4),low=(.42,.33,.26),strength=1.):
    """soft gradient surroundings so metal has something to reflect (light above, dark horizon band, warm bounce)"""
    w=bpy.context.scene.world; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); tc=t.nodes.new('ShaderNodeTexCoord'); sp=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB'); mr=t.nodes.new('ShaderNodeMapRange'); b=t.nodes.new('ShaderNodeBackground'); o=t.nodes.new('ShaderNodeOutputWorld')
    mr.inputs[1].default_value=-1; t.links.new(tc.outputs[0],sp.inputs[0]); t.links.new(sp.outputs[2],mr.inputs[0]); t.links.new(mr.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs[0]); t.links.new(b.outputs[0],o.inputs[0]); b.inputs[1].default_value=strength
    e=r.color_ramp.elements; e[0].color=(*low,1); e[1].color=(*up,1); 
    for p,c in ((.36,[k*.55 for k in low]),(.5,[k*.45 for k in mid]),(.58,mid),(.74,[k*1.25 for k in up]),(.86,[k*.75 for k in up])): q=e.new(p); q.color=(*c,1)
def grade(im,con=1.18,sat=1.1,sharp=60,gain=1.0,rad=1.0):
    """S-curve + sharpen on colour only (alpha kept)"""
    from PIL import Image,ImageFilter
    im=im.convert('RGBA'); a=np.asarray(im).astype(np.float32)/255; c=np.clip(a[...,:3]*gain,0,1); g=c.mean(-1,keepdims=True); c=g+(c-g)*sat; c=np.clip((c-.45)*con+.45,0,1)
    o=Image.fromarray((np.dstack([c,a[...,3]])*255+.5).astype(np.uint8),'RGBA')
    if sharp: r=o.convert('RGB').filter(ImageFilter.UnsharpMask(rad,sharp,1)); r.putalpha(o.getchannel('A')); o=r
    return o
