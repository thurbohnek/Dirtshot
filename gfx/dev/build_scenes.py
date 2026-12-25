# writes scene lists for shot.js: launch tower (tower.json) and every building type (bld.json). python3 gfx/dev/build_scenes.py <dir>
import json,sys
d=sys.argv[1]; J=lambda n,L: json.dump(L,open(f'{d}/{n}.json','w'))
STILL="D.hull=99;D.s=0;D.vx=D.vy=0;"
tw=lambda zoom:"TWR={dead:false,pc:[]};D.x=D.px=0;D.y=D.py=surf(0)-840;D.fromTower=false;D.tower={pow:.6,dir:1,held:false,t:0};D.vx=D.vy=0;cam.x=0;cam.y=D.y;zoomMul=%s;"%zoom
sun="const i0=PLANETS.findIndex(q=>q.id==='sol');"
J('tower',[dict(n='tw_near',x=0,dy=-700,air=True,wait=900,js=tw(1)),dict(n='tw_far',x=0,dy=-700,air=True,wait=1500,js=tw(.45)),
 dict(n='tw_base',x=330,dy=-150,air=True,wait=60,ang=.1,js=STILL),
 dict(n='tw_hit',x=0,dy=-700,air=True,wait=450,js="TWR={dead:false,pc:[]};D.tower=null;D.fromTower=false;D.vx=500;D.vy=0;towerBreak(-60,surf(0)-500);D.x=D.px=330;D.y=D.py=surf(0)-420;D.vx=0;D.vy=-420;cam.x=200;cam.y=D.y;zoomMul=.6;"),
 dict(n='tw_rest',x=100,dy=-330,air=True,wait=300,js='D.vx=0;D.vy=-150;')])
F="""const ty='%s',sk=%d;let c=0,F=null;for(let r=2;r<900&&!F;r++)for(const s of [1,-1])for(const B of bldSlot(r*s))if(!F&&B.type===ty&&!B.mod&&c++===sk)F=B;if(!F)console.error('none '+ty);else{D.x=D.px=F.x+%s;D.y=D.py=F.gy-%s;D.air=true;D.vx=0;D.vy=-150;D.ang=0;D.tower=null;cam.x=D.x;cam.y=D.y;zoomMul=%s;window.__B=F;%s}"""
def b(n,ty,sk=0,dx=-170,dy=200,z=1,pl='terra',ex='',wait=250): return dict(n=n,planet=pl,x=3000,dy=-200,air=True,wait=wait,js=F%(ty,sk,dx,dy,z,ex))
J('bld',[b('house0','house',0),b('house1','house',1),b('house2','house',2),b('barn','barn'),b('mill','mill',0,-200,330),b('wtow','wtow',0,-170,300),b('sky0','sky',0,-200,500,.6),b('sky1','sky',4,-200,900,.6),b('wheel','wheel',0,-330,400,.6),b('derr','derr',0,-170,300),b('adobe','adobe'),b('igloo','igloo'),b('radar','radar',0,-190,220),b('cabin','cabin'),b('obs','obs',0,-220,220),
 b('mstat','mstat',0,-240,220,1,'ember'),b('silo','silo',0,-170,300,1,'ember'),b('rig','rig',0,-190,330,1,'ember'),b('g_radar','radar',0,-190,220,1,'glacia'),b('t_rig','rig',0,-190,330,1,'titan'),b('ge_obs','obs',0,-220,220,1,'gemini')])
hit="bldCells(F);F.touched=true;D.y=D.py=F.gy-330;D.vy=-330;for(let q=-F.w/2;q<F.w*.3;q+=20)cutAt(F,F.x+q,F.gy-F.h*.35+q*.2,42,500,0);D.x-=60;"
night="T=276;"
chk="""const o=[],seen={};for(let r=2;r<700;r++)for(const g of [1,-1])for(const B of bldSlot(r*g)){if((seen[B.type]=(seen[B.type]||0)+1)>4)continue;bldCells(B);const n=B.nc,m=B.nr,q=new Uint8Array(n*m),st=[];for(let i=0;i<n;i++)if(B.cell[(m-1)*n+i]){q[(m-1)*n+i]=1;st.push((m-1)*n+i);}while(st.length){const k=st.pop(),i=k%n,j=(k/n)|0;for(const [a,c] of [[i-1,j],[i+1,j],[i,j-1],[i,j+1]]){if(a<0||a>=n||c<0||c>=m)continue;const z=c*n+a;if(B.cell[z]&&!q[z]){q[z]=1;st.push(z);}}}let l=0;for(let k=0;k<n*m;k++)if(B.cell[k]&&!q[k])l++;o.push(B.type+':'+B.total+'/'+l);}console.error('CELLS '+PL().id+' '+o.sort().join(' '));"""
J('hit',[b('n_house','house',0,-300,300,1,'terra',night,300),b('n_sky','sky',1,-200,500,.6,'terra',night,500),b('n_mill','mill',0,-200,330,1,'terra',night,500),b('n_st','mstat',0,-240,220,1,'ember',night,500),dict(n='c1',planet='ember',x=3000,dy=-300,air=True,wait=100,js=chk),dict(n='sol',planet='sol',x=2000,dy=-600,air=True,wait=60,js="DROPR={x:D.x+60,y:D.y-240,vx:60,vy:-20,t:.3};"),dict(n='c0',x=3000,dy=-300,air=True,wait=100,js=chk),b('h_house','house',0,-260,60,1,'terra',hit,550),b('h_sky','sky',0,-300,260,.7,'terra',hit,550),b('h_wheel','wheel',0,-400,330,.6,'terra',hit,550),b('h_mill','mill',0,-300,150,.8,'terra',hit,550),b('h_derr','derr',0,-300,150,.8,'terra',hit,550)])
