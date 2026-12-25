from drillgeo import *
from PIL import Image
NF=12; one='test' in sys.argv
s=bl.reset(40); studio(strength=.62); bl.ortho(128); bl.sun((D(32),0,D(20)),3.9,.3,(1,.96,.88)); bl.sun((D(125),0,D(-30)),.8,.6,(.7,.82,1))
H,B=build()
import os; fr=[]; os.makedirs('/tmp/real',exist_ok=True)
for i in range(1 if one else NF):
    B.rotation_euler=(-2*math.pi/S0*i/NF,0,0); f=f'/tmp/real/d{i}.png'; bl.render(f,512,256); fr.append(grade(Image.open(f),1.2,1.08,70,1.08))
if one: fr[0].save('/tmp/real/drill_t.png')
else:
    W=Image.new('RGBA',(512,256*NF)); [W.paste(a,(0,256*i)) for i,a in enumerate(fr)]; W.save(OUT+'drill.png')
