"""Ember and Titan: calm 512 px ground textures (1 texel = 1 game unit). python3 pa_mats.py [ember_13 titan_9 ...]  (GFXOUT = output folder)"""
from pa_lib import *
G=1024; U=.5     # twice the size, then halved; heights in game units
def pn(seed,lo,hi,beta=1.6,ax=1.,ay=1.): return np.clip(noise(seed,G,G,1,1,1/lo,1/min(hi,400),beta,ax,ay)*.18+.5,0,1)
def fract(seed,n,sx,sy,warp,crack):
    f,e,i=vor(seed,n,G,warp,sx,sy); r=np.random.default_rng(seed); lev=r.random(n)[i]; pl=sum(r.uniform(-1,1,n)[i]*pn(seed+9+k,1,5,1.2) for k in range(3)); return .5*lev+.35*pl,sm(0,crack,e),lev
def out(n,h,col,calm,mean=None,glow=None,emi=None,con=1.05,sat=1.05,gain=1.,**k):
    c=srgb(shade(h.astype(np.float32),col,U,emi=emi,**k))*255; a=np.asarray(Image.fromarray(np.clip(c,0,255).astype(np.uint8)).resize((512,512),Image.BOX)).astype(np.float32)
    lo=gf(a,(55,55,0),mode='wrap'); a=a-(lo-a.mean((0,1)))*.8; m=a.mean((0,1)); q=np.full(a.shape[:2],calm)[...,None]
    if glow is not None: q=q+(1-calm)*glow[::2,::2,None]     # glowing veins keep their strength
    a=m+(a-m)*q; w=np.tile(np.clip(a,0,255).astype(np.uint8),(3,3,1)); im=grade(Image.fromarray(w),con,sat,35,gain).convert('RGB').crop((512,512,1024,1024)); im.save(OUT+n.replace('_','_mat_')+'.png')
    a=np.asarray(im).reshape(-1,3); L_=a.mean(1); q=lambda lo,hi:'#%02x%02x%02x'%tuple(int(z) for z in a[(L_>=np.percentile(L_,lo))&(L_<=np.percentile(L_,hi))].mean(0)); c=[q(20,80),q(5,20),q(82,96)]; MC[n]=c; print(n,c,flush=True)
MC={}
def rock(n,seed,a,b,cells=20,sx=1.,sy=1.35,calm=.6,rust=None,vein=None,**k):
    """big calm slabs with fine cracks"""
    A,ca,l=fract(seed,cells,sx,sy,.10,.012); B,cb,l2=fract(seed+9,cells*5,sx,sy*1.1,.05,.010); fi=pn(seed+5,16,300,1.15); soft=sm(.35,.65,pn(seed+6,2,6)); h=32*A+10*B*(.5+.5*cb)*soft+4*ca+8*(fi-.5); c=lerp(lin(a),lin(b),np.clip(.5*l+.25*l2+.7*(fi-.5)+.12,0,1))
    if rust: c=lerp(c,lin(rust),.5*sm(.56,.75,pn(seed+7,2,24,1.5)))
    if vein: v=np.abs(pn(seed+8,2,26,1.7)-.5); c=lerp(c,lin(vein),.6*(1-sm(.0,.012,v))*sm(.5,.62,pn(seed+3,2,5)))
    out(n,h,c*(.66+.34*ca)[...,None],calm,spec=.04,**k)
def sand(n,seed,a,b,calm=.75,bands=6,peb=(),**k):
    """wind-laid sand: broad soft beds, fine laminae"""
    y,x=np.mgrid[0:G,0:G]/G; w=y+.035*np.sin(2*np.pi*x+1)+.09*(pn(seed,1,5)-.5); r=np.random.default_rng(seed); bd=sum(q*np.sin(2*np.pi*(f*w+r.random())) for f,q in((bands,.8),(bands*2+1,.5),(bands*5,.28))); gr=pn(seed+2,60,400,.1); lo=pn(seed+3,2,8); h=2.2*bd+1.7*(gr-.5)+12*(lo-.5); c=lerp(lin(a),lin(b),np.clip(.5+.28*bd+.55*(gr-.5),0,1)); stones(h,c,26,3,11,[a,b],seed+1,hk=.8); out(n,h,c,calm,**k)
def ash(n,seed,a,b,st,calm=.7,**k):
    lo=pn(seed,2,16,1.5); fi=pn(seed+1,24,300,.8); _,e,i=vor(seed+2,150,G,.04); h=20*lo+3*sm(0,.02,e)*sm(.4,.6,pn(seed+3,2,6))+4.5*fi; c=lerp(lin(a),lin(b),np.clip(.55*lo+.6*fi-.05,0,1)); t=stones(h,c,44,6,26,st,seed+4); stones(h,c,150,2,6,st,seed+5,1.,taken=t); out(n,h,c,calm,**k)
def magma(n,seed,a,b,cells=13,wide=1.,gate=(.47,.62),calm=.65,hot=(1.,.50,.10),red=(.9,.10,.005),glow=1.,**k):
    f,e,i=vor(seed,cells,G,.12); _,e2,i2=vor(seed+1,cells*5,G,.07); r=np.random.default_rng(seed); g_=sm(*gate,pn(seed+2,2,5)); wd=(.005+.012*pn(seed+3,3,12))*wide; vein=(1-sm(wd*.35,wd,e))*(.04+.96*g_); fine=(1-sm(.002,.007,e2))*g_*.35; fi=pn(seed+4,16,300,1.05); lev=r.random(cells)[i]; l2=r.random(cells*5)[i2]; vv=np.clip(np.maximum(vein,fine),0,1)
    h=20*sm(0,.05,e)+11*lev+5*l2*sm(0,.014,e2)+7*(fi-.5); c=lerp(lin(a),lin(b),np.clip(.3*l2+.35*lev+.7*(fi-.5)+.2,0,1)); near=np.clip(1-e/.06,0,1)**2*g_; em=(vv[...,None]*lerp(red,hot,sm(.6,1.,vv))+near[...,None]*np.array(red)*.16)*glow; out(n,h,c,calm,emi=em,glow=np.clip(gf(vv,3,mode='wrap')*1.6+near*.6,0,1),**k)
def tar(n,seed,a,b,calm=.75,**k):
    """tar and coal-like tholin: dark, softly glossy folds"""
    y,x=np.mgrid[0:G,0:G]/G; w=y+.05*np.sin(2*np.pi*x)+.20*(pn(seed,1,5)-.5); f=.5+.5*np.sin(2*np.pi*(7*w+.8*pn(seed+1,1,6))); f2=.5+.5*np.sin(2*np.pi*(17*w+pn(seed+4,1,6))); fi=pn(seed+2,20,300,1.1); h=8*f**1.5+2.2*f2+14*pn(seed+3,2,7)+3*(fi-.5); out(n,h,lerp(lin(a),lin(b),np.clip(.45*f+.5*fi,0,1)),calm,spec=.10,gloss=14,**k)
def ice(n,seed,a,b,dust,calm=.65,**k):
    A,ca,l=fract(seed,16,1,1.2,.12,.010); fi=pn(seed+1,14,260,1.2); v=np.abs(pn(seed+2,2,18,1.8)-.5); q=(1-sm(0,.014,v))*sm(.42,.6,pn(seed+3,2,6)); d=sm(.52,.78,pn(seed+4,2,14,1.5)); h=24*A+3*ca+5*pn(seed+5,3,12)+3*(fi-.5); c=lerp(lerp(lin(a),lin(b),np.clip(.5*l+.6*(fi-.5)+.3+.35*q,0,1)),lin(dust),.55*d); out(n,h,c,calm,spec=.10,gloss=18,sun=(1.2,1.08,.9),sky=(.42,.48,.56),**k)
def pebbles(n,seed,a,b,cs,calm=.62,**k):
    h=8*pn(seed,3,30); c=lerp(lin(a),lin(b),pn(seed+1,8,160,1.)); t=stones(h,c,90,32,84,cs,seed+2,1.6,.80,.25,ang=5); stones(h,c,320,10,30,cs,seed+3,1.,.74,.25,ang=5,taken=t); out(n,h,c,calm,**k)
J=dict(
 # Ember: soot and ash on top, oxblood rock below, more and more fire towards the core
 ember_13=lambda n:ash(n,200,'#352c2d','#77655f',['#3a3132','#5a4b49','#7a4a38']),
 ember_11=lambda n:sand(n,210,'#74331f','#a65a3c',calm=.55),
 ember_9=lambda n:rock(n,220,'#211d25','#4c424c',24,1,1.1),
 ember_4=lambda n:rock(n,230,'#55312c','#946151',20,1,1.5,rust='#a8593a'),
 ember_15=lambda n:magma(n,240,'#33262a','#6a4843',wide=.8,glow=.6),
 ember_10=lambda n:rock(n,250,'#341b22','#6f3c3e',18,.7,2.,vein='#a0583e'),
 ember_17=lambda n:magma(n,260,'#2e1412','#60301f',11,1.7,(.36,.55),glow=.75),
 # Titan: tholin sand, tar and ice; cold blue-grey ice rock deep down
 titan_11=lambda n:sand(n,310,'#855a2c','#b98a4c',bands=5,calm=.55),
 titan_9=lambda n:tar(n,320,'#1e1714','#4e3e32'),
 titan_12=lambda n:ice(n,330,'#8399a4','#c3d1d6','#b89062'),
 titan_13=lambda n:ash(n,340,'#4d4240','#8d7c70',['#b4c0c4','#d5dde0','#6a5648']),
 titan_3=lambda n:pebbles(n,350,'#5d3f22','#86602f',['#a8906c','#93989a','#977345','#83715f','#a08258'],calm=.42),
 titan_4=lambda n:rock(n,360,'#5a4a3e','#9a8169',20,1,1.5,rust='#b8803e'),
 titan_10=lambda n:rock(n,370,'#2c3a42','#5f737a',18,.7,2.,vein='#b9d0d4',rust='#7a6248'),
 titan_16=lambda n:rock(n,380,'#4a3350','#8a6484',20,1,1.2,vein='#e8b060',rust='#a8704a'),
 titan_17=lambda n:magma(n,390,'#241a1c','#54403a',11,1.5,(.38,.56),hot=(1.,.62,.18),red=(.8,.22,.03),glow=.65),
)
if __name__=='__main__':
    for n in sys.argv[1:] or J:
        try: J[n](n)
        except Exception: import traceback; traceback.print_exc()
    f=OUT+'mcol.json'; o=json.load(open(f)) if os.path.exists(f) else {}; o.update(MC); json.dump(o,open(f,'w'))
