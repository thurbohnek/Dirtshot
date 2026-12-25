"""Glacia and Gemini: small corrections of the finished renders (run last). python3 tw_fix.py <folder with png>"""
import numpy as np, sys
from PIL import Image
D=sys.argv[1]+'/'
def go(n,f): im=Image.open(D+n+'.png').convert('RGBA'); a=np.asarray(im).astype(float).copy(); f(a); Image.fromarray(a.clip(0,255).astype(np.uint8),'RGBA').save(D+n+'.png')
def under(a): t=(np.clip((np.arange(64)-22)/6,0,1)*.52)[:,None,None]; a[...,:3]=a[...,:3]*(1-t)+np.array([196,222,238.])*t   # the glacier lies on white firn: no dark band under its edge
go('glacia_turf_b2',under)
def glint(a): m=np.clip((a[...,:3].min(-1)-205)/30,0,1)[...,None]; a[...,:3]=a[...,:3]*(1-m)+np.array([206,178,246.])*m   # facets that mirror the sun straight on
for n in('gemini_hills0_b0','gemini_hills0_b3','gemini_hills1_b0','gemini_hills1_b3'): go(n,glint)
