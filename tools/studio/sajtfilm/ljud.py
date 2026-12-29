import sys,subprocess,numpy as np
sys.path.insert(0,'/home/claude/techtech-instagram/tools/studio'); import musik as m
m.D=13.0;m.N=int(m.SR*13);from musik import *
N=m.N;n=sys.argv[1];rng=np.random.default_rng({'hus':1,'klocka':2,'bulle':3,'blomma':4,'hjul':5,'pizza':6,'paket':7,'kula':8}[n]);dr,mu,wet,sub,fx=[m.Bus() for _ in range(5)]
def pluck(k,l=1.2,b=2600):  # mjuk sträng (Karplus-Strong)
    p=int(SR/hz(k));buf=f(rng.uniform(-1,1,p*4),'low',b)[-p:];L=int(l*SR);y=np.zeros(L+p);y[:p]=buf
    for i in range(p,L+p,p-1):
        e=min(p-1,L+p-i);y[i:i+e]=.4985*(y[i-p:i-p+e]+y[i-p+1:i-p+1+e])
    y=y[p:];return y*adsr(len(y),.002,.2)/max(.01,np.abs(y).max())
def knock(a=310):t=T(.12);return (np.sin(2*np.pi*a*t)*np.exp(-t*55)+.6*np.sin(2*np.pi*a*2.4*t)*np.exp(-t*90)+f(rng.standard_normal(len(t)),'low',2500)*np.exp(-t*160)*.5)
def tick(a=3800):t=T(.03);return f(rng.standard_normal(len(t)),'band',[a*.6,a*1.5])*np.exp(-t*260)
def bell(k,l=1.6):t=T(l);w=2*np.pi*hz(k)*t;return (np.sin(w)+.45*np.sin(2.76*w)*np.exp(-t*7)+.2*np.sin(5.4*w)*np.exp(-t*13))*np.exp(-t*3.2)*adsr(len(t),.001,.1)
def marimba(k,l=.7):t=T(l);w=2*np.pi*hz(k)*t;return (np.sin(w)*np.exp(-t*7)+.35*np.sin(3.93*w)*np.exp(-t*30)+.12*np.sin(9.2*w)*np.exp(-t*60))*adsr(len(t),.0015,.05)
def pad(ns,q,l,g,c0=600,c1=1800):x=sum(saws(k,l,5,.09) for k in ns);x=sweep(x,c0,c1)*adsr(len(x),.35,.5)[:,None];mu.add(x,q,g);wet.add(x,q,g*.8)
def bas(k,q,l,g=.36):x=T(l);y=np.tanh(1.5*np.sin(2*np.pi*hz(k)*x)+.25*np.sin(4*np.pi*hz(k)*x))*adsr(len(x),.008,.08);sub.add(y,q,g)
sc={'hus':[1.5,3.9,6.5],'klocka':[1.5,4.3,7.2],'blomma':[1.5,4.0,6.8],'bulle':[1.6,4.1,6.9],'hjul':[1.5,4.0,6.8],'pizza':[1.5,4.0,6.8],'paket':[1.5,4.0,6.8],'kula':[1.5,4.0,6.8]}[n];END=10.4
for a in sc:fx.add(whoosh(.9),a+.05,.10)
if n=='hus':   # luftig gitarr, 100 bpm, träknackar när delarna landar
    b=.3;ch=[(38,[62,66,69,73]),(35,[59,62,66,69]),(43,[59,62,67,71]),(45,[61,64,69,71])]
    for i in range(35):
        q=i*b;r,c=ch[(i//8)%4];s=i%8;y=pluck(c[[0,2,1,3,2,1,3,2][s]]+(12 if s in(3,6) else 0),1.3);mu.add(y,q,.27,.45*(-1)**i);wet.add(y,q,.16)
        if s==0:pad([k for k in c],q,2.5,.04);bas(r,q,1.0)
        if s==5:bas(r+7,q,.4,.26)
        if q>=1.5 and s%4==0:dr.add(kick(.3,90,50),q,.42)
        if q>=3.9:dr.add(hat(80),q,.09,.3);(s%4==2) and (dr.add(clap(),q,.16),wet.add(clap(),q,.12))
    for u in(.10,.16,.2,.235,.27,.3,.32,.344,.368,.40,.43,.46,.48,.54,.64,.69):fx.add(knock(rng.choice([250,310,380])),u*9.2+.36,.34,rng.uniform(-.4,.4))
    y=bell(86,2);fx.add(y,7.7,.10);wet.add(y,7.7,.14);root=[38,50,57,62,66,69,73]
elif n=='klocka':  # tickande, mörk och elegant, 120 bpm
    ch=[(33,[57,60,64,71]),(29,[57,60,65,72]),(36,[55,60,64,71]),(31,[55,59,62,69])]
    for i in range(21):fx.add(tick(4200 if i%2 else 3300),i*.5,.55,.25*(-1)**i);wet.add(tick(),i*.5,.12)
    for i in range(84):
        q=i*.125;r,c=ch[int(q//2)%4];s=i%16
        if s==0:pad(c,q,2.1,.055,400,1500)
        if q>=1.5 and s in(0,3,6,8,11,14):y=epiano(c[[0,3,1,2,3,1][[0,3,6,8,11,14].index(s)]]+12,.6);mu.add(y,q,.12);wet.add(y,q,.12)
        if q>=1.5 and s in(0,3,8,11):bas(r+12*(s==11),q,.3 if s!=3 else .15,.36)
        if q>=4.25:
            if i%4==0:dr.add(kick(.32,110,46),q,.5)
            if i%4==2:dr.add(hat(50),q,.13,.3)
    for g in range(26):fx.add(tick(6000),4.2+g*.09,.16,rng.uniform(-.6,.6))
    y=riser(1.2);fx.add(y,1.6,.06);fx.add(knock(900),8.95,.3);root=[33,45,57,60,64,67,71]
elif n=='blomma':  # vals i 3/4 med harpa och mjuka strakar, 108 bpm
    b=60/108;ch=[(43,[55,59,62,66]),(40,[55,59,64,67]),(36,[55,60,64,71]),(38,[54,57,62,69])]
    for i in range(19):
        q=i*b
        if q>END-.1:break
        k=(i//3)%4;r,c=ch[k];s=i%3
        if s==0:pad(c,q,3*b+.2,.075,500,1500+q*130);bas(r,q,b*1.6,.32)
        elif q>=1.5:
            for z in c[1:]:y=pluck(z,.5,3500);mu.add(y,q+rng.uniform(0,.01),.09,.2);wet.add(y,q,.05)
        for h in range(2 if q<4 else 3):  # harpa
            z=(c+[c[0]+12,c[1]+12,c[2]+12])[(i*2+h)%7]+12;t0=q+h*b/(2 if q<4 else 3);y=pluck(z,1.5,5200);mu.add(y,t0,.20,.6*np.sin(i+h));wet.add(y,t0,.20)
        if q>=4 and s==0:dr.add(kick(.3,80,48),q,.35)
        if q>=4 and s:dr.add(hat(90),q,.08,.35)
    for j in range(14):y=pluck([67,69,71,74,76,79,81,83,86,88,91,93,95,98][j],1.4,7000);fx.add(y,6.0+j*.07,.10,-.6+j*.09);wet.add(y,6.0+j*.07,.14)
    root=[43,55,59,62,67,71,74]
elif n=='hjul':  # drivande elektrofunk i e-moll, 112 bpm, metallklang och mutterdragare
    b=60/112/4;ch=[(40,[59,62,66,71]),(36,[59,64,67,71]),(45,[60,64,67,72]),(47,[59,63,66,69])]
    def clank(a=520):t=T(.5);w=2*np.pi*a*t;return (np.sin(w)+.7*np.sin(2.41*w)*np.exp(-t*9)+.5*np.sin(3.87*w)*np.exp(-t*14)+.3*np.sin(5.9*w)*np.exp(-t*22))*np.exp(-t*7)+f(rng.standard_normal(len(t)),'band',[1500,7000])*np.exp(-t*90)*.6
    def drill(l=.42):t=T(l);x=f(rng.standard_normal(len(t)),'band',[300,3200]);am=.55+.45*np.sign(np.sin(2*np.pi*38*t));return np.tanh(2*x*am)*adsr(len(t),.01,.06)*.5
    for i in range(int(END/b)):
        q=i*b;r,c=ch[int(q//(16*b))%4];s=i%16
        if s==0:pad(c,q,16*b+.1,.045,450,1400+q*90)
        if s in(0,3,6,10,12,14):bas(r+(12 if s in(6,14) else 0),q,b*(2.6 if s in(0,10) else 1.4),.38)
        if q>=1.5 and s%2==0 and s not in(4,12):y=pluck(c[[0,1,2,3,2,1][s//2%6]]+12,.32,3200);mu.add(y,q,.15,.5*(-1)**(s//2));wet.add(y,q,.07)
        if q>=1.5 and s%4==0:dr.add(kick(.3,120,48),q,.5)
        if q>=3.9:
            dr.add(hat(95 if s%2 else 55),q,.07 if s%2 else .11,.3)
            if s in(4,12):y=clap();dr.add(y,q,.22);wet.add(y,q,.12)
    for tt,a in((2.54,420),(3.67,330)):y=clank(a);fx.add(y,tt,.30,rng.uniform(-.3,.3));wet.add(y,tt,.15)
    for g in range(22):tt=3.5+rng.uniform(0,1.2);y=tick(7000);fx.add(y,tt,.25,rng.uniform(-.7,.7))
    for k in range(5):tt=5.28+.17*k;fx.add(drill(.4),tt,.22,-.4+.2*k);fx.add(clank(900),tt+.4,.10)
    y=riser(1.4);fx.add(y,5.2,.05);root=[40,52,59,62,66,71,74]
elif n=='pizza':  # tarantella i a-moll, 6/8: mandolin med tremolo, dragspel, kontrabas och tamburin; plopp när osten landar, sprak i vedugnen
    b=.16;ch=[(45,[57,60,64]),(40,[56,59,64]),(45,[57,60,64]),(38,[57,62,65]),(40,[56,59,62]),(45,[57,60,64]),(38,[57,62,65]),(40,[56,59,64])]
    def acc(ns,l,g,q):
        x=sum(saws(k,l,3,.11) for k in ns);x=f(x,'low',2400)*adsr(len(x),.012,.05)[:,None];mu.add(x,q,g);wet.add(x,q,g*.5)
    def tamb():t=T(.16);e=sum(np.where(t>=o,np.exp(-np.maximum(0,t-o)*k),0) for o,k in((0,60),(.012,70),(.025,50)));return f(rng.standard_normal(len(t)),'high',6000)*e*.7
    def plop(a=180):t=T(.18);fr=a+260*np.exp(-t*40);return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*24)+f(rng.standard_normal(len(t)),'low',900)*np.exp(-t*80)*.3
    def mand(k,q,l,g=.15,pan=.3,trem=False):
        if trem:
            for j in range(int(l/.055)):y=pluck(k,.18,4200);mu.add(y,q+j*.055,g*(.75+.25*(j%2))*(1-.4*j*.055/l),pan);wet.add(y,q+j*.055,g*.35)
        else:y=pluck(k,.5,4200);mu.add(y,q,g,pan);wet.add(y,q,g*.4)
    mel=[[2,1,0,1,2,4],[3,2,1,2,3,4],[4,2,0,2,4,5],[3,1,0,1,3,3],[2,1,0,1,2,4],[4,3,2,1,0,1],[2,3,4,5,4,3],[1,2,3,2,1,0]]
    acc(ch[0][1],1.4,.09,.05);mand(ch[0][1][2]+12,.1,1.3,.2,.2,True)
    for i in range(int(END/b)):
        q=i*b;bar=i//6;r,c=ch[bar%8];s=i%6;sc_=[c[0],c[1],c[2],c[0]+12,c[1]+12,c[2]+12]
        if q<1.45:continue
        if s in(0,3):bas(r if s==0 else r+7,q,b*1.3,.2)
        if s in(1,2,4,5):acc(c,b*.8,.075,q)
        mand(sc_[mel[bar%8][s]]+12,q,b,.26,.35*(-1)**s)
        if s in(0,3):dr.add(kick(.28,90,50),q,.30)
        if q>=3.95:y=tamb();dr.add(y,q,.20 if s in(0,3) else .11,-.35);(s in(1,4)) and wet.add(y,q,.06)
    rk=__import__('random').Random(7)
    for k in range(11):tt=(.28+.011*k+rk.uniform(0,.01)+.035)*9.4;y=plop(rng.uniform(150,230));fx.add(y,tt,.28,rng.uniform(-.5,.5));wet.add(y,tt,.06)
    for k in range(6):tt=(.70+.02*k+.04)*9.4;y=plop(420);fx.add(y,tt,.10,rng.uniform(-.5,.5))
    for g in range(70):tt=4.3+rng.uniform(0,2.1);y=tick(rng.uniform(2500,6000));fx.add(y,tt,rng.uniform(.06,.18),rng.uniform(-.7,.7))
    t_=T(2.2);y=f(rng.standard_normal(len(t_)),'low',700)*np.sin(np.pi*np.linspace(0,1,len(t_)))**2*.35;fx.add(y,4.25,.25)
    root=[45,57,64,69,72,76]
elif n=='paket':  # marimba-house i D-dur, 122 bpm: shaker, kartongdunsar, tejp som rivs och en skannerpip
    b=60/122/4;ch=[(38,[62,66,69,73]),(35,[59,62,66,69]),(43,[59,62,66,71]),(45,[61,64,69,71])]
    rif=[0,2,1,3,2,1,0,2,3,1,2,0,1,3,2,1]
    def thud(a=95):t=T(.3);fr=a+70*np.exp(-t*45);return np.sin(2*np.pi*np.cumsum(fr)/SR)*np.exp(-t*16)+f(rng.standard_normal(len(t)),'band',[150,1400])*np.exp(-t*40)*.8
    def shaker():t=T(.09);return f(rng.standard_normal(len(t)),'band',[4500,11000])*np.sin(np.pi*np.linspace(0,1,len(t)))**3*.6
    def rip(l=.9):t=T(l);x=f(rng.standard_normal(len(t)),'band',[700,5500]);am=.55+.45*np.abs(np.sin(2*np.pi*(60+40*t)*t));return x*am*np.sin(np.pi*np.linspace(0,1,len(t))**.5)**1.5*.8
    def beep(a=2350,l=.09):t=T(l);return np.sin(2*np.pi*a*t)*adsr(len(t),.002,.01)
    for i in range(int(END/b)):
        q=i*b;r,c=ch[int(q//(16*b))%4];s=i%16
        if s==0:pad(c,q,16*b+.1,.04,500,1300+q*80)
        if q>=.0 and s%2==0:y=marimba(c[rif[s]]+12,.6);mu.add(y,q,.20,.45*np.sin(i*.7));wet.add(y,q,.09)
        if q>=3.9 and s in(3,11):y=marimba(c[3]+24,.4);mu.add(y,q,.10,-.5);wet.add(y,q,.08)
        if q>=1.5:
            if s in(0,8):bas(r,q,b*3,.38)
            if s in(6,14):bas(r+12,q,b*1.2,.26)
            if s%4==0:dr.add(kick(.3,110,50),q,.48)
        if q>=3.9:
            dr.add(shaker(),q,.13 if s%2 else .07,.35)
            if s in(4,12):y=clap();dr.add(y,q,.18);wet.add(y,q,.1)
    for u_ in(.24,.32,.40):tt=u_*9.4;fx.add(thud(rng.uniform(80,110)),tt,.5,rng.uniform(-.3,.3))
    for u_ in(.52,.61):tt=u_*9.4;fx.add(thud(140),tt,.32);fx.add(thud(150),tt+.03,.2,.3)
    y=rip(.95);fx.add(y,.62*9.4,.32,-.2);wet.add(y,.62*9.4,.06)
    fx.add(thud(180),.82*9.4,.25);fx.add(beep(),.82*9.4+.14,.16);fx.add(beep(),.82*9.4+.26,.16);wet.add(beep(),.82*9.4+.26,.1)
    root=[38,50,57,62,66,69,73]
elif n=='kula':  # nyårsdisco i B-dur, 118 bpm: oktavbas, stråkstötar, öppna hihats, glitterklockor när spegelbitarna sätter sig, fyrverkeri på slutet
    b=60/118/4;ch=[(34,[62,65,69,70]),(31,[62,65,67,70]),(39,[63,67,70,74]),(41,[63,65,69,72])]
    def stab(ns,q,l,g):
        x=sum(saws(k,l,5,.12) for k in ns);x=f(x,'band',[350,5200])*adsr(len(x),.006,.07)[:,None];mu.add(x,q,g);wet.add(x,q,g*.6)
    def ohat():t=T(.3);return f(rng.standard_normal(len(t)),'high',6500,4)*np.exp(-t*14)*.5
    def crackle(t0,l=1.4,k=90):
        for _ in range(k):tt=t0+rng.uniform(0,l)**1.4;y=tick(rng.uniform(3000,9000));fx.add(y,tt,rng.uniform(.06,.2),rng.uniform(-.8,.8));wet.add(y,tt,.05)
    for i in range(int(END/b)):
        q=i*b;r,c=ch[int(q//(16*b))%4];s=i%16
        if s==0:pad(c,q,16*b+.1,.1 if q<1.5 else .035,500,1100+q*170)
        if q>=1.5:
            if s%2==0:bas(r+(12 if s%4==2 else 0),q,b*1.5,.36)
            if s%4==0:dr.add(kick(.3,120,48),q,.5)
        if s%4==2:dr.add(ohat() if q>=4.0 else hat(70),q,.12 if q>=4.0 else .09,.3)
        if q>=1.5 and s%2==1:dr.add(hat(110),q,.05,-.3)
        if q>=4.0:
            if s in(4,12):y=clap();dr.add(y,q,.2);wet.add(y,q,.12)
            if s in(2,6,10):stab(c,q,b*1.4,.09)
        if q>=6.8 and s in(0,3,6,8,11,14):y=epiano(c[[0,1,2,3,2,1][[0,3,6,8,11,14].index(s)]]+12,.5);mu.add(y,q,.09,.4*(-1)**s);wet.add(y,q,.08)
    pent=[70,72,74,77,79,82,84,86,89,91,94]
    for g in range(46):tt=1.3+5.1*(g/46)+rng.uniform(-.05,.05);y=bell(int(rng.choice(pent)),.8);fx.add(y,tt,.045,rng.uniform(-.7,.7));wet.add(y,tt,.06)
    y=riser(1.3);fx.add(y,5.4,.05);y=bell(94,1.5);fx.add(y,6.62,.12);fx.add(bell(82,1.5),6.64,.1);wet.add(y,6.62,.12)
    t_=T(.25);y=np.sin(2*np.pi*np.cumsum(300+900*t_)/SR)*np.exp(-t_*6)*.3;fx.add(f(y,'high',200),END-.32,.12)
    fx.add(boom(2),END+.02,.18);crackle(END+.12,1.6,110)
    root=[34,46,53,58,62,65,69]
else:  # varm jazzig swing, 92 bpm, ugnspling
    b=60/92/2;ch=[(41,[57,60,64,67]),(40,[55,59,62,66]),(38,[57,60,65,69]),(43,[53,57,59,64])]
    for i in range(32):
        q=i*b+(b*.3 if i%2 else 0);r,c=ch[(i//8)%4];s=i%8
        if s in(0,3,6):
            for k in c:y=epiano(k,.9 if s!=3 else .4);mu.add(y,q+rng.uniform(0,.012),.10);wet.add(y,q,.05)
        if s in(0,2,4,6):bas([r,r+4,r+7,r+9][s//2],i*b,.3,.36)
        if q>=1.6:
            if s in(0,5):dr.add(kick(.3,95,52),q,.5)
            if s in(2,6):y=snare();dr.add(y,q,.25);wet.add(y,q,.1)
            dr.add(hat(75),q,.12 if s%2==0 else .07,-.3)
        if i in(9,11,12,14,17,19,20,22,25,27):y=pluck(c[i%4]+24,.7,5000);mu.add(y,q,.17,.3);wet.add(y,q,.14)
    y=bell(88,2);fx.add(y,5.3,.2);wet.add(y,5.3,.2)
    for g in range(34):y=tick(7500);fx.add(y,5.4+rng.uniform(0,2.4),.22,rng.uniform(-.7,.7))
    root=[41,53,57,60,64,67,72]
for i,k in enumerate(root):  # slutackord
    y=(pluck(k,2.4) if n in('hus','blomma') else epiano(k,2.5)) if n!='pizza' else None
    if n=='paket':
        for j in range(3):y=marimba(k+12,1.0);mu.add(y,END+.025*i+j*.11,.13*(1-.25*j),.4*(-1)**i);wet.add(y,END,.1)
        continue
    if n=='pizza':mand(k,END+.03*i,1.6,.07,.4*(-1)**i,True);acc([k],2.2,.05,END);continue
    if n=='kula':x=saws(k,2.4,5,.12);x=f(x,'low',3000)*adsr(len(x),.01,1.2)[:,None];mu.add(x,END+.01*i,.07);wet.add(x,END,.08);y=bell(k+24,2.0);fx.add(y,END+.05+.06*i,.05,.4*(-1)**i);wet.add(y,END,.05);continue
    mu.add(y,END+.02*i,.22);wet.add(y,END,.16)
bas(root[0],END,1.8,.4 if n not in("pizza",) else .22);dr.add(boom(2),END,.22)
t=np.arange(N)/SR;g=np.where((t>END-.12)&(t<END),.25,1)[:,None]
R=rev(f(wet.x,"high",220),1.8);y=(dr.x+mu.x+sub.x)*g+fx.x+R*.9;y=f(y,"high",32);y/=np.percentile(np.abs(y),99.7);y=np.tanh(y*.85);k=int(.5*SR);y[-k:]*=np.linspace(1,0,k)[:,None];y*=.89/np.abs(y).max()
subprocess.run(["ffmpeg","-v","error","-y","-f","s16le","-ar",str(SR),"-ac","2","-i","-","-af","loudnorm=I=-14:TP=-1.2:LRA=9","-ar","44100",f"{n}.wav"],input=(y*32767).astype("<i2").tobytes(),check=True)
