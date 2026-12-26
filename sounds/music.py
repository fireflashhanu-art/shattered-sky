"""Shattered Sky - the music. Every note is ORIGINAL and every instrument is built from zero
   (plucked-string maths, saw waves, noise and filters). Nothing is sampled from anywhere.
   python3 music.py [name ...]  ->  name.wav + name.mp3, each one a seamless loop"""
import numpy as np, scipy.signal as sg, subprocess, sys, os, wave
SR=44100; R=np.random.default_rng(11); D=os.path.dirname(os.path.abspath(__file__)); TAIL=4.0
hz=lambda m:440*2**((m-69)/12)
def flt(x,f,kind,o=2): return sg.sosfilt(sg.butter(o,f,kind,fs=SR,output='sos'),x)
lp=lambda x,f,o=2:flt(x,f,'low',o); hp=lambda x,f,o=2:flt(x,f,'high',o); bp=lambda x,a,b,o=2:flt(x,[a,b],'band',o)
def peak(x,f,q,db):                                             # one band of an equaliser
    A=10**(db/40);w=2*np.pi*f/SR;a=np.sin(w)/(2*q);c=np.cos(w)
    return sg.lfilter([(1+a*A)/(1+a/A),-2*c/(1+a/A),(1-a*A)/(1+a/A)],[1,-2*c/(1+a/A),(1-a/A)/(1+a/A)],x)
def nrm(x): m=np.max(np.abs(x)); return x/m if m>0 else x
def env(n,a,r,s=None): t=np.arange(n)/SR; e=np.minimum(1,t/a)*np.minimum(1,np.maximum(0,(n/SR-t)/r)); return e if s is None else e*np.exp(-t/s)
def saws(m,n,k,det,vib=.0,vr=5.6,vd=.15):                       # a section of players, none of them quite in tune
    t=np.arange(n)/SR; y=np.zeros(n); f=hz(m)
    for i in range(k):
        c=(R.uniform(-1,1) if k>1 else 0)*det; v=vib*np.sin(2*np.pi*vr*R.uniform(.9,1.1)*t+R.uniform(0,6.28))*np.minimum(1,t/vd)
        p=np.cumsum(f*2**((c+v)/1200))/SR+R.random(); q=p%1; dt=f/SR
        s=2*q-1; b=np.where(q<dt,(q/dt)-1,0); s-=np.where(q<dt,-(b*b),0); e=np.where(q>1-dt,(q-1)/dt+1,0); s-=e*e      # softened corners: no digital fizz
        y+=s
    return y/np.sqrt(k)
_ks={}
def pluck(m,mute,seed):                                         # a real string: noise going round a loop that slowly loses its edge
    k=(round(m*100),mute,seed)
    if k in _ks: return _ks[k]
    f=hz(m); n=int(SR*(.5 if mute else 3.2)); r=np.random.default_rng(seed*997+int(m*10)); P=SR/f-.5; N=int(P); fr=P-N
    x=np.zeros(n); L=N+1; e=lp(r.uniform(-1,1,L*3),6500 if not mute else 3200)[L:L*2]; x[:L]=e; c=int(L*.13); x[c:c+L]-=e*.8
    g=10**(-3/(f*(.32 if mute else 5.5))); a=np.zeros(N+3); a[0]=1; h=.5 if not mute else .5
    a[N]-=g*(1-fr)*(1-h); a[N+1]-=g*(fr*(1-h)+(1-fr)*h); a[N+2]-=g*fr*h
    y=sg.lfilter([1],a,x); y=nrm(y); _ks[k]=y; return y
class Song:
    def __init__(s,bpm,bars,per=16):
        s.sp=60/bpm/4; s.per=per; s.len=bars*per*s.sp; s.n=int(round(s.len*SR)); s.N=s.n+int(TAIL*SR); s.bus={}; s.kicks=[]
    def b(s,name):
        if name not in s.bus: s.bus[name]=np.zeros((2,s.N))
        return s.bus[name]
    def put(s,name,x,at,g=1,pan=0):
        if x.ndim==1: a=(pan+1)*np.pi/4; x=np.stack([x*np.cos(a),x*np.sin(a)])*1.414
        i=int(round(at*s.sp*SR)); B=s.b(name)
        if i<0: x=x[:,-i:]; i=0
        k=min(x.shape[1],s.N-i)
        if k>0: B[:,i:i+k]+=x[:,:k]*g
    # ---- players ----
    def gtr(s,m,at,l,mute=False,v=1.,shape=(0,7,12)):           # rhythm guitar, played twice: left and right
        for c,(sd,dt) in enumerate(((1,-.035),(2,.04))):
            n=int((l*s.sp+.02)*SR); y=np.zeros(n)
            for j,o in enumerate(shape):
                p=pluck(m+o+dt,mute,sd+j*3+int(at)%2*20); k=min(n,len(p)); y[:k]+=p[:k]*[1,.85,.7,.6][j]
            y*=np.minimum(1,(n-np.arange(n))/(SR*.018)); i=int((at*s.sp+R.uniform(0,.004))*SR); B=s.b('gtr'); k=min(n,s.N-i); B[c,i:i+k]+=y[:k]*v
    def bass(s,m,at,l,v=1.):
        n=int((l*s.sp+.01)*SR); p=pluck(m,False,9); t=np.arange(n)/SR; y=np.zeros(n); k=min(n,len(p)); y[:k]=p[:k]; y+=.8*np.sin(2*np.pi*hz(m)*t)*np.exp(-t/.9); y*=np.minimum(1,t/.002)*np.minimum(1,(n/SR-t)/.012)
        s.put('bass',y,at,v)
    def strs(s,m,at,l,v=1.,pan=0,b='strs'):
        n=int((l*s.sp+.22)*SR); e=env(n,.07,.24); s.put(b,np.stack([saws(m,n,5,13,16),saws(m,n,5,13,16)])*e,at,v*.5,pan)
    def spic(s,m,at,v=1.,pan=0):                                # short bows
        n=int(.24*SR); t=np.arange(n)/SR; y=saws(m,n,4,11)*np.minimum(1,t/.006)*np.exp(-t/.075)+bp(R.standard_normal(n),1500,6000)*np.exp(-t/.012)*.12; s.put('spic',y,at,v*.6,pan)
    def brass(s,ms,at,l,v=1.):
        n=int((l*s.sp+.12)*SR); t=np.arange(n)/SR
        for j,m in enumerate(ms):
            x=saws(m,n,3,8,9,5,.3); a=lp(x,700); b=lp(x,3600); w=np.minimum(1,t/.05)*(.35+.65*np.exp(-t/.35)); s.put('brass',(a*(1-w)+b*w)*env(n,.022,.12),at,v*.5,(-.35,.35,0,.2)[j%4])
    def choir(s,ms,at,l,v=1.,oh=False):
        n=int((l*s.sp+.5)*SR); F=((430,9,1),(790,9,.55),(2600,10,.10),(3300,12,.06)) if oh else ((690,8,1),(1120,9,.62),(2750,11,.20),(3600,12,.12))
        for j,m in enumerate(ms):
            def one():
                x=saws(m,n,6,16,24,5.1,.3)+R.standard_normal(n)*.05; y=lp(x,380)*.35
                for f,q,g in F: bb,aa=sg.iirpeak(f,q*.6,fs=SR); y+=sg.lfilter(bb,aa,x)*g*2.2
                return y
            s.put('choir',np.stack([one(),one()])*env(n,.16,.5),at,v*.6,(-.4,.4,-.15,.15)[j%4])
    def lead(s,notes,v=1.,b='lead',pan=0):                      # one singing guitar: slides into notes, shakes the long ones
        for at,m,l in notes:
            n=int((l*s.sp+.03)*SR); t=np.arange(n)/SR; pv=getattr(s,'_pv',m); sl=(max(-3,min(3,pv-m)))*np.exp(-t/.018)*.6; s._pv=m
            vb=26*np.sin(2*np.pi*5.7*t)*np.clip((t-.16)/.25,0,1); f=hz(m+sl+vb/100); p=np.cumsum(f)/SR
            y=sum(np.sin(2*np.pi*k*p)*(1/k)*(1 if k%2 else .75) for k in range(1,15)); y*=np.minimum(1,t/.006)*np.minimum(1,(n/SR-t)/.025)*(.82+.18*np.exp(-t/.08)); s.put(b,y,at,v*.5,pan)
    def organ(s,ms,at,l,v=1.):
        n=int((l*s.sp+.10)*SR); t=np.arange(n)/SR
        for j,m in enumerate(ms):
            y=np.zeros((2,n))
            for k,g in ((.5,.7),(1,1),(2,.75),(3,.35),(4,.5),(6,.22),(8,.28),(12,.1)):
                for c in(0,1): y[c]+=g*np.sin(2*np.pi*hz(m)*k*(1+(.0012 if c else -.0009)*(k**.3))*t+R.uniform(0,6))
            s.put('organ',y*env(n,.018,.10),at,v*.25)
    def piano(s,m,at,l,v=1.,pan=None):
        f=hz(m); d=min(5.5,2.2+(84-m)*.09); n=int(min(d,l*s.sp+1.3)*SR); t=np.arange(n)/SR; y=np.zeros(n)
        for k in range(1,15):
            fk=f*k*np.sqrt(1+3.2e-4*k*k)
            if fk>9000: break
            a=abs(np.sin(np.pi*k*.12))*k**-1.15*np.exp(-k*(1-v)*.22); y+=a*(np.sin(2*np.pi*fk*t)+.7*np.sin(2*np.pi*fk*1.0006*t+1))*np.exp(-t*(1+k*.45)/(d*.42))
        y+=lp(R.standard_normal(n),900)*np.exp(-t/.012)*.22; hold=l*s.sp; y*=np.minimum(1,t/.0015)*np.where(t<hold,1,np.exp(-(t-hold)/.28)); s.put('piano',y,at,v*.6,(m-66)/40 if pan is None else pan)
    def bell(s,m,at,v=1.):
        n=int(2.6*SR); t=np.arange(n)/SR; f=hz(m); y=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/q) for r,a,q in((1,1,.9),(2.01,.5,.6),(3.9,.35,.3),(6.8,.15,.12))); s.put('bell',y*np.minimum(1,t/.001),at,v*.35,R.uniform(-.5,.5))
    # ---- drums ----
    def kick(s,at,v=1.):
        n=int(.34*SR); t=np.arange(n)/SR; p=2*np.pi*np.cumsum(46+130*np.exp(-t/.022)+500*np.exp(-t/.003))/SR; y=np.tanh(1.8*np.sin(p))*np.exp(-t/.10)+bp(R.standard_normal(n),2500,7000)*np.exp(-t/.004)*.35; s.put('kick',y*np.minimum(1,(n/SR-t)/.03),at,v); s.kicks.append(at)
    def snare(s,at,v=1.):
        n=int(.42*SR); t=np.arange(n)/SR; y=.75*np.sin(2*np.pi*np.cumsum(188+90*np.exp(-t/.012))/SR)*np.exp(-t/.075)+.35*np.sin(2*np.pi*332*t)*np.exp(-t/.045)+bp(R.standard_normal(n),900,9500)*np.exp(-t/.085)*.75+hp(R.standard_normal(n),3500)*np.exp(-t/.014)*.5; s.put('snare',np.tanh(1.5*y),at,v)
    def hat(s,at,v=1.,op=False):
        n=int((.36 if op else .07)*SR); t=np.arange(n)/SR; y=sum(np.sign(np.sin(2*np.pi*f*t+i)) for i,f in enumerate((3171,4229,5417,6303,7919)))*.12+R.standard_normal(n)*.8; s.put('hat',hp(y,7200,3)*np.exp(-t/(.11 if op else .018))*np.minimum(1,(n/SR-t)/.01),at,v,.28)
    def crash(s,at,v=1.,pan=-.3):
        n=int(2.6*SR); t=np.arange(n)/SR; y=np.stack([hp(R.standard_normal(n),3200)+.5*bp(R.standard_normal(n),5200,8800) for _ in(0,1)])*(np.exp(-t/.62)*.8+np.exp(-t/.06)*.5); s.put('crash',y,at,v*.5,pan)
    def tom(s,at,m,v=1.,pan=0):
        n=int(.5*SR); t=np.arange(n)/SR; f=hz(m); y=np.sin(2*np.pi*np.cumsum(f*(1+.7*np.exp(-t/.03)))/SR)*np.exp(-t/.15)+bp(R.standard_normal(n),300,3000)*np.exp(-t/.02)*.4; s.put('tom',np.tanh(1.6*y),at,v,pan)
    def taiko(s,at,v=1.,pan=0):
        n=int(1.1*SR); t=np.arange(n)/SR; y=np.sin(2*np.pi*np.cumsum(58+52*np.exp(-t/.05))/SR)*np.exp(-t/.30)+lp(R.standard_normal(n),700)*np.exp(-t/.035)*1.5+bp(R.standard_normal(n),1200,3500)*np.exp(-t/.008)*.3; s.put('taiko',np.tanh(1.7*y),at,v,pan)
    def rise(s,at,l,v=1.):                                      # air sucked in before a section turns over
        n=int(l*s.sp*SR); u=np.arange(n)/n; y=np.stack([hp(R.standard_normal(n),1800) for _ in(0,1)])*u**2.6; s.put('crash',y,at,v*.4)
    # ---- desk ----
    def amp(s,x,drv,cab=4600):
        out=[]
        for c in(0,1):
            y=hp(x[c],110); y=peak(y,820,.8,4); y=np.tanh(y*drv+.12)-.12; y=np.tanh(y*1.4); y=hp(y,85); y=lp(y,cab,4); y=peak(y,2700,1.1,4.5); y=peak(y,420,.9,-3.5); y=peak(y,125,1.0,3.5); out.append(y)
        return np.stack(out)
    def tone(s,y,want=((45,-6.8),(90,-7.0),(180,-9.4),(350,-11.6),(700,-9.0),(1400,-9.2),(2800,-10.6),(5600,-13.4),(11000,-15.4))):
        f,p=sg.welch(y.mean(0),SR,nperseg=8192); tot=p.sum(); fx=[0]; gx=[None]
        for c,w in want: a,b=c/1.42,c*1.42; h=10*np.log10(p[(f>=a)&(f<b)].sum()/tot); fx.append(c); gx.append(np.clip((w-h)*.85,-4,7.5))
        gx[0]=gx[1]; fx.append(SR/2); gx.append(gx[-1]); fr=np.geomspace(20,SR/2,200); g=np.interp(np.log(fr),np.log(np.maximum(fx,1)),gx)
        h=sg.firwin2(4097,[0,*(fr[:-1]/(SR/2)),1],10**(np.r_[g[0],g]/20)); return np.stack([sg.fftconvolve(c,h,'same') for c in y])
    def mix(s,G,rev=1.9,out=None,push=1.35,crest=.9):
        n=s.N; duck=np.ones(n)
        for k in s.kicks:
            i=int(k*s.sp*SR); m=int(.16*SR); e=1-.38*np.exp(-np.arange(m)/SR/.06); j=min(m,n-i)
            if j>0: duck[i:i+j]=np.minimum(duck[i:i+j],e[:j])
        dry=np.zeros((2,n)); wet=np.zeros((2,n))
        for k,x in s.bus.items():
            g,w=G[k]; y=x
            if k=='gtr': y=s.amp(x,7.0)
            elif k=='lead': y=np.stack([lp(np.tanh(2.6*hp(c,180)),5600,3) for c in x]); d=int(3*s.sp*SR); e=np.zeros_like(y); e[0,d:]=y[1,:-d]*.30; e[1,2*d:]+=y[0,:-2*d]*.20; y=y+e
            elif k=='bass': y=np.stack([lp(np.tanh(2.2*c),1500)+.35*lp(c,140) for c in x])
            elif k in('strs','spic'): y=np.stack([peak(lp(hp(c,150),5200),480,1,2) for c in x])
            elif k=='choir': y=np.stack([hp(c,160) for c in x])
            y=y/np.max(np.abs(y)) if np.max(np.abs(y))>0 else y
            if k in('bass','gtr','strs','choir','organ'): y=y*duck
            dry+=y*g; wet+=y*g*w; s.st=getattr(s,'st',{}); s.st[k]=bp((y*g).mean(0),500,4000)
        m=int(rev*SR); t=np.arange(m)/SR; ir=np.stack([lp(hp(R.standard_normal(m),260),6200)*np.exp(-t*6.9/rev)*np.minimum(1,t/.012) for _ in(0,1)]); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
        dry+=np.stack([sg.fftconvolve(wet[c],ir[c])[:n] for c in(0,1)])*.9
        L=s.n; y=dry[:,:L].copy(); tl=dry[:,L:]; k=min(tl.shape[1],L); y[:,:k]+=tl[:,:k]           # what rings past the end is folded onto the start: no seam
        y3=np.concatenate([y,y,y],1); y3=np.stack([hp(c,32) for c in y3])
        p=np.sqrt(sg.lfilter([1-np.exp(-1/(.05*SR))],[1,-np.exp(-1/(.05*SR))],(y3**2).mean(0))); th=np.sqrt((y3**2).mean())*1.1; g=np.minimum(1,(th/np.maximum(p,1e-9))**.35); y3=y3*g      # a gentle hand on the fader
        y3=s.tone(y3) if push>1 else y3
        rms=np.sqrt((y3**2).mean()); y3=np.tanh(y3/rms*.19*push); y=y3[:,L:2*L+int(.3*SR)]; y=y*(crest/np.max(np.abs(y)))
        return y
def grid(p): return [i for i,c in enumerate(p) if c not in'. ']

# ================= the two melodies everything is built from =================
# (start, note, length) in eighths, 8 to a bar
KAIRO=[(0,74,3),(3,76,1),(4,77,2),(6,81,2), (8,79,3),(11,77,1),(12,74,4), (16,72,3),(19,74,1),(20,77,2),(22,79,2), (24,76,6),(30,72,1),(31,74,1),
       (32,74,3),(35,76,1),(36,77,2),(38,82,2), (40,81,3),(43,79,1),(44,77,2),(46,74,2), (48,76,2),(50,77,2),(52,79,2),(54,84,2), (56,81,8)]
KCH=[(50,(62,65,69)),(46,(62,65,70)),(53,(60,65,69)),(48,(60,64,67)),(43,(58,62,67)),(46,(62,65,70)),(48,(60,64,67)),(45,(61,64,69))]
SYTH=[(0,72,3),(3,71,1),(4,75,4), (8,74,3),(11,73,1),(12,67,4), (16,68,3),(19,67,1),(20,72,2),(22,70,2), (24,71,8),
      (32,75,3),(35,74,1),(36,79,4), (40,78,3),(43,77,1),(44,72,4), (48,73,2),(50,72,2),(52,68,2),(54,65,2), (56,67,8)]
def tune(T,at=0,tr=0): return [(at+a*2,m+tr,l*2) for a,m,l in T]
def rock(s,b0,b1,k,sn,h='x.x.x.x.x.x.x.x.',v=1.,oph=()):
    for b in range(b0,b1):
        o=b*s.per
        for i in grid(k): s.kick(o+i,v)
        for i in grid(sn): s.snare(o+i,v*(1 if sn[i]=='X' else .35))
        for i in grid(h): s.hat(o+i,.9 if i%4==0 else .6,i in oph)
def fill(s,b,kind=0):
    o=b*s.per+s.per-8
    for i,m in enumerate((57,57,53,53,48,48,43,43) if kind==0 else (60,57,53,50,48,45,43,41)): s.tom(o+i,m-12,.75+.04*i,.5-i*.14)
    s.snare(o+6,.7); s.snare(o+7,.9)

def battle():                                   # HALDEN ROAD - the everyday fight. D minor, fast, running forward
    s=Song(160,32)
    riff='X.xx.xX.xxX.xx.x'
    for b in range(32):
        r,ch=KCH[b%8]; o=b*16; sec=b//8; low=r-12 if r-12>=38 else r
        if sec==0:                               # the riff: everything rooted on D, the chords pulling over it
            R0=(38,38,41,36,43,34,36,33)[b]; pd=33 if b==7 else 38
            for i in grid(riff):
                acc=riff[i]=='X'; s.gtr(R0 if acc else pd,o+i,2 if acc else 1,not acc,1 if acc else .8)
            for i in range(0,16,2): s.bass(R0 if i in(0,6,10) else pd,o+i,2,.9)
        elif sec in(1,3):
            s.gtr(low,o,6); s.gtr(low,o+6,4); s.gtr(low,o+10,6)
            for i in range(0,16,2): s.bass(low-(12 if low-12>=28 else 0),o+i,2,.95 if i%4==0 else .8)
        else:                                    # the breath in the middle
            if b<22:
                if b%2==0: s.gtr(low,o,30,v=.8)
            else:
                for i in range(16): s.gtr(low,o+i,1,True,.7+.02*i)
            for i in((0,6,12) if b<22 else range(0,16,2)): s.bass(low-(12 if low-12>=28 else 0),o+i,4 if b<22 else 2,.9)
        # bows run underneath the whole time
        P=[ch[0],ch[1],ch[2],ch[1]]
        for i in range(16):
            if sec==2 and b<22 and i%2: continue
            s.spic(P[i%4]+(12 if i%8>=4 else 0),o+i,1 if i%4==0 else .65,-.35)
        if sec!=0:
            for m in ch: s.strs(m if sec!=3 else m+12,o,16,.6)
        if sec==2: s.choir([m for m in ch],o,16,.9)
        if sec==3 or(sec==0 and b%4==3): s.brass([ch[0]-12,ch[1],ch[2]],o,6 if sec==3 else 4); s.brass([ch[0]-12,ch[1],ch[2]],o+(10 if sec==3 else 6),4)
    s.lead(tune(KAIRO,8*16),1); s.lead(tune(KAIRO,24*16),1); s.lead([(a,m+12,l) for a,m,l in tune(KAIRO,24*16)],.55)
    s.lead([(a,m,l) for a,m,l in ((16*16,69,16),(17*16,70,16),(18*16,72,24),(19*16+8,74,8),(20*16,74,16),(21*16,77,16),(22*16,76,8),(22*16+8,79,8),(23*16,81,16))],.6)
    rock(s,0,8,'X..X..X...X..X..','....X.......X...',oph=(14,)); rock(s,8,16,'X.....X.X.....X.','....X..x....X..x',oph=(6,14))
    rock(s,16,20,'X...............','........X.......','x...x...x...x...'); rock(s,20,22,'X.....X...X.....','........X.......','x.x.x.x.x.x.x.x.')
    for i in range(32): s.snare(22*16+i,.25+.02*i)
    for i in range(0,32,4): s.kick(22*16+i,.9)
    rock(s,24,32,'X.X...X.X.X...XX','....X..x....X..x',oph=(2,6,10,14))
    for b in(7,15,31): fill(s,b,b==31)
    for b in(0,8,16,24,28): s.crash(b*16)
    s.rise(22*16,32)
    return s.mix(dict(gtr=(.46,.10),bass=(.50,.0),strs=(.26,.35),spic=(.24,.25),brass=(.34,.35),choir=(.26,.5),lead=(.44,.28),kick=(.78,.03),snare=(.62,.20),hat=(.13,.05),crash=(.26,.2),tom=(.55,.25)))

def hollow():                                   # NOTHING LEFT STANDING - the later sagas and the heavy names. C minor, slower, colder
    s=Song(138,32)
    CH=[(36,(60,63,67)),(36,(60,63,67)),(37,(61,65,68)),(31,(59,62,67)),(32,(60,63,68)),(34,(58,62,65)),(37,(56,61,65)),(31,(59,62,67))]
    ost=(0,0,7,0,0,8,7,0, 0,0,7,0,3,2,0,-1)
    for b in range(32):
        r,ch=CH[b%8]; o=b*16; sec=b//8; g=r+12 if r<36 else r
        for i in range(16):
            if sec!=2 or i%2==0: s.spic(60+ost[i]+(r-36 if r-36 in(0,1) else r-36+12 if r<34 else r-36),o+i,1 if ost[i] else .6,-.3); 
        if sec in(1,3):
            for i,l,mu in((0,3,0),(3,1,1),(4,1,1),(6,2,0),(8,1,1),(9,1,1),(10,3,0),(13,1,1),(14,2,0)): s.gtr(g+(1 if i==14 and b%4==3 else 0),o+i,l,bool(mu),.9)
        elif sec==0 and b>=4:
            s.gtr(g,o,3); s.gtr(g,o+6,2); s.gtr(g,o+10,4)
        for i in((0,3,6,10,14) if sec!=2 else (0,8)): s.bass(g-(12 if g-12>=27 else 0),o+i,3 if sec!=2 else 8,.95)
        if sec==0: s.brass([g,g+7,g+12],o,5); s.brass([g,g+7,g+12],o+6,3,.8)
        if sec in(1,2,3): s.choir([ch[0]-12,ch[1],ch[2]] if sec!=3 else [ch[0],ch[1],ch[2],ch[0]+12],o,16,1,sec==2)
        if sec in(2,3): [s.strs(m,o,16,.7) for m in ch]
        s.taiko(o,1,-.2); s.taiko(o+6,.7,.3); s.taiko(o+10,.8,-.1)
        if b%2: s.taiko(o+13,.5,.4); s.taiko(o+14,.7,.2); s.taiko(o+15,.6,0)
    s.lead(tune(SYTH,8*16),1); s.lead(tune(SYTH,24*16),1)
    for a,m,l in tune(SYTH,24*16): s.brass([m-12],a,l,.8)
    for a,m,l in tune(SYTH,16*16): s.strs(m+12,a,l,.9,.2); s.bell(m+12,a,.7)
    rock(s,4,16,'X.....X...X.....','........X.......','x.x.x.x.x.x.x.x.'); rock(s,24,32,'X.X...X.X.X.....','....X.......X..x',oph=(6,14))
    for b in(7,15,31): fill(s,b)
    for i in range(16): s.snare(23*16+i,.2+.045*i)
    s.rise(22*16,32)
    for b in(0,4,8,16,24,28): s.crash(b*16)
    return s.mix(dict(gtr=(.46,.12),bass=(.50,0),strs=(.28,.4),spic=(.26,.28),brass=(.38,.4),choir=(.36,.55),lead=(.38,.35),kick=(.74,.03),snare=(.60,.28),hat=(.10,.05),crash=(.24,.25),tom=(.55,.3),taiko=(.60,.25),bell=(.12,.6)),rev=2.6)

def god():                                      # THE SCATTERED GOD - boss, phases one and two. Seven beats to a bar: the floor is never where you expect it
    s=Song(152,32,14)
    CH=[(36,(60,63,67)),(37,(61,65,68)),(36,(60,63,67)),(35,(59,62,67)),(32,(60,63,68)),(37,(61,65,68)),(42,(61,66,70)),(43,(59,62,67))]
    for b in range(32):
        r,ch=CH[b%8]; o=b*14; sec=b//8; g=r if r>=33 else r+12
        acc=(0,4,8,11)
        if sec!=2:
            for i in range(14):
                if i in acc: s.gtr(g,o+i,2,False,1)
                elif i in(2,3,6,7,10,13): s.gtr(g,o+i,1,True,.8)
            for i in range(0,14,2): s.bass(g-(12 if g-12>=27 else 0),o+i,2,.95)
        else:
            s.gtr(g,o,8,False,.8); s.gtr(g+(1 if b%2 else 0),o+8,6,False,.8); s.bass(g-(12 if g-12>=27 else 0),o,8); s.bass(g-(12 if g-12>=27 else 0),o+8,6)
        s.organ([r+12,*ch] if sec in(0,2) else [ch[0],ch[1],ch[2],ch[0]+12],o,8 if sec!=2 else 14,.9)
        if sec!=2: s.organ([ch[0],ch[2]],o+8,3,.8); s.organ([ch[1],ch[2]],o+11,3,.8)
        arp=[ch[0],ch[1],ch[2],ch[0]+12,ch[2],ch[1],ch[2],ch[0]+12,ch[1]+12,ch[0]+12,ch[2],ch[1],ch[0],ch[1]]
        for i in range(14): s.spic(arp[i]+(12 if sec==3 else 0),o+i,1 if i in acc else .6,-.3 if i%2 else .3)
        if sec>=1: s.choir([ch[0],ch[1],ch[2]]+([ch[0]+12] if sec==3 else []),o,14,1)
        if sec in(1,3): s.brass([r+12 if r+12<50 else r,ch[0],ch[2]],o,4); s.brass([r+12 if r+12<50 else r,ch[0],ch[2]],o+8,3)
        for i in((0,8,11) if sec!=1 else(0,4,8,11)): s.taiko(o+i,.9,(-.2,.2)[i%2])
        for i in((0,3,8,10) if sec!=3 else(0,2,3,6,8,10,11,13)): 
            if sec!=2: s.kick(o+i)
        for i in(4,11): s.snare(o+i,1 if sec!=2 else .6)
        for i in range(0,14,2): s.hat(o+i,.9 if i in acc else .55,i==12)
        if b%8==7:
            for i in range(6): s.tom(o+8+i,(48,48,44,41,38,36)[i],.8,.4-i*.15)
    # his melody, bent to fit seven
    def seven(at,tr=0,k=1):
        N=[(0,72,5),(5,71,3),(8,75,6),(14,73,5),(19,75,3),(22,68,6),(28,68,5),(33,67,3),(36,72,3),(39,70,3),(42,71,14),(56,75,5),(61,74,3),(64,79,6),(70,78,5),(75,77,3),(78,73,6),(84,73,4),(88,70,4),(92,66,6),(98,67,14)]
        return [(at+a,m+tr,l) for a,m,l in N]
    s.lead(seven(8*14),1); s.lead(seven(24*14),1); s.lead(seven(24*14,12),.5)
    for a,m,l in seven(16*14): s.choir([m],a,l,1.1); s.bell(m+12,a,.8)
    for a,m,l in seven(24*14,-12): s.brass([m],a,l,.8)
    s.rise(22*14,28)
    for b in(0,8,12,16,24,28): s.crash(b*14)
    return s.mix(dict(gtr=(.50,.12),bass=(.50,0),spic=(.22,.3),brass=(.36,.4),choir=(.38,.6),organ=(.30,.5),lead=(.36,.35),kick=(.72,.03),snare=(.58,.28),hat=(.11,.05),crash=(.26,.25),tom=(.55,.3),taiko=(.58,.3),bell=(.12,.6)),rev=3.0)

def letgo():                                    # LET GO - boss, last phase. Kairo's melody at last, over everything, climbing out of the dark into D major
    s=Song(172,40)
    MAJ=[(38,(62,66,69)),(43,(62,67,71)),(47,(62,66,71)),(45,(61,64,69)),(43,(59,62,67)),(47,(62,66,71)),(45,(61,64,69)),(38,(62,66,69))]
    MT=[(0,74,3),(3,76,1),(4,78,2),(6,81,2),(8,79,3),(11,78,1),(12,74,4),(16,74,3),(19,76,1),(20,78,2),(22,83,2),(24,81,6),(30,78,1),(31,79,1),(32,79,3),(35,81,1),(36,83,2),(38,86,2),(40,83,3),(43,81,1),(44,78,4),(48,81,2),(50,83,2),(52,85,2),(54,88,2),(56,86,8)]
    DARK=[(38,(62,65,69)),(38,(62,65,69)),(39,(63,67,70)),(33,(61,64,69)),(34,(62,65,70)),(36,(60,64,67)),(39,(63,67,70)),(45,(61,64,69))]
    for b in range(40):
        sec=b//8; o=b*16; r,ch=(MAJ if sec==4 else DARK if sec==3 else KCH)[b%8]; low=r-12 if r-12>=38 else r
        if sec==0:                               # alone in the wind: piano, bows, a heartbeat
            if b>=4:
                for i in range(16): s.gtr(low if low<=43 else low-12,o+i,1,True,.35+.04*(b-4)+.01*i)
            for i in(0,3): s.kick(o+i,.7)
            for i in range(0,16,2): s.piano([ch[0],ch[1],ch[2],ch[0]+12][(i//2)%4]+12,o+i,2,.55)
            for m in ch: s.strs(m,o,16,.35+.07*b)
            s.bass(low,o,16,.7)
        else:
            pat=((0,3),(3,3),(6,4),(10,3),(13,3)) if sec in(1,3) else((0,6),(6,4),(10,6))
            for a,l in pat: s.gtr(low,o+a,l)
            for i in range(16):
                if sec in(2,4) or i%2==0: s.bass(low-(12 if low-12>=28 else 0),o+i,1 if sec in(2,4) else 2,.95 if i%4==0 else .75)
            for m in ch: s.strs(m+(12 if sec>=2 else 0),o,16,.7)
            for i in range(16): s.spic([ch[0],ch[1],ch[2],ch[0]+12,ch[2],ch[1]][i%6]+(12 if sec>=2 else 0),o+i,1 if i%4==0 else .6,-.35)
            if sec>=2: s.choir([ch[0],ch[1],ch[2],ch[0]+12],o,16,1)
            if sec!=1: s.brass([low if low<50 else low-12,ch[0],ch[1],ch[2]],o,5); s.brass([low if low<50 else low-12,ch[0],ch[2]],o+10,4)
    for a,m,l in tune(KAIRO): s.piano(m,a,l,.9,.1); s.piano(m+12,a,l,.5,.2)
    s.lead(tune(KAIRO,8*16),1)
    s.lead(tune(KAIRO,16*16),1); s.lead([(a,m+12,l) for a,m,l in tune(KAIRO,16*16)],.6)
    # section three: Syth's melody tries to drown it, in the brass, while the guitar answers above
    for a,m,l in tune(SYTH,24*16,2): s.brass([m-12,m-24],a,l,1)
    for b in range(24,32):
        r,ch=DARK[b%8]; o=b*16; s.lead([(o+8+i*2,[ch[0]+12,ch[1]+12,ch[2]+12,ch[0]+24][i],2) for i in range(4)],.8)
    s.lead([(32*16+a*2,m,l*2) for a,m,l in MT],1.1); s.lead([(32*16+a*2,m-12 if m>84 else m-5 if False else m-12,l*2) for a,m,l in MT],.6)
    for a,m,l in MT: s.strs(m+12 if m<80 else m,32*16+a*2,l*2,1.1,.2); s.bell(m+12,32*16+a*2,.6)
    rock(s,8,16,'X.....X.X.X.....','....X.......X...',oph=(6,14)); rock(s,16,24,'X.X.X.X.X.X.X.XX','....X..x....X..x',oph=(2,6,10,14))
    rock(s,24,32,'X..X..X...X..X..','....X.......X...',oph=(14,)); rock(s,32,40,'XXX.XXX.XXX.XXXX','....X..x....X..x',oph=(2,6,10,14))
    for i in range(16): s.snare(7*16+i,.2+.05*i)
    for b in(15,23,31,39): fill(s,b,b>30)
    s.rise(6*16,32); s.rise(30*16,32)
    for b in(8,12,16,20,24,32,34,36,38): s.crash(b*16,1,(-.35,.35)[b//4%2])
    return s.mix(dict(gtr=(.44,.12),bass=(.48,0),strs=(.32,.4),spic=(.20,.28),brass=(.34,.4),choir=(.34,.55),lead=(.46,.32),piano=(.42,.45),kick=(.74,.03),snare=(.62,.24),hat=(.12,.05),crash=(.26,.25),tom=(.55,.3),bell=(.11,.6)),rev=2.4)

def home():                                     # HALDEN REACH - the quiet one, under the story. The same melody, slow, at a piano
    s=Song(74,16)
    for b in range(16):
        r,ch=KCH[b%8]; o=b*16
        if b==15: r,ch=38,(62,65,69)
        s.piano(r-12 if r-12>=33 else r,o,14,.55,-.35)
        A=[ch[0]-12 if ch[0]>=60 else ch[0],ch[1]-12,ch[2]-12,ch[0],ch[1],ch[0],ch[2]-12,ch[1]-12]
        for i in range(8):
            if i: s.piano(A[i],o+i*2+R.uniform(-.05,.09),3,.36+.05*(i==4),-.2)
        if b>=4:
            for m in ch: s.strs(m,o,16,.35 if b<8 else .6,(-.3,.3,0)[m%3])
        if b>=8: s.strs(r,o,16,.7)
    T=[(a+R.uniform(-.04,.12),m,l) for a,m,l in tune(KAIRO)]
    for a,m,l in T: s.piano(m,a,l,.82,.15)
    for a,m,l in tune(KAIRO,8*16):
        if a<15*16: s.strs(m,a,l,1.2,.15); s.piano(m+12,a,l,.5,.3)
    s.piano(74,15*16,14,.7,.15); s.strs(74,15*16,14,.9)
    for i,m in enumerate((86,81,89,84,86,82,91,88)): s.bell(m,(8+i)*16+8,.6)
    return s.mix(dict(piano=(.75,.38),strs=(.42,.5),bell=(.08,.7)),rev=2.8,push=.62,crest=.6)
SONGS=dict(battle=(battle,96),hollow=(hollow,96),god=(god,96),letgo=(letgo,96),home=(home,64))
if __name__=='__main__':
    S0=Song.mix
    def spy(s,*a,**k): Song.last=s; return S0(s,*a,**k)
    Song.mix=spy
    for k in sys.argv[1:] or SONGS:
        f,br=SONGS[k]; y=f(); q=Song.last.st
        if 'lead' in q: w=np.abs(q['lead'])>.01; l=np.sqrt((q['lead'][w]**2).mean()); o=np.sqrt((sum(v for n,v in q.items() if n!='lead')[w]**2).mean()); print(k,'tune over the band: %+.1f dB'%(20*np.log10(l/o)))
        q=(np.clip(y.T,-1,1)*32767).astype('<i2')
        w=wave.open(f'{D}/{k}.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(q.tobytes()); w.close()
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'{D}/{k}.wav','-c:a','libmp3lame','-b:a',f'{br}k','-ar','44100',f'{D}/{k}.mp3'],check=True)
        print(k,round(y.shape[1]/SR-.3,4),'s',os.path.getsize(f'{D}/{k}.mp3')//1024,'KB rms',round(20*np.log10(np.sqrt((y**2).mean())),1),'dB')
