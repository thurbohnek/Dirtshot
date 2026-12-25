"""Splitter extras. veh_split.py mini|empty : the two mini drills on their own (6 frames 240x80), and the drill with empty bays (12 frames 512x256, same format as drill_split)"""
from common import *
from PIL import Image
import d_split
what=sys.argv[1]; s=bl.reset(32); studio(strength=.62); bl.sun((D(32),0,D(20)),3.9,.3,(1,.96,.88)); bl.sun((D(125),0,D(-30)),.8,.6,(.7,.82,1))
H,B=d_split.build(); T=OUT+f'_{what}.png'; P=[m.parent for m in d_split.MINI]
def kids(o): return [o]+[q for c in o.children for q in kids(c)]
if what=='mini':
    keep=set(kids(P[0]))
    for o in list(bpy.data.objects):
        if o not in keep and o.type not in('LIGHT',): bpy.data.objects.remove(o,do_unlink=True)
    P[0].parent=None; P[0].location=(0,0,0); bl.ortho(48); W=Image.new('RGBA',(240,480)); S=d_split.MINI[0]
    for i in range(6): S.rotation_euler=(-math.pi*i/6,0,0); bl.render(T,240,80); W.paste(grade(Image.open(T),1.2,1.08,70,1.08),(0,80*i))
    W.save(OUT+'veh_mini.png')
else:
    for p in P:
        for o in kids(p): bpy.data.objects.remove(o,do_unlink=True)
    bl.ortho(128); W=Image.new('RGBA',(512,256*12))
    for i in range(12): B.rotation_euler=(-math.pi*i/12,0,0); bl.render(T,512,256); W.paste(grade(Image.open(T),1.2,1.08,70,1.08),(0,256*i)); print('frame',i,flush=True)
    W.save(OUT+'drill_split_e.png')
