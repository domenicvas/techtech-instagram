from lib import *
"""Pizza margherita i steg: degboll -> utbredd botten -> tomatsås -> mozzarella -> gräddad -> basilika.
build(p) där p är en dict med flat, sauce, cheese (0..1 per bit via drop), bake, basil. Lokal axel Z uppåt, radie ca 1."""
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b))
def hexl(a,b,t): return lerp(hx(a),hx(b),t)
def resample(P,M):
    d=[0]
    for a,b in zip(P,P[1:]): d.append(d[-1]+math.dist(a,b))
    out=[];j=0
    for k in range(M):
        s=d[-1]*k/(M-1)
        while j<len(d)-2 and d[j+1]<s: j+=1
        t=(s-d[j])/max(1e-9,d[j+1]-d[j]); out.append(lerp(P[j],P[j+1],t))
    return out
def lathe(prof,m,par,n=128,name='la',sub=1):
    """prof: [(r,z)] från toppens mitt runt kanten till botten. r=0 i ändarna sluts med en punkt."""
    vs=[];fs=[];M=len(prof)
    for i in range(n):
        a=i/n*2*math.pi
        for r,z in prof: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for j in range(M-1): a=i*M+j; b=((i+1)%n)*M+j; fs.append((a,a+1,b+1,b))
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs);
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); fin(o,m,0,0,True,par)
    w=o.modifiers.new('wd','WELD'); w.merge_threshold=.0005
    if sub: o.modifiers.new('s','SUBSURF').render_levels=sub
    return o
M=64
def ball_prof(R=.46):
    return [(R*math.sin(math.pi*k/(M-1)),R+R*math.cos(math.pi*k/(M-1))) for k in range(M)]
def pizza_prof():
    P=[(0,.075),(.3,.075),(.6,.078),(.8,.085),(.86,.11),(.9,.16),(.95,.19),(.99,.17),(1.02,.12),(1.02,.07),(1.0,.035),(.96,.01),(.8,0),(.4,0),(0,0)]
    return resample(P,M)
BP,PP=ball_prof(),pizza_prof()
def spotted(name,c1,c2,scale,lo,hi,bump=.15,rough=.6,stretch=(1,1,1)):
    return noise(mat(name,'#ffffff',rough,Subsurface_Weight=.15,Subsurface_Scale=.05),c1,c2,scale,8,.6,stretch,bump,lo=lo,hi=hi)
def setcol(m,c1,c2):
    r=[n for n in m.node_tree.nodes if n.type=='VALTORGB'][0].color_ramp.elements; r[0].color=(*c1,1); r[1].color=(*c2,1)
def build(p,seed=3):
    R=bpy.data.objects.new('pizza',None); bpy.context.collection.objects.link(R); rd=random.Random(seed)
    fl=p.get('flat',1); bk=p.get('bake',0)
    # deg: boll -> botten
    e=fl*fl*(3-2*fl); prof=[lerp(a,b,e) for a,b in zip(BP,PP)]
    dm=spotted('deg','#ffffff','#ffffff',16,.6,.69,.12,.62); setcol(dm,hexl('#efdcbb','#cf8f48',bk),hexl('#ead5b0','#3b1a0b',bk**1.3)); lathe(prof,dm,R,128,'deg')
    # tomatsås
    sp=p.get('sauce',0)
    if sp>0:
        r=.84*(.08+.92*sp); sm=noise(mat('sas','#a8231b',.42,Coat_Weight=.15,Coat_Roughness=.3),'#ffffff','#ffffff',14,6,.4,(1,1,1),.25,lo=.35,hi=.7); setcol(sm,hexl('#a3221a','#7e1a10',bk),hexl('#b8331f','#8e2513',bk))
        prof=[(0,.088),(r*.5,.088),(r*.85,.086),(r*.97,.082),(r,.078),(r*.98,.074),(0,.074)]
        lathe(resample(prof,24),sm,R,96,'sas')
    # mozzarella
    cm=spotted('ost','#ffffff','#ffffff',11,.58,.74,.2,.4); setcol(cm,hexl('#f8f5ec','#f6e3ad',bk),hexl('#f1ebdc','#c07a30',bk**1.5))
    pos=[]
    while len(pos)<11:
        a=rd.uniform(0,6.283); q=.68*math.sqrt(rd.random()); c=(q*math.cos(a),q*math.sin(a))
        if all(math.dist(c,o)>.3 for o in pos): pos.append(c)
    for k,(x,y) in enumerate(pos):
        d=min(1,p.get('cheese',[0]*13)[k])
        if d<=0: continue
        r=.13+.03*rd.random(); g=eo(d)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=r,location=(x,y,.09)); o=bpy.context.object; fin(o,cm,0,0,True,R); tx=bpy.data.textures.get('klump') or bpy.data.textures.new('klump','CLOUDS'); tx.noise_scale=.07; dv=o.modifiers.new('d','DISPLACE'); dv.texture=tx; dv.strength=.05+.05*bk; dv.texture_coords='GLOBAL'
        sx=1+.45*bk; sz=.62-.30*bk; o.scale=(sx*(1+.08*rd.uniform(-1,1)),sx,sz); o.rotation_euler=(0,0,rd.uniform(0,6))
        o.location=(x,y,.09+r*sz*.55+(1-g)**2*2.2)
    # basilika
    lm=mat('bas','#256a22',.42,Subsurface_Weight=.25,Subsurface_Scale=.05,Coat_Weight=.2,Coat_Roughness=.3)
    for k,(x,y,a) in enumerate(((.12,.08,.4),(-.32,.28,2.2),(.38,-.3,4.0),(-.18,-.42,5.4),(.45,.36,1.3),(-.5,-.05,3.1))):
        d=min(1,p.get('basil',[0]*6)[k])
        if d<=0: continue
        L=.46+.08*rd.random(); leaf(R,lm,(x,y,.17+(1-d)**2*2.0),a+(1-d)*3,L,(1-d)*1.2)
    return R
def eo(x): x=max(0,min(1,x)); return 1-(1-x)**3
def leaf(par,m,loc,az,L,tilt=0):
    nu,nv=16,9; vs=[];fs=[]
    for i in range(nu+1):
        s=i/nu; w=L*.3*math.sin(math.pi*min(1,s**.7))**.9
        for j in range(nv):
            t=j/(nv-1)*2-1; vs.append((s*L-L*.45,t*w,.05*L*(t*t)+.07*L*math.sin(math.pi*s)-.03*L*abs(t)))
    for i in range(nu):
        for j in range(nv-1): a=i*nv+j; fs.append((a,a+1,a+nv+1,a+nv))
    me=bpy.data.meshes.new('lf'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('lf',me); bpy.context.collection.objects.link(o); fin(o,m,0,0,True,par)
    o.modifiers.new('t','SOLIDIFY').thickness=.008; o.modifiers.new('s','SUBSURF').render_levels=1; o.location=loc; o.rotation_euler=(tilt,tilt*.5,az); return o
