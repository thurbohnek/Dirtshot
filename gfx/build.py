#!/usr/bin/env python3
"""Realistic graphics packs. gfx/img/<pack>/*.webp|png + cfg.json -> gfx/<pack>-<hash>.js, and the list GFXM in index.html.
   python3 gfx/build.py                 build the packs
   (--test … --split: the packs stay beside the page in gfx/)
   python3 gfx/build.py --test out.html one stand-alone test page: packs inside, everything unlocked, no cloud, no stats, Realistic on"""
import sys,os,json,base64,glob,hashlib,io,re
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=R+'/gfx/'; packs={}
for d in sorted(glob.glob(G+'img/*/')):
    n=os.path.basename(d[:-1]); img={}
    for f in sorted(glob.glob(d+'*.webp')+glob.glob(d+'*.png')):
        k=os.path.splitext(os.path.basename(f))[0]
        if f.endswith('.png'):   # sources: turned into webp next to it once
            im=Image.open(f); im=im.convert('RGB' if re.search(r'(^|_)(mat_\d+|sky)$',k) else 'RGBA'); im.save(f[:-4]+'.webp',quality=86,method=6); os.remove(f); f=f[:-4]+'.webp'
        img[k]='data:image/webp;base64,'+base64.b64encode(open(f,'rb').read()).decode()
    c=d+'cfg.json'
    if img or os.path.exists(c): packs[n]={'img':img,'cfg':json.load(open(c)) if os.path.exists(c) else {}}
order=['core']+[n for n in packs if n!='core']; js={n:json.dumps(packs[n],separators=(',',':')) for n in order}
if '--test' in sys.argv:
    out=sys.argv[sys.argv.index('--test')+1]; s=open(R+'/index.html').read()
    def rep(a,b):
        global s
        assert s.count(a)>=1,a; s=s.replace(a,b)
    rep('//GFXM','')
    if '--split' not in sys.argv: s=s.replace('const GFXM = {','window.KITINLINE = {'+','.join(json.dumps(n)+':'+js[n] for n in order)+'};\nconst GFXM = {',1)
    rep('https://aagsijugicoyvrjpbwfk.supabase.co',''); rep('"webPlay":false','"webPlay":true'); rep("function devOK() { try {","function devOK() { return true; try {")
    rep("if (SV.set.fps && DEV && fpsShow)","if (false)")
    # the numbers sit in a box of their own, top left, in every start (not only the first one)
    rep("\nshowMenu();","""\nSV.set.fps = 1; { const e = document.createElement('div'); e.id = 'tnum'; e.style.cssText = 'position:fixed;left:8px;top:58px;width:138px;z-index:99999;pointer-events:none;background:rgba(0,0,0,.72);color:#c6ff3d;font:800 11px/1.35 system-ui,sans-serif;padding:4px 7px;border-radius:8px'; document.body.appendChild(e); const Z = {}, end = PF.end; let zn = 0, zk = null; PF.end = function (ft) { end.call(this, ft); if (zk !== KIT.on) { zk = KIT.on; zn = 0; for (const k in Z) delete Z[k]; } if (this.s.cpu > 22 && run) { zn++; for (const k in this.s) if (k !== 'cpu') Z[k] = (Z[k] || 0) + this.s[k]; } }; setInterval(() => { SV.set.fps = 1; e.textContent = VER + ' ' + (KIT.on ? 'Realistic' : 'Classic') + ' · ' + (fpsShow || 'measuring') + (zn ? ' · SLOW ' + zn + ': ' + Object.entries(Z).sort((a, b) => b[1] - a[1]).slice(0, 6).map(q => q[0] + ' ' + Math.round(q[1] / zn)).join(', ') : ''); }, 500); }\nshowMenu();""")
    rep("\nshowMenu();","\nif (!SV.kitAll2) { SV.kitAll2 = 1; SV.set.gfx = 1; SV.set.fps = 1; SV.tut = 1; SV.skins = {}; for (const k of SKINS) SV.skins[k.k] = 1; SV.engs = {}; for (const v of ENGV) SV.engs[v.k] = 1; SV.dts = {}; for (const q of DTYPES) SV.dts[q.k] = 1; SV.bank = 1e6; SV.pmax = PLANETS.length - 1; umaxSet(); for (const u of UPS) SV.up[u.k] = UMAX; for (let i = 0; i < PLANETS.length; i++) { SV.planet = i; WLD().drills = 99; } SV.planet = 0; saveSV(); applyPlanet(); }\nshowMenu();")
    open(out,'w').write(s); print('test page',out,len(s)//1024,'KB')
elif '--dev' in sys.argv:   # used by gfx/dev/shot.js: packs in gfx/.dev, index.html is not touched
    os.makedirs(G+'.dev',exist_ok=True); M={}
    for n in order: open(G+f'.dev/{n}.js','w').write(f"KITPACK({json.dumps(n)},{js[n]});\n"); M[n]={'f':n+'.js','kb':len(js[n])//1024}
    json.dump(M,open(G+'.dev/m.json','w')); print({n:M[n]['kb'] for n in M})
else:
    M={}; keep=set()
    for n in order:
        f=f"{n}-{hashlib.sha256(js[n].encode()).hexdigest()[:8]}.js"; keep.add(f); t=f"KITPACK({json.dumps(n)},{js[n]});\n"
        if not os.path.exists(G+f): open(G+f,'w').write(t)
        M[n]={'f':f,'kb':len(t)//1024}
    for f in glob.glob(G+'*.js'):
        if os.path.basename(f) not in keep: os.remove(f)
    s=open(R+'/index.html').read(); s,k=re.subn(r'const GFXM = \{.*?\}; //GFXM',lambda m:'const GFXM = '+json.dumps(M)+'; //GFXM',s,flags=re.S); assert k==1; open(R+'/index.html','w').write(s)
    for n in order: print(f"{n:8} {len(packs[n]['img']):3} pictures {M[n]['kb']} KB")
    print('total',sum(m['kb'] for m in M.values()),'KB')
