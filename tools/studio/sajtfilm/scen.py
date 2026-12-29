import sys; from room import *
name=sys.argv[1]; pct=int(sys.argv[2]); spp=int(sys.argv[3])
s=reset(); s.render.resolution_x=1166; s.render.resolution_y=2074; s.render.resolution_percentage=pct; s.cycles.samples=spp
if name=='hus':   # ljus sten, morgonsol genom blad
    world((.80,.86,1),.35); d=noise(mat('d','#d8cfc0',.55),'#cfc3b0','#e9e1d3',2.2,10,.6,(1,1,1),.25); box((16,11.6,.3),(0,-.7,-.15),d,.05)
    w=noise(mat('w','#d9cfc0',.9),'#cdc1af','#d8cdbc',1.1,6,.4,(1,1,1),.15); box((16,.2,10),(0,5.1,4),w)
    r=laptop('#c4c4c8',glow='#e8f0ee',gs=.9); r[0].rotation_euler=(0,0,math.radians(-7)); sun((.75,.75,-.85),4.6,(1,.86,.68),.03); area((-6,-3,6),(0,0,0),5,420,(.85,.92,1)); area((5,-4,3),(0,0,1),4,60,(1,.9,.8)); leafshade(4)
    # trähus-modell, penna och rulle
    wd=noise(mat('wd','#b98a5a',.5),'#a8764a','#cf9f6c',3,8,.5,(1,12,1)); random.seed(2)
    vas=mat('vas','#f3efe8',.35); cyl(.34,1.2,(2.05,2.6,.6),vas,.06,64,r2=.26); st=mat('st','#5d6b45',.6)
    for i in range(16):
        a=random.uniform(0,6.28); t=random.uniform(.15,.5); L=random.uniform(.9,1.9); p=Vector((math.cos(a)*math.sin(t),math.sin(a)*math.sin(t),math.cos(t))); o=cyl(.013,L,Vector((2.05,2.6,1.15))+p*L/2,st,0,8); o.rotation_euler=p.to_track_quat('Z','Y').to_euler()
        for q in range(9):
            e=cyl(.085,.012,Vector((2.05,2.6,1.15))+p*L*(.35+.075*q)+Vector((random.uniform(-.11,.11),random.uniform(-.11,.11),0)),st,0,14); e.rotation_euler=(random.uniform(0,3),random.uniform(0,3),0)
    pn=cyl(.035,1.5,(.2,-1.8,.036),mat('pn','#1d3b34',.35),.004,6); pn.rotation_euler=(math.pi/2,0,math.radians(68))
    cam((-.2,-7.3,3.35),(.1,.35,.98),52,3.2,(0,.9,1.1))
elif name=='klocka':  # mörk valnöt, kväll, lampljus
    world((.10,.13,.2),1.0); d=noise(mat('d','#3a2113',.32,Coat_Weight=.35,Coat_Roughness=.2),'#2a160b','#5b341d',1.4,12,1.2,(1.2,9,1),.12); box((16,11.6,.3),(0,-.7,-.15),d,.05)
    w=noise(mat('w','#1b2a2a',.8),'#22403e','#2c4d4a',1.2,6,.3); box((16,.2,10),(0,5.6,4),w)
    for i in range(-5,6): box((.07,.1,10),(i*1.25,5.48,4),mat('p%d'%i,'#2c4d4a',.7),.02)
    r=laptop('#35363a',glow='#c9d6d6',gs=.8); r[0].rotation_euler=(0,0,math.radians(6)); area((-4.5,1.5,3.6),(0,0,.3),1.0,420,(1,.66,.38)); area((4.5,-3,4.5),(0,0,.5),3,330,(.6,.72,1)); area((0,-6,5),(0,0,0),4,170,(1,.85,.7))
    br=mat('br','#c08a3e',.22,1); cyl(.42,.06,(-2.05,3.1,.03),br,.015); cyl(.03,2.5,(-2.05,3.1,1.25),br); sh=cyl(.72,.75,(-2.05,3.1,2.75),emit('sh','#ffb870',2.6),.01,64,r2=.46)
    for i,c in enumerate(['#6b2b20','#d8c7a4','#24403c']): box((1.5,1.05,.2),(2.15,2.9,.1+.2*i),mat('bk%d'%i,c,.6),.02,rot=(0,0,.1*(i-1)))
    lea=mat('lea','#5a2f18',.5); st=mat('ste','#d8dade',.15,1); W=Vector((.7,-1.9,.12)); cyl(.3,.12,W,st,.03); cyl(.262,.012,W+Vector((0,0,.062)),mat('di','#12312c',.25),.002)
    for sx in (-1,1): box((.62,.26,.035),W+Vector((sx*.55,0,-.06)),lea,.015,rot=(0,sx*.12,0))
    for a,L,wi in ((1.0,.2,.016),(2.6,.14,.022)): box((L,wi,.006),W+Vector((math.cos(a)*L/2,math.sin(a)*L/2,.073)),st,rot=(0,0,a))
    for i in range(12): a=i*math.pi/6; box((.04,.012,.005),W+Vector((math.cos(a)*.21,math.sin(a)*.21,.07)),st,rot=(0,0,a))
    cam((.2,-7.3,3.35),(-.08,.35,.98),52,2.4,(0,.9,1.1))
elif name=='blomma':  # ljusblå vägg, vitt bord, korallfärgade pioner
    world((.86,.92,1),.5); d=noise(mat('d','#f1ece4',.35,Coat_Weight=.25,Coat_Roughness=.2),'#e9e2d8','#f7f3ec',1.6,8,.5); box((16,11.6,.3),(0,-.7,-.15),d,.05)
    w=noise(mat('w','#8fb4d6',.9),'#83a9cd','#9cbedd',1.0,6,.4,(1,1,1),.12); box((16,.2,10),(0,5.1,4),w)
    r=laptop('#dfe0e4','#e9e9ec',glow='#f6eef4',gs=1.0); r[0].rotation_euler=(0,0,math.radians(-5)); sun((.8,.7,-.85),3.7,(1,.92,.8),.04); area((-6,-3,6),(0,0,0),5,330,(.95,.97,1)); area((5,-4,3),(0,0,1),4,80,(1,.93,.9)); leafshade(11,26,(-3.4,-1.5,4.5),1.5)
    import blomma_ as B
    vas=mat('vas','#2f5fae',.12,Coat_Weight=1); cyl(.40,1.15,(2.15,2.6,.575),vas,.08,64,r2=.27)
    for i,(x,y,z,a,b,o,c) in enumerate(((2.05,2.6,2.55,.05,-.12,1,None),(2.62,2.75,2.25,.1,.42,.85,1),(1.62,2.7,2.15,.0,-.42,.6,2))):
        f=B.build(o,(x,y,z),.52,('#b3202f','#ff6a4d','#ffb394') if c is None else (('#a81f4c','#f2639a','#ffd0df') if c==1 else ('#e0a03a','#ffd98a','#fff3d6')),stem=2.4,seed=i+3); f.rotation_euler=(a+.35,b,i)
    f=B.build(1,(.86,-1.98,.55),.40,('#b3202f','#ff6a4d','#ffb394'),stem=3.6,leaf=.8,seed=9); f.rotation_euler=(math.radians(69),0,math.radians(74))
    cam((-.2,-7.3,3.35),(.08,.35,.98),52,3.0,(0,.9,1.1))
elif name=='hjul':  # däckverkstad: grå betongblocksvägg, mörk stålbänk, orange verktygslåda, kallt lysrörsljus
    world((.70,.78,.9),.35); d=noise(mat('d','#2b2e33',.42,.55),'#24272b','#383c42',1.4,10,.3,(1,40,1),.08); box((16,11.6,.3),(0,-.7,-.15),d,.04)
    box((16,.12,.12),(0,-6.45,-.05),mat('kant','#9aa0a7',.3,1),.03)
    w=noise(mat('w','#b8bdc3',.9),'#aeb3b9','#c3c8cd',3.0,8,.5,(1,1,1),.25); mo=mat('mo','#a3a8ae',.95); box((16,.1,10),(0,5.2,4),mo)
    for r_ in range(14):
        for c_ in range(-8,9): box((1.575,.2,.685),(c_*1.6+(.8 if r_%2 else 0),5.08,.36+r_*.7),w,.025,2)
    r=laptop('#c9cbcf','#101113',glow='#f2f5f8',gs=1.0); r[0].rotation_euler=(0,0,math.radians(-4)); area((-4.5,-2.5,6),(0,0,0),4,520,(.88,.94,1)); area((0,.5,7.5),(0,0,0),6,330,(.92,.96,1),.6); area((5,-3,3),(0,0,1),3,110,(1,.82,.62)); area((3.6,1.2,2.6),(1.98,3.15,1.2),1.2,120,(.9,.95,1))
    import hjul_ as HJ; M=HJ.mats()
    for k in range(4): R,_=HJ.build(None,M,40,True); R.location=(1.98,3.15,.30+k*.56); R.scale=(.84,)*3; R.rotation_euler=(0,0,k*.7)
    tb=mat('tb','#ff5a12',.35,Coat_Weight=.6,Coat_Roughness=.2); dk=mat('dk','#1d1f22',.5,.6)
    box((1.5,.85,1.0),(-2.1,2.85,.5),tb,.04,4,rot=(0,0,.12))
    for k in range(3):
        e=box((1.36,.02,.006),(0,0,0),dk,0,1); e.location=Vector((-2.1,2.85,.5))+Matrix.Rotation(.12,3,'Z')@Vector((0,-.43,-.25+k*.3)); e.rotation_euler=(0,0,.12)
        h=box((.5,.05,.045),(0,0,0),mat('ha%d'%k,'#c9ccd1',.2,1),.015,2); h.location=Vector((-2.1,2.85,.5))+Matrix.Rotation(.12,3,'Z')@Vector((0,-.46,-.12+k*.3)); h.rotation_euler=(0,0,.12)
    st=mat('wst','#c9ccd1',.2,1); gr_=mat('wgr','#141517',.7)
    e=HJ.empty('wr'); e.location=(.55,-1.85,.05); e.rotation_euler=(0,0,math.radians(-22))
    cyl(.045,2.1,(0,0,0),st,.01,24,e,rot=(0,math.pi/2,0)); cyl(.06,.75,(-1.2,0,0),gr_,.02,24,e,rot=(0,math.pi/2,0)); cyl(.1,.12,(1.1,0,.01),st,.02,32,e); box((.1,.1,.14),(1.1,0,-.0),st,.01,2,e)
    random.seed(4); ch=mat('chr2','#e4e6ea',.1,1)
    for k in range(5):
        x,y=-1.15+random.uniform(-.35,.35),-1.85+random.uniform(-.25,.25); cyl(.07,.11,(x,y,.055),ch,.01,6,rot=(0,0,random.uniform(0,1))); cyl(.078,.022,(x,y,.011),ch,.005,32)
    cam((-.2,-7.3,3.35),(.06,.35,.98),52,3.0,(0,.9,1.1))
elif name=='pizza':  # pizzeria på kvällen: mörkgrönt kakel, vit marmor, varmt lampljus och glöd från vedugnen
    world((.16,.13,.11),1.0); import pizza_ as PZ
    d=mat('d','#eceae5',.18,Coat_Weight=.5,Coat_Roughness=.08); t=d.node_tree; N_=t.nodes; co=N_.new('ShaderNodeTexCoord'); mp=N_.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,1.3,1); nz=N_.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.6; nz.inputs['Detail'].default_value=12; nz.inputs['Distortion'].default_value=2.4; rp=N_.new('ShaderNodeValToRGB'); E=rp.color_ramp.elements
    E[0].position=.47; E[0].color=(*hx('#f1efea'),1); E[1].position=.53; E[1].color=(*hx('#f1efea'),1); q=E.new(.5); q.color=(*hx('#8d8f94'),1); q2=E.new(.49); q2.color=(*hx('#d6d5d2'),1)
    t.links.new(co.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],nz.inputs['Vector']); t.links.new(nz.outputs[0],rp.inputs[0]); t.links.new(rp.outputs[0],N_['Principled BSDF'].inputs['Base Color'])
    box((16,11.6,.3),(0,-.7,-.15),d,.05)
    box((16,.1,10),(0,5.2,4),mat('fog','#c9c4b8',.9)); tl=noise(mat('tl','#1d4a37',.12,Coat_Weight=1,Coat_Roughness=.05),'#173f2e','#24573f',2.2,4,.2,(1,1,1),.04)
    for r_ in range(23):
        for c_ in range(-11,12): box((.78,.14,.38),(c_*.8+(.4 if r_%2 else 0),5.1,.2+r_*.4),tl,.035,3)
    r=laptop('#c4c4c8',glow='#fbf1e2',gs=.95); r[0].rotation_euler=(0,0,math.radians(5))
    area((-4.2,-1.5,5.5),(0,0,.4),1.6,520,(1,.74,.46)); area((4.5,-3.5,4.5),(0,0,.6),3.5,230,(.78,.85,1)); area((0,-6,5),(0,0,0),4,170,(1,.88,.74)); area((6.5,1.5,1.2),(0,1,.6),2.5,260,(1,.45,.16))
    # basilika i kruka
    tc=noise(mat('tc','#b5593a',.8),'#a64e31','#c2673f',6,6,.3,(1,1,1),.2); cyl(.42,.9,(2.05,3.2,.45),tc,.05,64,r2=.32); cyl(.46,.16,(2.05,3.2,.86),tc,.03,64); cyl(.4,.02,(2.05,3.2,.93),mat('jo','#2b1a10',.95))
    lm=mat('bas2','#2c7426',.45,Subsurface_Weight=.25,Subsurface_Scale=.05); st=mat('ste','#3f6f2a',.6); random.seed(6)
    for i in range(34):
        a=random.uniform(0,6.28); h=random.uniform(.25,1.0); rr=random.uniform(.05,.3); base=Vector((2.05+rr*math.cos(a),3.2+rr*math.sin(a),.93+h))
        c=cyl(.012,h,base-Vector((0,0,h/2)),st,0,8); PZ.leaf(None,lm,base,a+random.uniform(-.5,.5),random.uniform(.3,.42),random.uniform(-.5,.3))
    # olivolja
    gl=mat('gls','#ffffff',.02,Transmission_Weight=1,IOR=1.45); oi=mat('oil','#b38a12',.02,Transmission_Weight=.9,IOR=1.47)
    B=Vector((-2.0,1.7,0)); cyl(.3,1.3,B+Vector((0,0,.65)),gl,.04,64); cyl(.27,1.0,B+Vector((0,0,.53)),oi,.02,64); cyl(.3,.3,B+Vector((0,0,1.45)),gl,.02,64,r2=.09); cyl(.09,.4,B+Vector((0,0,1.75)),gl,.01,48); cyl(.1,.12,B+Vector((0,0,1.98)),mat('kap','#c9ccd1',.25,1),.01,48)
    # träspade och tomater
    wd=noise(mat('wdp','#c79a63',.55),'#b5844f','#d8ad75',3,8,.5,(1,14,1),.05); e=bpy.data.objects.new('sp',None); bpy.context.collection.objects.link(e); e.location=(1.75,-1.55,.03); e.rotation_euler=(0,0,math.radians(-28))
    b=cyl(.85,.04,(0,0,0),wd,.015,96,e); b.scale=(1,.92,1); box((.3,1.6,.06),(0,-1.45,.01),wd,.02,3,e)
    tm=mat('tom','#c3241a',.25,Coat_Weight=.6,Coat_Roughness=.15); gs_=mat('gst','#3d6b26',.6)
    for x,y,s_ in ((-1.35,-1.75,.27),(-.85,-2.05,.24),(-1.6,-2.25,.25)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=s_,location=(x,y,s_*.86)); o_=bpy.context.object; fin(o_,tm,0,0,True); o_.scale=(1,1,.86)
        for k in range(5): a=k*1.256; box((.13,.03,.01),(x+.06*math.cos(a),y+.06*math.sin(a),s_*1.72),gs_,.005,2,rot=(0,-.3,a))
        cyl(.015,.08,(x,y,s_*1.75),gs_,0,8)
    fl=mat('fl','#fbf7f0',.9); random.seed(3)
    for i in range(150): q=random.uniform(.004,.013); box((q,q,q),(1.6+random.gauss(0,.6),-1.6+random.gauss(0,.35),.06+q/2 if math.dist((1.6+0,-1.6),(1.6,-1.6))<0 else q/2),fl)
    cam((-.2,-7.3,3.35),(.06,.35,.98),52,3.0,(0,.9,1.1))
elif name=='paket':  # packstation på ett lager: plommonfärgad vägg, björkplywood, kartonger, kallt fönsterljus med spröjsskuggor
    world((.78,.82,.95),.3); import paket_ as PK; M=PK.mats()
    d=noise(mat('d','#e3cba0',.5,Coat_Weight=.15,Coat_Roughness=.3),'#d7bb8b','#ecd8b2',1.3,10,.6,(1,14,1),.05); box((16,11.6,.3),(0,-.7,-.15),d,.05)
    for k in range(5): box((16,.01,.05),(0,-6.505,-.27+k*.06+.03),mat('ply%d'%k,'#d9bd8c' if k%2 else '#a98352',.6),0,1)
    w=noise(mat('w','#4a2448',.88),'#43203f','#522a50',1.2,6,.4,(1,1,1),.1); box((16,.2,10),(0,5.1,4),w)
    box((16,.14,.5),(0,4.95,.25),mat('sock','#3a1a37',.6),.02)
    r=laptop('#bfc0c4','#121214',glow='#fbf6ef',gs=.95); r[0].rotation_euler=(0,0,math.radians(-5))
    sun((.55,.8,-.6),3.6,(1,.95,.88),.02); area((-6,-3,6),(0,0,0),5,360,(.85,.9,1)); area((5,-4,3),(0,0,1),4,90,(1,.9,.82)); area((0,-6,5),(0,0,0),4,90,(1,.95,.9))
    # fönsterspröjs som bara kastar skugga
    for k in range(4):
        o=box((.12,.12,7),(-4.2+k*1.5,-6,6),mat('sp','#111111'),0); o.rotation_euler=(0,0,0); o.visible_camera=False; o.visible_glossy=False
    for k in range(3): o=box((7,.12,.12),(-2,-6,4.5+k*1.6),mat('sp2','#111111'),0); o.visible_camera=False; o.visible_glossy=False
    # staplade kartonger till höger
    for k,(x,y,z,s_,rz) in enumerate(((1.95,2.9,0,.8,.1),(1.9,2.85,.8+.07,.68,-.12),(1.98,2.9,1.55+.12,.55,.05))):
        G=PK.build(None,M,closed=True); G['R'].location=(x,y,z); G['R'].scale=(s_,)*3; G['R'].rotation_euler=(0,0,rz)
    # rulle med kraftpapper till vänster
    kp=noise(mat('kp','#b48550',.8),'#a87a46','#c0925d',2,6,.2,(1,1,8)); cyl(.34,2.6,(-1.95,3.0,1.3),kp,.02,96); cyl(.1,2.64,(-1.95,3.0,1.3),mat('kar','#7a5634',.7),.01,48); cyl(.3,2.2,(-2.6,3.4,1.1),kp,.02,96)
    # tejprulle och etikettark framför
    import hjul_ as HJ; HJ.ring(.26,.17,.2,M['tape'],None,.1,128,.01).location=(1.05,-1.95,0); HJ.ring(.17,.14,.205,mat('rk','#d8c9ad',.8),None,.1,96,.004).location=(1.05,-1.95,0)
    for k in range(4): box((.9,.62,.008),(-1.0+.01*k,-1.95,.004+.009*k),M['lab'],.003,2,rot=(0,0,-.18+.03*k))
    box((.5,.18,.003),(-1.12,-1.9,.04),M['ink'],0,1,rot=(0,0,-.09)); box((.13,.13,.003),(-.7,-1.9,.04),M['plum'],0,1,rot=(0,0,-.09))
    cam((-.2,-7.3,3.35),(.06,.35,.98),52,3.0,(0,.9,1.1))
elif name=='kula':  # nyårsfest: midnattsblå vägg med ljusslinga, ljust sidenbord, ballonger, partyhattar, konfetti och serpentiner
    world((.08,.1,.2),1.0)
    d=noise(mat('d','#e9e2d6',.32,Coat_Weight=.2,Coat_Roughness=.25,Sheen_Weight=.4),'#ddd5c7','#f3ede3',1.8,8,1.4,(1,1,1),.08); box((16,11.6,.3),(0,-.7,-.15),d,.05)
    w=noise(mat('w','#18224a',.85),'#141d40','#1d2856',1.1,6,.4,(1,1,1),.1); box((16,.2,10),(0,5.2,4),w)
    gd=mat('gd','#d6a54a',.25,1)
    for k in range(-6,7): box((.05,.06,10),(k*1.3,5.08,4),gd,.01)
    r=laptop('#c2c3c7','#111214',glow='#f6f0e6',gs=.95); r[0].rotation_euler=(0,0,math.radians(4))
    area((-4.5,-2,5.5),(0,0,.3),2,560,(1,.8,.58)); area((4.5,-3.5,4.5),(0,0,.6),3.5,260,(.7,.78,1)); area((0,-6,5),(0,0,0),4,190,(1,.9,.8)); area((2.5,1,6),(2,3,1),2,160,(1,.75,.85))
    # ljusslinga på väggen (blir mjuka ljusprickar i oskärpan)
    lm=emit('lmp','#ffcf86',14)
    for row,(z0,sag) in enumerate(((3.92,.0),)):
        for k in range(26):
            x=-7+k*.56; z=z0+.22*math.sin(x*1.1); bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.06,location=(x,4.98,z)); fin(bpy.context.object,lm,0,0,True)
    # ballonger till höger
    bl=[mat('b1','#d6a54a',.2,1),mat('b2','#1f2d66',.18,Coat_Weight=1,Coat_Roughness=.05),mat('b3','#f1ebe0',.25,Coat_Weight=1,Coat_Roughness=.05)]
    st=mat('str','#e8e0d0',.5)
    for k,(x,y,z,rr) in enumerate(((2.15,3.0,1.25,.55),(1.75,3.9,1.95,.5),(2.75,3.8,2.05,.55))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=rr,location=(x,y,z)); o=bpy.context.object; o.scale=(1,1,1.16); fin(o,bl[k],0,0,True)
        cyl(.06,.1,(x,y,z-rr*1.16-.03),bl[k],.01,24,r2=.015)
        top=Vector((x,y,z-rr*1.16-.08)); bot=Vector((2.1,3.0,0)); v=top-bot; c=cyl(.006,v.length,(top+bot)/2,st,0,6); c.rotation_euler=v.to_track_quat('Z','Y').to_euler()
    cyl(.16,.12,(2.1,3.0,.06),gd,.02,32)
    # partyhattar till vänster
    def hat(loc,rz,ca,cb,h=1.15,rad=.38):
        e=bpy.data.objects.new('hat',None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,rz); n=7
        for j in range(n):
            z0=h*j/n; r0=rad*(1-j/n); r1=rad*(1-(j+1)/n); cyl(r0,h/n,(0,0,z0+h/(2*n)),ca if j%2==0 else cb,0,64,e,r2=r1)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=.12,location=(0,0,h+.05)); p=bpy.context.object; fin(p,gd,0,0,True,e); p.modifiers.new('d','DISPLACE').strength=.03
        return e
    nv=mat('nv','#1f2d66',.4,Coat_Weight=.5); iv=mat('iv','#f1ebe0',.5); co=mat('co','#ff6f5e',.45)
    hat((-.95,-2.0,0),.3,nv,gd,.85,.28); hat((-2.25,2.6,0),-.4,co,iv,1.0,.34)
    # serpentiner och konfetti framför
    cols=[gd,mat('si','#dfe3ea',.2,1),co,nv,iv]
    for k,(x,y,col) in enumerate(((1.2,-1.85,gd),(-.25,-2.25,co),(.55,-2.75,cols[1]))):
        pts=[];
        for j in range(140): a=j*.22; pts.append((x+.18*math.cos(a)+j*.006,y+.18*math.sin(a)*.5,.09+.07*math.sin(a)+.0))
        cu=bpy.data.curves.new('s','CURVE'); cu.dimensions='3D'; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
        for p_,c_ in zip(sp.points,pts): p_.co=(*c_,1)
        cu.bevel_depth=.012; cu.bevel_resolution=1; ob=bpy.data.objects.new('s',cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(col); ob.rotation_euler=(0,0,k*1.1); ob.location=(0,0,0)
    random.seed(12)
    for i in range(260):
        x=random.gauss(0,1.5); y=-1.9+random.gauss(0,.55)
        if abs(x)<1.7 and y>-1.5: continue
        o=cyl(.045,.004,(x,y,.004),random.choice(cols),0,16); o.rotation_euler=(random.uniform(-.2,.2),random.uniform(-.2,.2),0)
    for i in range(60):
        x=random.uniform(-3,3); y=random.uniform(1.6,3.2)
        if abs(x)<1.7: continue
        o=cyl(.045,.004,(x,y,.004),random.choice(cols),0,16)
    cam((-.2,-7.3,3.35),(.06,.35,.98),52,3.0,(0,.9,1.1))
else:  # bageri: varmt trä, mjöl, fönsterljus från höger
    world((1,.86,.75),.4); d=noise(mat('d','#c08e5c',.5),'#a8713f','#d3a26e',1.6,12,1.0,(1.1,8,1),.2); box((16,11.6,.3),(0,-.7,-.15),d,.05)
    w=noise(mat('w','#e3a68f',.9),'#d58f76','#e2a48c',1.0,6,.4,(1,1,1),.12); box((16,.2,10),(0,5.1,4),w)
    r=laptop('#d9cdbf',glow='#fff0dc',gs=1.0); r[0].rotation_euler=(0,0,math.radians(5)); sun((-.8,.7,-.8),4.2,(1,.82,.6),.04); area((6,-3,6),(0,0,0),5,360,(1,.93,.85)); area((-5,-4,3),(0,0,1),4,70,(.9,.92,1)); leafshade(9,34,(3.6,-1.6,4.4),1.5)
    import bulle_ as bulle; bulle.build(1.0,loc=(-.78,-1.95,.02),scale=.33,plate=True); bulle.build(1.0,loc=(-2.1,2.7,.1),scale=.42,plate=True,seed=5)
    mg=mat('mg','#f4ede2',.35); cyl(.36,.72,(2.0,2.6,.36),mg,.05); torus(.22,.055,(2.38,2.6,.38),mg,rot=(math.pi/2,0,0)); cyl(.31,.01,(2.0,2.6,.70),mat('kf','#24110a',.1))
    fl=mat('fl','#fff8ee',.9); random.seed(3)
    for i in range(160): q=random.uniform(.004,.014); box((q,q,q),(.75+random.gauss(0,.5),-1.95+random.gauss(0,.2),q/2),fl)
    cam((-.2,-7.3,3.35),(-.07,.35,.98),52,3,(0,.9,1.1))
json.dump(corners(r[1],r[3],r[4]),open(f'{name}_c.json','w')); s.render.image_settings.file_format='PNG'; s.render.filepath=f'//{name}_{pct}.png' if 0 else f'/home/claude/sajt/{name}_{pct}.png'; bpy.ops.render.render(write_still=True)
