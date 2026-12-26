from lib import *
def ring(ro,ri,h,m,par,z=0,n=160,bev=.012):
    vs=[];fs=[]
    for i in range(n):
        a=i/n*2*math.pi
        for r,zz in((ro,-h/2),(ro,h/2),(ri,h/2),(ri,-h/2)): vs.append((r*math.cos(a),r*math.sin(a),zz+z))
    for i in range(n):
        for j in range(4): fs.append((i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4))
    me=bpy.data.meshes.new('r'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('r',me); bpy.context.collection.objects.link(o); return fin(o,m,bev,3,True,par)
def empty(name,par=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e)
    if par: e.parent=par
    return e
def mats():
    M={}
    M['rub']=noise(mat('rub','#141517',.78),'#101113','#1c1d20',40,6,0,(1,1,1),.25)
    M['al']=mat('alu','#c7cbd1',.22,1); M['gun']=mat('gun','#3a3e44',.3,1); M['chr']=mat('chr','#e4e6ea',.08,1)
    M['disc']=noise(mat('disc','#8d9196',.35,1),'#7c8086','#a3a7ac',30,4,0,(1,1,1),.1); M['hub']=mat('hub','#55595f',.45,1)
    M['cal']=mat('cal','#ff5a12',.32,Coat_Weight=.8,Coat_Roughness=.15); M['dot']=mat('dot','#1a1b1d',.6); M['stud']=mat('stud','#d9dce0',.18,1)
    return M
def build(par=None,M=None,tread=54,studs=True):
    """vinterhjul i delar. axel = lokal Z, framsidan åt +Z. returnerar grupper"""
    M=M or mats(); R=empty('hjul',par); G={}
    # nav, bromsskiva och ok (sitter på bilen)
    g=G['hub']=empty('hub',R)
    cyl(.17,.22,(0,0,-.08),M['hub'],.012,64,g); ring(.53,.2,.05,M['disc'],g,-.16,192,.006); cyl(.205,.12,(0,0,-.1),M['hub'],.01,64,g)
    for i in range(32):
        a=i/32*2*math.pi; r=.33+.09*(i%2); cyl(.014,.052,(r*math.cos(a),r*math.sin(a),-.16),M['dot'],0,12,g)
    for i in range(5):
        a=i/5*2*math.pi+math.pi/2; cyl(.017,.2,(.11*math.cos(a),.11*math.sin(a),.08),M['chr'],.004,16,g)
    c=G['cal']=empty('cal',R)
    for dz in(-.24,-.08): box((.34,.17,.07),(0,.47,dz),M['cal'],.03,4,c)
    box((.34,.07,.24),(0,.575,-.16),M['cal'],.03,4,c)
    # fälg
    g=G['rim']=empty('rim',R)
    ring(.685,.64,.58,M['al'],g,0,192); ring(.73,.62,.05,M['al'],g,.29,192,.018); ring(.72,.64,.04,M['al'],g,-.29,192)
    cyl(.2,.09,(0,0,.2),M['al'],.02,64,g); cyl(.07,.035,(0,0,.255),M['gun'],.012,48,g)
    for i in range(5):
        a=i/5*2*math.pi+math.pi/2
        for d in(-.13,.13):
            b=a+d*.55; e=empty('sp',g); e.rotation_euler=(0,0,b); box((.46,.075,.085),(.41,0,.2-.0),M['al'],.025,3,e,(0,.10,0))
        q=a+math.pi/5; cyl(.03,.03,(.55*math.cos(q),.55*math.sin(q),.21),M['gun'],.006,20,g) if 0 else None
    # däck
    g=G['tyre']=empty('tyre',R); n=192; P=[]; m=44
    for j in range(m):
        t=j/m*2*math.pi; cs,sn=math.cos(t),math.sin(t); P.append((.815+.165*math.copysign(abs(cs)**.42,cs),.315*math.copysign(abs(sn)**.55,sn)))
    vs=[(r*math.cos(i/n*2*math.pi),r*math.sin(i/n*2*math.pi),z) for i in range(n) for r,z in P]; fs=[(i*m+j,i*m+(j+1)%m,((i+1)%n)*m+(j+1)%m,((i+1)%n)*m+j) for i in range(n) for j in range(m)]
    me=bpy.data.meshes.new('ty'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('ty',me); bpy.context.collection.objects.link(o); fin(o,M['rub'],0,0,True,g); o.modifiers.new('s','SUBSURF').render_levels=1
    S=G['studs']=[]
    for i in range(tread):
        for k,z in enumerate((-.175,0,.175)):
            a=(i+(.5 if k==1 else 0))/tread*2*math.pi+(.03 if k==2 else 0); e=empty('tb',g); e.rotation_euler=(0,0,a)
            box((.05,.085 if k!=1 else .07,.13),(.975,0,z),M['rub'],.012,2,e,(.0,0,.18*(1 if k else -1)))
            if studs and k!=1 and i%2==k//2:
                s=cyl(.011,.06,(1.0,0,z),M['stud'],0,10,e,rot=(0,math.pi/2,0)); s['r']=1.0; S.append(s)
    # hjulmuttrar
    G['nuts']=[]
    for i in range(5):
        a=i/5*2*math.pi+math.pi/2; e=empty('nut',R); e.location=(.11*math.cos(a),.11*math.sin(a),0); e['z']=.255
        cyl(.036,.06,(0,0,0),M['chr'],.006,6,e); cyl(.04,.012,(0,0,-.03),M['chr'],.003,32,e); G['nuts'].append(e)
    return R,G
