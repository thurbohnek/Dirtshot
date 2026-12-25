"""Twin bit: wide lime hull, open gearbox that splits the drive to two counter-turning bits with a slim pilot between them."""
from d_bomb import *
from d_bomb import worn,glow,empty,turned,loft,ball,rod,auger,teeth,tip,adopt
STARTS=2; ZB=9.5; SIDE=[]
def gear(name,x0,x1,r,n,mt,parent):
    t=np.linspace(0,2*np.pi,n*8,endpoint=False); f=(t*n/(2*np.pi))%1; R=r-1.3*np.clip((np.abs(f-.5)-.2)/.09,0,1); p=[(x0,0),(x0,1),(x1,1),(x1,0)]
    v=np.array([(x,-(R[j]*k)*math.cos(t[j]),(R[j]*k)*math.sin(t[j])) for x,k in p for j in range(len(t))]); o=mesh(name,v,gridf(4,len(t),True),mt,False); o.parent=parent; return o
def build():
    global SIDE
    M=mats(); before=set(bpy.data.objects)
    lime=worn('lime',(.56,.80,.012),(.40,.62,.01),.34,.7); LED=glow('led',(.6,.12,.01),(1.,.16,.01),1.6); brass=worn('brass',(1.,.56,.10),(.80,.40,.06),.25,.3); next(n for n in brass.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].links and brass.node_tree.links.remove(next(n for n in brass.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].links[0]); next(n for n in brass.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Metallic'].default_value=.7
    for z in (-7.6,7.6):   # two exhausts
        turned('nozz',[(-36,4.6),(-39,4.9),(-41.5,6),(-44.5,7.7),(-46,8),(-46.2,7.6),(-44.3,6.6),(-41,4.2),(-40,.01)],M['nozzle'],(0,0,z))
        pr=[]
        for i in range(3): x=-39.4+i*1.9; pr+=[(x,5),(x+.1,6.6),(x+1.1,6.6),(x+1.2,5)]
        turned('fin',pr,M['dark'],(0,0,z))
    loft('back',[(-34.6,.01,.01),(-34.6,9.5,13),(-33.4,11,14.8),(-31.4,11.6,15.4),(-31,11,15)],M['dark'])
    loft('hull',[(-31.4,11,14.8),(-31.4,11.9,15.6),(-30.4,12.8,16.2),(-24,13.4,16.6),(-10,13.4,16.6),(-5.6,12.9,16.3),(-5,12,15.6),(-5,9,12)],lime,3.6)
    for x in (-27,-10.4): loft('band',[(x,12.6,15.6),(x,13.8,16.7),(x+.4,14.1,16.95),(x+2.6,14.1,16.95),(x+3,13.8,16.7),(x+3,12.6,15.6)],M['dark'],3.6)
    # gearbox: two plates with the gears running open between them
    loft('plateA',[(-5.2,.01,.01),(-5.2,12.4,16.2),(-4.8,12.8,16.6),(-3.2,12.8,16.6),(-2.8,12.4,16.2),(-2.8,.01,.01)],M['steel'],3.6)
    loft('plateB',[(4.6,.01,.01),(4.6,11,16.2),(5,11.4,16.6),(7,11.4,16.6),(7.6,10.6,16),(7.6,.01,.01)],lime,3.2)
    b=ball('bolt',M['bolt'],14)
    for y in (-1,1):
        for z in (-14.6,0,14.6): rod('tie',(-3,y*(10.4 if z==0 else 8.6),z),(5,y*(10.4 if z==0 else 8.6),z),.95 if z else 1.3,M['bolt'])
        for x in (-25.5,-8.9):
            for z in (-12,-6,0,6,12): inst(b,(x,y*(14 if abs(z)<9 else 13.3),z),(0,0,0),.7)
        for z in (-4.7,4.7): box('vent',(9.6,1.2,5.6),(-17.2,y*13.1,z),(0,0,0),M['dark'],.5); [box('slat',(1.1,1.2,4.4),(-20.6+i*2.3,y*13.6,z),(0,0,.5*y),M['steel'],.2) for i in range(4)]
        for z in (-10.6,10.6): (rod('sock',(-17.2,y*11.5,z),(-17.2,y*13.4,z),2.5,M['dark'],seg=28),rod('led',(-17.2,y*12.4,z),(-17.2,y*14,z),1.6,LED,seg=24))
    for z in (-ZB,ZB): turned('bear',[(7,5.6),(7.4,6.2),(9.4,6.2),(9.8,5.6),(9.8,.01)],M['steel'],(0,0,z))
    for z in (-1,1): box('skid',(12.4,8,1.6),(-17.2,0,z*16.1),(0,0,0),M['dark'],.6)
    H=adopt(before); B=empty('B'); SIDE=[]
    lathe('shaft',[(-4,2.2),(29,2.2)],M['steel'],32).parent=B; gear('pin',-1.4,3.2,3.4,8,M['steel'],B)
    o,at=auger('pilot',27,45.4,lambda t:4.9*(1-np.clip(t,0,1))**.8+.2,M['bit'],B,2,1.1,nx=160,nt=120); teeth(at,M['carbide'],B,2,5,.6); tip(44.8,.8,2.6,M['carbide'],B)
    for h,z in ((1,ZB),(-1,-ZB)):
        S=empty('S',(0,0,z),H); SIDE.append((S,h)); gear('gear',-1.4,3.2,7.3,12,brass,S); turned('hub',[(-2.6,2.6),(4.8,2.6)],M['dark'],parent=S)
        o,at=auger('bit',9.6,42,lambda t:7.1*(1-np.clip(t,0,1))**.60+.2,M['bit'],S,2,1.9,hand=h); teeth(at,M['carbide'],S,2,11,.68); tip(41.6,1,3,M['carbide'],S)
    return H,B
def anim(t):
    for S,h in SIDE: S.rotation_euler=(-h*math.pi*t,0,0)
