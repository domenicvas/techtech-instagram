from lib import *
def build(bake,loc=(0,0,0),scale=1,plate=False,seed=1,sugar=True,root=None):
    """kanelbulle: spiral av deg med kanelfyllning. bake 0 = deg, 1 = gräddad"""
    random.seed(seed); R=root or bpy.data.objects.new('bun',None)
    if not root: bpy.context.collection.objects.link(R)
    mix=lambda a,b:tuple(x+(y-x)*bake for x,y in zip(hx(a),hx(b))); turns=3.15; n=210; m=22; vs=[]; fs=[]; top=[]
    gr=.27; puff=.75+.25*bake
    for i in range(n+1):
        th=i/n*turns*2*math.pi; r=.17+gr*th/(2*math.pi); u=i/n; hgt=(.98-.38*u**2)*puff*(1+.03*math.sin(th*2.3+seed)); w=gr*.53*(1+.05*math.sin(th*3.1)); tp=min(1,(1-u)*14)**.5*min(1,u*20+.4)**.5
        for j in range(m):
            a=j/m*2*math.pi; cx=math.copysign(abs(math.cos(a))**.75,math.cos(a)); sz=math.copysign(abs(math.sin(a))**.62,math.sin(a)); rr=r+cx*w*tp; vs.append((rr*math.cos(th),rr*math.sin(th),hgt/2+sz*hgt/2*tp+.02))
    for i in range(n):
        for j in range(m): a=i*m+j; b=i*m+(j+1)%m; fs.append((a,b,b+m,a+m))
    fs.append(tuple(range(m))[::-1]); fs.append(tuple(range(n*m,n*m+m)))
    me=bpy.data.meshes.new('bun'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('bun',me); bpy.context.collection.objects.link(o)
    M=mat('dough','#ffffff',.62-.27*bake,Subsurface_Weight=.25,Subsurface_Scale=.08,Coat_Weight=.55*bake,Coat_Roughness=.22); t=M.node_tree; N=t.nodes; b=N['Principled BSDF']; co=N.new('ShaderNodeTexCoord'); sx=N.new('ShaderNodeSeparateXYZ'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3.2; nz.inputs['Detail'].default_value=8; ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.55; rp=N.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].position=.28; e[1].position=1.18 if 0 else 1.0
    e[0].color=(*mix('#efdcb8','#e2a95c'),1); e[1].color=(*mix('#f8ecd2','#8a3f12'),1); q=rp.color_ramp.elements.new(.66); q.color=(*mix('#f3e3c3','#c8772c'),1)
    t.links.new(co.outputs['Object'],sx.inputs[0]); t.links.new(co.outputs['Object'],nz.inputs['Vector']); t.links.new(nz.outputs[0],ad.inputs[0]); t.links.new(sx.outputs[2],ad.inputs[2]); t.links.new(ad.outputs[0],rp.inputs[0]); t.links.new(rp.outputs[0],b.inputs['Base Color'])
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=14; n2.inputs['Detail'].default_value=6; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.03; t.links.new(co.outputs['Object'],n2.inputs['Vector']); t.links.new(n2.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
    fin(o,M,0,0,True,R); o.modifiers.new('s','SUBSURF').render_levels=1
    # kanelfyllning i spiralens fåra
    vs=[];fs=[]
    for i in range(n+1):
        th=i/n*(turns-.99)*2*math.pi+math.pi*.2; r=.17+gr*th/(2*math.pi)+gr*.5; h=(.86-.33*(i/n)**2)*puff
        for d in(-.05,.05): vs.append(((r+d)*math.cos(th),(r+d)*math.sin(th),h+.012*math.sin(i*1.7)))
    for i in range(n): fs.append((2*i,2*i+1,2*i+3,2*i+2))
    me=bpy.data.meshes.new('kan'); me.from_pydata(vs,[],fs); k=bpy.data.objects.new('kan',me); bpy.context.collection.objects.link(k); fin(k,noise(mat('kan','#4a1f0c',.38,Coat_Weight=.5),'#2e1006','#6b2f12',22,8,0,(1,1,1),.6),0,0,True,R)
    if sugar:
        su=mat('su','#ffffff',.3,Subsurface_Weight=.4,Subsurface_Scale=.03)
        for i in range(95):
            a=random.uniform(0,6.28); rr=random.uniform(.05,.92)**.7*.92; th=a; z=(1.0-.36*(rr/1.0)**2)*puff+.02; s_=random.uniform(.03,.058); g=box((s_,s_*random.uniform(.7,1.2),s_*.8),(rr*math.cos(a),rr*math.sin(a),z),su,.008,2,R,(random.random()*3,random.random()*3,random.random()*3)); g.name='sugar'; g['z']=z
    if plate: p=mat('pl','#efe6da',.3); cyl(1.35,.07,(0,0,-.02),p,.03,parent=R); torus(1.36,.05,(0,0,.03),p,R)
    R.location=loc; R.scale=(scale,)*3; return R
