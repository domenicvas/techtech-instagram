import bpy, math, random
from mathutils import Vector, Matrix
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.03
    s.cycles.max_bounces=8; s.cycles.transparent_max_bounces=8; s.cycles.caustics_reflective=False; s.cycles.caustics_refractive=False; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.render.threads_mode='AUTO'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; return s
def world(c,st): b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*c,1); b.inputs[1].default_value=st
def hx(h): h=h.lstrip('#'); f=lambda v:(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4); return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))
def mat(name,col,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*hx(col),1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m
def emit(name,col,st):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(*hx(col),1); b.inputs['Emission Strength'].default_value=st; return m
def noise(m,c1,c2,scale=5,detail=8,dist=0,stretch=(1,1,1),bump=0,rough=None,lo=.35,hi=.65):
    t=m.node_tree; n=t.nodes; b=n['Principled BSDF']; co=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=detail; nz.inputs['Distortion'].default_value=dist; r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=lo; r.color_ramp.elements[1].position=hi; r.color_ramp.elements[0].color=(*hx(c1),1); r.color_ramp.elements[1].color=(*hx(c2),1)
    t.links.new(co.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],nz.inputs['Vector']); t.links.new(nz.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    if bump: bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; t.links.new(nz.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
def fin(o,m,bev=0,seg=3,smooth=True,parent=None):
    if m: o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
        if bev: w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True
    if parent: o.parent=parent
    return o
def box(sz,loc=(0,0,0),m=None,bev=0,seg=3,parent=None,rot=None):
    x,y,z=[v/2 for v in sz]; me=bpy.data.meshes.new('b'); me.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o); o.location=loc
    if rot: o.rotation_euler=rot
    return fin(o,m,bev,seg,bool(bev),parent)
def cyl(r,h,loc=(0,0,0),m=None,bev=0,n=96,parent=None,r2=None,rot=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc); o=bpy.context.object
    if rot: o.rotation_euler=rot
    return fin(o,m,bev or .0001,2,True,parent)
def torus(R,r,loc=(0,0,0),m=None,parent=None,rot=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=128,minor_segments=24,location=loc); o=bpy.context.object
    if rot: o.rotation_euler=rot
    return fin(o,m,0,0,True,parent)
def area(loc,to,size,e,col=(1,1,1),sy=None):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.color=col; l.size=size
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def sun(d,e,col=(1,1,1),ang=.01):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=ang; o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,to,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus or to)-Vector(loc)).length
    return o
