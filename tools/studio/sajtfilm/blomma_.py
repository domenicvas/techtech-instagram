from lib import *
def bmat(name,base,tip,edge):
    m=mat(name,'#ffffff',.48,Subsurface_Weight=.35,Subsurface_Scale=.12,Sheen_Weight=.25); t=m.node_tree;N=t.nodes;b=N['Principled BSDF'];a=N.new('ShaderNodeAttribute');a.attribute_name='pc';r=N.new('ShaderNodeValToRGB');e=r.color_ramp.elements;e[0].position=0;e[0].color=(*hx(base),1);e[1].position=1;e[1].color=(*hx(edge),1);q=e.new(.55);q.color=(*hx(tip),1)
    t.links.new(a.outputs['Fac'],r.inputs[0]);t.links.new(r.outputs[0],b.inputs['Base Color']);n=N.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;co=N.new('ShaderNodeTexCoord');bp=N.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.18;bp.inputs['Distance'].default_value=.03;t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal']);return m
def petal(par,m,az,L,W,p0,p1,r0,z0,ruf,seed,notch=.0,wrap=1.):
    nu,nv=20,17;vs=[];fs=[];col=[];rd=random.Random(seed);a1,a2=rd.uniform(0,6),rd.uniform(0,6)
    C=[(r0,z0)]
    for i in range(1,nu+1):
        s=(i-.5)/nu;ph=math.radians(p0+(p1-p0)*s);C.append((C[-1][0]+math.sin(ph)*L/nu,C[-1][1]+math.cos(ph)*L/nu))
    for i,(r,z) in enumerate(C):
        s=i/nu;w=W*(math.sin(math.pi*min(1,.06+.80*s**.85))**.62)*(1-.35*max(0,s-.8)/.2);ph=math.radians(p0+(p1-p0)*s);nr,nz=-math.cos(ph),math.sin(ph)
        for j in range(nv):
            t=j/(nv-1)*2-1;cup=.20*w*(t*t)*(1-.5*s);rf=ruf*s**3*(math.sin(t*3.1+a1)+.45*math.sin(t*5.6+a2))*.045*L;d=cup+rf;ex=-notch*L*s**6*math.cos(t*2.2)**2*.12
            rr=r+nr*d+math.sin(ph)*ex;zz=z+nz*d+math.cos(ph)*ex;rw=max(.12,abs(r)+.16);ang=t*w/rw*wrap;ang=max(-1.9,min(1.9,ang));
            x1,y1=rr*math.cos(az+ang),rr*math.sin(az+ang);tx=t*w;x2,y2=rr*math.cos(az)-tx*math.sin(az),rr*math.sin(az)+tx*math.cos(az);k=min(1,max(0,(r-.15)/.9));vs.append((x1*(1-k)+x2*k,y1*(1-k)+y2*k,zz));col.append(min(1,s*.92+.08*abs(t)))
    for i in range(nu):
        for j in range(nv-1):a=i*nv+j;fs.append((a,a+1,a+nv+1,a+nv))
    me=bpy.data.meshes.new('p');me.from_pydata(vs,[],fs);at=me.attributes.new('pc','FLOAT','POINT');at.data.foreach_set('value',col);o=bpy.data.objects.new('p',me);bpy.context.collection.objects.link(o);fin(o,m,0,0,True,par);sd=o.modifiers.new('t','SOLIDIFY');sd.thickness=.012;o.modifiers.new('s','SUBSURF').render_levels=1;return o
def build(op,loc=(0,0,0),scale=1,cols=('#b3202f','#ff6a4d','#ffb394'),stem=3.0,leaf=1.0,seed=0,mats=None):
    """pion: op 0 = knopp, 1 = fullt utslagen"""
    R=bpy.data.objects.new('blom',None);bpy.context.collection.objects.link(R);m,gm=mats or (bmat('pet%d'%seed,*cols),noise(mat('grn%d'%seed,'#4f7a45',.5),'#3e6a3a','#6d9a58',6));rd=random.Random(seed+1);lay=7;az=0
    for k in range(lay):
        f_=k/(lay-1);n=[5,5,6,7,8,8,9][k];o=max(0,min(1,op*1.55-(1-f_)*.55));o=o*o*(3-2*o)
        L=.78+.62*f_;W=.36+.24*f_
        for i in range(n):
            az=(i+.5*(k%2))/n*2*math.pi+rd.uniform(-.12,.12)+k*.37;j=rd.uniform(-6,6);c0,c1=30+7*f_,-46+4*f_;o0,o1=8+74*f_**1.05,-34+122*f_**1.25
            petal(R,m,az,L*(1+rd.uniform(-.06,.06))*(.9+.1*o),W*(.86+.14*o),c0+(o0-c0)*o+j*o,c1+(o1-c1)*o+j*o,.03+.05*f_,.02-.05*f_,.35+1.0*o,seed*100+k*20+i,1)
    for i in range(5): petal(R,gm,i/5*6.283+.3,.52,.24,34+62*op,-10+90*op,.07,-.06,.2,900+i,0)
    vs=[(0,0,-.02)];pr=Vector((0,0,0))
    if stem:
        n=16;pts=[Vector((.10*math.sin(i/n*2.2)*stem/3,.05*i/n,-.05-stem*i/n)) for i in range(n+1)]
        for a,b in zip(pts,pts[1:]):
            d=b-a;c=cyl(.05,d.length*1.08,(a+b)/2,gm,0,14,R);c.rotation_euler=d.to_track_quat('Z','Y').to_euler()
        for i,(zz,a) in enumerate(((.42,.4),(.52,3.4),(.72,1.9))):
            e=bpy.data.objects.new('l',None);bpy.context.collection.objects.link(e);e.parent=R;q=pts[int(zz*n)];e.location=q;petal(e,gm,a,1.15*leaf*(.55+.45*op),.27*leaf,28+30*op,45+62*op,.03,0,.35,40+i,-.8)
    R.location=loc;R.scale=(scale,)*3;return R
