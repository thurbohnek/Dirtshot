"""Rail drill: long blue-grey shell with copper coils and glowing blue rails, needle bit, big thruster."""
from d_light import *
STARTS=2
def hr(x): return np.interp(x,[-32,-26,-18,-8,2,10,17,22],[8.4,9.6,10.3,10.2,9.0,7.1,5.5,4.3])
def build():
    M=mats(); M['blue']=paint('blue',(.14,.23,.38),(.09,.155,.28),.3,.6,.6); M['cu']=metal('cu',(1.0,.48,.24),(.82,.32,.14),.18); M['el']=glow('el',(.004,.12,1.),1.8); M['white']=glow('core',(.05,.24,1.),1.9); before=set(bpy.data.objects)
    xs=np.linspace(-32,21.5,46); lathe('shell',[(-32,6)]+[(x,float(hr(x))) for x in xs]+[(21.9,4.6),(22,.01)],M['blue'])
    # copper coil packs: wound turns between steel flanges
    for (x0,n) in ((-20.6,3),(-6.6,3),(6.4,2)):
        w=1.75; pr=[]
        for i in range(n):
            for q in np.linspace(0,math.pi,7): x=x0+i*w+w/2-w/2*math.cos(q); pr.append((x,float(hr(x))+.35+1.15*math.sin(q)))
        lathe('coil',[(x0,float(hr(x0))-1)]+pr+[(x0+n*w,float(hr(x0+n*w))-1)],M['cu'])
        for x in (x0-1.1,x0+n*w): r=float(hr(x+.5)); lathe('fl',[(x,r-1),(x,r+1.5),(x+.3,r+1.8),(x+.8,r+1.8),(x+1.1,r+1.5),(x+1.1,r-1)],M['steel'])
    # four rails, each a dark channel with lit segments
    b=ball(M['bolt'])
    for k in range(4):
        a=k*math.pi/2; X=[-27,-18,-8,2,10,16.5]
        def out(x,d): return float(hr(x))+d
        plate([(x,out(x,-1)) for x in X]+[(x,out(x,2.0)) for x in X[::-1]],a,2.1,M['dark'],.35)
        for i in range(8):
            x0=-25.6+i*5.1; x1=x0+3.7
            plate([(x0,out(x0,1.0)),(x1,out(x1,1.0)),(x1,out(x1,2.45)),(x0,out(x0,2.45))],a,1.15,M['el'],.25)
    for k in range(4):
        a=math.pi/4+k*math.pi/2; plate([(-24,8.8),(-33,8.6),(-44.5,15.6),(-39,15.8)],a,.65,M['blue'],.3)
        pipe([rad(a,8.6,-26),rad(a,13.6,-29),rad(a,13.2,-34),rad(a,9.5,-37)],.75,M['cu'])
    # nose collar
    lathe('nose',[(20.6,4),(20.6,5.4),(21,5.8),(22.6,5.2),(23,4.7),(23.1,.01)],M['steel']); lathe('ng',[(19.2,4),(19.2,6.1),(20.6,5.75),(20.6,4)],M['el'])
    # big thruster
    lathe('neck',[(-31.8,6),(-31.8,10),(-32.3,10.6),(-33.6,10.6),(-34,10.2),(-34.1,8.6),(-35,8.6),(-35.1,10.6),(-36.2,10.6),(-36.3,8.4),(-37,8.4)],M['dark'])
    lathe('bell',[(-36.6,8),(-37.2,9.4),(-40,12.4),(-43.5,14.8),(-46,15.9),(-46.5,15.7),(-46.3,14.9),(-43,12.8),(-40,9.6),(-38.6,7)],M['nozzle']); lathe('plume',[(-39.6,9.2),(-39.4,5),(-40.6,3.6),(-42.4,.01)],M['white'])
    lathe('bl',[(-45.2,15.5),(-45.2,16.2),(-44.9,16.4),(-44.1,16.2),(-43.9,15)],M['steel'])
    bolts(b,-32.9,10.6,18,.5); bolts(b,-29.6,9.6,20,.4,.5); bolts(b,21.8,5.5,10,.34)
    H=hullof(before); B=empty('B')
    auger(B,22.8,46.4,lambda t:4.3*(1-np.clip(t,0,1))**.9+.12,M['bit'],2,2.2,.7,nt=120)
    return H,B
