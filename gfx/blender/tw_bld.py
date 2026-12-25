"""Gemini's buildings: the shared observatory, radar, silo and rig in violet metal and pale stone. python3 tw_bld.py [folder with bld_*.webp]"""
import numpy as np, sys, os
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); S=(sys.argv[1] if len(sys.argv)>1 else H+'/../img/core')+'/'; hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],float)
for src,dst,c,k in(('bld_obs_1','bld_obs',('#3d2c70','#9d86cc','#f3ebff'),.8),('bld_radar','bld_radar',('#372c5e','#a99bd0','#f8f3ff'),.55),('bld_silo','bld_silo',('#291c50','#7862b0','#d4c4f6'),.85),('bld_rig','bld_rig',('#2a1e50','#7a68ac','#d8c8f8'),.7)):
    a=np.asarray(Image.open(S+src+'.webp').convert('RGBA')).astype(float).copy(); l=a[...,:3].mean(-1); m=a[...,3]>120; lo,mid,hi=np.percentile(l[m],[4,50,96]); t=np.where(l<mid,(l-mid)/(mid-lo),(l-mid)/(hi-mid)).clip(-1.15,1.1)[...,None]; q=[hx(v) for v in c]; o=np.where(t<0,q[1]+(q[1]-q[0])*t,q[1]+(q[2]-q[1])*t)
    r,g,b=a[...,0],a[...,1],a[...,2]
    if dst=='bld_obs': dome=((g>r+18)&(b>r+5))[...,None]; o=np.where(dome,a[...,:3]*[.95,1.,1.08],o)   # the jade dome stays
    keep=((b>r+40)|((r>170)&(g>120)&(b<90)))[...,None]; kk=np.where(keep,.15,k); a[...,:3]=a[...,:3]*(1-kk)+o*kk; Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').save(H+f'/../img/gemini/gemini_{dst}.webp',quality=86,method=5)
