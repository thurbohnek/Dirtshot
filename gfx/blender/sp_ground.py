"""space area: moon ground, moon horizon, stars, comet tail, and the whole Sun pack. python3 sp_ground.py [names] -> $GFXOUT"""
import sys; from sp_lib import *
S=512
def gray(h,k,var,lo=.0,L=(-.5,-.6,.75)): return shade(h,k,L)*(.82+.36*var)
def fin(name,v,mean,con=1.,tone=(1,1,1),tv=None,q=72):
    v=(v-v.mean())*con; v=np.clip(mean+v,.03,1); c=v[...,None]*np.array(tone); 
    if tv is not None: c=c*(1+.10*(tv-.5)[...,None]*np.array([.5,0,-.5]))
    save(name,c.astype(np.float32),q=q)
def dust():
    r=np.random.default_rng(1); h=fft2(1,S,S,2.6,1)*26+fft2(2,S,S,2.4,12)*3.4
    for i in range(46): R=5+34*r.random()**3.2; splat(h,*r.random(2)*S,crater(R,.34,.32))
    for i in range(420):
        R=1.4+5*r.random()**4; n=int(R*2.6)|1; d,x,y=disc(max(3,n)); s=np.sqrt(np.clip(1-(d*1.3)**2,0,1))*R*1.25*(1+.25*np.sin(3*np.arctan2(y,x)+i)); splat(h,*r.random(2)*S,s.astype(np.float32),'add')
    ao=np.clip(1+(h-wblur(h,7))*.055,.55,1.25); fin('sp_mat_dust',gray(h,.62,fft2(3,S,S,2.,3))*ao,.56,.62,tv=fft2(4,S,S,2.4,2),q=62)
def ice():
    a=fft2(11,S,S,2.4,2); d1,d2,_=worley(5,26,S,S); w=lambda i,s:(fft2(i,S,S,3.7,2)-.5)*s
    e=warp(d2-d1,w(12,110),w(13,110)); D1,D2,_=worley(6,120,S,S); e2=warp(D2-D1,w(14,60),w(15,60)); k=np.exp(-(e/1.6)**2)+.45*np.exp(-(e2/1.2)**2)*(a>.47); halo=np.exp(-e/14)
    h=a*22+fft2(16,S,S,2.6,8)*3-k*2.0; v=gray(h,.5,a)*.5+.5+halo*.13+k*.24; dk=fft2(17,S,S,2.6,1,ay=.45); v-=st(.5,.75,dk)*.16; b=np.zeros((S,S),np.float32); r=np.random.default_rng(3)
    for i in range(150): R=1.5+3.5*r.random()**3; d,_,_=disc(int(R*3)|1); splat(b,*r.random(2)*S,(np.exp(-((d-.6)/.18)**2)*.13).astype(np.float32))
    fin('sp_mat_ice',v+b,.66,.8)
def pit():
    r=np.random.default_rng(7); h=fft2(21,S,S,2.4,2)*20+fft2(22,S,S,2.4,12)*3
    for i in range(520):
        R=2.5+17*r.random()**3.4; d,x,y=disc(int(R*2.6)|1); p=-np.clip(1-(d*1.3)**2.4,0,1)*R*.55; splat(h,*r.random(2)*S,p.astype(np.float32))
    ao=np.clip(1+(h-wblur(h,6))*.06,.4,1.2); fin('sp_mat_pit',gray(h,.6,fft2(23,S,S,2,3))*ao,.55,.6,q=62)
def crack():
    w=lambda i,s:(fft2(i,S,S,3.7,2)-.5)*s; d1,d2,_=worley(8,15,S,S); e=warp(d2-d1,w(31,170),w(32,170)); m=st(.38,.6,fft2(33,S,S,2.6,2)); D1,D2,_=worley(9,60,S,S); e2=warp(D2-D1,w(34,90),w(35,90)); a=np.exp(-(e/(1.+2.2*m))**2)*(.25+.75*m)+.35*np.exp(-(e2/1.3)**2)*m; g=wblur(a,8)*1.1; save('sp_mat_crack',np.ones((S,S,3),np.float32),np.clip(a*.95+g*.55,0,1),60,(256,256))
# --- stars
def stars():
    n=512; r=np.random.default_rng(12); a=np.zeros((n,n,3),np.float32); T=['#a8c4ff','#dfe8ff','#ffffff','#fff2d8','#ffd2a0']
    for i in range(620):
        b=.14+.86*r.random()**5; s=.55+1.0*b**2; q=int(9 if b<.8 else 25); g,x,y=disc(q); g=g*q/2; o=np.exp(-(g/s)**2)*b*1.25+(np.exp(-g/3.2)*.20*b if b>.8 else 0); c=hx(T[r.integers(5)]); X,Y=r.random(2)*n
        for k in range(3): splat(a[...,k],X,Y,(o*c[k]).astype(np.float32))
    al=np.clip(a.max(-1),0,1); save('sp_stars',a/np.maximum(al,.02)[...,None],al,70)
def milky():
    n=512; y,x=((np.mgrid[0:n,0:n]+.5)/n*2-1).astype(np.float32); t=x*.80+y*.60; u=-x*.60+y*.80; f=lambda i,b=2.6,lo=1:fft2(i,n,n,b,lo); u2=u+.16*(f(41)-.5)*2; w=.20+.10*np.exp(-(t/.35)**2); band=np.exp(-(u2/w)**2); cl=f(42,2.2,2); lane=st(.44,.74,f(43,2.3,3)*.75+.25*np.exp(-(u2/.05)**2)+.05); v=band*(.35+1.1*(cl-.2))*(1-.78*lane*np.exp(-(u2/.15)**2)); core=np.exp(-((t-.12)/.38)**2-(u2/.12)**2)
    c=v[...,None]*(hx('#6a7fb8')*(1-core[...,None])+hx('#ffcf9a')*core[...,None])*.60+core[...,None]*hx('#ff9a58')*.10*(1-lane)[...,None]; nb=st(.56,.8,f(44,2.8,1))*np.exp(-(u/.55)**2); c+=nb[...,None]*hx('#8a2a6a')*.20+(st(.55,.8,f(45,2.8,1))*np.exp(-(u/.7)**2))[...,None]*hx('#1c4a9a')*.20
    r=np.random.default_rng(5); d=(r.random((n,n))**26*band*(1-lane*.7)*.8).astype(np.float32); c+=G(d,(0,0),.55)[...,None]*1.3; e=np.clip(np.hypot(x,y),0,1.42); c=c*st(1.40,.9,e)[...,None]+np.array([.010,.013,.030]); save('sp_milky',np.clip(c,0,1).astype(np.float32),q=76)
# --- comet tail (points right), soft glow, gas jet
def tails():
    w,h=512,256; y,x=(np.mgrid[0:h,0:w]+.5).astype(np.float32); X=x/w; Y=(y/h*2-1); f=fft2(51,w,h,2.2,3,ax=9.,ay=1.); fl=fft2(52,w,h,2.4,2,ax=2.)
    c=.38*X**1.6; hw=.20+.62*X; q=(Y-c+.14)/hw; a=np.exp(-(np.abs(q)/.62)**2.4)*np.clip(1-X,0,1)**1.5*np.clip(X*30,0,1)*(.35+1.0*st(.3,.75,f))*(.7+.6*fl); col=mix(np.broadcast_to(hx('#fff6e2'),(h,w,3)),np.broadcast_to(hx('#d8c4a4'),(h,w,3)),X); save('sp_tail_dust',col,np.clip(a*.95,0,1),66)
    h=128; y,x=(np.mgrid[0:h,0:w]+.5).astype(np.float32); X=x/w; Y=(y/h*2-1)+.10*np.sin(X*14)*X; f=fft2(53,w,h,2.,3,ax=14.,ay=1.); a=np.exp(-(np.abs(Y)/(.24+.5*X)/.6)**2)*np.clip(1-X,0,1)**1.15*np.clip(X*30,0,1)*(.15+1.25*st(.42,.72,f)); save('sp_tail_ion',np.broadcast_to(hx('#8ccaff'),(h,w,3)).copy(),np.clip(a,0,1),66)
    d,x,y=disc(192); a=np.clip(np.exp(-d*3.1)*1.25-.055,0,1)*st(1,.7,d); save('sp_coma',mix(np.broadcast_to(hx('#f2fdff'),(192,192,3)),np.broadcast_to(hx('#7fd0ff'),(192,192,3)),np.clip(d*1.6,0,1)),a,70)
    d,x,y=disc(32); save('sp_mote',np.ones((32,32,3),np.float32),np.clip(np.exp(-d*d*7)*1.2-.02,0,1),70)
# --- moon horizon: a height field seen from low above, back to front
def land(name,seed,W,H,base,amp,depth,nc,peak=0.,sc=1.):
    Z=420; r=np.random.default_rng(seed); h=(fft2(seed,W,Z,3.8,1.5*sc,ay=2.4)-.5)*amp*2+(fft2(seed+1,W,Z,2.6,10,ay=2.4)-.5)*amp*.20
    if peak: m=st(.45,.85,fft2(seed+2,W,Z,3.8,2,ay=2.4)); h+=m*peak*(.7+.9*(fft2(seed+3,W,Z,3.2,4,ay=2.4)-.5)*2)
    for i in range(nc): splat(h,r.random()*W,r.random()*Z,crater(5+48*r.random()**3,.33,.35))
    s=shade(h,1.1,(-.62,.25,.48))*(.8+.4*fft2(seed+4,W,Z,2.6,4,ay=2.4)); img=np.zeros((H,W),np.float32); al=np.zeros((H,W),np.float32); yy=np.arange(H)[:,None]
    for z in range(Z):  # z=0 far
        t=z/Z; sy=base+t**1.6*depth-h[z]*(.55+.6*t); m=yy>=sy; hz=.86+.14*t; img=np.where(m,s[z]*hz,img); c=np.clip(yy-sy+1,0,1); al=np.maximum(al,c)
    return img,al
def hills():
    for i,(b,amp,dep,nc,pk) in enumerate(((96,26,170,150,46),(128,26,140,120,0))):
        im,al=land('h',100+i*10,1024,256,b,amp,dep,nc,pk,1+i*.4); al*=st(255,215,np.arange(256))[:,None]; v=np.clip(.52+(im-im[al>.9].mean())*(.72 if i else .5),.05,1); save(f'sp_hills{i}',np.repeat(v[...,None],3,-1).astype(np.float32),al,62)
def turf():
    for nm,sd in(('dust',61),('ice',62)):
        W,H=1024,128; y,x=np.mgrid[0:H,0:W].astype(np.float32); r=np.random.default_rng(sd); g=44+(fft2(sd,W,8,2.4,3)[0]-.5)*9; h=fft2(sd+1,W,H,2.2,4,ay=8.)*12; col=np.zeros((H,W),np.float32); top=np.full((H,W),0.,np.float32)
        a=st(-1.2,1.2,y-g); bump=np.zeros((H,W),np.float32); n=520 if nm=='dust' else 240
        for i in range(n):
            R=2+11*r.random()**3.4; cx=r.random()*W; cy=g[int(cx)]+(r.random()**1.7*60-2+R*.25); d,X,Y=disc(int(R*2.6)|1); ang=np.arctan2(Y,X); d=d*1.3*(1+.16*np.sin(3*ang+i)+.08*np.sin(5*ang+i*2))*(1 if nm=='dust' else 1+.12*np.sign(np.sin(3*ang+i))); s=np.sqrt(np.clip(1-d**2,0,1))*R
            if cy-R<2 or cy+R>H-2: continue
            splat(bump,cx,cy,s.astype(np.float32),'max')
        a=np.maximum(a,st(.3,1.6,bump)); v=shade(h+bump*1.0,.85,(-.45,-.75,.5)); v=v*(.85+.3*fft2(sd+2,W,H,2.4,4,ay=8.)); v=v*.9+st(14,0,np.abs(y-g-3))*.16; fade=st(H-3,g+18,y)*.999; al=a*np.maximum(fade,st(.5,2,bump)*st(H-2,H-26,y)); m=.62 if nm=='dust' else .8; save('sp_turf_'+nm,np.repeat(np.clip(m+(v-v[al>.5].mean())*.8,.05,1)[...,None],3,-1).astype(np.float32),al,70,(512,64))
def cut():
    n=512; r,x,y=disc(n); a=np.arctan2(y,x); N=N3(9); p=np.stack([x*1.0,y*1.0,0*x],-1); f=N.fbm(p,6,6,.6)-.5; g=N.ridge(p,11,4)-.3; v=f*1.5+g*.35; v=v*st(0,.25,r)+(-.55*st(.86,1.,r)-.22*st(.25,-1.1,-(x*.6+y*.75))*r); col=np.where(v>0,1.,0.); al=np.clip(np.abs(v),0,.75)*(r<1.03); save('sp_cut',np.repeat(col[...,None],3,-1).astype(np.float32),al*.8,45,(256,256))
# ================= the Sun
W=lambda i,s,b=2.6,lo=2:(fft2(i,S,S,b,lo)-.5)*s
def gran(seed,n,wp=26):
    d1,d2,i=worley(seed,n,S,S); e=warp(d2-d1,W(seed+1,wp),W(seed+2,wp)); return np.clip(e/np.sqrt(S*S/n)*1.5,0,1)
def fil(seed,ax=1.,ay=1.,wp=90): # combed plasma threads
    a=fft2(seed,S,S,1.7,5,ax=ax,ay=ay); return warp(a,W(seed+1,wp,3.,1),W(seed+2,wp,3.,1))
def glowmat(m,t,stops,q=72,edge=0): c=ramp(np.clip(t,0,1),stops); save(f'sol_mat_{m}',c,q=q)
def m11(): g=gran(1,420); b=fft2(71,S,S,2.6,2); f=fil(72,.35,1.4); t=.15+.17*st(0,.75,g)+.34*(b-.35)+.26*(f-.5); glowmat(11,t,[(0,'#7a2a08'),(.25,'#a84a0d'),(.5,'#c6701a'),(.75,'#dc9132'),(1,'#f4bd60')])
def m2(): g=gran(5,190,60); b=fft2(75,S,S,2.6,2); f=fil(76,.25,1.6,120); t=.12+.24*st(0,.7,g)+.62*(f-.2)+.25*(b-.5); glowmat(2,t,[(0,'#4a1306'),(.3,'#742209'),(.5,'#8d2f0c'),(.7,'#a64214'),(1,'#cf6f2a')])
def m15():
    e=1-gran(9,60,90); k=np.clip(e,0,1)**7; m=st(.42,.62,fft2(79,S,S,2.6,2)); f=fil(80,.4,1.4); h=fft2(81,S,S,2.2,4)*30; t=.10+.22*shade(h,.5)*.8+.22*(f-.5)+k*(.12+.34*m)+wblur(k*m,9)*.55; glowmat(15,t,[(0,'#1d0603'),(.22,'#3d0f07'),(.4,'#681a09'),(.58,'#a8340c'),(.78,'#e0701c'),(1,'#ffbe55')])
def m10(): g=gran(13,110,80); f=fil(84,.22,1.8,150); b=fft2(85,S,S,2.6,2); t=.08+.6*(f-.2)+.2*(b-.4)+.14*(1-g)**5; glowmat(10,t,[(0,'#2e0703'),(.3,'#520f05'),(.55,'#7c1d08'),(.8,'#a83a10'),(1,'#dd7424')])
def m17(): g=gran(17,150,50); f=fil(88,.4,1.2,150); b=fft2(89,S,S,2.6,2); t=.2+.35*g+.55*(f-.35)+.3*(b-.5); glowmat(17,t,[(0,'#b04a0e'),(.3,'#d9751a'),(.55,'#f2a136'),(.8,'#ffc868'),(1,'#ffe7a8')])
def m9(): h=fft2(91,S,S,2.4,3)*40+fft2(92,S,S,1.6,20)*3; k=np.clip(1-gran(21,40,90),0,1)**10; t=.12+.3*shade(h,.5)*.7+k*.5; glowmat(9,t,[(0,'#120504'),(.4,'#331009'),(.6,'#8a2a0c'),(1,'#f09a3a')])
def strands(w,h,paths,ss=2):
    """additive glowing threads; paths = [(xy array, width, brightness)]"""
    a=np.zeros((h*ss,w*ss),np.float32); t=np.zeros_like(a)
    for p,wd,b in paths:
        t[:]=0; cv2.polylines(t,[np.round(p*ss*16).astype(np.int32).reshape(-1,1,2)],False,1.,max(1,int(wd*ss)),cv2.LINE_AA,4); a+=t*b
    return a
def arch(seed,w,h,span,rise,n=42,lean=0.):
    r=np.random.default_rng(seed); P=[]; u=np.linspace(0,np.pi,60)
    for i in range(n):
        o=r.normal(0,.10); s=span*(1+o)*.5; ri=rise*(1+o*1.1+r.normal(0,.03)); c=w/2+r.normal(0,3); ph=r.random()*6; x=c-np.cos(u)*s*(1+.22*np.sin(u))+lean*np.sin(u)*rise+2.2*np.sin(u*5+ph); y=h-2-np.sin(u)**.8*ri+1.6*np.sin(u*7+ph); P.append((np.stack([x,y],1),r.choice([.5,1,1.5]),.12+.3*r.random()**2))
    return P
def fire(a,ss,name,size,q=70,k=1.,foot=None):
    g=G(a,(0,0),2.2*ss)*1.1+G(a,(0,0),7*ss)*1.3; v=a*.75+g; v=1-np.exp(-v*k); h,w=v.shape; y=np.linspace(0,1,h)[:,None]; c=ramp(np.clip(v*1.05,0,1),[(0,'#ff4008'),(.3,'#ff6a12'),(.55,'#ff9c2e'),(.8,'#ffd070'),(1,'#fff4cc')]); al=np.clip(v*1.35,0,1)
    x=np.linspace(-1,1,w)[None]; al=al*st(1,.86,np.abs(x))*st(0,.06,y); save(name,c,al,q,size)
def props():
    fire(strands(320,220,arch(1,320,220,190,175,54)),2,'sol_prop_0',(320,220)); fire(strands(256,256,arch(2,256,256,110,205,40,.12)+arch(3,256,256,70,120,22)),2,'sol_prop_1',(256,256))
    r=np.random.default_rng(4)
    def jets(w,h,n,sp,rise,fan):
        P=[]
        for i in range(n):
            b=r.normal(0,1)*sp; L=rise*(.45+.55*r.random())*np.exp(-(b/sp/2.2)**2); t=np.linspace(0,1,24); P.append((np.stack([w/2+b+fan*b*t+6*np.sin(t*3+i)*t+fan*30*r.normal()*t*t,h-1-L*t],1),r.choice([.5,1,2]),.14+.3*r.random()**2))
            m=len(P[-1][0]); P.append((P[-1][0][:m//2],2,.12))
        return P
    fire(strands(256,160,jets(256,160,130,42,135,.35)),2,'sol_prop_2',(256,160)); fire(strands(160,300,jets(160,300,90,12,285,1.1)),2,'sol_prop_3',(160,300))
def turfs():
    w,h=512,64; y,x=np.mgrid[0:h*2,0:w*2].astype(np.float32)/2
    for b,(rise,dens,cr,k) in enumerate(((13,300,'#c8640f',1.),(10,190,'#4a1208',.8),(19,340,'#b5410d',1.15),(15,230,'#5a160a',.95))):
        r=np.random.default_rng(200+b); P=[]
        for i in range(dens):
            X=r.random()*w; L=rise*(.35+.75*r.random()**2); t=np.linspace(0,1,8); l=r.normal(0,5)+3; q=np.stack([X+l*t*t,25-L*t],1)
            for o in(-w,0,w): P.append((q+[o,0],r.choice([.5,1,1.5]),.15+.35*r.random()**2))
        a=strands(w,h,P); a+=np.exp(-((y-24-2.5*np.sin(x*2*np.pi/w*9)-1.5*np.sin(x*2*np.pi/w*23))/2.2)**2)*.55; g=np.zeros_like(a)
        for s in(4,12): e=cv2.copyMakeBorder(a,0,0,80,80,cv2.BORDER_WRAP); g+=G(e,(0,0),s)[:,80:-80]*1.1
        v=1-np.exp(-(a*.8+g)*k); c=ramp(v,[(0,'#ff3c06'),(.3,'#ff6410'),(.6,'#ff9c2e'),(.85,'#ffcf6a'),(1,'#fff0c0')]); al=np.clip(v*1.4,0,1); body=st(23,26,y)*st(62,30,y)*.75; tx=.7+.6*fft2(210+b,w*2,h*2,2.,6); bc=hx(cr)*tx[...,None]; A=al+body*(1-al); C=(c*al[...,None]+bc*(body*(1-al))[...,None])/np.maximum(A,.01)[...,None]; save(f'sol_turf_b{b}',C,A,72,(w,h))
def sky():
    w,h=390,844; y=np.linspace(0,1,h)[:,None]*np.ones((1,w)); x=np.linspace(0,1,w)[None]*np.ones((h,1)); f=fft2(301,1024,1024,3.,1,ax=.5,ay=1.2)[:h,:w]; f2=fft2(302,1024,1024,2.2,3,ax=1.4,ay=.35)[:h,:w]; t=y+.14*(f-.5); c=ramp(t,[(0,'#2c0706'),(.2,'#53100a'),(.4,'#8e240c'),(.56,'#c94c12'),(.68,'#ee8a30'),(.8,'#ffc070'),(1,'#ffd48c')]); c=c*(1+.22*(f2-.5)*st(.75,.2,y))[...,None]; c+=(st(.55,.85,f)*st(.7,.2,y)*.10)[...,None]*hx('#ff7a2a'); save('sol_sky',np.clip(c,0,1).astype(np.float32),q=84)
def shills():
    w,h=1024,512; y,x=np.mgrid[0:h,0:w].astype(np.float32); px=np.arange(w)
    for li,nm,pal,am in((0,'',('#d07a38','#ac4a1c','#86300f'),1.),(1,'',('#b85a20','#7e2a0c','#4a1207'),1.),(1,'_b1',('#8a3414','#4a1408','#260805'),.75)):
        sd=340+li*10; r=np.random.default_rng(sd); n1=fft2(sd,w,4,3.6,2)[0]-.5; n2=fft2(sd+1,w,4,2.6,9)[0]-.5; top=(330 if li==0 else 356)-(n1*(210 if li==0 else 150)+n2*36); f=warp2(fft2(sd+2,w,h,1.8,5,ax=.5,ay=7.),sd); fz=fft2(sd+3,w,h,2.8,3)
        e=y-top; a=st(-1.5,1.5,e+(f-.5)*7); t=np.clip(e/170,0,1)*.9+.5*(f-.5)+.4*(fz-.5)+.12; c=ramp(t,[(0,pal[0]),(.35,pal[1]),(1,pal[2])]); P=[]
        for i in range(1100 if li else 800):
            X=r.random()*w; L=(6+26*r.random()**2.2)*(1.25 if li else .8)*am; u=np.linspace(0,1,8); l=r.normal(0,7); q=np.stack([X+l*u*u,top[int(X)]+6-L*u],1)
            for o in(-w,0,w):
                if -40<X+o<w+40: P.append((q+[o,0],r.choice([1,1,2]),.10+.3*r.random()**2))
        r2=np.random.default_rng(sd+5)
        for k in range(3 if li==0 else 1): cx=(k+.3+.4*r2.random())*w/3; P+=[(p+[cx-160,top[int(cx)%w]+28-220],wd,b*(.75 if li==0 else .6)) for p,wd,b in arch(sd+k,320,220,80+120*r2.random(),90+90*r2.random(),34)]
        s=strands(w,h,P,1); v=1-np.exp(-(s*.7+G(s,(0,0),3)*1.2+G(s,(0,0),10)*1.2+np.exp(-(e/7)**2)*.45)); lc=ramp(v,[(0,'#ff5a14'),(.5,'#ffa040'),(1,'#ffe6b0')]); q=np.clip(v*1.05,0,.92); A=a+q*(1-a); c=np.where((a>.01)[...,None],mix(c,lc,v*.75),lc); A*=st(505,418,y); save(f'sol_hills{li}{nm}',c,A,52)
def warp2(a,sd):
    h,w=a.shape; return warp(a,(fft2(sd+20,w,h,3.4,2)-.5)*140,(fft2(sd+21,w,h,3.4,2)-.5)*60)
def clouds():
    for i in range(3):
        w,h=384,160; y,x=np.mgrid[0:h,0:w].astype(np.float32); f=warp(fft2(400+i,w,h,2.5,2,ax=1.6,ay=1.1),(fft2(410+i,w,h,3.6,1)-.5)*60,(fft2(420+i,w,h,3.6,1)-.5)*30); e=np.exp(-((x/w*2-1)/.62)**4-((y/h*2-1+.25*np.sin(x/60+i))/.5)**2); a=st(.30,.80,f)*e; c=ramp(f+.15*(1-y/h),[(.25,'#c8440f'),(.5,'#f0842a'),(.8,'#ffc27a')]); save(f'sol_cloud_{i}',c,a*.75,66)
def sea():
    w,h=512,64; f=fft2(360,w,h,2.2,3,ax=.5,ay=1.4); g=fft2(361,w,h,1.6,10); y=np.linspace(0,1,h)[:,None]; t=.95*np.exp(-y*4.2)+.42*(1-y)+.5*(f-.5)+.18*(g-.5)*1; c=ramp(t,[(0,'#7a1c06'),(.25,'#c23f0a'),(.5,'#f07a18'),(.75,'#ffb03a'),(1,'#ffe9a4')]); save('sol_sea',c,(st(0,.05,y)*st(1,.55,y))*np.ones((1,w)),74)
    d,x,y=disc(64); z=np.sqrt(np.clip(1-(d*1.06)**2,0,1)); t=.25+.75*(1-z)**1.3+.35*np.clip(-(x*.5+y*.7),0,1); c=ramp(t,[(0,'#a8300a'),(.35,'#ee7416'),(.7,'#ffb23e'),(1,'#ffe59a')]); sp=np.exp(-((x+.35)**2+(y+.42)**2)/.02); c=np.clip(c+sp[...,None]*.7,0,1); save('sol_bub',c,st(1.,.92,d*1.02)*(.55+.45*(1-z)),78)
MOONG='dust ice pit crack stars milky tails hills turf cut'.split(); SUN='m11 m2 m15 m10 m17 m9 props turfs sky shills clouds sea'.split()
if __name__=='__main__':
    for n in sys.argv[1:] or MOONG+SUN: globals()[n]()
