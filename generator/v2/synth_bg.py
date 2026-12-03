import numpy as np, subprocess, sys, math
W,H,FPS,T=720,1280,24,20          # 20s seamless loop
PAL={ # top, bottom, glow, star
 "indigo": ((10,8,40),(42,16,78),(120,80,220),(255,236,190)),
 "crimson":((30,6,14),(92,22,28),(255,110,60),(255,214,160)),
 "teal":   ((4,20,34),(10,62,74),(60,200,190),(220,255,245)),
 "saffron":((34,14,6),(110,50,12),(255,170,40),(255,240,200)),
}
name=sys.argv[1]; top,bot,glow,star=[np.array(c,np.float32) for c in PAL[name]]
rng=np.random.default_rng(abs(hash(name))%2**32)
ys=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
base=top*(1-ys)+bot*ys                                   # H,1,3
xx,yy=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1.78,1.78,H,dtype=np.float32))
# stars
N=170
sx=rng.uniform(0,W,N); sy0=rng.uniform(0,H,N); sz=rng.uniform(.8,2.6,N); sp=rng.integers(1,4,N)  # sp: loops per T (parallax)
ph=rng.uniform(0,2*np.pi,N)
# orbs (glow centres)
orb=[(rng.uniform(-.7,.7),rng.uniform(-1.2,1.2),rng.uniform(.5,.9),rng.uniform(0,6.28)) for _ in range(3)]
p=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
  "-c:v","libx264","-preset","fast","-crf","19","-pix_fmt","yuv420p",f"bg_{name}.mp4"],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
rr=np.sqrt(xx**2+(yy*0.56)**2); ang=np.arctan2(yy*0.56,xx)
for f in range(FPS*T):
    t=f/(FPS*T)*2*np.pi
    img=np.broadcast_to(base,(H,W,3)).copy()
    for (ox,oy,r,p0) in orb:
        cx=ox+0.18*np.sin(t+p0); cy=oy+0.25*np.cos(t+p0*1.3)
        d=((xx-cx)**2+((yy-cy)*0.56)**2)
        img+=glow*(0.30*np.exp(-d/(r*r*0.22)))[...,None]
    # rotating mandala rings (subtle)
    for k,(R,n) in enumerate([(0.55,12),(0.78,18)]):
        a=0.5+0.5*np.cos(n*(ang+(1 if k==0 else -1)*t))
        ring=np.exp(-((rr-R)**2)/0.0009)*(0.35+0.65*a)
        img+=glow*(0.10*ring)[...,None]
    # vignette
    img*= (1-0.35*np.clip(rr*0.9,0,1))[...,None]
    # stars (wrap vertically, parallax)
    sy=(sy0+sp*(f/(FPS*T))*H*0.35)%H  # moves down 0.35H*sp per loop -> wraps seamlessly only if integer; fix:
    sy=(sy0+ (np.round(sp*0.35*H/ H)+sp)*0 + sp*(f/(FPS*T))*H)%H
    tw=0.55+0.45*np.sin(ph+t*sp*2)
    for x,y,s,w in zip(sx,sy,sz,tw):
        xi,yi=int(x),int(y); r=int(s)+1
        y0,y1,x0,x1=max(0,yi-r),min(H,yi+r+1),max(0,xi-r),min(W,xi+r+1)
        img[y0:y1,x0:x1]+=star*w*0.9*np.exp(-(((np.arange(y0,y1)[:,None]-y)**2+(np.arange(x0,x1)[None,:]-x)**2)/(s*s*0.7)))[...,None]
    p.stdin.write(np.clip(img,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("done",name)
