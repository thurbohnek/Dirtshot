"""AREA ground: calm 512x512 seamless ground textures (1 texel = 1 game unit). Raw Cycles render here, tone in ground_post.py.
   GFXOUT=/tmp/gr/mats python3 ground_mats.py 1 2 ...      -> raw_<m>.png"""
from mats import *
import mats
def R(n): return np.random.default_rng(n)
def go(n,h,c,rough=.9,key=2.6,amb=.6,spec=.25,emi=None,estr=0,kc=(1,.95,.86)):
    ground(h,np.clip(c,0,1),rough,spec=spec,emi=emi,estr=estr); s=bpy.context.scene; studio(strength=amb,**SKY); bl.ortho(P,loc=(P/2,-40,-P/2)); bl.sun((D(48),0,D(-32)),key,.35,kc); bl.sun((D(80),0,D(40)),key*.2,.6,(.7,.8,1)); s.render.film_transparent=False; bl.render(OUT+f'raw_{n}.png',512,512)
def clumps(seed,n,w=.05,edge=.05):
    _,e,i=vor(seed,n,w); return sm(0,edge,e),R(seed).random(n)[i]
def m1():   # soil: soft crumbly clods, a few small half-buried stones
    a,la=clumps(3,150,.06,.05); b,lb=clumps(4,900,.03,.022); lo=pn(5,2,7); fi=pn(6,24,200,1.1)
    h=.35*(lo-.5)+.13*a*(.4+la)+.07*b*(.4+lb)+.08*(fi-.5); c=lerp(L('#5c3820'),L('#855634'),np.clip(.35*la+.25*lb+.5*lo+.3*(fi-.5),0,1))
    st=[stone(k,rockmat(f's{k}',a_,b_)) for k,(a_,b_) in enumerate([(L('#8f7860'),L('#76614c')),(L('#7d6b5a'),L('#957f68'))])]; scatter(st,16,.09,.2,h,11); scatter(st,60,.03,.07,h,12,power=1.2); go(1,h,c*(.82+.18*a)[...,None],.95)
def m2():   # clay: wide soft strata, faint shrink cracks
    y,x=np.mgrid[0:G,0:G]/G; w=y+.03*np.sin(2*np.pi*x)+.10*(pn(30,2,6)-.5); b=np.zeros((G,G)); r=R(5)
    for k,a in ((2,.5),(5,.8),(9,.5),(19,.28)): b+=a*np.sin(2*np.pi*(k*w+r.random()))
    bb=sm(-1.7,1.7,b+pn(31,3,50,1.4,.35,1.)*1.2-.6); cr,_=clumps(33,40,.08,.014); keep=sm(.5,.75,pn(34,2,5)); cr=1-(1-cr)*keep; fi=pn(35,20,200,1.1)
    h=.16*bb+.05*cr+.06*(fi-.5)+.3*(pn(36,2,8)-.5); c=lerp(L('#8f4a2e'),L('#b9714a'),np.clip(bb*.85+.3*(fi-.5)+.05,0,1)); go(2,h,c*(.8+.2*cr)[...,None],.8)
def m3():   # gravel: rounded stones sitting in sand
    h=.2*pn(50,2,20); c=lerp(L('#6a6050'),L('#837764'),pn(51,8,120,1.)); cs=[('#8f8777','#7a7264'),('#a0957f','#8c826f'),('#7b7f80','#6b6f70'),('#8d7d69','#7a6b58'),('#9c9484','#868072')]; st=[stone(60+k,rockmat(f's{k}',L(a),L(b_),.8,1.6),.8) for k,(a,b_) in enumerate(cs)]
    t=scatter(st,70,.28,.55,h,61,.3,1.5,.86); scatter(st,300,.09,.24,h,62,.35,1.1,.8,t); go(3,h,c,.95)
def facet(seed,n,sx,sy,warp,crack): return fract(seed,n,sx,sy,warp,crack)
def m4():   # blue-grey rock: big worn faces, soft joints
    a,ca,l=facet(70,16,1,1.3,.10,.030); b,cb,l2=facet(80,70,1,1.5,.07,.022); fi=pn(85,14,220,1.25)
    h=.60*a+.26*b*(.6+.4*cb)+.07*ca+.09*(fi-.5); c=lerp(L('#566272'),L('#7d8996'),np.clip(.45*l+.3*l2+.6*(fi-.5)+.1,0,1)); w=sm(.6,.8,pn(86,2,20,1.5))[...,None]*.3; c=c*(1-w)+w*L('#7b7468'); go(4,h,c*(.78+.22*ca)[...,None],.8)
def m9():   # coal: dark blocky seams with a dull sheen
    a,ca,l=facet(160,40,1,1.7,.04,.03); b,cb,l2=facet(170,170,1,1.5,.03,.018); h=.42*a+.2*b*cb+.08*ca; go(9,h,lerp(L('#1c1d22'),L('#33353d'),.6*l2+.4*pn(171,10,150,1.2)),.42,3.4,.8,.5)
def m10():  # deep teal slate: long flat plates
    a,ca,l=facet(100,15,.5,2.4,.09,.030); b,cb,l2=facet(110,66,.5,3.0,.06,.022); fi=pn(115,14,220,1.2)
    h=.55*a+.26*b*(.6+.4*cb)+.07*ca+.08*(fi-.5); c=lerp(L('#1f454d'),L('#3d6d76'),np.clip(.45*l+.35*l2+.6*(fi-.5)+.1,0,1)); go(10,h,c*(.78+.22*ca)[...,None],.7,2.7,.65,.35,kc=(.97,.97,1))
def m11():  # packed sand, broad soft ripples
    y,x=np.mgrid[0:G,0:G]/G; w=y+.05*np.sin(2*np.pi*x)+.08*(pn(140,2,6)-.5); rp=.5+.5*np.sin(2*np.pi*(7*w+1.1*pn(141,2,7))); g_=pn(142,50,250,.3); h=.10*rp**1.3+.05*(g_-.5)+.25*(pn(143,2,7)-.5)
    go(11,h,lerp(L('#c39c5e'),L('#dcbb80'),np.clip(.4*rp+.35*pn(144,2,12)+.5*(g_-.5),0,1)),.95)
def m12():  # ice: cloudy, with soft inner fractures
    lo=pn(200,2,10,1.7); a,ca,l=facet(201,13,1,1.2,.12,.05); v=np.abs(pn(202,2,20,1.9)-.5); q=(1-sm(.0,.02,v))*sm(.45,.7,pn(203,2,5)); fi=pn(204,20,220,1.2)
    h=.40*a+.10*ca+.25*lo+.04*(fi-.5); c=lerp(L('#83b3cc'),L('#c3e0ec'),np.clip(.45*l+.55*lo+.3*(fi-.5),0,1)); c=lerp(c,np.broadcast_to(L('#eef8fc'),c.shape),q*.5); go(12,h,c,.35,2.3,.75,.4,kc=(1,.98,.95))
def m13():  # compact ash
    lo=pn(180,2,12,1.7); a,la=clumps(182,120,.07,.05); fi=pn(181,24,240,.9); h=.32*lo+.10*a*(.4+la)+.08*fi; go(13,h,lerp(L('#5f5955'),L('#877f79'),np.clip(.5*lo+.25*la+.4*(fi-.3),0,1)),1.)
def m14():  # lava: glowing melt with darker skin
    y,x=np.mgrid[0:G,0:G]/G; lo=pn(210,2,8,1.8); f,e,i=vor(211,22,.16); sk=sm(.02,.11,e)*(.55+.45*lo); fi=pn(212,14,160,1.3); h=.22*sk+.05*fi; c=lerp(L('#e2701f'),L('#8c2c12'),sk); hot=np.clip(1-sk*1.15+.25*(fi-.5),0,1); em=lerp((.55,.07,.008),(1.,.50,.09),hot**1.6); go(14,h,c,.7,1.6,.4,emi=em,estr=.75)
def m15():  # magma rock: dark basalt, a few faint warm seams
    f,e,i=vor(120,15,.12); b,cb,l2=facet(121,70,1,1.3,.07,.022); r=R(3); lev=r.random(15)[i]; gate=sm(.42,.68,pn(122,2,5)); vein=(1-sm(.002,.013+.010*pn(123,3,10),e))*gate; fi=pn(124,14,220,1.2); hot=np.clip(1-e/.075,0,1)**2*gate
    h=.30*sm(0,.09,e)+.22*lev+.22*b*(.6+.4*cb)+.08*(fi-.5); c=lerp(L('#3f2a2a'),L('#664642'),np.clip(.4*l2+.3*lev+.6*(fi-.5)+.1,0,1)); em=vein[...,None]*np.array([.85,.17,.02])+hot[...,None]*np.array([.10,.013,.003]); go(15,h,c,.85,2.4,.6,emi=em,estr=1.)
def m16():  # violet crystal-bearing rock: glassy facets grown into the rock
    a,ca,l=facet(130,16,1,1.2,.09,.03); fi=pn(131,14,220,1.2); b,cb,l2=facet(133,120,1.5,1,.015,.02); z=sm(.52,.66,pn(134,2,8)); h=.5*a+.07*ca+.08*(fi-.5)+z*(.45*b+.05*cb); c=lerp(L('#40325f'),L('#5e4c85'),np.clip(.55*l+.6*(fi-.5)+.2,0,1)); c=lerp(c,lerp(L('#5c479a'),L('#8d74c4'),l2),z*.75); go(16,h,c*(.8+.2*ca)[...,None],.5,2.6,.65,.5)
def m17():  # core rock: black-brown, baked, dull glow between the blocks
    f,e,i=vor(220,34,.09); r=R(9); lev=r.random(34)[i]; fi=pn(221,14,220,1.2); gl=np.clip(1-e/.05,0,1); g_=.35+.65*sm(.35,.65,pn(222,2,6)); h=.34*sm(0,.08,e)+.22*lev+.10*(fi-.5); c=lerp(L('#2c1a15'),L('#4b2d22'),np.clip(.5*lev+.6*(fi-.5)+.2,0,1)); em=(gl**2.2*g_)[...,None]*np.array([.62,.15,.02])+(gl*g_)[...,None]*np.array([.05,.008,.001]); go(17,h,c,.85,2.2,.5,emi=em,estr=1.)
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a.isdigit()] or '1 2 3 4 9 10 11 12 13 14 15 16 17'.split():
        random.seed(int(n)); bl.reset(24)
        try: globals()['m'+n]()
        except Exception: import traceback; traceback.print_exc()
