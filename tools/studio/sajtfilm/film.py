import sys,json,subprocess,numpy as np,cv2
from playwright.sync_api import sync_playwright
n=sys.argv[1];still=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
TXT={'hus':('En hemsida där huset<br>byggs när du scrollar','#2b241a'),'klocka':('En hemsida där klockan<br>öppnas när du scrollar','#f6ead9'),'blomma':('En hemsida där blomman<br>slår ut när du scrollar','#17324d'),'bulle':('En hemsida där bullen<br>gräddas när du scrollar','#3d1508'),'hjul':('En hemsida där hjulet<br>monteras när du scrollar','#14171b'),'pizza':('En hemsida där pizzan<br>bakas när du scrollar','#f8f0e2'),'paket':('En hemsida där paketet<br>packas när du scrollar','#fbf3ea'),'kula':('En hemsida där discokulan<br>byggs när du scrollar','#f8ecd2')}[n]
AL='right' if n=='klocka' else 'left';W,H=1080,1920;DUR,END=13.0,10.4
st=cv2.imread(f'{n}_100.png').astype(np.float32);sh,sw=st.shape[:2]
c=np.float32([[x*sw,y*sh] for x,y in json.load(open(f'{n}_c.json'))]);SW,SH=1280,800
Hs=cv2.getPerspectiveTransform(np.float32([[0,0],[SW,0],[SW,SH],[0,SH]]),c)
glow=np.zeros((sh//4,sw//4),np.float32);cv2.fillConvexPoly(glow,np.int32(c/4),1.);glow=cv2.GaussianBlur(glow,(0,0),38)
glare=np.zeros((SH,SW),np.float32);cv2.fillConvexPoly(glare,np.int32([[0,0],[SW*.42,0],[SW*.12,SH],[0,SH]]),1.);glare=cv2.GaussianBlur(glare,(0,0),26)*9
one=np.ones((SH,SW),np.float32)*255;yy=np.arange(H,dtype=np.float32)[:,None,None];SCR=np.clip((610-yy)/170,0,1)*.62*np.ones((1,W,1),np.float32);io=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"])
    o=b.new_page(viewport={"width":W,"height":H});F="@font-face{font-family:BG;src:url(file:///home/claude/sajt/f/bg.woff2);font-weight:200 800}"
    def ov(html,name):
        open(f'/home/claude/sajt/_{name}.html','w').write(f'<meta charset=utf-8><style>{F}body{{margin:0;width:1080px;height:1920px;position:relative;font-family:BG;text-align:center}}</style>{html}');o.goto(f'file:///home/claude/sajt/_{name}.html');o.evaluate("document.fonts.ready.then(()=>1)");return cv2.imdecode(np.frombuffer(o.screenshot(omit_background=True),np.uint8),-1).astype(np.float32)
    A=ov(f'<div style="position:absolute;left:70px;right:70px;text-align:{AL};top:212px;color:{TXT[1]};font-size:74px;line-height:1.03;font-weight:800;letter-spacing:-2.5px">{TXT[0]}</div><div style="position:absolute;left:74px;right:74px;text-align:{AL};top:388px;color:{TXT[1]};font-size:33px;font-weight:600;opacity:.85">Exempelsajt av Tech &amp; Tech</div>',n+'a')
    B=ov('<div style="position:absolute;left:70px;right:70px;top:600px;color:#fff;font-size:128px;line-height:.95;font-weight:800;letter-spacing:-5px">Vill du ha en sådan hemsida?</div><div style="position:absolute;left:0;right:0;top:1010px;color:#fff;font-size:60px;font-weight:700">Vi bygger den åt dig.</div><div style="position:absolute;left:0;right:0;top:1150px"><span style="background:#8CFF3F;color:#0a0a0a;border-radius:80px;padding:26px 58px;font-size:66px;font-weight:800">techtech.se</span></div>',n+'b')
    g=b.new_page(viewport={"width":1600,"height":1000},device_scale_factor=.8);g.goto(f"file:///home/claude/sajt/sajt.html#{n}");g.evaluate("window.ready.then(()=>1)")
    def comp(t):
        g.evaluate("t=>seek(t)",min(t,END+.01));s=cv2.imdecode(np.frombuffer(g.screenshot(type='jpeg',quality=95),np.uint8),1).astype(np.float32)
        mean=s.mean((0,1));s=np.minimum(255,s*.955+glare[...,None]);z=1.0+.075*(t/DUR);vis_w=W/( W/sw*1.0);sc=max(W/sw,H/sh)*z
        cx,cy=sw/2,sh*(.5-.018*(t/DUR));M=np.float32([[sc,0,W/2-cx*sc],[0,sc,H/2-cy*sc],[0,0,1]]);ty=M[1,2];M[1,2]=min(0,max(H-sh*sc,ty));M[0,2]=min(0,max(W-sw*sc,M[0,2]))
        f=cv2.warpPerspective(st,M,(W,H),flags=cv2.INTER_CUBIC);G=cv2.warpPerspective(glow,M@np.diag([4,4,1]).astype(np.float32),(W,H),flags=cv2.INTER_LINEAR)
        f+=G[...,None]*mean*(.10 if n=='klocka' else .035);HH=M@Hs.astype(np.float32);q=cv2.warpPerspective(s,HH,(W,H),flags=cv2.INTER_LINEAR);a=cv2.warpPerspective(one,HH,(W,H),flags=cv2.INTER_LINEAR)/255
        a=cv2.GaussianBlur(a,(0,0),.7)[...,None];f=f*(1-a)+q*a
        k=1-io((t-END+.1)/.3)
        if n=='hjul':f=f*(1-SCR*k)+np.float32([206,209,212])*SCR*k
        if n=='pizza':f=f*(1-SCR*k*.75)+np.float32([22,34,14])*SCR*k*.75
        if n=='paket':f=f*(1-SCR*k*.7)+np.float32([40,14,36])*SCR*k*.7
        if n=='kula':f=f*(1-SCR*k*.7)+np.float32([40,18,10])*SCR*k*.7
        al=A[...,3:]/255*k;f=f*(1-al)+A[...,:3]*al
        if t>END-.1:
            d=io((t-END+.1)/.4);bl=cv2.GaussianBlur(cv2.resize(f,(270,480)),(0,0),7*d+.01);f=f*(1-d)+cv2.resize(bl,(W,H))*d*.30+np.float32([12,10,9])*d
            e=io((t-END-.05)/.35);al=B[...,3:]/255*e;BB=np.roll(B,int((1-e)*46),0);al=BB[...,3:]/255*e;f=f*(1-al)+BB[...,:3]*al
        return np.clip(f,0,255).astype(np.uint8)
    if still:
        for t in still:cv2.imwrite(f'/tmp/k-{n}-{t:04.1f}.jpg',comp(t))
    else:
        ff=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-i",f"{n}.wav","-c:v","libx264","-preset","veryfast","-crf","17","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","192k","-t","13","-movflags","+faststart",f"{n}.tmp.mp4"],stdin=subprocess.PIPE)
        for i in range(390):ff.stdin.write(comp(i/30).tobytes())
        ff.stdin.close();assert ff.wait()==0;import os;os.rename(f"{n}.tmp.mp4",f"{n}.mp4")
