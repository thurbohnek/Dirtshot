"""Ember and Titan: the ground's edge seen from the side (512x64, ground line y=22, seamless) and the lava picture (512x256, surface at the top)"""
from pa_lib import *
S=3; H,W=64*S,512*S; Y,X=np.mgrid[0:H,0:W]; YY=Y/S; TOP=22.
def n1(seed,a,b,beta=1.2): return noise(seed,8,W,8,512,a,b,beta)[0]
def n2(seed,a,b,beta=1.5,ax=1.,ay=1.): return noise(seed,H*2,W,128,512,a,b,beta,ax,ay)[:H]
def strip(name,ca,cb,seed,rough=1.,depth=15.,fray=5.,soft=2.,st=(),drips=0,spec=0.,gloss=20,edge=1.2,rise=0.,top=None,emi=None,lam=0,calm=.9,sun=(1.32,1.16,.92),sky=(.44,.46,.52)):
    """a rounded lip of ground: top edge near y=22, ragged lower edge; stones pressed in; optional pale crust on top"""
    yt=TOP-rise+edge*n1(seed,60,6)*.6+edge*.35*n1(seed+1,8,1.5,.6); yb=TOP+depth+fray*n1(seed+2,60,9 if soft>3 else 5,1.4)
    if drips:
        r=np.random.default_rng(seed); x=np.arange(W)/S; d=np.zeros(W)
        for _ in range(drips): c=r.random()*512; w=r.uniform(1.4,3.6); l=r.uniform(5,21); q=np.abs((x-c+256)%512-256)/w; d=np.maximum(d,l*np.clip(1-q**2.6,0,1)**.5)
        yb=yb-3+d
    u=np.clip((YY-yt)/np.maximum(yb-yt,1),0,1); bulge=np.sin(np.pi*np.clip(u*.92+.10,0,1))**.6*6; h=bulge+rough*(1.0*n2(seed+3,16,3)+.35*n2(seed+4,3,.7,1.)); t=np.clip(.5+.2*n2(seed+5,24,1.5)+.10*n2(seed+6,2,.6,.6)-.25*u+(.16*np.sin(u*22+1.2*n2(seed+7,40,8)) if lam else 0),0,1); c=lerp(lin(ca),lin(cb),t); pts=[]
    zone=np.clip(1-np.abs(YY-(TOP+depth*.42))/(depth*.42),0,1)
    h=h*S; c=np.ascontiguousarray(c)
    for n,a,b,cols in st: stones(h,c,n,a*S,b*S,cols,seed+8+len(pts),1.6,.72,.30,zone=zone,taken=pts)
    al=sm(-.5,.5,(YY-yt)*1.)*(1-sm(-soft,soft,YY-yb)); m=stone_top(h,YY,yt); al=np.maximum(al,m)
    if top: q=1-sm(1.6,4.2,YY-yt+1.2*n2(seed+9,10,2)); c=lerp(c,lin(top),q*.9); h=h+q*2.4*S
    e=None
    if emi: v=np.abs(n2(seed+11,40,4,2.)); g=(1-sm(.0,emi,v))*sm(.0,.9,n2(seed+12,60,14))*sm(1.,4.,YY-yt); e=g[...,None]*lerp((.85,.08,.005),(1.,.42,.06),g)+(np.exp(-(v/.35)**2)*sm(.0,.9,n2(seed+12,60,14))*.06)[...,None]*np.array([1.,.15,.02])
    C=srgb(shade(np.pad(h,((S*8,S*8),(0,0)),mode='edge').astype(np.float32),np.pad(c,((S*8,S*8),(0,0),(0,0)),mode='edge'),1.,wrapy=False,spec=spec,gloss=gloss,maxd=30,steps=24,sun=sun,sky=sky,emi=None if e is None else np.pad(e,((S*8,S*8),(0,0),(0,0)))))[S*8:-S*8]
    C=C*(1-.35*sm(.35,1.,u))[...,None] if not emi else C; mm=C[al>.5].mean(0); C=mm+(C-mm)*calm; P=np.dstack([C*al[...,None],al]).reshape(64,S,512,S,4).mean((1,3)); a=P[...,3]; o=grade(Image.fromarray((np.clip(np.dstack([P[...,:3]/np.maximum(a,1e-3)[...,None],a]),0,1)*255+.5).astype(np.uint8),'RGBA'),1.06,1.05,40); o.save(OUT+name+'.png'); print(name)
def stone_top(h,YY,yt): return 0.
E_=dict(sun=(1.35,1.12,.84),sky=(.40,.38,.42)); T_=dict(sun=(1.3,1.08,.76),sky=(.50,.46,.38))
strip('ember_turf_b0','#3b3132','#8b7a72',21,1.,15,4,2.,[(22,3,6.5,['#4a3d3b','#6a5550','#7b4a38']),(60,1.2,2.6,['#3b3132','#77655e'])],top='#978880',**E_)
strip('ember_turf_b1','#7c3823','#b8683f',22,.40,15,1.6,7.,[(10,1.5,3,['#a85a3a','#c98a62'])],top='#cf8a5c',lam=1,**E_)
strip('ember_turf_b2','#2d272a','#6b5c58',23,.8,17,3,1.5,[(46,5,10,['#3a3234','#5b4d4a','#4a3f40']),(60,2,4,['#3a3234','#6a5a55'])],emi=.10,**E_)
strip('ember_turf_b3','#2a2325','#5e4c47',24,1.5,16,6,1.5,[(20,3,7,['#33292a','#574541'])],emi=.20,**E_)
strip('titan_turf_b0','#855a2c','#c0904e',31,.40,15,1.6,7.,[(8,1.5,3,['#a87a48','#d8b078'])],top='#d9b073',lam=1,**T_)
strip('titan_turf_b1','#140e0c','#352821',32,.8,12,3,1.,[(8,2,4,['#4a3a2e','#6d5743'])],drips=30,spec=.45,gloss=24,top='#54402f',**T_)
strip('titan_turf_b2','#7f9caa','#d3e0e4',33,.8,13,3,1.2,[(30,3,8,['#a9c0ca','#dbe6ea','#c9a67a'])],drips=14,spec=.15,gloss=18,top='#f1f5f4',**T_)
strip('titan_turf_b3','#443934','#8d7969',34,1.1,16,5,1.8,[(30,3,8,['#5a4a42','#8a7668','#b9c4c6'])],top='#dfe8e9',**T_)
# mountain slopes (<id>_turf_m)
strip('ember_turf_m','#4a2c28','#8a5c4e',25,1.3,16,5,2.,[(34,4,9,['#5a3a34','#7d5449','#4a3230'])],top='#93695a',**E_)
strip('titan_turf_m','#54412f','#94775a',35,1.3,16,5,2.,[(34,4,9,['#6d5642','#8f7860','#5c4838'])],top='#b8925e',**T_)
def lava():
    G,Wd=512,1024; ny=G; x=np.arange(Wd)/2; Yy=np.mgrid[0:G,0:Wd][0]/2; f,e,i=vor(5,46,G,.10,2.,1.35,Wd); r=np.random.default_rng(6); n=lambda s,a,b,be=1.6,ay=1.:noise(s,G,Wd,256,512,a,b,be,1.,ay)
    keep=(r.random(46)[i]<.48); crust=sm(.030,.055,e+.012*n(1,30,3))*keep*sm(8,26,Yy); h=(crust*7+1.6*n(2,20,2)*crust+.6*n(3,40,6)).astype(np.float32); d=Yy/256; heat=np.clip(1.06-.85*d+.10*n(4,90,14,2.,.4)-.10*(1-sm(0,.05,e)),0,1); L=lerp(lerp(lin('#5e1206'),lin('#d93c0c'),sm(0,.45,heat)),lin('#ff9a2c'),sm(.45,.95,heat)); L=lerp(L,lin('#ffd877'),(1-sm(0,9,Yy+1.5*n(7,40,6)))*.8); c=lerp(lin('#1c1112'),lin('#4a3230'),np.clip(.5+.25*n(5,8,1),0,1)); s=shade(h,c,.5,spec=.03,maxd=20,steps=16); rim=np.exp(-((e-.040)/.012)**2)*keep; C=lerp(L,s+lin('#ff5a14')*.10*(1-d)[...,None],crust*.92)+rim[...,None]*lin('#ff7a1c')*.25*(1-d)[...,None]; C=srgb(C); im=Image.fromarray((np.clip(C,0,1)*255).astype(np.uint8)).resize((512,256),Image.BOX); im.save(OUT+'ember_lava.png'); print('lava')
lava()
