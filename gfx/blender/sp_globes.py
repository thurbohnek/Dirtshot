"""space area: planets, moons and the comet nucleus seen from far. python3 sp_globes.py [names]  -> $GFXOUT/sp_disc_*.webp, sp_moon_*.webp, sp_comet.webp"""
import sys; from sp_lib import *
def craters(seed,p,n,rmin,rmax,pw=2.4,rim=.4):
    """height from n craters on the sphere (angular radius)"""
    r=np.random.default_rng(seed); h=np.zeros(p.shape[:2],np.float32); ray=h.copy()
    for i in range(n):
        c=r.standard_normal(3); c/=np.linalg.norm(c); c[2]=abs(c[2]) if r.random()<.75 else c[2]; R=rmin*(1-r.random()*(1-(rmin/rmax)**pw))**(-1/pw); d=np.sqrt(np.maximum(0,2-2*(p@c.astype(np.float32))))/R; j=1.
        if d.min()>1.8: continue
        h+=np.where(d<1,(d**2.6-1)*(1 if R<.12 else .55)+rim,rim*np.exp(-np.clip(d-1,0,None)/.22))*R*j-(d>=2.5)*0
        if i<n*.012: a=np.arctan2(p[...,1]-c[1],p[...,0]-c[0]); ray+=np.exp(-d/2.2)*(d>.9)*(.5+.5*np.sin(a*17+R*99)*np.sin(a*7))
    return h,ray
def cracks(N,p,f,w,o=0,warpk=.12):
    q=p+warpk*np.stack([N.fbm(p,3,3)-.5,N.fbm(p+3,3,3)-.5,N.fbm(p+7,3,3)-.5],-1); return np.clip(1-np.abs(N.v(q,f,o)-.5)/w,0,1)
def atm(c,r,z,col,k=.55): return mix(c,np.broadcast_to(hx(col),c.shape),np.clip(k*(1-z)**3.2,0,1))
SZ=512
def terra():
    x,y,z,r,p=sphere(SZ*2); N=N3(5); q=p+.16*np.stack([N.fbm(p,2.2,4)-.5,N.fbm(p+4,2.2,4)-.5,N.fbm(p+8,2.2,4)-.5],-1); h=N.fbm(q,1.55,8,.55); land=st(.505,.52,h); lat=np.abs(p[...,1]+.1*(N.fbm(p,4,4)-.5))
    m=N.fbm(q+9,3,5); c=ramp(m,[(.3,'#6f8a3a'),(.47,'#3f6f2c'),(.55,'#8c8a4c'),(.68,'#c9a467')]); c=mix(c,np.broadcast_to(hx('#c8a066'),c.shape),st(.35,.22,np.abs(p[...,1]-.12))*st(.48,.6,N.fbm(p+2,2,4))); c=mix(c,np.broadcast_to(hx('#7a6a58'),c.shape),st(.6,.7,h)); 
    sea=mix(np.broadcast_to(hx('#0c2f66'),c.shape),np.broadcast_to(hx('#1d74a0'),c.shape),st(.40,.51,h)); c=mix(sea,c,land); c=mix(c,np.ones_like(c)*.96,st(.80,.86,lat+(land*.05)))
    s=lit(h*land*.6+N.fbm(q,9,4)*.05*land,260,z,x,y); H=np.array([-.32,-.36,.87]); spec=np.clip(p@H.astype(np.float32),0,1)**60*(1-land)
    w=p+.35*np.stack([N.fbm(p+1,2.6,5)-.5,N.fbm(p+5,2.6,5)-.5,0*x],-1); cl=st(.50,.72,N.fbm(w*[1,1.9,1],2.7,7,.6)*1.02); sh=np.roll(cl,(7,6),(0,1)); c=c*s[...,None]*(1-.35*sh[...,None])+spec[...,None]*.35; c=mix(c,np.ones_like(c)*np.minimum(1.05,s*1.08)[...,None]*[1,1,1.02],cl*.92)
    globe('sp_disc_terra',np.clip(atm(c,r,z,'#7fc0ff',.8),0,1),r,384)
def ember():
    x,y,z,r,p=sphere(SZ*2); N=N3(11); h=N.fbm(p+.1*N.fbm(p,3)[...,None],2,8,.56); h2,_=craters(3,p,160,.02,.13); c=ramp(h,[(.33,'#2b1b1c'),(.46,'#5a2a20'),(.53,'#a5472a'),(.63,'#d0733f'),(.75,'#e3a06a')]); du=np.sin(p[...,1]*90+N.fbm(p,4)*28); c*=(1+.05*du*st(.5,.6,h))[...,None]
    s=lit(h*.8+h2*.6+N.ridge(p,5,4)*.05+N.fbm(p,16,3)*.03,330,z,x,y); lv=np.clip(cracks(N,p,3.1,.035,1)+.7*cracks(N,p,6.3,.04,4),0,1)*st(.54,.43,h); gl=G(lv,(0,0),7)*1.3; c=c*s[...,None]; c=c+lv[...,None]**1.5*hx('#ffb53a')+gl[...,None]*hx('#ff4a10')*.7
    globe('sp_disc_ember',np.clip(atm(c,r,z,'#ff9a5c',.55),0,1),r,384)
def glacia():
    x,y,z,r,p=sphere(SZ*2); N=N3(21); h=N.fbm(p,2.2,8,.55); c=ramp(h,[(.32,'#5f9ec6'),(.44,'#9fcde4'),(.53,'#d8edf7'),(.68,'#fbfeff')]); k=np.clip(cracks(N,p,2.3,.028,1)+.8*cracks(N,p,4.6,.03,3)+.5*cracks(N,p,9,.05,6),0,1); c=mix(c,np.broadcast_to(hx('#2c6f9f'),c.shape),k*.75*st(.62,.5,h)); c=mix(c,np.ones_like(c),st(.72,.84,np.abs(p[...,1])+.1*h))
    s=lit(h*.55+N.ridge(p,4.5,5)*.06-k*.02+N.fbm(p,14,3)*.025,300,z,x,y,amb=.24); c=c*s[...,None]*.97; w=p+.3*np.stack([N.fbm(p+1,2.4,4)-.5,N.fbm(p+5,2.4,4)-.5,0*x],-1); cl=st(.53,.75,N.fbm(w*[1,2.4,1],2.6,6,.6)); c=mix(c,np.ones_like(c)*s[...,None],cl*.7)
    globe('sp_disc_glacia',np.clip(atm(c,r,z,'#a8e2ff',.75),0,1),r,384)
def titan():
    x,y,z,r,p=sphere(SZ*2); N=N3(31); w=N.fbm(p,2.4,6)-.5; lat=p[...,1]*1+.10*w+.12*p[...,0]; b=N.v(np.stack([lat*0,lat*2.4,lat*0],-1),2.2)*.6+N.v(np.stack([lat*0+2,lat*6,lat*0],-1),2.)*.4; h=N.fbm(p,2,7,.55); c=ramp(b+.35*w,[(.25,'#8a4a1c'),(.42,'#c0732c'),(.55,'#dc9a4c'),(.72,'#f2c684')]); c=mix(c,np.broadcast_to(hx('#4e2a16'),c.shape),st(.55,.68,h)*.45); s=lit(h*.25+w*.1,240,z,x,y); c=c*s[...,None]
    st_=st(.55,.8,N.fbm((p+.2*w[...,None])*[1,4,1],3,5)); c=mix(c,np.broadcast_to(hx('#ffe2b0'),c.shape)*s[...,None],st_*.35); globe('sp_disc_titan',np.clip(atm(c,r,z,'#ffb765',1.),0,1),r,384)
def gemini():
    x,y,z,r,p=sphere(SZ*2); N=N3(41); h=N.fbm(p+.12*N.fbm(p,3)[...,None],2.1,8,.55); m=N.fbm(p+5,1.9,5); c=ramp(m,[(.34,'#3d2c86'),(.45,'#7650c0'),(.52,'#b46ac4'),(.6,'#e79ac8'),(.72,'#e9e0f4')]); r0=np.random.default_rng(3); P=r0.standard_normal((900,3)); P/=np.linalg.norm(P,axis=1,keepdims=True); d,i=cKDTree(P).query(p,k=2); fc=r0.random(900)[i[...,0]]; cr=st(.50,.60,h); c*=(1+(fc-.5)*.5*cr)[...,None]; e=np.exp(-((d[...,1]-d[...,0])/.012)**2)*cr
    s=lit(h*.6+(.05-d[...,0])*.9*cr+N.fbm(p,14,3)*.02,300,z,x,y,amb=.2); c=c*s[...,None]+e[...,None]*hx('#e8c8ff')*.35*s[...,None]; gl=np.clip(cracks(N,p,3.6,.03,2),0,1)*st(.52,.44,h); c+=gl[...,None]*hx('#ff8ae0')*.6+G(gl,(0,0),8)[...,None]*hx('#c050ff')*.5
    globe('sp_disc_gemini',np.clip(atm(c,r,z,'#e2b0ff',.8),0,1),r,384)
def sol():
    x,y,z,r,p=sphere(SZ*2); N=N3(51); P=np.random.default_rng(2).standard_normal((9000,3)); P/=np.linalg.norm(P,axis=1,keepdims=True); q=p+.03*np.stack([N.fbm(p,9,3)-.5,N.fbm(p+4,9,3)-.5,0*x],-1); d,_=cKDTree(P).query(q,k=2); g=np.clip((d[...,1]-d[...,0])/.02,0,1); h=N.fbm(p,2.4,7,.6); act=N.ridge(p+.1*N.fbm(p,4)[...,None],2.6,5,.6); t=.50+.13*g+.75*(h-.5)+.35*(act-.35); sp=np.zeros_like(x); fc=sp.copy()
    r0=np.random.default_rng(8)
    for (a,b,R) in((-.38,.18,.075),(-.24,.24,.045),(.36,-.30,.06),(.48,-.24,.035),(.10,.46,.05),(-.10,-.50,.035),(.62,.28,.04)):
        c=np.array([a,b,np.sqrt(1-a*a-b*b)],np.float32); dd=np.sqrt(np.maximum(0,2-2*(p@c)))/R; dd=dd*(1+.35*(N.fbm(p,16,3)-.5)*2); sp=np.maximum(sp,.55*st(1.6,1.2,dd)+.45*st(1.,.7,dd)); fc+=np.exp(-(dd/3)**2)*.25
    t=np.clip(t+fc*(1-sp),0,1.2)*(.55+.45*np.sqrt(z)); c=ramp(t,[(.1,'#5a0c02'),(.3,'#c23a06'),(.48,'#f07a12'),(.63,'#ffb432'),(.8,'#ffe27a'),(1.05,'#fffbe2')]); c=mix(c,np.broadcast_to(hx('#3a0e04'),c.shape),sp*.93); fl=np.clip(cracks(N,p,2.7,.02,3,.3),0,1)*st(.5,.6,N.fbm(p+3,2.4,3)); c=mix(c,np.broadcast_to(hx('#8a2206'),c.shape),fl*.6)
    c=c+((1-z)**5)[...,None]*hx('#ff7a1a')*.5; globe('sp_disc_sol',np.clip(c,0,1),r,384,q=78)
def moon(name,seed,cols,nc=420,cr=(.018,.26),size=224,relief=1.,rough=.03,extra=None,amb=.13,f=1.9):
    x,y,z,r,p=sphere(SZ*2); N=N3(seed); h=N.fbm(p+.1*N.fbm(p,3)[...,None],f,8,.56); k,ray=craters(seed,p,nc,*cr); c=ramp(h,cols); c*=(1+.28*(N.fbm(p,9,4)-.5))[...,None]; c=mix(c,np.broadcast_to(np.minimum(1,hx(cols[-1][1])*1.12),c.shape),np.clip(ray,0,1)*.45); s=lit(h*.25+k*.9*relief+N.fbm(p,15,4)*rough,430,z,x,y,amb=amb); add=None
    if extra: c,add=extra(N,p,h,c,z)
    c=c*s[...,None]*(.80+.2*z)[...,None]
    if add is not None: c+=add
    globe('sp_moon_'+name,np.clip(c,0,1),r,size)
def glow(col,halo,f,w,lo=None,k=1.):
    def e(N,p,h,c,z):
        g=np.clip(cracks(N,p,f,w,1)+.7*cracks(N,p,f*2.1,w*1.2,4),0,1)*(st(*lo,h) if lo else 1); return c,k*(g[...,None]**1.4*hx(col)+G(g,(0,0),8)[...,None]*hx(halo)*.8)*np.sqrt(z)[...,None]
    return e
def luna(): moon('luna',61,[(.36,'#5d5c60'),(.45,'#77767a'),(.51,'#a9a7a5'),(.68,'#d2cfca')],560,(.016,.2),256)
def cinder(): moon('cinder',62,[(.36,'#1c1718'),(.5,'#372b2b'),(.7,'#5a4743')],300,extra=glow('#ffa23c','#ff4a0c',3.0,.028,(.55,.44)))
def pyre(): moon('pyre',63,[(.34,'#5a1c10'),(.5,'#8a3018'),(.7,'#b8573a')],200,(.02,.18),extra=glow('#ffd86a','#ff6a14',3.6,.05,(.62,.45)),amb=.2)
def rime():
    def e(N,p,h,c,z): k=np.clip(cracks(N,p,2.6,.025,1)+.8*cracks(N,p,5.5,.03,5),0,1); return mix(c,np.broadcast_to(hx('#5a94b8'),c.shape),k*.6),None
    moon('rime',64,[(.34,'#9cc3da'),(.48,'#cfe5f0'),(.65,'#f6fbfd')],230,(.018,.14),extra=e,amb=.2)
def facets(col,k=.6):
    def e(N,p,h,c,z):
        r0=np.random.default_rng(3); P=r0.standard_normal((420,3)); P/=np.linalg.norm(P,axis=1,keepdims=True); d,i=cKDTree(P).query(p,k=2); c=c*(.68+k*r0.random(420)[i[...,0]])[...,None]; e=np.exp(-((d[...,1]-d[...,0])/.01)**2); return c,(e*.35)[...,None]*hx(col)*z[...,None]
    return e
def shard(): moon('shard',65,[(.34,'#2e2566'),(.5,'#5a4ea0'),(.68,'#a08ae0')],60,(.03,.2),relief=.7,extra=facets('#e0c8ff',.75),amb=.2)
def kraken(): moon('kraken',66,[(.36,'#171517'),(.5,'#2e2a2c'),(.7,'#57504f')],240,extra=glow('#8fe2ff','#1f7ab8',2.8,.022,(.58,.42),.8))
def husk(): moon('husk',67,[(.36,'#8d7750'),(.5,'#b9a273'),(.7,'#e0cfa4')],900,(.022,.3),relief=1.25,rough=.05)
def nix():
    def e(N,p,h,c,z): sp=np.clip(cracks(N,p,4.2,.02,2),0,1); return c,sp[...,None]*hx('#ffffff')*.5*z[...,None]
    moon('nix',68,[(.34,'#8b9cd0'),(.5,'#bccbf0'),(.68,'#eef2ff')],150,(.02,.16),extra=e,amb=.2)
def vulcan(): moon('vulcan',69,[(.34,'#2c1810'),(.5,'#573320'),(.7,'#8f623a')],320,extra=glow('#ffe27a','#e88a14',3.2,.024,(.6,.45),.9))
def comet():
    n=SZ*2; x,y,z,r,p=sphere(n); a=np.arctan2(y,x); R=.95+.035*np.sin(a*3+1)+.022*np.sin(a*7+2)+.01*np.sin(a*13); xx,yy=x/R,y/R; r2=np.hypot(xx,yy); zz=np.sqrt(np.clip(1-r2*r2,0,1)); p=np.stack([xx,yy,zz],-1); N=N3(71); h=N.fbm(p,2.1,8,.6); k,_=craters(9,p,190,.03,.3,2.); f=N.fbm(p+3,2.6,5)
    c=ramp(h,[(.33,'#39434d'),(.48,'#65727e'),(.6,'#95a2ac'),(.74,'#c0ccd4')]); ice=st(.54,.64,f); c=mix(c,np.broadcast_to(hx('#e6f8ff'),c.shape),ice*.9); s=lit(h*.8+k*.9+N.fbm(p,12,4)*.07,420,zz,xx,yy,amb=.2); ck=cracks(N,p,3.1,.02,2); c=c*s[...,None]*(1-.45*ck[...,None]); c+=(ice*np.clip(1-zz,0,1)**2)[...,None]*hx('#9fe6ff')*.4; globe('sp_comet',np.clip(c,0,1),r2*1.0,320)
if __name__=='__main__':
    for n in sys.argv[1:] or 'terra ember glacia titan gemini sol luna cinder pyre rime shard kraken husk nix vulcan comet'.split(): globals()[n]()
