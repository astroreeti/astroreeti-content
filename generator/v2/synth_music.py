import numpy as np, wave, sys
SR=44100; D=34.0
name=sys.argv[1]
cfg={ # sa(Hz), scale ratios for chime melody, tempo of chimes, pad chord ratios
 "indigo": (130.81,[1,9/8,5/4,3/2,5/3,2],2.6),   # Yaman-ish calm
 "crimson":(138.59,[1,16/15,5/4,3/2,8/5,2],2.0), # Bhairav, intense
 "teal":   (123.47,[1,9/8,5/4,3/2,5/3,2],3.0),   # Bhoopali
 "saffron":(146.83,[1,9/8,5/4,3/2,27/16,2],1.7), # festive
}[name]
sa,sc,gap=cfg
n=int(SR*D); t=np.arange(n)/SR; out=np.zeros(n)
rng=np.random.default_rng(7)
def add(sig,at,amp=1.0):
    i=int(at*SR)
    if i>=n: return
    j=min(n,i+len(sig)); out[i:j]+=amp*sig[:j-i]
def pluck(f,dur,jiv=True):
    tt=np.arange(int(SR*dur))/SR; s=np.zeros_like(tt)
    for h in range(1,14):
        s+=np.sin(2*np.pi*f*h*tt)*(1/h**1.1)*np.exp(-tt*(0.5+0.25*h))*(1+ (0.5*np.sin(2*np.pi*0.9*h*tt) if jiv and h>3 else 0))
    return s*np.minimum(1,tt*200)
# tanpura cycle: Pa, Sa, Sa, Sa(low) ~ 6.0s loop
cyc=6.0; i=0
while i*cyc<D:
    b=i*cyc
    for k,(fr,off) in enumerate([(0.75,0),(1.0,1.5),(1.0,3.0),(0.5,4.5)]):
        add(pluck(sa*fr,6.0),b+off,0.33)
    i+=1
# pad (slow swell)
pad=sum(np.sin(2*np.pi*sa*0.5*r*t+ph) for r,ph in [(1,0),(1.5,1),(2.0,2),(1.003,3)])
env=0.5+0.5*np.sin(2*np.pi*t/17-1.2)
out+=pad*0.035*(0.4+0.6*env)
# chimes: sparse melodic phrases with echo
def chime(f):
    tt=np.arange(int(SR*3.2))/SR
    s=np.sin(2*np.pi*f*tt)+0.45*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*5)+0.25*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt*9)
    return s*np.exp(-tt*1.7)*np.minimum(1,tt*400)
tcur=2.0; idx=2
while tcur<D-3:
    idx=int(np.clip(idx+rng.choice([-2,-1,1,2,3]),0,len(sc)-1))
    f=sa*2*sc[idx]
    add(chime(f),tcur,0.11); add(chime(f),tcur+0.42,0.05); add(chime(f),tcur+0.84,0.025)
    tcur+=gap*rng.choice([1,1,1.5,2])
# soft pulse (heartbeat-like low thump every ~1s, quiet) for retention feel
for b in np.arange(0.5,D-1,1.0):
    tt=np.arange(int(SR*0.35))/SR
    add(np.sin(2*np.pi*(52-30*tt)*tt)*np.exp(-tt*14),b,0.16)
# fades + normalise
out*=np.minimum(1,t/1.5)*np.minimum(1,(D-t)/1.5)
out/=np.max(np.abs(out))*1.15
w=wave.open(f"music_{name}.wav","wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close(); print("music",name)
