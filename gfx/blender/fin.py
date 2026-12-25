from d_std import *
from PIL import Image
s=bl.reset(32); studio(strength=.62); bl.sun((D(32),0,D(20)),3.9,.3,(1,.96,.88)); M=mats()
def slab(pts,h,mt,bev=.5):
    n=len(pts); v=[(x,-h,z) for x,z in pts]+[(x,h,z) for x,z in pts]; me=bpy.data.meshes.new('f'); me.from_pydata(v,[],[list(range(n)),list(range(2*n-1,n-1,-1))]+[[i,i+n,(i+1)%n+n,(i+1)%n] for i in range(n)]); me.materials.append(mt); o=bpy.data.objects.new('f',me); bpy.context.collection.objects.link(o); m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3; return o
slab([(-22,11),(-44,11),(-60,27),(-49,27)],1.2,M['orange']); slab([(-49.6,25),(-58.6,25),(-61,29),(-48.3,29)],1.6,M['dark']); slab([(-25,11),(-29,11),(-52,27),(-49,27)],1.7,M['steel'],.4)
bl.ortho(64,loc=(-42,-50,20)); bl.render('/tmp/real/fin.png',256,128); grade(Image.open('/tmp/real/fin.png'),1.2,1.08,70,1.08).save(OUT+'fin.png')
