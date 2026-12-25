"""space area: numpy noise + shading helpers (no Blender needed)"""
import numpy as np, cv2, os
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree
OUT=os.environ.get('GFXOUT','/tmp/sp/out')+'/'; os.makedirs(OUT,exist_ok=True)
hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)/255
G=cv2.GaussianBlur
def norm(a): a=a-a.min(); return a/max(1e-9,a.max())
def st(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def ramp(t,stops):
    """stops [(pos,'#hex')]"""
    p=[s[0] for s in stops]; c=np.array([hx(s[1]) for s in stops]); return np.stack([np.interp(t,p,c[:,k]) for k in range(3)],-1).astype(np.float32)
def mix(a,b,t): t=t[...,None] if np.ndim(t)==a.ndim-1 else t; return a*(1-t)+b*t
def fft2(seed,w,h,beta=2.,lo=1.,hi=1e9,ax=1.,ay=1.):
    """seamless power-law noise, 0..1 (mean .5). lo/hi = waves per picture; ax/ay stretch"""
    r=np.random.default_rng(seed); f=np.fft.rfft2(r.standard_normal((h,w))); ky=np.fft.fftfreq(h)*h*ay; kx=np.fft.rfftfreq(w)*w*ax; k=np.hypot(ky[:,None],kx[None]); a=np.where((k>=lo)&(k<=hi),np.maximum(k,1e-3)**(-beta/2-.5),0); n=np.fft.irfft2(f*a,(h,w)); n=(n-n.mean())/n.std(); return (.5+n*.2).astype(np.float32)
def warp(img,dx,dy):
    h,w=img.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); return cv2.remap(img.astype(np.float32),(x+dx)%w,(y+dy)%h,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def worley(seed,n,w,h,k=2,jx=1.):
    """seamless cell distances: d1,d2,id"""
    r=np.random.default_rng(seed); p=r.random((n,2))*[w,h]
    for _ in range(3): # relax a little
        q=np.concatenate([p+[a*w,b*h] for a in(-1,0,1) for b in(-1,0,1)]); s=r.random((n*30,2))*[w,h]; i=cKDTree(q).query(s)[1]; i%=n
        d=(s-p[i]+[w/2,h/2])%[w,h]-[w/2,h/2]; c=np.stack([np.bincount(i,d[:,j],n) for j in(0,1)],1)/np.maximum(1,np.bincount(i,minlength=n))[:,None]; p=(p+c*.6)%[w,h]
    q=np.concatenate([p+[a*w,b*h] for a in(-1,0,1) for b in(-1,0,1)]); y,x=np.mgrid[0:h,0:w]; d,i=cKDTree(q).query(np.stack([x.ravel()+.5,y.ravel()+.5],1),k=k)
    return [d[:,j].reshape(h,w).astype(np.float32) for j in range(k)]+[(i[:,0]%n).reshape(h,w)]
def wblur(a,s):
    k=int(s*3)+2; b=cv2.copyMakeBorder(a.astype(np.float32),k,k,k,k,cv2.BORDER_WRAP); return G(b,(0,0),s)[k:-k,k:-k]
def shade(h,k,L=(-.55,-.6,.58)):
    """lambert of a seamless height map (px units)"""
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))/2*k; gy=(np.roll(h,-1,0)-np.roll(h,1,0))/2*k; n=1/np.sqrt(gx*gx+gy*gy+1); L=np.array(L)/np.linalg.norm(L); return np.clip((-gx*L[0]-gy*L[1]+L[2])*n,0,1.4)
def splat(h,x,y,stamp,mode='add'):
    """stamp a small height picture, wrapping"""
    s=stamp.shape[0]; H,W=h.shape; ys=(np.arange(s)+int(y)-s//2)%H; xs=(np.arange(s)+int(x)-s//2)%W; ix=np.ix_(ys,xs)
    h[ix]=np.maximum(h[ix],stamp) if mode=='max' else h[ix]+stamp
def disc(n):
    y,x=(np.mgrid[0:n,0:n]+.5)/n*2-1; return np.hypot(x,y).astype(np.float32),x.astype(np.float32),y.astype(np.float32)
def crater(r,d=1.,rim=.35):
    n=int(r*3.2)|1; q,_,_=disc(n); q=q*1.6; return (np.where(q<1,(q*q-1)*d+rim*d,0)+np.where(q>=1,rim*d*np.exp(-((q-1)/.16)**1.2),0)).astype(np.float32)*r
def save(name,a,alpha=None,q=None,size=None):
    """float rgb 0..1 (+alpha) -> webp in OUT"""
    from PIL import Image
    a=np.clip(a,0,1)
    if alpha is not None: a=np.dstack([a,np.clip(alpha,0,1)])
    im=Image.fromarray((a*255+.5).astype(np.uint8),'RGB' if a.shape[2]==3 else 'RGBA')
    if size: im=im.resize(size,Image.LANCZOS)
    im.save(OUT+name+'.webp',quality=q or 80,method=6); print(f'{name:16} {im.size} {os.path.getsize(OUT+name+".webp")//1024} KB',flush=True)
# --- 3D noise for globes
class N3:
    def __init__(s,seed): s.r=np.random.default_rng(seed); s.g=s.r.random((40,40,40)).astype(np.float32)
    def v(s,p,f,o=0): q=(p*f+20+o*7.3)%40; return map_coordinates(s.g,[q[...,2],q[...,1],q[...,0]],order=3,mode='grid-wrap',prefilter=False)
    def fbm(s,p,f,o=5,g=.5): return sum(s.v(p,f*2.03**i,i)*g**i for i in range(o))/sum(g**i for i in range(o))
    def ridge(s,p,f,o=4,g=.5): return sum((1-np.abs(s.v(p,f*2.03**i,i+3)*2-1)*2.2)*g**i for i in range(o))/sum(g**i for i in range(o))
def sphere(n):
    y,x=((np.mgrid[0:n,0:n]+.5)/n*2-1).astype(np.float32)*1.006; r=np.hypot(x,y); z=np.sqrt(np.clip(1-r*r,0,1)); return x,y,z,r,np.stack([x,y,z],-1)
def lit(h,k,z,x,y,L=(-.5,-.55,.67),amb=.16):
    """shade a globe with relief h"""
    gx=cv2.Sobel(h.astype(np.float32),-1,1,0,ksize=3,scale=1/8)*k; gy=cv2.Sobel(h.astype(np.float32),-1,0,1,ksize=3,scale=1/8)*k; m=np.clip(z*4,0,1); n=np.stack([x-gx*m,y-gy*m,z+1e-3],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); L=np.array(L)/np.linalg.norm(L); return amb+(1-amb)*np.clip((n@L).astype(np.float32)*1.18+.06,0,1.25)
def globe(name,rgb,r,size,q=80,edge=1.):
    n=rgb.shape[0]; a=np.clip((edge-r)*n/2/1.2+.5,0,1); save(name,rgb,a,q,(size,size))
