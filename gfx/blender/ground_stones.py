"""AREA ground: 8 neutral grey clods/stones, one row of 64 px -> ug_stones.png (tinted per material in the game)"""
from mats import *
random.seed(3); bl.reset(40); studio(strength=.75); bl.ortho(8,loc=(4,-40,0)); bl.sun((D(50),0,D(-34)),3.2,.15,(1,.96,.9))
for k in range(8):
    o=stone(300+k,rockmat(f's{k}',(.62,.60,.57),(.42,.40,.38),.85,2.2),.8,.4 if k%2 else 0.,5); o.location=(k+.5,0,0); r=.40; o.scale=(r,r,r*(.72+.06*(k%4))); o.rotation_euler=(k*.9,k*1.7,k*.5) if 0 else (0,k*1.3,0)
bl.render(OUT+'ug_stones.png',512,64)
