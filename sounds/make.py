"""Shattered Sky - every sound here is ORIGINAL: noise, sine/saw waves and filters, built from zero.
   python3 make.py  ->  wav + mp3 per sound, and sounds.json (base64)"""
import numpy as np, scipy.signal as sg, subprocess, base64, json, sys, os
SR=44100; R=np.random.default_rng(7)
D=os.path.dirname(os.path.abspath(__file__))
def T(d): return np.arange(int(d*SR))/SR
def noise(d): return R.standard_normal(int(d*SR))
def dec(d,tau,att=0.0006): t=T(d); return np.minimum(1,t/att)*np.exp(-t/tau)*np.minimum(1,(d-t)/(d*.35))**1.5   # always lands on silence: no clicks
def bp(x,lo,hi,o=2): return sg.sosfilt(sg.butter(o,[lo,min(hi,SR*.49)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sg.sosfilt(sg.butter(o,f,'high',fs=SR,output='sos'),x)
def reso(x,f,q): b,a=sg.iirpeak(f,q,fs=SR); return sg.lfilter(b,a,x)
def ph(f): return 2*np.pi*np.cumsum(f)/SR
def glide(d,f0,f1,tau): t=T(d); return f1+(f0-f1)*np.exp(-t/tau)
def drive(x,g): return np.tanh(x*g)/np.tanh(g)
def nrm(x,p=1.): m=np.max(np.abs(x)); return x*(p/m) if m>0 else x
def saw(p): return 2*((p/(2*np.pi))%1)-1
def svf(x,f,q,mode='bp'):                       # a filter whose pitch moves over time
    f=np.broadcast_to(f,x.shape); g=np.tan(np.pi*np.clip(f,20,SR*.45)/SR); k=1/q; a=b=0.; y=np.empty_like(x)
    for i in range(len(x)):
        gi=g[i]; h=1/(1+gi*(gi+k)); v1=h*(a+gi*(x[i]-b)); v2=b+gi*v1; a=2*v1-a; b=2*v2-b
        y[i]=v1*k if mode=='bp' else v2 if mode=='lp' else x[i]-k*v1-v2
    return y
class Mix:                                      # a stereo canvas: put(layer, when, how loud, where)
    def __init__(s,d): s.b=np.zeros((2,int(d*SR)))
    def put(s,x,t=0,g=1,pan=0):
        if x.ndim==1: a=(pan+1)*np.pi/4; x=np.stack([x*np.cos(a),x*np.sin(a)])*1.414
        i=int(t*SR); n=min(x.shape[1],s.b.shape[1]-i)
        if n>0: s.b[:,i:i+n]+=x[:,:n]*g
        return s
def st(fn): return np.stack([fn(),fn()])        # two different takes, left and right = wide
def fade(x,d): n=int(d*SR); x=x.copy(); x[...,-n:]*=np.cos(np.linspace(0,np.pi/2,n))**2; return x

# ---------- PUNCHES: crack -> bash -> body -> chopped-off echo ----------
def crack(k=1,n=3,gap=.004,tau=.007):           # several tiny slaps so close they read as one hard smack
    m=np.zeros(int(.16*SR))
    for i in range(n):
        d=.07; x=bp(noise(d),1500*k,5200*k)*dec(d,tau*(1+i*.9),.0002); j=int(i*gap*R.uniform(.8,1.25)*SR); m[j:j+len(x)]+=x*(1-.22*i)
    return nrm(m)
def bash(k=1,d=.2,tau=.04,g=5):                 # the hollow, over-driven "BASH" in the middle
    e=dec(d,tau,.0008); n=noise(d)*e
    x=2.2*reso(n,330*k,2.2)+2.0*reso(n,560*k,2.6)+1.7*reso(n,940*k,3)+1.0*reso(n,1650*k,3)
    return nrm(drive(nrm(x),g)*dec(d,tau*1.5))
def body(f0,f1,tp,d,tau,g=2.2): return nrm(drive(np.sin(ph(glide(d,f0,f1,tp))),g)*dec(d,tau,.001))
def thud(k,d,tau):                              # a big slab being struck: low, thick, over-driven
    n=noise(d)*dec(d,tau,.0015); x=2.4*reso(n,115*k,1.6)+2.2*reso(n,185*k,1.8)+1.3*reso(n,280*k,2)
    return nrm(lp(drive(nrm(x),4.5),1100)*dec(d,tau*1.6))
def zip_(f0,f1,tp,d,tau):                       # a falling electric edge, buried in the smack
    p=ph(glide(d,f0,f1,tp)); return nrm(np.sin(p+2.4*np.sin(p*1.41))*dec(d,tau))
def gate(d,lo,hi,hold):                         # room sound that is cut off instead of fading: the 80s-90s anime tail
    def one():
        x=bp(noise(d),lo,hi); t=T(d); return x*np.minimum(1,t/.004)*np.exp(-t/(hold*1.3))*(1/(1+np.exp((t-hold)/.009)))
    return st(one)
def punch(k,w):
    k*=[.94,.90,.86,.84][w]; dur={0:.42,1:.72,2:1.25,3:1.9}[w]; m=Mix(dur)
    m.put(crack(k,3+w,.0038+.0012*w,.006+.0012*w),0,[1.15,1.35,1.6,1.7][w])
    m.put(bash(k*[1.12,1,.86,.74][w],[.16,.24,.34,.45][w],[.028,.042,.060,.080][w],[4,5,6,7][w]),.0015,[1.25,1.5,1.6,1.6][w])
    m.put(body([280,250,225,205][w]*k,[82,68,54,46][w],[.024,.030,.038,.045][w],[.26,.40,.62,.85][w],[.065,.105,.165,.23][w],3.2),.001,[.85,1.05,1.15,1.2][w])
    m.put(thud(k,[.2,.3,.45,.6][w],[.040,.062,.095,.13][w]),.002,[.75,.95,1.1,1.15][w])                 # the chest of it: heard even on small speakers
    m.put(zip_([2600,2300,2000,1800][w]*k,[260,210,170,130][w],[.012,.016,.022,.03][w],.14,.022+.008*w),0,.30)
    m.put(gate([.2,.34,.5,.7][w],320,[5200,4600,4200,3800][w],[.075,.13,.21,.30][w]),.006,[.30,.40,.46,.48][w])
    if w>=1: m.put(crack(k*.8,2,.006,.010),.026,.28)                                    # knuckles, then the follow-through
    if w>=2:
        m.put(body(118*k,34,.08,1.1,.30,2.4),.004,.85)                                    # weight
        m.put(lp(bash(k*.6,.4,.09,6),900),.012,.55)
        e=lp(bash(k*.95,.3,.05,4),2400); m.put(e,.135,.20,-.7); m.put(e*.8,.215,.13,.7)    # the hit coming back off the cliffs
    if w>=3:
        m.put(body(105*k,29,.13,1.7,.50,2.2),.045,1.0); m.put(thud(.8*k,.7,.16),.045,.8)                                   # a second, lower detonation: "do-DOON"
        m.put(st(lambda:lp(noise(1.3),420)*dec(1.3,.30,.02)*3),.035,.55)
        m.put(st(lambda:svf(noise(1.0),glide(1.0,3200,240,.20),1.2)*dec(1.0,.24,.01)),.02,.75)   # the air tearing away
        n=np.zeros(int(1.1*SR)); 
        for _ in range(26):
            i=int((.09+R.exponential(.2))*SR); x=bp(noise(.03),700,4200)*dec(.03,.005)*R.uniform(.2,1)
            if i+len(x)<len(n): n[i:i+len(x)]+=x
        m.put(n,0,.22,.2)                                                                  # rock chips
    x=drive(m.b/np.max(np.abs(m.b)),[2.5,2.8,3.0,3.1][w]); x=hp(x,34); x=lp(x,12500,1)
    return fade(nrm(x,.94),.05)
# ---------- THE "DOSH": a smack that swoops down in pitch, a hollow knock, old-TV crunch, a quick echo ----------
STYLE='A'                                       # A classic   B crunchy   C huge
SW=dict(A=dict(q=3.4,top=2300,bot=360,tau=.030,knock=1.15,thud=.62,drv=3.2,air=7600,echo=.30,room=.42),
        B=dict(q=2.0,top=3300,bot=560,tau=.034,knock=.55,thud=.55,drv=5.0,air=9000,echo=.20,room=.55),
        C=dict(q=3.0,top=1900,bot=230,tau=.046,knock=.85,thud=.95,drv=3.0,air=6800,echo=.42,room=.60))
def chop(k,d,q,top,bot,tau,dk):                 # the voice of it: noise squeezed through a falling mouth
    n=noise(d); f=glide(d,top*k,bot*k,tau); x=svf(n,f,q)+.22*svf(n,f*1.9,q*1.2)+.45*svf(noise(d),f*.55,1.6)
    return nrm(drive(nrm(x*(.45+.55*np.minimum(1,T(d)/.012))*dec(d,dk,.0008)),2.6)*dec(d,dk*1.8))
def knock(k,d,dk):                              # hollow, almost a wooden "tok", under the noise
    p=ph(glide(d,880*k,255*k,.016)); return nrm(drive(np.sin(p+1.3*np.sin(p*1.51)),2)*dec(d,dk,.0006))
def plate(x,d,tau,lo,hi):                       # a bright room, only for the tail
    n=int(d*SR); out=[]
    for c in range(2):
        ir=bp(noise(d),lo,hi)*np.exp(-T(d)/tau); ir[:int(.007*SR)]=0; out.append(sg.fftconvolve(x,ir))
    y=np.stack(out); return y/np.max(np.abs(y))
def dosh(k,w):
    S_=SW[STYLE]; k=k*[1.06,.98,.88,.80][w]; dur=[.34,.55,1.15,1.9][w]; m=Mix(dur); g=[1,1.35,1.9,2.4][w]
    dk=[.044,.062,.095,.13][w]*(1.25 if STYLE=='C' else 1); L=min(dur,.14+.14*w)
    c=chop(k,L,S_['q'],S_['top'],S_['bot'],S_['tau']*g**.7,dk); kn=knock(k,L,[.026,.036,.055,.075][w])
    main=c*1.25+kn*.62*S_['knock']
    m.put(crack(k,2,.003,.004),0,.42); m.put(main*.5,0,1)                                 # "b-" ...
    lag=[.011,.015,.020,.024][w]; m.put(main,lag,1.15); m.put(crack(k*.7,3,.004,.006),lag,.38)   # ... "-DOSH"
    m.put(thud(k,[.2,.3,.45,.6][w],[.036,.055,.09,.13][w]),lag*.5,S_['thud']*[.8,1,1.15,1.25][w])
    m.put(body([260,240,215,195][w]*k,[92,78,62,50][w],[.022,.028,.036,.045][w],[.22,.34,.6,.9][w],[.05,.08,.14,.21][w],3),lag*.5,S_['thud']*[.7,.9,1.05,1.15][w])
    dry=main; pl=plate(dry,[.16,.3,.8,1.4][w],[.05,.09,.22,.40][w],350,5200); m.put(pl,lag+.008,S_['room']*[.45,.7,1,1.15][w])
    if w>=1:
        e=lp(main,3000); m.put(e,lag+.092,S_['echo']*[0,.6,1,1][w],-.55)
        if w>=2: m.put(lp(e,1900),lag+.184,S_['echo']*.6,.55); m.put(lp(e,1300),lag+.276,S_['echo']*.32,-.3)
    if w>=2:                                    # the big ones burst: "-GOOOSH"
        t2=[0,0,.13,.26][w]; m.put(st(lambda:svf(noise(1.1),glide(1.1,2900*k,220,t2*.9),1.0)*dec(1.1,t2*1.25,.004)),lag,[0,0,.75,1.05][w])
    if w>=3:
        m.put(body(105*k,30,.12,1.5,.42,2.2),.05,.85); m.put(chop(k*.62,.5,1.6,2600,220,.09,.15),.06,.7)
    x=drive(m.b/np.max(np.abs(m.b)),S_['drv']); x=hp(x,46); x=lp(x,S_['air'],2); x=x+.35*bp(x,700,2600,1)   # the old-broadcast mid push
    return fade(nrm(drive(nrm(x),1.3),.95),.05)
def swish(d,f0,fp,f1,q,low=0,tw=0):
    t=T(d)/d; f=np.where(t<.55,f0*(fp/f0)**(t/.55),fp*(f1/fp)**((t-.55)/.45)); env=np.sin(np.pi*t**.8)**2.2
    m=Mix(d); a=svf(noise(d),f,q)*env; b=svf(noise(d),f*1.6,q*1.4)*env
    p=np.linspace(-.5,.5,len(a)); m.b+=np.stack([a*(1-p),a*(1+p)]); m.b+=np.stack([b*(1+p),b*(1-p)])*.5
    if low: m.put(svf(noise(d),f*.28,1.2)*env,0,low)
    if tw: m.b*=1+tw*np.sin(2*np.pi*34*T(d))
    return fade(nrm(m.b,.8),.02)

# ---------- KI BLAST: one bright bolt that drops in pitch, "pyuuun" ----------
def ki(k):
    d=.46; m=Mix(d); f=glide(d,2350*k,250*k,.062); p=ph(f*(1+.018*np.sin(2*np.pi*38*T(d))))
    tone=np.sin(p+1.7*np.sin(p*.5)+.9*np.sin(p*2.01)); m.put(tone*dec(d,.095,.002),0,.8)
    m.put(np.sin(p*1.5)*dec(d,.05,.001),0,.28)
    m.put(st(lambda:svf(noise(d),glide(d,5200*k,700,.09),1.6)*dec(d,.075,.002)),0,.9)
    m.put(body(210*k,62,.03,.25,.06),0,.62); m.put(crack(1.1,1,.004,.004),0,.35)
    for i,(t,g,pn) in enumerate([(.115,.2,-.8),(.19,.12,.8)]): m.put(lp(tone*dec(d,.05,.004),2600),t,g,pn)
    return fade(nrm(drive(nrm(m.b),1.5),.9),.05)
def kibig():                                    # charged: a cannon, with the same falling voice an octave down
    d=1.15; m=Mix(d); f=glide(d,1500,88,.12); p=ph(f*(1+.03*np.sin(2*np.pi*24*T(d))))
    v=np.sin(p+2.2*np.sin(p*.5)+1.1*np.sin(p*2.01)); m.put(v*dec(d,.26,.002),0,.8); m.put(saw(p*.5)*dec(d,.2,.004),0,.25)
    m.put(body(170,30,.075,.95,.25),0,.6); m.put(st(lambda:svf(noise(d),glide(d,4600,260,.17),1.1)*dec(d,.24,.002)),0,1.7)
    m.put(crack(.8,4,.005,.012),0,.7); m.put(gate(.6,250,3200,.26),.01,.3)
    return fade(nrm(drive(nrm(m.b),2),.94),.12)
# ---------- VOLLEY: short dry "da-da-da" shots, no pitch fall, more drum than laser ----------
def vol(k):
    d=.15; m=Mix(d); p=ph(np.full(int(d*SR),690*k)*(1+.55*np.exp(-T(d)/.004)))
    m.put(np.sign(np.sin(p))*.5*dec(d,.017,.0004)+np.sin(p*2.76)*.45*dec(d,.026,.0004),0,.8)
    m.put(bp(noise(d),1500*k,6500)*dec(d,.011,.0003),0,1.0); m.put(body(330*k,130,.008,.1,.018),0,.42)
    m.put(bash(1.5*k,.1,.016,4),0,.95); m.put(gate(.13,900,6000,.05),.003,.14)
    return fade(nrm(drive(nrm(m.b),2),.88),.02)
# ---------- energy landing: explosions, not fists ----------
def boom(w):
    d=[.2,.7,1.5][w]; m=Mix(d); tau=[.03,.11,.27][w]
    if w==0:
        m.put(bp(noise(d),1200,7000)*dec(d,.012),0,.9); m.put(zip_(3400,900,.012,.1,.018),0,.4); m.put(body(380,120,.014,.15,.025),0,.4); m.put(bash(1.1,.12,.02,5),0,.8)
        return fade(nrm(drive(nrm(m.b),1.8),.85),.03)
    m.put(st(lambda:svf(noise(d),glide(d,[0,3600,5200][w],[0,190,110][w],tau*.7),.8,'lp')*dec(d,tau,.003)),0,1.2)
    m.put(body([0,190,150][w],[0,42,27][w],[0,.045,.08][w],d,tau*1.15),0,.6); m.put(crack(.7,3,.006,.012),0,.75); m.put(bash([1,.8,.6][w],[.2,.4,.6][w],tau*.8,6),0,.9)
    fl=np.interp(T(d),np.arange(0,d+.02,.017),R.uniform(.15,1,len(np.arange(0,d+.02,.017))))    # fire flutter
    m.put(st(lambda:bp(noise(d),350,2600)*dec(d,tau*1.6,.03)*fl),.02,1.1)
    if w==2: m.put(zip_(1700,120,.09,.5,.14),0,.25)
    return fade(nrm(drive(nrm(m.b),2.2),.94),.1)
# ---------- BEAM: release, an endless roar, and the shut-off ----------
LOOP=2.0
def per(x): return x                            # (loop layers are built from whole cycles, so end meets start exactly)
def circ(lo,hi,n):                              # noise that repeats perfectly every n samples
    F=np.fft.rfftfreq(n,1/SR); a=np.exp(-.5*(np.log(np.maximum(F,1)/np.sqrt(lo*hi))/(np.log(hi/lo)/2))**2)
    return nrm(np.fft.irfft(a*np.exp(2j*np.pi*R.random(len(F))),n))
def beamloop():
    n=int(LOOP*SR); t=np.arange(n)/SR; c=lambda f:np.sin(2*np.pi*f*t)
    def side(s):
        low=sum(saw(2*np.pi*f*t+s*i) for i,f in enumerate([55,55.5,82.5,110,110.5]))/5
        low=drive(low*(1+.25*c(13)),2.5); F=np.fft.rfft(low); fr=np.fft.rfftfreq(n,1/SR); low=np.fft.irfft(F/(1+(fr/900)**2),n)
        roar=circ(260,1500,n)*(1+.45*np.sin(2*np.pi*9*t+s)); hiss=circ(3000,9000,n)*(1+.5*np.sin(2*np.pi*17*t+s*2))
        p=2*np.pi*880*t+3.2*np.sin(2*np.pi*6*t)+s*.4; sing=np.sin(p+1.2*np.sin(p*.5))*(.7+.3*c(3))    # the "singing" core of the beam
        return nrm(low)*.6+roar*1.9+hiss*.6+sing*.3+np.sin(2*np.pi*41*t)*.16
    x=np.stack([side(0),side(1.3)]); x=drive(nrm(x),2.0); x=nrm(x,.8)
    return np.concatenate([x,x[:,:int(.25*SR)]],1)         # extra beyond the loop point, never faded
def beamgo():
    d=1.7; m=Mix(d); t=T(d)
    m.put(crack(.75,5,.006,.014),0,.8); m.put(body(150,26,.11,1.5,.40),0,.75)
    f=70+230*np.minimum(1,t/.22)**1.5*np.exp(-np.maximum(0,t-.22)/.7)+20                    # "vwoOOOM": it swells open
    v=sum(saw(ph(f*z)) for z in (1,1.006,1.5,2.003))/4; m.put(svf(v,300+3600*np.minimum(1,t/.25)*np.exp(-t/.8),1.4,'lp')*dec(d,.65,.03),0,1.3)
    m.put(st(lambda:svf(noise(d),400+3600*np.minimum(1,t/.18)*np.exp(-t/.55),1.)*dec(d,.55,.02)),0,2.2)
    p=ph(880*(1+.9*np.exp(-t/.09))*(1+.02*np.sin(2*np.pi*6*t))); m.put(np.sin(p+1.2*np.sin(p*.5))*dec(d,.55,.05),0,.22)
    return fade(nrm(drive(nrm(m.b),2.3),.94),.35)
def beamend():
    d=.75; m=Mix(d); f=glide(d,300,45,.16); m.put(lp(saw(ph(f))+saw(ph(f*1.007)),1500)*dec(d,.17,.004),0,.7)
    m.put(st(lambda:svf(noise(d),glide(d,2600,220,.13),1.1)*dec(d,.17,.004)),0,1.2); m.put(np.sin(ph(glide(d,980,150,.14)))*dec(d,.14,.004),0,.25)
    return fade(nrm(drive(nrm(m.b),1.6),.75),.1)
# ---------- TRANSFORMATION ----------
def choir(d,notes,bend):                        # a wordless "aah" of stacked voices, shaped by three mouth resonances
    t=T(d)
    def one():
        x=0
        for m_ in notes:
            for _ in range(3):
                f=440*2**((m_-69)/12)*bend*(1+R.uniform(-.006,.006))*(1+.006*np.sin(2*np.pi*R.uniform(4.6,6)*t+R.uniform(0,6))); x=x+saw(ph(f)+R.uniform(0,6))
        return nrm(2.2*reso(x,680,5)+1.6*reso(x,1120,7)+.8*reso(x,2650,9)+.10*x)
    return st(one)
def flame(d,f,rate):                            # the aura: roaring air that beats like a flag, "shwoo-shwoo-shwoo"
    t=T(d); r=ph(np.broadcast_to(rate,t.shape)); puls=.35+.65*np.abs(np.sin(r/2))**1.6
    return st(lambda:(svf(noise(d),f,.9)+.45*svf(noise(d),f*2.7,1.2))*puls)
def transform(big):
    d=5.2 if big else 3.7; hit=1.42 if big else 1.05; m=Mix(d); t=T(d)
    # 1. the snap: power breaks loose on the very frame of the flash
    m.put(crack(.7,5,.007,.016),0,.6); m.put(body(170,32,.07,.9,.24),0,.55); m.put(st(lambda:svf(noise(.7),glide(.7,4200,300,.14),1)*dec(.7,.16)),0,.7)
    # 2. the climb: everything rises together toward the burst
    u=np.clip(t/hit,0,1); after=np.exp(-np.maximum(0,t-hit)/(1.15 if big else .8)); climb=u**1.6
    base=(41 if big else 46); f=base*2**(2.0*u**1.5); g=climb*np.where(t<hit,1,np.exp(-np.maximum(0,t-hit)/.10))
    swell=np.where(t<hit,.35+1.75*climb,1.15*np.exp(-np.maximum(0,t-hit)/(2.0 if big else 1.5))+.12)
    m.put(drive(sum(saw(ph(f*z)) for z in (1,1.007,1.499,2.01))/4,2)*g,0,.8)
    m.put(flame(d,280+1500*climb*after+80,5+9*u*after)*swell,0,1.35)
    ch=choir(d,[38,45,50,57,62] if big else [43,50,55,62],2**(-(1-np.minimum(1,t/hit)**.6)*5/12)); m.put(ch*(climb*np.where(t<hit,1,np.exp(-np.maximum(0,t-hit)/(1.5 if big else 1.0))))*.9,0,1.25)
    # one held breath of near-silence before the burst
    gap=np.ones(len(t)); a=int((hit-.075)*SR); b=int((hit-.004)*SR); gap[a:b]=np.linspace(1,.10,b-a)**1.5; m.b*=gap
    # 3. THE BURST
    m.put(crack(.6,6,.008,.022),hit,1.15); m.put(body(150,23,.13,2.2,.62 if big else .42),hit,1.15); m.put(bash(.6,.6,.13,7),hit,1.3)
    m.put(st(lambda:svf(noise(2),glide(2,6200,170,.30),.8,'lp')*dec(2,.42 if big else .30,.003)),hit,1.7)
    m.put(zip_(2600,90,.11,.8,.2),hit,.32)
    if big:                                     # the biggest forms split the sky a second and third time
        for q,gq,pn in ((.24,.55,-.6),(.43,.42,.6)): m.put(crack(.75,5,.009,.018),hit+q,gq,pn); m.put(body(110,26,.09,1.2,.3),hit+q,gq*1.3)
    # 4. lightning crawling over the body, and high glints that ring out
    for _ in range(26 if big else 14):
        q=hit+.1+R.exponential(.55); x=bp(noise(.05),1800,9000)*dec(.05,R.uniform(.004,.012))*(1+np.sign(np.sin(2*np.pi*R.uniform(70,160)*T(.05)))); m.put(x,min(q,d-.2),R.uniform(.12,.34),R.uniform(-.9,.9))
    for i,fz in enumerate((1174.7,1760,2349.3,3520)): m.put(np.sin(2*np.pi*fz*T(1.9)+.5*np.sin(2*np.pi*fz*2.76*T(1.9)))*dec(1.9,.5,.004),hit+.02*i,.10/(1+i*.3),(-.5,.5,-.8,.8)[i])
    x=drive(m.b/np.max(np.abs(m.b)),2.6); return fade(nrm(hp(x,24),.96),.7)
def ignite():                                   # a short power flare: Sparking, finishers, stolen seconds
    d=1.5; m=Mix(d); t=T(d); m.put(crack(.8,4,.006,.012),0,.8); m.put(body(180,34,.06,.9,.22),0,.65)
    m.put(flame(d,500+1700*np.exp(-t/.35),11)*np.exp(-t/.38),0,2.4); f=70*2**(1.6*np.minimum(1,t/.3)); m.put(saw(ph(f))*dec(d,.22,.05),0,.3)
    m.put(choir(d,[50,57,62],1)*np.minimum(1,t/.08)*np.exp(-t/.4),0,.35); return fade(nrm(drive(nrm(m.b),2),.92),.25)

S={}
for i,k in enumerate((1.0,1.13,.9,1.06)): S['hitL%d'%(i+1)]=lambda k=k:dosh(k,0)
for i,k in enumerate((1.0,1.1,.91)): S['hitM%d'%(i+1)]=lambda k=k:dosh(k,1)
for i,k in enumerate((1.0,1.09,.92)): S['hitH%d'%(i+1)]=lambda k=k:dosh(k,2)
for i,k in enumerate((1.0,.92)): S['hitS%d'%(i+1)]=lambda k=k:dosh(k,3)
S.update(swL=lambda:swish(.15,900,4600,1900,2.6),swL2=lambda:swish(.17,1100,5400,1700,3),swK=lambda:swish(.24,500,2900,700,2.2,.5),swH=lambda:swish(.30,380,3300,420,1.9,.9,.35),
 ki1=lambda:ki(1),ki2=lambda:ki(1.12),ki3=lambda:ki(.9),kiC=kibig,vol1=lambda:vol(1),vol2=lambda:vol(1.12),
 bmV=lambda:boom(0),bmK=lambda:boom(1),bmC=lambda:boom(2),beamGo=beamgo,beamLp=beamloop,beamEnd=beamend,tf1=lambda:transform(False),tf2=lambda:transform(True),ignite=ignite)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1] in SW: STYLE=sys.argv.pop(1)
    only=sys.argv[1:]; js=json.load(open(D+'/sounds.json')) if os.path.exists(D+'/sounds.json') and only else {}
    from scipy.io import wavfile
    for i,(k,f) in enumerate(S.items()):
        R=np.random.default_rng(100+i)
        if only and k not in only: continue
        x=f(); e=np.nonzero(np.abs(x).max(0)>.0015)[0][-1]; x=x[:,:e+1]; w=f'{D}/{k}.wav'; wavfile.write(w,SR,(np.clip(x,-1,1).T*32767).astype(np.int16))
        subprocess.run(['ffmpeg','-y','-v','error','-i',w,'-c:a','libmp3lame','-b:a','96k',f'{D}/{k}.mp3'],check=True)
        js[k]=base64.b64encode(open(f'{D}/{k}.mp3','rb').read()).decode()
        X=np.abs(np.fft.rfft(x.mean(0)))**2; fr=np.fft.rfftfreq(x.shape[1],1/SR); tot=X.sum(); b=lambda a,z:100*X[(fr>=a)&(fr<z)].sum()/tot
        rms=20*np.log10(np.sqrt((x**2).mean())); on=np.argmax(np.abs(x).max(0)>.3)/SR*1000
        print(f"{k:8s}{x.shape[1]/SR:5.2f}s rms{rms:6.1f} onset{on:5.1f}ms  sub{b(0,120):4.0f} low{b(120,400):4.0f} mid{b(400,1500):4.0f} hi{b(1500,5000):4.0f} air{b(5000,22000):4.0f}")
    json.dump(js,open(D+'/sounds.json','w')); print('total KB',sum(map(len,js.values()))//1024)
