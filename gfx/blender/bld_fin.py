"""finishing: crop, seamless foundation, light grey rubble, rocket flame -> gfx/img/core (webp)"""
import os,sys,re,glob,numpy as np
from PIL import Image
S=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; O=os.path.abspath(os.path.dirname(__file__)+'/../img/core')+'/'; tot=0
def sv(n,im,q=80):
    global tot; im.save(O+n+'.webp',quality=q,method=6,alpha_quality=85); z=os.path.getsize(O+n+'.webp'); tot+=z; print(f'{n:18}{str(im.size):12}{z/1024:6.1f} KB')
for f in sorted(glob.glob(S+'*.png')):
    n=os.path.basename(f)[:-4]
    if n[:4]=='raw_' or n in('tw_test','fnd_raw','bld_chunk'): continue
    im=Image.open(f).convert('RGBA')
    TN={'bld_house_0':(.86,.90),'bld_barn_0':(.84,.88),'bld_mill':(1,.90),'bld_mill_rotor':(1,.93),'bld_wheel':(.88,.92),'bld_wheel_rim':(.88,.90),'bld_wtow_0':(.88,.94),'bld_house_2':(.92,.95)}
    if n in TN: from PIL import ImageEnhance as IE; al=im.getchannel('A'); im=IE.Brightness(IE.Color(im).enhance(TN[n][0])).enhance(TN[n][1]); im.putalpha(al)
    if n[:7]=='bld_sky': from PIL import ImageEnhance as IE; al=im.getchannel('A'); im=IE.Color(im).enhance(.80); im.putalpha(al)
    sv(n,im,{'tower_top':86,'tower_rocket':86}.get(n,85))
if os.path.exists(S+'fnd_raw.png'):
    a=np.asarray(Image.open(S+'fnd_raw.png').convert('RGB')).astype(np.float32); b=a[:,24:216].copy(); t=np.linspace(0,1,24)[None,:,None]; b[:,-24:]=b[:,-24:]*(1-t)+a[:,:24]*t; sh=np.linspace(.86,.5,192)[:,None,None]; sv('bld_fnd',Image.fromarray(np.clip(b*sh,0,255).astype(np.uint8)),74)
if os.path.exists(S+'bld_chunk.png'):
    im=Image.open(S+'bld_chunk.png').convert('RGBA'); cw=im.width/8; L=Image.new('RGBA',(416,36))
    for k in range(8):
        c=im.crop((int(k*cw),0,int((k+1)*cw),im.height)); a=np.asarray(c.getchannel('A')); y,x=np.where(a>60); c=c.crop((x.min(),y.min(),x.max()+1,y.max()+1)).resize((52,36),Image.LANCZOS); q=np.asarray(c).astype(np.float32); g=q[...,:3].mean(-1); m=g[q[...,3]>120]; g=np.clip((g-m.mean())/m.std()*48+205,40,255); L.paste(Image.fromarray(np.dstack([g,g,g,q[...,3]]).astype(np.uint8),'RGBA'),(k*52,0))
    sv('bld_chunk',L,84)
h,w=160,80; y,x=np.mgrid[0:h,0:w]; v=y/h; u=(x-w/2+.5)/(w/2); wd=.42*(1-v)**.55*(1+.35*np.sin(v*3.1)); r=np.random.default_rng(1); d=np.abs(u)/np.maximum(wd,1e-3); core=np.clip(1-d*1.5,0,1)*np.clip(1-v*1.35,0,1); al=np.clip((1-d)*2.2,0,1)*np.clip((1-v)*1.6,0,1); d3=np.clip(1-v*1.1,0,1)
rgb=np.stack([np.full((h,w),255.),90+80*d3+90*core,18+30*d3+200*core],-1); dia=.12*np.sin(v*26)*np.exp(-(u/.2)**2)*(1-v); sv('tower_flame',Image.fromarray(np.clip(np.dstack([rgb+dia[...,None]*160,al*255]),0,255).astype(np.uint8),'RGBA'),80)
W={}
for f in sys.argv[1:]:
    for m in re.finditer(r"SHOT (\S+) \(.*?\) WIN (\[.*\])",open(f).read()):
        if m[1].startswith('bld_') and not m[1].startswith('bld_sky') and m[2]!='[]': W[m[1]]=eval(m[2])
if W:
    import json; p=os.path.dirname(O[:-1])+'/../../index.html'; s=open(p).read(); s,k=re.subn(r'const KBWIN = \{.*?\}; //KBWIN',lambda m:'const KBWIN = '+json.dumps(W,separators=(',',':')).replace('"','').replace('.0,',',').replace('.0]',']')+'; //KBWIN',s); assert k==1; open(p,'w').write(s)
print('total KB',tot/1024)
