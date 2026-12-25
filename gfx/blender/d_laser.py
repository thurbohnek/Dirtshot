"""Laser: black/red hot hull with cooling fins and pipes; turning crown of twisted prongs round a glowing lens."""
from d_light import *
STARTS=4
def build():
    M=mats(); M['red']=paint('red',(.72,.025,.012),(.45,.012,.008),.32,.7,.6); M['blk']=paint('blk',(.085,.082,.088),(.05,.048,.053),.34,.85,.6)
    M['hot']=glow('hot',(1.,.055,.006),1.7); M['lens']=glow('lens',(1.,.05,.008),1.5); M['tip']=glow('tip',(1.,.10,.012),2.2); M['cu']=metal('cu',(.95,.42,.18),(.7,.26,.1),.2); before=set(bpy.data.objects)
    lathe('core',[(-38,.01),(-38,9.2),(-10,9.2),(-10,.01)],M['hot'])
    # radiator discs over the glowing core
    for i in range(7):
        x=-33.6+i*3.1; r=14.6 if i%2 else 13.4; lathe('disc',[(x,8.6),(x+.1,r-.4),(x+.4,r),(x+1.7,r),(x+2.0,r-.4),(x+2.1,8.6)],M['blk'])
    for k in range(4):
        a=math.pi/4+k*math.pi/2; plate([(-35,10),(-12,10),(-12,15.6),(-14,16.4),(-32,16.4),(-35,14)],a,1.0,M['red'],.35)
    # front body: red housing, black ribs, hot vents
    lathe('body',[(-12.6,9),(-12.6,14.6),(-12,15.3),(-9,15.6),(-2,15.4),(1.6,14.2),(1.6,10)],M['blk'])
    lathe('bb',[(-6.6,14),(-6.6,16.0),(-6.2,16.3),(-4.4,16.3),(-4,16),(-4,14)],M['red'])
    lathe('fr',[(1.4,10),(1.4,14.6),(1.9,15.2),(4.6,15.0),(5.4,14.2),(5.6,12.6),(5.6,.01)],M['red']); lathe('fg',[(5.4,11.9),(6.3,11.7),(6.3,9)],M['hot'])
    b=ball(M['bolt'])
    for k in range(12): a=(k+.5)*math.pi/6; plate([(-2.6,14),(.4,13.6),(.4,15.2),(-2.6,15.75)],a,.95,M['hot'],.2)
    # tail
    lathe('tcap',[(-39.6,.01),(-39.6,10.4),(-39,11.8),(-37,13.2),(-34.6,13.4),(-34.2,12.6),(-34.2,8)],M['blk'])
    lathe('noz',[(-39,7),(-41,7.6),(-45.6,11.2),(-46.2,11),(-45.8,10),(-41.6,6.2),(-41,.01)],M['nozzle']); lathe('nh',[(-42.4,6.6),(-42,.01)],M['tip'])
    # copper coolant pipes
    for k in range(4):
        a=k*math.pi/2
        for d in (-.17,.17):
            q=a+d; pipe([rad(q,10,-37),rad(q,15.6,-37),rad(q,16.0,-32),rad(q,16.0,-24),rad(q,16.0,-16),rad(q,16.6,-12),rad(q,15.2,-8)],.85,M['cu'])
        for x in (-29,-18): plate([(x,13),(x+1.8,13),(x+1.8,16.8),(x,16.8)],a,4.1,M['steel'],.3)
    bolts(b,-5.3,16.2,18,.6); bolts(b,3.2,15.1,16,.6,.5); bolts(b,-10.8,15.4,20,.42); bolts(b,-36.2,13.3,16,.45,.5)
    H=hullof(before); B=empty('B'); bef=set(bpy.data.objects)
    # turning head: ring, glowing lens, four twisted prongs that close in on the focus
    lathe('hr',[(6.1,.01),(6.1,12.4),(6.5,13.2),(9.4,13.0),(10,12.2),(10.2,9.4),(9.4,8.4),(9.2,.01)],M['steel'])
    ball(M['lens'],1,(10,0,0),(6.4,8.4,8.4),48)
    cyl((14,0,0),(44.6,0,0),2.2,M['tip'],.5,24)
    N_=60; u=np.linspace(0,1,N_)
    for k in range(4):
        x=8.5+u*33; r=10.95*(1-u**1.9)+2.3+1.0*np.sin(u*math.pi); a=k*math.pi/2+u*1.5; w=2.9*(1-u)**.6+.55; hh=1.7*(1-u)**.6+.5; V=[]
        for i in range(N_):
            c=Vector((x[i],0,0))+rad(a[i],r[i]); R=rad(a[i]); T=Vector((0,math.sin(a[i]),math.cos(a[i])))
            for (s,t) in ((-1,-.6),(-.6,-1),(.6,-1),(1,-.6),(.55,1),(-.55,1)): V.append(c+T*s*w[i]+R*t*hh[i])
        o=mesh('prong',V,gridf(N_,6,True),M['steel']); smooth(o,.6)
        for i in (9,18,27,36,45):
            d=(rad(a[i])+Vector((.6,0,0))).normalized(); p=Vector((x[i],0,0))+rad(a[i],r[i]+hh[i]); q=1.5-i/50; cyl(p-d*.4,p+d*1.3*q,1.15*q,M['carbide'],.35*q,6)
        inst(b,rad(k*math.pi/2+math.pi/4,13.0,8),(0,0,0),.8)
    lathe('focus',[(38,2.1),(38,3.3),(38.4,3.6),(39.6,3.3),(40,2.9),(40,1.6)],M['steel']); ball(glow('spot',(1.,.14,.02),2.4),1,(43.2,0,0),(2.6,1.5,1.5),24)
    for o in list(bpy.data.objects):
        if o not in bef and o.parent is None: o.parent=B
    return H,B
