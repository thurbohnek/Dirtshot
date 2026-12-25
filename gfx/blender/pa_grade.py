"""small colour corrections of the rendered Ember/Titan props, after pa_props.py: python3 pa_grade.py in.png out.png name"""
import numpy as np
from PIL import Image
def fix(im,n):
    a=np.asarray(im.convert('RGBA')).astype(np.float32); c=a[...,:3]; g=c.mean(-1,keepdims=True)
    sat,gain={'ember_prop_3':(.68,(.84,.80,.80)),'titan_prop_0':(.72,(.86,.86,.86)),'titan_prop_1':(.75,(.90,.89,.88)),'titan_prop_2':(.8,(.90,.88,.86)),'titan_prop_4':(.9,(.92,.90,.88)),'titan_prop_5':(.85,(.92,.90,.88))}.get(n,(1,(1,1,1)))
    c=(g+(c-g)*sat)*np.array(gain)
    if n=='ember_prop_4': hot=np.clip((a[...,0]-200)/40,0,1)*np.clip((a[...,0]-a[...,2]-110)/50,0,1); c=c*(1-hot[...,None])+hot[...,None]*np.array([246,118,26])
    a[...,:3]=c; return Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
if __name__=='__main__':
    import sys; fix(Image.open(sys.argv[1]),sys.argv[3]).save(sys.argv[2])
