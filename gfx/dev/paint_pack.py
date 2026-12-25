#!/usr/bin/env python3
"""Packs the drills and their paint data (area "paint").  python3 gfx/dev/paint_pack.py <dir with drill_*.png, turn_*.png> <dir with passes from paint_pass.py>
 core: drill_<k>.webp  the still hull once + the parts that move x 12 frames (cfg "kd": f=[x,y,w,h] of the frame, d=[[x,y,w,h, sx,sy,cols],...] moving parts)
       pm_<k>.webp     paint data of the hull: P Q A1 A2 W Z as grey tiles, 3 per row (cfg "kd".m=[x,y,w,h])
       drills.webp     small picture of every type, 7 per row, 176x88
 shop: turn_<k>.webp   24 views; pt_<k>.webp paint data of the views (cfg "kt": m=[cw,ch, [x,y] x 24])"""
import sys,os,io,json,glob,numpy as np,cv2
from PIL import Image
SRC,PAS=sys.argv[1]+'/',sys.argv[2]+'/'; R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); C=R+'/gfx/img/core/'; S=R+'/gfx/img/shop/'
KEYS=['std','heavy','light','bomb','scrap','scan','magnet','glider','twin','mole','laser','split','rail','comet']; MULTI=dict(scan=30,bomb=30)
rd=lambda f,m='RGBA':np.asarray(Image.open(f).convert(m)); tot={}
def save(a,f,q,aq=80):
    a=np.asarray(a); a=a.copy()
    if a.ndim==3: Image.fromarray(a).save(f,quality=q,alpha_quality=aq,method=6)
    else: Image.fromarray(np.dstack([a]*3)).save(f,quality=q,method=6)
    n=os.path.basename(f).split('_')[0]; tot[n]=tot.get(n,0)+os.path.getsize(f)
def bleed(a):
    """spread colour under the transparent area, so the soft edge has no dark rim and packs smaller"""
    a=a.copy(); m=a[...,3]>10; k=np.ones((3,3),np.uint8); c=a[...,:3]*m[...,None]; c=c.astype(np.uint8); w=m.astype(np.uint8)
    for _ in range(4): c2=cv2.dilate(c,k); w2=cv2.dilate(w,k); n=(w2>0)&(w==0); c[n]=c2[n]; w=w2
    a[...,:3]=np.where((w>0)[...,None],c,0); a[...,3][a[...,3]<4]=0; return a
def boxes(d,t):
    m=(d>t).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); m=cv2.dilate(m,np.ones((13,13),np.uint8)); n,_,st,_=cv2.connectedComponentsWithStats(m)
    b=[[int(x),int(y),int(x+w),int(y+h)] for x,y,w,h,a in st[1:] if a>220]; go=True
    while go:   # merge boxes that touch
        go=False
        for i in range(len(b)):
            for j in range(i+1,len(b)):
                p,q=b[i],b[j]
                if p[0]<q[2] and q[0]<p[2] and p[1]<q[3] and q[1]<p[3]: b[i]=[min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3])]; b.pop(j); go=True; break
            if go: break
    return b
def fill(v,m):
    """grey tile: values outside the mask are filled smoothly from the edge, so nothing rings and it packs small"""
    m8=(m<=0).astype(np.uint8)
    if m8.all(): return v*0
    _,lab=cv2.distanceTransformWithLabels(m8,cv2.DIST_L2,3,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.where(m8==0); lut=np.zeros(lab.max()+1,v.dtype); lut[lab[ys,xs]]=v[ys,xs]; f=lut[lab]
    return np.where(m8>0,cv2.blur(f,(9,9)),v)
def passes(k,w):
    P,Q=rd(f'{PAS}{k}_{w}_P.png'),rd(f'{PAS}{k}_{w}_Q.png'); D_=rd(f'{PAS}{k}_{w}_D.png').astype(float); Z=rd(f'{PAS}{k}_{w}_Z.png'); al=D_[...,3:]/255; g=lambda a:np.asarray(Image.fromarray(a).convert('L'))
    D=(D_[...,:3]*al+.5).astype(np.uint8); A1,A2,W=D[...,0],D[...,1],D[...,2]; A1=np.where(A1<8,0,A1); A2=np.where(A2<8,0,A2); cov=np.maximum(A1,A2); ins=cv2.erode((cov>120).astype(np.uint8),np.ones((2,2),np.uint8))
    return dict(P=fill(g(P),ins),Q=fill(g(Q),ins),A1=A1.astype(np.uint8),A2=A2.astype(np.uint8),W=np.where(cov>60,W,0).astype(np.uint8),Z=cv2.medianBlur(fill(Z[...,0],ins),3)),cov
kd={}; kt={}; TH=np.zeros((176,176*7,4),np.uint8)
for i,k in enumerate(KEYS+['mini']):
    f=f'{SRC}drill_{k}.png'; f=f if os.path.exists(f) else f'{PAS}drill_{k}.png'
    if not os.path.exists(f): print('no',f); continue
    a=rd(f).reshape(12,256,512,4); pm=a.astype(int); pm[...,:3]=pm[...,:3]*pm[...,3:]//255; d=(pm.max(0)-pm.min(0)).max(-1); al=a[...,3].max(0)>6; ys,xs=np.where(al); fx,fy=int(xs.min())-2,int(ys.min())-2; fw,fh=int(xs.max())+3-fx,int(ys.max())+3-fy; fw+=fw%2; fh+=fh%2
    B=[[max(fx,b[0]),max(fy,b[1]),min(fx+fw,b[2]),min(fy+fh,b[3])] for b in boxes(d,MULTI.get(k,20))]
    h=np.median(a,axis=0).astype(np.uint8)
    if k in KEYS: t=cv2.resize(bleed(a[0]).astype(np.uint8),(176,88),interpolation=cv2.INTER_AREA); j=KEYS.index(k); TH[j//7*88:j//7*88+88,j%7*176:j%7*176+176]=t
    # hull with holes where parts move; holes keep the hull's colours just inside the edge out of the way
    for b in B: h[b[1]:b[3],b[0]:b[2]]=0
    W=max(fw,512); rows=[[h[fy:fy+fh,fx:fx+fw],0,0]]; y=fh+2; dy=[]; sh=[]; shelf=[0,y,0]
    for b in sorted(B,key=lambda b:b[1]-b[3]):
        w,hh=b[2]-b[0],b[3]-b[1]; cols=min(12,max(1,W//(w+2))); ry=y; dy.append([b[0]-fx,b[1]-fy,w,hh,0,ry,cols])
        for n in range(12): sh.append((a[n,b[1]:b[3],b[0]:b[2]],(n%cols)*(w+2),ry+n//cols*(hh+2)))
        y=ry+-(-12//cols)*(hh+2)
    s=np.zeros((y,W,4),np.uint8); s[:fh,:fw]=h[fy:fy+fh,fx:fx+fw]
    for p,x0,y0 in sh: s[y0:y0+p.shape[0],x0:x0+p.shape[1]]=p
    save(bleed(s),f'{C}drill_{k}.webp',82,70); kd[k]={'f':[fx,fy,fw,fh],'d':dy}
    if os.path.exists(f'{PAS}{k}_play_Z.png'):
        T,cov=passes(k,'play'); ys,xs=np.where(cov>8); x0,y0=int(xs.min())-1,int(ys.min())-1; w,hh=int(xs.max())+2-x0,int(ys.max())+2-y0; w+=w%2; hh+=hh%2
        c=[T[n][y0:y0+hh,x0:x0+w] for n in ('P','Q','A1','A2','W','Z')]; save(np.vstack([np.hstack(c[:3]),np.hstack(c[3:])]),f'{C}pm_{k}.webp',80); kd[k]['m']=[x0,y0,w,hh]
    f=f'{SRC}turn_{k}.png'
    if os.path.exists(f): save(bleed(rd(f)),f'{S}turn_{k}.webp',72,60)
    if os.path.exists(f'{PAS}{k}_turn_Z.png'):
        T,cov=passes(k,'turn'); bx=[]; cw=ch=0
        for v in range(24):
            q=cov[v//6*200:v//6*200+200,v%6*320:v%6*320+320]; ys,xs=np.where(q>8); bx.append((int(xs.min())-1,int(ys.min())-1)); cw=max(cw,int(xs.max())+2-bx[-1][0]); ch=max(ch,int(ys.max())+2-bx[-1][1])
        cw+=cw%2; ch+=ch%2; bx=[[min(a_,320-cw),min(b_,200-ch)] for a_,b_ in bx]
        def st(n,z=1):
            o=np.vstack([np.hstack([T[n][v//6*200+bx[v][1]:v//6*200+bx[v][1]+ch,v%6*320+bx[v][0]:v%6*320+bx[v][0]+cw] for v in range(r*6,r*6+6)]) for r in range(4)]); return cv2.resize(o,(o.shape[1]//2,o.shape[0]//2),interpolation=cv2.INTER_AREA) if z==2 else o
        # P, A1, A2 full size below each other, then Q W / Z at half size
        z=st('Z',2); save(np.vstack([st('P'),st('A1'),st('A2'),np.hstack([st('Q',2),st('W',2)]),np.hstack([z,z*0+z.mean().astype(np.uint8)])]),f'{S}pt_{k}.webp',38); kt[k]={'m':[cw,ch,bx]}
save(TH,C+'drills.webp',82)
if os.path.exists(PAS+'fin_play_Z.png'):
    T,cov=passes('fin','play'); c=[T[n][:128,:256] for n in ('P','Q','A1','A2','W','Z')]; save(np.vstack([np.hstack(c[:3]),np.hstack(c[3:])]),C+'pm_fin.webp',80)
for p,n,v in ((C,'kd',kd),(S,'kt',kt)):
    f=p+'cfg.json'; c=json.load(open(f)) if os.path.exists(f) else {}; o=c.pop(n,{}); o.update(v); t=json.dumps(c,indent=1); one=json.dumps({n:o},separators=(',',':'))[1:-1]   # one line, first in the file
    open(f,'w').write('{\n '+one+(','+t[1:] if c else '\n}'))
print({n:v//1024 for n,v in tot.items()},'KB'); print({k:[len(v['d']),v['f']] for k,v in kd.items()})
