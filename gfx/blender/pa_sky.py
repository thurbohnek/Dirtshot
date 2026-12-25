"""Ember and Titan: skies (390x844) and clouds (from the Terra cloud pictures, re-lit and re-coloured)"""
from pa_lib import *
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','img','terra','')
def sky(name,ks,bands,seed):
    y=np.linspace(0,1,844)[:,None]; hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float); s=np.dstack([np.interp(y,[k[0] for k in ks],[hx(k[1])[c] for k in ks])*np.ones((1,390)) for c in range(3)])
    for q,(cy,wd,col,al,st,lo,thr) in enumerate(bands):     # layers of streaky dust or smoke
        n=noise(seed+q,844,780,1.,.92,1/lo,1/150,1.8,1.,st)[:,:390]; w=np.clip(n*.32+.5-thr,0,1)*np.exp(-((y-cy)/wd)**2)*al; w=gf(w,1.2); s=s*(1-w[...,None])+hx(col)*w[...,None]
    s=s+np.random.default_rng(1).uniform(-1.,1.,(844,390,1)); Image.fromarray(np.clip(s,0,255).astype(np.uint8)).save(OUT+name+'_sky.png')
sky('ember',[(0,'#40242f'),(.14,'#5e303a'),(.30,'#8f4640'),(.44,'#c0684e'),(.55,'#dd9168'),(.64,'#eab184'),(1,'#d79a74')],[(.10,.13,'#2c1a22',.75,.22,1.5,.35),(.27,.10,'#4d2a30',.65,.16,2,.45),(.36,.07,'#f0a070',.45,.12,3,.5),(.48,.05,'#7e4440',.38,.10,3,.5)],3)
sky('titan',[(0,'#8a5a2a'),(.16,'#a87236'),(.34,'#c99348'),(.50,'#e0b268'),(.62,'#ecc786'),(1,'#e2b878')],[(.14,.16,'#7a4e26',.42,.13,1.2,.4),(.30,.09,'#e4b468',.40,.09,1.5,.45),(.42,.07,'#b07c3c',.35,.08,2,.45),(.55,.07,'#f6dba6',.40,.08,2,.45)],9)
def clouds(name,lo,hi,under,alpha,flat,blur=0):
    for i in range(3):
        a=np.asarray(Image.open(T+f'terra_cloud_{i}.webp').convert('RGBA')).astype(np.float32)/255; L=a[...,:3].mean(-1); L=np.clip((L-.62)/.38,0,1); y=np.mgrid[0:a.shape[0],0:a.shape[1]][0]/a.shape[0]; hx=lambda h:np.array([int(h[k:k+2],16) for k in(1,3,5)])/255; al=a[...,3]
        c=hx(lo)*(1-L[...,None])+hx(hi)*L[...,None]; u=np.clip((y-.45)/.4,0,1)[...,None]*(1-L[...,None]*.5)*.6; c=c*(1-u)+hx(under)*u; n=noise(40+i,256,512,1,2,.5,.02,1.8); al=np.clip(al*(1+.18*n)-.04,0,1)*alpha
        if blur: al=gf(al,blur); 
        im=Image.fromarray((np.clip(np.dstack([c,al]),0,1)*255).astype(np.uint8),'RGBA')
        if flat<1: h=int(256*flat); q=Image.new('RGBA',(512,256),(*[int(255*v) for v in hx(lo)],0)); q.paste(im.resize((512,h),Image.LANCZOS),(0,(256-h)//2)); im=q.crop((0,(256-h)//2,512,(256+h)//2))
        im.save(OUT+f'{name}_cloud_{i}.png')
clouds('ember','#33222a','#8d6660','#c2603c',.86,1.)      # smoke, lit from below by the lava
clouds('titan','#a9793f','#f0cf96','#c08a48',.60,.45,3.5)   # flat methane haze banks
