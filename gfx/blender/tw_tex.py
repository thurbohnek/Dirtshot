"""Glacia and Gemini ground: the shared 512 px textures (gfx/img/core/mat_*, or $MATSRC) recoloured; prints mcol for cfg.json"""
import numpy as np, os, json
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.environ.get('MATSRC',HERE+'/../img/core')+'/'; OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; os.makedirs(OUT,exist_ok=True)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
P={'glacia':{12:('#6ea5c8','#a3cde3','#d6ecf6'),11:('#c2d5e5','#dde9f2','#f7fbfe'),4:('#34465e','#536c88','#8099b1'),10:('#132a42','#234668','#42719a'),16:('#183a66','#2b6096','#79bfe2'),9:('#0f131c','#1f2734','#3a4658'),17:('#0f2038','#1f3c5e','#3d6790','#8ff0ff')},
   'gemini':{16:('#2d1b5e','#4c338e','#8f6ed6'),1:('#5c2c56','#8c4a80','#be82ae'),11:('#a49bc2','#c9c1df','#eeeaf8'),4:('#474166','#6a638d','#9891b6'),10:('#151f42','#263864','#48659a'),12:('#8f9fd0','#bcc8ea','#e6ecfb'),3:('#4b5470','#737d9a','#a9b2ca'),9:('#140f1e','#28203a','#463a60'),17:('#1f1040','#3b2166','#64409a','#ff9ae0')}}
CAL={12:.8,11:.75,3:.75,16:.9}
for pid,M in P.items():
    mc={}
    for m,c in M.items():
        a=np.asarray(Image.open(SRC+f'mat_{15 if m==17 else m}.webp').convert('RGB')).astype(float); l=a.mean(-1)
        if m==17: glow=np.clip((a[...,0]-a[...,2]-55)/110,0,1); l=np.where(glow>.15,np.median(l),l)
        lo,mid,hi=np.percentile(l,[2,50,98]); t=np.where(l<mid,(l-mid)/(mid-lo),(l-mid)/(hi-mid)).clip(-1.3,1.25)*CAL.get(m,.85); t=t[...,None]; k=[hx(q) for q in c]; o=np.where(t<0,k[1]+(k[1]-k[0])*t,k[1]+(k[2]-k[1])*t)
        if m==16: # facets: a cooler and a warmer sort
            sat=np.clip((a[...,2]-a[...,2].mean())/40,0,1)[...,None]; o=o+(hx('#3f86c0' if pid=='glacia' else '#6a56c8')-o)*sat*.35
        if m==17: g=np.maximum(glow,gf(glow,7,mode='wrap')*.55)[...,None]; o=o+(k[3]-o)*g*.75
        o=np.clip(o,0,255).astype(np.uint8); Image.fromarray(o).save(OUT+f'{pid}_mat_{m}.png'); v=o.reshape(-1,3); L=v.mean(1); q=lambda a_,b_:'#%02x%02x%02x'%tuple(int(z) for z in v[(L>=np.percentile(L,a_))&(L<=np.percentile(L,b_))].mean(0)); mc[str(m)]=[q(20,80),q(3,15),q(85,97)]
    if pid=='glacia': mc['1']=['#b4cadb','#8fa9be','#dbe8f1']
    json.dump(mc,open(OUT+pid+'_mcol.json','w')); print(pid,json.dumps(mc))
# mountain edge and snow cap: the ones of Terra in this world's colours (used by the mountain drawing of the Terra area)
T=os.environ.get('TERRASRC',HERE+'/../img/terra')+'/'
for pid,k,pk in(('glacia',('#24344a','#5b7390','#dcebf6'),('#8fb6d4','#cfe3f1','#fbfdff')),('gemini',('#33285a','#6d5fa0','#c9b8f0'),('#a98fd8','#d9c8f2','#fff4fc'))):
    for src,dst,c in(('terra_turf_bm','turf_bm',k),('terra_peak','peak',pk)):
        if not os.path.exists(T+src+'.webp'): print('no',src); continue
        a=np.asarray(Image.open(T+src+'.webp').convert('RGBA')).astype(float); l=a[...,:3].mean(-1); m=a[...,3]>120; lo,mid,hi=np.percentile(l[m],[3,50,97]); t=np.where(l<mid,(l-mid)/(mid-lo),(l-mid)/(hi-mid)).clip(-1.1,1.1)[...,None]; k3=[hx(q) for q in c]; a[...,:3]=np.where(t<0,k3[1]+(k3[1]-k3[0])*t,k3[1]+(k3[2]-k3[1])*t); Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').save(OUT+f'{pid}_{dst}.png')
