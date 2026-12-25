"""rdr.py <drill key> test|play|turn
 test: /tmp/real/<k>_test.png  = side view (512x256) + two 3/4 views, quick look
 play: kits/real/drill_<k>.png = 12 frames 512x256 stacked, bit turning
 turn: kits/real/turn_<k>.png  = 24 views around (15 deg each), 6 columns x 4 rows of 320x200"""
import importlib; from common import *
from PIL import Image
k,what=sys.argv[1:3]; import os; os.makedirs('/tmp/real',exist_ok=True)
mod=importlib.import_module('d_'+k); s=bl.reset(32 if what!='test' else 20); studio(strength=.62)
bl.sun((D(32),0,D(20)),3.9,.3,(1,.96,.88)); bl.sun((D(125),0,D(-30)),.8,.6,(.7,.82,1))
H,B=mod.build(); st=getattr(mod,'STARTS',2)   # STARTS: symmetry of the bit (it turns 1/STARTS round per loop)
R=bpy.data.objects.new('R',None); bpy.context.collection.objects.link(R); H.parent=R; B.parent=R
T=f'/tmp/real/_{k}.png'
def shot(w,h): bl.render(T,w,h); return grade(Image.open(T),1.2,1.08,70,1.08)
def side(): return bl.ortho(128)
def view(): e=D(18); return bl.ortho(128,(D(90)-e,0,0),(0,-90*math.cos(e),90*math.sin(e)))
def spin(i,n):
    B.rotation_euler=(-2*math.pi/st*i/n,0,0)
    if hasattr(mod,'anim'): mod.anim(i/n)      # optional: other moving parts (extra bits, lamps); must loop
if what=='test':
    side(); spin(0,12); a=shot(512,256); view(); W=Image.new('RGBA',(1152,256),(90,110,130,255)); W.paste(a,(0,0),a)
    for j,y in enumerate((-35,60)): R.rotation_euler=(0,0,D(y)); b=shot(320,200); W.paste(b,(512+320*j,28),b)
    W.save(f'/tmp/real/{k}_test.png')
elif what=='play':
    side(); W=Image.new('RGBA',(512,256*12))
    for i in range(12): spin(i,12); W.paste(shot(512,256),(0,256*i))
    W.save(OUT+f'drill_{k}.png')
else:
    view(); spin(0,12); W=Image.new('RGBA',(1920,800))
    for i in range(24): R.rotation_euler=(0,0,D(15*i)); W.paste(shot(320,200),((i%6)*320,(i//6)*200))
    W.save(OUT+f'turn_{k}.png')
