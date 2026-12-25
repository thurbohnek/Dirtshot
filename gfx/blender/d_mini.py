"""Mini: one of the Splitter's two mini drills on its own (paint area; used when they break off)."""
import d_split; from d_split import *
STARTS=2
def build():
    d_split.build(); S=d_split.MINI[0]; P=S.parent; keep={P,S}|set(S.children_recursive)|set(P.children_recursive)
    for o in list(bpy.data.objects):
        if o not in keep and o.type=='MESH' and o.location.z<800: bpy.data.objects.remove(o)
    P.parent=None; P.location=(0,0,0); return P,S

