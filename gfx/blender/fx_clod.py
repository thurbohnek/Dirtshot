"""Lumps of earth and stone chips: grey (tinted in the game), 8 in a strip of 64 px. blender-less run: python3 gfx/blender/fx_clod.py"""
import sys,os,math,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bl
from mathutils import Vector,noise
O=os.environ.get('GFXOUT','/tmp/gfxout'); os.makedirs(O,exist_ok=True); bl.reset(32); bl.world((.62,.70,.85),.55); bl.sun((math.radians(48),0,math.radians(-42)),3.6,.15,(1,.95,.86)); m=bl.mat('g',(.50,.49,.48),.92); random.seed(7)
for i in range(8):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=.40,location=(i-3.5,0,0)); o=bpy.context.object; o.data.materials.append(m); rock=i%2; sc=(random.uniform(.85,1.12),random.uniform(.8,1),random.uniform(.68,.95)); off=Vector((i*9.1,3.3,7.7))
    pl=[(Vector((random.gauss(0,1),random.gauss(0,1),random.gauss(0,1))).normalized(),random.uniform(.62,.88)) for _ in range(16 if rock else 9)]
    for v in o.data.vertices:
        n=v.co.normalized(); r=min([1]+[d/max(1e-3,n.dot(p)) for p,d in pl if n.dot(p)>.1]); r=r*(1+.10*noise.noise(n*2.2+off)); r+=(.035 if rock else .10)*noise.fractal(n*(5 if rock else 4)+off,1,2,4)
        v.co=Vector((n.x*sc[0],n.y*sc[1],n.z*sc[2]))*r*.43
    if not rock:
        for p in o.data.polygons: p.use_smooth=True
bl.ortho(8); bl.render(O+'/fx_clod.png',512,64)
