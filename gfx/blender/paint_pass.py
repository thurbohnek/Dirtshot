"""paint_pass.py <drill> play|turn|test   (area "paint")
Extra pictures from the same models, cameras and lights as rdr.py, so the painted panels can be given any skin and look in the game:
  P = every painted part in one clean neutral paint (light and dirt only), Q = the same parts as polished metal (reflections only),
  D = data: R painted panels, G accent parts (stripes, trim), B worn spots,  Z = depth along the view (gives the 3D place of every pixel)
Only the hull is painted and it stands still, so play needs one picture; turn needs the 24 views. Output: $GFXOUT/<drill>_<what>_<P|Q|D|Z>.png"""
import importlib; from common import *
from PIL import Image
k,what=sys.argv[1:3]
PAINT=dict(std=(['orange'],['hazard']),heavy=(['olive'],['olive2']),light=(['white'],['turq']),glider=(['white'],['sky','accent']),bomb=(['coal'],['yel','haz2']),
  split=(['vio'],['org']),twin=(['lime'],[]),laser=(['blk'],['red']),mole=(['cop1','cop2','cop3'],['brown']),magnet=(['red'],[]),rail=(['blue'],[]),
  scan=(['green'],['cream']),scrap=(['teal','cream','blue'],['red','yellow']),comet=(['rock'],['frost']),mini=(['org'],[]),fin=(['orange'],['dark']))
mod=importlib.import_module('d_'+k) if k!='fin' else None; s=bl.reset(32); studio(strength=.62)
bl.sun((D(32),0,D(20)),3.9,.3,(1,.96,.88)); bl.sun((D(125),0,D(-30)),.8,.6,(.7,.82,1))
if k=='fin':
    from d_std import mats; M=mats()
    def slab(pts,h,mt,bev=.5):
        n=len(pts); v=[(x,-h,z) for x,z in pts]+[(x,h,z) for x,z in pts]; me=bpy.data.meshes.new('f'); me.from_pydata(v,[],[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]); me.materials.append(mt); o=bpy.data.objects.new('f',me); bpy.context.collection.objects.link(o); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; return o
    slab([(-22,11),(-44,11),(-60,27),(-49,27)],1.2,M['orange']); slab([(-49.6,25),(-58.6,25),(-61,29),(-48.3,29)],1.6,M['dark']); slab([(-25,11),(-29,11),(-52,27),(-49,27)],1.7,M['steel'],.4)
else:
    H,B=mod.build(); R=bpy.data.objects.new('R',None); bpy.context.collection.objects.link(R); H.parent=R; B.parent=R
    if hasattr(mod,'anim') and k!='mini': mod.anim(0)
EL=math.radians(18)
def cam():
    if k=='fin': return bl.ortho(64,loc=(-42,-50,20))
    return bl.ortho(128) if what in('play','test') else bl.ortho(128,(D(90)-EL,0,0),(0,-90*math.cos(EL),90*math.sin(EL)))
W,Hh=((256,128) if k=='fin' else (512,256)) if what!='turn' else (320,200)
views=[0] if what!='turn' else range(24)
def up(sock):
    return sock.links[0].from_node if sock.is_linked else None
info={}   # material -> (wear socket or None, extra coverage socket or None)
def find(m):
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); wear=cov=None
    q=[up(b.inputs['Metallic'])]
    while q:
        n=q.pop(0)
        if not n or n.type!='MATH': continue
        if n.operation=='MULTIPLY' and abs(n.inputs[1].default_value-.9)<1e-4 and not n.inputs[1].is_linked: wear=n.inputs[0].links[0].from_socket; break
        q+=[up(i) for i in n.inputs[:2]]
    if m.name in('hazard','haz2'):   # only the coloured stripes, the black ones stay
        g=next(n for n in m.node_tree.nodes if n.type=='MATH' and n.operation=='GREATER_THAN'); cov=(g.outputs[0],True)
    if m.name=='rock':               # glowing cracks stay
        e=up(b.inputs['Emission Color']); f=next(i for i in e.inputs if i.enabled and i.is_linked).links[0].from_socket; cov=(f,True)
    return b,wear,cov
pr,se=PAINT[k]; ALL=list(bpy.data.materials); paint=[m for m in ALL if m.name in pr+se]; assert len(paint)==len(pr+se),[m.name for m in ALL]
info={m.name:find(m) for m in paint}; print({n:(bool(v[1]),bool(v[2])) for n,v in info.items()},flush=True)
def neutral(metal):
    for m in paint:
        b,w,c=info[m.name]; g=N.__new__(N); g.m=m; g.t=m.node_tree; g.b=b
        for i in ('Base Color','Metallic','Roughness','Normal','Emission Strength','Coat Weight'):
            for l in list(b.inputs[i].links): g.t.links.remove(l)
        b.inputs['Emission Strength'].default_value=0
        dirt=g.ramp(g.n('AmbientOcclusion',1,_p=dict(samples=6),Distance=3.),.1,.8); base=(.33,.33,.33) if not metal else (.92,.92,.92)
        g.bs(Base_Color=g.mix(g.ma('MULTIPLY',g.ma('SUBTRACT',1.,dirt),.7),base,(.05,.045,.04)),Metallic=1. if metal else 0.,Roughness=.17 if metal else .33,Coat_Weight=0. if metal else .4,Coat_Roughness=.12)
def data(kind):
    s.cycles.use_denoising=False; s.cycles.samples=24; s.view_settings.view_transform='Raw'; s.cycles.max_bounces=0
    for m in ALL:
        if not m.node_tree: continue
        t=m.node_tree; o=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not o: continue
        e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); g=N.__new__(N); g.m=m; g.t=t; g.b=None
        if kind=='D' and m.name in info:
            b,w,c=info[m.name]; cv=1.
            if c: cv=g.ma('SUBTRACT',1.,c[0])
            t.links.new(g.n('CombineXYZ',X=cv if m.name in pr else 0.,Y=cv if m.name in se else 0.,Z=w if w else 0.),e.inputs[0])
        if kind=='Z':
            cd=g.n('CameraData',1); near=20. if k!='fin' else 40.; far=80. if k!='fin' else 60.
            if what=='turn': near,far=40.,140.
            t.links.new(g.ramp(cd,near,far),e.inputs[0])
        t.links.new(e.outputs[0],o.inputs[0])
from PIL import Image
T=f'/tmp/paint/_{k}_{what}.png'; os.makedirs('/tmp/paint',exist_ok=True); cam()
def go(name,gr):
    S=Image.new('RGBA',(W,Hh) if what!='turn' else (1920,800))
    for i in views:
        if what=='turn': R.rotation_euler=(0,0,D(15*i))
        bl.render(T,W,Hh); im=Image.open(T).convert('RGBA'); im=grade(im,1.2,1.08,70,1.08) if gr else im
        S.paste(im,(0,0) if what!='turn' else ((i%6)*320,(i//6)*200))
    S.save(f'{OUT}{k}_{what}_{name}.png'); print(name,'ok',flush=True)
# the clean paint keeps the glossy coat; order matters: the data passes replace the materials for good
if what=='turn': s.cycles.samples=24
neutral(False); go('P',True); neutral(True); go('Q',True); data('D'); go('D',False); data('Z'); go('Z',False)
