from lib import *
"""Kartong som packas: öppen låda -> varor släpps i -> flikar viks -> tejp -> etikett.
build(p) där p: items=[0..1]*3 (fall), inner, outer (0 öppen .. 1 stängd), tape (0..1), label (0..1).
Lokal axel Z uppåt, lådans botten i z=0, ca 1.6 x 1.2 x 1.0."""
W,D,H,TK=1.6,1.2,1.0,.026
def empty(name,par=None):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e)
    if par: e.parent=par
    return e
def mats():
    M={}
    M['kr']=noise(mat('kraft','#b98a55',.78),'#ad7d4a','#c59866',22,9,.3,(1,6,1),.06,lo=.3,hi=.7)
    M['kri']=noise(mat('krafti','#c9a072',.85),'#bd9264','#d2ab7f',18,8,.3,(6,1,1),.05)
    M['ed']=mat('edge','#8f6438',.9)
    M['tape']=mat('tape','#cf8400',.45,Coat_Weight=.15,Coat_Roughness=.3)
    M['lab']=mat('lab','#f7f5ef',.55); M['ink']=mat('ink','#16131a',.5)
    M['plum']=mat('plum','#5b2a5e',.4,Coat_Weight=.5,Coat_Roughness=.2)
    M['lem']=mat('lem','#f4d23c',.35,Coat_Weight=.6,Coat_Roughness=.15)
    M['tx']=noise(mat('tex','#e9e0d2',.95),'#ddd2c1','#f1eade',40,6,.5,(1,1,1),.3)
    M['cer']=mat('cer','#f1e9da',.3,Coat_Weight=.6,Coat_Roughness=.1); M['wood']=noise(mat('wood','#b98552',.5),'#a8743f','#c99460',3,8,.5,(1,1,10))
    M['pap']=noise(mat('silk','#f3eee6',.7,Subsurface_Weight=.2,Subsurface_Scale=.03),'#ece5da','#faf7f1',6,4,1.5,(1,1,1),.4)
    return M
def build(p=None,M=None,par=None,closed=False):
    p=p or {}; M=M or mats(); R=empty('paket',par); G={'R':R}
    if closed: p=dict(items=[0,0,0],inner=1,outer=1,tape=1,label=0)
    kr,kri=M['kr'],M['kri']
    # botten och väggar (utsida kraft, insida ljusare via tunn innerskiva)
    box((W,D,TK),(0,0,TK/2),kr,.006,2,R)
    for sx in(-1,1): box((TK,D,H),(sx*(W/2-TK/2),0,H/2),kr,.006,2,R); box((.004,D-2*TK,H-TK),(sx*(W/2-TK-.002),0,H/2+TK/2),kri,0,1,R)
    for sy in(-1,1): box((W,TK,H),(0,sy*(D/2-TK/2),H/2),kr,.006,2,R); box((W-2*TK,.004,H-TK),(0,sy*(D/2-TK-.002),H/2+TK/2),kri,0,1,R)
    box((W-2*TK,D-2*TK,.004),(0,0,TK+.002),kri,0,1,R)
    # tryck på sidan: plommonfärgad rand
    box((.5,.004,.12),(-.45,-D/2-.002,.78),M['plum'],0,1,R); box((.16,.004,.12),(-.06,-D/2-.002,.78),M['lem'],0,1,R)
    # flikar
    io_=p.get('inner',0); oo=p.get('outer',0)
    def fl(name,hloc,axis,sign,size,off,z,amt):
        h=empty(name,R); h.location=hloc; g=box(size,off+Vector((0,0,z)),kr,.008,2,h)
        box((size[0]-.03,size[1]-.03,.003),off+Vector((0,0,z-size[2]/2-.0015)),kri,0,1,h)
        a=math.radians(110)*(1-ease(amt))*sign
        h.rotation_euler=(a,0,0) if axis=='X' else (0,a,0); return h
    G['fl']=[fl('fx+',(W/2-TK/2,0,H),'Y',1,(D/2*0.96,D-2*TK,TK),Vector((-D/4*0.96,0,0)),TK/2,io_),
             fl('fx-',(-W/2+TK/2,0,H),'Y',-1,(D/2*0.96,D-2*TK,TK),Vector((D/4*0.96,0,0)),TK/2,io_),
             fl('fy+',(0,D/2-TK/2,H),'X',-1,(W,D/2,TK),Vector((0,-D/4+TK/4,0)),1.5*TK,oo),
             fl('fy-',(0,-D/2+TK/2,H),'X',1,(W,D/2,TK),Vector((0,D/4-TK/4,0)),1.5*TK,oo)]
    # varor
    it=p.get('items',[0,0,0]); ZT=H+2*TK
    def drop(o,base,k,spin=0):
        q=max(0,min(1,k)); fall=(1-q)**2*2.6; bounce=.06*math.sin(math.pi*max(0,min(1,(q-.82)/.18)))
        o.location=base+Vector((0,0,fall+bounce)); o.rotation_euler=(o.rotation_euler[0],o.rotation_euler[1],spin*(1-q)+o.rotation_euler[2]); o.hide_render=k<=0
        for ch in o.children_recursive: ch.hide_render=k<=0
    # silkespapper i botten syns alltid
    sp=box((W-.12,D-.12,.06),(0,0,TK+.04),M['pap'],.03,3,R); sp.modifiers.new('s','SUBSURF').render_levels=2
    tx=bpy.data.textures.get('skrynkel') or bpy.data.textures.new('skrynkel','VORONOI'); tx.noise_scale=.18; dv=sp.modifiers.new('d','DISPLACE'); dv.texture=tx; dv.strength=.05
    a=box((.62,.48,.42),(0,0,0),M['lem'],.03,3,R); a.rotation_euler=(0,0,.18); box((.63,.2,.43),(0,0,0),M['plum'],.0,1,a); drop(a,Vector((-.4,.12,TK+.07+.21)),it[0],1.2)
    b=empty('burk',R); cyl(.19,.5,(0,0,0),M['cer'],.03,48,b); cyl(.193,.2,(0,0,-.02),M['plum'],.005,48,b); cyl(.2,.1,(0,0,.29),M['wood'],.02,48,b); drop(b,Vector((.42,.26,TK+.07+.25)),it[1],-1.5)
    c=box((.7,.5,.16),(0,0,0),M['tx'],.07,4,R); c.rotation_euler=(.05,-.04,-.12); c.modifiers.new('s','SUBSURF').render_levels=1; drop(c,Vector((.25,-.22,TK+.07+.09)),it[2],.8)
    # tejp: löper längs x över skarven, ner på kortsidorna
    tp=p.get('tape',0)
    if tp>0:
        L=(W+.02)*min(1,tp*1.15); box((L,.24,.006),(-W/2-.01+L/2,0,H+2.5*TK+.003),M['tape'],.001,1,R)
        s1=min(1,tp*6); box((.006,.24,.28*s1),(-W/2-.004,0,H+2.5*TK-.14*s1),M['tape'],.001,1,R)
        s2=max(0,min(1,(tp-.85)/.15))
        if s2>0: box((.006,.24,.28*s2),(W/2+.004,0,H+2.5*TK-.14*s2),M['tape'],.001,1,R)
    # etikett
    lb=p.get('label',0)
    if lb>0:
        e=empty('lab',R); q=ease(lb); e.location=(.33,-.34,H+2.5*TK+.004+(1-q)**2*1.6); e.rotation_euler=(.6*(1-q),-.4*(1-q),-.06+1.2*(1-q))
        box((.66,.4,.006),(0,0,0),M['lab'],.004,2,e)
        rb=random.Random(4); x=-.27
        while x<.05: w=rb.choice([.008,.008,.016,.024]); box((w,.13,.003),(x+w/2,-.09,.004),M['ink'],0,1,e); x+=w+rb.choice([.008,.012,.016])
        for k,(wl) in enumerate((.42,.3,.36)): box((wl,.03,.003),(-.27+wl/2,.13-.06*k,.004),M['ink'],0,1,e)
        box((.13,.13,.003),(.21,-.09,.004),M['plum'],0,1,e)
    return G
def ease(x): x=max(0,min(1,x)); return x*x*x*(x*(6*x-15)+10)
