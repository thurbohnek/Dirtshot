"""AREA ground: raw_<m>.png (ground_mats.py) -> calm mat_<m>.webp + mcol in gfx/img/core/cfg.json.   python3 ground_post.py <rawdir> [numbers]"""
import sys,os,json,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
I=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../img/core/'); D=sys.argv[1]
# mean colour, lightness spread (0-255), saturation, how much slow light/dark drift is removed, how fast outliers are squeezed
T={1:('#694832',10,1.05,.75,2.2),2:('#a0654a',8.5,1.0,.7,2.2),3:('#7d7567',12,1.1,.75,2.2),4:('#66727f',10,1.15,.75,2.2),9:('#26272d',7,1.,.7,2.4),10:('#30545c',8.5,1.05,.75,2.2),11:('#cda567',6.5,1.,.7,2.4),12:('#a5cbdc',8,1.,.6,2.2),
   13:('#756d68',8,1.,.7,2.4),14:('#cf5a1c',22,1.05,.6,2.6),15:('#50332f',10,1.1,.75,4.5),16:('#4e4172',10,1.1,.75,2.4),17:('#3a221a',10,1.1,.75,4.)}
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32); C=json.load(open(I+'cfg.json')); mc=C['mcol']
for m,(col,sd,sat,flat,lim) in T.items():
    f=f'{D}/raw_{m}.png'
    if not os.path.exists(f) or (len(sys.argv)>2 and str(m) not in sys.argv[2:]): continue
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32); lo=np.dstack([gf(a[...,k],60,mode='wrap') for k in range(3)]); mu=a.mean((0,1)); d=a-mu-(lo-mu)*flat
    l=d@np.array([.3,.59,.11],np.float32); ch=d-l[...,None]; s=l/l.std(); s=np.where(s>0,lim*np.tanh(s/lim),2.2*np.tanh(s/2.2)); o=hx(col)*(1+(s*sd/ (hx(col)@[.3,.59,.11]))[...,None]*.85)+s[...,None]*sd*.15+ch*sat*min(1.6,sd/l.std())
    o=np.clip(o,0,255).astype(np.uint8); Image.fromarray(o).save(I+f'mat_{m}.webp',quality=90,method=6); y=o.astype(np.float32).mean(2)
    q=lambda p,r:'#%02x%02x%02x'%tuple(int(round(z)) for z in o[(y>=np.percentile(y,p))&(y<=np.percentile(y,r))].mean(0)); mc[str(m)]=['#%02x%02x%02x'%tuple(int(round(z)) for z in o.reshape(-1,3).mean(0)),q(3,18),q(84,97)]; print(m,mc[str(m)],os.path.getsize(I+f'mat_{m}.webp')//1024,'KB',round(float(y.std()),1))
json.dump(C,open(I+'cfg.json','w'),indent=1)
