"""Splitter: violet carrier with an open bay above and below; an orange mini drill sits clamped in each."""
from d_bomb import *
from d_bomb import worn,glow,empty,turned,loft,ball,rod,auger,teeth,tip,adopt
STARTS=2; ZM=11.3; MINI=[]
def build():
    global MINI
    M=mats(); before=set(bpy.data.objects)
    vio=worn('vio',(.30,.05,.78),(.19,.03,.56),.32,.65); org=worn('org',(1.,.36,.012),(1.,.25,.01),.34,.45); LED=glow('led',(.10,.5,.01),(.25,1.,.02),1.1)
    lathe('nozz',[(-37,7),(-39.5,7.2),(-41.5,8.6),(-44,10.8),(-46,11.8),(-46.3,11.4),(-44,9.4),(-41,6.4),(-40,.01)],M['nozzle'])
    pr=[]
    for i in range(2): x=-39.6+i*2.2; pr+=[(x,7),(x+.2,9.6),(x+1.3,9.6),(x+1.5,7)]
    lathe('fins',pr,M['dark'])
    # stern block (full height), slim spine between the bays, bow collar
    loft('stern',[(-35.4,.01,.01),(-35.4,9,10),(-34,11.4,13.4),(-31,13,15.8),(-28,13.6,16.5),(-24,13.6,16.6),(-23.2,13,16),(-23.2,.01,.01)],vio,2.8)
    loft('sternband',[(-29.6,12.6,15.4),(-29.4,14,16.8),(-29,14.2,17),(-27,14.2,17),(-26.6,14,16.8),(-26.4,12.6,15.4)],M['dark'],2.8)
    loft('spine',[(-24,12.6,5.4),(6,12.6,5.4),(12,11.8,6),(14.4,10.6,7),(14.4,.01,.01)],vio,3.4)
    lathe('collar',[(14,6),(14,9.4),(14.8,10.2),(17.4,10.2),(18,9.6),(18.2,.01)],M['steel'])
    b=ball('bolt',M['bolt'],14); boltring(b,16.1,10.1,14,.65)
    for s in (-1,1):
        box('floor',(33,8.4,1.4),(-7,0,s*5.6),(0,0,0),M['dark'],.4)           # bay floor and rails
        for y in (-5.4,5.4): box('rail',(33,1.2,2.6),(-7,y,s*5.6),(0,0,0),M['steel'],.35)
        turned('dock',[(-23.6,.01),(-23.6,4),(-21.6,4),(-21.2,3.4),(-21.2,.01)],M['steel'],(0,0,s*ZM))
        for x in (-15.2,-.8):                                                # clamps: ring + foot + hinge bolt
            turned('clamp',[(x,4.8),(x,5.5),(x+.2,5.7),(x+1.3,5.7),(x+1.5,5.5),(x+1.5,4.8)],M['dark'],(0,0,s*ZM))
            for y in (-1,1): box('foot',(2,1.6,5),(x+.75,y*5.5,s*8.2),(0,0,0),M['steel'],.4); rod('hinge',(x+.75,y*5.8,s*10),(x+.75,y*6.9,s*10),.85,M['bolt'])
    for y in (-1,1):   # side: release lock, status lamps, cylinder
        rod('lock',(-7,y*11.8,0),(-7,y*13.7,0),4.3,M['steel'],seg=40,bev=.5); rod('lock2',(-7,y*13,0),(-7,y*14.4,0),2.8,LED,seg=40,bev=.6)
        for k in range(6): a=k*math.pi/3; inst(b,(-7+3.7*math.cos(a),y*13.7,3.7*math.sin(a)),(0,0,0),.42)
        for x0,x1 in ((-21,-13),(-1,7)): box('grip',(x1-x0,1.4,4.6),((x0+x1)/2,y*12.5,0),(0,0,0),M['dark'],.5); [box('sl',(1,1,3.4),(x0+1.8+i*2.2,y*13.1,0),(0,0,0),M['steel'],.2) for i in range(3)]
        for z in (-10.5,-5,0,5,10.5): inst(b,(-28,y*(14.1 if abs(z)<6 else 13.2),z),(0,0,0),.7)
        for z in (-5,5): rod('led',(-32.4,y*9,z),(-32.4,y*12.9,z),1.1,LED)
    H=adopt(before); B=empty('B'); MINI=[]
    o,at=auger('bit',17.4,46,lambda t:11.6*(1-np.clip(t,0,1))**.72+.25,M['bit'],B,2,1.75); teeth(at,M['carbide'],B,2,11,.95); tip(44.8,1.5,4.4,M['carbide'],B)
    for s in (-1,1):
        P=empty('P',(0,0,s*ZM),H)
        turned('mn',[(-17.5,2.2),(-19,2.6),(-21,3.9),(-21.4,3.7),(-19,1.8),(-18.6,.01)],M['nozzle'],parent=P)
        turned('mb',[(-17.8,.01),(-17.8,3),(-16.6,4.5),(-15,5.2),(1.2,5.2),(2.4,4.8),(2.4,.01)],org,parent=P,seg=56)
        
        turned('mc',[(2,3),(2,5),(2.4,5.3),(3.8,5.3),(4.2,5),(4.5,.01)],M['steel'],parent=P)
        for y in (-1,1): rod('eye',(-6.2,y*4.4,0),(-6.2,y*5.6,0),1.8,M['glass'],P,24)
        turned("mr",[(-12.2,5),(-12.2,5.45),(-11.2,5.45),(-11.2,5)],M["steel"],parent=P)
        S=empty('MB',(0,0,0),P); MINI.append(S)
        o,at=auger('mbit',4.4,21,lambda t:5.4*(1-np.clip(t,0,1))**.68+.12,M['bit'],S,2,1.5,nx=160,nt=120); teeth(at,M['carbide'],S,2,7,.6); tip(20.6,.7,2.2,M['carbide'],S)
    return H,B
def anim(t):
    for S in MINI: S.rotation_euler=(-math.pi*t,0,0)
