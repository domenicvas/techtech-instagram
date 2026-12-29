import sys,os; from lib import *
name,res,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); N=200; frames=range(N) if len(sys.argv)<5 else [int(x) for x in sys.argv[4].split(',')]
io=lambda x:(lambda x:x*x*x*(x*(6*x-15)+10))(max(0,min(1,x))); eo=lambda x:1-(1-max(0,min(1,x)))**3
seg=lambda u,a,b:(u-a)/(b-a)
def setup():
    s=reset(); s.render.resolution_x=s.render.resolution_y=res; s.cycles.samples=spp; s.cycles.max_bounces=6; s.render.film_transparent=True; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.use_persistent_data=True; return s
def out(s,i): s.render.filepath=f'/home/claude/sajt/o/{name}/{i:03d}.png'; bpy.ops.render.render(write_still=True)
os.makedirs(f'o/{name}',exist_ok=True)
if name=='klocka':
    s=setup(); world((.75,.85,1),.35); area((-5,-3,5),(0,0,0),3,620,(1,.95,.88)); area((5,-2,2),(0,0,0),1.2,420,(.75,.88,1),4); area((0,4,5),(0,0,0),4,420,(1,.8,.6)); area((-1,-9,3.5),(0,0,0),4,420)
    P=bpy.data.objects.new('P',None); bpy.context.collection.objects.link(P); stl=mat('stl','#d5d8dd',.16,1); br=mat('br','#d9a24e',.2,1); dk=mat('dk','#5b5f66',.3,1); dial=mat('dial','#0f3b34',.22,.3,Coat_Weight=1); wh=mat('wh','#f7f4ea',.4); ru=mat('ru','#c2123a',.05,Transmission_Weight=.6); gl=mat('gl','#ffffff',.0,Transmission_Weight=1,IOR=1.12)
    L={}
    def lay(k,z):
        e=bpy.data.objects.new(k,None); bpy.context.collection.objects.link(e); e.parent=P; L[k]=(e,z); return e
    def ring(ro,ri,h,m,par,z=0):
        n=160; vs=[];fs=[]
        for i in range(n):
            a=i/n*2*math.pi
            for r,zz in((ro,-h/2),(ro,h/2),(ri,h/2),(ri,-h/2)): vs.append((r*math.cos(a),r*math.sin(a),zz+z))
        for i in range(n):
            for j in range(4): fs.append((i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4))
        me=bpy.data.meshes.new('r'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('r',me); bpy.context.collection.objects.link(o); return fin(o,m,.022,3,True,par)
    def gear(R,t,h,m,par,loc,hole=.62):
        vs=[];fs=[];n=t*4
        for i in range(n):
            a=(i+.5)/n*2*math.pi; r=R if i%4 in(1,2) else R*.88
            for q,zz in((r,-h/2),(r,h/2),(R*hole,h/2),(R*hole,-h/2)): vs.append((q*math.cos(a),q*math.sin(a),zz))
        for i in range(n):
            for j in range(4): fs.append((i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4))
        me=bpy.data.meshes.new('g'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('g',me); bpy.context.collection.objects.link(o); fin(o,m,.006,2,True,par); o.location=loc
        for k in range(5): a=k/5*2*math.pi; box((R*hole,R*.09,h*.8),(math.cos(a)*R*hole/2,math.sin(a)*R*hole/2,0),m,.004,2,o,(0,0,a))
        cyl(R*.16,h*1.5,(0,0,0),m,.005,32,o); cyl(R*.08,h*1.7,(0,0,0),ru,.003,24,o); return o
    e=lay('back',-1.95); cyl(1.02,.07,(0,0,-.19),stl,.02,parent=e); ring(.8,.76,.02,dk,e,-.235)
    e=lay('case',-1.95); ring(1.16,.98,.36,stl,e,-.02)
    for sx in(-1,1):
        for sy in(-1,1): box((.2,.46,.2),(sx*.56,sy*1.12,-.09),stl,.05,4,e,(sy*-.28,0,0))
    c=cyl(.12,.2,(1.27,0,0),stl,.02,28,e,rot=(0,math.pi/2,0))
    e=lay('move',-.62); cyl(.93,.05,(0,0,-.1),dk,.01,parent=e); G=[gear(.36,26,.045,br,e,(-.28,.3,-.03)),gear(.25,18,.045,br,e,(.3,.36,-.03)),gear(.3,22,.045,stl,e,(.32,-.22,-.02)),gear(.21,16,.045,br,e,(-.2,-.32,-.03)),gear(.15,12,.05,stl,e,(-.6,-.12,-.02))]
    for a in range(6): cyl(.035,.03,(.82*math.cos(a*1.05+.4),.82*math.sin(a*1.05+.4),-.06),br,.005,20,e)
    e=lay('dial',.68); cyl(.955,.03,(0,0,.045),dial,.005,parent=e)
    for i in range(12): a=i*math.pi/6; box((.2 if i%3==0 else .13,.045,.03),(.79*math.cos(a),.79*math.sin(a),.07),stl,.006,2,e,(0,0,a))
    for i in range(60):
        if i%5: a=i*math.pi/30; box((.04,.008,.004),(.88*math.cos(a),.88*math.sin(a),.063),wh,0,1,e,(0,0,a))
    ha=lay('hands',.98); H=[]
    for Ln,wd,z,m,a0 in((.48,.06,.1,wh,2.55),(.74,.042,.125,wh,.55),(.86,.014,.145,mat('sek','#ff6a3d',.3),4.2)):
        h=bpy.data.objects.new('h',None); bpy.context.collection.objects.link(h); h.parent=ha; h.rotation_euler=(0,0,a0); box((Ln,wd,.018),(Ln/2-.08,0,z),m,.006,2,h); H.append((h,a0))
    cyl(.05,.08,(0,0,.13),br,.01,32,ha)
    e=lay('bezel',1.95); ring(1.17,.96,.1,stl,e,.2); e=lay('glas',1.95); cyl(.97,.035,(0,0,.235),gl,.012,parent=e).visible_shadow=False
    cam((0,-9.6,0),(0,0,0),88)
    for i in frames:
        u=i/(N-1); ex=io(seg(u,.22,.5))*(1-io(seg(u,.84,1)))
        for k,(o,z) in L.items(): o.location=(0,0,z*ex*1.02)
        P.rotation_euler=(math.radians(62-14*ex),0,math.radians(-26+u*30)); P.rotation_euler=(Matrix.Rotation(math.radians(10*ex),3,'Y')@Matrix.Rotation(math.radians(-50*ex),3,'Z')@Matrix.Rotation(math.radians(70),3,'X')@Matrix.Rotation(math.radians(-14+28*u),3,'Z')).to_euler(); P.scale=((1.3-.55*ex),)*3
        for j,g in enumerate(G): g.rotation_euler=(0,0,u*9*(-1)**j*(.3/[.36,.25,.3,.21,.15][j]))
        for (h,a0),v in zip(H,(.2,1.4,6.28)): h.rotation_euler=(0,0,a0-u*v)
        out(s,i)
elif name=='hjul':  # vinterhjul monteras: fälg, däck, dubbar, muttrar
    import hjul_ as HJ
    s=setup(); world((.78,.84,.92),.35); area((-5,-4,5),(0,0,0),3,700,(.92,.96,1)); area((5,-2,2.5),(0,0,0),1.2,520,(1,.78,.55),4); area((0,5,4),(0,0,0),4,520,(.8,.88,1)); area((-1,-9,3.5),(0,0,0),4,300)
    P=HJ.empty('P'); C=HJ.empty('C',P); S=HJ.empty('S',C); R,G=HJ.build(C)
    for k in('hub','rim','tyre'): G[k].parent=S
    for e in G['nuts']: e.parent=S
    rd=random.Random(5); ST=[(o,rd.uniform(.37,.45)) for o in G['studs']]
    cam((0,-9.6,0),(0,0,0),88)
    for i in frames:
        u=i/(N-1); a=io(seg(u,.16,.27)); b=io(seg(u,.25,.39)); c=io(seg(u,.56,.69)); f=io(seg(u,.70,1))
        G['rim'].location.z=1.05*(1-a); G['tyre'].location.z=2.0*(1-b)
        for k,e in enumerate(G['nuts']):
            q=io(seg(u,.56+.018*k,.66+.018*k)); e.location.z=e['z']+(.8+1.9*(1-io(seg(u,.25,.40))))*(1-q); e.rotation_euler=(0,0,-q*9)
        for o,t0 in ST:
            q=seg(u,t0,t0+.06); o.hide_render=q<0; q=eo(q); o.location.x=1.0+.35*(1-q)
        C.location.z=-.5*(2.0*(1-b)+ (.8+1.9*(1-io(seg(u,.25,.40))))*(1-c))*.5
        S.rotation_euler=(0,0,-(u*.6+f*4.2))
        yaw=-60+36*f; P.rotation_euler=(Matrix.Rotation(math.radians(-14+6*f),3,'X')@Matrix.Rotation(math.radians(yaw),3,'Z')@Matrix.Rotation(math.radians(90),3,'X')).to_euler()
        P.scale=((.9+.32*b+.06*f),)*3; P.location=(.05*(1-b),0,-.75*(1-b)-.13*(1-c)*b)
        out(s,i)
elif name=='kula':  # discokula byggs: spegelbitar virvlar in band för band, guldlock, sedan snurr
    import kula_ as KU
    s=setup(); world((.1,.12,.2),1); KU.reflworld(.9)
    area((-5,-4,5),(0,0,0),2.5,650,(1,.9,.75)); area((5,-2,2.5),(0,0,0),1.2,480,(.7,.8,1),4); area((0,5,4),(0,0,0),3,380,(1,.7,.85)); area((-1,-9,3.5),(0,0,0),4,260); area((3,-6,-3),(0,0,0),1.5,260,(1,.78,.45))
    G=KU.build(); R,S=G['R'],G['S']; cam((0,-9.6,0),(0,0,0),88)
    for i in frames:
        u=i/(N-1); f=io(seg(u,.70,1)); sc=.82+.5*io(seg(u,.10,.75)); KU.pose(G,u,cl=.84/sc)
        S.rotation_euler=(0,0,u*1.1+f*4.6); R.rotation_euler=(math.radians(16-6*f),0,0)
        R.scale=(sc,)*3; R.location=(0,0,-.12*sc)
        out(s,i)
elif name=='hus':
    s=setup(); world((.8,.88,1),.55); S=sun((.75,.65,-.9),4,(1,.9,.76),.05); A=area((-5,-6,5),(0,0,1),5,260,(.9,.95,1))
    P=bpy.data.objects.new('P',None); bpy.context.collection.objects.link(P); con=noise(mat('con','#c9c6bf',.8),'#b9b6af','#d5d2cb',4); gr=noise(mat('gr','#6f8a4e',.95),'#55713a','#86a35e',9,8,0,(1,1,1),.8); jord=noise(mat('jo','#6a4b35',.95),'#51382a','#7b5940',6); wd=noise(mat('wd','#b17a48',.55),'#97622f','#c89058',2.5,8,.4,(14,14,1)); bk=mat('bk','#22252a',.6); vit=mat('vit','#f3f0ea',.7); gl=mat('gl','#a8c4cc',.05,.0,Transmission_Weight=.85,IOR=1.1); lmp=emit('lmp','#ffc070',0); lb=lmp.node_tree.nodes['Principled BSDF']; dck=noise(mat('dck','#a98058',.6),'#8c6640','#b98e62',2,6,.3,(1,16,1)); pine=mat('pine','#2f5a3c',.85); vat=mat('vat','#3fa3b5',.05,Coat_Weight=1)
    parts=[]
    def add(o,t0,mode,d=.075): o.parent=P; parts.append((o,Vector(o.location),t0,mode,d)); return o
    add(box((4.5,3.7,.4),(0,0,-.2),jord,.06),-.2,'g'); add(box((4.5,3.7,.09),(0,0,.045),gr,.04),-.2,'g')
    add(box((2.9,1.75,.12),(-.2,.35,.15),con,.015),.10,'up'); add(box((3.3,.75,.07),(-.05,-.9,.13),dck,.01),.16,'up'); add(box((1.15,.6,.04),(1.35,-1.35,.085),vat,.01),.62,'up')
    t=.2
    for x,y,w,d,m in((-.2,1.18,2.8,.08,vit),(-1.58,.35,.08,1.7,wd),(1.18,.35,.08,1.7,vit)): add(box((w,d,1.1),(x,y,.76),m,.008),t,'dn'); t+=.035
    add(box((2.6,1.5,.05),(-.2,.35,.24),dck),.19,'up'); add(box((.06,1.4,1.05),(.25,.4,.74),vit,.005),.3,'dn')
    for k in range(6): add(box((.05,.05,1.1),(-1.55+.54*k,-.5,.76),bk,.005),.32+.012*k,'dn')
    for k in range(5): add(box((.48,.02,1.02),(-1.28+.54*k,-.5,.76),gl),.40+.015*k,'side')
    add(box((3.15,2.35,.1),(-.2,.25,1.36),bk,.012),.48,'dn'); add(box((1.75,1.6,.95),(-.65,.35,1.88),wd,.01),.54,'dn'); add(box((1.0,.03,.62),(-.65,-.46,1.9),gl),.6,'side')
    add(box((.8,.02,.5),(-.65,-.445,1.9),lmp),.6,'side')
    vs=[(-1.05,-1.0,0),(1.05,-1.0,0),(1.05,1.0,0),(-1.05,1.0,0),(-1.05,0,.78),(1.05,0,.78)]; me=bpy.data.meshes.new('t'); me.from_pydata(vs,[],[(0,1,5,4),(2,3,4,5),(1,2,5),(3,0,4),(0,3,2,1)]); r=bpy.data.objects.new('t',me); bpy.context.collection.objects.link(r); r.location=(-.65,.35,2.35); fin(r,bk,.012,2,False); add(r,.64,'dn'); add(box((.2,.2,.75),(-1.15,.65,2.95),con,.01),.69,'dn')
    for x,y,z in((-.9,.5,.6),(.7,.5,.6)): add(box((.5,.05,.6),(x,1.1,z+.1),lmp),.45,'dn')
    for k in range(4): add(cyl(.028,.28,(-1.5+.95*k,-1.45,.2),lmp,0,16),.72+.01*k,'gro')
    for x,y,h,t0 in((-1.95,1.4,1.7,.62),(1.85,1.35,2.1,.66),(1.95,.3,1.35,.7),(-1.95,-.6,1.15,.73),(1.55,1.0,1.4,.75)):
        e=bpy.data.objects.new('tr',None); bpy.context.collection.objects.link(e); e.location=(x,y,.09); cyl(.045,.3,(0,0,.15),jord,0,12,e)
        for q in range(5): cyl(.36*(1-q*.16)*h/1.7,.42*h/1.7,(0,0,.33+q*.27*h/1.7),pine,0,18,e,r2=.02)
        add(e,t0,'gro')
    # ljus inne på kvällen
    il=[]
    for x in(-.8,.7): l=bpy.data.lights.new('i','POINT'); l.energy=0; l.color=(1,.66,.32); l.shadow_soft_size=.15; o=bpy.data.objects.new('i',l); bpy.context.collection.objects.link(o); o.location=(x,.35,1.0); o.parent=P; il.append(l)
    cam((0,-13,5.6),(0,0,1.0),74); bg=s.world.node_tree.nodes['Background']
    for i in frames:
        u=i/(N-1); P.rotation_euler=(0,0,math.radians(38-66*io(u)*.9)); n=io(seg(u,.76,.92))
        for o,l,t0,md,d in parts:
            k=seg(u,t0,t0+d); v=u>=t0; e=eo(k); o.hide_render=not v; o.location=l
            if md=='dn': o.location=l+Vector((0,0,(1-e)*2.2))
            if md=='up': o.location=l+Vector((0,0,-(1-e)*.35)); o.scale=(e,e,1) if e>.01 else (.01,.01,1)
            if md=='side': o.location=l+Vector((0,-(1-e)*1.6,0))
            if md=='gro': q=max(.01,1+2.2*(min(1,k)-1)**3+1.2*(min(1,k)-1)**2); o.scale=(q,q,q)
        S.data.energy=4*(1-n)+.12*n; S.data.color=(1*(1-n)+.5*n,.9*(1-n)+.65*n,.76*(1-n)+1*n); A.data.energy=260*(1-n)+70*n; A.data.color=(.9-.45*n,.95-.3*n,1); bg.inputs[1].default_value=.55*(1-n)+.22*n; bg.inputs[0].default_value=(.8-.5*n,.88-.4*n,1,1); lb.inputs['Emission Strength'].default_value=7*n
        for l in il: l.energy=55*n
        out(s,i)
elif name=='blomma':
    import blomma_ as B
    for i in frames:
        u=i/(N-1); s=setup(); world((.95,.96,1),.6); area((-4,-4,6),(0,0,.3),3,430,(1,.97,.93)); area((5,-1,3),(0,0,.3),2,230,(1,.85,.75)); area((0,5,4),(0,0,.4),3,300,(1,.9,.95)); op=io(seg(u,.10,.80))
        R=B.build(op,(0,0,.25-.05*op),1.32,stem=5.2,seed=2); R.rotation_euler=(Matrix.Rotation(math.radians(24+18*op),3,'X')@Matrix.Rotation(math.radians(-25+70*u),3,'Z')).to_euler(); cam((0,-11,1.0),(0,0,.0),80); out(s,i)
elif name=='pizza':  # margherita: degboll -> botten -> sås -> ost -> vedugn -> basilika
    import pizza_ as PZ; rk=random.Random(7); T0=[.28+.011*k+rk.uniform(0,.01) for k in range(11)]
    for i in frames:
        u=i/(N-1); s=setup(); world((1,.93,.85),.45); bk=io(seg(u,.46,.68)); gl=math.sin(math.pi*min(1,max(0,seg(u,.44,.72))))
        area((-4,-4,6),(0,0,.3),3,470,(1,.95,.88)); area((5,-1,3),(0,0,.3),2,200+520*gl,(1,.62,.32)); area((0,5,4),(0,0,.4),3,280,(1,.9,.8)); area((-1,-9,3.5),(0,0,0),4,140)
        p=dict(flat=io(seg(u,.07,.22)),sauce=io(seg(u,.21,.31)),cheese=[seg(u,t,t+.05) for t in T0],bake=bk,basil=[seg(u,.70+.02*k,.75+.02*k) for k in range(6)])
        R=PZ.build(p); sc=1.55+.22*io(seg(u,.07,.22)); R.scale=(sc,)*3; R.location=(0,0,-.25)
        R.rotation_euler=(Matrix.Rotation(math.radians(4*math.sin(u*5)),3,'X')@Matrix.Rotation(math.radians(-20+80*u),3,'Z')).to_euler()
        cam((0,-7.4,6.6),(0,0,.05),80); out(s,i)
elif name=='paket':  # kartong packas: varor -> flikar -> tejp -> etikett
    import paket_ as PK
    for i in frames:
        u=i/(N-1); s=setup(); world((.95,.93,1),.5); area((-4,-4,6),(0,0,.3),3,520,(1,.97,.94)); area((5,-1,3),(0,0,.3),2,260,(.85,.9,1)); area((0,5,4),(0,0,.4),3,300,(1,.88,.95)); area((-1,-9,3.5),(0,0,0),4,140)
        p=dict(items=[seg(u,.15,.24),seg(u,.23,.32),seg(u,.31,.40)],inner=seg(u,.43,.52),outer=seg(u,.51,.61),tape=io(seg(u,.62,.72)),label=seg(u,.74,.82))
        G=PK.build(p); R=G['R']; R.location=(0,0,-.62); R.scale=(1.5,)*3
        R.rotation_euler=(Matrix.Rotation(math.radians(-38+70*io(u)),3,'Z')).to_euler()
        cam((0,-6.6,6.6),(0,0,.28),70); out(s,i)
else:
    import bulle_
    for i in frames:
        u=i/(N-1); s=setup(); world((1,.95,.88),.5); area((-4,-3,6),(0,0,.3),3,470,(1,.95,.88)); area((5,-1,3),(0,0,.3),2,240,(1,.8,.55)); area((0,5,4),(0,0,.4),3,260,(1,.86,.7)); b=io(seg(u,.18,.6)); R=bulle_.build(b,sugar=u>.52); k=.82+.3*b
        R.scale=(k*1.32,k*1.32,k*1.32); tilt=30+14*math.sin(u*3.14); R.rotation_euler=(Matrix.Rotation(math.radians(tilt),3,'X')@Matrix.Rotation(math.radians(-30+150*u),3,'Z')).to_euler(); R.location=(0,0,-.35)
        random.seed(8)
        for g in R.children:
            if g.name.startswith('sugar'):
                t0=random.uniform(.54,.76); q=seg(u,t0,t0+.07); g.hide_render=q<0; g.location.z=g['z']+max(0,1-q)**1*2.3
        cam((0,-9.5,1.6),(0,0,.1),80); out(s,i)
