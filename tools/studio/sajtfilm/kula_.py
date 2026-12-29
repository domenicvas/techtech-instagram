from lib import *
"""Discokula som byggs: spegelbitar virvlar runt en mörk kärna och sätter sig band för band nerifrån och upp, sist guldlock och ögla.
build(M=None,par=None) bygger en gång och returnerar G; pose(G,u) placerar allt för tid u (0..1).
Kulans radie 1, centrum i origo, lokal Z uppåt."""
from mathutils import Quaternion
def empty(name,par=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e)
    if par: e.parent=par
    return e
def mats():
    M={}
    M['mir']=mat('mir','#e9edf2',.045,1)
    M['mir2']=mat('mir2','#f3e4c8',.06,1)
    M['core']=mat('core','#15171c',.6)
    M['gold']=mat('gold','#d6a54a',.22,1)
    return M
def ease(x): x=max(0,min(1,x)); return x*x*x*(x*(6*x-15)+10)
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def reflworld(st=.9):
    """Världen syns inte (transparent film) men speglas i bitarna: mörkblå med varma och rosa ljusprickar."""
    w=bpy.context.scene.world; t=w.node_tree; n=t.nodes; b=n['Background']
    co=n.new('ShaderNodeTexCoord'); vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=7; t.links.new(co.outputs['Generated'],vo.inputs['Vector'])
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; t.links.new(co.outputs['Generated'],nz.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); E=r.color_ramp.elements; E[0].position=0; E[0].color=(4,3.0,1.6,1); E[1].position=.09; E[1].color=(.02,.03,.08,1)
    r2=n.new('ShaderNodeValToRGB'); F=r2.color_ramp.elements; F[0].position=.35; F[0].color=(.05,.07,.2,1); F[1].position=.7; F[1].color=(.38,.24,.14,1)
    t.links.new(vo.outputs['Distance'],r.inputs[0]); t.links.new(nz.outputs[0],r2.inputs[0])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='ADD'; mx.inputs[0].default_value=1
    t.links.new(r.outputs[0],mx.inputs[6]); t.links.new(r2.outputs[0],mx.inputs[7]); t.links.new(mx.outputs[2],b.inputs[0]); b.inputs[1].default_value=st
def build(M=None,par=None,done=False,seed=3):
    M=M or mats(); R=empty('kula',par); S=empty('spin',R); G={'R':R,'S':S,'T':[]}
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.97); c=bpy.context.object; fin(c,M['core'],0,0,True,S); G['core']=c
    rd=random.Random(seed); NB=20; step=math.pi*.9/NB; T=[]
    for bi in range(NB):
        lat=-math.pi*.45+step*(bi+.5); cl=math.cos(lat); n=max(6,round(2*math.pi*cl/step)); h=step*.86; w=2*math.pi*cl/n*.86; off=rd.uniform(0,6.28)
        for j in range(n):
            lon=off+j/n*2*math.pi; nrm=Vector((cl*math.cos(lon),cl*math.sin(lon),math.sin(lat))); q=nrm.to_track_quat('Z','Y')
            jit=Quaternion(Vector((rd.uniform(-1,1),rd.uniform(-1,1),0)).normalized() if True else (1,0,0),math.radians(rd.uniform(.5,2.2)))
            o=box((w,h,.035),(0,0,0),M['mir2'] if rd.random()<.12 else M['mir'],.004,1,S); o.rotation_mode='QUATERNION'
            qf=q@jit; P=nrm*1.0
            # startplats i ett virvlande moln
            a=rd.uniform(0,6.28); rr=rd.uniform(1.35,1.85); z=rd.uniform(-1.4,1.4)
            T.append(dict(o=o,P=P,q=qf,a=a,rr=rr,z=z,qs=Quaternion(Vector((rd.uniform(-1,1),rd.uniform(-1,1),rd.uniform(-1,1))).normalized(),rd.uniform(0,6.28)),t0=.13+.47*bi/(NB-1)+rd.uniform(-.02,.04),sp=rd.uniform(.5,1.3)))
    G['T']=T
    # poler: små runda speglar
    for sz in(-1,1): o=cyl(.16,.03,(0,0,sz*.985),M['mir'],.004,32,S); G.setdefault('poles',[]).append(o)
    # guldlock och ögla
    cap=empty('cap',S); cyl(.2,.08,(0,0,0),M['gold'],.02,48,cap); cyl(.07,.14,(0,0,.1),M['gold'],.01,32,cap); torus(.09,.022,(0,0,.24),M['gold'],cap,(math.pi/2,0,0)); G['cap']=cap
    if done: pose(G,1.0,spin=False)
    return G
def pose(G,u,spin=True,cl=1.0):
    for t in G['T']:
        k=(u-t['t0'])/.075; e=eo(k); a=t['a']+u*t['sp']*4.5
        C=Vector((t['rr']*math.cos(a),t['rr']*math.sin(a),t['z']+.08*math.sin(u*9+t['a'])))*cl
        hop=Vector((0,0,.35*math.sin(math.pi*max(0,min(1,k)))))
        o=t['o']; o.location=C.lerp(t['P'],e)+hop*(1-e)
        qs=t['qs']@Quaternion((0,0,1),u*t['sp']*7); o.rotation_quaternion=qs.slerp(t['q'],e)
    for o in G['poles']: o.hide_render=u<.62
    c=G['cap']; q=ease((u-.62)/.08); c.location=(0,0,.985+(1-q)*1.6); c.hide_render=u<.6
