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
