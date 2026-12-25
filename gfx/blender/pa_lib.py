"""numpy renderer for Ember and Titan: periodic height + colour fields, lit by the same sun as the Blender art (upper left, warm) with cast shadows, sky light and cavities. No Blender needed."""
import numpy as np,math,os,sys,json
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter as gf
OUT=os.environ.get('GFXOUT','/tmp/gfxout')+'/'; os.makedirs(OUT,exist_ok=True)
def lin(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16) for i in(0,2,4)])/255; return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(a): a=np.clip(a,0,1); return np.where(a<.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lerp(a,b,t): t=np.asarray(t)[...,None]; return np.asarray(a)*(1-t)+np.asarray(b)*t
def noise(seed,ny,nx,ly,lx,long,short,beta=1.6,ax=1.,ay=1.):
    """periodic noise (std 1); long..short = wavelengths in units"""
    r=np.random.default_rng(seed); kx,ky=np.meshgrid(np.fft.rfftfreq(nx,lx/nx)*ax,np.fft.fftfreq(ny,ly/ny)*ay); f=np.hypot(kx,ky); f[0,0]=1; A=np.where((f>=1/long)&(f<=1/short),f**-beta,0); h=np.fft.irfft2(np.fft.rfft2(r.standard_normal((ny,nx)))*A,s=(ny,nx)); return (h/h.std()).astype(np.float32)
def shade(h,col,u=1.,el=42,az=-140,sun=(1.32,1.16,.92),sky=(.40,.46,.56),bounce=(.05,.035,.025),spec=0.,gloss=30,rough=None,emi=None,sh=1.,wrapy=True,ao=1.,steps=44,maxd=60,tilt=None):
    """h, u = height and sample distance in the same unit; rows go DOWN the picture (textures) or AWAY from the viewer (land). az = direction to the sun in the row/col plane, -140 = up and left on a texture"""
    md='wrap'; dx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*u); dy=(np.roll(h,-1,0)-np.roll(h,1,0))/(2*u)
    if not wrapy: dy[0]=dy[1]; dy[-1]=dy[-2]
    n=1/np.sqrt(1+dx*dx+dy*dy); a=math.radians(az); e=math.radians(el); lx,ly,lz=math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e); d=np.clip((-dx*lx-dy*ly+lz)*n,0,1)
    S=np.ones_like(h)
    if sh:
        occ=np.full_like(h,-1e9); ts=np.unique(np.round(np.geomspace(1.2,maxd,steps),1))
        for t in ts:
            sx,sy=int(round(math.cos(a)*t)),int(round(math.sin(a)*t)); q=np.roll(h,(-sy,-sx),(0,1))
            if not wrapy:
                if sy>0: q[-sy:]=-1e9
                elif sy<0: q[:-sy]=-1e9
            occ=np.maximum(occ,(q-h-math.hypot(sx,sy)*u*math.tan(e))/(math.hypot(sx,sy)*u*.10+u*.8))
        S=1-sh*np.clip(occ+.35,0,1)
    A=np.ones_like(h); my='wrap' if wrapy else 'nearest'
    for s,k in((1.5,.35),(5,.4),(16,.35)): A*=1/(1+np.clip((gf(h,s,mode=(my,'wrap'))-h)/(u*s),-.12,2)*2.2*k*ao)
    L=d[...,None]*S[...,None]*np.array(sun)+A[...,None]*((.55+.45*n)[...,None]*np.array(sky)+np.array(bounce)); c=col*L
    if spec:
        hv=np.array([lx,ly,lz+1.]); hv/=np.linalg.norm(hv); q=np.clip((-dx*hv[0]-dy*hv[1]+hv[2])*n,0,1)**gloss; q=q*S; c=c+spec*(q if rough is None else q*rough)[...,None]*np.array(sun)+spec*.10*A[...,None]*(1-n)[...,None]*np.array(sky)*4
    if emi is not None: c=c+emi
    return c
def grade(im,con=1.1,sat=1.08,sharp=50,gain=1.,rad=1.):
    im=im.convert('RGBA'); a=np.asarray(im).astype(np.float32)/255; c=np.clip(a[...,:3]*gain,0,1); g=c.mean(-1,keepdims=True); c=np.clip((g+(c-g)*sat-.45)*con+.45,0,1); o=Image.fromarray((np.dstack([c,a[...,3]])*255+.5).astype(np.uint8),'RGBA')
    if sharp: r=o.convert('RGB').filter(ImageFilter.UnsharpMask(rad,sharp,1)); r.putalpha(o.getchannel('A')); o=r
    return o
def vor(seed,n,G,warp=0,sx=1.,sy=1.,nx=None,wl=(.5,.02)):
    """periodic voronoi on a unit square (G rows, nx cols): f1, edge distance, cell id, centres"""
    from scipy.spatial import cKDTree
    nx=nx or G; r=np.random.default_rng(seed); p=[r.random(2)]
    while len(p)<n: c=r.random((12,2)); q=np.array(p); d=np.abs(c[:,None]-q[None]); d=np.minimum(d,1-d); p.append(c[np.argmax(np.min(np.hypot(d[...,0]*sx,d[...,1]*sy),1))])
    p=np.array(p); t=np.concatenate([p+[i,j] for i in(-1,0,1) for j in(-1,0,1)]); y,x=np.mgrid[0:G,0:nx]; y=y/G; x=x/nx
    if warp: x=x+noise(seed+50,G,nx,1,1,*wl,1.5)*.17*warp; y=y+noise(seed+51,G,nx,1,1,*wl,1.5)*.17*warp
    d,i=cKDTree(t*[sx,sy]).query(np.stack([x*sx,y*sy],-1),k=2); return d[...,0].astype(np.float32),(d[...,1]-d[...,0]).astype(np.float32),i[...,0]%n
def stones(h,col,n,smin,smax,cols,seed,power=2.,sep=.85,sink=.35,flat=.7,ang=8,zone=None,taken=None,hk=1.):
    """broken stones pressed into the ground; sizes in pixels; periodic"""
    G,W=h.shape; r=np.random.default_rng(seed); pts=[] if taken is None else taken; D2=lambda a,b,W:min(abs(a-b),W-abs(a-b))
    for s in np.sort(smin+(smax-smin)*r.random(n)**power)[::-1]:
        for _ in range(30):
            x,y=r.random()*W,r.random()*G
            if zone is not None and zone[int(y),int(x)]<r.random(): continue
            if all(math.hypot(D2(x,a,W),D2(y,b,G))>(s+t)*sep for a,b,t in pts): break
        else: continue
        pts.append((x,y,s)); R=int(s*1.35)+2; ys=np.arange(int(y)-R,int(y)+R+1); xs=np.arange(int(x)-R,int(x)+R+1); X,Y=np.meshgrid(xs-x,ys-y); a=r.random()*6.28; ca,sa=math.cos(a),math.sin(a); f=r.uniform(flat,1.); U=(X*ca+Y*sa)/s; V=(-X*sa+Y*ca)/s/f; q=1-U*U-V*V; z=np.sqrt(np.clip(q,0,1)); m=q>0
        for _k in range(ang):
            t=r.random()*6.28; el=r.uniform(.15,1.35); nx_,ny_,nz=math.cos(t)*math.cos(el),math.sin(t)*math.cos(el),math.sin(el); cc=r.uniform(.70,.93); lim=(cc-U*nx_-V*ny_)/nz; m&=lim>0; z=np.minimum(z,np.maximum(lim,0))
        gy,gx=ys%G,xs%W; base=h[np.ix_(gy,gx)]; b0=np.median(base); zz=b0+(z-sink)*s*.8*hk; m=m&(zz>base); h[np.ix_(gy,gx)]=np.where(m,zz,base); c=lin(cols[r.integers(len(cols))])*r.uniform(.8,1.2); ns=1+.10*r.standard_normal(m.shape); mm=gf(m.astype(np.float32),.6)[...,None]*m[...,None]; cc_=col[np.ix_(gy,gx)]; col[np.ix_(gy,gx)]=cc_*(1-mm)+c*ns[...,None]*mm
    return pts
