import sys,json; sys.path.insert(0,'.'); from lib import *
from bpy_extras.object_utils import world_to_camera_view
def laptop(alu='#b9b9bd',keyc='#0b0b0c',glow='#ffffff',gs=1.2,open_=108):
    al=mat('al',alu,.32,1); k=mat('k',keyc,.55); bl=mat('bl','#020202',.12); root=bpy.data.objects.new('lap',None); bpy.context.collection.objects.link(root)
    box((3.12,2.2,.13),(0,0,.075),al,.055,5,root); box((2.72,.98,.01),(0,.34,.138),mat('well',keyc,.6),.02,3,root); box((1.28,.76,.006),(0,-.66,.1405),mat('tp',alu,.25,.9),.03,3,root)
    rows=[(14,.085),(14,.15),(14,.15),(13,.15),(12,.15)]; y=.775
    for i,(n,h) in enumerate(rows):
        w=2.66/n; y-=h/2
        for j in range(n): box((w-.028,h-.026,.03),(-1.33+w*(j+.5),y,.15),k,.012,2,root)
        y-=h/2+.004
    y-=.075; x=-1.33
    for w in (.18,.18,.18,.23,.98,.23,.18,.165,.165,.165): box((w-.028,.124,.03),(x+w/2,y,.15),k,.012,2,root); x+=w
    a=math.radians(open_-90); lid=bpy.data.objects.new('lid',None); bpy.context.collection.objects.link(lid); lid.parent=root; lid.location=(0,1.07,.13); lid.rotation_euler=(-a,0,0)
    box((3.12,.06,2.12),(0,.035,1.06),al,.05,5,lid); box((3.05,.012,2.04),(0,-.001,1.07),bl,.05,5,lid)
    W,H=2.92,1.825; sc=box((W,.002,H),(0,-.0085,1.115),emit('scr',glow,gs),0,1,lid); 
    cyl(.05,2.7,(0,1.09,.12),mat('hinge','#111111',.4),.01,32,root,rot=(0,math.pi/2,0)); return root,lid,sc,W,H
def corners(lid,W,H):
    bpy.context.view_layer.update(); s=bpy.context.scene; o=[]
    for x,z in ((-W/2,1.115+H/2),(W/2,1.115+H/2),(W/2,1.115-H/2),(-W/2,1.115-H/2)):
        c=world_to_camera_view(s,s.camera,lid.matrix_world@Vector((x,-.0095,z))); o.append((c.x,1-c.y))
    return o
def leafshade(seed,n=60,c=(-3.2,-1.5,4.6),spread=1.6):
    random.seed(seed); m=mat('leaf','#111111')
    for i in range(n):
        a=random.uniform(0,6.28); L=random.uniform(.35,.7); me=bpy.data.meshes.new('l'); w=L*.2; me.from_pydata([(0,0,0),(L*.4,w,0),(L,0,0),(L*.4,-w,0)],[],[(0,1,2,3)]); o=bpy.data.objects.new('l',me); bpy.context.collection.objects.link(o); o.location=[c[k]+random.gauss(0,spread*(.6 if k==2 else .5)) for k in range(3)]; o.rotation_euler=(random.uniform(0,3),random.uniform(0,3),a); me.materials.append(m); o.visible_camera=False; o.visible_glossy=False
