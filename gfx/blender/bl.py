"""Blender helpers (import bl). bpy 5.3.1, Cycles on CPU. Units: 1 blender unit = whatever ortho() says."""
import bpy, math
def reset(samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True
    s.render.threads_mode='FIXED'; s.render.threads=1; s.render.film_transparent=True; s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.world=bpy.data.worlds.new('w'); return s
def world(col,strength=1):
    w=bpy.context.scene.world; w.use_nodes=True; b=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
    o=w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0],o.inputs[0])
def ortho(width,rot=(math.radians(90),0,0),loc=(0,-50,0)):
    """default: looks along +Y; screen right = +X, screen up = +Z; `width` units fill the image's larger side"""
    c=bpy.data.cameras.new('c'); c.type='ORTHO'; c.ortho_scale=width; o=bpy.data.objects.new('c',c); o.location=loc; o.rotation_euler=rot; bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; return o
def sun(rot,energy=3,angle=.2,col=(1,1,1)):
    l=bpy.data.lights.new('s','SUN'); l.energy=energy; l.angle=angle; l.color=col; o=bpy.data.objects.new('s',l); o.rotation_euler=rot; bpy.context.collection.objects.link(o); return o
def mat(name,col,rough=.5,metal=0,emit=None,estr=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    return m
def render(path,w,h):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=100; s.render.filepath=path; bpy.ops.render.render(write_still=True)
