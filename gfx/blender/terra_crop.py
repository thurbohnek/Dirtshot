"""cuts the hollow bottom off the snow drifts (after terra_props.py 20..24)"""
import os,numpy as np
from PIL import Image
O=os.environ.get('GFXOUT','/tmp/gfxout')+'/'
for i in range(20,25):
    f=O+f'terra_prop_{i}.png'; im=Image.open(f); a=np.asarray(im)[...,3]; n=a.shape[0]; b=n
    while b>n*.75:
        xs=np.where(a[b-1]>200)[0]
        if len(xs) and len(xs)>.97*(xs[-1]-xs[0]+1): break
        b-=1
    print(i,n,b); im.crop((0,0,im.width,b)).save(f)
